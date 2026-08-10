from app.graph.state import AssessmentState
from app.services.chunk_reasoning_service import (
    chunk_reasoning_service,
)


def chunk_reasoning_node(
    state: AssessmentState,
) -> AssessmentState:

    retrieved_chunks = state.get(
        "retrieved_chunks",
        [],
    )

    if not retrieved_chunks:

        state["ranked_chunks"] = []

        state["chunk_reasoning"] = (
            "No retrieved chunks were available."
        )

        state["context"] = ""

        return state

    result = (
        chunk_reasoning_service.analyze_chunks(
            user_query=state.get(
                "user_query",
                "",
            ),
            topic=state.get(
                "topic",
            ),
            assessment_type=state.get(
                "assessment_type",
            ),
            difficulty=state.get(
                "difficulty",
            ),
            domain=state.get(
                "domain",
            ),
            subdomain=state.get(
                "subdomain",
            ),
            learning_outcomes=state.get(
                "learning_outcomes",
                [],
            ),
            retrieved_chunks=retrieved_chunks,
        )
    )

    selected_ids = set(
        result.selected_chunk_ids
    )

    ranked_chunks = []

    for chunk in retrieved_chunks:

        metadata = chunk.get(
            "metadata",
            {},
        )

        chunk_id = metadata.get(
            "chunk_id",
        )

        if chunk_id in selected_ids:

            ranked_chunks.append(
                chunk,
            )

    state["ranked_chunks"] = ranked_chunks

    state["chunk_reasoning"] = (
        result.reasoning
    )

   
    # Build final context for assessment generation
   

    context_parts = []

    for index, chunk in enumerate(
        ranked_chunks,
        start=1,
    ):

        metadata = chunk.get(
            "metadata",
            {},
        )

        content = chunk.get(
            "content",
            "",
        )

        chunk_id = metadata.get(
            "chunk_id",
            "unknown",
        )

        page_start = metadata.get(
            "page_start",
            "unknown",
        )

        page_end = metadata.get(
            "page_end",
            page_start,
        )

        context_parts.append(
            f"""
 Evidence Chunk {index} ---
Chunk ID: {chunk_id}
Pages: {page_start}-{page_end}

{content}
"""
        )

    state["context"] = "\n".join(
        context_parts
    )

   
    # Debug
   

    print(
        "\n=== CHUNK REASONING ==="
    )

    print(
        "Selected Chunk IDs:",
        result.selected_chunk_ids,
    )

    print(
        "Reasoning:",
        result.reasoning,
    )

    print(
        "Selected Chunks:",
        len(ranked_chunks),
    )

    print(
        "Context Length:",
        len(state["context"]),
    )

    print(
        "===\n"
    )

    return state