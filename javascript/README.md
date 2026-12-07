# mate-ai

JavaScript/TypeScript SDK foundation for Edgicode Mate AI Platform. API host default: `https://ai-api.edgicode.com`; API key prefix: `sk-mate-`. SDK communicates with Mate endpoints; the backend must implement these API contracts.

## Install

```bash
npm install @edgicode/mate-ai
```

Node.js 18+ is required. Set `MATE_API_KEY=sk-mate-...` in server-side environment. Optional `MATE_BASE_URL` changes API origin.

## Quick start

```ts
import Mate from "mate-ai";
const client = new Mate({ apiKey: process.env.MATE_API_KEY });
const response = await client.responses.create({
  model: "auto",
  input: "You are a helpful AI assistant. Explain AI to a beginner."
});
console.log(response.output_text);
```

## Streaming

```ts
const events = await client.responses.create({ model:"auto", input:"Explain AI", stream:true });
for await (const event of events) {
  if (event.type === "response.output_text.delta") process.stdout.write(event.delta ?? "");
}
```

## Responses interface

`responses.create(params, options?)` accepts model, input, instructions, temperature, top_p, max_output_tokens, metadata, tools, tool_choice, parallel_tool_calls, previous_response_id, store, stream, and user. Type definitions are exported. `responses.retrieve(responseId, options?)` fetches an existing response at `/v1/responses/{response_id}`.

Request options: `headers`, `signal`, `timeout` (ms), `maxRetries`, `idempotencyKey`. Client options: `apiKey`, `baseURL`, `timeout` (default 60000), `maxRetries` (default 2), `defaultHeaders`, and custom `fetch`. Retry behavior for regular JSON calls covers 408, 409, 429, 500, 502, 503, 504 and connection failures; streams are not auto-retried.

Errors exported: `MateError`, `MateAPIError`, `MateRateLimitError`, `MateConnectionError`, `MateTimeoutError`.

## Security

Never place a secret `sk-mate` key in browser/client-side bundles, public repositories, or mobile app code. Keep keys server-side or in a secrets manager. The SDK does not persist credentials. Use the Mate dashboard to rotate or revoke credentials.

## Development

```bash
npm install
npm run typecheck
npm test
npm run build
```

This SDK currently targets the OpenAI-style Responses API shape and SSE event convention. Mate backend endpoint and feature availability remain platform-owned.
