"""
애플리케이션 환경 설정
pydantic-settings를 사용하여 .env 파일에서 자동 로드
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """환경 변수 기반 설정"""

    # --- App ---
    APP_NAME: str = "Prompt Optimizer"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    # --- Database ---
    DB_HOST: str = "db"
    DB_PORT: int = 3306
    DB_NAME: str = "prompt_optimizer"
    DB_USER: str = "appuser"
    DB_PASSWORD: str = "apppassword"

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # --- LLM API Keys ---
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    # --- Rate Limiting ---
    RATE_LIMIT_PER_MINUTE: int = 10

    @property
    def DATABASE_URL(self) -> str:
        """SQLAlchemy 비동기 DB URL"""
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            "?charset=utf8mb4"
        )

    @property
    def DATABASE_URL_SYNC(self) -> str:
        """Alembic용 동기 DB URL"""
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            "?charset=utf8mb4"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        """CORS origins를 리스트로 변환"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """설정 싱글톤 (캐싱)"""
    return Settings()
