
from pathlib import Path

from knowledge.models import KnowledgeSource, SourceType


def extract_text_note(
    file_path: str,
    save_to_kb: bool = False,
) -> KnowledgeSource:
    """Extract readable content from a local .txt file."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Note file not found: {file_path}"
        )

    if path.suffix.lower() != ".txt":
        raise ValueError(
            "Only .txt files are supported for now."
        )

    if path.stat().st_size > 2_000_000:
        raise ValueError(
            "Note file is too large."
        )

    content = path.read_text(encoding="utf-8-sig")
    content = content.strip()

    if not content:
        raise ValueError(
            "Note file is empty."
        )

    return KnowledgeSource(
        title=path.name,
        content=content,
        source_type=SourceType.NOTE,
        save_to_kb=save_to_kb,
    )
