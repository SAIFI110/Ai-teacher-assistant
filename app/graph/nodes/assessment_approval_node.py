from langgraph.types import interrupt

from app.graph.state import AssessmentState


def assessment_approval_node(
    state: AssessmentState,
) -> AssessmentState:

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