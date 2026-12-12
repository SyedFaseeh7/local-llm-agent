import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy

load_dotenv()

client = OpenAI(
    base_url=os.environ["BASE_URL"],
    api_key=os.environ["API_KEY"]
)

EMBED_MODEL = os.environ["EMBED_MODEL"]
KB_FOLDER = os.environ["KB_FOLDER"]

def get_embedding(text):

    response = client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )

    return response.data[0].embedding
def cosine_similarity(A,B):
     dot_prod = numpy.dot(A,B)
     norm_a = numpy.linalg.norm(A) # magnitude of A
     norm_b = numpy.linalg.norm(B) # magnitude of B

     return dot_prod/(norm_a * norm_b)

# Step 1 - Load the documents to the KB.
def load_documents(folder=KB_FOLDER):
    documents = [] # Documents will be the Knowledge Base

    for filename in os.listdir(folder):
        if not filename.endswith(".txt"):
            continue

        path = os.path.join(folder,filename)
        with open(path,"r") as f:
            documents.append(
                {
                "source": filename,
                "text":f.read() # entire content
                }
            )

    return documents


# Step 2 - Add embeddings in the document
def add_embeddings(documents):
    for document in documents:
            embedding = get_embedding(document["text"])
            document["embedding"] = embedding # embedding of the content
    return documents

# Step 3 - Semantic Search
def search(query,documents,top_k=3):
    query_vector = get_embedding(query)
    results = []
    for document in documents:
        score = cosine_similarity(document["embedding"],query_vector)
        results.append(
            {
                "score":score,
                "source":document["source"],
                "text":document["text"],
                "size":len(document["text"]),
            }
        )

    results.sort(key=lambda rec:rec["score"],reverse=True) # Sort based on similarity

    return results[:top_k] # Return top K matching result.

# Test method.
def test(user_query,documents,top_k=3):
    print(f"\n User Query: {user_query}\n")

    results = search(user_query,documents)

    for r in results:
        print(f"{r["score"]:.2f} - {r["source"]} - {r["size"]} characters")

# Lets test
documents = load_documents()
documents = add_embeddings(documents)

print(f"We have embedded {len(documents)} documents")

user_query = "How many days i will get for maternity leave"
test(user_query,documents,3)