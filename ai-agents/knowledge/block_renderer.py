
from knowledge.content_blocks import BlockType, ContentBlock


def blocks_to_markdown(blocks: list[ContentBlock]) -> str:
    sections = []

    for block in blocks:
        if block.type == BlockType.HEADING:
            level = max(1, min(block.level or 2, 6))
            sections.append(
                f"{'#' * level} {block.content}"
            )

        elif block.type == BlockType.PARAGRAPH:
            sections.append(block.content)

        elif block.type == BlockType.CODE:
            language = block.language or ""
            code = block.content.rstrip("\n")

            # Choose a fence longer than any backtick run in code.
            import re

            runs = re.findall(r"`+", code)
            fence_length = max(
                3,
                max((len(run) for run in runs), default=0) + 1,
            )
            fence = "`" * fence_length

            sections.append(
                f"{fence}{language}\n{code}\n{fence}"
            )

    return "\n\n".join(sections)
