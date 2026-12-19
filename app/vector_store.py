from pathlib import Path
import chromadb
from app.document_loader import load_documents
from app.embeddings import generate_embeddings
from app.query_generator import generate_search_queries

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
    total_documents = collection.count()

    if total_documents == 0:
        return []

    # Keep the original question
    search_questions = [question]

    # Generate alternative search queries
    generated_queries = generate_search_queries(question)
    search_questions.extend(generated_queries)

    # Store documents and their combined RRF scores
    documents_found = {}

    # RRF constant
    k = 60

    # Search using each question
    for search_question in search_questions:
        question_embedding = generate_embeddings([search_question])

        results = collection.query(
            query_embeddings=question_embedding.tolist(),
            n_results=min(number_of_results, total_documents)
        )

        print(f"\nSearch query: {search_question}")

        for rank, document_id in enumerate(results["ids"][0], start=1):
            metadata = results["metadatas"][0][rank - 1]
            print(
                rank,
                metadata["doc_id"],
                metadata["section"]
            )

        # Examine each result in its ranking position
        for rank, document_id in enumerate(results["ids"][0], start=1):

            # Calculate the RRF score
            score = 1 / (k + rank)

            if document_id not in documents_found:
                documents_found[document_id] = {
                    "id": document_id,
                    "content": results["documents"][0][rank - 1],
                    "doc_id": results["metadatas"][0][rank - 1]["doc_id"],
                    "section": results["metadatas"][0][rank - 1]["section"],
                    "rrf_score": 0
                }

            # Add this ranking's contribution
            documents_found[document_id]["rrf_score"] += score

    # Sort by combined RRF score (highest first)
    sorted_documents = sorted(
        documents_found.values(),
        key=lambda document: document["rrf_score"],
        reverse=True
    )

    # Return only the best results
    return sorted_documents[:number_of_results + 4]


if __name__ == "__main__":
    question = "How many annual leave days do I get?"

    results = search_documents(question)

    for result in results:
        print("\nDocument:", result["doc_id"])
        print("Section:", result["section"])
        print("Content:", result["content"])
        print("Distance:", result["distance"])