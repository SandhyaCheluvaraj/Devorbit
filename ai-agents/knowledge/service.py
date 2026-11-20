
from knowledge.models import KnowledgeSource
from knowledge.chunking import chunk_source
from knowledge.answering import build_knowledge_context
from knowledge.generator import KnowledgeAnswer


class KnowledgeAgent:
    def __init__(self, generator):
        self.generator = generator

    def ask(
        self,
        question: str,
        sources: list[KnowledgeSource],
        top_k: int = 3,
    ) -> KnowledgeAnswer:
        if not question.strip():
            raise ValueError("Question cannot be empty.")

        chunks = []

        for source in sources:
            chunks.extend(chunk_source(source))

        context = build_knowledge_context(
            question=question,
            chunks=chunks,
            top_k=top_k,
        )

        return self.generator.generate(context)
