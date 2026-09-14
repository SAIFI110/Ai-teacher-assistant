from langgraph.graph import END


def conversation_router(state):

    if state.get("intent") == "create_assessment":
        return "requirement_check"

    if state.get("intent") == "revise_assessment":
        return "load_last_assessment"

    return END


def last_assessment_router(state):
    if state.get("error"):
        return END

    return "feedback"

def requirement_router(state):

    if state.get("teacher_response"):
        return "clarification"

    return "curriculum"

def lo_decision_router(state):

    if state.get("selected_learning_outcomes"):
        return "retriever"

    return "interrupt"

def chunk_reasoning_router(state):

    if state.get("context"):
        return "assessment"

    return "no_evidence"
def assessment_router(
    state,
):

    if state.get(
        "assessment_approval_status"
    ) == "approved":

        return "summary"

    return "feedback"
