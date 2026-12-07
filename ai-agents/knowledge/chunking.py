
import re
from dataclasses import dataclass, field

from knowledge.models import KnowledgeSource
from knowledge.content_blocks import BlockType

@dataclass
class KnowledgeChunk:
    source_id: str
    source_title: str
    chunk_index: int
    content: str
    page_numbers: list[int] = field(default_factory=list)

def split_fixed_size(
    text: str,
    chunk_size: int,
    overlap: int,
) -> list[str]:
    """
    Split text into fixed-size overlapping chunks.

    Used when meaningful sentence or word boundaries
    are unavailable.
    """
    chunks = []
    step = chunk_size - overlap

    for start in range(0, len(text), step):
        content = text[start:start + chunk_size]

        if content:
            chunks.append(content)

        if start + chunk_size >= len(text):
            break

    return chunks



def split_into_units(text: str, chunk_size: int) -> list[str]:
    """
    Split content into meaningful units.

    Preserve fenced code blocks as complete units.
    Split ordinary paragraphs into sentences when needed.
    """
    import re

    units = []

    # Match complete fenced code blocks or ordinary text.
    sections = re.split(
        r"(```[\s\S]*?```)",
        text.strip(),
    )

    for section in sections:
        section = section.strip()

        if not section:
            continue

        # Keep fenced code blocks intact.
        if section.startswith("```") and section.endswith("```"):
            units.append(section)
            continue

        paragraphs = re.split(r"\n\s*\n+", section)

        for paragraph in paragraphs:
            paragraph = paragraph.strip()

            if not paragraph:
                continue

            if len(paragraph) <= chunk_size:
                units.append(paragraph)
                continue

            sentences = re.split(
                r"(?<=[.!?])\s+",
                paragraph,
            )

            for sentence in sentences:
                sentence = sentence.strip()

                if not sentence:
                    continue

                if len(sentence) <= chunk_size:
                    units.append(sentence)
                    continue

                # Split long sentences at word boundaries.
                words = sentence.split()
                current = ""

                for word in words:
                    candidate = f"{current} {word}".strip()

                    if current and len(candidate) > chunk_size:
                        units.append(current)
                        current = word
                    else:
                        current = candidate

                if current:
                    units.append(current)

    return units


def chunk_structured_source(
    source: KnowledgeSource,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[KnowledgeChunk]:

    chunks = []
    current_units = []
    current_length = 0
    current_pages = set()

    def save_chunk():
        if not current_units:
            return

        chunks.append(
            KnowledgeChunk(
                source_id=source.id,
                source_title=source.title,
                chunk_index=len(chunks),
                content="\n\n".join(current_units),
                page_numbers=sorted(current_pages),
            )
        )

    for block in source.blocks:

        text = block.content.strip()

        if not text:
            continue

        if block.type == BlockType.HEADING:
            level = max(1, min(block.level or 2, 6))
            text = f"{'#' * level} {text}"

        elif block.type == BlockType.CODE:
            text = f"```{block.language or ''}\n{text}\n```"

        if block.type in (
            BlockType.CODE,
            BlockType.TABLE,
        ):
            units = [text]
        else:
            units = split_into_units(text, chunk_size)

        for unit in units:

            separator = 2 if current_units else 0

            if (
                current_units
                and current_length + separator + len(unit)
                > chunk_size
            ):
                save_chunk()

                current_units = []
                current_length = 0
                current_pages = set()

            if current_units:
                current_length += 2

            current_units.append(unit)
            current_length += len(unit)
            current_pages.update(block.page_numbers)

    save_chunk()

    return chunks

def chunk_source(
    source: KnowledgeSource,
    chunk_size: int = 500,
    overlap: int = 100,
) -> list[KnowledgeChunk]:

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be >= 0 and smaller than chunk_size."
        )

    if source.blocks:
        return chunk_structured_source(
            source,
            chunk_size=chunk_size,
            overlap=overlap,
        )
    text = source.content.strip()

    if not text:
        return []


    # Fall back to fixed-size splitting when the text
    # has no whitespace boundaries.
    if not any(char.isspace() for char in text):
        fixed_chunks = split_fixed_size(
            text,
            chunk_size,
            overlap,
        )

        return [
            KnowledgeChunk(
                source_id=source.id,
                source_title=source.title,
                chunk_index=index,
                content=content,
            )
            for index, content in enumerate(fixed_chunks)
        ]

    units = split_into_units(text, chunk_size)

    chunks = []
    current_units = []
    current_length = 0

    def save_chunk():
        if not current_units:
            return

        content = "\n\n".join(current_units)

        chunks.append(
            KnowledgeChunk(
                source_id=source.id,
                source_title=source.title,
                chunk_index=len(chunks),
                content=content,
            )
        )

    for unit in units:
        separator_length = 2 if current_units else 0
        required_length = current_length + separator_length + len(unit)

        if current_units and required_length > chunk_size:
            save_chunk()

            # Reuse complete units for overlap.
            overlap_units = []
            overlap_length = 0

            for previous_unit in reversed(current_units):
                proposed_length = (
                    overlap_length
                    + len(previous_unit)
                    + (2 if overlap_units else 0)
                )

                if proposed_length > overlap:
                    break

                overlap_units.insert(0, previous_unit)
                overlap_length = proposed_length

            current_units = overlap_units
            current_length = overlap_length

            # Prevent overlap from consuming the entire
            # available space for the next unit.
            if (
                current_units
                and current_length + 2 + len(unit) > chunk_size
            ):
                current_units = []
                current_length = 0

        if current_units:
            current_length += 2

        current_units.append(unit)
        current_length += len(unit)

    save_chunk()

    return chunks
