
import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class ProviderConfig:
    provider: str
    model: str
    api_key: str | None = None


def load_provider_config() -> ProviderConfig:
    load_dotenv()

    provider = os.getenv("AI_PROVIDER", "mock").strip().lower()
    model = os.getenv("AI_MODEL", "mock-model").strip()
    api_key = os.getenv("AI_API_KEY")

    if provider not in {"mock", "openai", "groq"}:
        raise ValueError(
            f"Unsupported AI provider: {provider}"
        )

    if not model:
        raise ValueError("AI_MODEL cannot be empty")

    if provider in {"openai", "groq"} and not api_key:
        raise ValueError(
            f"AI_API_KEY is required for {provider}"
        )

    return ProviderConfig(
        provider=provider,
        model=model,
        api_key=api_key,
    )


@dataclass(frozen=True)
class RetrievalConfig:
    retrieval_mode: str
    embedding_model: str
    qdrant_mode: str
    qdrant_storage_path: str
    qdrant_url: str
    qdrant_collection: str
    qdrant_api_key: str | None = None


def load_retrieval_config() -> RetrievalConfig:
    load_dotenv()

    retrieval_mode = os.getenv(
        "KNOWLEDGE_RETRIEVAL_MODE", "keyword"
    ).strip().lower()

    qdrant_mode = os.getenv(
        "QDRANT_MODE", "local"
    ).strip().lower()

    if retrieval_mode not in {"keyword", "semantic"}:
        raise ValueError(
            f"Unsupported retrieval mode: {retrieval_mode}"
        )

    if qdrant_mode not in {"local", "server"}:
        raise ValueError(
            f"Unsupported Qdrant mode: {qdrant_mode}"
        )

    return RetrievalConfig(
        retrieval_mode=retrieval_mode,
        embedding_model=os.getenv(
            "EMBEDDING_MODEL", "all-MiniLM-L6-v2"
        ),
        qdrant_mode=qdrant_mode,
        qdrant_storage_path=os.getenv(
            "QDRANT_STORAGE_PATH", "data/qdrant"
        ),
        qdrant_url=os.getenv(
            "QDRANT_URL", "http://localhost:6333"
        ),
        qdrant_collection=os.getenv(
            "QDRANT_COLLECTION", "knowledge_chunks"
        ),
        qdrant_api_key=os.getenv("QDRANT_API_KEY"),
    )

@dataclass(frozen=True)
class SecurityConfig:
    kb_delete_password: str


def load_security_config() -> SecurityConfig:
    load_dotenv()

    password = os.getenv("KB_DELETE_PASSWORD")

    if not password or not password.strip():
        raise ValueError(
            "KB_DELETE_PASSWORD must be configured"
        )

    return SecurityConfig(
        kb_delete_password=password,
    )