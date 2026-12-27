import { BaseClient } from "../client";
import { ModelListResponse, RequestOptions } from "../types";

export class Models {
  constructor(private readonly client: BaseClient) {}

  list(options?: RequestOptions): Promise<ModelListResponse> {
    return this.client.request<ModelListResponse>("GET", "/v1/models", undefined, options);
  }
}
