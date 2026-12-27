# Changelog

## 1.1.0

- Runtime resources: `chat.completions.create`, `models.list`, `batches.create`, `batches.list`.
- Sync (`MateAI`) and async (`AsyncMateAI`) clients built on `httpx`.
- SSE streaming via `stream=True` yielding parsed chat completion chunk dicts.
- Automatic retries with exponential backoff and `Retry-After` support for `408`, `409`, `429`, `5xx`, timeouts, and connection errors.
- Typed exceptions: `MateError`, `MateAPIError`, `APIConnectionError`, `APITimeoutError`.
- PEP 561 typed package (`py.typed`).
