
from contextlib import contextmanager
from functools import lru_cache
from threading import RLock

from config import load_retrieval_config

from knowledge.embeddings.sentence_transformer import (
    SentenceTransformerProvider,
)
from knowledge.vector_store.client_factory import (
    create_qdrant_client,
)
from knowledge.vector_store.qdrant_store import (
    QdrantVectorStore,
)
from knowledge.indexing import KnowledgeIndexer
from knowledge.models import KnowledgeSource
from qdrant_client import models

_runtime_lock = RLock()


@lru_cache(maxsize=1)
def get_embedding_provider(model_name: str):
    return SentenceTransformerProvider(
        model_name=model_name
    )


@contextmanager
def get_vector_store():

    config = load_retrieval_config()

    with _runtime_lock:

        provider = get_embedding_provider(
            config.embedding_model
        )

        client = create_qdrant_client(
            mode=config.qdrant_mode,
            storage_path=config.qdrant_storage_path,
            url=config.qdrant_url,
            api_key=config.qdrant_api_key,
        )

        try:
            yield QdrantVectorStore(
                client=client,
                embedding_provider=provider,
                collection_name=config.qdrant_collection,
            )

        finally:
            client.close()


def index_saved_source(source: KnowledgeSource) -> int:

    config = load_retrieval_config()

    if config.retrieval_mode != "semantic":
        return 0

    with get_vector_store() as vector_store:
        indexer = KnowledgeIndexer(vector_store)
        return indexer.index_source(source)
def delete_indexed_source(source_id: str) -> None:

    if not source_id.strip():
        raise ValueError("Source ID cannot be empty.")

    config = load_retrieval_config()

    with _runtime_lock:

        client = create_qdrant_client(
            mode=config.qdrant_mode,
            storage_path=config.qdrant_storage_path,
            url=config.qdrant_url,
            api_key=config.qdrant_api_key,
        )

        try:
            if not client.collection_exists(
                config.qdrant_collection
            ):
                return

            client.delete(
                collection_name=config.qdrant_collection,
                points_selector=models.FilterSelector(
                    filter=models.Filter(
                        must=[
                            models.FieldCondition(
                                key="source_id",
                                match=models.MatchValue(
                                    value=source_id,
                                ),
                            )
                        ]
                    )
                ),
                wait=True,
            )

        finally:
            client.close()