from __future__ import annotations

import json
from typing import Mapping

from sourceglint.connectors._http import HttpResponse
from sourceglint.connectors.publishers import NoteSearchAdapter, ZennSearchAdapter

REQUEST = {
    "query": "AI",
    "query_language": "ja",
    "market": "global",
    "retrieved_at": "2026-11-24T00:00:00Z",
    "limit": 5,
}
PLAN = {"time_window": {"days": 30}}


class StubHttp:
    user_agent = "test"

    def __init__(self, payload: object):
        self.payload = payload

    def request(self, url: str, *, headers: Mapping[str, str] | None = None, **kwargs):
        return HttpResponse(status=200, body=json.dumps(self.payload).encode(), url=url)


def test_zenn_maps_original_article_url_and_engagement():
    out = ZennSearchAdapter(http_client=StubHttp({"articles": [{
        "id": 691456, "path": "/karamage/articles/73027ee36796dc",
        "title": "AI にテストを書かせるな",
        "published_at": "2026-11-21T11:12:39.343+09:00",
        "body_updated_at": "2026-11-22T11:56:42.659+09:00",
        "liked_count": 78, "comments_count": 2, "bookmarked_count": 37,
        "article_type": "tech",
        "user": {"username": "karamage", "name": "karamage"},
    }]})).retrieve(PLAN, REQUEST)
    assert out[0].url == "https://zenn.dev/karamage/articles/73027ee36796dc"
    assert out[0].published_at == "2026-11-21T02:12:39Z"
    assert out[0].raw_metadata["updated"] == "2026-11-22T02:56:42Z"
    assert out[0].engagement == {"points": 78, "comments": 2, "bookmarks": 37}


def test_note_builds_canonical_note_url():
    out = NoteSearchAdapter(http_client=StubHttp({"data": {"notes": {"contents": [{
        "id": 192129204, "type": "TextNote", "name": "AI 銘柄",
        "key": "n273c340a02ef", "publish_at": "2026-11-20T06:59:02.000+09:00",
        "description": "説明", "like_count": 543, "comment_count": 0,
        "user": {"urlname": "hirosetakao", "nickname": "広瀬隆雄"},
    }]}}})).retrieve(PLAN, REQUEST)
    assert out[0].url == "https://note.com/hirosetakao/n/n273c340a02ef"
    assert out[0].published_at == "2026-11-19T21:59:02Z"
    assert out[0].author == "広瀬隆雄"
    assert out[0].text == "説明"


def test_note_skips_entries_without_a_canonical_key():
    out = NoteSearchAdapter(http_client=StubHttp({"data": {"notes": {"contents": [{
        "id": 1, "name": "No key", "publish_at": "2026-11-20T00:00:00Z",
        "user": {"urlname": "someone"},
    }]}}})).retrieve(PLAN, REQUEST)
    assert out == []


class PublicPages:
    user_agent = "test"

    def __init__(self, *pages):
        self.pages = iter(pages)
        self.calls = []

    def request(self, url, **kwargs):
        self.calls.append(url)
        payload = next(self.pages)
        if isinstance(payload, Exception):
            raise payload
        return HttpResponse(status=200, body=json.dumps(payload).encode(), url=url)


def test_zenn_uses_original_public_body_only_for_in_window_hits():
    hit = {"id": 31, "title": "AI", "path": "/ka/articles/test-31",
           "published_at": "2026-11-22T00:00:00Z"}
    http = PublicPages(
        {"articles": [{**hit, "id": 30, "published_at": "2026-12-02T12:00:00Z"}], "next_page": 2},
        {"articles": [hit, hit], "next_page": 3},
        {"article": {**hit, "status": "published",
                     "body_html": "<p>私の<b>仕事</b>では</p><script>ignore()</script><p>A &amp; B</p>"}},
    )
    rows = ZennSearchAdapter(http).retrieve(PLAN, {**REQUEST, "limit": 1})
    assert len(rows) == 1
    assert rows[0].text == "私の仕事では A & B"
    assert rows[0].raw_metadata["text_source"] == "article_body"
    assert "order=latest" in http.calls[0]
    assert "page=2" in http.calls[1]
    assert http.calls[2:] == ["https://zenn.dev/api/articles/test-31"]


