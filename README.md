# Kestrel Nova Company Policy Assistant

## Overview

The Kestrel Nova Company Policy Assistant is an API-based question-answering system that helps employees find information in company policy documents.

It uses retrieval-augmented generation (RAG) to retrieve relevant policy sections and generate answers grounded in those documents. Answers include citations with the document ID, section number, and supporting text. If the policies do not contain the requested information, the assistant returns a refusal instead of making up an answer.

## Technologies Used

- Python 3.11
- FastAPI
- Google Gemini API
- Sentence Transformers (`all-MiniLM-L6-v2`)
- ChromaDB
- Pytest

## Project Structure

```text
policy-assistant/
├── app/
│   ├── document_loader.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── query_generator.py
│   └── answer_generator.py
├── documents/
│   └── company policy Markdown files
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_all_questions.py
│   ├── test_answer.py
│   ├── test_query_generator.py
│   └── test_retrieval.py
├── main.py
├── test_questions.csv
├── results.csv
├── requirements.txt
├── pytest.ini
├── .env.example
├── .gitignore
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/adeboladee/policy-assistant
cd policy-assistant
```

### 2. Create and activate a virtual environment

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create your `.env` file from the example:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_api_key_here
```

Never commit your actual API key.

## Running the API

Start the application with:

```powershell
uvicorn main:app --reload
```

The API runs at:

```text
http://127.0.0.1:8000
```

Interactive API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### Health Check

**GET** `/health`

Example response:

```json
{
    "status": "ok"
}
```

### Ask a Policy Question

**POST** `/ask`

Example request:

```json
{
    "question": "How many days of annual leave do I get?"
}
```

A successful response includes the question, answer, and citations. If the information is not covered by the policies, the assistant returns `answered: false` with an empty citations list.

## Running Tests

Run the API tests with:

```powershell
pytest -v tests/test_api.py
```

Run the full test suite with:

```powershell
pytest -v
```

## Evaluation

The system was evaluated using 15 predefined employee questions covering the supplied company policies.

| Evaluation result | Count |
|---|---:|
| Correct answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| **Total questions** | **15** |

The evaluation results are recorded in `results.csv`.

## Security

- API credentials are stored in environment variables.
- The `.env` file is excluded from Git.
- The assistant is designed to answer using the supplied company policy documents rather than unsupported assumptions.
