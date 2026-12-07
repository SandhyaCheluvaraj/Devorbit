import pytest


@pytest.fixture(autouse=True)
def isolate_retrieval_config(monkeypatch):
    monkeypatch.setenv(
        "KNOWLEDGE_RETRIEVAL_MODE",
        "keyword",
    )