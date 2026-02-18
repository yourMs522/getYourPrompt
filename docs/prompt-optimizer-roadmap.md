# 🚀 AI 프롬프트 최적화 웹서비스 — 체크리스트 & 로드맵 (v2)

> **프로젝트 목표:** 일반 사용자가 몇 가지 선택과 간단한 입력만으로 프롬프트 엔지니어링 수준의 고품질 프롬프트를 자동 생성할 수 있는 웹서비스
>
> **프로젝트 규모:** 개인 사이드 프로젝트

---

## 📌 확정 기술 스택

| 영역 | 확정 | 선택 이유 |
|------|------|-----------|
| **Backend** | **FastAPI** | 비동기(async) 기본 지원, SSE 스트리밍, 자동 API 문서 |
| **DB** | **TiDB Cloud Starter** | MySQL 호환, 프리티어 5GiB+50M RU/월, 신용카드 불필요 |
| **ORM** | **SQLAlchemy 2.0 + Alembic** | TiDB MySQL 호환, async 지원 |
| **Frontend** | **React + Tailwind CSS** | AI가 코드 생성, 완성도 높은 UI (직접 코딩 최소화) |
| **LLM (기본)** | **Google Gemini Flash** | 최저 비용 ($0.075/1M 토큰), 무료 쿼터 제공 |
| **LLM (확장)** | **GPT-4o-mini / Claude Haiku** | 멀티 모델 지원으로 사용자 선택 가능 |
| **배포 (Frontend)** | **Cloudflare Pages** | 무료, 글로벌 CDN, GitHub 연동 자동 빌드 |
| **배포 (Backend)** | **Koyeb** | 무료 Web Service 1개, Docker 배포, GitHub 연동 |

### 배포 아키텍처

```
[사용자 브라우저]
       │
       ▼
[Cloudflare Pages]  ← React 정적 빌드 배포
  (프론트엔드)         Cloudflare DNS + CDN + HTTPS 자동
       │
       │  API 호출 (HTTPS)
       ▼
[Koyeb]             ← FastAPI Docker 컨테이너
  (백엔드)            0.1 vCPU / 512MB RAM
  Free Web Service    1시간 무활동 시 scale-to-zero
       │
       │  TLS 필수 (포트 4000)
       ▼
[TiDB Cloud Starter] ← MySQL 호환 서버리스 DB
  (데이터베이스)        5GiB 스토리지, 50M RU/월 무료
```

---

## ⚠️ Koyeb + TiDB 프리티어 핵심 주의사항

### Koyeb 무료 플랜 제약

| 항목 | 내용 |
|------|------|
| **스펙** | 0.1 vCPU / 512MB RAM / ephemeral 2GB SSD |
| **인스턴스 수** | 조직당 Web Service 1개만 무료 |
| **Scale-to-zero** | 1시간 무활동 시 자동으로 종료됨 (비활성화 불가) |
| **Cold start** | 종료 후 첫 요청 시 1~5초 지연 (Light Sleep은 유료) |
| **영구 스토리지** | 없음 — 재배포 시 로컬 파일 전부 소멸 (외부 DB 필수) |
| **신용카드** | 등록 필수 (초과 사용 시 과금, 무료 범위 내 사용 시 청구 없음) |
| **배포 방식** | GitHub 연동 자동 빌드 또는 Docker 레지스트리 직접 지정 |
| **지원 리전** | Frankfurt(fra) 또는 Washington D.C.(was) 중 택1 |

> **Cold start 실전 대응:** 무료 플랜에서는 scale-to-zero를 막을 수 없다. 첫 요청 지연(1~5초)은 사이드 프로젝트 수준에서 허용 가능. 단, 프론트엔드에서 로딩 스피너를 보여주는 UX 처리를 반드시 추가할 것.

### TiDB Cloud Starter 제약

| 항목 | 내용 |
|------|------|
| **스토리지** | Row 5GiB + Columnar 5GiB |
| **RU (Request Units)** | 월 50M RU 무료 (2 읽기 배치 = 1 RU, 2 쓰기 = 1 RU) |
| **포트** | **4000** (MySQL 기본 3306 아님 — 반드시 변경) |
| **TLS** | 필수 (TLS 1.2/1.3만 허용, 비TLS 연결 거부) |
| **접속 유저명** | `<prefix>.root` 형식 (예: `abc123.root`) |
| **신용카드** | 첫 클러스터는 불필요 (5개까지 무료) |
| **연결 idle timeout** | 30분 이상 유휴 연결 강제 종료 → `pool_recycle=1800` 필수 |
| **RU 소진 시** | 즉시 연결 차단 (월 리셋까지 사용 불가), 무료 클러스터는 pay-as-you-go 없음 |
| **쿼터 초과 방지** | 세션 저장 로직에서 불필요한 DB 쓰기 최소화 |

