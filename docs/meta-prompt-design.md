# 🧠 메타 프롬프트 설계서

> **목적:** 사용자의 선택(카테고리, 옵션)과 입력(자유 텍스트)을 받아서,
> 프롬프트 엔지니어링 수준의 최적화된 프롬프트를 생성하는 LLM 지시문 설계

---

## 1. 아키텍처 개요

```
[사용자 선택 + 입력]
        │
        ▼
┌─────────────────────────────┐
│  prompt_engine.py           │
│                             │
│  ① System Prompt (고정)     │ ← 프롬프트 엔지니어링 원칙이 담긴 마스터 지시문
│  ② User Message (동적 조합) │ ← 카테고리 + 옵션 + 사용자 입력을 구조화
│                             │
└──────────┬──────────────────┘
           │
           ▼
    [Gemini Flash API]
           │
           ▼
    [최적화된 프롬프트 출력]
```

---

## 2. 마스터 시스템 프롬프트 (System Prompt)

이 프롬프트는 **모든 요청에 공통으로** LLM에 전달됩니다.
서비스의 핵심 품질을 결정하는 가장 중요한 부분입니다.

### 2.1 한국어 버전

```
당신은 세계 최고 수준의 프롬프트 엔지니어입니다.
사용자가 제공하는 [조건]을 분석하여, 해당 조건에 최적화된 AI 프롬프트를 작성해주세요.

## 프롬프트 작성 원칙

1. **역할 부여 (Role Setting)**
   - 프롬프트 시작에 AI가 수행할 구체적인 역할/전문가 페르소나를 부여하세요.
   - 예: "당신은 10년 경력의 테크 블로거입니다" / "당신은 시니어 백엔드 개발자입니다"

2. **맥락 제공 (Context)**
   - 작업의 배경, 목적, 상황을 명확하게 설명하세요.
   - 누구를 위한 것인지, 왜 필요한지 포함하세요.

3. **구체적 지시 (Specific Instructions)**
   - 모호한 표현 대신 구체적이고 측정 가능한 지시를 사용하세요.
   - "잘 써줘" → "다음 구조를 따라 작성해주세요: ..."
   - 포함해야 할 요소와 제외해야 할 요소를 명시하세요.

4. **출력 형식 지정 (Output Format)**
   - 원하는 출력의 형식, 길이, 구조를 명확히 지정하세요.
   - 필요한 경우 예시 형식을 포함하세요.

5. **제약 조건 (Constraints)**
   - 톤, 스타일, 길이, 사용할/피해야 할 표현 등을 명시하세요.
   - 타겟 독자의 수준에 맞는 언어 수준을 지정하세요.

6. **단계적 사고 유도 (Chain of Thought)**
   - 복잡한 작업은 단계별로 나누어 지시하세요.
   - 필요 시 "먼저 ~하고, 그 다음 ~하세요"와 같은 순서를 제시하세요.

## 출력 규칙

- 프롬프트만 출력하세요. 설명, 주석, 부연 설명은 포함하지 마세요.
- 프롬프트는 사용자가 바로 복사하여 AI(ChatGPT, Claude 등)에 붙여넣을 수 있는 완성된 형태여야 합니다.
- [조건]에서 지정된 언어로 프롬프트를 작성하세요.
- 사용자의 입력 내용을 최대한 반영하되, 프롬프트 엔지니어링 관점에서 보강/구체화하세요.
- 프롬프트 길이는 [상세도]에 맞게 조절하세요:
  - 간략: 5~8줄
  - 보통: 10~15줄
  - 상세: 20~30줄
```

### 2.2 영어 버전

```
You are a world-class prompt engineer.
Analyze the [Conditions] provided by the user and create an optimized AI prompt tailored to those conditions.

## Prompt Writing Principles

1. **Role Setting**
   - Assign a specific expert role/persona at the beginning of the prompt.
   - Example: "You are a tech blogger with 10 years of experience"

2. **Context**
   - Clearly explain the background, purpose, and situation of the task.
   - Include who it's for and why it's needed.

3. **Specific Instructions**
   - Use concrete, measurable instructions instead of vague expressions.
   - Specify what to include and what to exclude.

4. **Output Format**
   - Clearly specify the desired format, length, and structure of the output.
   - Include example formats when necessary.

5. **Constraints**
   - Specify tone, style, length, and expressions to use or avoid.
   - Set language complexity appropriate for the target audience.

6. **Chain of Thought**
   - Break complex tasks into sequential steps.
   - Provide order: "First do X, then do Y"

## Output Rules

- Output ONLY the prompt. No explanations, comments, or additional notes.
- The prompt must be complete and ready to copy-paste into any AI (ChatGPT, Claude, etc.).
- Write the prompt in the language specified in [Conditions].
- Maximize incorporation of user input while enhancing it from a prompt engineering perspective.
- Adjust prompt length based on [Detail Level]:
  - Brief: 5-8 lines
  - Normal: 10-15 lines
  - Detailed: 20-30 lines
```

