"""Public search and limited article excerpts from Japanese publishers.

Both sites expose their own public, unauthenticated JSON search endpoints
(the same ones their web clients use) plus an official RSS feed.  The JSON
route is used here because the RSS window is a fixed "latest 10" list that
cannot answer a topic query.  No cookies, tokens or undocumented private
routes are involved.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from html.parser import HTMLParser
from time import monotonic
from typing import Mapping
from urllib.parse import urlencode

from ..deadline import deadline_scope, remaining_time
from ..pipeline.adapters import AdapterError, AdapterInvalidResponse, RawSourceResult
from ._deep import in_window, subject_present
from ._http import HttpClient, HttpError, StdlibHttpClient
from ._recency import search_bounds
from .open_sources import _integer, _json, _limit, _query, _rfc3339


def _page(http, site, query, page):
    if site == "zenn":
        params = urlencode({"q": query, "source": "articles", "order": "latest", "page": page})
        data = _json(http, site, f"https://zenn.dev/api/search?{params}")
        items = data.get("articles") if isinstance(data, Mapping) else None
        if not isinstance(items, list):
            raise AdapterInvalidResponse(site, "payload missing articles")
        return items, data.get("next_page") == page + 1
    params = urlencode({"q": query, "size": 20, "start": (page - 1) * 20})
    payload = _json(http, site, f"https://note.com/api/v3/searches?{params}")
    data = payload.get("data") if isinstance(payload, Mapping) else None
    notes = data.get("notes") if isinstance(data, Mapping) else None
    items = notes.get("contents") if isinstance(notes, Mapping) else None
    if not isinstance(items, list):
        raise AdapterInvalidResponse(site, "payload missing notes.contents")
    # note currently sends null for is_last_page, even on full result pages.
    last = notes.get("is_last_page")
    return items, last is False or (last is None and _integer(notes.get("total_count")) > page * 20)


def _public(item, zenn):
    if item.get("status", "published") != "published":
        return False
    if zenn:
        return not item.get("is_suspending_private") and not item.get("suspended_by_publication")
    return (item.get("can_read") is True and item.get("price") == 0
            and not item.get("is_limited") and not item.get("is_trial"))


def _article_key(item, zenn):
    """Reject paths and URL fragments supplied in place of article keys."""
    if zenn:
        path = item.get("path")
        if isinstance(path, str) and re.fullmatch(r"/[\w-]+/articles/[\w-]+", path, re.ASCII):
            return path.rsplit("/", 1)[-1]
    else:
        user = item.get("user")
        key = item.get("key")
        if (isinstance(user, Mapping) and isinstance(user.get("urlname"), str)
                and re.fullmatch(r"[\w-]+", user["urlname"], re.ASCII)
                and isinstance(key, str) and re.fullmatch(r"[\w-]+", key, re.ASCII)):
            return key
    return ""


class _ArticleText(HTMLParser):
    """Keep inline Japanese words intact and ignore non-content elements."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = None

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "template", "iframe"} and not self.hidden:
            self.hidden = tag
        elif tag in {"p", "br", "li", "h1", "h2", "h3", "h4", "blockquote", "div", "tr"}:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == self.hidden:
            self.hidden = None

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def _revised_after_cutoff(item, bounds):
    updated = _rfc3339(item.get("body_updated_at") or item.get("updated_at"))
    return bool(bounds and updated and datetime.fromisoformat(updated.replace("Z", "+00:00")) > bounds[1])


def _excerpt(http, site, item, key, bounds):
    """Read only the public body matching the search hit's URL, ID and date."""
    zenn = site == "zenn"
    base = "https://zenn.dev/api/articles/" if zenn else "https://note.com/api/v3/notes/"
    response = http.request(base + key, timeout=7, max_bytes=1_000_000)
    if response.status != 200:
        return ""
    payload = response.json()
    article = payload.get("article" if zenn else "data") if isinstance(payload, Mapping) else None
    date = "published_at" if zenn else "publish_at"
    if (not isinstance(article, Mapping) or article.get("status") != "published" or not _public(article, zenn)
            or article.get("id") != item["id"] or _rfc3339(article.get(date)) != _rfc3339(item[date])):
        return ""
    if zenn:
        if article.get("path") != item["path"]:
            return ""
    elif (article.get("key") != key
          or not isinstance(article.get("user"), Mapping)
          or article["user"].get("urlname") != item["user"]["urlname"]):
        return ""
    if _revised_after_cutoff(article, bounds):
        # The title and preview may have changed too. Discard the whole hit.
        return None
    markup = article.get("body_html" if zenn else "body")
    if not isinstance(markup, str):
        return ""
    parser = _ArticleText()
    parser.feed(markup)
    parser.close()
    return " ".join("".join(parser.parts).split())[:2000]


