from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field



# Conversation


class ConversationIntent(str, Enum):
    GREETING = "greeting"
    GENERAL_CONVERSATION = "general_conversation"
    CREATE_ASSESSMENT = "create_assessment"
    REVISE_ASSESSMENT = "revise_assessment"


class AssessmentType(str, Enum):
    MCQ = "mcq"
    SHORT_QUESTIONS = "short_questions"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class ConversationOutput(BaseModel):

    intent: ConversationIntent
    assessment_type: Optional[AssessmentType] = None
    topic: Optional[str] = None
    difficulty: Optional[DifficultyLevel] = None
    number_of_questions: Optional[int] = None
    response: Optional[str] = None

class LORankingOutput(BaseModel):

    selected_learning_outcomes: List[str]
    reasoning: str
    confidence: float = Field(ge=0.0, le=1.0)

class ChunkRankingOutput(BaseModel):

    selected_chunk_ids: List[str]
    reasoning: str

class FeedbackAnalysisOutput(BaseModel):

    questions_to_regenerate: List[int] = Field(
        default_factory=list
    )
    reasoning: str



# Curriculum


class CurriculumOutput(BaseModel):

    domain: str
    subdomain: str
    learning_outcomes: List[str]
    reasoning: str
    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )


# Retrieval


class RetrievedChunk(BaseModel):

    chunk_id: str
    content: str
    score: float



# Assessment


class Question(BaseModel):

    domain: str
    subdomain: str
    learning_outcome: str
    question: str
    options: List[str] = Field(
        default_factory=list
    )

    answer: str
    explanation: Optional[str] = None


class AssessmentOutput(BaseModel):

    title: str
    topic: str
    assessment_type: str
    assessment: List[Question]



# Teacher Feedback


class TeacherFeedback(BaseModel):

    feedback: str
    questions_to_regenerate: List[int] = Field(
        default_factory=list
    )



# Approval


class ApprovalStatus(str, Enum):

    APPROVED = "approved"
    NEEDS_REVISION = "needs_revision"


class ApprovalDecision(BaseModel):

    status: ApprovalStatus
    feedback: Optional[str] = None



# Summary


class SummaryOutput(BaseModel):

    summary: str