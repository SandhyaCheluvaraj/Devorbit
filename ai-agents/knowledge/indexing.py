
from knowledge.models import KnowledgeSource
from knowledge.chunking import chunk_source
from knowledge.vector_store.qdrant_store import (
    QdrantVectorStore,
)


class KnowledgeIndexer:

    def __init__(
        self,
        vector_store: QdrantVectorStore,
    ):
        self.vector_store = vector_store

    def index_source(
        self,
        source: KnowledgeSource,
    ) -> int:

        chunks = chunk_source(source)

        if not chunks:
            return 0

        return self.vector_store.add_chunks(chunks)
