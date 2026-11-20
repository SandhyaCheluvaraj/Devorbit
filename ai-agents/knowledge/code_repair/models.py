
from dataclasses import dataclass, field
from enum import Enum


class RepairStatus(str, Enum):
    UNCHANGED = "unchanged"
    REPAIRED = "repaired"
    FAILED = "failed"
    UNSUPPORTED = "unsupported"


@dataclass
class CodeRepairRequest:
    code: str
    language: str | None = None


@dataclass
class CodeRepairResult:
    original_code: str
    repaired_code: str
    language: str | None
    status: RepairStatus
    is_valid: bool | None = None
    warnings: list[str] = field(default_factory=list)
