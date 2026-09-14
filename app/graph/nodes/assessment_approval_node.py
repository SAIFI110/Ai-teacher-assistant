from langgraph.types import interrupt

from app.database.assessment_repository import assessment_repository
from app.graph.state import AssessmentState


def assessment_approval_node(
    state: AssessmentState,
) -> AssessmentState:

    if not state.get("assessment_record_id"):
        record = assessment_repository.save_assessment(
            teacher_id=state["teacher_id"],
            original_request=state.get(
                "original_request",
                state["user_query"],
            ),
            revision_request=(
                state.get("assessment_feedback")
                if state.get("parent_assessment_id")
                else None
            ),
            assessment_type=state.get("assessment_type"),
            difficulty=state.get("difficulty"),
            topic=state.get("topic"),
            domain=state.get("domain"),
            subdomain=state.get("subdomain"),
            learning_outcomes=state.get(
                "selected_learning_outcomes"
            ) or state.get("learning_outcomes", []),
            context=state.get("context", ""),
            assessment=state["assessment"],
            parent_assessment_id=state.get("parent_assessment_id"),
        )
        state["assessment_record_id"] = record["assessment_id"]

    teacher_response = interrupt(
        {
            "type": "assessment_approval",
            "message": (
                "Please review the generated assessment."
            ),
            "assessment": state["assessment"],
            "instruction": (
                "Approve the assessment or provide "
                "feedback for refinement."
            ),
        }
    )

    if not isinstance(
        teacher_response,
        dict,
    ):
        raise ValueError(
            "Invalid assessment approval response."
        )

    approval_status = teacher_response.get(
        "approval_status"
    )

    if approval_status not in {
        "approved",
        "needs_revision",
    }:
        raise ValueError(
            "Invalid assessment approval status."
        )

    state["assessment_approval_status"] = (
        approval_status
    )

    state["assessment_feedback"] = (
        teacher_response.get(
            "feedback",
            "",
        )
    )

    return state
