import { MateError } from "./errors";

export async function* parseSSEStream<T>(
  body: ReadableStream<Uint8Array>,
  signal?: AbortSignal,
): AsyncGenerator<T, void, unknown> {
  const reader = body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  try {
    while (true) {
      if (signal?.aborted) {
        await reader.cancel();
        return;
      }

      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });

      const events = buffer.split(/\r?\n\r?\n/);
      buffer = events.pop() ?? "";

      for (const rawEvent of events) {
        const parsed = parseEvent<T>(rawEvent);
        if (parsed === DONE) return;
        if (parsed !== null) yield parsed;
      }
    }

    buffer += decoder.decode();
    if (buffer.trim()) {
      const parsed = parseEvent<T>(buffer);
      if (parsed !== DONE && parsed !== null) yield parsed;
    }
  } finally {
    reader.releaseLock();
  }
}

const DONE = Symbol("SSE_DONE");

function parseEvent<T>(rawEvent: string): T | typeof DONE | null {
  const dataLines: string[] = [];

  for (const line of rawEvent.split(/\r?\n/)) {
    if (!line || line.startsWith(":")) continue;
    if (line.startsWith("data:")) {
      dataLines.push(line.slice(5).trimStart());
    }
  }

  if (dataLines.length === 0) return null;

  const data = dataLines.join("\n");
  if (data === "[DONE]") return DONE;

  try {
    return JSON.parse(data) as T;
  } catch (err) {
    throw new MateError(
      `Failed to parse SSE JSON chunk: ${err instanceof Error ? err.message : String(err)}`,
    );
  }
}
