from abc import ABC, abstractmethod
from typing import Any

from agents.models import AgentDecision


class BaseProvider(ABC):

    @abstractmethod
    def decide_next(
        self,
        user_input: str,
        history: list[dict[str, Any]],
    ) -> AgentDecision:
        """Return a structured agent decision."""
        ...