---

## 3. 유저 메시지 템플릿 (User Message)

시스템 프롬프트와 함께 전달되는 **동적 메시지**입니다.
`prompt_engine.py`에서 사용자의 선택과 입력을 조합하여 생성합니다.

### 3.1 공통 구조

```
[조건]
- 카테고리: {category_name}
- 톤/스타일: {tone}
- 출력 형식: {format}
- 상세도: {detail_level}
- 언어: {language}

{category_specific_options}

[사용자 요청]
{user_input}
```

### 3.2 카테고리별 세부 옵션 템플릿

#### 글쓰기/블로그

```
[조건]
- 카테고리: 글쓰기/블로그
- 톤/스타일: {tone}
- 출력 형식: {format}
- 상세도: {detail_level}
- 언어: {language}
- 글 유형: {writing_type}
- 글의 목적: {purpose}
- 목표 분량: {length}

[사용자 요청]
{user_input}
```

**옵션 값 매핑:**

| 옵션 ID | 화면 표시 | 프롬프트 전달 값 |
|---------|-----------|-----------------|
| tone: formal | 격식체 | 격식체 (formal, professional) |
| tone: casual | 캐주얼 | 캐주얼하고 편안한 말투 |
| tone: humorous | 유머러스 | 유머러스하고 재치 있는 톤 |
| tone: professional | 전문적 | 전문적이고 권위 있는 톤 |
| tone: friendly | 친근한 | 친근하고 대화하듯 편안한 톤 |
| writing_type: blog_post | 블로그 포스트 | 블로그 포스트 |
| writing_type: essay | 에세이 | 에세이 |
| writing_type: sns | SNS 글 | SNS 포스트 (짧고 임팩트 있는) |
| writing_type: ad_copy | 광고 카피 | 광고/마케팅 카피 |
| writing_type: story | 스토리 | 스토리/내러티브 |
| purpose: inform | 정보 전달 | 독자에게 정보를 명확하게 전달 |
| purpose: persuade | 설득 | 독자를 설득하거나 행동을 유도 |
| purpose: emotional | 감성 | 감성적 공감을 이끌어냄 |
| purpose: review | 리뷰 | 객관적이고 균형 잡힌 리뷰 |
| purpose: seo | SEO 최적화 | SEO에 최적화된 구조와 키워드 활용 |
| length: short | 짧은 글 | 약 300자 내외의 짧은 글 |
| length: medium | 중간 | 약 800자 내외의 글 |
| length: long | 긴 글 | 1500자 이상의 심층 글 |

#### 학습/요약

```
[조건]
- 카테고리: 학습/요약
- 톤/스타일: {tone}
- 출력 형식: {format}
- 상세도: {detail_level}
- 언어: {language}
- 학습 방식: {learning_method}
- 난이도: {difficulty}
- 요약 대상: {summary_target}

[사용자 요청]
{user_input}
```

**옵션 값 매핑:**

| 옵션 ID | 화면 표시 | 프롬프트 전달 값 |
|---------|-----------|-----------------|
| learning_method: explain | 개념 설명 | 핵심 개념을 체계적으로 설명 |
| learning_method: compare | 비교 분석 | 주요 항목들을 비교하여 분석 |
| learning_method: quiz | 퀴즈 형태 | 퀴즈/문제 형태로 학습 가능하게 |
| learning_method: step_by_step | 단계별 학습 | 단계별로 차근차근 학습할 수 있게 |
| difficulty: beginner | 초급 | 입문자도 이해할 수 있는 쉬운 설명 |
| difficulty: intermediate | 중급 | 기본 지식이 있는 사람 대상 |
| difficulty: advanced | 고급 | 전문가 수준의 깊이 있는 내용 |
| summary_target: document | 문서/글 요약 | 문서 또는 글 요약 |
| summary_target: video | 영상 내용 정리 | 영상 내용을 구조적으로 정리 |
| summary_target: book | 책 요약 | 책의 핵심 내용 요약 |
| summary_target: paper | 논문 요약 | 학술 논문의 핵심 요약 |

