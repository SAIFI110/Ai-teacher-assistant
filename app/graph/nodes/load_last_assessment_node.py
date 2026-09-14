from app.database.assessment_repository import assessment_repository
from app.graph.state import AssessmentState


def load_last_assessment_node(
    state: AssessmentState,
) -> AssessmentState:
    """Restore the requesting teacher's latest assessment for revision."""

    teacher_id = state.get("teacher_id", "").strip()
    record = assessment_repository.get_latest_assessment(teacher_id)

    if record is None:
        state["error"] = (
            "I could not find a previously saved assessment for this teacher. "
            "Create an assessment first, or use the same Teacher ID that was "
            "used to create it."
        )
        return state

    state["assessment"] = record["assessment"]
    state["original_request"] = record["original_request"]
    state["assessment_record_id"] = record["assessment_id"]
    state["parent_assessment_id"] = record["assessment_id"]
    state["assessment_type"] = record["assessment_type"]
    state["difficulty"] = record["difficulty"]
    state["topic"] = record["topic"]
    state["domain"] = record["domain"]
    state["subdomain"] = record["subdomain"]
    state["learning_outcomes"] = record["learning_outcomes"]
    state["selected_learning_outcomes"] = record["learning_outcomes"]
    state["context"] = record["context"]
    state["number_of_questions"] = len(
        record["assessment"].get("assessment", [])
    )
    state["assessment_feedback"] = state["user_query"]

    return state
