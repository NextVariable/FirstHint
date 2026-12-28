"""Anonymous developer search. Only original publishers supply evidence."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field
from time import monotonic
from typing import Mapping
from urllib.parse import urlencode

from ..deadline import deadline_scope, remaining_time
from ..pipeline.adapters import (
    AdapterError,
    AdapterInvalidResponse,
    AdapterRateLimited,
    AdapterTimeout,
    AdapterUnavailable,
    RawSourceResult,
)
from ._deep import in_window, subject_present
from ._http import HttpClient, HttpPermanentError, HttpTimeoutError, HttpTransientError, StdlibHttpClient
from ._recency import search_bounds
from .open_sources import _integer, _limit, _query, _rfc3339


def _json(http, source, url, *, body=None):
    try:
        response = http.request(
            url, method="GET" if body is None else "POST", json_data=body,
            timeout=10, max_bytes=1_500_000,
        )
        if response.status != 200:
            raise HttpPermanentError(response.status, url)
        return response.json()
    except (HttpTimeoutError, TimeoutError) as exc:
        raise AdapterTimeout(source, "public endpoint timed out") from exc
    except (HttpPermanentError, HttpTransientError) as exc:
        kind = AdapterRateLimited if exc.status == 429 else AdapterUnavailable
        raise kind(source, f"public endpoint HTTP {exc.status}") from exc
    except ValueError as exc:
        raise AdapterInvalidResponse(source, "expected JSON") from exc


def _text(value):
    return " ".join(html.unescape(value).split()) if isinstance(value, str) else ""


def _date(value):
    seconds = _integer(value)
    return _rfc3339(seconds) if seconds else ""


@dataclass
class JuejinAdapter:
    """One public article-search page. A brief is never labeled as a full post."""

    http_client: HttpClient = field(default_factory=lambda: StdlibHttpClient(max_attempts=1))
    name = "juejin"

    def retrieve(self, plan: Mapping, request: Mapping) -> list[RawSourceResult]:
        query = _query(request, self.name)
        bounds = search_bounds(plan, request)
        payload = _json(
            self.http_client, self.name, "https://api.juejin.cn/search_api/v1/search?aid=2608&spider=0",
            body={"id_type": 2, "key_word": query, "sort_type": 1, "search_type": 0,
                  "limit": 20, "cursor": "0", "version": 1},
        )
        if not isinstance(payload, Mapping) or payload.get("err_no") != 0 or not isinstance(payload.get("data"), list):
            raise AdapterInvalidResponse(self.name, "article search rejected or invalid, check site:juejin.cn/post/")
        rows = {}
        for entry in payload["data"]:
            model = entry.get("result_model") if isinstance(entry, Mapping) else None
            article = model.get("article_info") if isinstance(model, Mapping) else None
            if not isinstance(article, Mapping) or article.get("visible_level", 0) != 0 or article.get("status", 1) != 1:
                continue
            key = str(article.get("article_id") or model.get("article_id") or "")
            if (not re.fullmatch(r"[1-9][0-9]{0,19}", key) or key in rows
                    or str(model.get("article_id", key)) != key):
                continue
            published = _date(article.get("ctime"))
            title, brief = _text(article.get("title")), _text(article.get("brief_content"))
            if not title or not brief or not in_window(published, bounds):
                continue
            if not subject_present({"title": title, "body": brief}, query):
                continue
            author = model.get("author_user_info")
            rows[key] = RawSourceResult(
                source=self.name, source_type="post", source_native_id=f"juejin:{key}",
                url=f"https://juejin.cn/post/{key}", title=title, text=brief,
                author=_text(author.get("user_name")) if isinstance(author, Mapping) else "",
                published_at=published, language="en" if article.get("is_english") == 1 else "zh",
                market="cn", query=query, query_language=str(request.get("query_language") or "zh"),
                engagement={k: _integer(article[v]) for k, v in (
                    ("comments", "comment_count"), ("likes", "digg_count"), ("views", "view_count")
                ) if v in article},
                raw_metadata={"access_route": "juejin_search", "text_source": "brief_content",
                              "date_semantics": "article_created"},
            )
        return sorted(rows.values(), key=lambda row: row.published_at, reverse=True)[:_limit(request)]


@dataclass
class V2EXAdapter:
    """Discover IDs via SOV2EX. Verify at most two public topics at V2EX."""

    http_client: HttpClient = field(default_factory=lambda: StdlibHttpClient(max_attempts=1))
    limitations: list[str] = field(default_factory=list, init=False)
    name = "v2ex"

    def retrieve(self, plan: Mapping, request: Mapping) -> list[RawSourceResult]:
        self.limitations.clear()
        query = _query(request, self.name)
        bounds = search_bounds(plan, request)
        params = {"q": query, "operator": "and", "sort": "sumup", "size": 10}
        if bounds:
            params.update(gte=int(bounds[0].timestamp()), lte=int(bounds[1].timestamp()))
        rows, seen = [], set()
        with deadline_scope(monotonic() + 22):
            data = _json(self.http_client, self.name, "https://www.sov2ex.com/api/search?" + urlencode(params))
            if not isinstance(data, Mapping) or not isinstance(data.get("hits"), list):
                raise AdapterInvalidResponse(self.name, "SOV2EX search invalid, check site:v2ex.com/t/")
            if data.get("timed_out"):
                self.limitations.append("SOV2EX reported an incomplete search")
            for hit in data["hits"]:
                if len(seen) >= 2 or len(rows) == _limit(request, 2):
                    break
                candidate = hit.get("_source") if isinstance(hit, Mapping) else None
                if not isinstance(candidate, Mapping):
                    continue
                key = str(candidate.get("id") or "")
                if not re.fullmatch(r"[1-9][0-9]{0,14}", key) or key in seen:
                    continue
                if not subject_present({"title": candidate.get("title"), "body": candidate.get("content")}, query):
                    continue
                if remaining_time() < 1:
                    self.limitations.append("V2EX original topic lookup skipped near deadline")
                    break
                seen.add(key)
                try:
                    topics = _json(self.http_client, self.name, f"https://www.v2ex.com/api/topics/show.json?id={key}")
                except AdapterError as exc:
                    if not rows:
                        raise
                    self.limitations.append(f"V2EX original lookup failed ({type(exc).__name__}), check site:v2ex.com/t/")
                    break
                topic = topics[0] if isinstance(topics, list) and topics else None
                if not isinstance(topic, Mapping) or str(topic.get("id")) != key or topic.get("deleted"):
                    self.limitations.append(f"V2EX topic {key} not confirmed by the public API")
                    continue
                title, content = _text(topic.get("title")), _text(topic.get("content"))
                published = _date(topic.get("created"))
                if not title or not content or not in_window(published, bounds):
                    continue
                if not subject_present({"title": title, "body": content}, query):
                    continue
                member = topic.get("member")
                rows.append(RawSourceResult(
                    source=self.name, source_type="post", source_native_id=f"v2ex:{key}",
                    url=f"https://www.v2ex.com/t/{key}", title=title, text=content,
                    author=_text(member.get("username")) if isinstance(member, Mapping) else "",
                    published_at=published, market="cn", language="zh",
                    query=query, query_language=str(request.get("query_language") or "zh"),
                    engagement={"comments": _integer(topic["replies"])} if "replies" in topic else {},
                    raw_metadata={"access_route": "v2ex_topic", "discovery": "sov2ex",
                                  "text_source": "content", "date_semantics": "topic_created"},
                ))
        return rows
