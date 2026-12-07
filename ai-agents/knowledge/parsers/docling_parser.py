
from pathlib import Path

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import ConversionStatus

from knowledge.models import KnowledgeSource, SourceType
from docling_core.types.doc import DocItemLabel, TableItem

from knowledge.content_blocks import ContentBlock, BlockType

class DoclingParser:

    def __init__(self):
        self.converter = DocumentConverter()

    def parse(
        self,
        file_path: str,
        page_range: tuple[int, int] | None = None,
        save_to_kb: bool = False,
    ) -> KnowledgeSource:

        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"PDF file not found: {file_path}"
            )

        if path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

        options = {}

        if page_range is not None:
            options["page_range"] = page_range

        result = self.converter.convert(
            path,
            **options,
        )

        if result.status != ConversionStatus.SUCCESS:
            raise ValueError(
                f"PDF conversion failed: {result.status}"
            )

        document = result.document

        markdown = document.export_to_markdown().strip()

        if not markdown:
            raise ValueError("No content extracted from PDF.")
        
        blocks = self.extract_blocks(document)


        return KnowledgeSource(
            title=path.name,
            content=markdown,
            source_type=SourceType.PDF,
            save_to_kb=save_to_kb,
            blocks=blocks,
        )
    
    def extract_blocks(self, document) -> list[ContentBlock]:
        blocks = []

        for item, _ in document.iterate_items():

            page_numbers = sorted({
                prov.page_no
                for prov in getattr(item, "prov", [])
            })

            if isinstance(item, TableItem):
                blocks.append(
                    ContentBlock(
                        type=BlockType.TABLE,
                        content=item.export_to_markdown(doc=document),
                        page_numbers=page_numbers,
                    )
                )
                continue

            text = getattr(item, "text", "")

            if not text.strip():
                continue

            if item.label in (
                DocItemLabel.TITLE,
                DocItemLabel.SECTION_HEADER,
            ):
                block_type = BlockType.HEADING

            elif item.label == DocItemLabel.CODE:
                block_type = BlockType.CODE

            elif item.label == DocItemLabel.LIST_ITEM:
                block_type = BlockType.LIST_ITEM

            else:
                block_type = BlockType.PARAGRAPH

            blocks.append(
                ContentBlock(
                    type=block_type,
                    content=text,
                    level=getattr(item, "level", None),
                    page_numbers=page_numbers,
                )
            )

        return blocks