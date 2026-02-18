"""
프롬프트 생성 API 라우터
- POST /api/v1/generate — SSE 스트리밍 프롬프트 생성
- GET  /api/v1/templates — 카테고리/옵션 목록
"""

import hashlib
import json
import logging

from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse

from app.schemas.prompt import PromptGenerateRequest
from app.services.prompt_engine import prompt_engine
from app.services.llm.gemini import GeminiService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["prompt"])

# LLM 서비스 인스턴스
llm_service = GeminiService()


@router.post("/generate")
async def generate_prompt(request: PromptGenerateRequest, req: Request):
    """
    프롬프트 생성 (SSE 스트리밍)

    사용자의 카테고리, 옵션, 입력을 받아
    메타 프롬프트를 조합하고 LLM으로 최적화된 프롬프트를 생성합니다.
    """

    # 1. 메타 프롬프트 조합
    messages = prompt_engine.build_messages(request)

    # 2. SSE 스트리밍 응답
    async def event_generator():
        full_text = ""
        try:
            async for chunk in llm_service.generate_stream(
                system_prompt=messages["system"],
                user_message=messages["user"],
            ):
                full_text += chunk
                yield {
                    "event": "chunk",
                    "data": json.dumps({"content": chunk}, ensure_ascii=False),
                }

            # 완료 이벤트
            yield {
                "event": "done",
                "data": json.dumps(
                    {
                        "model_used": llm_service.model_name,
                        "total_length": len(full_text),
                    },
                    ensure_ascii=False,
                ),
            }

            # 3. 세션 로그 저장 (비동기, 에러 시 무시)
            try:
                # TODO: DB 저장 로직 (Phase 2에서 구현)
                logger.info(
                    f"프롬프트 생성 완료: category={request.category}, "
                    f"length={len(full_text)}"
                )
            except Exception as e:
                logger.warning(f"세션 저장 실패 (무시): {e}")

        except Exception as e:
            logger.error(f"프롬프트 생성 실패: {e}")
            yield {
                "event": "error",
                "data": json.dumps(
                    {"message": "프롬프트 생성 중 오류가 발생했습니다. 다시 시도해주세요."},
                    ensure_ascii=False,
                ),
            }

    return EventSourceResponse(event_generator())


