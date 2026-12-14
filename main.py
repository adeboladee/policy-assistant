from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class AskRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "Welcome to the Company Policy Assistant!"}


@app.post("/ask")
def ask_question(request: AskRequest):
    return {
        "question_received": request.question,
        "message": "Your question has been received!"
    }
