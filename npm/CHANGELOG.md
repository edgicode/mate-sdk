# Changelog

## 1.1.0

- Runtime resources: `chat.completions.create`, `models.list`, `batches.create`, `batches.list`.
- SSE streaming via `stream: true` returning an `AsyncIterable<ChatCompletionChunk>`.
- Browser instantiation blocked by default unless `dangerouslyAllowBrowser: true` is passed.
- Automatic retries with backoff and `Retry-After` support for `408`, `409`, `429`, `5xx`, timeouts, and connection errors.
- Typed errors: `MateError`, `MateAPIError`, `APIConnectionError`, `APITimeoutError`.
- Dual ESM/CJS build with TypeScript declarations and zero runtime dependencies.
