from .state import PredictionState
from ..mcp_client import execute_tool


async def load_dataset_node(state: PredictionState) -> dict:

    result = await execute_tool(
        "load_dataset",
        {
            "path": state["dataset_path"],
            "note": "Loaded through Research Copilot"
        }
    )

    if not result["valid"]:
        raise ValueError(
            f"Dataset validation failed: {result['errors']}"
        )

    return {
        "dataset_id": result["dataset_id"],
        "columns": result["columns"]
    }

async def suggest_setup_node(state: PredictionState) -> dict:

    if state["target"] not in state["columns"]:
        raise ValueError(
            f"Invalid target column: {state['target']}"
        )

    result = await execute_tool(
        "suggest_setup",
        {
            "dataset_id": state["dataset_id"],
            "target": state["target"]
        }
    )

    return {
        "task": result["task"],
        "features": result["suggested_features"],
        "algorithm": result["default_algorithm"],
        "objective": result["default_objective"],
        "test_size": state.get("test_size", 0.3)
    }

async def train_model_node(state: PredictionState) -> dict:

    result = await execute_tool(
        "train_model",
        {
            "dataset_id": state["dataset_id"],
            "target": state["target"],
            "features": state["features"],
            "algorithm": state["algorithm"],
            "objective": state["objective"],
            "test_size": state["test_size"]
        }
    )

    return {
        "model_id": result["model_id"],
        "training_result": result
    }

async def evaluate_model_node(state: PredictionState) -> dict:

    result = await execute_tool(
        "evaluate_model",
        {
            "model_id": state["model_id"]
        }
    )

    return {
        "metrics": result["metrics"]
    }

async def predict_node(state: PredictionState) -> dict:

    result = await execute_tool(
        "predict",
        {
            "model_id": state["model_id"],
            "rows": state["rows"]
        }
    )

    return {
        "predictions": result["predictions"]
    }

def generate_response_node(state: PredictionState) -> dict:

    response = (
        f"Model: {state['algorithm']}\n"
        f"Target: {state['target']}\n"
        f"Task: {state['task']}\n"
        f"Model ID: {state['model_id']}\n\n"
    )

    response += "Evaluation Metrics:\n"

    for name, value in state["metrics"].items():
        response += f"- {name}: {value}\n"

    response += "\nPredictions:\n"

    for index, item in enumerate(state["predictions"], start=1):
        response += (
            f"- Row {index}: {item['prediction']}\n"
        )

    return {
        "response": response
    }

if __name__ == "__main__":
    import asyncio
    import json

    async def test_nodes():

        state: PredictionState = {
            "dataset_path": "diabetes.csv",
            "target": "disease_progression",
            "rows": [
                {
                    "age": 50,
                    "sex": 1,
                    "bmi": 28.5,
                    "bp": 95,
                    "s1": 180,
                    "s2": 100,
                    "s3": 55,
                    "s4": 3.5,
                    "s5": 4.5,
                    "s6": 90
                }
            ]
        }

        print("Executing load_dataset_node...")
        state.update(await load_dataset_node(state))

        print("Executing suggest_setup_node...")
        state.update(await suggest_setup_node(state))

        print("Executing train_model_node...")
        state.update(await train_model_node(state))

        print("Executing evaluate_model_node...")
        state.update(await evaluate_model_node(state))

        print("Executing predict_node...")
        state.update(await predict_node(state))

        print("Executing generate_response_node...")
        state.update(generate_response_node(state))

        print(json.dumps(state, indent=4))
        print("\nFinal Response:\n")
        print(state["response"])

    asyncio.run(test_nodes())