### TiDB 연결 설정 변경 필수 사항

`backend/app/config.py`의 `DATABASE_URL`을 다음과 같이 수정해야 함:

```python
# 기존 (MariaDB 로컬)
f"mysql+aiomysql://{user}:{password}@{host}:3306/{db}?charset=utf8mb4"

# 변경 후 (TiDB Cloud — SSL 필수, 포트 4000)
# connect_args로 SSL 컨텍스트를 별도 전달 (URL 파라미터로는 aiomysql SSL 동작 불안정)
```

**`backend/app/db/database.py`에 SSL 설정 추가 예시:**
```python
import ssl

ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_REQUIRED
ssl_ctx.load_verify_locations(cafile="/etc/ssl/certs/ca-certificates.crt")

engine = create_async_engine(
    settings.DATABASE_URL,          # host:4000으로 변경 필요
    connect_args={"ssl": ssl_ctx},
    pool_recycle=1800,              # TiDB 30분 idle 종료 대응
    pool_pre_ping=True,             # 죽은 연결 미리 감지
    pool_size=5,
    max_overflow=10,
)
```

**Alembic 동기 URL도 SSL 파라미터 추가:**
```
mysql+pymysql://prefix.root:password@host:4000/db?ssl_ca=/etc/ssl/certs/ca-certificates.crt&ssl_verify_cert=true
```

### 환경 변수 변경 내용

`.env` 및 Koyeb 환경 변수에 다음 항목 추가/수정:

```bash
# 기존 MariaDB → TiDB로 교체
DB_HOST=gateway01.<region>.prod.aws.tidbcloud.com   # TiDB 콘솔에서 확인
DB_PORT=4000                                         # 반드시 4000
DB_NAME=prompt_optimizer
DB_USER=<prefix>.root                                # TiDB 콘솔에서 확인
DB_PASSWORD=<TiDB 생성 비밀번호>
```

---

## 1. 기술 스택 체크리스트

### 🐍 Backend — FastAPI

| 항목 | 필요 수준 | 상태 | 비고 |
|------|-----------|------|------|
| FastAPI 기본 (라우터, 미들웨어) | 중급 | ☐ | 공식 문서 튜토리얼로 학습 |
| Pydantic v2 데이터 모델링 | 기초 | ☐ | 요청/응답 검증, FastAPI 기본 통합 |
| 비동기 처리 (async/await) | 중급 | ☐ | LLM API 호출 시 필수 |
| StreamingResponse (SSE) | 중급 | ☐ | 프롬프트 생성 실시간 표시 |
| SQLAlchemy 2.0 + AsyncSession | 중급 | ☐ | MariaDB 비동기 연동 |
| Alembic (DB 마이그레이션) | 기초 | ☐ | 스키마 변경 이력 관리 |
| python-dotenv 환경 변수 | 기초 | ☐ | API 키, DB 접속 정보 보안 관리 |
| CORS 설정 | 기초 | ☐ | React(Cloudflare) ↔ FastAPI 크로스 도메인 |
| httpx (비동기 HTTP 클라이언트) | 기초 | ☐ | LLM API 호출용 |

### 🗄️ Database — TiDB Cloud Starter

| 항목 | 필요 수준 | 상태 | 비고 |
|------|-----------|------|------|
| TiDB Cloud 클러스터 생성 | 기초 | ☐ | 신용카드 없이 무료 가입 가능 |
| 연결 정보 확인 (host/port/user) | 기초 | ☐ | TiDB 콘솔 Connect 탭에서 확인 |
| TLS SSL 컨텍스트 설정 | 중급 | ☐ | aiomysql connect_args로 전달 |
| 포트 4000으로 변경 | 기초 | ☐ | MySQL 기본 3306과 다름 |
| pool_recycle=1800 설정 | 기초 | ☐ | TiDB 30분 idle 연결 강제 종료 대응 |
| pool_pre_ping=True 설정 | 기초 | ☐ | 죽은 커넥션 미리 탐지 |
| Alembic 마이그레이션 TiDB 적용 | 중급 | ☐ | pymysql+SSL URL로 적용 |
| 테이블 설계 (sessions, templates) | 중급 | ☐ | ERD 참고, MySQL 8.0 호환 문법 |
| JSON 컬럼 활용 | 기초 | ☐ | TiDB MySQL 8.0 호환, JSON 타입 지원 |
| 문자셋 utf8mb4 설정 | 기초 | ☐ | 한국어/이모지 완벽 지원 |

