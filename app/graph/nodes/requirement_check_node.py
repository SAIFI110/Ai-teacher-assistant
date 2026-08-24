from langchain_core.messages import AIMessage
from app.graph.state import AssessmentState


def requirement_check_node(
    state: AssessmentState,
) -> AssessmentState:

    # --------------------------------------------------
    # Case 1: Assessment request missing (User query empty)
    # --------------------------------------------------
    if not state.get("user_query"):
        response = (
            "Please tell me what kind of assessment "
            "you would like to create."
        )

        state["teacher_response"] = response
        state["messages"].append(
            AIMessage(content=response)
        )
        return state

    # --------------------------------------------------
    # Case 2: Query exists -> Clear previous teacher response
    # --------------------------------------------------
    state["teacher_response"] = None

    return state