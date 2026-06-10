import os
import time
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ingest_invalid_file():
    response = client.post("/ingest", json={"file_path": "missing.pdf"})
    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "file_not_found"


def test_ingest_and_ask_flow(monkeypatch, tmp_path):
    sample_file = os.path.join(os.getcwd(), "sample_docs", "business_plan.pdf")
    response = client.post("/ingest", json={"file_path": sample_file})
    assert response.status_code == 200
    job_id = response.json()["job_id"]
    assert job_id

    # Wait for background ingestion to complete by polling persisted metadata
    metadata_path = os.path.join(os.getcwd(), "data", "metadata", f"{job_id}.json")
    index_path = os.path.join(os.getcwd(), "data", "vectorstores", f"{job_id}.index")
    for _ in range(20):
        if os.path.exists(metadata_path) and os.path.exists(index_path):
            break
        time.sleep(1)

    assert os.path.exists(metadata_path)
    assert os.path.exists(index_path)

    # Patch OpenAI to avoid external API calls
    class FakeChatCompletion:
        @staticmethod
        def create(model, messages, max_tokens=512):
            return {"choices": [{"message": {"content": "Target customers are small businesses and startups."}}]}

    monkeypatch.setattr("openai.ChatCompletion", FakeChatCompletion)

    ask_response = client.post(
        "/ask",
        json={"job_id": job_id, "question": "Who are the target customers?"},
    )
    assert ask_response.status_code == 200
    payload = ask_response.json()
    assert "answer" in payload
    assert "sources" in payload
    assert payload["answer"] == "Target customers are small businesses and startups."
    assert isinstance(payload["sources"], list)
    assert payload["sources"]


def test_ask_not_found(monkeypatch):
    class FakeChatCompletion:
        @staticmethod
        def create(model, messages, max_tokens=512):
            return {"choices": [{"message": {"content": "This answer is not in the context."}}]}

    monkeypatch.setattr("openai.ChatCompletion", FakeChatCompletion)

    # Assume an existing job id from sample ingestion
    response = client.post(
        "/ask",
        json={"job_id": "00000000-0000-0000-0000-000000000000", "question": "What color is the sky on Mars?"},
    )
    assert response.status_code == 404 or response.status_code == 500
