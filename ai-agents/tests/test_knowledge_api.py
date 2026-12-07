
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app
from knowledge.models import KnowledgeSource, SourceType


client = TestClient(app)

ENDPOINT = "/api/knowledge/webpage/ask"


def make_source():
    return KnowledgeSource(
        title="Python Inheritance",
        content=(
            "Inheritance allows a child class "
            "to reuse methods from a parent class."
        ),
        source_type=SourceType.WEBPAGE,
        url="https://example.com/python",
    )


@patch("knowledge.api.extract_webpage")
def test_ask_webpage_success(mock_extract, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
    mock_extract.return_value = make_source()

    response = client.post(
        ENDPOINT,
        json={
            "url": "https://example.com/python",
            "question": "What is inheritance?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "Inheritance" in data["answer"]
    assert len(data["sources"]) > 0
    assert data["source_title"] == "Python Inheritance"


@patch("knowledge.api.extract_webpage")
def test_invalid_url(mock_extract, monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "mock")
    mock_extract.side_effect = ValueError(
        "Only HTTP and HTTPS URLs are allowed."
    )

    response = client.post(
        ENDPOINT,
        json={
            "url": "file:///etc/passwd",
            "question": "What is inheritance?",
        },
    )

    assert response.status_code == 400
    assert "HTTP and HTTPS" in response.json()["detail"]


@patch("knowledge.api.extract_webpage")
def test_unsupported_provider(mock_extract, monkeypatch):
    monkeypatch.setenv(
        "AI_PROVIDER",
        "unsupported-provider",
    )
    mock_extract.return_value = make_source()

    response = client.post(
        ENDPOINT,
        json={
            "url": "https://example.com/python",
            "question": "What is inheritance?",
        },
    )

    assert response.status_code == 400
    assert "Unsupported AI provider" in response.json()["detail"]
