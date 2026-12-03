
import ipaddress
import socket
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from knowledge.models import KnowledgeSource, SourceType

from knowledge.code_repair.engine import CodeRepairEngine
from knowledge.code_repair.registry import CodeRepairRegistry
from knowledge.code_repair.models import CodeRepairRequest, RepairStatus
from knowledge.code_repair.languages.python import PythonRepairHandler
from knowledge.block_extractor import extract_blocks
from knowledge.block_renderer import blocks_to_markdown

def validate_public_url(url: str) -> None:
    """Validate that a URL points to a public HTTP(S) address."""

    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    if not parsed.hostname:
        raise ValueError("A valid hostname is required.")

    if parsed.username or parsed.password:
        raise ValueError("URLs with credentials are not allowed.")

    if parsed.port not in (None, 80, 443):
        raise ValueError("Unsupported URL port.")

    try:
        addresses = socket.getaddrinfo(
            parsed.hostname,
            parsed.port or 443,
            type=socket.SOCK_STREAM,
        )
    except socket.gaierror as error:
        raise ValueError("Unable to resolve hostname.") from error

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError(
                "Private or local addresses are not allowed."
            )


def extract_code_text(element) -> str:
    """
    Extract code while preserving HTML line breaks
    and indentation.
    """
    from bs4 import BeautifulSoup
    import re

    # Work on a copy so we don't modify the original HTML.
    code_soup = BeautifulSoup(
        str(element),
        "html.parser",
    )

    # Convert HTML line breaks to real newlines.
    for br in code_soup.find_all("br"):
        br.replace_with("\n")

    code = code_soup.get_text(
        separator="",
        strip=False,
    )

    # Convert non-breaking spaces to normal spaces.
    code = code.replace("\xa0", " ")

    # Remove trailing whitespace without removing indentation.
    lines = [
        line.rstrip()
        for line in code.splitlines()
    ]

    code = "\n".join(lines)

    # Avoid excessive empty lines.
    code = re.sub(r"\n{3,}", "\n\n", code)

    return code.strip("\n")


def create_code_repair_engine() -> CodeRepairEngine:
    registry = CodeRepairRegistry()
    registry.register(PythonRepairHandler())
    return CodeRepairEngine(registry)


code_repair_engine = create_code_repair_engine()


def detect_code_language(element) -> str | None:
    """
    Detect language from explicit HTML class hints.

    Only Python is supported for now.
    Unknown languages are not automatically repaired.
    """
    classes = {
        value.lower()
        for value in element.get("class", [])
    }

    if "pythonhigh" in classes or "language-python" in classes:
        return "python"

    return None


def extract_structured_text(main_content) -> str:
    """
    Extract headings, paragraphs, and code examples
    while preserving their original order.
    """
    import re

    blocks = []

    code_selector = (
        "pre, "
        ".w3-code, "
        ".w3-codespan"
    )

    for element in main_content.find_all(
        ["h1", "h2", "h3", "h4", "p", "pre", "li", "div"]
    ):
        # Recognize W3Schools code blocks.
        is_code_block = (
            element.name == "pre"
            or (
                element.name == "div"
                and "w3-code" in element.get("class", [])
            )
        )

        # Ignore elements nested inside code blocks.
        if element.find_parent(code_selector):
            continue

        
        if is_code_block:
            code = extract_code_text(element)

            if code:
                language = detect_code_language(element)

                if language:
                    result = code_repair_engine.repair(
                        CodeRepairRequest(
                            code=code,
                            language=language,
                        )
                    )

                    if result.status == RepairStatus.REPAIRED:
                        code = result.repaired_code

                fence_language = language or ""

                blocks.append(
                    f"```{fence_language}\n{code}\n```"
                )

            continue


        # Avoid duplicate extraction from nested text.
        if element.find_parent(
            ["h1", "h2", "h3", "h4", "p", "li"]
        ):
            continue

        # Only extract div elements if they represent
        # a recognized code container.
        if element.name == "div":
            continue

        text = element.get_text(
            separator=" ",
            strip=True,
        )

        text = re.sub(r"\s+", " ", text).strip()

        if not text:
            continue

        if element.name.startswith("h"):
            blocks.append(f"## {text}")
        else:
            blocks.append(text)

    return "\n\n".join(blocks)


