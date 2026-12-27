import { BaseClient } from "../client";
import { Batch, BatchCreateParams, BatchListResponse, RequestOptions } from "../types";

export class Batches {
  constructor(private readonly client: BaseClient) {}

  create(params: BatchCreateParams, options?: RequestOptions): Promise<Batch> {
    return this.client.request<Batch>("POST", "/v1/batches", params, options);
  }

  list(options?: RequestOptions): Promise<BatchListResponse> {
    return this.client.request<BatchListResponse>("GET", "/v1/batches", undefined, options);
  }
}
