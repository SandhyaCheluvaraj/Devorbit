
import os

from dotenv import load_dotenv

from knowledge.notes import extract_text_note
from knowledge.chunking import chunk_source
from knowledge.answering import build_knowledge_context
from knowledge.generator import KnowledgeGenerator


load_dotenv()

source = extract_text_note(
    "sample_data/python_notes.txt"
)

chunks = chunk_source(source)

context = build_knowledge_context(
    question="What does super do in Python?",
    chunks=chunks,
)

provider = os.getenv("AI_PROVIDER", "mock")
model = os.getenv("AI_MODEL", "gpt-4o-mini")
api_key = os.getenv("AI_API_KEY", "")

print("PROVIDER:", provider)
print("RETRIEVED SOURCES:", context.sources)

if provider == "mock":
    print("MOCK MODE: Skipping OpenAI generation.")
    print("CONTEXT:", context.context)

elif provider == "openai":
    if not api_key:
        raise ValueError(
            "AI_API_KEY is required when AI_PROVIDER=openai."
        )

    generator = KnowledgeGenerator(
        api_key=api_key,
        model=model,
    )

    result = generator.generate(context)

    print("ANSWER:", result.answer)
    print("SOURCES:", result.sources)

else:
    raise ValueError(
        f"Unsupported AI_PROVIDER: {provider}"
    )
