from langchain_core.messages import AIMessage
from app.graph.state import AssessmentState


def requirement_check_node(
    state: AssessmentState,
) -> AssessmentState:

    missing = []

    if not state.get("assessment_type"):
        missing.append("assessment type")

    if not state.get("topic"):
        missing.append("topic")

    if not state.get("difficulty"):
        missing.append("difficulty")

    if not state.get("number_of_questions"):
        missing.append("number of questions")

    if not state.get("topic"):

     state["teacher_response"] = None

     return state


    if missing:

     response = (
        "I can identify the relevant curriculum areas "
        "first. For the assessment itself, I will also "
        "need "
        + ", ".join(missing)
        + "."
    )

     state["teacher_response"] = response

     state["messages"].append(
        AIMessage(content=response)
    )

    else:

     state["teacher_response"] = None