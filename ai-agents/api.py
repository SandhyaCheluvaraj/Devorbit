
from unittest import result

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agents.agent import Agent
from config import load_provider_config
from providers.factory import create_provider
from tools.calculator import calculator
from tools.registry import ToolRegistry
from tools.text_analyzer import text_analyzer
from knowledge.api import router as knowledge_router


app = FastAPI(title="DevOrbit AI Agent API")

# Allow the React development server to call the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["POST"],
    allow_headers=["Content-Type"],
)
app.include_router(knowledge_router)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class ActivityEvent(BaseModel):
    title: str
    detail: str


class ChatResponse(BaseModel):
    response: str
    events: list[ActivityEvent]


def create_agent() -> Agent:
    registry = ToolRegistry()

    registry.register("calculator", calculator)
    registry.register("text_analyzer", text_analyzer)

    config = load_provider_config()
    provider = create_provider(config)

    return Agent(
        provider=provider,
        registry=registry,
        max_steps=5,
    )


@app.post(
    "/api/agents/general/chat",
    response_model=ChatResponse,
)
def chat(request: ChatRequest):
    try:
        agent = create_agent()
        result = agent.run_with_trace(request.message)

        return ChatResponse(**result)

    except Exception:
        # Avoid exposing internal exceptions or API keys
        # through HTTP responses.
        raise HTTPException(
            status_code=500,
            detail="Agent execution failed.",
        )
