import { BaseClient } from "./client";
import { Batches } from "./resources/batches";
import { Chat } from "./resources/chat";
import { Models } from "./resources/models";
import { MateClientOptions } from "./types";

export class MateAI extends BaseClient {
  readonly chat: Chat;
  readonly models: Models;
  readonly batches: Batches;

  constructor(options: MateClientOptions = {}) {
    super(options);
    this.chat = new Chat(this);
    this.models = new Models(this);
    this.batches = new Batches(this);
  }
}

export default MateAI;

export {
  APIConnectionError,
  APITimeoutError,
  MateAPIError,
  MateError,
} from "./errors";

export type {
  Batch,
  BatchCreateParams,
  BatchListResponse,
  BatchStatus,
  ChatCompletion,
  ChatCompletionChoice,
  ChatCompletionChunk,
  ChatCompletionChunkChoice,
  ChatCompletionCreateParams,
  ChatCompletionCreateParamsBase,
  ChatCompletionCreateParamsNonStreaming,
  ChatCompletionCreateParamsStreaming,
  ChatMessage,
  ChatRole,
  MateClientOptions,
  Model,
  ModelListResponse,
  RequestOptions,
  TokenUsage,
} from "./types";
