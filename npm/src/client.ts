import {
  APIConnectionError,
  APITimeoutError,
  MateAPIError,
  MateError,
} from "./errors";
import { parseSSEStream } from "./streaming";
import { MateClientOptions, RequestOptions } from "./types";

const DEFAULT_BASE_URL = "https://ai-api.edgicode.com";
const DEFAULT_TIMEOUT_MS = 60_000;
const DEFAULT_MAX_RETRIES = 2;

function isBrowser(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof window.document !== "undefined"
  );
}

function readEnv(name: string): string | undefined {
  const proc = (
    globalThis as { process?: { env?: Record<string, string | undefined> } }
  ).process;
  return proc?.env?.[name];
}

function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  return new Promise((resolve, reject) => {
    if (signal?.aborted) {
      reject(new APIConnectionError("Request aborted"));
      return;
    }
    const timer = setTimeout(() => {
      signal?.removeEventListener("abort", onAbort);
      resolve();
    }, ms);
    const onAbort = () => {
      clearTimeout(timer);
      reject(new APIConnectionError("Request aborted"));
    };
    signal?.addEventListener("abort", onAbort, { once: true });
  });
}

function shouldRetryStatus(status: number): boolean {
  return status === 408 || status === 409 || status === 429 || status >= 500;
}

function retryDelayMs(attempt: number, retryAfterHeader: string | null): number {
  if (retryAfterHeader) {
    const seconds = Number(retryAfterHeader);
    if (!Number.isNaN(seconds) && seconds >= 0) {
      return Math.min(seconds * 1000, 30_000);
    }
    const dateMs = Date.parse(retryAfterHeader);
    if (!Number.isNaN(dateMs)) {
      return Math.min(Math.max(dateMs - Date.now(), 0), 30_000);
    }
  }
  const base = Math.min(500 * 2 ** attempt, 8_000);
  return base + Math.floor(Math.random() * 250);
}

export class BaseClient {
  protected readonly apiKey: string;
  protected readonly baseURL: string;
  protected readonly timeout: number;
  protected readonly maxRetries: number;
  protected readonly defaultHeaders: Record<string, string>;
  protected readonly fetchImpl: typeof fetch;

  constructor(options: MateClientOptions = {}) {
    if (isBrowser() && !options.dangerouslyAllowBrowser) {
      throw new MateError(
        "MateAI cannot be used in a browser environment by default because it exposes your sk-mate-... API key. Call MateAI from a server, or pass dangerouslyAllowBrowser: true to override.",
      );
    }

    const apiKey = options.apiKey ?? readEnv("MATE_API_KEY");
    if (!apiKey) {
      throw new MateError(
        "Missing API key. Pass { apiKey: 'sk-mate-...' } or set the MATE_API_KEY environment variable.",
      );
    }

    const fetchImpl = options.fetch ?? globalThis.fetch;
    if (typeof fetchImpl !== "function") {
      throw new MateError(
        "No fetch implementation found. Use Node 18+ or pass a custom fetch function.",
      );
    }

    this.apiKey = apiKey;
    this.baseURL = (options.baseURL ?? DEFAULT_BASE_URL).replace(/\/+$/, "");
    this.timeout = options.timeout ?? DEFAULT_TIMEOUT_MS;
    this.maxRetries = options.maxRetries ?? DEFAULT_MAX_RETRIES;
    this.defaultHeaders = options.defaultHeaders ?? {};
    this.fetchImpl = fetchImpl;
  }

  async request<T>(
    method: string,
    path: string,
    body?: unknown,
    options?: RequestOptions,
  ): Promise<T> {
    const response = await this.fetchWithRetry(method, path, body, options, false);
    if (response.status === 204) {
      return undefined as T;
    }
    const text = await response.text();
    if (!text) {
      return undefined as T;
    }
    return JSON.parse(text) as T;
  }

  async requestStream<T>(
    method: string,
    path: string,
    body: unknown,
    options?: RequestOptions,
  ): Promise<AsyncIterable<T>> {
    const response = await this.fetchWithRetry(method, path, body, options, true);
    if (!response.body) {
      throw new MateError("Streaming response did not include a readable body.");
    }
    return parseSSEStream<T>(response.body, options?.signal);
  }

  private async fetchWithRetry(
    method: string,
    path: string,
    body: unknown,
    options: RequestOptions | undefined,
    isStream: boolean,
  ): Promise<Response> {
    const url = `${this.baseURL}${path.startsWith("/") ? path : `/${path}`}`;
    const timeout = options?.timeout ?? this.timeout;
    const maxRetries = options?.maxRetries ?? this.maxRetries;

    const headers: Record<string, string> = {
      Authorization: `Bearer ${this.apiKey}`,
      Accept: isStream ? "text/event-stream" : "application/json",
      ...this.defaultHeaders,
      ...options?.headers,
    };

    if (body !== undefined) {
      headers["Content-Type"] = "application/json";
    }

    const payload = body !== undefined ? JSON.stringify(body) : undefined;

    for (let attempt = 0; attempt <= maxRetries; attempt++) {
      const controller = new AbortController();
      let timedOut = false;

      const onExternalAbort = () => controller.abort();
      if (options?.signal) {
        if (options.signal.aborted) {
          throw new APIConnectionError("Request aborted");
        }
        options.signal.addEventListener("abort", onExternalAbort, { once: true });
      }

      const timer = setTimeout(() => {
        timedOut = true;
        controller.abort();
      }, timeout);

      try {
        const response = await this.fetchImpl(url, {
          method,
          headers,
          body: payload,
          signal: controller.signal,
        });

        clearTimeout(timer);
        options?.signal?.removeEventListener("abort", onExternalAbort);

        if (response.ok) {
          return response;
        }

        const retryAfter = response.headers.get("retry-after");
        if (attempt < maxRetries && shouldRetryStatus(response.status)) {
          await sleep(retryDelayMs(attempt, retryAfter), options?.signal);
          continue;
        }

        throw await this.buildAPIError(response);
      } catch (err) {
        clearTimeout(timer);
        options?.signal?.removeEventListener("abort", onExternalAbort);

        if (err instanceof MateAPIError) {
          throw err;
        }

        if (timedOut) {
          if (attempt < maxRetries) {
            await sleep(retryDelayMs(attempt, null), options?.signal);
            continue;
          }
          throw new APITimeoutError(timeout);
        }

        if (options?.signal?.aborted) {
          throw new APIConnectionError("Request aborted", err);
        }

        if (attempt < maxRetries) {
          await sleep(retryDelayMs(attempt, null), options?.signal);
          continue;
        }

        throw new APIConnectionError(
          err instanceof Error ? err.message : "Network request failed",
          err,
        );
      }
    }

    throw new APIConnectionError("Request failed after maximum retries");
  }

  private async buildAPIError(response: Response): Promise<MateAPIError> {
    const requestId =
      response.headers.get("x-request-id") ??
      response.headers.get("request-id") ??
      undefined;

    let body: unknown;
    let message = `Request failed with status ${response.status}`;
    let code: string | undefined;

    const text = await response.text().catch(() => "");
    if (text) {
      try {
        body = JSON.parse(text);
        if (typeof body === "object" && body !== null) {
          const obj = body as {
            error?: { message?: string; code?: string };
            message?: string;
            code?: string;
          };
          message = obj.error?.message ?? obj.message ?? message;
          code = obj.error?.code ?? obj.code;
        }
      } catch {
        message = text;
      }
    }

    return new MateAPIError({
      message,
      status: response.status,
      code,
      requestId,
      body,
    });
  }
}
