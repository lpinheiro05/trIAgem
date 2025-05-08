import fitz  # PyMuPDF
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


# 1. Extract text from PDF
def extract_chunks(pdf_path):
    doc = fitz.open(pdf_path)
    chunks = []
    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()
        if text.strip():
            chunks.append({"content": text, "metadata": {"page": page_num + 1}})
    return chunks


# 2. Store in ChromaDB
def store_chunks(chunks, persist_dir="chroma_db"):
    # Initialize ChromaDB client with persistent storage
    client = chromadb.PersistentClient(path=persist_dir)

    # Set up the embedding function
    embed_fn = embedding_functions.OpenAIEmbeddingFunction(api_key=OPENAI_API_KEY)

    # Get or create the collection
    collection = client.get_or_create_collection(
        name="protocol", embedding_function=embed_fn
    )

    print(f"\nStoring {len(chunks)} chunks in the database...")

    for idx, chunk in enumerate(chunks):
        collection.add(
            documents=[chunk["content"]],
            metadatas=[chunk["metadata"]],
            ids=[f"chunk_{idx}"],
        )

    # Verify the data was stored
    print(f"Number of items in collection: {collection.count()}")


if __name__ == "__main__":
    pdf_path = "protocol.pdf"  # <-- Change this to your PDF filename if needed
    print(f"Processing PDF: {pdf_path}")
    chunks = extract_chunks(pdf_path)
    print(f"Extracted {len(chunks)} chunks from PDF")
    store_chunks(chunks)
    print("Done!")
