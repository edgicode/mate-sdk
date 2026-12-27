import { BaseClient } from "../client";
import {
  ChatCompletion,
  ChatCompletionChunk,
  ChatCompletionCreateParams,
  ChatCompletionCreateParamsNonStreaming,
  ChatCompletionCreateParamsStreaming,
  RequestOptions,
} from "../types";

export class ChatCompletions {
  constructor(private readonly client: BaseClient) {}

  create(
    params: ChatCompletionCreateParamsNonStreaming,
    options?: RequestOptions,
  ): Promise<ChatCompletion>;
  create(
    params: ChatCompletionCreateParamsStreaming,
    options?: RequestOptions,
  ): Promise<AsyncIterable<ChatCompletionChunk>>;
  create(
    params: ChatCompletionCreateParams,
    options?: RequestOptions,
  ): Promise<ChatCompletion | AsyncIterable<ChatCompletionChunk>>;
  async create(
    params: ChatCompletionCreateParams,
    options?: RequestOptions,
  ): Promise<ChatCompletion | AsyncIterable<ChatCompletionChunk>> {
    if (params.stream) {
      return this.client.requestStream<ChatCompletionChunk>(
        "POST",
        "/v1/chat/completions",
        params,
        options,
      );
    }
    return this.client.request<ChatCompletion>(
      "POST",
      "/v1/chat/completions",
      params,
      options,
    );
  }
}

export class Chat {
  readonly completions: ChatCompletions;

  constructor(client: BaseClient) {
    this.completions = new ChatCompletions(client);
  }
}
