import pytest
from config import ProviderConfig
from providers.factory import create_provider
from providers.mock_provider import MockProvider
from providers.openai_provider import OpenAIProvider

def test_factory_creates_mock_provider():
    config = ProviderConfig(
        provider="mock",
        model="mock-model",
    )

    provider = create_provider(config)

    assert isinstance(provider, MockProvider)

def test_factory_creates_openai_provider():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-api-key",
    )

    provider = create_provider(config)

    assert isinstance(provider, OpenAIProvider)
    assert provider.model == "gpt-4o-mini"

def test_factory_rejects_unsupported_provider():
    config = ProviderConfig(
        provider="unknown",
        model="test-model",
    )

    with pytest.raises(
        ValueError,
        match="Unsupported AI provider",
    ):
        create_provider(config)
