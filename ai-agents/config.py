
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
