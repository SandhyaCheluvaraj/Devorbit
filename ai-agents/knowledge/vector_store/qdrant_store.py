
from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient, models

from knowledge.chunking import KnowledgeChunk
from knowledge.embeddings.base import EmbeddingProvider
from knowledge.retrieval import RetrievalResult

class QdrantVectorStore:

    def __init__(
        self,
        client: QdrantClient,
        embedding_provider: EmbeddingProvider,
        collection_name: str = "knowledge_chunks",
    ):
        self.client = client
        self.embedding_provider = embedding_provider
        self.collection_name = collection_name

        self.ensure_collection()

    def ensure_collection(self) -> None:
        if not self.client.collection_exists(
            self.collection_name
        ):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(
                    size=self.embedding_provider.dimension,
                    distance=models.Distance.COSINE,
                ),
            )

    def add_chunks(
        self,
        chunks: list[KnowledgeChunk],
    ) -> int:

        if not chunks:
            return 0

        embeddings = self.embedding_provider.embed_documents(
            [chunk.content for chunk in chunks]
        )

        points = []

        for chunk, embedding in zip(chunks, embeddings):
            point_id = str(uuid5(
                NAMESPACE_URL,
                f"{chunk.source_id}:{chunk.chunk_index}",
            ))

            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "source_id": chunk.source_id,
                        "source_title": chunk.source_title,
                        "chunk_index": chunk.chunk_index,
                        "content": chunk.content,
                        "page_numbers": chunk.page_numbers,
                    },
                )
            )

        self.client.upsert(
            collection_name=self.collection_name,
            points=points,
            wait=True,
        )

        return len(points)


    def search(
        self,
        question: str,
        top_k: int = 5,
        source_id: str | None = None,
        score_threshold: float | None = None,
    ) -> list[RetrievalResult]:

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be positive.")

        question_vector = self.embedding_provider.embed_text(
            question
        )

        query_filter = None

        if source_id is not None:
            query_filter = models.Filter(
                must=[
                    models.FieldCondition(
                        key="source_id",
                        match=models.MatchValue(
                            value=source_id
                        ),
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection_name,
            query=question_vector,
            query_filter=query_filter,
            limit=top_k,
            score_threshold=score_threshold,
            with_payload=True,
        ).points

        retrieved_chunks = []

        for result in results:
            payload = result.payload

            chunk = KnowledgeChunk(
                source_id=payload["source_id"],
                source_title=payload["source_title"],
                chunk_index=payload["chunk_index"],
                content=payload["content"],
                page_numbers=payload.get("page_numbers", []),
            )

            retrieved_chunks.append(
                RetrievalResult(
                    chunk=chunk,
                    score=result.score,
                )
            )

        return retrieved_chunks

    def delete_source(self, source_id: str) -> None:

        if not source_id.strip():
            raise ValueError("Source ID cannot be empty.")

        self.client.delete(
            collection_name=self.collection_name,
            points_selector=models.FilterSelector(
                filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="source_id",
                            match=models.MatchValue(
                                value=source_id,
                            ),
                        )
                    ]
                )
            ),
            wait=True,
        )
