import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


def query_protocol(query_text, n_results=3):
    # Initialize ChromaDB client with persistent storage
    client = chromadb.PersistentClient(path="chroma_db")

    # Set up the embedding function
    embed_fn = embedding_functions.OpenAIEmbeddingFunction(api_key=OPENAI_API_KEY)

    # Get or create the collection
    collection = client.get_or_create_collection(
        name="protocol", embedding_function=embed_fn
    )

    # Debug: Print collection info
    print(f"\nCollection name: {collection.name}")
    print(f"Number of items in collection: {collection.count()}")

    # Query the collection
    results = collection.query(query_texts=[query_text], n_results=n_results)

    return results


if __name__ == "__main__":
    print("Testing database connection...")
    try:
        # Test query to check database status
        test_results = query_protocol("test")
        print("\nDatabase connection successful!")
    except Exception as e:
        print(f"\nError connecting to database: {str(e)}")
        print("Please make sure you have run pdf_ingest.py first.")
        exit(1)

    print("\nReady for questions! Type 'quit' to exit.")
    while True:
        query = input("\nEnter your question about the protocol (or 'quit' to exit): ")
        if query.lower() == "quit":
            break

        try:
            results = query_protocol(query)

            if not results["documents"][0]:
                print("\nNo results found. This could mean:")
                print("1. The question doesn't match any content in the protocol")
                print("2. The database might need to be recreated")
                print("3. The embedding function might not be working correctly")
                continue

            print("\nRelevant sections from the protocol:")
            print("-" * 50)
            for i, (doc, metadata) in enumerate(
                zip(results["documents"][0], results["metadatas"][0]), 1
            ):
                print(f"\nResult {i} (Page {metadata['page']}):")
                print(doc)
                print("-" * 50)
        except Exception as e:
            print(f"Error occurred: {str(e)}")
            print("Make sure you have run pdf_ingest.py first to create the database.")
