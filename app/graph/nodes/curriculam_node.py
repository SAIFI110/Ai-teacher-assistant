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


    curriculum_data = load_curriculum()

    # --------------------------------------------------
    # NO TOPIC -> SHOW ALL AVAILABLE LEARNING OUTCOMES
    # --------------------------------------------------

    if not state.get("topic"):

        curriculum_rows = load_curriculum(
            return_rows=True
        )


        state["domain"] = "All Available Curriculum"

        state["learning_outcomes"] = [
            row["learning_outcome"]
            for row in curriculum_rows
        ]

        state["selected_learning_outcomes"] = []

        state["lo_selection_pending"] = (
            len(state["learning_outcomes"]) > 1
        )

        print("\n=== ALL CURRICULUM LEARNING OUTCOMES ===")

        for i, row in enumerate(
            curriculum_rows,
            start=1,
        ):
            print(
                f"{i}. "
                f"Domain: {row['domain']} | "
                f"LO: {row['learning_outcome']}"
            )

        print(
            "LO Selection Pending:",
            state["lo_selection_pending"],
        )

        print("========================================\n")

        return state

    result = curriculum_service.analyze_curriculum(
        teacher_query=state.get(
            "user_query",
            "",
        ),

        topic=state.get("topic"),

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