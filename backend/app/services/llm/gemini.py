"""
Google Gemini Flash LLM 구현
기본 모델로 사용 — 최저 비용, 무료 쿼터 제공
"""

import google.generativeai as genai
from typing import AsyncGenerator
import asyncio
import logging

from app.services.llm.base import BaseLLMService
from app.config import get_settings

logger = logging.getLogger(__name__)


class GeminiService(BaseLLMService):
    """Google Gemini Flash 서비스"""

    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self._model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            generation_config=genai.GenerationConfig(
                temperature=0.7,
                top_p=0.9,
                max_output_tokens=2048,
            ),
        )

    @property
    def model_name(self) -> str:
        return "gemini-2.0-flash"

    async def generate_stream(
        self,
        system_prompt: str,
        user_message: str,
    ) -> AsyncGenerator[str, None]:
        """스트리밍 방식으로 프롬프트 생성"""
        try:
            # Gemini는 system_instruction으로 시스템 프롬프트 전달
            model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                system_instruction=system_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    max_output_tokens=2048,
                ),
            )

            # 동기 API를 비동기로 래핑 (스트리밍)
            response = await asyncio.to_thread(
                model.generate_content,
                user_message,
                stream=True,
            )

            for chunk in response:
                if chunk.text:
                    yield chunk.text

        except Exception as e:
            logger.error(f"Gemini 스트리밍 생성 실패: {e}")
            raise

    async def generate(
        self,
        system_prompt: str,
        user_message: str,
    ) -> dict:
        """한번에 전체 텍스트 생성"""
        try:
            model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                system_instruction=system_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    max_output_tokens=2048,
                ),
            )

            response = await asyncio.to_thread(
                model.generate_content,
                user_message,
            )

            return {
                "text": response.text,
                "token_count": response.usage_metadata.total_token_count
                if response.usage_metadata
                else None,
            }

        except Exception as e:
            logger.error(f"Gemini 생성 실패: {e}")
            raise
