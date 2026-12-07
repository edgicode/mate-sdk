import { MateClient } from "./client.js";
import { Responses } from "./resources/responses.js";
import type { MateClientOptions } from "./types.js";
export class Mate extends MateClient { readonly responses:Responses; constructor(options:MateClientOptions={}){super(options);this.responses=new Responses(this);} }
export default Mate;
export { MateClient } from "./client.js";
export { Responses } from "./resources/responses.js";
export * from "./errors.js";
export * from "./types.js";
