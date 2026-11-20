
import pytest

from knowledge.chunking import KnowledgeChunk
from knowledge.retrieval import retrieve_chunks, tokenize


def make_chunk(index: int, content: str) -> KnowledgeChunk:
    return KnowledgeChunk(
        source_id="source-1",
        source_title="Python Tutorial",
        chunk_index=index,
        content=content,
    )


def test_tokenize_removes_stop_words():
    tokens = tokenize("How does inheritance work in Python?")

    assert tokens == ["inheritance", "work", "python"]


def test_retrieve_matching_chunk():
    chunks = [
        make_chunk(0, "Python inheritance uses parent classes."),
        make_chunk(1, "The super function calls parent methods."),
        make_chunk(2, "Exceptions handle runtime errors."),
    ]

    results = retrieve_chunks("How does super work?", chunks)

    assert len(results) == 1
    assert results[0].chunk.chunk_index == 1


def test_results_ranked_by_score():
    chunks = [
        make_chunk(0, "Python inheritance"),
        make_chunk(1, "Python inheritance inheritance inheritance"),
    ]

    results = retrieve_chunks("Python inheritance", chunks)

    assert results[0].chunk.chunk_index == 1
    assert results[0].score > results[1].score


def test_top_k_limits_results():
    chunks = [
        make_chunk(0, "Python classes"),
        make_chunk(1, "Python functions"),
        make_chunk(2, "Python inheritance"),
    ]

    results = retrieve_chunks("Python", chunks, top_k=2)

    assert len(results) == 2


def test_no_matching_chunks():
    chunks = [
        make_chunk(0, "Python inheritance"),
    ]

    results = retrieve_chunks("database indexing", chunks)

    assert results == []


def test_invalid_top_k():
    with pytest.raises(ValueError):
        retrieve_chunks("Python", [], top_k=0)


def test_retrieval_prefers_specific_explanation():
    from knowledge.chunking import KnowledgeChunk
    from knowledge.retrieval import retrieve_chunks

    generic = KnowledgeChunk(
        source_id="source-1",
        source_title="Python Notes",
        chunk_index=0,
        content=(
            "Python inheritance allows a child class "
            "to inherit from a parent class. "
            "Python inheritance is useful."
        ),
    )

    specific = KnowledgeChunk(
        source_id="source-1",
        source_title="Python Notes",
        chunk_index=1,
        content=(
            "The super() function in Python inheritance "
            "allows a child class to call parent methods."
        ),
    )

    results = retrieve_chunks(
        "How does super work in Python inheritance?",
        [generic, specific],
        top_k=2,
    )

    assert results[0].chunk.chunk_index == 1
