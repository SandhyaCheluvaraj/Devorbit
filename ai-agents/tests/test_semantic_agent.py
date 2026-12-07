
import pytest

from unittest.mock import Mock

from knowledge.service import KnowledgeAgent
from knowledge.chunking import KnowledgeChunk
from knowledge.retrieval import RetrievalResult
from knowledge.generator import KnowledgeAnswer


@pytest.fixture
def setup_agent():

    generator = Mock()
    vector_store = Mock()

    generator.generate.return_value = KnowledgeAnswer(
        answer="Inheritance allows code reuse.",
        sources=[],
    )

    vector_store.search.return_value = [
        RetrievalResult(
            chunk=KnowledgeChunk(
                source_id="source-1",
                source_title="Python Notes.pdf",
                chunk_index=0,
                content="Inheritance allows code reuse.",
                page_numbers=[6],
            ),
            score=0.85,
        )
    ]

    agent = KnowledgeAgent(
        generator=generator,
        vector_store=vector_store,
    )

    return agent, generator, vector_store


def test_semantic_answer(setup_agent):

    agent, generator, vector_store = setup_agent

    answer = agent.ask_semantic(
        question="How can I reuse code?",
        source_id="source-1",
    )

    assert answer.answer == "Inheritance allows code reuse."

    vector_store.search.assert_called_once_with(
        question="How can I reuse code?",
        source_id="source-1",
        top_k=3,
        score_threshold=0.3,
    )

    generator.generate.assert_called_once()


def test_semantic_context(setup_agent):

    agent, generator, _ = setup_agent

    agent.ask_semantic(
        question="Explain inheritance",
        source_id="source-1",
    )

    context = generator.generate.call_args.args[0]

    assert "Inheritance allows code reuse." in context.context
    assert "[Source 1: Python Notes.pdf | Pages: 6]" in context.context

    assert context.sources[0]["page_numbers"] == [6]
    assert context.sources[0]["score"] == 0.85
    assert context.sources[0]["source_id"] == "source-1"


def test_no_semantic_results(setup_agent):

    agent, generator, vector_store = setup_agent

    vector_store.search.return_value = []

    agent.ask_semantic(
        question="Who won the World Cup?",
        source_id="source-1",
    )

    context = generator.generate.call_args.args[0]

    assert context.context == ""
    assert context.sources == []


def test_missing_vector_store():

    agent = KnowledgeAgent(generator=Mock())

    with pytest.raises(
        ValueError,
        match="Vector store is not configured",
    ):
        agent.ask_semantic(
            question="Explain Python",
            source_id="source-1",
        )


def test_empty_question(setup_agent):

    agent, _, _ = setup_agent

    with pytest.raises(ValueError):
        agent.ask_semantic(
            question=" ",
            source_id="source-1",
        )


def test_empty_source_id(setup_agent):

    agent, _, _ = setup_agent

    with pytest.raises(ValueError):
        agent.ask_semantic(
            question="Explain Python",
            source_id=" ",
        )
