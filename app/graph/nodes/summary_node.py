from app.graph.state import AssessmentState
from app.services.summary_service import summary_service


def summary_node(
    state: AssessmentState,
) -> AssessmentState:

    context = state.get(
        "context",
        "",
    )

    if not context.strip():

        state["summary"] = (
            "No relevant curriculum content found."
        )

        return state

    result = summary_service.generate_summary(
        learning_outcomes=state.get(
            "learning_outcomes",
            [],
        ),
        context=context,
    )

    state["summary"] = result.summary

    return state