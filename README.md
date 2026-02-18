# 🚀 Prompt Optimizer

> 선택하고, 입력하면, 완벽한 프롬프트가 나온다.

AI를 쓰고 있지만 원하는 답을 못 얻는 사람들을 위해,
몇 가지 선택과 간단한 입력만으로 프롬프트 엔지니어링 수준의 고품질 프롬프트를 자동 생성해주는 웹서비스

## 기술 스택

| 영역 | 기술 |
|------|------|
| Backend | FastAPI (Python 3.11) |
| Database | MariaDB 11 |
| ORM | SQLAlchemy 2.0 + Alembic |
| Frontend | React + Tailwind CSS + Vite |
| LLM | Google Gemini Flash (기본) |
| 배포 | Cloudflare Pages (FE) + Railway/Fly.io (BE) |

## 로컬 개발 환경 실행

### 1. 환경 변수 설정

```bash
cp .env.example .env
# .env 파일에서 GEMINI_API_KEY를 설정하세요
```

### 2. Docker Compose 실행

```bash
docker-compose up -d
```

### 3. DB 마이그레이션

```bash
cd backend
alembic upgrade head
```

### 4. API 확인

- API 문서: http://localhost:8000/docs
- 헬스체크: http://localhost:8000/health

## 프로젝트 구조

```
prompt-optimizer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 앱
│   │   ├── config.py            # 환경 설정
│   │   ├── models/              # SQLAlchemy 모델
│   │   ├── schemas/             # Pydantic 스키마
│   │   ├── routers/             # API 라우터
│   │   ├── services/            # 비즈니스 로직
│   │   │   ├── llm/             # LLM 추상화 레이어
│   │   │   └── prompt_engine.py # 메타 프롬프트 엔진
│   │   └── db/                  # DB 연결
│   ├── alembic/                 # DB 마이그레이션
│   └── requirements.txt
├── frontend/                    # React (Phase 3)
├── docker-compose.yml
├── .env.example
└── .gitignore
```
