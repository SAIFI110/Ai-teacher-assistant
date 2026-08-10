from app.graph.state import AssessmentState
from app.services.retriever_service import (
    retriever_service,
)


def retriever_node(
    state: AssessmentState,
) -> AssessmentState:

    learning_outcomes = state.get(
        "learning_outcomes",
        [],
    )

    query_parts = [

        f"Teacher Request: "
        f"{state.get('user_query', '')}",

        f"Topic: "
        f"{state.get('topic', '')}",

        f"Assessment Type: "
        f"{state.get('assessment_type', '')}",

        f"Difficulty: "
        f"{state.get('difficulty', '')}",

        f"Domain: "
        f"{state.get('domain', '')}",

        f"Subdomain: "
        f"{state.get('subdomain', '')}",

        "Learning Outcomes:\n"
        + "\n".join(
            learning_outcomes
        ),
    ]

    query = "\n".join(
        query_parts
    )

    print(
        "\n=== RETRIEVAL QUERY ==="
    )

    print(query)

    print(
        "====\n"
    )

    results = (
        retriever_service.retrieve(
            query=query,

            # Final number of chunks
            # passed forward.
            k=5,

            # MMR candidate pool
            candidate_k=10,

            # Initial Qdrant candidate pool
            fetch_k=15,

            # Balanced relevance/diversity
            lambda_mult=0.5,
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
            doc.page_content[:300]
        )

        retrieved_chunks.append(
            {
                "content": (
                    doc.page_content
                ),
                "metadata": metadata,
            }
        )

        retrieval_scores.append(
            float(score)
        )

    print(
        "====\n"
    )

    state[
        "retrieval_query"
    ] = query

    state[
        "retrieved_chunks"
    ] = retrieved_chunks

    state[
        "retrieval_scores"
    ] = retrieval_scores

    # These are currently the
    # final reranked chunks.
    state[
        "ranked_chunks"
    ] = retrieved_chunks

    return state