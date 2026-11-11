
import re
from typing import Any

from providers.base import BaseProvider
from agents.models import ToolCall, FinalResponse


class MockProvider(BaseProvider):
    """Simulates an AI model selecting tools."""

    def decide(self, user_input: str) -> dict[str, Any]:
        text = user_input.lower().strip()

        # Identify simple arithmetic requests
        match = re.fullmatch(
            r"(-?\d+(?:\.\d+)?)\s*([+\-*/])\s*(-?\d+(?:\.\d+)?)\s*\??",
            text,
        )

        if match:
            a, symbol, b = match.groups()

            operations = {
                "+": "add",
                "-": "subtract",
                "*": "multiply",
                "/": "divide",
            }

            return {
                "type": "tool_call",
                "tool": "calculator",
                "arguments": {
                    "a": float(a),
                    "b": float(b),
                    "operation": operations[symbol],
                },
            }

        # Identify explicit text-analysis requests
        if text.startswith("analyze:"):
            return {
                "type": "tool_call",
                "tool": "text_analyzer",
                "arguments": {
                    "text": user_input.split(":", 1)[1].strip()
                },
            }

        return {
            "type": "final",
            "content": (
                "I can calculate expressions like '25 + 35' "
                "or analyze text using 'analyze: your text'."
            ),
        }

    def decide_next(
        self,
        user_input: str,
        history: list[dict[str, Any]],
    ) -> ToolCall | FinalResponse:
        """Decide the next action based on execution history."""

        # Return the result after a tool has executed.
        if history:
            last_event = history[-1]

            if last_event["type"] == "tool_result":
                return FinalResponse(
                    content=str(last_event["result"])
                )

            if last_event["type"] == "tool_error":
                return FinalResponse(
                    content=str(last_event["error"])
                )

        # No previous tool execution: choose an action.
        decision = self.decide(user_input)

        if decision["type"] == "tool_call":
            return ToolCall(
                tool=decision["tool"],
                arguments=decision["arguments"],
            )

        return FinalResponse(
            content=decision["content"]
        )
