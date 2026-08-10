from langchain_core.messages import BaseMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import ConversationOutput
from app.prompts.conversation_prompt import CONVERSATION_PROMPT


class ConversationService:
   

    def __init__(self):

        self.llm = ChatOpenAI(
            model=Settings.LLM_MODEL,
            temperature=0,
        )

        self.structured_llm = self.llm.with_structured_output(
            ConversationOutput
        )

        self.chain = (
            ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        CONVERSATION_PROMPT,
                    ),
                    MessagesPlaceholder(
                        variable_name="messages",
                    ),
                ]
            )
            | self.structured_llm
        )

    def understand_teacher(
        self,
        messages: list[BaseMessage],
    ) -> ConversationOutput:

        return self.chain.invoke(
            {
                "messages": messages,
            }
        )


conversation_service = ConversationService()