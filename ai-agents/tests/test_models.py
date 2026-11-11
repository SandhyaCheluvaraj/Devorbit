
import unittest

from agents.models import ToolCall, FinalResponse


class TestAgentModels(unittest.TestCase):

    def test_tool_call(self):
        decision = ToolCall(
            tool="calculator",
            arguments={
                "a": 10,
                "b": 20,
                "operation": "add",
            },
        )

        self.assertEqual(decision.type, "tool_call")
        self.assertEqual(decision.tool, "calculator")
        self.assertEqual(decision.arguments["a"], 10)

    def test_final_response(self):
        decision = FinalResponse(
            content="The result is 30."
        )

        self.assertEqual(decision.type, "final")
        self.assertEqual(decision.content, "The result is 30.")


if __name__ == "__main__":
    unittest.main()
