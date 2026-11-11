
from unittest.mock import MagicMock

from agents.agent import Agent
from config import ProviderConfig
from providers.openai_provider import OpenAIProvider
from tools.calculator import calculator
from tools.registry import ToolRegistry


def test_agent_executes_openai_tool_call():
    config = ProviderConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key="test-key",
    )

    provider = OpenAIProvider(config)

    # First response: OpenAI requests calculator
    tool_response = MagicMock()
    tool_message = tool_response.choices[0].message
    tool_message.content = None

    mock_tool = MagicMock()
    mock_tool.id = "call_123"
    mock_tool.function.name = "calculator"
    mock_tool.function.arguments = (
        '{"a": 25, "b": 35, "operation": "add"}'
    )

    tool_message.tool_calls = [mock_tool]

    # Second response: OpenAI provides final answer
    final_response = MagicMock()
    final_message = final_response.choices[0].message
    final_message.tool_calls = None
    final_message.content = "25 + 35 = 60"

    provider.client.chat.completions.create = MagicMock(
        side_effect=[tool_response, final_response]
    )

    registry = ToolRegistry()
    registry.register("calculator", calculator)

    agent = Agent(
        provider=provider,
        registry=registry,
        max_steps=5,
    )

    result = agent.run("Calculate 25 + 35")

    assert result == "25 + 35 = 60"

    assert (
        provider.client.chat.completions.create.call_count
        == 2
    )

    # Verify calculator result was sent back to OpenAI
    second_request = (
        provider.client.chat.completions.create.call_args_list[1]
    )

    messages = second_request.kwargs["messages"]

    assert messages[-1]["role"] == "tool"
    assert messages[-1]["tool_call_id"] == "call_123"
    assert messages[-1]["content"] == "60"
