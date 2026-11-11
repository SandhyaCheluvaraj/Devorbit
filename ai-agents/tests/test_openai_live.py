
import os

import pytest

from config import ProviderConfig
from providers.openai_provider import OpenAIProvider


@pytest.mark.live
def test_live_openai_connection():
    if os.getenv("RUN_LIVE_OPENAI_TEST") != "1":
        pytest.skip("Live OpenAI testing is disabled")

    api_key = os.getenv("AI_API_KEY")

    if not api_key:
        pytest.skip("No OpenAI API key configured")

    config = ProviderConfig(
        provider="openai",
        model=os.getenv("AI_MODEL", "gpt-4o-mini"),
        api_key=api_key,
    )

    provider = OpenAIProvider(config)

    response = provider.decide_next(
        user_input="Reply with the word READY.",
        history=[],
    )

    assert response is not None
