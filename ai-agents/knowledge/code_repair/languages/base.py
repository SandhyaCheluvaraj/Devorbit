
from abc import ABC, abstractmethod

from knowledge.code_repair.models import CodeRepairResult


class BaseCodeRepairHandler(ABC):
    @property
    @abstractmethod
    def language(self) -> str:
        """Return the supported programming language."""

    @abstractmethod
    def repair(self, code: str) -> CodeRepairResult:
        """Attempt to repair the supplied code."""

    @abstractmethod
    def validate(self, code: str) -> bool:
        """Check whether the code is syntactically valid."""
