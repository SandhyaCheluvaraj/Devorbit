
import pytest

from qdrant_client import QdrantClient

from knowledge.chunking import KnowledgeChunk
from knowledge.vector_store.qdrant_store import (
    QdrantVectorStore,
)


class MockEmbeddingProvider:

    @property
    def dimension(self):
        return 3

    def embed_text(self, text):
        text = text.lower()

        if "inheritance" in text or "reuse" in text:
            return [1.0, 0.0, 0.0]

        if "loop" in text:
            return [0.0, 1.0, 0.0]

        return [0.0, 0.0, 1.0]

    def embed_documents(self, documents):
        return [
            self.embed_text(text)
            for text in documents
        ]


@pytest.fixture
def vector_store():

    client = QdrantClient(":memory:")

    store = QdrantVectorStore(
        client=client,
        embedding_provider=MockEmbeddingProvider(),
        collection_name="test_chunks",
    )

    yield store

    client.close()


def make_chunk(
    source_id="source-1",
    index=0,
    content="Inheritance allows code reuse.",
):
    return KnowledgeChunk(
        source_id=source_id,
        source_title="Python Notes",
        chunk_index=index,
        content=content,
        page_numbers=[6],
    )


def test_add_chunks(vector_store):

    count = vector_store.add_chunks(
        [make_chunk()]
    )

    assert count == 1

    result = vector_store.client.count(
        collection_name=vector_store.collection_name,
        exact=True,
    )

    assert result.count == 1


def test_duplicate_indexing(vector_store):

    chunk = make_chunk()

    vector_store.add_chunks([chunk])
    vector_store.add_chunks([chunk])

    result = vector_store.client.count(
        collection_name=vector_store.collection_name,
        exact=True,
    )

    assert result.count == 1


def test_semantic_search(vector_store):

    vector_store.add_chunks([
        make_chunk(),
        make_chunk(
            index=1,
            content="Loops repeat instructions.",
        ),
    ])

    results = vector_store.search(
        question="How can I reuse code?",
        top_k=2,
    )

    assert len(results) == 2
    assert results[0].chunk.chunk_index == 0
    assert results[0].score == pytest.approx(1.0)


def test_source_filter(vector_store):

    vector_store.add_chunks([
        make_chunk(source_id="source-1"),
        make_chunk(source_id="source-2"),
    ])

    results = vector_store.search(
        question="Explain inheritance",
        source_id="source-1",
    )

    assert len(results) == 1
    assert results[0].chunk.source_id == "source-1"


def test_page_metadata(vector_store):

    vector_store.add_chunks([make_chunk()])

    results = vector_store.search(
        question="Explain inheritance",
    )

    assert results[0].chunk.page_numbers == [6]


def test_score_threshold(vector_store):

    vector_store.add_chunks([
        make_chunk(
            content="Loops repeat instructions."
        ),
    ])

    results = vector_store.search(
        question="Explain inheritance",
        score_threshold=0.5,
    )

    assert results == []


def test_empty_chunks(vector_store):

    assert vector_store.add_chunks([]) == 0


def test_empty_question(vector_store):

    with pytest.raises(ValueError):
        vector_store.search(question=" ")


def test_invalid_top_k(vector_store):

    with pytest.raises(ValueError):
        vector_store.search(
            question="Explain inheritance",
            top_k=0,
        )
