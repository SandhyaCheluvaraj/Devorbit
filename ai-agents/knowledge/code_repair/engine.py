
from knowledge.code_repair.models import (
    CodeRepairRequest,
    CodeRepairResult,
    RepairStatus,
)
from knowledge.code_repair.registry import CodeRepairRegistry


class CodeRepairEngine:
    def __init__(self, registry: CodeRepairRegistry):
        self.registry = registry

    def repair(self, request: CodeRepairRequest) -> CodeRepairResult:
        language = (
            request.language.strip().lower()
            if request.language
            else None
        )

        if not language:
            return CodeRepairResult(
                original_code=request.code,
                repaired_code=request.code,
                language=None,
                status=RepairStatus.UNSUPPORTED,
                warnings=[
                    "Programming language is unknown. "
                    "Code was left unchanged."
                ],
            )

        handler = self.registry.get(language)

        if handler is None:
            return CodeRepairResult(
                original_code=request.code,
                repaired_code=request.code,
                language=language,
                status=RepairStatus.UNSUPPORTED,
                warnings=[
                    f"No repair handler is registered for '{language}'."
                ],
            )

        return handler.repair(request.code)