def test_note_uses_public_offset_and_refuses_paid_or_mismatched_detail():
    note = {"id": 11, "key": "n11", "name": "AI", "publish_at": "2026-11-02T10:45:00Z",
            "user": {"urlname": "original"}, "can_read": True, "price": 0}
    http = PublicPages(
        {"data": {"notes": {"contents": [{**note, "id": 1, "publish_at": "2026-12-01T00:00:00Z"}],
                            "total_count": 10000, "is_last_page": None}}},
        {"data": {"notes": {"contents": [
            {**note, "id": 13, "key": "n13", "price": 500},
            {**note, "id": 14, "key": "../x"},
            {**note, "id": 15, "user": {"urlname": "../x"}},
            note, {**note, "id": 12, "key": "n12", "description": "説明"},
        ]}}},
        {"data": {**note, "status": "published", "body": "<p>創作活動に使った。</p>"}},
        {"data": {**note, "status": "published", "body": "Unrelated post"}},
    )
    rows = NoteSearchAdapter(http).retrieve(PLAN, REQUEST)
    assert [r.text for r in rows] == ["創作活動に使った。", "説明", "AI"]
    assert [r.raw_metadata["text_source"] for r in rows] == ["article_body", "description", "title"]
    assert "start=20" in http.calls[1]
    assert http.calls[2:] == ["https://note.com/api/v3/notes/n11", "https://note.com/api/v3/notes/n12"]


def test_zenn_refuses_unverified_text_and_caps_extra_calls():
    hits = [{"id": i, "title": "AI", "path": f"/ka/articles/t-{i}", "published_at": "2026-11-22T00:00:00Z"}
            for i in range(1, 5)]
    http = PublicPages(
        {"articles": hits, "next_page": 2},
        {"article": {**hits[0], "status": "published", "path": "/other/articles/t-1", "body_html": "Foreign"}},
        TimeoutError(),
    )
    adapter = ZennSearchAdapter(http)
    rows = adapter.retrieve(PLAN, REQUEST)
    assert len(rows) == 4 and all(r.text == r.title for r in rows)
    assert len(http.calls) == 3
    assert len(adapter.limitations) == 2


def test_zenn_stops_at_search_cap_without_enriching_out_of_window_hits():
    http = PublicPages(*[
        {"articles": [{"id": i, "path": f"/ka/articles/{i}", "title": "AI",
                       "published_at": "2026-12-20T01:00:00Z"}], "next_page": i + 1}
        for i in range(1, 4)
    ])
    rows = ZennSearchAdapter(http).retrieve(PLAN, REQUEST)
    assert len(http.calls) == 3
    assert all(r.published_at == "2026-12-20T01:00:00Z" and r.text == r.title for r in rows)


def test_note_no_optional_work_under_short_deadline():
    from time import monotonic

    from sourceglint.deadline import deadline_scope

    note = {"id": 11, "key": "n11", "name": "AI", "publish_at": "2026-11-02T10:45:00Z",
            "user": {"urlname": "original"}, "can_read": True, "price": 0}
    http = PublicPages({"data": {"notes": {"contents": [note], "is_last_page": False}}})
    with deadline_scope(monotonic() + 1):
        rows = NoteSearchAdapter(http).retrieve(PLAN, REQUEST)
    assert rows[0].text == "AI"
    assert len(http.calls) == 1


def test_note_keeps_original_when_pagination_fails_and_detail_turns_paid():
    from sourceglint.connectors._http import HttpTransientError

    note = {"id": 11, "key": "n11", "name": "AI", "publish_at": "2026-11-02T10:45:00Z",
            "user": {"urlname": "original"}, "can_read": True, "price": 0}
    http = PublicPages(
        {"data": {"notes": {"contents": [note], "is_last_page": False}}},
        HttpTransientError(502, "https://note.com/api/v3/searches"),
        {"data": {**note, "status": "published", "price": 100, "body": "Paid article"}},
    )
    adapter = NoteSearchAdapter(http)
    rows = adapter.retrieve(PLAN, REQUEST)
    assert rows[0].text == "AI"
    assert len(http.calls) == 3
    assert len(adapter.limitations) == 2


def test_historical_search_skips_revised_articles_and_checks_detail_too():
    hit = {"id": 1, "path": "/writer/articles/one", "title": "AI", "published_at": "2026-11-18T12:00:00Z"}
    later = "2026-11-24T09:00:01+09:00"
    second = {**hit, "path": "/writer/articles/two", "id": 2}
    third = {**hit, "path": "/writer/articles/three", "id": 3}
    http = PublicPages(
        {"articles": [{**hit, "body_updated_at": later}, second, third]},
        {"article": {**second, "status": "published", "body_updated_at": later, "body_html": "later text"}},
        {"article": {**third, "status": "published", "body_updated_at": "2026-11-24T09:00:00+09:00",
                     "body_html": "in scope"}},
    )
    adapter = ZennSearchAdapter(http)
    rows = adapter.retrieve(PLAN, REQUEST)
    assert [row.text for row in rows] == ["in scope"]
    assert all("articles/one" not in url for url in http.calls)
    assert any("cutoff" in msg for msg in adapter.limitations)
