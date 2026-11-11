import pytest
from unittest.mock import patch

from main import main
from config import ProviderConfig
from agents.agent import Agent

def test_cli_accepts_input_and_exits(capsys):
    user_inputs = ["25 + 35", "exit"]

    mock_config = ProviderConfig(
        provider="mock",
        model="mock-model",
    )

    with (
        patch("main.load_provider_config", return_value=mock_config),
        patch("builtins.input", side_effect=user_inputs),
    ):
        main()

    output = capsys.readouterr().out

    assert "Welcome to DevOrbit AI Agent!" in output
    assert "Active provider: mock" in output
    assert "Agent: 60.0" in output
    assert "Goodbye!" in output

def test_cli_ignores_empty_input_and_quits(capsys):
    mock_config = ProviderConfig(
        provider="mock",
        model="mock-model",
    )

    user_inputs = [
        "",
        "   ",
        "10 + 20",
        "quit",
    ]

    with (
        patch("main.load_provider_config", return_value=mock_config),
        patch("builtins.input", side_effect=user_inputs),
    ):
        main()

    output = capsys.readouterr().out

    assert "Agent: 30.0" in output
    assert output.count("Agent:") == 1
    assert "Goodbye!" in output

@pytest.mark.parametrize(
    "interruption",
    [KeyboardInterrupt, EOFError],
)
def test_cli_handles_interruption(interruption, capsys):
    mock_config = ProviderConfig(
        provider="mock",
        model="mock-model",
    )

    with (
        patch("main.load_provider_config", return_value=mock_config),
        patch("builtins.input", side_effect=interruption),
    ):
        main()

    output = capsys.readouterr().out

    assert "Goodbye!" in output

def test_cli_recovers_from_agent_error(capsys):
    mock_config = ProviderConfig(
        provider="mock",
        model="mock-model",
    )

    user_inputs = [
        "first request",
        "25 + 35",
        "exit",
    ]

    original_run = Agent.run

    def simulate_agent_run(self, user_input):
        if user_input == "first request":
            raise RuntimeError("Simulated agent failure")

        return original_run(self, user_input)

    with (
        patch("main.load_provider_config", return_value=mock_config),
        patch("builtins.input", side_effect=user_inputs),
        patch("main.Agent.run", new=simulate_agent_run),
    ):
        main()

    output = capsys.readouterr().out

    assert "Agent error: Simulated agent failure" in output
    assert "Agent: 60.0" in output
    assert "Goodbye!" in output
