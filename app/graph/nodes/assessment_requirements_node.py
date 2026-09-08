import re
from langgraph.types import interrupt

from app.graph.state import AssessmentState


def assessment_requirements_node(
    state: AssessmentState,
) -> AssessmentState:

    # --------------------------------------------------
    # Ask teacher for assessment configuration
    # --------------------------------------------------

    response = interrupt(
        {
            "type": "assessment_requirements",
            "message": (
                "Great. Now let's configure the assessment.\n\n"
                "Please provide:\n"
                "1. Assessment type: MCQs or Short Questions\n"
                "2. Number of questions\n"
                "3. Difficulty: Easy, Medium, or Hard"
            ),
            "selected_learning_outcomes": state.get(
                "selected_learning_outcomes",
                [],
            ),
        }
    )

    # --------------------------------------------------
    # Parse teacher response
    # --------------------------------------------------

    if isinstance(response, dict):

        state["assessment_type"] = response.get(
            "assessment_type",
            state.get("assessment_type"),
        )

        state["number_of_questions"] = response.get(
            "number_of_questions",
            state.get("number_of_questions"),
        )

        state["difficulty"] = response.get(
            "difficulty",
            state.get("difficulty"),
        )

    elif isinstance(response, str):

        message = response.lower().strip()

        # --------------------------------------------------
        # Assessment type
        # --------------------------------------------------

        if "mcq" in message:
            state["assessment_type"] = "MCQs"

        elif (
            "short question" in message
            or "short questions" in message
        ):
            state["assessment_type"] = "Short Questions"

        # --------------------------------------------------
        # Number of questions
        # --------------------------------------------------

        number_match = re.search(
            r"(?:number\s+of\s+questions|no\.?\s*(?:of)?\s*questions|questions?)\s*(?:are|is|=|:)?\s*(\d+)",
            message,
        )

        if number_match:
            state["number_of_questions"] = int(
                number_match.group(1)
            )

        # --------------------------------------------------
        # Difficulty
        # --------------------------------------------------

        if "easy" in message:
            state["difficulty"] = "Easy"

        elif "medium" in message:
            state["difficulty"] = "Medium"

        elif "hard" in message:
            state["difficulty"] = "Hard"

    # --------------------------------------------------
    # Validate required fields
    # --------------------------------------------------

    if not state.get("assessment_type"):
        raise ValueError(
            "Assessment type was not detected. "
            "Please specify MCQs or Short Questions."
        )

    if not state.get("number_of_questions"):
        raise ValueError(
            "Number of questions was not detected."
        )

    if not state.get("difficulty"):
        raise ValueError(
            "Difficulty was not detected. "
            "Please specify Easy, Medium, or Hard."
        )

    print("\n=== ASSESSMENT REQUIREMENTS ===")
    print("Assessment Type:", state.get("assessment_type"))
    print("Number of Questions:", state.get("number_of_questions"))
    print("Difficulty:", state.get("difficulty"))
    print("===============================\n")

    return state