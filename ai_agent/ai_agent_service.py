from fastapi import FastAPI
from pydantic import BaseModel
import chromadb
import openai
from chromadb.config import Settings
from chromadb.api.embedding_functions import embedding_functions

app = FastAPI()
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_collection("protocol")

openai.api_key = "YOUR_OPENAI_API_KEY"


class TriageRequest(BaseModel):
    question: str


@app.post("/triage")
def triage(request: TriageRequest):
    results = collection.query(query_texts=[request.question], n_results=5)
    context = "\n\n".join([doc for doc in results["documents"][0]])
    prompt = f"Use the following protocol to answer the triage question:\n\n{context}\n\nQuestion: {request.question}\nAnswer:"
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo", messages=[{"role": "user", "content": prompt}]
    )
    answer = response.choices[0].message.content
    return {"answer": answer, "references": results["metadatas"][0]}


def store_chunks(chunks, persist_dir="chroma_db"):
    client = chromadb.Client(Settings(persist_directory=persist_dir))
    embed_fn = embedding_functions.OpenAIEmbeddingFunction(api_key=openai.api_key)
    collection = client.get_or_create_collection(
        "protocol", embedding_function=embed_fn
    )
    for idx, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk["content"]],
            metadatas=[chunk["metadata"]],
            ids=[f"chunk_{idx}"],
        )
    client.persist()
