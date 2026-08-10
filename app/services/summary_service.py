from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import SummaryOutput
from app.prompts.summary_prompt import SUMMARY_PROMPT


class SummaryService:
    """
    Generates a concise teaching summary
    from the retrieved curriculum content.
    """

    def __init__(self):

        self.llm = ChatOpenAI(
            model=Settings.LLM_MODEL,
            temperature=Settings.TEMPERATURE,
        )

        self.structured_llm = (
            self.llm.with_structured_output(
                SummaryOutput
            )
        )

        self.chain = (
            ChatPromptTemplate.from_template(
                SUMMARY_PROMPT
            )
            | self.structured_llm
        )

    def generate_summary(
        self,
        learning_outcomes: list[str],
        context: str,
    ) -> SummaryOutput:

        return self.chain.invoke(
            {
                "learning_outcomes": "\n".join(
                    learning_outcomes
                ),
                "context": context,
            }
        )


summary_service = SummaryService()