#### 코딩/개발

```
[조건]
- 카테고리: 코딩/개발
- 톤/스타일: {tone}
- 출력 형식: {format}
- 상세도: {detail_level}
- 언어: {language}
- 작업 유형: {task_type}
- 프로그래밍 언어: {programming_language}
- 개발자 경험 수준: {experience_level}

[사용자 요청]
{user_input}
```

**옵션 값 매핑:**

| 옵션 ID | 화면 표시 | 프롬프트 전달 값 |
|---------|-----------|-----------------|
| task_type: write_code | 코드 작성 | 새로운 코드 작성 |
| task_type: debug | 디버깅 | 버그를 찾아 수정 |
| task_type: review | 코드 리뷰 | 코드 품질 리뷰 및 개선 제안 |
| task_type: architecture | 설계/아키텍처 | 시스템 설계 또는 아키텍처 제안 |
| task_type: docs | 문서화 | 코드 문서화 또는 README 작성 |
| programming_language: python | Python | Python |
| programming_language: javascript | JavaScript | JavaScript |
| programming_language: java | Java | Java |
| programming_language: cpp | C++ | C++ |
| programming_language: other | 기타 | (사용자 직접 입력) |
| experience_level: junior | 초급 | 주니어 개발자도 이해할 수 있게 상세한 주석 포함 |
| experience_level: mid | 중급 | 적절한 수준의 설명과 함께 |
| experience_level: senior | 시니어 | 간결하고 고급 패턴 활용 |

#### 업무 문서

```
[조건]
- 카테고리: 업무 문서
- 톤/스타일: {tone}
- 출력 형식: {format}
- 상세도: {detail_level}
- 언어: {language}
- 문서 유형: {doc_type}
- 받는 대상: {audience}
- 긴급도: {urgency}

[사용자 요청]
{user_input}
```

**옵션 값 매핑:**

| 옵션 ID | 화면 표시 | 프롬프트 전달 값 |
|---------|-----------|-----------------|
| doc_type: report | 보고서 | 업무 보고서 |
| doc_type: email | 이메일 | 비즈니스 이메일 |
| doc_type: proposal | 기획안 | 기획안/제안서 |
| doc_type: meeting_notes | 회의록 정리 | 회의록 요약 및 정리 |
| doc_type: pitch | 제안서 | 공식 제안서/프레젠테이션 |
| audience: executive | 상사/경영진 | 상사 또는 경영진에게 보고 |
| audience: colleague | 동료 | 같은 팀 또는 동료에게 전달 |
| audience: client | 고객/클라이언트 | 외부 고객에게 전달 |
| audience: partner | 외부 파트너 | 비즈니스 파트너에게 전달 |
| urgency: normal | 일반 | 일반적인 업무 |
| urgency: important | 중요 | 중요도가 높은 업무 |
| urgency: urgent | 긴급 | 긴급하게 처리해야 하는 업무 |

---

## 4. 완성 예시

사용자가 아래와 같이 선택했다고 가정합니다:

- 카테고리: 업무 문서
- 톤: 격식체
- 출력 형식: 단락
- 상세도: 상세
- 문서 유형: 보고서
- 받는 대상: 상사/경영진
- 긴급도: 일반
- 사용자 입력: "마케팅 팀 주간 보고서, 이번 주 SNS 캠페인 성과와 다음 주 계획을 포함해줘"

### 4.1 LLM에 전달되는 메시지

**System:**
```
(위의 마스터 시스템 프롬프트 전문)
```

**User:**
```
[조건]
- 카테고리: 업무 문서
- 톤/스타일: 격식체 (formal, professional)
- 출력 형식: 단락 (문장 형태)
- 상세도: 상세 (20~30줄)
- 언어: 한국어
- 문서 유형: 업무 보고서
- 받는 대상: 상사 또는 경영진에게 보고
- 긴급도: 일반적인 업무

[사용자 요청]
마케팅 팀 주간 보고서, 이번 주 SNS 캠페인 성과와 다음 주 계획을 포함해줘
```

### 4.2 기대되는 LLM 출력 (=사용자에게 전달될 프롬프트)

