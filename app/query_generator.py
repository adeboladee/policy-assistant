from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in the .env file.")

client = genai.Client(api_key=api_key)


def generate_search_queries(question):
    prompt = f"""
    You are helping a company policy assistant retrieve relevant documents.

    Generate 3 different search queries that will help find
    policy sections needed to answer the employee's question.

    The queries should:
    - Cover different parts of the question.
    - Use clear, specific wording.
    - Preserve important details such as amounts and conditions.
    - Avoid answering the question.

    Employee question:
    {question}

    Return only the 3 queries, one per line.
    Do not number them.
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt
    )

    queries = response.text.strip().split("\n")

    return [query.strip() for query in queries if query.strip()]
