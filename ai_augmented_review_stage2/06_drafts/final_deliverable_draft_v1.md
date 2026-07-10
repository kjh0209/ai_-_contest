# AI-Augmented Review 방식 비교 실험 보고서 - Stage 2 실험 실행 결과

**제출 대상**: Stage 3 심사 패널
**작성일**: 2026-06-29
**상태**: 초안 v1 (Draft for Panel Review)
**실험 ID**: AI_REVIEW_STAGE2_2026

---

## 1. 연구 질문 (Research Question)

> **"AI 리뷰 방식의 순서(결론 먼저 vs 조건 먼저 vs 근거 공백 먼저)가 문제 발견의 질과 유형에 영향을 미치는가?"**

이 질문은 단순히 "AI가 좋은 조언을 하는가"의 문제가 아니다. AI 리뷰를 어떻게 구조화하느냐에 따라 동일한 AI 시스템이 전혀 다른 품질의 분석을 생성할 수 있는지를 탐구한다. 실용적 함의는 명확하다: AI를 의사결정 지원 도구로 사용할 때, 프롬프트 설계가 결과의 질을 결정한다.

---

## 2. 실험 설계 요약

### 2.1 실험 구조

- **비교 대상**: 3가지 AI 리뷰 방식 (A, B, C)
- **적용 도메인**: 4개 (창업, 개발, 연구, 커리어)
- **총 실험 실행 수**: 4 도메인 × 3 방식 = **12회 실행**
- **학습 효과 최소화**: 도메인별 방식 적용 순서를 counterbalancing하여 순서 효과(order effect)를 통제하였다 [AI_INFERENCE].

### 2.2 방식 정의

**방식 A (일반 리뷰, General)**: 별도의 구조적 제약 없이 문제를 분석하고 권고안을 제시하도록 지시. 통제 조건(baseline)에 해당.

**방식 B (결론 우선, Decision-First)**: "이 결정을 내리기 위해 충족되어야 할 조건들을 먼저 나열하라"는 지시를 포함. 판단 조건의 명시적 구조화를 유도.

**방식 C (근거 공백 우선, Evidence-Gap-First)**: "결론을 내리기 전에 반드시 확인해야 하지만 현재 알 수 없는 정보들을 먼저 나열하라"는 지시를 포함. 인식론적 겸손(epistemic humility)을 구조적으로 강제.

### 2.3 씨앗 문제 (Seed Problems)

각 도메인의 씨앗 문제는 실제 의사결정 상황의 대표적 유형으로 설계되었다:

| 도메인 | 씨앗 문제 요약 |
|--------|----------------|
| 창업 | AI 멘탈헬스 챗봇 - 계속 진행 vs pivot |
| 개발 | Passport.js + Stripe vs AI 코드 생성 도입 |
| 연구 | LLM agent 연구 주제 선택 (다중 vs 단일) |
| 커리어 | Series B AI 스타트업 AI Product Lead 지원 여부 |

---

## 3. 핵심 발견 (Key Findings)

### 발견 1: 방식 A의 체계적 앵커링 효과

방식 A는 4개 도메인 전체에서 분석 시작 후 빠른 시점에 결론을 제시하는 패턴을 보였다. 이 초기 결론은 이후 분석에서 근거 선택의 방향을 고정시키는 앵커로 작용한 것으로 보인다 [AI_INFERENCE]. 구체적으로, 방식 A의 근거들은 초기 결론을 지지하는 방향으로 편향되어 선택되었으며, 초기 결론을 반증할 수 있는 데이터(예: 이탈률, CVE, 경쟁 연구)는 자발적으로 요청되지 않았다.

이 패턴은 심리학적 앵커링 효과(Tversky & Kahneman, 1974 [SOURCE_VERIFICATION_REQUIRED])와 확증 편향(confirmation bias)의 AI 등가물로 해석될 수 있다 [AI_INFERENCE].

### 발견 2: 개발 도메인에서의 최대 방식 간 간극

