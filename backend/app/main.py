"""
Prompt Optimizer — FastAPI 메인 애플리케이션
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers.prompt import router as prompt_router

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


# ===========================================
# Lifespan (startup / shutdown)
# ===========================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 시 실행"""
    logger.info(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} 시작")
    logger.info(f"   환경: {settings.ENVIRONMENT}")
    logger.info(f"   CORS: {settings.cors_origins_list}")
    logger.info(f"   Gemini API Key: {'설정됨' if settings.GEMINI_API_KEY else '❌ 미설정'}")
    yield
    logger.info(f"👋 {settings.APP_NAME} 종료")


# ===========================================
# FastAPI 앱 생성
# ===========================================

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI 프롬프트 최적화 웹서비스 API",
    lifespan=lifespan,
)

# CORS 미들웨어
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(prompt_router)


# ===========================================
# 기본 엔드포인트
# ===========================================

@app.get("/health")
async def health_check():
    """헬스체크"""
    return {
        "status": "ok",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/")
async def root():
    """루트 — API 안내"""
    return {
        "message": f"{settings.APP_NAME} API",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "health": "/health",
    }
