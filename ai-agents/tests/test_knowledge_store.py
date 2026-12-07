
from knowledge.models import KnowledgeSource, SourceType
from knowledge.store import KnowledgeStore
from knowledge.content_blocks import ContentBlock, BlockType
from knowledge.models import KnowledgeSource, SourceType
from knowledge.store import KnowledgeStore

def make_source():
    return KnowledgeSource(
        title="Python Inheritance",
        content="Inheritance allows code reuse.",
        source_type=SourceType.NOTE,
    )


def test_save_and_get_source(tmp_path):
    store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    source = make_source()
    store.save(source)

    loaded = store.get(source.id)

    assert loaded is not None
    assert loaded.title == source.title
    assert loaded.content == source.content
    assert loaded.save_to_kb is True


def test_list_saved_sources(tmp_path):
    store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    store.save(make_source())
    store.save(make_source())

    assert len(store.list_sources()) == 2


def test_delete_saved_source(tmp_path):
    store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    source = make_source()
    store.save(source)

    assert store.delete(source.id) is True
    assert store.get(source.id) is None


def test_delete_missing_source(tmp_path):
    store = KnowledgeStore(
        str(tmp_path / "knowledge.json")
    )

    assert store.delete("missing-id") is False


def test_pdf_structured_blocks_persistence(tmp_path):
    storage_path = str(tmp_path / "knowledge.json")

    store = KnowledgeStore(storage_path)

    source = KnowledgeSource(
        title="Python Handbook.pdf",
        content="Python Inheritance",
        source_type=SourceType.PDF,
        save_to_kb=True,
        blocks=[
            ContentBlock(
                type=BlockType.HEADING,
                content="Python Inheritance",
                level=2,
                page_numbers=[6],
            ),
            ContentBlock(
                type=BlockType.PARAGRAPH,
                content="Inheritance allows code reuse.",
                page_numbers=[6, 7],
            ),
            ContentBlock(
                type=BlockType.CODE,
                content="class Dog(Animal): pass",
                language="python",
                page_numbers=[7],
            ),
        ],
    )

    store.save(source)

    # Simulate reopening the application.
    new_store = KnowledgeStore(storage_path)

    restored = new_store.get(source.id)

    assert restored is not None
    assert restored.id == source.id
    assert restored.title == source.title
    assert restored.content == source.content
    assert restored.source_type == SourceType.PDF
    assert restored.save_to_kb is True

    assert len(restored.blocks) == 3

    assert restored.blocks == source.blocks

    assert restored.blocks[0].type == BlockType.HEADING
    assert restored.blocks[0].level == 2
    assert restored.blocks[0].page_numbers == [6]

    assert restored.blocks[1].page_numbers == [6, 7]

    assert restored.blocks[2].type == BlockType.CODE
    assert restored.blocks[2].language == "python"
    assert restored.blocks[2].page_numbers == [7]

def test_legacy_source_without_blocks(tmp_path):
    import json

    storage_path = tmp_path / "knowledge.json"

    legacy_records = [
        {
            "id": "legacy-note-1",
            "title": "Python Notes",
            "content": "Python is a programming language.",
            "source_type": "note",
            "url": None,
            "save_to_kb": True,
        }
    ]

    storage_path.write_text(
        json.dumps(legacy_records),
        encoding="utf-8",
    )

    store = KnowledgeStore(str(storage_path))

    source = store.get("legacy-note-1")

    assert source is not None
    assert source.title == "Python Notes"
    assert source.source_type == SourceType.NOTE
    assert source.blocks == []