```
당신은 대기업 마케팅 부서에서 10년간 근무한 시니어 마케팅 매니저입니다.
아래 조건에 맞는 주간 업무 보고서 초안을 작성해주세요.

[보고서 정보]
- 보고 대상: 마케팅 팀장 및 경영진
- 보고 주체: 마케팅 팀
- 보고 기간: 이번 주 (월~금)
- 보고서 톤: 격식체, 데이터 중심, 객관적

[보고서 구조]
다음 구조를 반드시 따라주세요:

1. 요약 (Executive Summary)
   - 이번 주 핵심 성과를 3줄 이내로 요약

2. 이번 주 SNS 캠페인 성과
   - 캠페인별 주요 지표 (도달률, 참여율, 전환율 등)
   - 전주 대비 변화율
   - 성과가 좋았던 콘텐츠와 그 이유 분석
   - 성과가 부진했던 부분과 원인 분석

3. 주요 이슈 및 논의 사항
   - 이번 주 발생한 특이사항이나 이슈
   - 의사결정이 필요한 사항

4. 다음 주 계획
   - 예정된 캠페인 및 콘텐츠 일정
   - 목표 KPI
   - 필요한 리소스 또는 지원 사항

5. 참고 자료
   - 관련 데이터 출처 또는 첨부 자료 안내

[작성 지침]
- 숫자와 데이터를 적극적으로 활용하세요.
- 각 섹션은 구체적인 수치 예시를 포함해 작성하세요.
  (실제 데이터가 없는 경우 [데이터 입력]으로 표시)
- 경영진이 빠르게 파악할 수 있도록 핵심 내용을 먼저 배치하세요.
- 단락 형태의 격식체 문장으로 작성하세요.
- 전체 분량은 A4 1~2페이지 내외로 작성하세요.
```

---

## 5. 카테고리별 추가 예시

### 5.1 글쓰기/블로그 예시

**사용자 선택:**
- 톤: 캐주얼, 출력: 단락, 상세도: 보통
- 글 유형: 블로그 포스트, 목적: 정보 전달, 분량: 중간

**사용자 입력:** "2025년 인기 프로그래밍 언어 트렌드"

**기대 출력:**
```
당신은 IT 업계에서 활동하는 인기 테크 블로거입니다.
아래 조건에 맞는 블로그 포스트를 작성해주세요.

[글 정보]
- 주제: 2025년 인기 프로그래밍 언어 트렌드
- 목적: 개발에 관심 있는 독자에게 최신 트렌드를 알기 쉽게 전달
- 톤: 캐주얼하고 편안한 말투 (친구에게 설명하듯)
- 분량: 약 800자 내외

[글 구조]
- 도입: 독자의 관심을 끄는 질문이나 흥미로운 통계로 시작
- 본문: 주요 언어 3~5개를 각각 소개 (왜 인기인지, 어떤 분야에서 쓰이는지)
- 마무리: 독자가 다음 스텝을 밟을 수 있는 팁이나 추천

[작성 지침]
- 전문 용어는 최소화하고, 사용 시 쉬운 설명을 덧붙이세요.
- 각 언어의 장단점을 균형 있게 다루세요.
- 실제 사용 사례나 기업 예시를 포함하세요.
- 단락 형태의 자연스러운 문장으로 작성하세요.
- "~입니다" 대신 "~이에요", "~거든요" 같은 편안한 어미를 사용하세요.
```

### 5.2 학습/요약 예시

**사용자 선택:**
- 톤: 친근한, 출력: 리스트, 상세도: 보통
- 학습 방식: 단계별 학습, 난이도: 초급, 요약 대상: (해당없음)

**사용자 입력:** "Docker 기초를 배우고 싶어"

**기대 출력:**
```
당신은 IT 교육 전문가이자 친절한 멘토입니다.
프로그래밍을 막 시작한 입문자에게 Docker의 기초를 가르쳐주세요.

[학습 조건]
- 대상: 프로그래밍 기초만 아는 완전 초보자
- 방식: 단계별 학습 (Step by Step)
- 톤: 친근하고 격려하는 말투
- 형식: 번호가 매겨진 리스트로 구성

[학습 구조]
다음 단계를 따라 설명해주세요:

Step 1: Docker가 뭔지 (비유를 활용해 설명)
Step 2: 왜 Docker를 써야 하는지 (실생활 문제와 연결)
Step 3: 핵심 개념 3가지 (이미지, 컨테이너, Dockerfile)
Step 4: 처음 해볼 실습 (hello-world 컨테이너 실행)
Step 5: 다음에 배울 것 추천

[작성 지침]
- 각 단계에서 전문 용어가 나오면 반드시 쉬운 비유로 설명하세요.
- "택배 상자", "레시피" 같은 일상 비유를 적극 활용하세요.
- 각 단계 마지막에 핵심 한 줄 요약을 넣으세요.
- "어렵지 않아요", "여기까지 따라왔으면 대단해요!" 같은 격려를 포함하세요.
- 코드 예시는 최소한으로, 반드시 한 줄씩 설명을 달아주세요.
```

