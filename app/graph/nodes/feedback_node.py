from app.graph.state import AssessmentState
from app.services.assessment_service import (
    assessment_service,
)


def feedback_node(
    state: AssessmentState,
) -> AssessmentState:

    if state.get(
        "assessment_approval_status"
    ) == "approved":

        return state

    feedback = state.get(
        "assessment_feedback",
        "",
    )

    if not feedback.strip():
        raise ValueError(
            "Teacher feedback is required for revision."
        )

    context = state.get(
        "context",
        "",
    )

    feedback_context = f"""
ORIGINAL EVIDENCE:

{context}

TEACHER FEEDBACK:

{feedback}

IMPORTANT:

Regenerate the assessment according to the
teacher feedback while remaining strictly grounded
in the original retrieved evidence.
"""

    result = (
        assessment_service.generate_assessment(
            assessment_type=state.get(
                "assessment_type"
            ),
            difficulty=state.get(
                "difficulty"
            ),
            number_of_questions=state.get(
                "number_of_questions"
            ),
            topic=state.get(
                "topic"
            ),
            domain=state.get(
                "domain"
            ),
            subdomain=state.get(
                "subdomain"
            ),
            learning_outcomes=state.get(
                "learning_outcomes",
                [],
            ),
            context=feedback_context,
        )
    )

    state["assessment"] = (
        result.model_dump()
    )

    state["assessment_approval_status"] = None
 

    return state