@router.get("/templates")
async def get_templates():
    """
    카테고리 및 옵션 목록 반환
    프론트엔드에서 동적으로 UI를 구성하는 데 사용
    """
    return {
        "categories": [
            {
                "id": "writing",
                "name": "글쓰기/블로그",
                "name_en": "Writing / Blog",
                "icon": "✏️",
                "options": [
                    {
                        "id": "writing_type",
                        "label": "글 유형",
                        "label_en": "Writing Type",
                        "choices": [
                            {"value": "blog_post", "label": "블로그 포스트"},
                            {"value": "essay", "label": "에세이"},
                            {"value": "sns", "label": "SNS 글"},
                            {"value": "ad_copy", "label": "광고 카피"},
                            {"value": "story", "label": "스토리"},
                        ],
                    },
                    {
                        "id": "purpose",
                        "label": "목적",
                        "label_en": "Purpose",
                        "choices": [
                            {"value": "inform", "label": "정보 전달"},
                            {"value": "persuade", "label": "설득"},
                            {"value": "emotional", "label": "감성"},
                            {"value": "review", "label": "리뷰"},
                            {"value": "seo", "label": "SEO 최적화"},
                        ],
                    },
                    {
                        "id": "length",
                        "label": "분량",
                        "label_en": "Length",
                        "choices": [
                            {"value": "short", "label": "짧은 글 (300자)"},
                            {"value": "medium", "label": "중간 (800자)"},
                            {"value": "long", "label": "긴 글 (1500자+)"},
                        ],
                    },
                ],
            },
            {
                "id": "learning",
                "name": "학습/요약",
                "name_en": "Learning / Summary",
                "icon": "📚",
                "options": [
                    {
                        "id": "learning_method",
                        "label": "학습 방식",
                        "label_en": "Learning Method",
                        "choices": [
                            {"value": "explain", "label": "개념 설명"},
                            {"value": "compare", "label": "비교 분석"},
                            {"value": "quiz", "label": "퀴즈 형태"},
                            {"value": "step_by_step", "label": "단계별 학습"},
                        ],
                    },
                    {
                        "id": "difficulty",
                        "label": "난이도",
                        "label_en": "Difficulty",
                        "choices": [
                            {"value": "beginner", "label": "초급 (입문자)"},
                            {"value": "intermediate", "label": "중급"},
                            {"value": "advanced", "label": "고급 (전문가)"},
                        ],
                    },
                    {
                        "id": "summary_target",
                        "label": "요약 대상",
                        "label_en": "Summary Target",
                        "choices": [
                            {"value": "document", "label": "문서/글"},
                            {"value": "video", "label": "영상"},
                            {"value": "book", "label": "책"},
                            {"value": "paper", "label": "논문"},
                        ],
                    },
                ],
            },
            {
                "id": "coding",
                "name": "코딩/개발",
                "name_en": "Coding / Dev",
                "icon": "💻",
                "options": [
                    {
                        "id": "task_type",
                        "label": "작업 유형",
                        "label_en": "Task Type",
                        "choices": [
                            {"value": "write_code", "label": "코드 작성"},
                            {"value": "debug", "label": "디버깅"},
                            {"value": "review", "label": "코드 리뷰"},
                            {"value": "architecture", "label": "설계/아키텍처"},
                            {"value": "docs", "label": "문서화"},
                        ],
                    },
                    {
                        "id": "programming_language",
                        "label": "프로그래밍 언어",
                        "label_en": "Language",
                        "type": "select_or_input",
                        "choices": [
                            {"value": "Python", "label": "Python"},
                            {"value": "JavaScript", "label": "JavaScript"},
                            {"value": "Java", "label": "Java"},
                            {"value": "C++", "label": "C++"},
                        ],
                    },
                    {
                        "id": "experience_level",
                        "label": "경험 수준",
                        "label_en": "Experience",
                        "choices": [
                            {"value": "junior", "label": "초급"},
                            {"value": "mid", "label": "중급"},
                            {"value": "senior", "label": "시니어"},
                        ],
                    },
                ],
            },
            {
                "id": "business_doc",
                "name": "업무 문서",
                "name_en": "Business Doc",
                "icon": "📄",
                "options": [
                    {
                        "id": "doc_type",
                        "label": "문서 유형",
                        "label_en": "Document Type",
                        "choices": [
                            {"value": "report", "label": "보고서"},
                            {"value": "email", "label": "이메일"},
                            {"value": "proposal", "label": "기획안"},
                            {"value": "meeting_notes", "label": "회의록 정리"},
                            {"value": "pitch", "label": "제안서"},
                        ],
                    },
                    {
                        "id": "audience",
                        "label": "받는 대상",
                        "label_en": "Audience",
                        "choices": [
                            {"value": "executive", "label": "상사/경영진"},
                            {"value": "colleague", "label": "동료"},
                            {"value": "client", "label": "고객"},
                            {"value": "partner", "label": "외부 파트너"},
                        ],
                    },
                    {
                        "id": "urgency",
                        "label": "긴급도",
                        "label_en": "Urgency",
                        "choices": [
                            {"value": "normal", "label": "일반"},
                            {"value": "important", "label": "중요"},
                            {"value": "urgent", "label": "긴급"},
                        ],
                    },
                ],
            },
        ],
        "common_options": [
            {
                "id": "tone",
                "label": "톤 & 스타일",
                "label_en": "Tone & Style",
                "choices": [
                    {"value": "formal", "label": "격식체"},
                    {"value": "casual", "label": "캐주얼"},
                    {"value": "humorous", "label": "유머러스"},
                    {"value": "professional", "label": "전문적"},
                    {"value": "friendly", "label": "친근한"},
                ],
            },
            {
                "id": "format",
                "label": "출력 형식",
                "label_en": "Output Format",
                "choices": [
                    {"value": "paragraph", "label": "단락"},
                    {"value": "list", "label": "리스트"},
                    {"value": "table", "label": "표"},
                    {"value": "code", "label": "코드"},
                    {"value": "free", "label": "자유"},
                ],
            },
            {
                "id": "detail_level",
                "label": "상세도",
                "label_en": "Detail Level",
                "choices": [
                    {"value": "brief", "label": "간략"},
                    {"value": "normal", "label": "보통"},
                    {"value": "detailed", "label": "상세"},
                ],
            },
        ],
    }
