
import pytest

from knowledge.models import SourceType
from knowledge.webpage import extract_webpage


SAMPLE_HTML = """
<html>
    <head>
        <title>Python Inheritance</title>
    </head>
    <body>
        <nav>Home Courses Login</nav>

        <div id="main">
            <h1>Python Inheritance</h1>
            <p>Inheritance allows classes to reuse methods.</p>

            <div class="nextprev">
                Next Tutorial
            </div>
        </div>

        <footer>Copyright information</footer>
    </body>
</html>
"""


class FakeResponse:
    status_code = 200
    encoding = "utf-8"
    headers = {"Content-Type": "text/html"}

    def raise_for_status(self):
        pass

    def iter_content(self, chunk_size=8192):
        yield SAMPLE_HTML.encode("utf-8")

    def close(self):
        pass


def test_extract_webpage(monkeypatch):
    monkeypatch.setattr(
        "knowledge.webpage.validate_public_url",
        lambda url: None,
    )

    monkeypatch.setattr(
        "knowledge.webpage.requests.get",
        lambda *args, **kwargs: FakeResponse(),
    )

    source = extract_webpage(
        "https://example.com/tutorial"
    )

    assert source.title == "Python Inheritance"
    assert source.source_type == SourceType.WEBPAGE
    assert source.save_to_kb is False

    assert "Inheritance allows classes" in source.content
    assert "Home Courses Login" not in source.content
    assert "Next Tutorial" not in source.content


def test_save_to_knowledge_base_flag(monkeypatch):
    monkeypatch.setattr(
        "knowledge.webpage.validate_public_url",
        lambda url: None,
    )

    monkeypatch.setattr(
        "knowledge.webpage.requests.get",
        lambda *args, **kwargs: FakeResponse(),
    )

    source = extract_webpage(
        "https://example.com/tutorial",
        save_to_kb=True,
    )

    assert source.save_to_kb is True


def test_reject_invalid_url():
    from knowledge.webpage import validate_public_url

    with pytest.raises(ValueError):
        validate_public_url("file:///etc/passwd")


def test_reject_local_ip():
    from knowledge.webpage import validate_public_url

    with pytest.raises(ValueError):
        validate_public_url("http://127.0.0.1")
