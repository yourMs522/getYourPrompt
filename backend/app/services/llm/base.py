"""
LLM 추상 인터페이스 — 모든 LLM 구현체의 베이스 클래스
모델 교체/추가 시 이 인터페이스만 구현하면 됨
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator


class BaseLLMService(ABC):
    """LLM 서비스 추상 클래스"""

    @abstractmethod
    async def generate_stream(
        self,
        system_prompt: str,
        user_message: str,
    ) -> AsyncGenerator[str, None]:
        """
        스트리밍 방식으로 텍스트 생성

        Args:
            system_prompt: 시스템 프롬프트 (고정)
            user_message: 유저 메시지 (동적 조합)

        Yields:
            생성된 텍스트 청크
        """
        ...

    @abstractmethod
    async def generate(
        self,
        system_prompt: str,
        user_message: str,
    ) -> dict:
        """
        한번에 전체 텍스트 생성 (non-streaming)

        Returns:
            {"text": str, "token_count": int}
        """
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        """모델 식별자"""
        ...
