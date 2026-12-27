# @edgicode/mate-ai

Official TypeScript/JavaScript SDK for the Mate AI platform (`https://ai-api.edgicode.com`).

## Install

```bash
npm install @edgicode/mate-ai
```

Requires Node.js 18+ (or any runtime with native `fetch`). Zero runtime dependencies.

## Setup

```bash
export MATE_API_KEY="sk-mate-..."
```

```ts
import MateAI from "@edgicode/mate-ai";

const mate = new MateAI({
  apiKey: process.env.MATE_API_KEY,
});
```

### Browser usage

Instantiating `MateAI` in a browser throws by default to protect your `sk-mate-...` API key. Always proxy requests through a backend. If you explicitly need browser instantiation:

```ts
const mate = new MateAI({
  apiKey: "sk-mate-...",
  dangerouslyAllowBrowser: true,
});
```

## Chat completions

```ts
const response = await mate.chat.completions.create({
  model: "openai/gpt-4o-mini",
  messages: [{ role: "user", content: "Ping" }],
});

console.log(response.choices[0]?.message.content);
```

## Streaming

```ts
const stream = await mate.chat.completions.create({
  model: "groq/llama-3.3-70b-versatile",
  messages: [{ role: "user", content: "Count to 5" }],
  stream: true,
});

for await (const chunk of stream) {
  process.stdout.write(chunk.choices[0]?.delta.content ?? "");
}
```

## Models

```ts
const { data } = await mate.models.list();
console.log(data.map((m) => m.id));
```

## Batches

```ts
const batch = await mate.batches.create({
  input_file_id: "file_123",
  endpoint: "/v1/chat/completions",
  completion_window: "24h",
});

const batches = await mate.batches.list();
```

## Error handling

```ts
import MateAI, { MateAPIError, APITimeoutError } from "@edgicode/mate-ai";

try {
  await mate.chat.completions.create({
    model: "openai/gpt-4o-mini",
    messages: [{ role: "user", content: "Hello" }],
  });
} catch (err) {
  if (err instanceof MateAPIError) {
    console.error(err.status, err.code, err.requestId, err.message);
  } else if (err instanceof APITimeoutError) {
    console.error("Timed out:", err.message);
  }
}
```

## Build & publish

```bash
npm install
npm run typecheck
npm run build
npm publish --access public
```
