import json

import httpx
import pytest

from mate_ai import AsyncMate, Mate, MateAPIError, MateRateLimitError

OK = {"id": "resp_test", "object": "response", "status": "completed", "model": "auto",
      "output": [], "output_text": "Hello"}


def make(handler, **kw):
    return Mate(api_key="sk-mate-test", http_client=httpx.Client(transport=httpx.MockTransport(handler)), **kw)


def test_requires_api_key(monkeypatch):
    monkeypatch.delenv("MATE_API_KEY", raising=False)
    with pytest.raises(ValueError, match="API key is required"):
        Mate(api_key="")


def test_posts_responses_request():
    seen = {}

    def handler(req):
        seen["url"] = str(req.url); seen["auth"] = req.headers["authorization"]
        seen["body"] = json.loads(req.content)
        return httpx.Response(200, json=OK)

    r = make(handler).responses.create(model="auto", input="Hi")
    assert r["output_text"] == "Hello"
    assert seen["url"] == "https://ai-api.edgicode.com/v1/responses"
    assert seen["auth"] == "Bearer sk-mate-test"
    assert seen["body"] == {"model": "auto", "input": "Hi"}


def test_converts_api_errors():
    h = lambda req: httpx.Response(400, json={"error": {"message": "Bad request", "code": "invalid_request"}})
    with pytest.raises(MateAPIError) as e:
        make(h, max_retries=0).responses.create(model="auto", input="Hi")
    assert e.value.status == 400 and e.value.code == "invalid_request"


def test_retries_then_rate_limit(monkeypatch):
    monkeypatch.setattr("mate_ai._client.time.sleep", lambda s: None)
    calls = []
    def h(req):
        calls.append(1); return httpx.Response(429, json={"error": {"message": "slow down"}})
    with pytest.raises(MateRateLimitError):
        make(h, max_retries=2).responses.create(model="auto", input="Hi")
    assert len(calls) == 3


def test_streams_sse_events():
    sse = ('data: {"type":"response.output_text.delta","delta":"He"}\n\n'
           'data: {"type":"response.output_text.delta","delta":"llo"}\n\n'
           'data: [DONE]\n\n')
    h = lambda req: httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})
    events = list(make(h).responses.create(model="auto", input="Hi", stream=True))
    assert "".join(e["delta"] for e in events) == "Hello"


def test_retrieve_encodes_id():
    seen = {}
    def h(req):
        seen["path"] = req.url.raw_path.decode(); return httpx.Response(200, json=OK)
    make(h).responses.retrieve("resp/1")
    assert seen["path"] == "/v1/responses/resp%2F1"


async def test_async_client():
    h = lambda req: httpx.Response(200, json=OK)
    c = AsyncMate(api_key="sk-mate-test", http_client=httpx.AsyncClient(transport=httpx.MockTransport(h)))
    r = await c.responses.create(model="auto", input="Hi")
    assert r["output_text"] == "Hello"
    await c.close()
