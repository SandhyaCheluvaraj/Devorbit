
from agents.agent import Agent
from config import load_provider_config
from providers.factory import create_provider
from tools.calculator import calculator
from tools.registry import ToolRegistry
from tools.text_analyzer import text_analyzer


def main():
    registry = ToolRegistry()

    registry.register("calculator", calculator)
    registry.register("text_analyzer", text_analyzer)

    config = load_provider_config()
    provider = create_provider(config)
    agent = Agent(
        provider=provider,
        registry=registry,
        max_steps=5,
    )

    print("\nWelcome to DevOrbit AI Agent!")
    print(f"Active provider: {config.provider}")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            if not user_input:
                continue

            response = agent.run(user_input)
            print(f"Agent: {response}\n")

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        except Exception as error:
            print(f"Agent error: {error}\n")



if __name__ == "__main__":
    main()
