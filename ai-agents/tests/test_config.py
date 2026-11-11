
import pytest

from config import load_provider_config


@pytest.fixture(autouse=True)
def isolate_dotenv(monkeypatch):
    monkeypatch.setattr("config.load_dotenv", lambda: None)

def test_default_configuration(monkeypatch):
    monkeypatch.delenv("AI_PROVIDER", raising=False)
    monkeypatch.delenv("AI_MODEL", raising=False)
    monkeypatch.delenv("AI_API_KEY", raising=False)

    config = load_provider_config()

    assert config.provider == "mock"
    assert config.model == "mock-model"
    assert config.api_key is None


def test_valid_openai_configuration(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4o-mini")
    monkeypatch.setenv("AI_API_KEY", "test-api-key")

    config = load_provider_config()

    assert config.provider == "openai"
    assert config.model == "gpt-4o-mini"
    assert config.api_key == "test-api-key"


def test_unsupported_provider(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "unknown")

    with pytest.raises(ValueError, match="Unsupported AI provider"):
        load_provider_config()


def test_missing_api_key(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("AI_MODEL", "gpt-4o-mini")
    monkeypatch.delenv("AI_API_KEY", raising=False)

    with pytest.raises(ValueError, match="AI_API_KEY is required"):
        load_provider_config()
