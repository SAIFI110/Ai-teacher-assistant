from app.graph.state import AssessmentState
from app.services.formatter_service import formatter_service


def formatter_node(
    state: AssessmentState,
) -> AssessmentState:
   

    state["final_output"] = (
        formatter_service.format_assessment(state)
    )

    return state