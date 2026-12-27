export type JsonPrimitive = string | number | boolean | null;
export type JsonValue = JsonPrimitive | JsonValue[] | { [key: string]: JsonValue };
export type InputContent = { type: "input_text"; text: string } | { type: "input_image"; image_url?: string; file_id?: string; detail?: "auto" | "low" | "high" } | { type: "input_audio"; data: string; format: "mp3" | "wav" };
export type MessageInput = string | { role: "system" | "developer" | "user" | "assistant"; content: string | InputContent[] };
export type ResponseInput = string | MessageInput[];
export interface ToolDefinition { type: "function" | "web_search" | "file_search" | string; name?: string; description?: string; parameters?: Record<string, JsonValue>; [key: string]: unknown; }
export interface ResponsesCreateParams { model: string; input: ResponseInput; instructions?: string; temperature?: number; top_p?: number; max_output_tokens?: number; metadata?: Record<string,string>; tools?: ToolDefinition[]; tool_choice?: "auto" | "none" | "required" | JsonValue; parallel_tool_calls?: boolean; previous_response_id?: string; store?: boolean; stream?: boolean; user?: string; [key: string]: unknown; }
export interface OutputTextContent { type: "output_text"; text: string; annotations?: JsonValue[]; }
export interface OutputMessage { id?: string; type: "message"; role: "assistant"; status?: string; content: Array<OutputTextContent | Record<string,unknown>>; }
export interface FunctionCallOutput { type: "function_call"; id?: string; call_id: string; name: string; arguments: string; status?: string; }
export type ResponseOutputItem = OutputMessage | FunctionCallOutput | Record<string,unknown>;
export interface ResponseUsage { input_tokens?: number; output_tokens?: number; total_tokens?: number; input_tokens_details?: Record<string,number>; output_tokens_details?: Record<string,number>; }
export interface MateResponse { id: string; object: string; created_at?: number; status: string; model: string; output: ResponseOutputItem[]; output_text: string; error?: MateErrorBody | null; usage?: ResponseUsage; [key:string]: unknown; }
export interface MateErrorBody { message: string; type?: string; code?: string; param?: string | null; }
export interface ResponseStreamEvent { type: string; sequence_number?: number; response?: Partial<MateResponse>; delta?: string; item?: Record<string,unknown>; [key:string]: unknown; }
export interface RequestOptions { headers?: Record<string,string>; signal?: AbortSignal; timeout?: number; maxRetries?: number; idempotencyKey?: string; }
export interface MateClientOptions { apiKey?: string; baseURL?: string; timeout?: number; maxRetries?: number; defaultHeaders?: Record<string,string>; fetch?: typeof fetch; }
