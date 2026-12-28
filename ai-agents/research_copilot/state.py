from typing import TypedDict, Literal


class ResearchState(TypedDict, total=False):
    query: str

    intent: Literal[
        "prediction",
        "statistics",
        "knowledge",
        "unknown"
    ]

    parameters: dict
    result: dict
    response: str
    error: str