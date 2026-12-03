
from knowledge.block_extractor import extract_blocks
from knowledge.content_blocks import BlockType


def test_extract_standard_python_code_block():
    html = """
    <main>
        <h1>Python</h1>
        <p>Example</p>
        <pre><code class="language-python">class A:
    pass</code></pre>
    </main>
    """

    blocks = extract_blocks(html)

    assert len(blocks) == 3

    assert blocks[0].type == BlockType.HEADING
    assert blocks[0].content == "Python"

    assert blocks[1].type == BlockType.PARAGRAPH
    assert blocks[1].content == "Example"

    assert blocks[2].type == BlockType.CODE
    assert blocks[2].language == "python"
    assert blocks[2].content == "class A:\n    pass"


from knowledge.block_renderer import blocks_to_markdown


def test_blocks_to_markdown_preserves_code():
    html = """
    <main>
        <h2>Example</h2>
        <pre><code class="language-python">class A:
    pass</code></pre>
    </main>
    """

    blocks = extract_blocks(html)
    markdown = blocks_to_markdown(blocks)

    assert "## Example" in markdown
    assert "```python\nclass A:\n    pass\n```" in markdown



def test_extract_w3schools_code_container():
    html = """
    <main>
        <h2>Example</h2>
        <div class="w3-code pythonHigh">print("Hello")</div>
    </main>
    """

    blocks = extract_blocks(html)

    assert len(blocks) == 2
    assert blocks[0].type == BlockType.HEADING
    assert blocks[1].type == BlockType.CODE
    assert blocks[1].content == 'print("Hello")'