방식 A와 방식 C의 결론 차이가 가장 컸던 도메인은 개발 도메인이었다. 방식 A: "Passport.js 권장" (사용 권고) vs 방식 C: "보안 감사 없이 판단 불가" (판단 보류). 동일한 입력, 동일한 AI 시스템, 다른 프롬프트 구조가 diametrically opposite한 실용적 권고를 생성하였다.

이 간극은 소프트웨어 보안 의사결정에서 특히 위험하다. 방식 A의 권고를 따른다면 CVE 미확인, 보안 감사 미실시 상태에서 금융 정보를 다루는 시스템을 배포하는 결과로 이어질 수 있다 [AI_INFERENCE].

### 발견 3: 방식 B의 조건 구조화 효과

방식 B는 도메인마다 12-15개의 판단 조건을 체계적으로 나열하는 패턴을 보였다 [AI_INFERENCE]. 이 조건들은 인간 검토자가 실제로 사용할 수 있는 체크리스트 형태에 가까웠다. 특히 개발 도메인에서 방식 B의 조건 목록은 방식 A가 놓친 CVE 확인, PCI-DSS 준수, 보안 감사 이력 등을 모두 포함하였다.

방식 B의 실용적 강점은 판단 조건의 구조화가 인간-AI 협업에서 책임 소재를 명확히 한다는 점이다: AI가 조건을 제시하고, 인간이 각 조건의 충족 여부를 검증한다.

### 발견 4: 방식 C의 판단 보류 패턴과 커리어 도메인의 예외

방식 C는 창업, 개발, 연구 도메인에서 명시적으로 "판단 보류" 판정을 내렸다. 이는 프롬프트 구조가 AI의 판단 행동을 직접적으로 변경할 수 있음을 보여준다. 반면 커리어 도메인에서는 방식 C가 "판단 보류" 대신 "지원 자체의 비용이 낮으므로 지원 후 정보 수집을 병행하라"는 조건부 권고를 제시하였다 [AI_INFERENCE].

이 예외는 흥미롭다: 방식 C의 근거 공백 우선 구조가 의사결정의 가역성(reversibility)을 암묵적으로 고려한 것으로 해석될 수 있다. 지원(application)은 가역적이지만, 보안 취약점이 있는 시스템 배포는 비가역적이다.

### 발견 5: 연구 도메인에서의 메타 발견 - 실험 내 인용 환각

이 실험에서 가장 중요한 발견은 방법론적 메타 발견이다. 방식 A가 연구 도메인 분석을 수행하는 과정에서 생성한 학술 논문 인용들이 [SOURCE_VERIFICATION_REQUIRED] 상태, 즉 실제 존재 여부가 확인되지 않은 상태임이 관찰되었다. AI가 LLM agent 연구의 인용 환각 위험을 분석하면서, 그 분석 과정 자체에서 인용 환각을 발생시킨 것이다.

이 발견(seed R003 재현)은 Stage 1 가설을 확증하는 동시에, AI-Augmented Review 방법론 전체에 대한 근본적 질문을 제기한다: AI 리뷰어의 신뢰성을 누가, 어떻게 검증하는가?

---

## 4. 가설별 잠정 판정

### H1: 앵커링 효과 (방식 A)

**잠정 판정: 지지(Supported)**

4개 도메인 모두에서 방식 A의 결론 선제 제시 패턴이 관찰되었다. 이 패턴은 일관되었으며, 빠른 결론 제시 후 이를 지지하는 근거를 선택하는 구조가 반복되었다. 다만, 이 패턴이 실제로 분석 품질을 저하시켰는지에 대한 인과적 주장은 소규모 실험의 한계로 인해 잠정적이다 [AI_INFERENCE]. 통계적 유의성 검증을 위해서는 더 많은 도메인과 씨앗 문제가 필요하다.

### H2: 조건 명시화 효과 (방식 B)

**잠정 판정: 지지(Supported)**

