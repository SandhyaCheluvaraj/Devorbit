from .state import ResearchState


def prediction_node(state: ResearchState) -> dict:
    return {
        "response": "Prediction Playground selected."
    }


def statistics_node(state: ResearchState) -> dict:
    return {
        "response": "StatForge selected."
    }


def knowledge_node(state: ResearchState) -> dict:
    return {
        "response": "AI Notes selected."
    }


def unknown_node(state: ResearchState) -> dict:
    return {
        "response": "Unable to identify the requested application."
    }