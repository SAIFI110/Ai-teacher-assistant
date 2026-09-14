import sqlite3

from langgraph.graph import START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from app.config import Settings
from app.graph.builder import build_graph
from app.graph.nodes.load_last_assessment_node import (
    load_last_assessment_node,
)

from app.graph.router import (
    conversation_router,
    assessment_router,
    requirement_router,
    lo_decision_router,
    chunk_reasoning_router,
    last_assessment_router,
)

conn = sqlite3.connect(
    str(Settings.CHECKPOINT_PATH),
    check_same_thread=False,
)

memory = SqliteSaver(conn)


def create_graph():

    graph = build_graph()

   
    # START
   

    graph.add_edge(
        START,
        "conversation",
    )

   
    # CONVERSATION
   

    graph.add_conditional_edges(
    "conversation",
    conversation_router,
    {
        "requirement_check": "requirement_check",
        "load_last_assessment": "load_last_assessment",
        END: END,
    },
)

    graph.add_node(
        "load_last_assessment",
        load_last_assessment_node,
    )

    graph.add_conditional_edges(
        "load_last_assessment",
        last_assessment_router,
        {
            "feedback": "feedback",
            END: END,
        },
    )

    graph.add_conditional_edges(
    "requirement_check",
     requirement_router,
    {
        "clarification": END,
        "curriculum": "curriculum",
    },
)
    # CURRICULUM
   

    graph.add_edge(
    "curriculum",
    "lo_decision",
)
    graph.add_edge(
        "lo_decision",
        "assessment_requirements",
    )

    graph.add_edge(
        "assessment_requirements",
        "retriever",
    )
   
    # RETRIEVAL
   

    graph.add_edge(
        "retriever",
        "chunk_reasoning",
    )

   
    # CHUNK REASONING
   

    graph.add_conditional_edges(
     "chunk_reasoning",
    chunk_reasoning_router,
    {
        "assessment": "assessment",
        "no_evidence": END,
    },
)

   
    # ASSESSMENT
   

    graph.add_edge(
        "assessment",
        "assessment_approval",
    )

   
    # ASSESSMENT APPROVAL
   

    graph.add_conditional_edges(
        "assessment_approval",
        assessment_router,
        {
            "summary": "summary",
            "feedback": "feedback",
        },
    )

   
    # FEEDBACK
   

    graph.add_edge(
        "feedback",
        "assessment",
    )

    graph.add_edge(
     "assessment",
     "assessment_approval",
)

   
    # FINAL SUMMARY
   

    graph.add_edge(
        "summary",
        "formatter",
    )

   
    # FORMATTER
   

    graph.add_edge(
        "formatter",
        END,
    )

    return graph.compile(
        checkpointer=memory,
    )
