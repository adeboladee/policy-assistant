import csv
from pathlib import Path
import time

from app.vector_store import search_documents
from app.answer_generator import generate_answer


questions = [
    "How many days of annual leave do I get after my probation ends?",
    "How many unused leave days can I carry over into next year, and when do I have to use them?",
    "When do I need a medical certificate for sick leave?",
    "Which days am I expected to be in the office?",
    "How far in advance do I need to request an international trip?",
    "What is the deadline for submitting an expense claim?",
    "I lost my work laptop. What should I do?",
    "What is my yearly budget for training and courses?",
    "How much paternity leave do I get?",
    "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
    "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?",
    "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?",
    "What percentage of my salary does the company contribute to my pension?",
    "Can I bring my dog to the office?",
    "What is the vesting schedule for employee stock options?"
]


# CSV file where test results will be saved
CSV_FILE = Path("raw_test_results.csv")

fieldnames = [
    "id",
    "question",
    "answered",
    "answer",
    "citations",
    "error"
]


# Load results from an earlier run, if the file exists
results = {}

if CSV_FILE.exists():
    with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            results[row["id"]] = row


def save_results():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()

        for row in results.values():
            writer.writerow(row)


# Test every question
for number, question in enumerate(questions, start=1):

    question_id = str(number)

    # Skip completed questions, but rerun Q11
    if question_id in results and not results[question_id]["error"] and question_id != "11":
        print(f"\nQuestion {number} already saved. Skipping...")
        continue

    print("\n" + "=" * 70)
    print(f"QUESTION {number} OF {len(questions)}")
    print("=" * 70)

    print("\nQUESTION:")
    print(question)

    try:
        documents = search_documents(question, number_of_results=8)

        result = generate_answer(question, documents)

        citations = ";".join(
            f"{citation['doc_id']}#{citation['section']}"
            for citation in result["citations"]
        )

        row = {
            "id": question_id,
            "question": question,
            "answered": result["answered"],
            "answer": result["answer"],
            "citations": citations,
            "error": ""
        }

        print("\nANSWER:")
        print(result["answer"])

        print("\nANSWERED:")
        print(result["answered"])

        print("\nCITATIONS:")
        print(citations if citations else "No citations.")

    except Exception as error:

        row = {
            "id": question_id,
            "question": question,
            "answered": "",
            "answer": "",
            "citations": "",
            "error": str(error)
        }

        print("\nERROR:")
        print(error)

    # Save or update this question's result immediately
    results[question_id] = row
    save_results()

    print(f"\nQuestion {number} saved to {CSV_FILE}.")

    time.sleep(15)


print("\nAll questions have been processed.")
print(f"Results saved in: {CSV_FILE}")
