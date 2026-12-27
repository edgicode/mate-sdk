# edgicode-mate-ai

Official Python SDK for the Mate AI platform.

API host default: `https://ai-api.edgicode.com`; API key prefix: `sk-mate-`.

## Install

```bash
pip install edgicode-mate-ai
```

Python 3.9+ is required. Set `MATE_API_KEY=sk-mate-...` in your server-side environment.

## Quick start

```python
from mate_ai import MateAI

client = MateAI()  # reads MATE_API_KEY
completion = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "Explain AI to a beginner."}],
)
print(completion["choices"][0]["message"]["content"])
```

## Streaming

```python
from mate_ai import MateAI

client = MateAI()
stream = client.chat.completions.create(
    model="auto",
    messages=[{"role": "user", "content": "Explain AI briefly."}],
    stream=True,
)
for chunk in stream:
    delta = chunk["choices"][0]["delta"].get("content")
    if delta:
        print(delta, end="", flush=True)
```

## Async

```python
import asyncio
from mate_ai import AsyncMateAI

async def main() -> None:
    async with AsyncMateAI() as client:
        completion = await client.chat.completions.create(
            model="auto",
            messages=[{"role": "user", "content": "Hello!"}],
        )
        print(completion["choices"][0]["message"]["content"])

        models = await client.models.list()
        print([m["id"] for m in models["data"]])

asyncio.run(main())
```

## Resources

- `chat.completions.create(model=..., messages=..., stream=False, ...)` (`POST /v1/chat/completions`)
- `models.list()` (`GET /v1/models`)
- `batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window=..., metadata=...)` (`POST /v1/batches`)
- `batches.list()` (`GET /v1/batches`)

## Retries & Errors

- Automatic retries with exponential backoff and `Retry-After` handling cover HTTP `408`, `409`, `429`, `5xx`, timeouts, and connection errors (`max_retries=2` by default).
- Exceptions exported: `MateError`, `MateAPIError`, `APIConnectionError`, `APITimeoutError`.

## Security

Never place a secret `sk-mate-...` API key in client-side code, mobile app bundles, or public repositories. Keep keys in server-side environment variables or a secrets manager.

## Development

```bash
pip install -e ".[dev]"
mypy src
pytest
python -m build
```
