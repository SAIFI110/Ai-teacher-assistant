from langchain_core.messages import AIMessage

from app.graph.state import AssessmentState
from app.services.conversation_service import conversation_service


def conversation_node(
    state: AssessmentState,
) -> AssessmentState:

    # Save teacher's latest message BEFORE adding AI response
    latest_message = state["messages"][-1].content

    result = conversation_service.understand_teacher(
        messages=state["messages"],
    )

    # -----------------------------
    # Structured conversation data
    # -----------------------------

    state["intent"] = result.intent.value

    state["assessment_type"] = (
        result.assessment_type.value
        if result.assessment_type
        else None
    )

    state["topic"] = result.topic

    state["difficulty"] = (
        result.difficulty.value
        if result.difficulty
        else None
    )

    state["number_of_questions"] = (
        result.number_of_questions
    )

    # -----------------------------
    # Debug
    # -----------------------------

    print("\n========== CONVERSATION RESULT ==========")
    print("Latest teacher message:", latest_message)
    print("Intent:", result.intent.value)
    print("Assessment Type:", result.assessment_type)
    print("Topic:", result.topic)
    print("Difficulty:", result.difficulty)
    print("Questions:", result.number_of_questions)
    print("Response:", result.response)
    print("==========================================\n")

    # -----------------------------
    # Conversational response
    # -----------------------------

    if result.response:

        state["teacher_response"] = result.response

        state["messages"].append(
            AIMessage(
                content=result.response
            )
        )

    else:
        state["teacher_response"] = None

    return state