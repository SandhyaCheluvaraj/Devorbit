
from pathlib import Path
import requests
import trafilatura

from knowledge.webpage import extract_webpage


URL = "https://www.w3schools.com/python/python_inheritance.asp"


def main():
    output_dir = Path("data/extraction_comparison")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Existing DevOrbit extractor
    current = extract_webpage(URL)

    current_file = output_dir / "current_extractor.md"
    current_file.write_text(
        current.content,
        encoding="utf-8",
    )

    # Trafilatura extractor
    
    response = requests.get(
        URL,
        timeout=10,
        allow_redirects=False,
        headers={
            "User-Agent": "DevOrbit/1.0",
        },
    )

    response.raise_for_status()

    if 300 <= response.status_code < 400:
        raise ValueError("Redirects are not supported.")

    html = response.text

    extracted = trafilatura.extract(
        html,
        output_format="markdown",
        include_formatting=True,
    )

    trafilatura_file = output_dir / "trafilatura_extractor.md"
    trafilatura_file.write_text(
        extracted or "",
        encoding="utf-8",
    )

    print("Extraction comparison complete.")
    print(f"Current extractor: {len(current.content)} characters")
    print(f"Trafilatura: {len(extracted or '')} characters")
    print(f"Files saved in: {output_dir.resolve()}")


if __name__ == "__main__":
    main()
