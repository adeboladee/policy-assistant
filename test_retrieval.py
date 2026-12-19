from app.vector_store import search_documents

question = (
    "I stayed in a hotel costing NGN 70,000 per night "
    "on a domestic work trip. Is that within the limit, "
    "and who needs to approve my claim?"
)

results = search_documents(question, number_of_results=8)

for result in results:
    print("\n" + "=" * 60)
    print(f'Document: {result["doc_id"]}')
    print(f'Section: {result["section"]}')
    print(f'RRF Score: {result["rrf_score"]:.4f}')
    print(result["content"])
