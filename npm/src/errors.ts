export class MateError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "MateError";
  }
}

export class MateAPIError extends MateError {
  readonly status: number;
  readonly code?: string;
  readonly requestId?: string;
  readonly body?: unknown;

  constructor(options: {
    message: string;
    status: number;
    code?: string;
    requestId?: string;
    body?: unknown;
  }) {
    super(options.message);
    this.name = "MateAPIError";
    this.status = options.status;
    this.code = options.code;
    this.requestId = options.requestId;
    this.body = options.body;
  }
}

export class APIConnectionError extends MateError {
  override readonly cause?: unknown;

  constructor(message: string, cause?: unknown) {
    super(message);
    this.name = "APIConnectionError";
    this.cause = cause;
  }
}

export class APITimeoutError extends APIConnectionError {
  constructor(timeoutMs: number) {
    super(`Request timed out after ${timeoutMs}ms`);
    this.name = "APITimeoutError";
  }
}
