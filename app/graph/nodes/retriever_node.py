from app.graph.state import AssessmentState
from app.services.retriever_service import (
    retriever_service,
)


def retriever_node(
    state: AssessmentState,
) -> AssessmentState:

    learning_outcomes = state.get(
        "selected_learning_outcomes",
        [],
    )
  # Clean, natural language semantic query construction
    query_parts = []
    topic = state.get("topic")
    if topic:
        query_parts.append(topic)

    if learning_outcomes:
        query_parts.append(". ".join(learning_outcomes))

    query = " ".join(query_parts).strip()

    if not query:
        query = state.get("user_query", "").strip()

    print("\n=== RETRIEVAL QUERY ===")
    print(query)
    print("====\n")
    # ============================================================
    # RETRIEVAL
    # ============================================================

    results = (
        retriever_service.retrieve(
            query=query,

            k=5,

            candidate_k=15,

            fetch_k=30,

            lambda_mult=0.7,
        )
    )

    retrieved_chunks = []
    retrieval_scores = []

    print(
        "\n=== FINAL RETRIEVAL ==="
    )

    for i, (doc, score) in enumerate(
        results
    ):

        metadata = (
            doc.metadata or {}
        )

        print(
            f"\nChunk {i + 1}"
        )

        print(
            "Reranker Score:",
            score,
        )

        print(
            "Chunk ID:",
            metadata.get(
                "chunk_id"
            ),
        )

        print(
            "Page:",
            metadata.get(
                "page_start"
            ),
        )

        print(
            "Domain:",
            metadata.get(
                "domain"
            ),
        )

        print(
            "Subdomain:",
            metadata.get(
                "subdomain"
            ),
        )

        print(
            "Learning Outcomes:",
            metadata.get(
                "learning_outcomes"
            ),
        )

        print(
            doc.page_content[:500]
        )

        retrieved_chunks.append(
            {
                "content": doc.page_content,
                "metadata": metadata,
            }
        )

        retrieval_scores.append(
            float(score)
        )

    print(
        "====\n"
    )

    # ============================================================
    # SAVE RETRIEVAL RESULTS
    # ============================================================

    state["retrieval_query"] = query

    state["retrieved_chunks"] = (
        retrieved_chunks
    )

    state["retrieval_scores"] = (
        retrieval_scores
    )

    state["ranked_chunks"] = (
        retrieved_chunks
    )

    return state