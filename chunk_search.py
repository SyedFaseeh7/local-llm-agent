import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy
import json

load_dotenv()

client = OpenAI(
    base_url=os.environ["BASE_URL"],
    api_key=os.environ["API_KEY"]
)


EMBED_MODEL = os.environ["EMBED_MODEL"]
KB_FOLDER = os.environ["KB_FOLDER"]
VECTOR_STORE_FILE = os.environ["VECTOR_STORE_FILE"]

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


# Step 2 - Create chunks of the document and store it in a list.
# This fn will take a document and create multiple chunks from it. One section = One chunk
def chunk_document(document):
    doc_chunks = [] # for storing multiple chunks of one document
    chunk_id = 0

    for part in document["text"].split("\n\n"):
        part = part.strip() # remove unnecessary white spaces.

        if part:
            doc_chunks.append(
                {
                "source": document["source"],
                "chunk_id":chunk_id,
                "text":part,
                }
            )
            chunk_id += 1

    return doc_chunks

def create_chunks():
    documents = load_documents()
    chunks = [] 

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks

# Step 3 - Add embeddings in the chunks
def add_embeddings(chunks):
    for chunk in chunks:
            embedding = get_embedding(chunk["text"])
            chunk["embedding"] = embedding # embedding of the content
    return chunks

# Step 3 - Semantic Search
def search(query,chunks,top_k=3):
    query_vector = get_embedding(query)
    results = []

    for chunk in chunks:
        score = cosine_similarity(chunk["embedding"],query_vector)
        results.append(
            {
                "score":score,
                "source":chunk["source"],
                "chunk_id":chunk["chunk_id"],
                "text":chunk["text"],
                "size":len(chunk["text"]),
            }
        )

    results.sort(key=lambda rec:rec["score"],reverse=True) # Sort based on similarity

    return results[:top_k] # Return top K matching result.

# Test method.
def test(user_query,chunks,top_k=3):
    print(f"\n User Query: {user_query}\n")

    results = search(user_query,chunks)

    for r in results:
        print(f"{r["score"]:.2f} - {r["source"]} - {r["size"]} characters")
        print(f"    {r["text"]}\n")

# Method to Save the chunks to vector file
def save_to_vector_store(chunks):
    with open(VECTOR_STORE_FILE,'w',encoding="utf-8") as f:
        json.dump(chunks,f,indent=4)

# Method to load data from the vector store
def load_vector_store():
    with open(VECTOR_STORE_FILE,'r',encoding="utf-8") as f:
        return json.load(f)

# Lets test
chunks = []

if os.path.exists(VECTOR_STORE_FILE):
    chunks = load_vector_store()
    print(f"Loaded {len(chunks)} chunks from the vector store file {VECTOR_STORE_FILE}")
else :
    chunks = create_chunks()
    chunks = add_embeddings(chunks)
    save_to_vector_store(chunks)
    print(f"Created and embedded {len(chunks)} chunks and saved to the vector store file {VECTOR_STORE_FILE}")

print(f"We have embedded {len(chunks)} chunks")

user_query = "What are the benefits of Maternity leave"
test(user_query,chunks,3)
