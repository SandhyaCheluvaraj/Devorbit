
from dataclasses import dataclass

from knowledge.chunking import KnowledgeChunk
from knowledge.retrieval import (
    retrieve_chunks,
    RetrievalResult,
)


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
    """Retrieve relevant chunks using keyword search."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    results = retrieve_chunks(
        query=question,
        chunks=chunks,
        top_k=top_k,
    )

    return build_context_from_results(
        question=question,
        results=results,
    )


def build_context_from_results(
    question: str,
    results: list[RetrievalResult],
) -> KnowledgeContext:
    """Build grounded context from retrieved chunks."""

    if not question.strip():
        raise ValueError("Question cannot be empty.")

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

        page_info = ""

        if chunk.page_numbers:
            pages = ", ".join(
                str(page) for page in chunk.page_numbers
            )
            page_info = f" | Pages: {pages}"

        context_parts.append(
            f"[Source {index}: {chunk.source_title}{page_info}]\n"
            f"{chunk.content}"
        )

        source_info = {
            "source_id": chunk.source_id,
            "title": chunk.source_title,
            "chunk_index": chunk.chunk_index,
            "score": result.score,
        }

        if chunk.page_numbers:
            source_info["page_numbers"] = chunk.page_numbers

        sources.append(source_info)

    return KnowledgeContext(
        question=question,
        context="\n\n".join(context_parts),
        sources=sources,
    )
