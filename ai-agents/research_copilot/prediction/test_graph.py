import asyncio
import json

from .graph import prediction_graph
from .state import PredictionState


async def main():

    initial_state: PredictionState = {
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

    result = await prediction_graph.ainvoke(initial_state)

    print("\nFinal State:\n")
    print(json.dumps(result, indent=4, ensure_ascii=False))

    print("\nFinal Response:\n")
    print(result["response"])


if __name__ == "__main__":
    asyncio.run(main())