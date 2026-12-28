from typing import Literal

from pydantic import BaseModel, Field
from langchain_groq import ChatGroq

from config import load_provider_config
from .state import ResearchState


class IntentClassification(BaseModel):

    intent: Literal[
        "prediction",
        "statistics",
        "knowledge",
        "unknown"
    ] = Field(
        description="Application required to handle the query"
    )


config = load_provider_config()

if config.provider != "groq":
    raise ValueError("Research Copilot requires Groq for now")


llm = ChatGroq(
    model=config.model,
    api_key=config.api_key,
    temperature=0
)

structured_llm = llm.with_structured_output(
    IntentClassification
)


def identify_intent(state: ResearchState) -> dict:

    prompt = """
    You are an intent classification agent for DevOrbit,
    a pharmaceutical research and analytics platform.

    Classify the user query into exactly one category.

    PREDICTION (prediction):
    - Estimating unknown or future outcomes.
    - Predicting recovery, yield, or experimental results.
    - Estimating outcomes for given input parameters.
    - What-if analysis and forecasting.

    STATISTICS (statistics):
    - Analyzing existing numerical datasets.
    - Calculating mean, median, variance, correlation,
    standard deviation or statistical distributions.

    KNOWLEDGE (knowledge):
    - Retrieving existing research information.
    - Searching or summarizing documents.
    - Finding historical experimental results.
    - Answering questions based on existing records.

    UNKNOWN (unknown):
    - Requests unrelated to the supported applications.

    Decision rules:
    - Estimating an outcome from input conditions
    is prediction.
    - Calculating metrics from existing data
    is statistics.
    - Retrieving previously recorded information
    is knowledge.

    Examples:

    Query: What yield can we expect at 60 degrees?
    Intent: prediction

    Query: Estimate recovery if the pressure increases.
    Intent: prediction

    Query: How much variation exists in my dataset?
    Intent: statistics

    Query: What recovery was recorded in EXP-105?
    Intent: knowledge

    Query: Summarize the previous research findings.
    Intent: knowledge

    Query: Tell me a joke.
    Intent: unknown

    Classify the user's query based on its intended
    operation, not just the domain-specific terminology.
    """

    result = structured_llm.invoke([
        ("system", prompt),
        ("human", state["query"])
    ])

    return {"intent": result.intent}