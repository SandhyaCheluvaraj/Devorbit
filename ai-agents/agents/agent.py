
from typing import Any

from providers.base import BaseProvider
from tools.registry import ToolRegistry
from agents.models import ToolCall, FinalResponse


class Agent:
    def __init__(
        self,
        provider: BaseProvider,
        registry: ToolRegistry,
        max_steps: int = 5,
    ):
        if max_steps < 1:
            raise ValueError("max_steps must be at least 1")

        self.provider = provider
        self.registry = registry
        self.max_steps = max_steps

    def run(self, user_input: str) -> str:
        """Run the agent until a final answer or step limit."""

        history: list[dict[str, Any]] = []

        for step in range(self.max_steps):
            decision = self.provider.decide_next(
                user_input,
                history,
            )

            # Backward compatibility with dictionary-based providers
            if isinstance(decision, dict):
                if decision.get("type") == "tool_call":
                    decision = ToolCall(
                        tool=decision.get("tool"),
                        arguments=decision.get("arguments", {}),
                    )
                elif decision.get("type") == "final":
                    decision = FinalResponse(
                        content=decision.get("content", ""),
                    )
                else:
                    return "Agent received an invalid decision."

            print(f"Step {step + 1}: {decision.type}")

            # Final response
            if isinstance(decision, FinalResponse):
                return str(decision.content)

            # Tool call
            if not isinstance(decision, ToolCall):
                return "Agent received an invalid decision."

            tool_name = decision.tool
            arguments = decision.arguments
            call_id = decision.call_id

            if not isinstance(tool_name, str):
                return "Invalid tool name."

            if not isinstance(arguments, dict):
                return "Invalid tool arguments."

            try:
                result = self.registry.execute(
                    tool_name,
                    **arguments,
                )
                history.append({
                    "type": "tool_result",
                    "tool": tool_name,
                    "arguments": arguments,
                    "call_id": call_id,
                    "result": result,
                })


            except (ValueError, TypeError, ZeroDivisionError) as error:
                history.append({
                    "type": "tool_error",
                    "tool": tool_name,
                    "arguments": arguments,
                    "call_id": call_id,
                    "error": str(error),
                })

        return "Agent stopped: maximum execution steps reached."
