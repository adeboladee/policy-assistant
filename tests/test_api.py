from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_empty_question():
    response = client.post(
        "/ask",
        json={"question": ""}
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": "Please provide a valid question."
    }


def test_missing_question():
    response = client.post(
        "/ask",
        json={}
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": "Please provide a valid question."
    }

def test_whitespace_question():
    response = client.post(
        "/ask",
        json={"question": "     "}
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": "Please provide a valid question."
    }


def test_question_too_long():
    response = client.post(
        "/ask",
        json={"question": "a" * 1001}
    )

    assert response.status_code == 422
    assert response.json() == {
        "error": "Please provide a valid question."
    }



def test_annual_leave_question():
    response = client.post(
        "/ask",
        json={
            "question": "How many days of annual leave do I get after my probation ends?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == (
        "How many days of annual leave do I get after my probation ends?"
    )

    assert data["answered"] is True
    assert len(data["citations"]) > 0
