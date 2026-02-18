# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**Prompt Optimizer** — An AI-powered service that generates high-quality prompts. Users select a category and options, provide a brief description, and receive a prompt-engineered output to use in ChatGPT/Claude/etc.

Current status: Backend complete (Phase 1–2), frontend not yet started (Phase 3+).

## Development Commands

### Start services (local dev — MariaDB + FastAPI via Docker Compose)
```bash
docker-compose up -d
```
> Local dev still uses MariaDB in Docker. Production uses TiDB Cloud Starter.

### Run database migrations
```bash
cd backend && alembic upgrade head
```
> For production (TiDB), set `DB_HOST`, `DB_PORT=4000`, `DB_USER=<prefix>.root` in `.env` before running.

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

# --- Local development (docker-compose MariaDB) ---
DB_HOST=db
DB_PORT=3306
DB_NAME=prompt_optimizer
DB_USER=appuser
DB_PASSWORD=apppassword
DB_ROOT_PASSWORD=rootpassword   # docker-compose MariaDB only

# --- Production (TiDB Cloud Starter) ---
# DB_HOST=gateway01.<region>.prod.aws.tidbcloud.com   # from TiDB console
# DB_PORT=4000                                         # NOT 3306
# DB_NAME=prompt_optimizer
# DB_USER=<prefix>.root                                # e.g. abc123.root
# DB_PASSWORD=<tidb-generated-password>

# CORS — add frontend dev server + production domain
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Future LLM providers
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
```

## Architecture

### Stack
- **Backend:** Python 3.11 + FastAPI (async)
- **Database (local):** MariaDB 11 via Docker Compose
- **Database (production):** TiDB Cloud Starter — MySQL 8.0 compatible, async via SQLAlchemy 2.0 + aiomysql, migrations via Alembic
- **LLM:** Google Gemini 2.0 Flash (`google-generativeai` SDK), abstracted behind `BaseLLMService` for future GPT-4o-mini / Claude Haiku support
- **Frontend (planned):** React + Vite + Tailwind CSS
- **Deployment:** Cloudflare Pages (frontend) + **Koyeb** free tier (backend Docker) + **TiDB Cloud Starter** (database)

### Deployment: Koyeb + TiDB Cloud Starter

**Koyeb (backend hosting):**
- Free Web Service: 0.1 vCPU / 512MB RAM / 1 instance per org
- Scale-to-zero after 1hr idle — mandatory, cannot be disabled on free tier
- Cold start: 1–5 sec on first request after sleep (Light Sleep is paid only)
- No persistent storage — all state must live in TiDB
- Credit card required to register (no charge within free limits)
- Deploy via GitHub integration (Dockerfile auto-build) or Docker registry

**TiDB Cloud Starter (database):**
- Free: 5 GiB row storage + 50M Request Units/month (no credit card required)
- MySQL 8.0 wire-protocol compatible — port **4000** (not 3306)
- **TLS required** — non-TLS connections are rejected
- Username format: `<prefix>.root` (cluster-specific prefix, shown in console)
- 30-min idle connection timeout → must set `pool_recycle=1800` + `pool_pre_ping=True`
- RU quota exhausted → cluster immediately blocks new connections until monthly reset
- aiomysql SSL must be passed via `connect_args={"ssl": ssl_ctx}`, not URL parameters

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
| `docker/init.sql` | MariaDB initialization SQL (local dev only) |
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

## TiDB Migration Checklist (before production deploy)

Before deploying to Koyeb + TiDB, the following code changes are required:

- [ ] `backend/app/config.py` — change `DB_PORT` default to `4000`, update `DATABASE_URL` property to not include `?charset=utf8mb4` in base URL (pass via connect_args instead)
- [ ] `backend/app/db/database.py` — add `ssl.SSLContext` config and pass via `connect_args={"ssl": ssl_ctx}`; add `pool_recycle=1800`, `pool_pre_ping=True`
- [ ] `backend/alembic/env.py` — update sync URL to include `?ssl_ca=/etc/ssl/certs/ca-certificates.crt&ssl_verify_cert=true` for TiDB
- [ ] `backend/Dockerfile` — verify base image includes system CA certs (`ca-certificates` package); Python official images (Debian-based) include `/etc/ssl/certs/ca-certificates.crt` by default
- [ ] `.env` — set `DB_HOST`, `DB_PORT=4000`, `DB_USER=<prefix>.root`, `DB_PASSWORD` from TiDB console
- [ ] Frontend — add loading state / spinner for cold start UX (Koyeb scale-to-zero causes 1–5s first-request delay)
