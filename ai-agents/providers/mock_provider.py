
import re
from typing import Any


class MockProvider:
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
    ) -> dict[str, Any]:
        """Decide what to do next using previous tool results."""

        if history:
            last_result = history[-1]

            if last_result["type"] == "tool_result":
                return {
                    "type": "final",
                    "content": (
                        f"Tool '{last_result['tool']}' returned: "
                        f"{last_result['result']}"
                    ),
                }

            if last_result["type"] == "tool_error":
                return {
                    "type": "final",
                    "content": (
                        f"Tool '{last_result['tool']}' failed: "
                        f"{last_result['error']}"
                    ),
                }

        return self.decide(user_input)
