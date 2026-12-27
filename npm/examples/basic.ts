import Mate from "mate-ai";
const client = new Mate({apiKey:process.env.MATE_API_KEY});
const response = await client.responses.create({model:"auto",input:"Explain AI to a beginner."});
console.log(response.output_text);
