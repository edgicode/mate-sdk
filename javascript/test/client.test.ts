import {describe,it,expect,vi} from "vitest";
import Mate from "../src/index.js";
import {MateAPIError} from "../src/errors.js";
describe("Mate SDK",()=>{
 it("requires API key",()=>expect(()=>new Mate({apiKey:""})).toThrow(/API key is required/));
 it("posts a Responses request",async()=>{const fetchMock=vi.fn().mockResolvedValue(new Response(JSON.stringify({id:"resp_test",object:"response",status:"completed",model:"auto",output:[],output_text:"Hello"}),{status:200}));const client=new Mate({apiKey:"sk-mate-test",fetch:fetchMock});const result=await client.responses.create({model:"auto",input:"Hi"});expect(result.output_text).toBe("Hello");expect(fetchMock).toHaveBeenCalledWith("https://ai-api.edgicode.com/v1/responses",expect.objectContaining({method:"POST"}));const h=fetchMock.mock.calls[0][1].headers as Headers;expect(h.get("Authorization")).toBe("Bearer sk-mate-test");});
 it("converts API errors",async()=>{const f=vi.fn().mockResolvedValue(new Response(JSON.stringify({error:{message:"Bad request",code:"invalid_request"}}),{status:400}));const c=new Mate({apiKey:"sk-mate-test",fetch:f,maxRetries:0});await expect(c.responses.create({model:"auto",input:"Hi"})).rejects.toBeInstanceOf(MateAPIError);});
});
