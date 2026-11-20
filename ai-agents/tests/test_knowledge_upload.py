
from fastapi.testclient import TestClient

from api import app
from knowledge.api import store
from knowledge.models import SourceType


client = TestClient(app)

ENDPOINT = "/api/knowledge/notes/upload"


def test_upload_txt_without_saving():
    response = client.post(
        ENDPOINT,
        files={
            "file": (
                "python.txt",
                b"Inheritance allows code reuse.",
                "text/plain",
            )
        },
        data={"save_to_kb": "false"},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["title"] == "python.txt"
    assert result["source_type"] == "note"
    assert result["saved"] is False
    assert result["character_count"] == 30

    assert store.get(result["source_id"]) is None


def test_upload_txt_and_save(monkeypatch, tmp_path):
    from knowledge.store import KnowledgeStore

    test_store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    monkeypatch.setattr(
        "knowledge.api.store",
        test_store,
    )

    response = client.post(
        ENDPOINT,
        files={
            "file": (
                "inheritance.txt",
                b"Python supports inheritance.",
                "text/plain",
            )
        },
        data={"save_to_kb": "true"},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["saved"] is True

    saved_source = test_store.get(
        result["source_id"]
    )

    assert saved_source is not None
    assert saved_source.source_type == SourceType.NOTE
    assert saved_source.title == "inheritance.txt"


def test_upload_rejects_non_txt():
    response = client.post(
        ENDPOINT,
        files={
            "file": (
                "notes.pdf",
                b"Fake PDF data",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert "Only .txt" in response.json()["detail"]


def test_upload_rejects_empty_txt():
    response = client.post(
        ENDPOINT,
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()
