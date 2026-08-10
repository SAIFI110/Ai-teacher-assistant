from app.graph.state import AssessmentState
from app.services.assessment_service import (
    assessment_service,
)


def assessment_node(
    state: AssessmentState,
) -> AssessmentState:

 
    # Validate evidence context
 

    context = state.get(
        "context",
        "",
    )

    if not context.strip():
        raise ValueError(
            "Retrieved evidence context is missing."
        )

 
    # Generate Assessment
 

    result = (
        assessment_service.generate_assessment(
            assessment_type=state.get(
                "assessment_type",
            ),
            difficulty=state.get(
                "difficulty",
            ),
            number_of_questions=state.get(
                "number_of_questions",
            ),
            topic=state.get(
                "topic",
            ),
            domain=state.get(
                "domain",
            ),
            subdomain=state.get(
                "subdomain",
            ),
            learning_outcomes=state.get(
                "learning_outcomes",
                [],
            ),
            context=context,
        )
    )

 
    # Store structured assessment
 

    state["assessment"] = (
        result.model_dump()
    )

    return state