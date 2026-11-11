
from unittest.mock import patch

from main import main
from agents.agent import Agent
from agents.models import FinalResponse, ToolCall
from providers.base import BaseProvider
from tools.calculator import calculator
from tools.registry import ToolRegistry


def test_complete_mock_agent_workflow(monkeypatch, capsys):
    """
    Verify the complete application workflow:
    configuration -> provider factory -> agent -> tool -> CLI.
    """

    # Use mock provider without requiring an API key.
    monkeypatch.setenv("AI_PROVIDER", "mock")
    monkeypatch.setenv("AI_MODEL", "mock-model")
    monkeypatch.delenv("AI_API_KEY", raising=False)

    # Simulate a user calculation followed by exit.
    with patch("builtins.input", side_effect=["25 + 35", "exit"]):
        main()

    output = capsys.readouterr().out

    assert "Welcome to DevOrbit AI Agent!" in output
    assert "Active provider: mock" in output
    assert "Agent: 60.0" in output
    assert "Goodbye!" in output

def test_agent_recovers_from_invalid_tool_arguments():
    class InvalidArgumentsProvider(BaseProvider):
        def decide_next(self, user_input, history):
            if not history:
                return ToolCall(
                    tool="calculator",
                    arguments={
                        "a": "hello",
                        "b": 5,
                        "operation": "add",
                    },
                )

            assert history[-1]["type"] == "tool_error"
            assert history[-1]["tool"] == "calculator"
            assert "error" in history[-1]

            return FinalResponse(
                content="The calculator received invalid arguments."
            )

    registry = ToolRegistry()
    registry.register("calculator", calculator)

    agent = Agent(
        provider=InvalidArgumentsProvider(),
        registry=registry,
        max_steps=5,
    )

    result = agent.run("Calculate hello + 5")

    assert result == (
        "The calculator received invalid arguments."
    )
