
from config import ProviderConfig
from providers.base import BaseProvider
from providers.mock_provider import MockProvider
from providers.openai_provider import OpenAIProvider


def create_provider(config: ProviderConfig) -> BaseProvider:
    """Create the AI provider specified by the configuration."""

    if config.provider == "mock":
        return MockProvider()

    if config.provider == "openai":
        return OpenAIProvider(config)

    raise ValueError(
        f"Unsupported AI provider: {config.provider}"
    )
