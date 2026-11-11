
from agents.agent import Agent
from providers.mock_provider import MockProvider
from tools.calculator import calculator
from tools.registry import ToolRegistry
from tools.text_analyzer import text_analyzer


def main():
    registry = ToolRegistry()

    registry.register("calculator", calculator)
    registry.register("text_analyzer", text_analyzer)

    provider = MockProvider()

    agent = Agent(
        provider=provider,
        registry=registry,
        max_steps=5,
    )

    requests = [
        "25 + 35",
        "analyze: DevOrbit is my AI workspace.",
        "10 / 0",
        "Hello DevOrbit",
    ]

    for request in requests:
        print(f"\nUser: {request}")
        response = agent.run(request)
        print(f"Agent: {response}")


if __name__ == "__main__":
    main()
