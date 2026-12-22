
import os
from config import load_provider_config
from dotenv import load_dotenv
from pathlib import Path
from tempfile import TemporaryDirectory
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from starlette.concurrency import run_in_threadpool
from knowledge.parsers.docling_parser import DoclingParser
from fastapi import (
    APIRouter,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from pydantic import BaseModel, Field

from knowledge.answering import KnowledgeContext
from knowledge.generator import KnowledgeAnswer, KnowledgeGenerator
from knowledge.models import KnowledgeSource, SourceType
from knowledge.service import KnowledgeAgent
from knowledge.store import KnowledgeStore
from knowledge.webpage import extract_webpage

from config import load_retrieval_config

from knowledge.runtime import (
    get_vector_store,
    index_saved_source,
    delete_indexed_source,
)
import logging

load_dotenv()
logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/api/knowledge",
    tags=["knowledge"],
)

store = KnowledgeStore()

def save_knowledge_source(source: KnowledgeSource):
    index_saved_source(source)
    store.save(source)

# -----------------------------------------
# Request Models
# -----------------------------------------

class WebpageQuestionRequest(BaseModel):
    url: str
    question: str = Field(min_length=1)
    save_to_kb: bool = False


class SavedQuestionRequest(BaseModel):
    source_id: str
    question: str = Field(min_length=1)

class DeleteSourceRequest(BaseModel):
    password: str = Field(
        min_length=1,
        max_length=256,
    )
# -----------------------------------------
# Mock Generator
# -----------------------------------------

class MockKnowledgeGenerator:
    def generate(
        self,
        context: KnowledgeContext,
    ) -> KnowledgeAnswer:

        if not context.context:
            return KnowledgeAnswer(
                answer=(
                    "I couldn't find that information "
                    "in the provided sources."
                ),
                sources=[],
            )

        return KnowledgeAnswer(
            answer=context.context,
            sources=context.sources,
        )


# -----------------------------------------
# Generator Factory
# -----------------------------------------

def get_generator():

    config = load_provider_config()

    if config.provider == "mock":
        return MockKnowledgeGenerator()

    if config.provider in {"openai", "groq"}:
        return KnowledgeGenerator(
            api_key=config.api_key,
            model=config.model,
            provider=config.provider,
        )

    raise ValueError(
        f"Unsupported AI_PROVIDER: {config.provider}"
    )


# -----------------------------------------
# Response Helper
# -----------------------------------------

def format_answer(
    result: KnowledgeAnswer,
    source: KnowledgeSource,
    saved: bool,
):
    return {
        "answer": result.answer,
        "sources": result.sources,
        "source_id": source.id,
        "source_title": source.title,
        "source_url": source.url,
        "saved": saved,
    }


# -----------------------------------------
# 1. Ask a Question from a Webpage
# -----------------------------------------

