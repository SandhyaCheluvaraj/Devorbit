
from knowledge.code_repair.languages.base import BaseCodeRepairHandler


class CodeRepairRegistry:
    def __init__(self):
        self._handlers: dict[str, BaseCodeRepairHandler] = {}

    def register(self, handler: BaseCodeRepairHandler) -> None:
        language = handler.language.strip().lower()

        if not language:
            raise ValueError("Handler language cannot be empty.")

        if language in self._handlers:
            raise ValueError(
                f"A repair handler is already registered for '{language}'."
            )

        self._handlers[language] = handler

    def get(self, language: str) -> BaseCodeRepairHandler | None:
        return self._handlers.get(language.strip().lower())

    def supported_languages(self) -> list[str]:
        return sorted(self._handlers.keys())
