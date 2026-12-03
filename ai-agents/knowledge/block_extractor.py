
import re

from bs4 import BeautifulSoup, Tag

from knowledge.content_blocks import BlockType, ContentBlock


def detect_language(element: Tag) -> str | None:
    classes = element.get("class", [])

    for class_name in classes:
        if class_name.startswith("language-"):
            return class_name.removeprefix("language-")

        if class_name.startswith("lang-"):
            return class_name.removeprefix("lang-")

    code = element.find("code")

    if isinstance(code, Tag):
        return detect_language(code)

    return None


def extract_code(element: Tag) -> str:
    # Preserve original whitespace in code blocks.
    code_element = element.find("code")

    if not isinstance(code_element, Tag):
        code_element = element

    code = code_element.get_text(separator="", strip=False)

    # Normalize line endings only.
    code = code.replace("\r\n", "\n").replace("\r", "\n")

    return code.strip("\n")


def extract_blocks(html: str) -> list[ContentBlock]:
    soup = BeautifulSoup(html, "html.parser")

    main = soup.select_one("main, article, #main") or soup.body or soup

    blocks = []

    for element in main.select(
        "h1, h2, h3, h4, p, pre, .w3-code"
    ):
        if element.find_parent("pre"):
            continue

        if element.name == "pre" or "w3-code" in element.get("class", []):
            code = extract_code(element)

            if code:
                blocks.append(
                    ContentBlock(
                        type=BlockType.CODE,
                        content=code,
                        language=detect_language(element),
                    )
                )
            continue

        if element.find_parent(["pre"]) or element.find_parent(class_="w3-code"):
            continue

        text = re.sub(
            r"\s+",
            " ",
            element.get_text(" ", strip=True),
        ).strip()

        if not text:
            continue

        if element.name.startswith("h"):
            blocks.append(
                ContentBlock(
                    type=BlockType.HEADING,
                    content=text,
                    level=int(element.name[1]),
                )
            )
        else:
            blocks.append(
                ContentBlock(
                    type=BlockType.PARAGRAPH,
                    content=text,
                )
            )

    return blocks
