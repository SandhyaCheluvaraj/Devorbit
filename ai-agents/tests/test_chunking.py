
import pytest

from knowledge.models import KnowledgeSource, SourceType
from knowledge.chunking import chunk_source


def make_source(content: str) -> KnowledgeSource:
    return KnowledgeSource(
        title="Python Notes",
        content=content,
        source_type=SourceType.NOTE,
    )


def test_short_content_creates_one_chunk():
    source = make_source("Python inheritance")

    chunks = chunk_source(source, chunk_size=100, overlap=20)

    assert len(chunks) == 1
    assert chunks[0].content == "Python inheritance"
    assert chunks[0].source_id == source.id
    assert chunks[0].source_title == source.title


def test_long_content_creates_multiple_chunks():
    source = make_source("A" * 1200)

    chunks = chunk_source(source, chunk_size=500, overlap=100)

    assert len(chunks) == 3
    assert [len(chunk.content) for chunk in chunks] == [
        500, 500, 400
    ]


def test_chunks_have_correct_overlap():
    source = make_source("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

    chunks = chunk_source(source, chunk_size=10, overlap=3)

    assert chunks[0].content[-3:] == chunks[1].content[:3]


def test_chunk_indices_are_sequential():
    source = make_source("A" * 1200)

    chunks = chunk_source(source, chunk_size=500, overlap=100)

    assert [chunk.chunk_index for chunk in chunks] == [0, 1, 2]


def test_empty_content_returns_no_chunks():
    source = make_source("   ")

    chunks = chunk_source(source)

    assert chunks == []


def test_invalid_chunk_settings():
    source = make_source("Some content")

    with pytest.raises(ValueError):
        chunk_source(source, chunk_size=0)

    with pytest.raises(ValueError):
        chunk_source(source, chunk_size=100, overlap=100)

    with pytest.raises(ValueError):
        chunk_source(source, chunk_size=100, overlap=-1)


def test_python_code_block_is_preserved():
    from knowledge.chunking import chunk_source
    from knowledge.models import KnowledgeSource, SourceType

    code = """```python
class Student(Person):
    def __init__(self, name):
        super().__init__(name)
```"""

    source = KnowledgeSource(
        title="Python Inheritance",
        content=(
            "This is an example of inheritance.\n\n"
            + code
            + "\n\nThe child calls its parent."
        ),
        source_type=SourceType.NOTE,
    )

    chunks = chunk_source(
        source,
        chunk_size=50,
        overlap=10,
    )

    assert any(code in chunk.content for chunk in chunks)
