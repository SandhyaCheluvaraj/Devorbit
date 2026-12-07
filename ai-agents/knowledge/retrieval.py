
import re
from collections import Counter
from dataclasses import dataclass

from knowledge.chunking import KnowledgeChunk


STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "what", "how", "does", "do", "in", "on", "of",
    "to", "for", "and", "or", "with", "can", "i",
}


def tokenize(text: str) -> list[str]:
    """Convert text into searchable keywords."""
    words = re.findall(r"[a-zA-Z_]+", text.lower())

    return [
        word
        for word in words
        if word not in STOP_WORDS
    ]



@dataclass
class RetrievalResult:
    chunk: KnowledgeChunk
    score: int | float


def retrieve_chunks(
    query: str,
    chunks: list[KnowledgeChunk],
    top_k: int = 3,
) -> list[RetrievalResult]:
    """Return relevant, non-duplicate knowledge chunks."""

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    query_words = tokenize(query)
    query_tokens = set(query_words)

    if not query_tokens:
        return []

    results = []

    for chunk in chunks:
        content_tokens = Counter(tokenize(chunk.content))

        # 1. Reward matching different keywords.
        matched_tokens = query_tokens.intersection(
            content_tokens.keys()
        )
        coverage_score = len(matched_tokens) * 5

        # 2. Reward frequency, but cap repetition.
        frequency_score = sum(
            min(content_tokens[token], 3)
            for token in query_tokens
        )

        # 3. Reward the complete keyword phrase.
        phrase = " ".join(query_words)
        normalized_content = " ".join(
            tokenize(chunk.content)
        )

        phrase_score = (
            10
            if phrase and phrase in normalized_content
            else 0
        )

        score = (
            coverage_score
            + frequency_score
            + phrase_score
        )

        if score > 0:
            results.append(
                RetrievalResult(
                    chunk=chunk,
                    score=score,
                )
            )

    results.sort(
        key=lambda result: result.score,
        reverse=True,
    )

    # Avoid selecting near-identical chunks.
    selected = []
    seen_contents = set()

    for result in results:
        normalized = " ".join(
            result.chunk.content.lower().split()
        )

        if normalized in seen_contents:
            continue

        selected.append(result)
        seen_contents.add(normalized)

        if len(selected) >= top_k:
            break

    return selected
