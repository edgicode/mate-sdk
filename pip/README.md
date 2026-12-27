# mate-ai (Python)

Python SDK for Edgicode Mate AI Platform. API host default: `https://ai-api.edgicode.com`; API key prefix: `sk-mate-`.

## Install

```bash
pip install edgicode-mate-ai
```

Python 3.9+ is required. Set `MATE_API_KEY=sk-mate-...` in your server environment. Optional `MATE_BASE_URL` changes the API origin.

## Quick start

```python
from mate_ai import Mate

client = Mate()  # reads MATE_API_KEY
response = client.responses.create(model="auto", input="Explain AI to a beginner.")
print(response["output_text"])
```

## Streaming

```python
for event in client.responses.create(model="auto", input="Explain AI", stream=True):
    if event["type"] == "response.output_text.delta":
        print(event.get("delta", ""), end="")
```

## Async

```python
from mate_ai import AsyncMate

async with AsyncMate() as client:
    r = await client.responses.create(model="auto", input="Hi")
    stream = await client.responses.create(model="auto", input="Hi", stream=True)
    async for event in stream:
        ...
```

## Options

Client: `api_key`, `base_url`, `timeout` (seconds, default 60), `max_retries` (default 2), `default_headers`, `http_client` (custom `httpx.Client`/`AsyncClient`).
Per request: `headers`, `timeout`, `max_retries`, `idempotency_key`. Any other keyword (instructions, temperature, tools, …) is sent in the body.
`responses.retrieve(response_id)` fetches `/v1/responses/{response_id}`.

Retries cover 408, 409, 429, 500, 502, 503, 504 and connection failures (honoring `Retry-After`); streams are not retried.

Errors: `MateError`, `MateAPIError`, `MateRateLimitError`, `MateConnectionError`, `MateTimeoutError`.

## Security

Never ship a secret `sk-mate` key in client-side code or public repositories.

## Development

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m build
```
