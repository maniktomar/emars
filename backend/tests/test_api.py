from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_endpoint_returns_reasoning_pipeline():
    response = client.post("/api/chat", json={"message": "How do I submit an expense reimbursement?"})

    assert response.status_code == 200
    body = response.json()
    assert body["answer"]
    assert [step["agent"] for step in body["reasoning"]] == ["Router", "RAG", "Critic"]
