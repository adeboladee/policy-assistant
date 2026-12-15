from app.vector_store import search_documents
from app.answer_generator import generate_answer

# Ask a test question
question = "Can I bring my dog to the office?"

# Retrieve relevant policy sections
documents = search_documents(question, number_of_results=8)

# Generate an answer using Gemini
answer = generate_answer(question, documents)

# Display the result
print("\nQUESTION:")
print(question)

print("\nANSWER:")
print("\nANSWER:")
print(answer["answer"])

print("\nANSWERED:")
print(answer["answered"])

print("\nCITATIONS:")
for citation in answer["citations"]:
    print(citation)