def extract_webpage(
    url: str,
    save_to_kb: bool = False,
) -> KnowledgeSource:
    """Fetch a webpage and extract readable content."""

    # Step 1: Validate URL
    validate_public_url(url)

    # Step 2: Fetch webpage
    response = requests.get(
        url,
        timeout=10,
        allow_redirects=False,
        headers={"User-Agent": "DevOrbit/1.0"},
        stream=True,
    )

    try:
        if 300 <= response.status_code < 400:
            raise ValueError("Redirects are not supported yet.")

        response.raise_for_status()

        # Step 3: Verify content type
        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in content_type:
            raise ValueError(
                "URL must return an HTML webpage."
            )

        # Step 4: Read HTML with size limit
        maximum_bytes = 2_000_000
        chunks = []
        total_bytes = 0

        for chunk in response.iter_content(chunk_size=8192):
            total_bytes += len(chunk)

            if total_bytes > maximum_bytes:
                raise ValueError("Webpage is too large.")

            chunks.append(chunk)

        html = b"".join(chunks).decode(
            response.encoding or "utf-8",
            errors="replace",
        )

    finally:
        response.close()

    # Step 5: Parse HTML
    soup = BeautifulSoup(html, "html.parser")

    # Step 6: Extract page title
    title = (
        soup.title.get_text(strip=True)
        if soup.title
        else urlparse(url).hostname or "Untitled"
    )

    # Step 7: Remove unnecessary HTML elements
    for element in soup(
        [
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
        ]
    ):
        element.decompose()

    # Step 8: Find the main content
    # W3Schools commonly uses #main
    main_content = (
        soup.select_one("#main")
        or soup.find("main")
        or soup.find("article")
        or soup.body
    )

    if main_content is None:
        raise ValueError(
            "No readable webpage content found."
        )

    # Step 9: Remove navigation and UI elements
    for element in main_content.select(
        ".w3-example .w3-btn, "
        ".w3-clear, "
        ".nextprev, "
        ".w3-sidebar, "
        ".w3-bar, "
        "button"
    ):
        element.decompose()

    # Step 10: Preserve structured content
    text = extract_structured_text(main_content)

    if not text:
        raise ValueError(
            "Webpage contains no readable text."
        )

    # Step 11: Return structured knowledge
    return KnowledgeSource(
        title=title,
        content=text,
        source_type=SourceType.WEBPAGE,
        url=url,
        save_to_kb=save_to_kb,
    )


def extract_webpage_structured(
    url: str,
    save_to_kb: bool = False,
) -> KnowledgeSource:
    """
    Extract webpage content using structured content blocks.

    This is an experimental alternative to extract_webpage().
    The existing extraction pipeline remains unchanged.
    """
    validate_public_url(url)

    response = requests.get(
        url,
        timeout=10,
        allow_redirects=False,
        headers={"User-Agent": "DevOrbit/1.0"},
        stream=True,
    )

    try:
        response.raise_for_status()

        if 300 <= response.status_code < 400:
            raise ValueError("Redirects are not supported.")

        content_type = response.headers.get(
            "Content-Type", ""
        ).lower()

        if "text/html" not in content_type:
            raise ValueError("URL must return an HTML page.")

        max_bytes = 2 * 1024 * 1024
        chunks = []
        total_bytes = 0

        for chunk in response.iter_content(chunk_size=8192):
            total_bytes += len(chunk)

            if total_bytes > max_bytes:
                raise ValueError("Webpage exceeds maximum size.")

            chunks.append(chunk)

        html = b"".join(chunks).decode(
            response.encoding or "utf-8",
            errors="replace",
        )

    finally:
        response.close()

    soup = BeautifulSoup(html, "html.parser")

    title = (
        soup.title.get_text(strip=True)
        if soup.title
        else url
    )

    blocks = extract_blocks(html)
    content = blocks_to_markdown(blocks)

    return KnowledgeSource(
        title=title,
        content=content,
        source_type=SourceType.WEBPAGE,
        url=url,
        save_to_kb=save_to_kb,
    )
