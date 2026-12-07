import os
from dotenv import load_dotenv
from openai import OpenAI
import numpy

load_dotenv()

client = OpenAI(
    base_url=os.environ["BASE_URL"],
    api_key=os.environ["API_KEY"]
)

def get_embedding(text):
    response = client.embeddings.create(
        model=os.environ["EMBED_MODEL"],
        input=text
    )

    return response.data[0].embedding

# Cosine similiarity - with this we calculate the similiarity between two vectors.
# cosine_similarity = (A.B)/|A|*|B|
def cosine_similarity(A,B):
    dot_prod = numpy.dot(A,B)
    norm_a = numpy.linalg.norm(A) # magnitude(length) of A
    norm_b = numpy.linalg.norm(B) # magnitude(length) of B

    return dot_prod/(norm_a * norm_b)

text_1 = "The company provides three days off every week"
text_2 = "Our company has a three days of leave per week"
text_3= "Apple is very healthy fruit"

embedding1 = get_embedding(text_1)
embedding2 = get_embedding(text_2)
embedding3 = get_embedding(text_3)

similarity12 = cosine_similarity(embedding1,embedding2)
similarity13 = cosine_similarity(embedding1,embedding3)

print("Similarity between text1 and text2:",f"{similarity12:.2f}")
print("Similarity between text1 and text3:",f"{similarity13:.2f}")

# Semantic search example.