### 🎨 Frontend — React + Tailwind CSS

| 항목 | 필요 수준 | 상태 | 비고 |
|------|-----------|------|------|
| React 기초 (컴포넌트, state, props) | 기초 | ☐ | AI가 대부분 코드 생성 |
| Tailwind CSS 유틸리티 클래스 | 기초 | ☐ | AI가 스타일링 처리 |
| Vite (빌드 도구) | 기초 | ☐ | CRA 대신 Vite 사용 (빠른 빌드) |
| fetch API + SSE 처리 | 중급 | ☐ | EventSource로 스트리밍 수신 |
| React Router | 기초 | ☐ | 페이지 라우팅 |
| 반응형 디자인 | 기초 | ☐ | Tailwind 반응형 유틸리티 활용 |
| Cloudflare Pages 배포 설정 | 기초 | ☐ | GitHub 연동 → 자동 빌드/배포 |

### 🤖 AI / LLM — Gemini Flash (기본) + 멀티 모델

| 항목 | 필요 수준 | 상태 | 비고 |
|------|-----------|------|------|
| Google Gemini API 사용법 | 중급 | ☐ | `google-generativeai` 패키지 |
| OpenAI API 사용법 (확장) | 중급 | ☐ | `openai` 패키지 |
| Anthropic API 사용법 (확장) | 중급 | ☐ | `anthropic` 패키지 |
| 프롬프트 엔지니어링 원칙 숙지 | 고급 | ☐ | **서비스의 핵심 경쟁력** |
| 메타 프롬프트 설계 | 고급 | ☐ | 사용자 입력 → 최적 프롬프트 변환 |
| 도메인별 프롬프트 템플릿 | 고급 | ☐ | 코딩/글쓰기/분석/번역/이미지 등 |
| 토큰 관리 및 비용 최적화 | 중급 | ☐ | Gemini Flash 기본, 필요 시 상위 모델 |
| LLM 추상화 레이어 설계 | 중급 | ☐ | 모델 교체가 쉬운 인터페이스 |
| 스트리밍 응답 처리 | 중급 | ☐ | 각 LLM API 스트림 방식 통일 |

### 🛠️ DevOps / 배포 — Cloudflare + Koyeb + TiDB

| 항목 | 필요 수준 | 상태 | 비고 |
|------|-----------|------|------|
| Docker & Docker Compose | 기초 | ☐ | 로컬 개발 (FastAPI + 로컬 MariaDB) |
| Git & GitHub | 기초 | ☐ | 버전 관리 + 자동 배포 트리거 |
| Cloudflare Pages 설정 | 기초 | ☐ | GitHub 연동, 자동 빌드/배포 |
| Cloudflare DNS 설정 | 기초 | ☐ | 커스텀 도메인 연결 |
| Koyeb 가입 + 신용카드 등록 | 기초 | ☐ | 등록 필수 (무료 범위 내 청구 없음) |
| Koyeb Web Service 배포 | 기초 | ☐ | GitHub 연동 → Dockerfile 빌드 자동화 |
| Koyeb 환경 변수 설정 | 기초 | ☐ | TiDB 접속 정보, Gemini API 키 등 |
| TiDB Cloud 가입 + 클러스터 생성 | 기초 | ☐ | 신용카드 불필요, 무료 클러스터 |
| TiDB 연결 코드 수정 | 중급 | ☐ | 포트 4000 + SSL + pool 설정 |
| Alembic을 TiDB에 적용 | 중급 | ☐ | pymysql+SSL URL로 마이그레이션 실행 |
| 환경 변수 관리 (프로덕션) | 기초 | ☐ | 로컬(.env) vs Koyeb(대시보드) 분리 |
| GitHub Actions (CI/CD) | 선택 | ☐ | 자동 테스트 + 배포 파이프라인 |

---

## 2. 핵심 DB 설계 (초안)

```
┌──────────────┐     ┌──────────────────┐     ┌─────────────────┐
│    users      │     │  prompt_sessions  │     │ prompt_templates│
├──────────────┤     ├──────────────────┤     ├─────────────────┤
│ id (PK)      │◄────│ user_id (FK)     │     │ id (PK)         │
│ email        │     │ id (PK)          │     │ category        │
│ nickname     │     │ template_id (FK) │────►│ name            │
│ created_at   │     │ user_input       │     │ system_prompt   │
│ api_key_enc  │     │ selected_options │     │ structure       │
└──────────────┘     │ (JSON)           │     │ variables (JSON)│
                     │ generated_prompt │     │ examples (JSON) │
                     │ llm_model_used   │     └─────────────────┘
                     │ token_count      │
                     │ quality_score    │
                     │ created_at       │
                     └──────────────────┘
```

