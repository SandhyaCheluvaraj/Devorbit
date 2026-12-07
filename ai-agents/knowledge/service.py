
from knowledge.models import KnowledgeSource
from knowledge.chunking import chunk_source
from knowledge.answering import (
    build_knowledge_context,
    build_context_from_results,
)
from knowledge.generator import KnowledgeAnswer
from knowledge.vector_store.qdrant_store import (
    QdrantVectorStore,
)


class KnowledgeAgent:

    def __init__(
        self,
        generator,
        vector_store: QdrantVectorStore | None = None,
    ):
        self.generator = generator
        self.vector_store = vector_store

    def ask(
        self,
        question: str,
        sources: list[KnowledgeSource],
        top_k: int = 3,
    ) -> KnowledgeAnswer:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        chunks = []

        for source in sources:
            chunks.extend(chunk_source(source))

        context = build_knowledge_context(
            question=question,
            chunks=chunks,
            top_k=top_k,
        )

        return self.generator.generate(context)

    def ask_semantic(
        self,
        question: str,
        source_id: str,
        top_k: int = 3,
        score_threshold: float | None = 0.3,
    ) -> KnowledgeAnswer:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if self.vector_store is None:
            raise ValueError(
                "Vector store is not configured."
            )

        if not source_id.strip():
            raise ValueError("Source ID cannot be empty.")

        results = self.vector_store.search(
            question=question,
            source_id=source_id,
            top_k=top_k,
            score_threshold=score_threshold,
        )

        context = build_context_from_results(
            question=question,
            results=results,
        )

        return self.generator.generate(context)
