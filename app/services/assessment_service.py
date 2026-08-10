from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import AssessmentOutput
from app.prompts.assessment_prompt import ASSESSMENT_PROMPT


class AssessmentService:

    def __init__(self):

        self.llm = ChatOpenAI(
            model=Settings.LLM_MODEL,
            temperature=Settings.TEMPERATURE,
        )

        self.structured_llm = (
            self.llm.with_structured_output(
                AssessmentOutput
            )
        )

        self.chain = (
            ChatPromptTemplate.from_template(
                ASSESSMENT_PROMPT
            )
            | self.structured_llm
        )

    def generate_assessment(
        self,
        assessment_type: str | None,
        difficulty: str | None,
        number_of_questions: int | None,
        topic: str | None,
        domain: str | None,
        subdomain: str | None,
        learning_outcomes: list[str],
        context: str,
    ) -> AssessmentOutput:

        return self.chain.invoke(
            {
                "assessment_type": assessment_type,
                "difficulty": difficulty,
                "number_of_questions": number_of_questions,
                "topic": topic,
                "domain": domain,
                "subdomain": subdomain,
                "learning_outcomes": "\n".join(
                    learning_outcomes
                ),
                "context": context,
            }
        )


assessment_service = AssessmentService()