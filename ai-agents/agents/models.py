
from dataclasses import dataclass, field
from typing import Any, Literal


@dataclass
class ToolCall:
    tool: str
    arguments: dict[str, Any] = field(default_factory=dict)
    type: Literal["tool_call"] = "tool_call"


@dataclass
class FinalResponse:
    content: str
    type: Literal["final"] = "final"


AgentDecision = ToolCall | FinalResponse
