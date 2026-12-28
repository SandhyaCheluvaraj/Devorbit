from langgraph.graph import StateGraph, START, END

from .state import ResearchState
from .router import identify_intent
from .nodes import (
    prediction_node,
    statistics_node,
    knowledge_node,
    unknown_node
)


builder = StateGraph(ResearchState)

# Register nodes
builder.add_node("router", identify_intent)
builder.add_node("prediction", prediction_node)
builder.add_node("statistics", statistics_node)
builder.add_node("knowledge", knowledge_node)
builder.add_node("unknown", unknown_node)

# Entry point
builder.add_edge(START, "router")

# Conditional routing
builder.add_conditional_edges(
    "router",
    lambda state: state["intent"],
    {
        "prediction": "prediction",
        "statistics": "statistics",
        "knowledge": "knowledge",
        "unknown": "unknown"
    }
)

# Exit points
builder.add_edge("prediction", END)
builder.add_edge("statistics", END)
builder.add_edge("knowledge", END)
builder.add_edge("unknown", END)

graph = builder.compile()