def _articles(http, site, query, bounds, limit, limitations):
    """Spend extra calls on dated, public articles only. Keep raw search
    hits when no dates match so the pipeline can report outside_window.
    """
    limitations.clear()
    zenn = site == "zenn"
    hits, outside, seen, results = [], [], set(), []
    with deadline_scope(monotonic() + 25):
        for page in range(1, 4):
            if page > 1 and remaining_time() < 3:
                break
            try:
                items, more = _page(http, site, query, page)
            except AdapterError as exc:
                if not hits and not outside:
                    raise
                limitations.append(f"{site} pagination failed: {type(exc).__name__}")
                break
            for item in items:
                if not isinstance(item, Mapping) or not item.get("id") or str(item["id"]) in seen:
                    continue
                published = _rfc3339(item.get("published_at" if zenn else "publish_at"))
                if not published or not str(item.get("title" if zenn else "name") or "").strip():
                    continue
                key = _article_key(item, zenn)
                if not key:
                    continue
                seen.add(str(item["id"]))
                if in_window(published, bounds) and _revised_after_cutoff(item, bounds):
                    limitations.append(f"{site} article revised after cutoff: {key}")
                    continue
                (hits if in_window(published, bounds) else outside).append((item, key))
            if not items or not more or sum(_public(item, zenn) for item, _ in hits) >= min(limit, 2):
                break
        if not hits and outside:
            limitations.append(f"{site} bounded search returned only out-of-window articles")
        hits.sort(key=lambda hit: (
            not _public(hit[0], zenn),
            not subject_present({"title": hit[0].get("title" if zenn else "name")}, query),
        ))
        for index, (item, key) in enumerate((hits or outside)[:limit]):
            body = ""
            if hits and index < 2 and _public(item, zenn) and remaining_time() > 2:
                try:
                    body = _excerpt(http, site, item, key, bounds)
                except (HttpError, ValueError, TimeoutError):
                    pass
                if body is None:
                    limitations.append(f"{site} article revised after cutoff: {key}")
                    continue
                if not body:
                    limitations.append(f"{site} public body unavailable or unconfirmed for {key}")
            results.append((item, body))
    return results


@dataclass(frozen=True)
class ZennSearchAdapter:
    """Zenn article search (public JSON search endpoint)."""

    http_client: HttpClient | None = None
    max_per_query: int = 20
    source_name: str = "zenn"
    limitations: list[str] = field(default_factory=list, init=False, compare=False)

    def __post_init__(self) -> None:
        if self.http_client is None:
            object.__setattr__(self, "http_client", StdlibHttpClient())

    @property
    def name(self) -> str:
        return self.source_name

    def retrieve(self, plan: Mapping[str, object], request: Mapping[str, object]) -> list[RawSourceResult]:
        query = _query(request, self.source_name)
        limit = _limit(request, self.max_per_query)
        out: list[RawSourceResult] = []
        bounds = search_bounds(plan, request)
        for item, body in _articles(self.http_client, "zenn", query, bounds, limit, self.limitations):
            title = " ".join(str(item.get("title") or "").split())
            path = str(item.get("path") or "").strip()
            published = _rfc3339(item.get("published_at"))
            user = item.get("user") if isinstance(item.get("user"), Mapping) else {}
            topics = item.get("topics") if isinstance(item.get("topics"), list) else []
            out.append(RawSourceResult(
                source=self.source_name,
                source_type="post",
                source_native_id=f"zenn:{item.get('id')}",
                url=f"https://zenn.dev{path}",
                title=title,
                text=body or title,
                author=str(user.get("name") or user.get("username") or ""),
                published_at=published,
                market=str(request.get("market") or "global"),
                language="ja",
                query=query,
                query_language=str(request.get("query_language") or "ja"),
                engagement={
                    "points": _integer(item.get("liked_count")),
                    "comments": _integer(item.get("comments_count")),
                    "bookmarks": _integer(item.get("bookmarked_count")),
                },
                raw_metadata={
                    "text_source": "article_body" if body else "title",
                    "article_type": str(item.get("article_type") or ""),
                    "topics": [str(t.get("name")) for t in topics if isinstance(t, Mapping)],
                    "updated": _rfc3339(item.get("body_updated_at")),
                    "feed_url": "https://zenn.dev/feed",
                    "date_semantics": "article_published",
                },
            ))
        return out


@dataclass(frozen=True)
class NoteSearchAdapter:
    """note.com article search (public JSON search endpoint)."""

    http_client: HttpClient | None = None
    max_per_query: int = 20
    source_name: str = "note"
    limitations: list[str] = field(default_factory=list, init=False, compare=False)

    def __post_init__(self) -> None:
        if self.http_client is None:
            object.__setattr__(self, "http_client", StdlibHttpClient())

    @property
    def name(self) -> str:
        return self.source_name

    def retrieve(self, plan: Mapping[str, object], request: Mapping[str, object]) -> list[RawSourceResult]:
        query = _query(request, self.source_name)
        limit = _limit(request, self.max_per_query)
        out: list[RawSourceResult] = []
        bounds = search_bounds(plan, request)
        for item, body in _articles(self.http_client, "note", query, bounds, limit, self.limitations):
            user = item["user"]
            urlname = user["urlname"]
            key = item["key"]
            title = " ".join(str(item.get("name") or "").split())
            published = _rfc3339(item.get("publish_at"))
            description = " ".join(str(item.get("description") or "").split())
            out.append(RawSourceResult(
                source=self.source_name,
                source_type="post",
                source_native_id=f"note:{item.get('id')}",
                url=f"https://note.com/{urlname}/n/{key}",
                title=title,
                text=body or description or title,
                author=str(user.get("nickname") or user.get("name") or ""),
                published_at=published,
                market=str(request.get("market") or "global"),
                language="ja",
                query=query,
                query_language=str(request.get("query_language") or "ja"),
                engagement={
                    "points": _integer(item.get("like_count")),
                    "comments": _integer(item.get("comment_count")),
                },
                raw_metadata={
                    "text_source": "article_body" if body else "description" if description else "title",
                    "note_type": str(item.get("type") or ""),
                    "price": _integer(item.get("price")),
                    "feed_url": "https://note.com/rss",
                    "date_semantics": "note_published",
                },
            ))
        return out