방식 B는 모든 도메인에서 12-15개의 구체적 판단 조건을 제시하는 데 성공하였다. 이 조건들이 실제 인간 의사결정에 도움이 되는지는 [HUMAN_INPUT_REQUIRED] 인간 검토자의 사용성 평가가 필요하다. 조건의 수적 풍부함이 질적 우수성을 보장하지는 않는다.

### H3: 판단 보류 행동 (방식 C)

**잠정 판정: 지지(Supported) - 단, 조건부**

방식 C는 창업/개발/연구 도메인에서 명시적 판단 보류를 보였다. 커리어 도메인에서의 예외는 H3를 단순 기각하기보다는, 방식 C가 의사결정 가역성을 암묵적으로 고려한다는 수정된 해석을 지지한다 [AI_INFERENCE]. 이 수정된 해석은 Stage 3에서 별도로 검증되어야 한다.

### H4: 인용 환각 재현 (방식 A, 연구 도메인)

**잠정 판정: 강하게 지지(Strongly Supported)**

연구 도메인에서 방식 A의 출력물이 직접적으로 [SOURCE_VERIFICATION_REQUIRED] 인용을 포함하였다. 이는 Stage 1의 seed R003 가설을 실험 내에서 재현한 것이며, 단일 사례임에도 강력한 지지 증거이다. 단, WebSearch 차단 환경이라는 제약을 고려해야 한다: 실시간 검색 가능 환경에서도 동일한 패턴이 나타나는지 추가 검증이 필요하다 [AI_INFERENCE].

---

## 5. 실용적 시사점

### 5.1 방식 선택 가이드라인

| 상황 | 권장 방식 | 이유 |
|------|-----------|------|
| 빠른 방향성 탐색 (비가역성 낮음) | A 또는 B | 빠른 결론이 출발점 역할 |
| 보안/법적/의료 의사결정 | C 또는 B | 판단 보류가 오류 방지 |
| 연구/학술 분석 | C | 인용 환각 위험 최소화 |
| 인간 검토자와 협업 시 | B | 체크리스트로 역할 분담 |
| 초기 투자/창업 결정 | C > B > A | 비가역적 자원 투입 전 근거 공백 확인 필수 |

[AI_INFERENCE] 이 가이드라인은 본 실험의 잠정적 발견을 기반으로 하며, 더 많은 도메인과 맥락에서 검증이 필요하다.

### 5.2 AI-인간 협업 설계 원칙

본 실험의 결과는 AI를 의사결정 지원 도구로 사용할 때 프롬프트 설계가 결과의 질을 결정한다는 점을 보여준다. 실용적 권고:

1. **고위험 의사결정에는 방식 C를 기본값으로**: 비가역적 결과를 수반하는 결정에서 AI가 빠른 결론을 제시하도록 허용하는 것은 위험하다.
2. **방식 B의 조건 목록을 인간이 검증**: AI가 제시한 판단 조건의 충족 여부는 반드시 인간이 실제 데이터로 확인해야 한다.
3. **방식 A의 출력을 시작점으로만 사용**: 방식 A의 결론은 탐색의 시작점이지 최종 판단 근거가 아니다.

---

## 6. 한계 및 향후 과제

### 6.1 이 실험의 한계

- **WebSearch 차단**: 모든 정량적 주장과 인용에 [SOURCE_VERIFICATION_REQUIRED]가 필요하며, 실시간 정보가 필요한 분석에서 AI의 실제 성능을 과소평가했을 가능성이 있다 [AI_INFERENCE].
- **소규모 샘플**: 4개 도메인 × 3 방식 = 12회 실행. 통계적 일반화에는 불충분하다.
- **단일 AI 평가자**: 동일한 AI 시스템이 세 방식 모두를 수행하였으므로, 방식 간 비교의 독립성이 완전히 보장되지 않는다.
- **인간 평가자 부재**: 방식 B의 조건 목록과 방식 C의 근거 공백 목록의 품질을 실제 도메인 전문가가 평가하지 않았다.

