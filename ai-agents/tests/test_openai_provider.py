import pytest
from unittest.mock import MagicMock

from agents.models import FinalResponse, ToolCall
from config import ProviderConfig
from providers.openai_provider import OpenAIProvider


def test_openai_provider_returns_final_response():
    # Arrange: create provider with a dummy API key
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    # Mock the OpenAI API response
    mock_response = MagicMock()
    mock_response.choices[0].message.tool_calls = None
    mock_response.choices[0].message.content = (
        "Hello from DevOrbit!"
    )

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    # Act: execute provider decision
    result = provider.decide_next(
        user_input="Hello",
        history=[],
    )

    # Assert: verify structured response
    assert isinstance(result, FinalResponse)
    assert result.content == "Hello from DevOrbit!"

    # Verify the correct model was requested
    provider.client.chat.completions.create.assert_called_once()
    call_kwargs = (
        provider.client.chat.completions.create.call_args.kwargs
    )
    assert call_kwargs["model"] == "gpt-4o-mini"
    assert call_kwargs["messages"][-1] == {
        "role": "user",
        "content": "Hello",
    }

def test_openai_provider_requires_api_key():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key=None,
    )

    with pytest.raises(
        ValueError,
        match="OpenAI API key is required",
    ):
        OpenAIProvider(config)


def test_openai_provider_rejects_empty_response():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    # Simulate an API response without content
    mock_response = MagicMock()
    mock_response.choices[0].message.tool_calls = None
    mock_response.choices[0].message.content = None

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    with pytest.raises(
        ValueError,
        match="OpenAI returned an empty response",
    ):
        provider.decide_next(
            user_input="Hello",
            history=[],
        )

def test_openai_provider_handles_api_failure():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    # Simulate an API failure
    provider.client.chat.completions.create = MagicMock(
        side_effect=RuntimeError("Simulated API failure")
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated API failure",
    ):
        provider.decide_next(
            user_input="Hello",
            history=[],
        )

def test_openai_provider_returns_tool_call():
    # Arrange
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    # Simulate OpenAI requesting calculator
    mock_response = MagicMock()
    mock_message = mock_response.choices[0].message

    mock_message.content = None
    mock_message.tool_calls = [
        MagicMock()
    ]

    mock_tool = mock_message.tool_calls[0]
    mock_tool.id = "call_test_123"
    mock_tool.function.name = "calculator"
    mock_tool.function.arguments = (
        '{"a": 25, "b": 35, "operation": "add"}'
    )

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    # Act
    result = provider.decide_next(
        user_input="Calculate 25 + 35",
        history=[],
    )

    # Assert
    assert isinstance(result, ToolCall)
    assert result.call_id == "call_test_123"
    assert result.tool == "calculator"
    assert result.arguments == {
        "a": 25,
        "b": 35,
        "operation": "add",
    }

    # Verify tools were advertised to OpenAI
    request = (
        provider.client.chat.completions.create.call_args.kwargs
    )

    assert request["tool_choice"] == "auto"
    assert request["parallel_tool_calls"] is False
    assert len(request["tools"]) == 2

def test_openai_provider_receives_tool_result():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    mock_response = MagicMock()
    mock_message = mock_response.choices[0].message

    mock_message.tool_calls = None
    mock_message.content = "25 + 35 = 60"

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    history = [
        {
            "type": "tool_result",
            "tool": "calculator",
            "arguments": {
                "a": 25,
                "b": 35,
                "operation": "add",
            },
            "call_id": "call_test_123",
            "result": 60,
        }
    ]

    result = provider.decide_next(
        user_input="Calculate 25 + 35",
        history=history,
    )

    assert isinstance(result, FinalResponse)
    assert result.content == "25 + 35 = 60"

    request = (
        provider.client.chat.completions.create.call_args.kwargs
    )

    messages = request["messages"]

    assert messages[2]["role"] == "assistant"
    assert (
        messages[2]["tool_calls"][0]["id"]
        == "call_test_123"
    )

    assert messages[3]["role"] == "tool"
    assert messages[3]["tool_call_id"] == "call_test_123"
    assert messages[3]["content"] == "60"

def test_openai_provider_rejects_invalid_tool_json():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    mock_response = MagicMock()
    mock_message = mock_response.choices[0].message
    mock_message.content = None

    mock_tool = MagicMock()
    mock_tool.id = "call_invalid"
    mock_tool.function.name = "calculator"
    mock_tool.function.arguments = "{invalid json"

    mock_message.tool_calls = [mock_tool]

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    with pytest.raises(
        ValueError,
        match="OpenAI returned invalid tool arguments",
    ):
        provider.decide_next(
            user_input="Calculate 25 + 35",
            history=[],
        )

def test_openai_provider_rejects_multiple_tool_calls():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    mock_response = MagicMock()
    mock_message = mock_response.choices[0].message

    # Simulate two tool calls in one response
    mock_message.tool_calls = [
        MagicMock(),
        MagicMock(),
    ]

    provider.client.chat.completions.create = MagicMock(
        return_value=mock_response
    )

    with pytest.raises(
        ValueError,
        match="Expected exactly one OpenAI tool call",
    ):
        provider.decide_next(
            user_input="Calculate and analyze",
            history=[],
        )
