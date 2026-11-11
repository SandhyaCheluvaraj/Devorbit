
import unittest

from agents.agent import Agent
from providers.mock_provider import MockProvider
from tools.calculator import calculator
from tools.registry import ToolRegistry
from tools.text_analyzer import text_analyzer


class TestAgent(unittest.TestCase):

    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register("calculator", calculator)
        self.registry.register("text_analyzer", text_analyzer)

        self.agent = Agent(
            provider=MockProvider(),
            registry=self.registry,
            max_steps=5,
        )

    def test_calculator(self):
        response = self.agent.run("25 + 35")
        self.assertIn("60.0", response)

    def test_text_analyzer(self):
        response = self.agent.run(
            "analyze: DevOrbit is my AI workspace."
        )
        self.assertIn("word_count", response)
        self.assertIn("'word_count': 5", response)

    def test_division_by_zero(self):
        response = self.agent.run("10 / 0")
        self.assertIn("Cannot divide by zero", response)

    def test_unknown_request(self):
        response = self.agent.run("Hello DevOrbit")
        self.assertIn("I can calculate", response)

    def test_unknown_tool(self):
        class UnknownToolProvider:
            def decide_next(self, user_input, history):
                if history:
                    return {
                        "type": "final",
                        "content": "Handled tool error",
                    }
                return {
                    "type": "tool_call",
                    "tool": "nonexistent_tool",
                    "arguments": {},
                }

        agent = Agent(
            provider=UnknownToolProvider(),
            registry=self.registry,
        )

        response = agent.run("test")
        self.assertEqual(response, "Handled tool error")

    def test_max_steps(self):
        class RepeatingProvider:
            def decide_next(self, user_input, history):
                return {
                    "type": "tool_call",
                    "tool": "calculator",
                    "arguments": {
                        "a": 1,
                        "b": 1,
                        "operation": "add",
                    },
                }

        agent = Agent(
            provider=RepeatingProvider(),
            registry=self.registry,
            max_steps=2,
        )

        response = agent.run("test")
        self.assertIn("maximum execution steps", response)


if __name__ == "__main__":
    unittest.main()
