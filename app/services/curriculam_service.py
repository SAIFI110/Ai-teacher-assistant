from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import CurriculumOutput
from app.prompts.curriculam_prompt import CURRICULUM_PROMPT


class CurriculumService:

    def __init__(self):

        self.llm = ChatOpenAI(
            model=Settings.LLM_MODEL,
            temperature=0,
        )

        self.structured_llm = (
            self.llm.with_structured_output(
                CurriculumOutput
            )
        )

    def analyze_curriculum(
        self,
        teacher_query: str,
        topic: str | None,
        assessment_type: str | None,
        difficulty: str | None,
        curriculum_data: str,
    ) -> CurriculumOutput:

        prompt = CURRICULUM_PROMPT.format_messages(
            teacher_query=teacher_query,
            topic=(
    topic
    or "Not specifically provided. "
    "Reason from the teacher's request and "
    "the curriculum data."
),
            assessment_type=(
                assessment_type
                or "Not specified"
            ),
            difficulty=(
                difficulty
                or "Not specified"
            ),
            curriculum_data=curriculum_data,
        )

        return self.structured_llm.invoke(
            prompt
        )


curriculum_service = CurriculumService()