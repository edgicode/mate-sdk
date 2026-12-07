import os

from mate_ai import Mate

client = Mate(api_key=os.environ["MATE_API_KEY"])
response = client.responses.create(model="auto", input="Explain AI to a beginner.")
print(response["output_text"])

for event in client.responses.create(model="auto", input="Explain AI", stream=True):
    if event.get("type") == "response.output_text.delta":
        print(event.get("delta", ""), end="", flush=True)
