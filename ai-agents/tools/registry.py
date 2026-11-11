
from collections.abc import Callable
from typing import Any


class ToolRegistry:
    def __init__(self):
        self.tools: dict[str, Callable[..., Any]] = {}

    def register(self, name: str, function: Callable[..., Any]):
        """Register a tool by name."""
        if name in self.tools:
            raise ValueError(f"Tool '{name}' is already registered")

        self.tools[name] = function

    def execute(self, name: str, **kwargs):
        """Execute a registered tool."""
        if name not in self.tools:
            raise ValueError(f"Tool '{name}' not found")

        return self.tools[name](**kwargs)

    def list_tools(self):
        """Return the names of available tools."""
        return list(self.tools.keys())
