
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
