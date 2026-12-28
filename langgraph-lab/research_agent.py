from typing import TypedDict
from langgraph.graph import StateGraph, START, END


# 1. Define shared state
class ResearchState(TypedDict):
    experiment_id: str
    temperature: float
    recovery: float


# 2. Define nodes
def retrieve_experiment(state: ResearchState):
    print("Retrieving:", state["experiment_id"])

    return {"temperature": 45.0}


def predict_recovery(state: ResearchState):
    temperature = state["temperature"]

    # Simulated ML prediction
    return {"recovery": temperature * 2}


# 3. Build graph
builder = StateGraph(ResearchState)

builder.add_node("retrieve", retrieve_experiment)
builder.add_node("predict", predict_recovery)

# 4. Define edges
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "predict")
builder.add_edge("predict", END)

# 5. Compile
graph = builder.compile()

# 6. Execute
result = graph.invoke({
    "experiment_id": "EXP-105"
})

print(result)