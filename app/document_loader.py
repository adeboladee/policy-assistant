from pathlib import Path
import re

# Find the documents folder
DOCUMENTS_FOLDER = Path(__file__).resolve().parent.parent / "documents"

def load_documents():
    documents = []

    # Find all Markdown files
    for file_path in DOCUMENTS_FOLDER.glob("*.md"):

        # Read the document
        text = file_path.read_text(encoding="utf-8")

        # Extract the document name without .md
        doc_id = file_path.stem

        # Find each numbered section
        sections = re.split(r"(?=^## \d+\.)", text, flags=re.MULTILINE)

        for section_text in sections:

            # Identify the section number
            match = re.match(r"^## (\d+)\.", section_text)

            if match:
                section_number = match.group(1)

                documents.append({
                    "doc_id": doc_id,
                    "section": section_number,
                    "content": section_text.strip()
                })

    return documents


if __name__ == "__main__":
    results = load_documents()
    print(f"Total sections loaded: {len(results)}")
    for document in results:
        print(
            document["doc_id"],
            "- Section",
            document["section"]
        )
