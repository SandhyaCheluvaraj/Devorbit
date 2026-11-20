
from unittest.mock import Mock

import pytest

from knowledge.models import KnowledgeSource, SourceType
from knowledge.generator import KnowledgeAnswer
from knowledge.service import KnowledgeAgent


def make_source(content: str) -> KnowledgeSource:
    return KnowledgeSource(
        title="Python Notes",
        content=content,
        source_type=SourceType.NOTE,
    )


def test_agent_uses_relevant_source():
    generator = Mock()
    generator.generate.return_value = KnowledgeAnswer(
        answer="super() calls parent methods.",
        sources=[],
    )

    agent = KnowledgeAgent(generator=generator)

    result = agent.ask(
        question="What does super do?",
        sources=[
            make_source(
                "The super function calls parent methods."
            )
        ],
    )

    assert "super()" in result.answer

    context = generator.generate.call_args.args[0]

    assert "super function" in context.context
    assert len(context.sources) == 1


def test_agent_handles_no_matching_content():
    generator = Mock()
    generator.generate.return_value = KnowledgeAnswer(
        answer="I couldn't find that information.",
        sources=[],
    )

    agent = KnowledgeAgent(generator=generator)

    agent.ask(
        question="database indexing",
        sources=[
            make_source("Python inheritance")
        ],
    )

    context = generator.generate.call_args.args[0]

    assert context.context == ""
    assert context.sources == []


def test_agent_rejects_empty_question():
    generator = Mock()
    agent = KnowledgeAgent(generator=generator)

    with pytest.raises(ValueError):
        agent.ask(
            question=" ",
            sources=[],
        )

    generator.generate.assert_not_called()
