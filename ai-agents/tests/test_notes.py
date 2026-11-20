
import pytest

from knowledge.models import SourceType
from knowledge.notes import extract_text_note


def test_extract_text_note(tmp_path):
    note = tmp_path / "python_notes.txt"
    note.write_text(
        "Python inheritance allows code reuse.",
        encoding="utf-8",
    )

    source = extract_text_note(str(note))

    assert source.title == "python_notes.txt"
    assert source.content == "Python inheritance allows code reuse."
    assert source.source_type == SourceType.NOTE
    assert source.save_to_kb is False
    assert source.id


def test_save_to_kb_flag(tmp_path):
    note = tmp_path / "saved_notes.txt"
    note.write_text("Important Python concepts.", encoding="utf-8")

    source = extract_text_note(
        str(note),
        save_to_kb=True,
    )

    assert source.save_to_kb is True


def test_empty_note(tmp_path):
    note = tmp_path / "empty.txt"
    note.write_text("   ", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        extract_text_note(str(note))


def test_unsupported_file_type(tmp_path):
    note = tmp_path / "notes.pdf"
    note.write_text("Some content", encoding="utf-8")

    with pytest.raises(ValueError, match="Only .txt"):
        extract_text_note(str(note))


def test_missing_file(tmp_path):
    missing = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        extract_text_note(str(missing))
