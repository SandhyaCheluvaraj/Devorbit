
from knowledge.models import KnowledgeSource, SourceType


def test_create_webpage_source():
    source = KnowledgeSource(
        title="Python Inheritance",
        content="Inheritance allows a class to reuse behavior.",
        source_type=SourceType.WEBPAGE,
        url="https://www.w3schools.com/python/python_inheritance.asp",
    )

    assert source.title == "Python Inheritance"
    assert source.source_type == SourceType.WEBPAGE
    assert source.save_to_kb is False
    assert source.id


def test_create_note_source():
    source = KnowledgeSource(
        title="My Python Notes",
        content="A class is a blueprint for creating objects.",
        source_type=SourceType.NOTE,
        save_to_kb=True,
    )

    assert source.source_type == SourceType.NOTE
    assert source.url is None
    assert source.save_to_kb is True


def test_each_source_has_unique_id():
    first = KnowledgeSource(
        title="First",
        content="First note",
        source_type=SourceType.NOTE,
    )

    second = KnowledgeSource(
        title="Second",
        content="Second note",
        source_type=SourceType.NOTE,
    )

    assert first.id != second.id
