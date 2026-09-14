from typing import Annotated

from typing_extensions import TypedDict
from langgraph.graph.message import add_messages


class AssessmentState(TypedDict):

   
    # Conversation
   

    messages: Annotated[list, add_messages]

    user_query: str
    original_request: str
    teacher_response: str | None
    teacher_id: str

   
    # Intent Analysis
   

    intent: str

    assessment_type: str | None
    topic: str | None
    difficulty: str | None
    number_of_questions: int | None

   
    # Curriculum Reasoning
   

    domain: str | None
    subdomain: str | None

    # LOs discovered by curriculum reasoning
    learning_outcomes: list[str]

    # Detailed LO information for teacher display
    learning_outcome_details: list[dict]

    # LOs finally selected by teacher
    selected_learning_outcomes: list[str]

# True when teacher must choose from multiple LOs
    lo_selection_pending: bool
    # Retrieval
   

    # Rich query used for vector retrieval
    retrieval_query: str | None

    # Initial candidates returned by:
    # MMR + Cross-Encoder reranking
    retrieved_chunks: list[dict]

    # Scores corresponding to retrieved_chunks
    retrieval_scores: list[float]

   
    # Chunk Reasoning
   

    # Chunk IDs selected by the reasoning agent
    ranked_chunks: list[dict]

    # Explanation produced by the reasoning agent
    chunk_reasoning: str | None

    # Final context passed to assessment generation
    context: str

   
    # Assessment Generation
   

    assessment: dict
    assessment_record_id: str | None
    parent_assessment_id: str | None

   
    # Assessment Approval
   

    assessment_approval_status: str | None
    assessment_feedback: str | None

   
    # Feedback / Refinement
   

    # Structured interpretation of teacher feedback
    feedback_analysis: str | None

    # Question numbers that need regeneration
    questions_to_regenerate: list[int]

    # New chunks retrieved specifically
    # for fixing teacher feedback
    feedback_retrieved_chunks: list[dict]

    # Replacement questions generated
    # after feedback
    regenerated_questions: list[dict]

   
    # Final Summary
   

    summary: str | None

    # Final Output
   
    final_output: dict

   
    # Error Handling
   

    error: str | None