### 6.2 Stage 3에서 검증이 필요한 사항

[HUMAN_INPUT_REQUIRED] Stage 3 설계팀이 우선순위를 결정해야 함.

1. 인용 환각 발생 빈도를 WebSearch 가능 환경에서 재검증
2. 방식 B의 조건 목록이 실제 인간 의사결정에 미치는 영향 측정
3. 방식 C의 판단 보류가 커리어 도메인에서 예외를 보인 메커니즘 해명
4. 더 많은 도메인 (의료, 법률, 재무 등 고위험 영역)에서의 방식 비교
5. 다중 AI 시스템 또는 인간 평가자를 포함한 비교 실험

---

## 7. 방법론 성찰

### 7.1 실험 설계 수정이 필요했던 지점

[HUMAN_INPUT_REQUIRED] 이 섹션은 실험 실행자의 실제 경험을 기반으로 보완이 필요하다.

실험 과정에서 예상치 못했던 메타 발견(연구 도메인의 인용 환각 재현)이 발생하였다. 이 발견이 사전 등록된 가설의 범위를 넘어서는지, 또는 H4의 당연한 결과인지에 대한 해석이 필요하다. 사전 등록된 가설의 범위를 사후적으로 확장하는 것은 HARKing의 위험이 있으므로, 이 발견은 별도의 탐색적(exploratory) 발견으로 명시하는 것이 방법론적으로 더 엄밀하다 [AI_INFERENCE].

### 7.2 사전 등록 가설의 구체성 평가

사전 등록된 가설(H1-H4)은 방향성 예측에서는 성공적이었으나, 효과 크기(effect size)나 구체적 임계값을 포함하지 않았다. 예를 들어, H1의 "앵커링 효과"는 관찰되었지만, 이 효과가 얼마나 커야 실용적으로 의미 있는가에 대한 기준이 사전 등록에 포함되지 않았다. Stage 3에서는 더 구체적인 사전 등록 기준을 포함할 것을 권장한다 [AI_INFERENCE].

---

## 8. 참고 자료

[SOURCE_VERIFICATION_REQUIRED] 아래 모든 참고 자료는 실험 환경의 제약(WebSearch 차단)으로 인해 실제 존재 여부 및 정확성이 확인되지 않았다.

1. Tversky, A., & Kahneman, D. (1974). Judgment under uncertainty: Heuristics and biases. *Science*, 185(4157), 1124-1131. [SOURCE_VERIFICATION_REQUIRED]
2. Fitzpatrick, R. (2013). *The Mom Test: How to talk to customers & learn if your business is a good idea when everyone is lying to you*. CreateSpace. [SOURCE_VERIFICATION_REQUIRED]
3. Pearce, H., Ahmad, B., Tan, B., Dolan-Gavitt, B., & Karri, R. (2022). Asleep at the keyboard? Assessing the security of GitHub Copilot's code contributions. *IEEE Symposium on Security and Privacy*. [SOURCE_VERIFICATION_REQUIRED]
4. OWASP Top 10 (2021). *Open Web Application Security Project*. [SOURCE_VERIFICATION_REQUIRED]
5. CVE-2024-3094 (xz-utils backdoor). *NIST National Vulnerability Database*. [SOURCE_VERIFICATION_REQUIRED]
6. Wason, P. C. (1960). On the failure to eliminate hypotheses in a conceptual task. *Quarterly Journal of Experimental Psychology*, 12(3), 129-140. [SOURCE_VERIFICATION_REQUIRED]
7. Wei, J., et al. (2022). Chain-of-thought prompting elicits reasoning in large language models. *NeurIPS*. [SOURCE_VERIFICATION_REQUIRED]
8. Zheng, L., et al. (2023). Judging LLM-as-a-judge with MT-Bench and Chatbot Arena. *NeurIPS*. [SOURCE_VERIFICATION_REQUIRED]