---

## 3. 서비스 핵심 흐름

```
사용자 접속 (React on Cloudflare Pages)
    │
    ▼
① 목적 선택 ─────────────────────────────────────┐
   (코딩 / 글쓰기 / 분석 / 번역 / 이미지 / 기타)  │
    │                                              │
    ▼                                              │
② 세부 옵션 선택                                   │ 이 모든 입력을
   - 원하는 출력 형식                               │ "메타 프롬프트"로
   - 톤 & 스타일                                   │ 조합하여 LLM에
   - 상세도 (간단/보통/상세)                         │ 전달
   - 타겟 LLM (GPT/Claude/Gemini 등)              │
    │                                              │
    ▼                                              │
③ 핵심 요청사항 작성 (자유 텍스트)                   │
    │                                              │
    ▼                                              │
④ FastAPI 백엔드:                                  │
   메타 프롬프트 + 사용자 입력 → Gemini Flash API ◄─┘
   (SSE 스트리밍으로 실시간 전송)
    │
    ▼
⑤ React에서 최적화된 프롬프트 출력
   - 스트리밍 타이핑 효과
   - 프롬프트 미리보기
   - 원클릭 복사
   - 수정 & 재생성
   - MariaDB에 히스토리 저장
```

---

## 4. 개발 로드맵

### Phase 1: 기반 구축 (1~2주)

**목표:** 프로젝트 뼈대 세우기

- [ ] 프로젝트 디렉토리 구조 생성
- [ ] `docker-compose.yml` 작성 (FastAPI + MariaDB)
- [ ] FastAPI 보일러플레이트 (main.py, config, CORS)
- [ ] SQLAlchemy 2.0 모델 정의 + Alembic 초기 마이그레이션
- [ ] `.env` 기반 설정 관리 (Gemini API 키, DB 접속 정보)
- [ ] 기본 API 엔드포인트 테스트 (`/health`, `/api/v1/...`)
- [ ] React + Vite + Tailwind 프로젝트 초기화

```
prompt-optimizer/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 앱 + CORS
│   │   ├── config.py            # 환경 설정 (pydantic-settings)
│   │   ├── models/              # SQLAlchemy 모델
│   │   │   ├── user.py
│   │   │   ├── session.py
│   │   │   └── template.py
│   │   ├── schemas/             # Pydantic 요청/응답 스키마
│   │   ├── routers/             # API 라우터
│   │   │   ├── prompt.py        # 프롬프트 생성 엔드포인트
│   │   │   └── template.py      # 템플릿 관리
│   │   ├── services/            # 비즈니스 로직
│   │   │   ├── llm/
│   │   │   │   ├── base.py      # LLM 추상 인터페이스
│   │   │   │   ├── gemini.py    # Gemini Flash (기본)
│   │   │   │   ├── openai.py    # GPT (확장)
│   │   │   │   └── anthropic.py # Claude (확장)
│   │   │   └── prompt_engine.py # 메타 프롬프트 조합 엔진
│   │   └── db/                  # DB 연결, 세션 관리
│   ├── alembic/                 # DB 마이그레이션
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                    # React + Vite + Tailwind
│   ├── src/
│   │   ├── components/          # UI 컴포넌트
│   │   ├── pages/               # 페이지
│   │   ├── services/            # API 호출 함수
│   │   └── App.jsx
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml           # FastAPI + MariaDB
├── .env
└── .gitignore
```

### Phase 2: 핵심 엔진 개발 (2~3주)

**목표:** 프롬프트 최적화 엔진 완성 — ⭐ 프로젝트의 핵심 단계

- [ ] 프롬프트 엔지니어링 원칙 정리 문서화
- [ ] **메타 프롬프트 설계** ← 서비스 품질을 결정하는 가장 중요한 작업
- [ ] 도메인별 프롬프트 템플릿 5개 이상 (코딩/글쓰기/분석/번역/이미지)
- [ ] LLM 추상화 레이어 구현 (모델 교체 용이한 인터페이스)
- [ ] Gemini Flash API 연동 (기본 모델)
- [ ] 사용자 입력 + 옵션 → 메타 프롬프트 조합 로직
- [ ] `/api/v1/generate` 프롬프트 생성 엔드포인트
- [ ] SSE 스트리밍 응답 구현
- [ ] 에러 핸들링 + 재시도 로직
- [ ] MariaDB에 세션/결과 저장

### Phase 3: 프론트엔드 개발 (2~3주)

**목표:** React UI 완성 (AI 코드 생성 적극 활용)

