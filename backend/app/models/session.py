"""
prompt_sessions 테이블 — 프롬프트 생성 로그 (분석/개선용)
"""

from datetime import datetime
from sqlalchemy import Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class PromptSession(Base):
    __tablename__ = "prompt_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    selected_options: Mapped[dict] = mapped_column(JSON, nullable=False)
    user_input: Mapped[str] = mapped_column(Text, nullable=False)
    generated_prompt: Mapped[str] = mapped_column(Text, nullable=True)
    llm_model: Mapped[str] = mapped_column(String(50), nullable=False, default="gemini-flash")
    token_count: Mapped[int] = mapped_column(Integer, nullable=True)
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="ko")
    ip_hash: Mapped[str] = mapped_column(String(64), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )

    def __repr__(self) -> str:
        return f"<PromptSession(id={self.id}, category='{self.category}')>"
