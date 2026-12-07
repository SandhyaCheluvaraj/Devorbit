from openai import OpenAI

from config import ProviderConfig


def create_llm_client(config: ProviderConfig) -> OpenAI:
    """Create a client for the configured LLM provider."""

    if not config.api_key:
        raise ValueError("AI_API_KEY is required")

    if config.provider == "openai":
        return OpenAI(
            api_key=config.api_key,
            timeout=30.0,
            max_retries=2,
        )

    if config.provider == "groq":
        return OpenAI(
            api_key=config.api_key,
            base_url="https://api.groq.com/openai/v1",
            timeout=30.0,
            max_retries=2,
        )

    raise ValueError(
        f"Unsupported LLM provider: {config.provider}"
    )
