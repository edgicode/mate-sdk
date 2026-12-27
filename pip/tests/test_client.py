import httpx
import pytest
import respx

from mate_ai import (
    APITimeoutError,
    AsyncMateAI,
    MateAI,
    MateAPIError,
    MateError,
)


def test_missing_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MATE_API_KEY", raising=False)
    with pytest.raises(MateError, match="Missing API key"):
        MateAI()


@respx.mock
def test_chat_completions_create() -> None:
    route = respx.post("https://ai-api.edgicode.com/v1/chat/completions").mock(
        return_value=httpx.Response(
            200,
            json={
                "id": "chatcmpl_1",
                "object": "chat.completion",
                "choices": [
                    {"index": 0, "message": {"role": "assistant", "content": "Hello!"}, "finish_reason": "stop"}
                ],
            },
        )
    )
    with MateAI(api_key="sk-mate-test") as client:
        res = client.chat.completions.create(
            model="auto",
            messages=[{"role": "user", "content": "Hi"}],
        )
    assert route.called
    assert res["choices"][0]["message"]["content"] == "Hello!"
    assert route.calls.last.request.headers["Authorization"] == "Bearer sk-mate-test"


@respx.mock
def test_chat_completions_stream() -> None:
    sse = (
        'data: {"id":"1","choices":[{"delta":{"content":"Hi "}}]}\n\n'
        ': keepalive\n\n'
        'data: {"id":"1","choices":[{"delta":{"content":"there"}}]}\n\n'
        'data: [DONE]\n\n'
    )
    respx.post("https://ai-api.edgicode.com/v1/chat/completions").mock(
        return_value=httpx.Response(200, text=sse, headers={"Content-Type": "text/event-stream"})
    )
    with MateAI(api_key="sk-mate-test") as client:
        chunks = list(
            client.chat.completions.create(
                model="auto",
                messages=[{"role": "user", "content": "Hi"}],
                stream=True,
            )
        )
    assert "".join(c["choices"][0]["delta"]["content"] for c in chunks) == "Hi there"


@respx.mock
def test_models_and_batches() -> None:
    respx.get("https://ai-api.edgicode.com/v1/models").mock(
        return_value=httpx.Response(200, json={"object": "list", "data": [{"id": "auto"}]})
    )
    respx.post("https://ai-api.edgicode.com/v1/batches").mock(
        return_value=httpx.Response(200, json={"id": "batch_1", "status": "validating"})
    )
    respx.get("https://ai-api.edgicode.com/v1/batches").mock(
        return_value=httpx.Response(200, json={"object": "list", "data": [{"id": "batch_1"}]})
    )
    with MateAI(api_key="sk-mate-test") as client:
        assert client.models.list()["data"][0]["id"] == "auto"
        created = client.batches.create(input_file_id="file_123")
        assert created["id"] == "batch_1"
        assert len(client.batches.list()["data"]) == 1


@respx.mock
def test_retry_on_429_and_api_error() -> None:
    respx.get("https://ai-api.edgicode.com/v1/models").mock(
        side_effect=[
            httpx.Response(429, headers={"Retry-After": "0"}, json={"error": {"message": "Slow down"}}),
            httpx.Response(200, json={"object": "list", "data": []}),
        ]
    )
    with MateAI(api_key="sk-mate-test", max_retries=1) as client:
        assert client.models.list()["object"] == "list"

    respx.get("https://ai-api.edgicode.com/v1/models").mock(
        return_value=httpx.Response(
            401,
            headers={"x-request-id": "req_abc"},
            json={"error": {"message": "Invalid key", "code": "invalid_api_key"}},
        )
    )
    with MateAI(api_key="sk-mate-bad", max_retries=0) as client:
        with pytest.raises(MateAPIError) as exc_info:
            client.models.list()
    assert exc_info.value.status == 401
    assert exc_info.value.code == "invalid_api_key"
    assert exc_info.value.request_id == "req_abc"


@respx.mock
def test_timeout_error() -> None:
    respx.get("https://ai-api.edgicode.com/v1/models").mock(
        side_effect=httpx.ReadTimeout("timed out")
    )
    with MateAI(api_key="sk-mate-test", timeout=0.1, max_retries=0) as client:
        with pytest.raises(APITimeoutError):
            client.models.list()


@pytest.mark.asyncio
@respx.mock
async def test_async_client() -> None:
    respx.get("https://ai-api.edgicode.com/v1/models").mock(
        return_value=httpx.Response(200, json={"object": "list", "data": [{"id": "auto"}]})
    )
    sse = 'data: {"choices":[{"delta":{"content":"async"}}]}\n\ndata: [DONE]\n\n'
    respx.post("https://ai-api.edgicode.com/v1/chat/completions").mock(
        return_value=httpx.Response(200, text=sse, headers={"Content-Type": "text/event-stream"})
    )
    async with AsyncMateAI(api_key="sk-mate-test") as client:
        assert (await client.models.list())["data"][0]["id"] == "auto"
        stream = await client.chat.completions.create(
            model="auto",
            messages=[{"role": "user", "content": "Hi"}],
            stream=True,
        )
        chunks = [c async for c in stream]
    assert chunks[0]["choices"][0]["delta"]["content"] == "async"
