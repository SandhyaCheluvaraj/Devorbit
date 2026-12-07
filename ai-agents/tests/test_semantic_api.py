
import pytest

from contextlib import contextmanager
from unittest.mock import Mock

from fastapi.testclient import TestClient

from api import app
from knowledge.store import KnowledgeStore
from knowledge.models import KnowledgeSource, SourceType
from knowledge.chunking import KnowledgeChunk
from knowledge.retrieval import RetrievalResult


client = TestClient(app)


@pytest.fixture
def semantic_setup(monkeypatch, tmp_path):

    monkeypatch.setenv(
        "KNOWLEDGE_RETRIEVAL_MODE",
        "semantic",
    )

    monkeypatch.setenv("AI_PROVIDER", "mock")

    store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    monkeypatch.setattr(
        "knowledge.api.store",
        store,
    )

    vector_store = Mock()

    @contextmanager
    def mock_vector_store():
        yield vector_store

    monkeypatch.setattr(
        "knowledge.api.get_vector_store",
        mock_vector_store,
    )

    monkeypatch.setattr(
        "knowledge.runtime.get_vector_store",
        mock_vector_store,
    )

    return store, vector_store


def test_saved_source_semantic_search(semantic_setup):

    store, vector_store = semantic_setup

    source = KnowledgeSource(
        title="Python Notes.pdf",
        content="Inheritance allows code reuse.",
        source_type=SourceType.PDF,
    )

    store.save(source)

    vector_store.search.return_value = [
        RetrievalResult(
            chunk=KnowledgeChunk(
                source_id=source.id,
                source_title=source.title,
                chunk_index=0,
                content=source.content,
                page_numbers=[6],
            ),
            score=0.85,
        )
    ]

    response = client.post(
        "/api/knowledge/sources/ask",
        json={
            "source_id": source.id,
            "question": "How can I reuse code?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "Inheritance allows code reuse." in data["answer"]
    assert data["sources"][0]["page_numbers"] == [6]
    assert data["sources"][0]["score"] == 0.85

    vector_store.search.assert_called_once_with(
        question="How can I reuse code?",
        source_id=source.id,
        top_k=5,
        score_threshold=0.3,
    )


def test_upload_indexes_saved_note(semantic_setup):

    store, vector_store = semantic_setup

    vector_store.add_chunks.return_value = 1

    response = client.post(
        "/api/knowledge/notes/upload",
        files={
            "file": (
                "python.txt",
                b"Inheritance allows code reuse.",
                "text/plain",
            )
        },
        data={"save_to_kb": "true"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["saved"] is True
    assert store.get(data["source_id"]) is not None

    vector_store.add_chunks.assert_called_once()

    chunks = vector_store.add_chunks.call_args.args[0]

    assert chunks[0].source_id == data["source_id"]


def test_unsaved_note_not_indexed(semantic_setup):

    store, vector_store = semantic_setup

    response = client.post(
        "/api/knowledge/notes/upload",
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

    data = response.json()

    assert data["saved"] is False
    assert store.get(data["source_id"]) is None

    vector_store.add_chunks.assert_not_called()


def test_missing_source(semantic_setup):

    _, vector_store = semantic_setup

    response = client.post(
        "/api/knowledge/sources/ask",
        json={
            "source_id": "nonexistent",
            "question": "Explain Python",
        },
    )

    assert response.status_code == 404

    vector_store.search.assert_not_called()
