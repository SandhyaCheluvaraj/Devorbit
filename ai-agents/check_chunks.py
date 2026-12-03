
from knowledge.models import KnowledgeSource, SourceType
from knowledge.chunking import chunk_source

source = KnowledgeSource(
    title="Python Inheritance",
    source_type=SourceType.NOTE,
    content=(
        "Inheritance allows a child class to reuse methods "
        "and properties from a parent class.\n\n"
        "The super() function lets a child class call "
        "methods from its parent class.\n\n"
        "This avoids repeating code and makes inheritance "
        "easier to maintain."
    ),
)

chunks = chunk_source(source, chunk_size=120, overlap=30)

for chunk in chunks:
    print(f"\n--- Chunk {chunk.chunk_index + 1} ---")
    print(chunk.content)
