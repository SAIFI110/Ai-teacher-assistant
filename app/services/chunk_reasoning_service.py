from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import ChunkRankingOutput
from app.prompts.chunk_reasoning_prompt import (
    CHUNK_REASONING_PROMPT,
)


class ChunkReasoningService:

    def __init__(self):

        self.llm = ChatOpenAI(
            model=Settings.LLM_MODEL,
            temperature=0,
        )

        self.structured_llm = (
            self.llm.with_structured_output(
                ChunkRankingOutput
            )
        )

    def analyze_chunks(
        self,
        user_query: str,
        topic: str | None,
        assessment_type: str | None,
        difficulty: str | None,
        domain: str | None,
        subdomain: str | None,
        learning_outcomes: list[str],
        retrieved_chunks: list[dict],
    ) -> ChunkRankingOutput:

        if not retrieved_chunks:
            return ChunkRankingOutput(
                selected_chunk_ids=[],
                reasoning="No retrieved chunks were available for evaluation.",
            )

        formatted_chunks = []

        for index, chunk in enumerate(
            retrieved_chunks,
            start=1,
        ):

            metadata = chunk.get(
                "metadata",
                {},
            )

            chunk_id = metadata.get(
                "chunk_id",
                f"unknown_{index}",
            )

            content = chunk.get(
                "content",
                "",
            )

            formatted_chunks.append(
                f"""
Chunk ID: {chunk_id}

Content:
{content}
"""
            )

        chunks_text = "\n---\n".join(
            formatted_chunks
        )

        prompt = (
            CHUNK_REASONING_PROMPT.format_messages(
                user_query=user_query or "",
                topic=topic or "",
                assessment_type=(
                    assessment_type or ""
                ),
                difficulty=difficulty or "",
                domain=domain or "",
                subdomain=subdomain or "",
                learning_outcomes=(
                    "\n".join(
                        learning_outcomes
                    )
                ),
                retrieved_chunks=chunks_text,
            )
        )

        return self.structured_llm.invoke(
            prompt
        )


chunk_reasoning_service = (
    ChunkReasoningService()
)