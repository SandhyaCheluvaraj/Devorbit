
import pytest

from knowledge.answering import build_knowledge_context
from knowledge.chunking import KnowledgeChunk


def make_chunk(index: int, content: str) -> KnowledgeChunk:
    return KnowledgeChunk(
        source_id="source-1",
        source_title="Python Notes",
        chunk_index=index,
        content=content,
    )


def test_build_context_with_matching_chunks():
    chunks = [
        make_chunk(
            0,
            "Python inheritance allows a child class "
            "to reuse parent methods.",
        ),
        make_chunk(
            1,
            "The super function calls methods "
            "from the parent class.",
        ),
    ]

    result = build_knowledge_context(
        question="What does super do?",
        chunks=chunks,
    )

    assert result.question == "What does super do?"
    assert "super function" in result.context
    assert len(result.sources) == 1
    assert result.sources[0]["title"] == "Python Notes"
    assert result.sources[0]["chunk_index"] == 1


def test_no_matching_context():
    chunks = [
        make_chunk(0, "Python inheritance"),
    ]

    result = build_knowledge_context(
        question="database indexing",
        chunks=chunks,
    )

    assert result.context == ""
    assert result.sources == []


def test_empty_question():
    with pytest.raises(ValueError, match="empty"):
        build_knowledge_context(
            question="   ",
            chunks=[],
        )


def test_top_k_limits_sources():
    chunks = [
        make_chunk(0, "Python inheritance"),
        make_chunk(1, "Python classes"),
        make_chunk(2, "Python functions"),
    ]

    result = build_knowledge_context(
        question="Python",
        chunks=chunks,
        top_k=2,
    )

    assert len(result.sources) == 2

def test_context_preserves_page_metadata():
    chunk = KnowledgeChunk(
        source_id="pdf-1",
        source_title="Python Notes.pdf",
        chunk_index=0,
        content="Python supports inheritance.",
        page_numbers=[6, 7],
    )

    result = build_knowledge_context(
        question="What is inheritance?",
        chunks=[chunk],
    )

    assert len(result.sources) == 1

    assert result.sources[0]["page_numbers"] == [6, 7]

    assert (
        "[Source 1: Python Notes.pdf | Pages: 6, 7]"
        in result.context
    )