- [ ] 메인 페이지 — 목적 선택 카드 UI
- [ ] 옵션 선택 — 스텝 위저드 / 사이드 패널
- [ ] 프롬프트 입력 — 텍스트 에리어 + 가이드 문구
- [ ] 결과 표시 — 생성된 프롬프트 + 원클릭 복사
- [ ] SSE 수신 + 타이핑 애니메이션
- [ ] 반응형 디자인 (Tailwind breakpoints)
- [ ] 다크모드 (선택)
- [ ] Cloudflare Pages 테스트 배포

### Phase 4: 고도화 & 부가 기능 (2~4주)

**목표:** 사용자 경험 강화 + 차별화

- [ ] OAuth 2.0 사용자 인증 (Google 로그인)
- [ ] 프롬프트 히스토리 저장/관리
- [ ] **"프롬프트 개선" 기능** — 기존 프롬프트 붙여넣기 → 분석 → 개선
- [ ] 멀티 모델 지원 UI (GPT / Claude / Gemini 선택)
- [ ] GPT-4o-mini, Claude Haiku API 연동 추가
- [ ] 프롬프트 품질 점수 (선택)
- [ ] 프롬프트 공유 / 커뮤니티
- [ ] 다국어 (한국어/영어)
- [ ] 사용량 제한 (일일 횟수 등)

### Phase 5: 배포 & 운영 (1~2주)

**목표:** 서비스 런칭

- [ ] TiDB Cloud Starter 클러스터 생성 (무료, 신용카드 불필요)
- [ ] TiDB 연결 코드 수정 (포트 4000, SSL, pool_recycle=1800)
- [ ] Alembic 마이그레이션 TiDB에 적용
- [ ] Koyeb 가입 + 신용카드 등록 (무료 범위 내 청구 없음)
- [ ] Koyeb Web Service 생성 → GitHub 연동 → Dockerfile 빌드
- [ ] Koyeb 환경 변수 설정 (TiDB 접속 정보, API 키 등)
- [ ] Frontend → Cloudflare Pages 프로덕션 배포 (GitHub 자동 빌드)
- [ ] Cloudflare DNS → 커스텀 도메인 연결
- [ ] CORS 설정 업데이트 (Cloudflare Pages 도메인 추가)
- [ ] Cold start UX 처리 (프론트 로딩 스피너)
- [ ] 환경 변수 프로덕션 분리 (로컬 .env vs Koyeb 대시보드)
- [ ] 모니터링 (Koyeb 로그, 에러 추적)
- [ ] Cloudflare Web Analytics 연동
- [ ] 랜딩 페이지 + 서비스 소개

---

## 5. 빠른 시작 우선순위

**🔴 지금 바로 (이번 주):**
1. FastAPI + MariaDB docker-compose 프로젝트 세팅
2. Gemini Flash API 키 발급 + Python 연동 테스트
3. 메타 프롬프트 초안 설계

**🟡 그 다음 (2~3주 차):**
4. 프롬프트 생성 API 완성 (SSE 스트리밍)
5. React + Tailwind UI 구현 (AI 코드 생성 활용)
6. Cloudflare Pages 테스트 배포

**🟢 나중에 (4주 차~):**
7. 사용자 인증, 히스토리, 멀티 모델, 커뮤니티

---

## 6. 예상 비용

| 항목 | 월 예상 비용 | 비고 |
|------|-------------|------|
| Gemini Flash API | $0~5 | 무료 쿼터로 개발 가능 |
| GPT-4o-mini (확장) | $0~10 | 사용자 선택 시에만 과금 |
| Claude Haiku (확장) | $0~10 | 사용자 선택 시에만 과금 |
| Cloudflare Pages | **$0** | 무료 플랜 충분 |
| Koyeb (Backend) | **$0** | 무료 Web Service 1개 (신용카드 등록 필요) |
| TiDB Cloud Starter | **$0** | 5GiB + 50M RU/월 무료 (신용카드 불필요) |
| 도메인 | ~$12/년 | Cloudflare Registrar 최저가 |
| **합계** | **$0~15/월** | 초기 거의 무료로 시작 가능 |

> **주의:** Koyeb은 신용카드 등록 필수이나 무료 범위 내에서 사용 시 실제 청구 없음. TiDB는 월 RU 50M 초과 시 즉시 연결 차단 (무료 클러스터는 추가 과금 없이 차단만 됨).

---

> 💡 **다음 단계:** Phase 1부터 시작합니다. 프로젝트 구조 생성, docker-compose 작성, FastAPI 보일러플레이트, 또는 메타 프롬프트 설계 중 원하는 것부터 바로 함께 진행할 수 있습니다.
