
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
    def run_with_trace(self, user_input: str) -> dict[str, Any]:
        """Run the agent and return its response and tool activity."""

        events: list[dict[str, Any]] = []
        history: list[dict[str, Any]] = []

        for step in range(self.max_steps):
            decision = self.provider.decide_next(
                user_input,
                history,
            )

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

            if isinstance(decision, FinalResponse):
                events.append({
                    "title": "Final response generated",
                    "detail": str(decision.content),
                })
                return {
                    "response": str(decision.content),
                    "events": events,
                }

            if not isinstance(decision, ToolCall):
                return {
                    "response": "Agent received an invalid decision.",
                    "events": events,
                }

            tool_name = decision.tool
            arguments = decision.arguments

            if not isinstance(tool_name, str) or not isinstance(arguments, dict):
                return {
                    "response": "Invalid tool call.",
                    "events": events,
                }

            events.append({
                "title": f"Tool selected: {tool_name}",
                "detail": f"Arguments: {arguments}",
            })

            try:
                result = self.registry.execute(
                    tool_name,
                    **arguments,
                )

                history.append({
                    "type": "tool_result",
                    "tool": tool_name,
                    "arguments": arguments,
                    "call_id": decision.call_id,
                    "result": result,
                })

                events.append({
                    "title": f"Tool executed: {tool_name}",
                    "detail": str(result),
                })

            except (ValueError, TypeError, ZeroDivisionError) as error:
                history.append({
                    "type": "tool_error",
                    "tool": tool_name,
                    "arguments": arguments,
                    "call_id": decision.call_id,
                    "error": str(error),
                })

                events.append({
                    "title": f"Tool failed: {tool_name}",
                    "detail": str(error),
                })

        return {
            "response": "Agent stopped: maximum execution steps reached.",
            "events": events,
        }
    def run(self, user_input: str) -> str:
        """Run the agent and return only its final response."""
        result = self.run_with_trace(user_input)
        return result["response"]