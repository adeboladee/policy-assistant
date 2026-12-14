from pathlib import Path
import chromadb
from app.document_loader import load_documents
from app.embeddings import generate_embeddings

DB_FOLDER = Path(__file__).resolve().parent.parent / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_FOLDER))

collection = client.get_or_create_collection(
    name="company_policies"
)


def store_documents():
    # 1. Load all policy sections
    documents = load_documents()

    if not documents:
        print("No policy sections found.")
        return

    # 2. Extract the text from each section
    texts = [document["content"] for document in documents]

    # 3. Generate embeddings
    embeddings = generate_embeddings(texts)

    # 4. Prepare unique IDs for each section
    ids = [
        f'{document["doc_id"]}_section_{document["section"]}'
        for document in documents
    ]

    # 5. Store everything in ChromaDB
    collection.upsert(
        ids=ids,
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "doc_id": document["doc_id"],
                "section": document["section"]
            }
            for document in documents
        ]
    )

    print(f"Successfully stored {len(documents)} policy sections!")



if __name__ == "__main__":
    store_documents()
