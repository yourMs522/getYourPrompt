# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Prompt Optimizer** — An AI-powered service that generates high-quality prompts. Users select a category and options, provide a brief description, and receive a prompt-engineered output to use in ChatGPT/Claude/etc.

Current status: Backend complete (Phase 1–2), frontend not yet started (Phase 3+).

## Development Commands

### Start services (MariaDB + FastAPI)
```bash
docker-compose up -d
```

### Run database migrations
```bash
cd backend && alembic upgrade head
```

### Create a new migration
```bash
cd backend && alembic revision --autogenerate -m "description"
```

### Run backend locally (without Docker)
```bash
cd backend && uvicorn app.main:app --reload
```

### API docs / health check
- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Environment Setup

Create a `.env` file at the project root. Required variables:

```
GEMINI_API_KEY=        # Required — primary LLM provider

# Database (defaults work with docker-compose)
DB_HOST=db
DB_PORT=3306
DB_NAME=prompt_optimizer
DB_USER=appuser
DB_PASSWORD=apppassword
DB_ROOT_PASSWORD=rootpassword

# CORS — add frontend dev server origin here
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Future LLM providers
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
```

## Architecture

### Stack
- **Backend:** Python 3.11 + FastAPI (async)
- **Database:** MariaDB 11, async via SQLAlchemy 2.0 + aiomysql, migrations via Alembic
- **LLM:** Google Gemini 2.0 Flash (`google-generativeai` SDK), abstracted behind `BaseLLMService` for future GPT-4o-mini / Claude Haiku support
- **Frontend (planned):** React + Vite + Tailwind CSS
- **Deployment plan:** Cloudflare Pages (frontend) + Railway/Fly.io (backend via Docker)

### Request Flow
```
POST /api/v1/generate
  → routers/prompt.py          # validates request, sets up SSE stream
  → services/prompt_engine.py  # builds system + user messages from category/options
  → services/llm/gemini.py     # streams response via Gemini 2.0 Flash
  → SSE chunks (event: chunk / done / error) back to client
```

### Key Files

| File | Purpose |
|------|---------|
| `backend/app/main.py` | FastAPI app, CORS setup, lifespan, health endpoint |
| `backend/app/config.py` | All config via `pydantic-settings`; singleton via `get_settings()` |
| `backend/app/routers/prompt.py` | `POST /api/v1/generate` (SSE), `GET /api/v1/templates` |
| `backend/app/services/prompt_engine.py` | Core logic: maps user options → structured LLM messages |
| `backend/app/services/llm/gemini.py` | Gemini 2.0 Flash streaming (wraps sync SDK in `asyncio.to_thread`) |
| `backend/app/services/llm/base.py` | `BaseLLMService` ABC for multi-model support |
| `backend/app/schemas/prompt.py` | All Pydantic schemas + enums (Category, Tone, OutputFormat, etc.) |
| `backend/app/models/session.py` | `PromptSession` DB model (logs each generation) |
| `backend/app/models/template.py` | `PromptTemplate` DB model (category/option definitions) |
| `backend/alembic/env.py` | Alembic runtime config — reads DB URL from Settings |
| `docker/init.sql` | MariaDB initialization SQL |
| `docs/` | PRD, roadmap, and meta-prompt design specs |

### Supported Categories & Options

Categories (defined in `schemas/prompt.py`): `writing`, `learning`, `coding`, `business_doc`

Common options per request: `tone`, `output_format`, `detail_level`, `language` (ko/en)

Category-specific enums exist for each category (e.g., `WritingType`, `CodingTaskType`, `DocType`).

### SSE Response Format

The `/api/v1/generate` endpoint streams Server-Sent Events:
- `event: chunk` — `{"content": "<text chunk>"}`
- `event: done` — `{"model_used": "gemini-2.0-flash", "total_length": <int>}`
- `event: error` — `{"message": "<error>"}`

## Known TODOs / Incomplete Work

- DB session saving in `routers/prompt.py` is stubbed — sessions are not persisted yet
- No rate limiting is enforced despite `RATE_LIMIT_PER_MINUTE` config existing
- No tests exist for backend or frontend
- No `.gitignore` or `.env.example` is committed
- Frontend (React + Vite) does not exist yet — `GET /api/v1/templates` provides the option schema the frontend should use to build its wizard UI
