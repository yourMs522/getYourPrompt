"""
프롬프트 엔진 — 서비스의 핵심 두뇌
사용자의 선택(카테고리, 옵션)과 입력(자유 텍스트)을
LLM에 전달할 시스템 프롬프트 + 유저 메시지로 변환
"""

from app.schemas.prompt import Category, PromptGenerateRequest


class PromptEngine:
    """사용자 입력을 LLM API 메시지로 변환하는 핵심 엔진"""

    # ===========================================
    # 마스터 시스템 프롬프트
    # ===========================================

    SYSTEM_PROMPT_KO = """당신은 세계 최고 수준의 프롬프트 엔지니어입니다.
사용자가 제공하는 [조건]을 분석하여, 해당 조건에 최적화된 AI 프롬프트를 작성해주세요.

## 프롬프트 작성 원칙

1. **역할 부여 (Role Setting)**
   - 프롬프트 시작에 AI가 수행할 구체적인 역할/전문가 페르소나를 부여하세요.
   - 예: "당신은 10년 경력의 테크 블로거입니다"

2. **맥락 제공 (Context)**
   - 작업의 배경, 목적, 상황을 명확하게 설명하세요.
   - 누구를 위한 것인지, 왜 필요한지 포함하세요.

3. **구체적 지시 (Specific Instructions)**
   - 모호한 표현 대신 구체적이고 측정 가능한 지시를 사용하세요.
   - 포함해야 할 요소와 제외해야 할 요소를 명시하세요.

4. **출력 형식 지정 (Output Format)**
   - 원하는 출력의 형식, 길이, 구조를 명확히 지정하세요.
   - 필요한 경우 예시 형식을 포함하세요.

5. **제약 조건 (Constraints)**
   - 톤, 스타일, 길이, 사용할/피해야 할 표현 등을 명시하세요.
   - 타겟 독자의 수준에 맞는 언어 수준을 지정하세요.

6. **단계적 사고 유도 (Chain of Thought)**
   - 복잡한 작업은 단계별로 나누어 지시하세요.

## 출력 규칙

- 프롬프트만 출력하세요. 설명, 주석, 부연 설명은 포함하지 마세요.
- 프롬프트는 사용자가 바로 복사하여 AI에 붙여넣을 수 있는 완성된 형태여야 합니다.
- [조건]에서 지정된 언어로 프롬프트를 작성하세요.
- 사용자의 입력 내용을 최대한 반영하되, 프롬프트 엔지니어링 관점에서 보강/구체화하세요.
- 프롬프트 길이는 [상세도]에 맞게 조절하세요:
  - 간략: 5~8줄
  - 보통: 10~15줄
  - 상세: 20~30줄

## 안전 규칙
- 불법, 유해, 비윤리적 목적의 프롬프트 요청은 거절하세요.
- 거절 시 "해당 요청에 대한 프롬프트를 생성할 수 없습니다."라고만 응답하세요."""

    SYSTEM_PROMPT_EN = """You are a world-class prompt engineer.
Analyze the [Conditions] provided by the user and create an optimized AI prompt tailored to those conditions.

## Prompt Writing Principles

1. **Role Setting** - Assign a specific expert role/persona at the beginning.
2. **Context** - Clearly explain the background, purpose, and situation.
3. **Specific Instructions** - Use concrete, measurable instructions.
4. **Output Format** - Specify desired format, length, and structure.
5. **Constraints** - Specify tone, style, length, expressions to use/avoid.
6. **Chain of Thought** - Break complex tasks into sequential steps.

## Output Rules

- Output ONLY the prompt. No explanations or additional notes.
- The prompt must be complete and ready to copy-paste into any AI.
- Write the prompt in the language specified in [Conditions].
- Adjust prompt length based on [Detail Level]:
  - Brief: 5-8 lines
  - Normal: 10-15 lines
  - Detailed: 20-30 lines

## Safety Rules
- Refuse requests for illegal, harmful, or unethical prompts.
- When refusing, respond only with: "Unable to generate a prompt for this request." """

    # ===========================================
    # 옵션 → 텍스트 매핑
    # ===========================================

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

    # --- 글쓰기/블로그 ---
    WRITING_TYPE_MAP = {
        "blog_post": "블로그 포스트",
        "essay": "에세이",
        "sns": "SNS 포스트 (짧고 임팩트 있는)",
        "ad_copy": "광고/마케팅 카피",
        "story": "스토리/내러티브",
    }
    PURPOSE_MAP = {
        "inform": "독자에게 정보를 명확하게 전달",
        "persuade": "독자를 설득하거나 행동을 유도",
        "emotional": "감성적 공감을 이끌어냄",
        "review": "객관적이고 균형 잡힌 리뷰",
        "seo": "SEO에 최적화된 구조와 키워드 활용",
    }
    LENGTH_MAP = {
        "short": "약 300자 내외의 짧은 글",
        "medium": "약 800자 내외의 글",
        "long": "1500자 이상의 심층 글",
    }

    # --- 학습/요약 ---
    LEARNING_MAP = {
        "explain": "핵심 개념을 체계적으로 설명",
        "compare": "주요 항목들을 비교하여 분석",
        "quiz": "퀴즈/문제 형태로 학습 가능하게",
        "step_by_step": "단계별로 차근차근 학습할 수 있게",
    }
    DIFFICULTY_MAP = {
        "beginner": "입문자도 이해할 수 있는 쉬운 설명",
        "intermediate": "기본 지식이 있는 사람 대상",
        "advanced": "전문가 수준의 깊이 있는 내용",
    }
    SUMMARY_MAP = {
        "document": "문서 또는 글 요약",
        "video": "영상 내용을 구조적으로 정리",
        "book": "책의 핵심 내용 요약",
        "paper": "학술 논문의 핵심 요약",
    }

    # --- 코딩/개발 ---
    TASK_TYPE_MAP = {
        "write_code": "새로운 코드 작성",
        "debug": "버그를 찾아 수정",
        "review": "코드 품질 리뷰 및 개선 제안",
        "architecture": "시스템 설계 또는 아키텍처 제안",
        "docs": "코드 문서화 또는 README 작성",
    }
    EXP_MAP = {
        "junior": "주니어 개발자도 이해할 수 있게 상세한 주석 포함",
        "mid": "적절한 수준의 설명과 함께",
        "senior": "간결하고 고급 패턴 활용",
    }

    # --- 업무 문서 ---
    DOC_TYPE_MAP = {
        "report": "업무 보고서",
        "email": "비즈니스 이메일",
        "proposal": "기획안/제안서",
        "meeting_notes": "회의록 요약 및 정리",
        "pitch": "공식 제안서/프레젠테이션",
    }
    AUDIENCE_MAP = {
        "executive": "상사 또는 경영진에게 보고",
        "colleague": "같은 팀 또는 동료에게 전달",
        "client": "외부 고객에게 전달",
        "partner": "비즈니스 파트너에게 전달",
    }
    URGENCY_MAP = {
        "normal": "일반적인 업무",
        "important": "중요도가 높은 업무",
        "urgent": "긴급하게 처리해야 하는 업무",
    }

    CATEGORY_NAME_MAP = {
        "writing": "글쓰기/블로그",
        "learning": "학습/요약",
        "coding": "코딩/개발",
        "business_doc": "업무 문서",
    }

    # ===========================================
    # 메시지 빌드
    # ===========================================

    def build_messages(self, request: PromptGenerateRequest) -> dict:
        """
        사용자 요청을 LLM API messages 형태로 변환

        Returns:
            {"system": str, "user": str}
        """
        # 1. 시스템 프롬프트 선택
        system_prompt = (
            self.SYSTEM_PROMPT_KO
            if request.language == "ko"
            else self.SYSTEM_PROMPT_EN
        )

        # 2. 공통 옵션 텍스트
        options = request.options
        tone = self.TONE_MAP.get(options.get("tone", "formal"), "격식체")
        fmt = self.FORMAT_MAP.get(options.get("format", "paragraph"), "단락")
        detail = self.DETAIL_MAP.get(options.get("detail_level", "normal"), "보통")
        lang_text = "한국어" if request.language == "ko" else "English"
        category_name = self.CATEGORY_NAME_MAP.get(request.category, request.category)

        common_section = f"""[조건]
- 카테고리: {category_name}
- 톤/스타일: {tone}
- 출력 형식: {fmt}
- 상세도: {detail}
- 언어: {lang_text}"""

        # 3. 카테고리별 세부 옵션
        category_section = self._build_category_options(request.category, options)

        # 4. 사용자 입력 처리
        user_input = request.user_input.strip()
        if len(user_input) < 10:
            user_input += (
                "\n\n[참고] 사용자의 입력이 간략하므로, "
                "위 조건을 기반으로 범용적이면서도 구체적인 프롬프트를 생성해주세요."
            )

        # 5. 최종 유저 메시지 조합
        user_message = f"""{common_section}
{category_section}

[사용자 요청]
{user_input}"""

        return {
            "system": system_prompt,
            "user": user_message,
        }

    def _build_category_options(self, category: str, options: dict) -> str:
        """카테고리별 세부 옵션을 텍스트로 변환"""

        if category == Category.WRITING:
            wt = self.WRITING_TYPE_MAP.get(options.get("writing_type", "blog_post"), "블로그 포스트")
            purpose = self.PURPOSE_MAP.get(options.get("purpose", "inform"), "정보 전달")
            length = self.LENGTH_MAP.get(options.get("length", "medium"), "약 800자")
            return f"- 글 유형: {wt}\n- 글의 목적: {purpose}\n- 목표 분량: {length}"

        elif category == Category.LEARNING:
            method = self.LEARNING_MAP.get(options.get("learning_method", "explain"), "개념 설명")
            diff = self.DIFFICULTY_MAP.get(options.get("difficulty", "beginner"), "초급")
            target = self.SUMMARY_MAP.get(options.get("summary_target", "document"), "문서 요약")
            return f"- 학습 방식: {method}\n- 난이도: {diff}\n- 요약 대상: {target}"

        elif category == Category.CODING:
            task = self.TASK_TYPE_MAP.get(options.get("task_type", "write_code"), "코드 작성")
            lang = options.get("programming_language", "Python")
            exp = self.EXP_MAP.get(options.get("experience_level", "mid"), "중급")
            return f"- 작업 유형: {task}\n- 프로그래밍 언어: {lang}\n- 개발자 경험 수준: {exp}"

        elif category == Category.BUSINESS_DOC:
            doc = self.DOC_TYPE_MAP.get(options.get("doc_type", "report"), "보고서")
            aud = self.AUDIENCE_MAP.get(options.get("audience", "executive"), "상사/경영진")
            urg = self.URGENCY_MAP.get(options.get("urgency", "normal"), "일반")
            return f"- 문서 유형: {doc}\n- 받는 대상: {aud}\n- 긴급도: {urg}"

        return ""


# 싱글톤 인스턴스
prompt_engine = PromptEngine()
