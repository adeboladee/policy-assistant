
from google import genai
import os
import json
from dotenv import load_dotenv


# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY was not found in the .env file.")

# Connect to Gemini
client = genai.Client(api_key=api_key)


def generate_answer(question, retrieved_documents):

    # Combine retrieved policy sections into context
    context = ""

    for document in retrieved_documents:
        context += f"""
Document ID: {document['doc_id']}
Section: {document['section']}
Content:
{document['content']}
-------------------------
"""

    # Instructions for Gemini
    prompt = f"""
You are a company policy assistant for Kestrel Nova Ltd.

Answer the employee's question using ONLY the policy information provided.

Follow these rules:
1. Never use outside knowledge.
2. If the policy information does not answer the question, refuse.
3. Never invent policy rules or citations.
4. Every factual answer must have at least one citation.
5. The citation quote must be copied exactly from the policy information.
6. Keep answers clear and concise.
7. Return valid JSON only. Do not use Markdown code fences.

If the question cannot be answered, use:
{{
    "question": "{question}",
    "answered": false,
    "answer": "The policy documents do not contain information about this.",
    "citations": []
}}

If the question can be answered, use:
{{
    "question": "{question}",
    "answered": true,
    "answer": "Your answer here",
    "citations": [
        {{
            "doc_id": "document_filename_without_extension",
            "section": "section_number",
            "quote": "Exact text copied from the policy"
        }}
    ]
}}

Employee question:
{question}

Policy information:
{context}
"""

    # Send the prompt to Gemini
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )

    # Convert Gemini's JSON response into a Python dictionary
    result = json.loads(response.text)

    # Check that Gemini returned the correct question
    if result.get("question") != question:
        raise ValueError("Gemini returned an incorrect question.")

    # Check the answer structure
    if not isinstance(result.get("answered"), bool):
        raise ValueError("Invalid answered value.")

    if not isinstance(result.get("citations"), list):
        raise ValueError("Invalid citations format.")

    # If Gemini refuses, return the refusal
    if result["answered"] is False:
        result["citations"] = []
        result["answer"] = (
            "The policy documents do not contain information about this."
        )
        return result

    # An answered question must have citations
    if not result["citations"]:
        raise ValueError("Answered response has no citations.")

    # Verify the citations
    if not validate_citations(result, retrieved_documents):
        return {
            "question": question,
            "answered": False,
            "answer": "The policy documents do not contain information about this.",
            "citations": [],
        }

    # Return the validated answer
    return result


def validate_citations(result, retrieved_documents):

    # Check every citation Gemini provided
    for citation in result["citations"]:

        quote = citation["quote"]
        doc_id = citation["doc_id"]
        section = citation["section"]

        # Look for the matching policy section
        matching_document = None

        for document in retrieved_documents:
            if (
                document["doc_id"] == doc_id
                and document["section"] == section
            ):
                matching_document = document
                break

        # Citation must refer to a retrieved section
        if matching_document is None:
            return False

        # Check whether the exact quote exists
        if quote not in matching_document["content"]:
            return False

    return True
