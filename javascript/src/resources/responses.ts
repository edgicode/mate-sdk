import type { MateClient } from "../client.js";
import type { MateResponse, ResponsesCreateParams, ResponseStreamEvent, RequestOptions } from "../types.js";
export class Responses { constructor(private readonly client:MateClient){}
 create(params:ResponsesCreateParams&{stream:true},options?:RequestOptions):Promise<AsyncIterable<ResponseStreamEvent>>;
 create(params:ResponsesCreateParams&{stream?:false},options?:RequestOptions):Promise<MateResponse>;
 create(params:ResponsesCreateParams,options?:RequestOptions):Promise<MateResponse|AsyncIterable<ResponseStreamEvent>>;
 create(params:ResponsesCreateParams,options:RequestOptions={}):Promise<MateResponse|AsyncIterable<ResponseStreamEvent>>{if(params.stream)return this.client.stream("/v1/responses",params,options);return this.client.request<MateResponse>("/v1/responses",{method:"POST",body:JSON.stringify(params)},options);}
 retrieve(id:string,options?:RequestOptions):Promise<MateResponse>{return this.client.request<MateResponse>(`/v1/responses/${encodeURIComponent(id)}`,{method:"GET"},options);}
}
