
from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4


class SourceType(str, Enum):
    NOTE = "note"
    WEBPAGE = "webpage"


@dataclass
class KnowledgeSource:
    title: str
    content: str
    source_type: SourceType
    url: str | None = None
    save_to_kb: bool = False
    id: str = field(default_factory=lambda: str(uuid4()))
