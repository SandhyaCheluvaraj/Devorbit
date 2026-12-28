from langgraph.graph import StateGraph, START, END

from .state import PredictionState

from .nodes import (
    load_dataset_node,
    suggest_setup_node,
    train_model_node,
    evaluate_model_node,
    predict_node,
    generate_response_node
)


# Initialize graph
builder = StateGraph(PredictionState)


# Register nodes
builder.add_node("load_dataset", load_dataset_node)
builder.add_node("suggest_setup", suggest_setup_node)
builder.add_node("train_model", train_model_node)
builder.add_node("evaluate_model", evaluate_model_node)
builder.add_node("predict", predict_node)
builder.add_node("generate_response", generate_response_node)


# Define execution flow
builder.add_edge(START, "load_dataset")
builder.add_edge("load_dataset", "suggest_setup")
builder.add_edge("suggest_setup", "train_model")
builder.add_edge("train_model", "evaluate_model")
builder.add_edge("evaluate_model", "predict")
builder.add_edge("predict", "generate_response")
builder.add_edge("generate_response", END)


# Compile graph
prediction_graph = builder.compile()