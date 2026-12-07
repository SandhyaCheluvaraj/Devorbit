
from fastapi.testclient import TestClient

from api import app
from knowledge.api import store
from knowledge.models import SourceType
import pytest
from pathlib import Path

from knowledge.models import KnowledgeSource, SourceType
from knowledge.content_blocks import ContentBlock, BlockType
from knowledge.store import KnowledgeStore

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

PDF_ENDPOINT = "/api/knowledge/pdf/upload"


@pytest.fixture
def pdf_test_setup(monkeypatch, tmp_path):
    test_store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    class MockDoclingParser:
        def parse(self, file_path, save_to_kb=False):
            assert Path(file_path).exists()

            return KnowledgeSource(
                title="document.pdf",
                content="Python supports inheritance.",
                source_type=SourceType.PDF,
                save_to_kb=save_to_kb,
                blocks=[
                    ContentBlock(
                        type=BlockType.PARAGRAPH,
                        content="Python supports inheritance.",
                        page_numbers=[3],
                    )
                ],
            )

    monkeypatch.setattr(
        "knowledge.api.DoclingParser",
        MockDoclingParser,
    )

    monkeypatch.setattr(
        "knowledge.api.store",
        test_store,
    )

    return test_store

def test_upload_pdf_and_save(pdf_test_setup):
    response = client.post(
        PDF_ENDPOINT,
        files={
            "file": (
                "python.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf",
            )
        },
        data={"save_to_kb": "true"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["title"] == "python.pdf"
    assert data["source_type"] == "pdf"
    assert data["saved"] is True
    assert data["character_count"] > 0
    assert data["block_count"] == 1

    saved = pdf_test_setup.get(data["source_id"])

    assert saved is not None
    assert saved.source_type == SourceType.PDF
    assert saved.blocks[0].page_numbers == [3]


def test_upload_pdf_without_saving(pdf_test_setup):
    response = client.post(
        PDF_ENDPOINT,
        files={
            "file": (
                "python.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf",
            )
        },
        data={"save_to_kb": "false"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["saved"] is False
    assert pdf_test_setup.get(data["source_id"]) is None

@pytest.mark.parametrize(
    "filename,content,expected_status",
    [
        ("notes.txt", b"Python notes", 400),
        ("empty.pdf", b"", 400),
        ("fake.pdf", b"This is not a PDF", 400),
        (
            "large.pdf",
            b"%PDF-" + b"x" * 20_000_000,
            413,
        ),
    ],
)
def test_reject_invalid_pdf(
    pdf_test_setup,
    filename,
    content,
    expected_status,
):
    response = client.post(
        PDF_ENDPOINT,
        files={
            "file": (
                filename,
                content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == expected_status
    assert pdf_test_setup.list_sources() == []

def test_pdf_conversion_failure(
    pdf_test_setup,
    monkeypatch,
):
    class FailingDoclingParser:
        def parse(self, file_path, save_to_kb=False):
            raise ValueError("PDF conversion failed.")

    monkeypatch.setattr(
        "knowledge.api.DoclingParser",
        FailingDoclingParser,
    )

    response = client.post(
        PDF_ENDPOINT,
        files={
            "file": (
                "broken.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf",
            )
        },
        data={"save_to_kb": "true"},
    )

    assert response.status_code == 400
    assert pdf_test_setup.list_sources() == []
