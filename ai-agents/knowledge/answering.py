
from dataclasses import dataclass

from knowledge.chunking import KnowledgeChunk
from knowledge.retrieval import retrieve_chunks


@dataclass
class KnowledgeContext:
    question: str
    context: str
    sources: list[dict]


def build_knowledge_context(
    question: str,
    chunks: list[KnowledgeChunk],
    top_k: int = 3,
) -> KnowledgeContext:
    """Retrieve relevant chunks and prepare grounded context."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    results = retrieve_chunks(
        query=question,
        chunks=chunks,
        top_k=top_k,
    )

    if not results:
        return KnowledgeContext(
            question=question,
            context="",
            sources=[],
        )

    context_parts = []
    sources = []

    for index, result in enumerate(results, start=1):
        chunk = result.chunk

        context_parts.append(
            f"[Source {index}: {chunk.source_title}]\n"
            f"{chunk.content}"
        )

        sources.append(
            {
                "source_id": chunk.source_id,
                "title": chunk.source_title,
                "chunk_index": chunk.chunk_index,
                "score": result.score,
            }
        )

    return KnowledgeContext(
        question=question,
        context="\n\n".join(context_parts),
        sources=sources,
    )
