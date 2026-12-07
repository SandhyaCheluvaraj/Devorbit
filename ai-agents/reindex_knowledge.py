
from knowledge.store import KnowledgeStore
from knowledge.runtime import get_vector_store
from knowledge.indexing import KnowledgeIndexer


store = KnowledgeStore()
sources = store.list_sources()

print("Total saved documents:", len(sources))

total_chunks = 0

with get_vector_store() as vector_store:

    indexer = KnowledgeIndexer(vector_store)

    for source in sources:

        print(f"\nIndexing: {source.title}")

        count = indexer.index_source(source)

        total_chunks += count

        print("Indexed chunks:", count)

print("\nReindexing completed.")
print("Total documents:", len(sources))
print("Total chunks processed:", total_chunks)
