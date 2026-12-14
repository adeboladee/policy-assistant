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


def search_documents(question, number_of_results=5):
    # 1. Check whether the collection contains documents
    total_documents = collection.count()

    if total_documents == 0:
        return []

    # 2. Convert the employee's question into an embedding
    question_embedding = generate_embeddings([question])

    # 3. Search ChromaDB for similar policy sections
    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=min(number_of_results, total_documents)
    )

    # 4. Organise the search results
    documents_found = []

    for i in range(len(results["ids"][0])):
        documents_found.append({
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "doc_id": results["metadatas"][0][i]["doc_id"],
            "section": results["metadatas"][0][i]["section"],
            "distance": results["distances"][0][i]
        })

    return documents_found


if __name__ == "__main__":
    question = "How many annual leave days do I get?"

    results = search_documents(question)

    for result in results:
        print("\nDocument:", result["doc_id"])
        print("Section:", result["section"])
        print("Content:", result["content"])
        print("Distance:", result["distance"])