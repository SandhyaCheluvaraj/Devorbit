
from pathlib import Path

from qdrant_client import QdrantClient


def create_qdrant_client(
    mode: str = "local",
    storage_path: str = "data/qdrant",
    url: str = "http://localhost:6333",
    api_key: str | None = None,
) -> QdrantClient:

    mode = mode.strip().lower()

    if mode == "local":
        Path(storage_path).mkdir(
            parents=True,
            exist_ok=True,
        )

        return QdrantClient(path=storage_path)

    if mode == "server":
        return QdrantClient(
            url=url,
            api_key=api_key,
        )

    raise ValueError(
        f"Unsupported Qdrant mode: {mode}"
    )
