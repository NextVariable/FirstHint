import json
from urllib.parse import parse_qs, urlsplit

import pytest

from sourceglint.connectors._http import HttpResponse, HttpTransientError
from sourceglint.connectors.cn_developers import JuejinAdapter, V2EXAdapter
from sourceglint.normalization import normalize_raw
from sourceglint.pipeline.adapters import AdapterInvalidResponse, AdapterRateLimited

PLAN = {"time_window": {"start": "2026-12-01T00:00:00Z", "end": "2026-12-02T00:00:00Z"}}
REQUEST = {"query": "Codex", "retrieved_at": "2026-12-28T00:00:00Z", "query_language": "zh"}
ARTICLE = {"article_id": "222", "ctime": "1796119962", "title": "Codex 使用记录",
           "brief_content": "审批需要回到桌面。", "digg_count": 4, "comment_count": 3}
TOPIC = {"id": 125, "created": 1796119962, "title": "Codex 测试", "member": {"username": "tester"},
         "content": "我用手机确认任务。", "deleted": 0, "replies": 12}


class PublicHttp:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def request(self, url, **kwargs):
        self.calls.append((url, kwargs))
        assert "headers" not in kwargs and kwargs["timeout"] <= 10 and kwargs["max_bytes"]
        payload = next(self.responses)
        if isinstance(payload, Exception):
            raise payload
        return HttpResponse(status=200, body=json.dumps(payload).encode(), url=url)


def hits(*ids):
    return {"hits": [{"_source": {"id": key, "title": "Codex indexed", "content": "Stale",
                                  "created": "2026-12-01", "replies": 1}} for key in ids]}


def test_juejin_filters_before_limit_and_uses_created_date():
    items = [
        {**ARTICLE, "ctime": "0", "mtime": 1796119962},
        {**ARTICLE, "article_id": "../x"},
        {**ARTICLE, "ctime": "1796300000"},
        {**ARTICLE, "visible_level": 1},
        {**ARTICLE, "title": "Cooking"},
        ARTICLE, ARTICLE,
    ]
    http = PublicHttp({"err_no": 0, "data": [
        {"result_model": {"article_info": item, "author_user_info": {"user_name": "tester"}}} for item in items
    ]})
    (row,) = JuejinAdapter(http).retrieve(PLAN, REQUEST)
    assert row.url == "https://juejin.cn/post/222"
    assert row.text == ARTICLE["brief_content"]
    assert row.author == "tester" and row.published_at == "2026-12-01T10:12:42Z"
    assert row.raw_metadata["text_source"] == "brief_content"
    assert row.engagement == {"likes": 4, "comments": 3}
    assert http.calls[0][1]["method"] == "POST" and http.calls[0][1]["json_data"]["key_word"] == "Codex"
    assert normalize_raw(row, as_of=REQUEST["retrieved_at"])["source"] == "juejin"


def test_v2ex_index_only_discovers_ids_and_public_api_supplies_evidence():
    http = PublicHttp(hits("2?x=3", 125, 125, 126, 127), [TOPIC], [{**TOPIC, "id": 126, "deleted": 1}])
    (row,) = V2EXAdapter(http).retrieve(PLAN, REQUEST)
    assert row.url == "https://www.v2ex.com/t/125" and row.text == TOPIC["content"]
    assert row.author == "tester" and row.engagement == {"comments": 12}
    assert row.raw_metadata["discovery"] == "sov2ex"
    assert normalize_raw(row, as_of=REQUEST["retrieved_at"])["source"] == "v2ex"
    search = parse_qs(urlsplit(http.calls[0][0]).query)
    assert search["gte"] == ["1796083200"] and search["lte"] == ["1796169600"]
    assert [u for u, _ in http.calls[1:]] == [
        "https://www.v2ex.com/api/topics/show.json?id=125",
        "https://www.v2ex.com/api/topics/show.json?id=126",
    ]


@pytest.mark.parametrize("topic", [
    {**TOPIC, "id": 124}, {**TOPIC, "created": None},
    {**TOPIC, "created": 1796300000}, {**TOPIC, "title": "Cooking"},
])
def test_v2ex_does_not_substitute_index_when_original_fails_validation(topic):
    assert V2EXAdapter(PublicHttp(hits(125), [topic])).retrieve(PLAN, REQUEST) == []


def test_v2ex_keeps_confirmed_topics_on_rate_limit():
    http = PublicHttp(hits(125, 126), [TOPIC], HttpTransientError(429, "https://www.v2ex.com"))
    adapter = V2EXAdapter(http)
    (row,) = adapter.retrieve(PLAN, REQUEST)
    assert row.url.endswith("/125")
    assert "AdapterRateLimited" in adapter.limitations[0]


@pytest.mark.parametrize("adapter", [JuejinAdapter, V2EXAdapter])
def test_public_api_rejections_are_not_successful_empty_results(adapter):
    with pytest.raises(AdapterInvalidResponse):
        adapter(PublicHttp({"err_no": 2, "data": []})).retrieve(PLAN, REQUEST)
    with pytest.raises(AdapterRateLimited):
        adapter(PublicHttp(HttpTransientError(429, "https://example.com"))).retrieve(PLAN, REQUEST)
