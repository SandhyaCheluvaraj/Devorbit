
from unittest.mock import MagicMock, patch

from knowledge.answering import KnowledgeContext
from knowledge.generator import KnowledgeGenerator


def make_context(
    content: str,
    sources: list[dict] | None = None,
) -> KnowledgeContext:
    return KnowledgeContext(
        question="What does super do?",
        context=content,
        sources=sources or [],
    )


@patch("knowledge.generator.create_llm_client")
def test_generate_answer(mock_openai):
    mock_client = MagicMock()
    mock_openai.return_value = mock_client

    mock_response = MagicMock()
    mock_response.choices[0].message.content = (
        "super() calls methods from the parent class. [Source 1]"
    )

    mock_client.chat.completions.create.return_value = (
        mock_response
    )

    generator = KnowledgeGenerator(
        api_key="test-key",
        model="test-model",
    )

    context = make_context(
        content=(
            "[Source 1: Python Notes]\n"
            "super() calls parent methods."
        ),
        sources=[
            {
                "source_id": "source-1",
                "title": "Python Notes",
                "chunk_index": 0,
                "score": 2,
            }
        ],
    )

    result = generator.generate(context)

    assert "super()" in result.answer
    assert "[Source 1]" in result.answer
    assert len(result.sources) == 1

    mock_client.chat.completions.create.assert_called_once()


@patch("knowledge.generator.create_llm_client")
def test_no_context_skips_api_call(mock_openai):
    mock_client = MagicMock()
    mock_openai.return_value = mock_client

    generator = KnowledgeGenerator(
        api_key="test-key",
    )

    context = make_context(content="")

    result = generator.generate(context)

    assert "couldn't find" in result.answer
    assert result.sources == []

    mock_client.chat.completions.create.assert_not_called()


@patch("knowledge.generator.create_llm_client")
def test_empty_llm_response(mock_openai):
    mock_client = MagicMock()
    mock_openai.return_value = mock_client

    mock_response = MagicMock()
    mock_response.choices[0].message.content = None

    mock_client.chat.completions.create.return_value = (
        mock_response
    )

    generator = KnowledgeGenerator(
        api_key="test-key",
    )

    result = generator.generate(
        make_context("Python inheritance explanation.")
    )

    assert result.answer == "I couldn't generate an answer."
