from unittest.mock import patch

import pytest

from knowledge.parsers.docling_parser import DoclingParser
from types import SimpleNamespace
from pathlib import Path

from docling.datamodel.base_models import ConversionStatus
from docling_core.types.doc import DocItemLabel

from knowledge.models import SourceType
from knowledge.content_blocks import BlockType


@pytest.fixture
def parser():
    with patch(
        "knowledge.parsers.docling_parser.DocumentConverter"
    ):
        yield DoclingParser()


def test_parse_nonexistent_file(parser, tmp_path):
    file_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        parser.parse(str(file_path))


def test_parse_unsupported_file(parser, tmp_path):
    file_path = tmp_path / "notes.txt"
    file_path.write_text("Python programming notes")

    with pytest.raises(ValueError):
        parser.parse(str(file_path))

def test_parse_pdf_success(parser, tmp_path):
    file_path = tmp_path / "notes.pdf"
    file_path.touch()

    item = SimpleNamespace(
        text="Python supports inheritance.",
        label=DocItemLabel.TEXT,
        prov=[
            SimpleNamespace(page_no=2),
            SimpleNamespace(page_no=2),
        ],
    )

    document = SimpleNamespace(
        export_to_markdown=lambda: (
            "Python supports inheritance."
        ),
        iterate_items=lambda: iter([(item, 0)]),
    )

    parser.converter.convert.return_value = SimpleNamespace(
        status=ConversionStatus.SUCCESS,
        document=document,
    )

    source = parser.parse(
        str(file_path),
        page_range=(1, 5),
        save_to_kb=True,
    )

    assert source.title == "notes.pdf"
    assert source.source_type == SourceType.PDF
    assert source.save_to_kb is True
    assert source.content == "Python supports inheritance."

    assert len(source.blocks) == 1
    assert source.blocks[0].type == BlockType.PARAGRAPH
    assert source.blocks[0].page_numbers == [2]

    parser.converter.convert.assert_called_once_with(
        Path(file_path),
        page_range=(1, 5),
    )

def test_parse_conversion_failure(parser, tmp_path):
    file_path = tmp_path / "notes.pdf"
    file_path.touch()

    parser.converter.convert.return_value = SimpleNamespace(
        status=ConversionStatus.FAILURE,
    )

    with pytest.raises(
        ValueError,
        match="PDF conversion failed",
    ):
        parser.parse(str(file_path))

def test_parse_empty_content(parser, tmp_path):
    file_path = tmp_path / "empty.pdf"
    file_path.touch()

    document = SimpleNamespace(
        export_to_markdown=lambda: "   ",
    )

    parser.converter.convert.return_value = SimpleNamespace(
        status=ConversionStatus.SUCCESS,
        document=document,
    )

    with pytest.raises(
        ValueError,
        match="No content extracted",
    ):
        parser.parse(str(file_path))