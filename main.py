from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
import logging


logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Kestrel Nova Policy Assistant")


# Validate incoming questions
class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def question_must_not_be_empty(cls, value):
        if not value.strip():
            raise ValueError("Question cannot be empty.")
        return value


# Handle invalid requests
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={"error": "Please provide a valid question."}
    )


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to the Company Policy Assistant!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "ok"}


# Main question endpoint
@app.post("/ask")
def ask_question(request: AskRequest):

    try:
        # Import these only when someone asks a question
        from app.vector_store import search_documents
        from app.answer_generator import generate_answer

        # Get the employee's question
        question = request.question

        # Find relevant policy sections
        documents = search_documents(
            question,
            number_of_results=8
        )

        # Generate an answer using Gemini
        result = generate_answer(question, documents)

        # Return the answer and citations
        return result

    except Exception:
        logging.exception("Error while processing /ask request")

        return JSONResponse(
            status_code=500,
            content={
                "error": "The service encountered an internal error."
            }
        )
