from langgraph.graph import StateGraph

from app.graph.nodes.assessment_requirements_node import assessment_requirements_node
from app.graph.state import AssessmentState
from app.graph.nodes.conversation_node import conversation_node
from app.graph.nodes.curriculam_node import curriculum_node
from app.graph.nodes.retriever_node import retriever_node
from app.graph.nodes.chunk_reasoning_node import chunk_reasoning_node
from app.graph.nodes.assessment_approval_node import assessment_approval_node
from app.graph.nodes.feedback_node import feedback_node
from app.graph.nodes.assessment_node import assessment_node
from app.graph.nodes.summary_node import summary_node
from app.graph.nodes.formatter_node import formatter_node
from app.graph.nodes.requirement_check_node import requirement_check_node
from app.graph.nodes.lo_decision_node import lo_decision_node




def build_graph() -> StateGraph:

    graph = StateGraph(AssessmentState)

  
    # Conversation
  

    graph.add_node(
        "conversation",
        conversation_node,
    )

    graph.add_node(
    "requirement_check",
    requirement_check_node,
)
    # Curriculum Reasoning
  

    graph.add_node(
        "curriculum",
        curriculum_node,
    )

    graph.add_node(
    "lo_decision",
    lo_decision_node,
)
    graph.add_node(
    "assessment_requirements",
    assessment_requirements_node,
)
  
    # Retrieval
    # MMR + Cross-Encoder
  

    graph.add_node(
        "retriever",
        retriever_node,
    )

  
    # Chunk Reasoning
    # Select best chunks for assessment
  

    graph.add_node(
        "chunk_reasoning",
        chunk_reasoning_node,
    )

  
    # Assessment Generation
  

    graph.add_node(
        "assessment",
        assessment_node,
    )

  
    # Assessment Approval
  

    graph.add_node(
        "assessment_approval",
        assessment_approval_node,
    )

  
    # Feedback / Refinement
  

    graph.add_node(
        "feedback",
        feedback_node,
    )

  
    # Final Summary
  

    graph.add_node(
        "summary",
        summary_node,
    )

  
    # Final Formatting
  

    graph.add_node(
        "formatter",
        formatter_node,
    )

    return graph