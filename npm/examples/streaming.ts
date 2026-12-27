import Mate from "mate-ai";
const client = new Mate({apiKey:process.env.MATE_API_KEY});
const events = await client.responses.create({model:"auto",input:"Write a poem about Kampala.",stream:true});
for await (const event of events) if(event.type==="response.output_text.delta") process.stdout.write(event.delta??"");