@router.post("/webpage/ask")
def ask_webpage(
    request: WebpageQuestionRequest,
):
    try:
        source = extract_webpage(
            request.url,
            save_to_kb=request.save_to_kb,
        )

        generator = get_generator()

        agent = KnowledgeAgent(
            generator=generator,
        )

        result = agent.ask(
            question=request.question,
            sources=[source],
        )

        if request.save_to_kb:
            save_knowledge_source(source)

        return format_answer(
            result=result,
            source=source,
            saved=request.save_to_kb,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


# -----------------------------------------
# 2. List Saved Knowledge Sources
# -----------------------------------------

@router.get("/sources")
def list_saved_sources():

    return [
        {
            "id": source.id,
            "title": source.title,
            "source_type": source.source_type,
            "url": source.url,
        }
        for source in store.list_sources()
    ]


# -----------------------------------------
# 3. Ask from a Saved Knowledge Source
# -----------------------------------------


@router.post("/sources/ask")
def ask_saved_source(
    request: SavedQuestionRequest,
):
    source = store.get(request.source_id)

    if source is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge source not found.",
        )

    try:
        generator = get_generator()
        config = load_retrieval_config()

        if config.retrieval_mode == "semantic":

            with get_vector_store() as vector_store:

                agent = KnowledgeAgent(
                    generator=generator,
                    vector_store=vector_store,
                )

                result = agent.ask_semantic(
                    question=request.question,
                    source_id=source.id,
                    top_k=5,
                    score_threshold=0.3,
                )

        else:

            agent = KnowledgeAgent(
                generator=generator,
            )

            result = agent.ask(
                question=request.question,
                sources=[source],
            )

        return format_answer(
            result=result,
            source=source,
            saved=True,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


# -----------------------------------------
# 4. Upload TXT Notes
# -----------------------------------------

@router.post("/notes/upload")
async def upload_note(
    file: UploadFile = File(...),
    save_to_kb: bool = Form(False),
):

    filename = file.filename or "untitled.txt"

    # Only TXT files are supported for now.
    if not filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are supported.",
        )

    maximum_bytes = 2_000_000

    try:
        content_bytes = await file.read(
            maximum_bytes + 1
        )
    finally:
        await file.close()

    if len(content_bytes) > maximum_bytes:
        raise HTTPException(
            status_code=400,
            detail="Note file is too large.",
        )

    try:
        content = content_bytes.decode(
            "utf-8-sig"
        ).strip()

    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="File must contain valid UTF-8 text.",
        ) from error

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Note file is empty.",
        )

    source = KnowledgeSource(
        title=filename,
        content=content,
        source_type=SourceType.NOTE,
        save_to_kb=save_to_kb,
    )

    if save_to_kb:
        await run_in_threadpool(
            save_knowledge_source,
            source,
        )
    return {
        "source_id": source.id,
        "title": source.title,
        "source_type": source.source_type,
        "saved": save_to_kb,
        "character_count": len(content),
    }


# -----------------------------------------
# 5. Upload PDF Documents
# -----------------------------------------

@router.post("/pdf/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    save_to_kb: bool = Form(False),
):
    filename = file.filename or "untitled.pdf"
    maximum_bytes = 20_000_000

    try:
        if not filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only .pdf files are supported.",
            )

        content_bytes = await file.read(
            maximum_bytes + 1
        )

    finally:
        await file.close()

    if len(content_bytes) > maximum_bytes:
        raise HTTPException(
            status_code=413,
            detail="PDF file is too large.",
        )

    if not content_bytes:
        raise HTTPException(
            status_code=400,
            detail="PDF file is empty.",
        )

    if not content_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file.",
        )

    def process_pdf():
        with TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "document.pdf"

            file_path.write_bytes(content_bytes)

            parser = DoclingParser()

            source = parser.parse(
                file_path=str(file_path),
                save_to_kb=save_to_kb,
            )

            source.title = filename

            return source

    try:
        source = await run_in_threadpool(process_pdf)

        if save_to_kb:
            await run_in_threadpool(
                save_knowledge_source,
                source,
            )

        return {
            "source_id": source.id,
            "title": source.title,
            "source_type": source.source_type,
            "saved": save_to_kb,
            "character_count": len(source.content),
            "block_count": len(source.blocks),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

# -----------------------------------------
# 6. Delete Saved Knowledge Source
# -----------------------------------------

@router.delete("/sources/{source_id}")
def delete_source(
    source_id: str,
    request: DeleteSourceRequest,
):
    password_hash = os.getenv(
        "KNOWLEDGE_ADMIN_PASSWORD_HASH"
    )

    if not password_hash:
        raise HTTPException(
            status_code=503,
            detail="Admin password is not configured.",
        )

    try:
        PasswordHasher().verify(
            password_hash,
            request.password,
        )

    except VerificationError:
        raise HTTPException(
            status_code=403,
            detail="Invalid admin password.",
        )

    source = store.get(source_id)

    if source is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge source not found.",
        )

    try:
        # Step 1: Delete associated vector chunks.
        delete_indexed_source(source_id)

        # Step 2: Delete source from JSON storage.
        deleted = store.delete(source_id)

        if not deleted:
            raise RuntimeError(
                "Knowledge source deletion failed."
            )

    except Exception as error:
        logger.exception(
            "Failed to delete knowledge source: %s",
            source_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to delete knowledge source.",
        ) from error

    return {
        "message": "Knowledge source deleted successfully.",
        "source_id": source_id,
        "deleted": True,
    }