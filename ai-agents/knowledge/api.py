
import os

from dotenv import load_dotenv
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


load_dotenv()

router = APIRouter(
    prefix="/api/knowledge",
    tags=["knowledge"],
)

store = KnowledgeStore()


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

    provider = os.getenv(
        "AI_PROVIDER",
        "mock",
    ).lower()

    if provider == "mock":
        return MockKnowledgeGenerator()

    if provider == "openai":
        api_key = os.getenv("AI_API_KEY")

        if not api_key:
            raise ValueError(
                "AI_API_KEY is required for OpenAI."
            )

        return KnowledgeGenerator(
            api_key=api_key,
            model=os.getenv(
                "AI_MODEL",
                "gpt-4o-mini",
            ),
        )

    raise ValueError(
        f"Unsupported AI_PROVIDER: {provider}"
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
            store.save(source)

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
    source = store.get(
        request.source_id,
    )

    if source is None:
        raise HTTPException(
            status_code=404,
            detail="Knowledge source not found.",
        )

    try:
        generator = get_generator()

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
        store.save(source)

    return {
        "source_id": source.id,
        "title": source.title,
        "source_type": source.source_type,
        "saved": save_to_kb,
        "character_count": len(content),
    }
