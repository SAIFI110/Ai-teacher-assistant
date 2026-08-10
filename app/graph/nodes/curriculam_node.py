from app.graph.state import AssessmentState

from app.services.curriculam_service import (
    curriculum_service,
)

from app.utils.curriculam_loader import (
    load_curriculum,
)


def curriculum_node(
    state: AssessmentState,
) -> AssessmentState:

    if not state.get("topic"):
        raise ValueError(
            "Topic is missing from the conversation state."
        )

    curriculum_data = load_curriculum()

    result = curriculum_service.analyze_curriculum(
        teacher_query=state.get(
            "user_query",
            "",
        ),
        topic=state["topic"],
        assessment_type=state.get(
            "assessment_type"
        ),
        difficulty=state.get(
            "difficulty"
        ),
        curriculum_data=curriculum_data,
    )

    # Curriculum reasoning result
    state["domain"] = result.domain

    state["subdomain"] = result.subdomain

    # LOs discovered by the agent
    state["learning_outcomes"] = (
        result.learning_outcomes
    )

    # Nothing selected by teacher yet
    state["selected_learning_outcomes"] = []

    # Multiple-LO decision will be handled
    # by the next node/router
    state["lo_selection_pending"] = (
        len(result.learning_outcomes) > 1
    )

    print("\n=== CURRICULUM RESULT ===")
    print("Domain:", result.domain)
    print("Subdomain:", result.subdomain)
    print("Learning Outcomes:")

    for i, lo in enumerate(
        result.learning_outcomes,
        start=1,
    ):
        print(f"{i}. {lo}")

    print(
        "LO Selection Pending:",
        state["lo_selection_pending"],
    )

    print("=========================\n")

    return state