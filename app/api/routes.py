from fastapi import APIRouter
from pydantic import BaseModel
from langgraph.types import Command
from langchain_core.messages import HumanMessage

from app.graph.graph import create_graph


router = APIRouter()

graph = create_graph()


# ============================================================
# REQUEST SCHEMAS
# ============================================================

class ChatRequest(BaseModel):
    thread_id: str
    message: str


class ResumeRequest(BaseModel):
    thread_id: str
    approval_status: str
    feedback: str = ""


# ============================================================
# HELPERS
# ============================================================

def get_interrupt_data(config):

    snapshot = graph.get_state(config)

    if not snapshot.next:
        return None

    for task in snapshot.tasks:

        if task.interrupts:

            interrupt_value = (
                task.interrupts[0].value
            )

            return interrupt_value

    return None


# ============================================================
# CHAT
# ============================================================

@router.post("/chat")
def chat(request: ChatRequest):

    print("\n" + "=" * 80)
    print("CHAT API HIT")
    print("Thread ID :", request.thread_id)
    print("Message   :", request.message)
    print("=" * 80)

    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    }

    # ========================================================
    # CHECK EXISTING INTERRUPT
    # ========================================================

    current_state = graph.get_state(config)

    print(
        "Pending Nodes :",
        current_state.next
    )

    if current_state.next:

        pending_node = current_state.next[0]

        print(
            "Pending Node :",
            pending_node
        )

        # ----------------------------------------------------
        # LEARNING OUTCOME SELECTION
        # ----------------------------------------------------

        if pending_node == "lo_decision":

            print(
                "Graph is waiting for teacher LO selection."
            )

            result = graph.invoke(
                Command(
                    resume=request.message
                ),
                config=config,
            )

            print(
                "LO selection received."
            )

            updated_state = graph.get_state(
                config
            )

            print(
                "Pending Nodes after LO selection:",
                updated_state.next
            )

            return result

        # ----------------------------------------------------
        # ASSESSMENT APPROVAL
        # ----------------------------------------------------

        return {
            "error": (
                "Assessment is waiting for approval. "
                "Please approve or request revision."
            ),
            "pending": list(
                current_state.next
            ),
        }

    # ========================================================
    # NEW CHAT MESSAGE
    # ========================================================

    initial_state = {

        # Conversation
        "messages": [
            HumanMessage(
                content=request.message
            )
        ],

        "user_query": request.message,
        "teacher_response": None,

        # Intent
        "intent": "",

        "assessment_type": None,
        "topic": None,
        "difficulty": None,
        "number_of_questions": None,

        # Curriculum
        "domain": None,
        "subdomain": None,
        "learning_outcomes": [],
        "selected_learning_outcomes": [],
        "lo_selection_pending": False,

        # Retrieval
        "retrieval_query": None,
        "retrieved_chunks": [],
        "retrieval_scores": [],

        # Chunk Reasoning
        "ranked_chunks": [],
        "chunk_reasoning": None,
        "context": "",

        # Assessment
        "assessment": {},

        # Approval
        "assessment_approval_status": None,
        "assessment_feedback": None,

        # Feedback
        "feedback_analysis": None,
        "questions_to_regenerate": [],
        "feedback_retrieved_chunks": [],
        "regenerated_questions": [],

        # Summary
        "summary": None,

        # Final Output
        "final_output": {},

        # Error
        "error": None,
    }

    # ========================================================
    # EXECUTE GRAPH
    # ========================================================

    print(
        "Calling graph.invoke() ..."
    )

    result = graph.invoke(
        initial_state,
        config=config,
    )

    print(
        "graph.invoke() finished"
    )

    # ========================================================
    # CHECK INTERRUPT
    # ========================================================

    updated_state = graph.get_state(
        config
    )

    print(
        "Pending Nodes after execution:",
        updated_state.next
    )

    interrupt_data = get_interrupt_data(
        config
    )

    # ========================================================
    # RETURN LO SELECTION TO FRONTEND
    # ========================================================

    if interrupt_data:

        print(
            "Interrupt detected:"
        )

        print(
            interrupt_data
        )

        return {
            "interrupt": interrupt_data,
            "pending": list(
                updated_state.next
            ),
            "state": result,
        }

    # ========================================================
    # NORMAL RESULT
    # ========================================================

    print("=" * 80)

    return result


# ============================================================
# RESUME ASSESSMENT APPROVAL
# ============================================================

@router.post("/resume")
def resume(request: ResumeRequest):

    print("\n" + "=" * 80)
    print("RESUME API HIT")
    print("Thread ID :", request.thread_id)
    print("Status    :", request.approval_status)
    print("Feedback  :", request.feedback)
    print("=" * 80)

    config = {
        "configurable": {
            "thread_id": request.thread_id
        }
    }

    current_state = graph.get_state(
        config
    )

    print(
        "Pending Nodes :",
        current_state.next
    )

    if not current_state.next:

        return {
            "error": (
                "This conversation is not "
                "waiting for approval."
            )
        }

    pending_node = current_state.next[0]

    if pending_node != "assessment_approval":

        return {
            "error": (
                f"Graph is currently waiting at "
                f"'{pending_node}', not "
                "assessment approval."
            ),
            "pending": list(
                current_state.next
            ),
        }

    result = graph.invoke(
        Command(
            resume={
                "approval_status":
                    request.approval_status,

                "feedback":
                    request.feedback,
            }
        ),
        config=config,
    )

    updated_state = graph.get_state(
        config
    )

    print(
        "Pending Nodes after resume:",
        updated_state.next
    )

    print("=" * 80)

    return result