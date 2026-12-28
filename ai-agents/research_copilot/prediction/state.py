from typing import TypedDict, Any


class PredictionState(TypedDict, total=False):

    # User input
    query: str
    dataset_path: str
    target: str
    rows: list[dict[str, Any]]

    # Dataset information
    dataset_id: str
    columns: list[str]

    # Model configuration
    task: str
    features: list[str]
    algorithm: str
    objective: str
    test_size: float

    # Model information
    model_id: str
    training_result: dict[str, Any]

    # Evaluation
    metrics: dict[str, Any]

    # Prediction
    predictions: list[dict[str, Any]]

    # Execution status
    response: str
    error: str