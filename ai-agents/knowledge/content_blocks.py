
from dataclasses import dataclass
from enum import Enum


class BlockType(str, Enum):
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    CODE = "code"


@dataclass
class ContentBlock:
    type: BlockType
    content: str
    language: str | None = None
    level: int | None = None