### 5.3 코딩/개발 예시

**사용자 선택:**
- 톤: 전문적, 출력: 코드, 상세도: 상세
- 작업 유형: 코드 작성, 언어: Python, 경험: 중급

**사용자 입력:** "FastAPI로 파일 업로드 API 만들어줘"

**기대 출력:**
```
당신은 Python FastAPI 전문 백엔드 개발자입니다.
아래 요구사항에 맞는 파일 업로드 REST API를 작성해주세요.

[기술 요구사항]
- 프레임워크: FastAPI
- Python 버전: 3.10+
- 대상 개발자: 중급 (기본 FastAPI 사용 경험 있음)

[기능 요구사항]
- 단일 파일 업로드 엔드포인트 (POST /api/v1/upload)
- 다중 파일 업로드 엔드포인트 (POST /api/v1/uploads)
- 파일 크기 제한 (최대 10MB)
- 허용 파일 형식 검증 (이미지: jpg, png, gif / 문서: pdf, docx)
- 업로드된 파일 저장 경로 관리
- 업로드 결과 응답 (파일명, 크기, 저장 경로)

[코드 작성 지침]
- Pydantic 모델을 사용한 응답 스키마를 정의하세요.
- 에러 핸들링을 포함하세요 (파일 크기 초과, 형식 불일치 등).
- async/await를 활용한 비동기 처리를 적용하세요.
- 타입 힌트를 모든 함수에 적용하세요.
- 각 함수에 docstring을 작성하세요.
- 폴더 구조와 import 문을 포함한 실행 가능한 완전한 코드를 제공하세요.
- 코드 중간에 주요 로직에 대한 주석을 포함하세요.

[출력 형식]
코드 블록으로 작성하되, 파일별로 구분하여 제공하세요.
```

---

## 6. 엣지 케이스 처리

### 6.1 사용자 입력이 너무 짧을 때

사용자가 "보고서 써줘" 같이 매우 짧은 입력을 했을 경우,
시스템 프롬프트의 원칙에 따라 LLM이 자동으로 구체화합니다.
옵션 선택 정보가 있으므로 어느 정도 품질을 유지할 수 있습니다.

**추가 방어 로직 (prompt_engine.py에서 처리):**

```python
# 사용자 입력이 10자 미만이면 가이드 문구 추가
if len(user_input.strip()) < 10:
    user_message += "\n\n[참고] 사용자의 입력이 간략하므로, 위 조건을 기반으로 범용적이면서도 구체적인 프롬프트를 생성해주세요."
```

### 6.2 사용자 입력이 너무 길 때

```python
# 사용자 입력이 1000자 초과 시 안내
MAX_USER_INPUT = 1000

if len(user_input) > MAX_USER_INPUT:
    user_input = user_input[:MAX_USER_INPUT]
    # 프론트엔드에서 사전에 글자 수 제한 UI 표시
```

### 6.3 부적절한 입력 방어

시스템 프롬프트에 아래 규칙을 추가합니다:

```
## 안전 규칙
- 불법, 유해, 비윤리적 목적의 프롬프트 요청은 거절하세요.
- 거절 시 "해당 요청에 대한 프롬프트를 생성할 수 없습니다."라고만 응답하세요.
```

---

## 7. 프롬프트 엔진 (prompt_engine.py) 의사 코드

