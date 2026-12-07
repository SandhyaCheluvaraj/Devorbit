
import json
from dataclasses import asdict
from pathlib import Path

from knowledge.models import KnowledgeSource, SourceType
from knowledge.content_blocks import ContentBlock, BlockType

class KnowledgeStore:
    def __init__(
        self,
        storage_path: str = "data/knowledge_sources.json",
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _read(self) -> list[dict]:
        if not self.storage_path.exists():
            return []

        with self.storage_path.open(
            "r",
            encoding="utf-8",
        ) as file:
            return json.load(file)

    def _write(self, records: list[dict]) -> None:
        with self.storage_path.open(
            "w",
            encoding="utf-8",
        ) as file:
            json.dump(
                records,
                file,
                indent=2,
                ensure_ascii=False,
            )

    def save(self, source: KnowledgeSource) -> None:
        records = self._read()

        # Replace an existing source with the same ID.
        records = [
            record
            for record in records
            if record["id"] != source.id
        ]

        source.save_to_kb = True

        records.append(asdict(source))

        self._write(records)

    
    def list_sources(self) -> list[KnowledgeSource]:
        records = self._read()

        return [
            KnowledgeSource(
                id=record["id"],
                title=record["title"],
                content=record["content"],
                source_type=SourceType(
                    record["source_type"]
                ),
                url=record.get("url"),
                save_to_kb=record.get(
                    "save_to_kb",
                    False,
                ),
                blocks=[
                    ContentBlock(
                        type=BlockType(block["type"]),
                        content=block["content"],
                        language=block.get("language"),
                        level=block.get("level"),
                        page_numbers=block.get(
                            "page_numbers", []
                        ),
                    )
                    for block in record.get("blocks", [])
                ],
            )
            for record in records
        ]

    def get(self, source_id: str) -> KnowledgeSource | None:
        for source in self.list_sources():
            if source.id == source_id:
                return source

        return None

    def delete(self, source_id: str) -> bool:
        records = self._read()

        updated = [
            record
            for record in records
            if record["id"] != source_id
        ]

        if len(updated) == len(records):
            return False

        self._write(updated)
        return True
