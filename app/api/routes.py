from fastapi import APIRouter
from pydantic import BaseModel, Field
from langgraph.types import Command
from langchain_core.messages import HumanMessage

from app.graph.graph import create_graph

router = APIRouter()

graph = create_graph()



 # REQUEST SCHEMAS


class ChatRequest(BaseModel):
    thread_id: str
    teacher_id: str = Field(min_length=1, max_length=255)
    message: str


class ResumeRequest(BaseModel):
    thread_id: str
    approval_status: str
    feedback: str = ""



# HELPERS


def get_interrupt_data(config):

    snapshot = graph.get_state(config)

    if not snapshot.next:
        return None

    for task in snapshot.tasks:

        interrupts = getattr(
            task,
            "interrupts",
            None,
        )

        if interrupts:

            interrupt = interrupts[0]

            if hasattr(
                interrupt,
                "value",
            ):
                return interrupt.value

            if isinstance(
                interrupt,
                dict,
            ):
                return interrupt

    return None


def build_chat_response(config, result):

    updated_state = graph.get_state(config)

    # ``graph.invoke`` can return only this run's updates. At an approval
    # interrupt that may omit the generated assessment, while the checkpoint
    # already contains it. Use the checkpoint as the response base.
    response = dict(updated_state.values)
    response.update(dict(result))

    response.pop("__interrupt__", None)

    response["pending"] = list(
        updated_state.next
    )

    interrupt_data = get_interrupt_data(
        config
    )

    if (
        interrupt_data
        and interrupt_data.get("type")
        == "learning_outcome_selection"
    ):
        response.pop("learning_outcomes", None)

    response["interrupt"] = (
        interrupt_data
        if interrupt_data
        else None
    )

    return response
# ============================================================
# CHAT


def chat(thread_id: str, message: str, teacher_id):

    print("\n" + "=" * 80)
    print("CHAT CALLED")
    print("Thread ID :", thread_id)
    print("Message   :", message)
    print("=" * 80)

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    
    # CHECK EXISTING INTERRUPT
    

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
                    resume=message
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

            # IMPORTANT:
            # build_chat_response() checks again whether
            # another interrupt occurred.
            return build_chat_response(
                config,
                result
            )

        # ----------------------------------------------------
        # ASSESSMENT REQUIREMENTS
        # ----------------------------------------------------

        if pending_node == "assessment_requirements":

            print(
                "Graph is waiting for assessment requirements."
            )

            result = graph.invoke(
                Command(
                    resume=message
                ),
                config=config,
            )

            print(
                "Assessment requirements received."
            )

            updated_state = graph.get_state(
                config
            )

            print(
                "Pending Nodes after assessment requirements:",
                updated_state.next
            )

            return build_chat_response(
                config,
                result
            )

        # ----------------------------------------------------
        # ASSESSMENT APPROVAL
        # ----------------------------------------------------

        return build_chat_response(
            config,
            {
                "error": (
                    "Assessment is waiting for approval. "
                    "Please approve or request revision."
                )
            }
        )

    
    # NEW CHAT MESSAGE
    

    initial_state = {

        # Conversation
        "messages": [
            HumanMessage(
                content=message
            )
        ],

        "user_query": message,
        "original_request": message,
        "teacher_response": None,
        "teacher_id": teacher_id.strip(),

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
        "assessment_record_id": None,
        "parent_assessment_id": None,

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

    
    # EXECUTE GRAPH
    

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

    updated_state = graph.get_state(
        config
    )
    if updated_state.next:

     interrupt_data = updated_state.tasks[0].interrupts[0].value

     print("Interrupt detected:")
     print(interrupt_data)

     result["interrupt"] = interrupt_data

     result["__pending__"] = list(
        updated_state.next
    )

    print(
        "Pending Nodes after graph execution:",
        updated_state.next
    )

    # ========================================================
    # SINGLE RESPONSE PATH
    # ========================================================

    return build_chat_response(
        config,
        result
    )



# RESUME ASSESSMENT APPROVAL


def resume(thread_id: str, approval_status: str, feedback: str = ""):

    print("\n" + "=" * 80)
    print("RESUME CALLED")
    print("Thread ID :", thread_id)
    print("Status    :", approval_status)
    print("Feedback  :", feedback)
    print("=" * 80)

    config = {
        "configurable": {
            "thread_id": thread_id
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

        return build_chat_response(
            config,
            {
                "error": (
                    "This conversation is not "
                    "waiting for approval."
                )
            }
        )

    pending_node = current_state.next[0]

    if pending_node != "assessment_approval":

        return build_chat_response(
            config,
            {
                "error": (
                    f"Graph is currently waiting at "
                    f"'{pending_node}', not "
                    "assessment approval."
                )
            }
        )

    # ========================================================
    # RESUME GRAPH
    # ========================================================

    result = graph.invoke(
        Command(
            resume={
                "approval_status":
                    approval_status,

                "feedback":
                    feedback,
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

    # IMPORTANT:
    # This checks again for a second interrupt.
    return build_chat_response(
        config,
        result
    )


# FASTAPI ENDPOINTS


@router.post("/chat")
def chat_endpoint(request: ChatRequest):
    """Start or continue a teacher chat session."""
    return chat(
        thread_id=request.thread_id,
        message=request.message,
        teacher_id=request.teacher_id,
    )


@router.post("/resume")
def resume_endpoint(request: ResumeRequest):
    """Resume a graph waiting for assessment approval."""
    return resume(
        thread_id=request.thread_id,
        approval_status=request.approval_status,
        feedback=request.feedback,
    )
