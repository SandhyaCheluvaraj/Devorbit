from dataclasses import dataclass, field
from enum import Enum


class BlockType(str, Enum):
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    CODE = "code"
    TABLE = "table"
    LIST_ITEM = "list_item"


@dataclass
class ContentBlock:
    type: BlockType
    content: str
    language: str | None = None
    level: int | None = None
    page_numbers: list[int] = field(default_factory=list)