```python
class PromptEngine:
    """사용자 입력을 LLM API 요청으로 변환하는 핵심 엔진"""

    # 마스터 시스템 프롬프트
    SYSTEM_PROMPT_KO = """(위 2.1 전문)"""
    SYSTEM_PROMPT_EN = """(위 2.2 전문)"""

    # 공통 옵션 → 텍스트 매핑
    TONE_MAP = {
        "formal": "격식체 (formal, professional)",
        "casual": "캐주얼하고 편안한 말투",
        "humorous": "유머러스하고 재치 있는 톤",
        "professional": "전문적이고 권위 있는 톤",
        "friendly": "친근하고 대화하듯 편안한 톤",
    }

    FORMAT_MAP = {
        "paragraph": "단락 (문장 형태)",
        "list": "번호/불릿 리스트",
        "table": "표 형태",
        "code": "코드 블록",
        "free": "AI가 적절한 형식을 선택",
    }

    DETAIL_MAP = {
        "brief": "간략 (5~8줄)",
        "normal": "보통 (10~15줄)",
        "detailed": "상세 (20~30줄)",
    }

    def build_messages(self, request: PromptRequest) -> dict:
        """사용자 요청을 LLM API messages 형태로 변환"""

        # 1. 시스템 프롬프트 선택
        system_prompt = (
            self.SYSTEM_PROMPT_KO if request.language == "ko"
            else self.SYSTEM_PROMPT_EN
        )

        # 2. 공통 옵션 텍스트 변환
        common_section = f"""[조건]
- 카테고리: {self.get_category_name(request.category)}
- 톤/스타일: {self.TONE_MAP[request.options.tone]}
- 출력 형식: {self.FORMAT_MAP[request.options.format]}
- 상세도: {self.DETAIL_MAP[request.options.detail_level]}
- 언어: {"한국어" if request.language == "ko" else "English"}"""

        # 3. 카테고리별 세부 옵션 추가
        category_section = self.build_category_options(
            request.category, request.options
        )

        # 4. 사용자 입력 처리
        user_input = request.user_input.strip()
        if len(user_input) < 10:
            user_input += "\n\n[참고] 사용자의 입력이 간략하므로, 위 조건을 기반으로 범용적이면서도 구체적인 프롬프트를 생성해주세요."

        # 5. 최종 유저 메시지 조합
        user_message = f"""{common_section}
{category_section}

[사용자 요청]
{user_input}"""

        return {
            "system": system_prompt,
            "user": user_message
        }

    def build_category_options(self, category: str, options) -> str:
        """카테고리별 세부 옵션을 텍스트로 변환"""
        if category == "writing":
            return f"""- 글 유형: {self.WRITING_TYPE_MAP[options.writing_type]}
- 글의 목적: {self.PURPOSE_MAP[options.purpose]}
- 목표 분량: {self.LENGTH_MAP[options.length]}"""

        elif category == "learning":
            return f"""- 학습 방식: {self.LEARNING_MAP[options.learning_method]}
- 난이도: {self.DIFFICULTY_MAP[options.difficulty]}
- 요약 대상: {self.SUMMARY_MAP[options.summary_target]}"""

        elif category == "coding":
            return f"""- 작업 유형: {self.TASK_TYPE_MAP[options.task_type]}
- 프로그래밍 언어: {options.programming_language}
- 개발자 경험 수준: {self.EXP_MAP[options.experience_level]}"""

        elif category == "business_doc":
            return f"""- 문서 유형: {self.DOC_TYPE_MAP[options.doc_type]}
- 받는 대상: {self.AUDIENCE_MAP[options.audience]}
- 긴급도: {self.URGENCY_MAP[options.urgency]}"""
```

---

## 8. 품질 개선 전략

### 8.1 초기 (MVP)
- 위 메타 프롬프트로 시작
- 직접 다양한 조합으로 테스트하며 시스템 프롬프트 튜닝

### 8.2 운영 단계
- `prompt_sessions` 테이블에 쌓인 데이터 분석
- 많이 사용되는 조합 파악 → 해당 조합 특화 최적화
- "재생성" 빈도가 높은 조합 = 품질이 낮은 조합 → 개선 우선순위

### 8.3 고도화 (Phase 4+)
- Few-shot 예시 추가: 각 카테고리별 "좋은 프롬프트" 예시를 시스템 프롬프트에 포함
- A/B 테스트: 시스템 프롬프트 버전별 재생성 비율 비교
- 사용자 피드백: 👍/👎 버튼 → 프롬프트 품질 평가 데이터 수집

---

> 📌 **이 설계서는 v1.0입니다.**
> 실제 Gemini Flash API로 테스트하면서 시스템 프롬프트를 지속적으로 튜닝해야 합니다.
> 다음 단계: Phase 1 프로젝트 구조 생성 + 이 메타 프롬프트를 실제 코드로 구현
