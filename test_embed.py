import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.environ["BASE_URL"],
    api_key=os.environ["API_KEY"]
)

response = client.embeddings.create(
    model=os.environ["EMBED_MODEL"],
    input=["Our company provides 3 days off every week.","There will be three days leave every week","Apple is very healthy"]
)

# print(len(response.data[0].embedding)) # Embedding length

for i, embed in enumerate(response.data):
    print(f"Embedding {i} length: {len(embed.embedding)}")
    print(embed.embedding[:5])