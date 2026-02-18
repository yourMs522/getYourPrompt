"""
API 요청/응답 Pydantic 스키마
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


# ===========================================
# Enums — 선택 옵션 정의
# ===========================================

class Category(str, Enum):
    WRITING = "writing"
    LEARNING = "learning"
    CODING = "coding"
    BUSINESS_DOC = "business_doc"


class Tone(str, Enum):
    FORMAL = "formal"
    CASUAL = "casual"
    HUMOROUS = "humorous"
    PROFESSIONAL = "professional"
    FRIENDLY = "friendly"


class OutputFormat(str, Enum):
    PARAGRAPH = "paragraph"
    LIST = "list"
    TABLE = "table"
    CODE = "code"
    FREE = "free"


class DetailLevel(str, Enum):
    BRIEF = "brief"
    NORMAL = "normal"
    DETAILED = "detailed"


class Language(str, Enum):
    KO = "ko"
    EN = "en"


# --- 글쓰기/블로그 ---
class WritingType(str, Enum):
    BLOG_POST = "blog_post"
    ESSAY = "essay"
    SNS = "sns"
    AD_COPY = "ad_copy"
    STORY = "story"


class WritingPurpose(str, Enum):
    INFORM = "inform"
    PERSUADE = "persuade"
    EMOTIONAL = "emotional"
    REVIEW = "review"
    SEO = "seo"


class WritingLength(str, Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"


# --- 학습/요약 ---
class LearningMethod(str, Enum):
    EXPLAIN = "explain"
    COMPARE = "compare"
    QUIZ = "quiz"
    STEP_BY_STEP = "step_by_step"


class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class SummaryTarget(str, Enum):
    DOCUMENT = "document"
    VIDEO = "video"
    BOOK = "book"
    PAPER = "paper"


# --- 코딩/개발 ---
class CodingTaskType(str, Enum):
    WRITE_CODE = "write_code"
    DEBUG = "debug"
    REVIEW = "review"
    ARCHITECTURE = "architecture"
    DOCS = "docs"


class ExperienceLevel(str, Enum):
    JUNIOR = "junior"
    MID = "mid"
    SENIOR = "senior"


# --- 업무 문서 ---
class DocType(str, Enum):
    REPORT = "report"
    EMAIL = "email"
    PROPOSAL = "proposal"
    MEETING_NOTES = "meeting_notes"
    PITCH = "pitch"


class Audience(str, Enum):
    EXECUTIVE = "executive"
    COLLEAGUE = "colleague"
    CLIENT = "client"
    PARTNER = "partner"


class Urgency(str, Enum):
    NORMAL = "normal"
    IMPORTANT = "important"
    URGENT = "urgent"


# ===========================================
# 요청 스키마
# ===========================================

class CommonOptions(BaseModel):
    """모든 카테고리 공통 옵션"""
    tone: Tone = Tone.FORMAL
    format: OutputFormat = OutputFormat.PARAGRAPH
    detail_level: DetailLevel = DetailLevel.NORMAL


class WritingOptions(CommonOptions):
    """글쓰기/블로그 세부 옵션"""
    writing_type: WritingType = WritingType.BLOG_POST
    purpose: WritingPurpose = WritingPurpose.INFORM
    length: WritingLength = WritingLength.MEDIUM


class LearningOptions(CommonOptions):
    """학습/요약 세부 옵션"""
    learning_method: LearningMethod = LearningMethod.EXPLAIN
    difficulty: Difficulty = Difficulty.BEGINNER
    summary_target: SummaryTarget = SummaryTarget.DOCUMENT


class CodingOptions(CommonOptions):
    """코딩/개발 세부 옵션"""
    task_type: CodingTaskType = CodingTaskType.WRITE_CODE
    programming_language: str = "Python"
    experience_level: ExperienceLevel = ExperienceLevel.MID


class BusinessDocOptions(CommonOptions):
    """업무 문서 세부 옵션"""
    doc_type: DocType = DocType.REPORT
    audience: Audience = Audience.EXECUTIVE
    urgency: Urgency = Urgency.NORMAL


class PromptGenerateRequest(BaseModel):
    """프롬프트 생성 API 요청"""
    category: Category
    options: dict = Field(..., description="카테고리별 옵션 (공통 + 세부)")
    user_input: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="사용자의 구체적 요청사항",
    )
    language: Language = Language.KO


# ===========================================
# 응답 스키마
# ===========================================

class PromptGenerateResponse(BaseModel):
    """프롬프트 생성 완료 응답 (non-streaming)"""
    generated_prompt: str
    token_count: Optional[int] = None
    model_used: str


class CategoryInfo(BaseModel):
    """카테고리 정보"""
    id: str
    name: str
    name_en: str
    icon: str
    options: list[dict]


class TemplatesResponse(BaseModel):
    """카테고리/옵션 목록 응답"""
    categories: list[CategoryInfo]
    common_options: list[dict]


class HealthResponse(BaseModel):
    """헬스체크 응답"""
    status: str
    version: str
    environment: str
