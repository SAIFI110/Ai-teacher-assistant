from langgraph.types import interrupt

from app.graph.state import AssessmentState


def lo_decision_node(
    state: AssessmentState,
) -> AssessmentState:

    learning_outcomes = state.get(
        "learning_outcomes",
        [],
    )

    # The curriculum response can contain the same outcome more than once.
    # Keep the original order while presenting each selectable outcome once.
    learning_outcomes = list(dict.fromkeys(learning_outcomes))
    state["learning_outcomes"] = learning_outcomes

    # No LO found
    if not learning_outcomes:
        raise ValueError(
            "No relevant learning outcomes were found."
        )

    # --------------------------------------------------
    # Only one relevant LO
    # --------------------------------------------------

    if len(learning_outcomes) == 1:

        state["selected_learning_outcomes"] = (
            learning_outcomes.copy()
        )

        state["lo_selection_pending"] = False

        return state

    # --------------------------------------------------
    # Multiple relevant LOs
    # --------------------------------------------------

    message = (
        "Here I found multiple available learning outcomes "
        "according to your query. Please choose one or more "
        "outcomes by number."
    )
    if state.get("selected_learning_outcomes"):
     state["lo_selection_pending"] = False
     return state

    state["lo_selection_pending"] = True

    teacher_selection = interrupt(
    {
        "type": "learning_outcome_selection",
        "message": message,
        "learning_outcomes": learning_outcomes,
    }
)

    print(
     "RESUMED LO SELECTION:",
     repr(teacher_selection)
)

    # --------------------------------------------------
    # Teacher's selection
    # --------------------------------------------------

    state["selected_learning_outcomes"] = (
        parse_selection(
            teacher_selection,
            learning_outcomes,
        )
    )

    state["lo_selection_pending"] = False

    return state


def parse_selection(
    selection,
    learning_outcomes: list[str],
) -> list[str]:

    if isinstance(selection, dict):

        selection = selection.get(
            "selection",
            "",
        )

    selection = str(selection)

    selected = []

    parts = (
        selection
        .replace(",", " ")
        .split()
    )

    for part in parts:

        if part.isdigit():

            index = int(part) - 1

            if 0 <= index < len(
                learning_outcomes
            ):

                lo = learning_outcomes[index]

                if lo not in selected:
                    selected.append(lo)

    if not selected:

        raise ValueError(
            "Please select valid learning outcome numbers."
        )

    return selected
