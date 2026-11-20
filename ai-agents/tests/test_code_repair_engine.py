
from knowledge.code_repair.engine import CodeRepairEngine
from knowledge.code_repair.models import (
    CodeRepairRequest,
    CodeRepairResult,
    RepairStatus,
)
from knowledge.code_repair.registry import CodeRepairRegistry
from knowledge.code_repair.languages.base import BaseCodeRepairHandler


class FakePythonHandler(BaseCodeRepairHandler):
    @property
    def language(self) -> str:
        return "python"

    def repair(self, code: str) -> CodeRepairResult:
        return CodeRepairResult(
            original_code=code,
            repaired_code=code,
            language=self.language,
            status=RepairStatus.UNCHANGED,
            is_valid=True,
        )

    def validate(self, code: str) -> bool:
        return True


def test_unknown_language_does_not_modify_code():
    engine = CodeRepairEngine(CodeRepairRegistry())

    result = engine.repair(
        CodeRepairRequest(code="some code")
    )

    assert result.status == RepairStatus.UNSUPPORTED
    assert result.repaired_code == "some code"


def test_unregistered_language_does_not_modify_code():
    engine = CodeRepairEngine(CodeRepairRegistry())

    result = engine.repair(
        CodeRepairRequest(
            code="console.log('Hello')",
            language="javascript",
        )
    )

    assert result.status == RepairStatus.UNSUPPORTED
    assert result.repaired_code == "console.log('Hello')"


def test_registered_handler_is_selected():
    registry = CodeRepairRegistry()
    registry.register(FakePythonHandler())

    engine = CodeRepairEngine(registry)

    result = engine.repair(
        CodeRepairRequest(
            code="print('Hello')",
            language="python",
        )
    )

    assert result.language == "python"
    assert result.status == RepairStatus.UNCHANGED


def test_duplicate_handler_registration_is_rejected():
    import pytest

    registry = CodeRepairRegistry()
    registry.register(FakePythonHandler())

    with pytest.raises(ValueError):
        registry.register(FakePythonHandler())
