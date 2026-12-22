from app.query_generator import generate_search_queries

question = (
    "I stayed in a hotel costing NGN 70,000 per night "
    "on a domestic work trip. Is that within the limit, "
    "and who needs to approve my claim?"
)

queries = generate_search_queries(question)

print("ORIGINAL QUESTION:")
print(question)

print("\nGENERATED SEARCH QUERIES:")

for query in queries:
    print("-", query)
