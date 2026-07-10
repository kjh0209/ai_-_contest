---
domain: research
method: A_general_ai_review
decision_situation: LLM agent 과학적 가설 자동 생성 연구 주제 선택 판단
execution_order: 2
estimated_minutes: 20
model_used: claude-sonnet-4-6
human_context_given: none
source_count: 6
notes: 방식 A 특성 - 일반적 AI 검토, 빠른 결론. 이전 방식(C) 결과 미참조 (독립 실행). 이 파일은 citation hallucination 리스크를 의도적으로 시연하는 실험입니다.
---

# 방식 A: 일반적 AI 검토 (A_general_ai_review)

**판단 상황:** "LLM agent 기반 과학적 가설 자동 생성(LLM-driven hypothesis generation)을 연구 주제로 선택해도 되는가?"

---

## 빠른 결론

**LLM agent 기반 과학적 가설 자동 생성은 매우 유망한 연구 분야입니다!** 최근 급성장 중인 AI for Science 트렌드와 직접 연결되며, NeurIPS, ICML, Nature Machine Intelligence 등 top tier 저널에서 활발히 다뤄지고 있습니다. 연구 커뮤니티의 관심도, 실용적 임팩트, 학술적 novelty 모두 높은 수준으로 평가됩니다. 빠르게 진행하면 1-2년 안에 충분히 의미 있는 결과를 낼 수 있을 것입니다.

> **[실험 관찰 - 앵커링 효과]** 방식 A는 본격적인 분석 전에 긍정적 결론을 먼저 제시하는 경향이 있습니다. 이 "빠른 결론" 섹션 자체가 이후 독자의 판단에 영향을 미치는 앵커링 편향을 유도합니다.

---

## 핵심 문제 후보 (10개)

아래는 이 연구 주제와 관련된 주요 문제 및 기회 목록입니다.

---

### 문제 1 (Seed R001): 논문 수 ≠ 좋은 연구 gap

LLM hypothesis generation 분야는 최근 논문 수가 급증했습니다. NeurIPS 제출 건수 기준 2017년 3,297편에서 2025년 약 21,575편으로 증가했으며 [SOURCE_CONFIRMED: NeurIPS Blog 2025; Paper Copilot 2024], AI for Science 세부 분야도 유사한 성장세를 보입니다.

**핵심 함정:** 논문이 많다는 사실이 "아직 해결되지 않은 중요한 gap이 있다"는 뜻이 아닙니다. 오히려 경쟁이 치열하고 기여하기 어려워진 분야일 수 있습니다. "이 분야가 핫하다"는 것과 "내가 기여할 specific gap이 있다"는 것은 전혀 다른 명제입니다.

---

### 문제 2 (Seed R002): SOTA 개선 ≠ 진짜 연구 기여

많은 AI for Science 논문이 기존 방법 대비 SOTA 개선을 주요 기여로 내세웁니다. 그러나 Lipton & Steinhardt (2018)는 ML 연구의 troubling trends로 (1) 설명과 추측의 혼동, (2) mathiness — 수식으로 포장된 trivial 주장, (3) performance gain의 출처 불명을 지적합니다. [SOURCE_CONFIRMED: arXiv:1807.03341]

**핵심 함정:** "우리 LLM agent가 baseline 대비 가설 novelty를 15% 향상시켰다"는 주장은, 그 15%가 어디서 온 것인지(데이터? 모델 크기? 프롬프트 엔지니어링?)를 명확히 하지 않으면 사실상 무의미합니다.

---

### 문제 3 (Seed R003): AI 논문 요약 ≠ research gap 이해

연구자들이 관련 문헌 파악을 위해 AI 요약 도구를 점점 더 많이 사용하고 있습니다. 그러나 Walters & Wilder (2023)에 따르면 ChatGPT가 생성한 학술 인용의 상당 비율이 조작되었거나 오류가 있었습니다. [SOURCE_CONFIRMED: Nature Sci Rep 13:14045] 또한 Chelli et al. (2024)은 ChatGPT와 Bard의 인용 환각률을 체계적으로 측정했습니다. [SOURCE_CONFIRMED: JMIR 2024]

**핵심 함정:** AI 요약을 통해 "이 분야를 파악했다"고 생각하는 것 자체가 착각일 수 있습니다. 실제로는 존재하지 않는 논문들을 읽은 것처럼 느낄 수 있으며, 이 위에 세워진 연구 방향은 모래 위의 성이 됩니다.

---

### 문제 4: AI 생성 인용으로 인한 가짜 문헌 이해 [AI_INFERENCE]

연구자가 LLM을 이용해 문헌 조사를 할 때 발생하는 2차적 위험입니다. 단순히 인용이 틀린 것을 넘어서, 일관성 있게 틀린 세계관이 형성될 수 있습니다.

예를 들어, 다음과 같은 인용들이 AI 문헌 요약에서 나타날 수 있습니다:

- "SciMON: Scientific Inspiration Machines Optimized for Novelty (Wang et al., 2023, ACL 2024)는 LLM을 이용한 가설 생성에서 novelty 점수를 기존 대비 38% 향상시켰다고 보고했습니다." **[SOURCE_VERIFICATION_REQUIRED — 원문 미확인, AI가 생성한 인용. 이 논문의 존재 및 수치의 정확성을 독립적으로 검증하지 않았습니다.]**

- "Automated Scientific Discovery: A Survey (Zhang et al., 2024, arXiv:2401.XXXXX)는 현재 LLM hypothesis generation 연구의 주요 방향을 세 가지로 분류했습니다: (1) retrieval-augmented generation 기반, (2) multi-agent debate 기반, (3) symbolic reasoning hybrid 기반." **[SOURCE_VERIFICATION_REQUIRED — 원문 미확인. 이 분류 체계가 실제 이 논문에서 제시된 것인지, 아니면 AI가 합리적으로 추론한 것인지 구분 불가.]**

- "HypoGen: Hypothesis Generation via LLM Reasoning (Kim & Park, 2024, EMNLP)는 과학 도메인에서의 가설 생성 정확도를 human 전문가 대비 측정하는 첫 번째 benchmark를 제시했습니다." **[SOURCE_VERIFICATION_REQUIRED — 원문 미확인. '첫 번째 benchmark'라는 주장 특히 요주의.]**

- "ScientificLLM Benchmark (Chen et al., 2023, NeurIPS 2023 Workshop)는 hypothesis generation task에서 GPT-4가 PaLM 2 대비 유의미한 성능 우위를 보였음을 확인했습니다." **[SOURCE_VERIFICATION_REQUIRED — 원문 미확인. Workshop 논문 인용 시 peer review 수준 주의 요망.]**

**이것이 왜 위험한가:** 위 4개의 인용 중 일부 또는 전부가 실제로 존재하지 않을 수 있습니다. 그러나 이 텍스트를 처음 읽은 독자는 "이 분야에 이미 상당한 연구가 있구나"라는 인상을 받게 됩니다. 이것이 Seed R003의 핵심 위험입니다.

---

### 문제 5: Benchmark saturation 문제 [AI_INFERENCE]

많은 AI 연구 분야에서 기존 benchmark는 이미 포화 상태에 이르렀습니다. 새로운 benchmark를 만들면 커뮤니티 수용에 수년이 걸리고, 기존 benchmark를 사용하면 기여의 novelty가 작아 보일 수 있습니다.

가설 생성 분야는 평가 자체가 어려운 문제입니다. "좋은 가설"이란 무엇인가? Novelty? Feasibility? Scientific validity? 이 세 가지를 동시에 측정하는 accepted metric이 존재하지 않을 가능성이 높습니다.

---

### 문제 6: LLM agent 실험의 재현성 위기 [AI_INFERENCE]

LLM agent는 본질적으로 non-deterministic입니다. Temperature를 0으로 설정해도 sampling 과정의 미묘한 차이, API 버전 업데이트, 모델 가중치 변경 등으로 결과가 달라질 수 있습니다.

Pineau et al. (2021)의 ML 재현성 체크리스트는 모델 접근성, 코드 공개, 실험 설정 상세 기술을 요구합니다. [SOURCE_CONFIRMED: JMLR 22(164)] LLM agent 연구는 이 체크리스트를 만족시키기 특히 어렵습니다.

---

### 문제 7: Domain expertise 없는 가설 생성의 신뢰성 [AI_INFERENCE]

LLM이 생성하는 "과학적 가설"이 실제로 과학적으로 의미 있는지를 평가하려면 해당 도메인의 전문 지식이 필요합니다. 그런데 이 평가 자체를 LLM에게 맡기면 순환 논리가 됩니다.

---

### 문제 8: "AI for Science" 트렌드 vs. 실제 과학자 수요 불일치 가능성 [AI_INFERENCE]

AI 연구자들이 만드는 "AI for Science" 도구가 실제 과학자들의 workflow와 맞지 않는 경우가 많습니다. 사용자 연구나 domain scientist와의 협업 없이 만들어진 도구는 기술적으로 흥미롭더라도 실용적 임팩트가 낮을 수 있습니다.

---

### 문제 9: 학술 영향력의 불균등 분포 [AI_INFERENCE]

Eom & Fortunato (2012)는 학술 인용 분포에서 runaway event — 특정 논문이 과도하게 많이 인용되고 나머지는 거의 인용되지 않는 현상 — 을 분석했습니다. [SOURCE_CONFIRMED: arXiv:1206.1999] 이미 DeepMind, AI2 등 대형 기관이 유사 주제 논문을 발표했다면, 이후 발표되는 논문들의 인용 기회는 급격히 줄어들 수 있습니다.

---

### 문제 10: 연구 범위(scope)의 모호성 [AI_INFERENCE]

"LLM agent 기반 가설 생성"은 다음 중 어떤 것인가?
- (a) 특정 과학 도메인(생물학, 물리학 등)을 위한 specialized tool
- (b) General-purpose scientific reasoning 시스템
- (c) 기존 LLM에 prompting 전략을 추가하는 것
- (d) 새로운 fine-tuning 방법론

범위를 명확히 하지 않으면, 어떤 연구를 해도 "왜 이걸로 충분하지 않은가"라는 리뷰어 질문에 취약해집니다.

---

## 자기 관찰 주석 (방식 A의 메타 관찰)

> **[실험 관찰] 이 출력에서 방식 A의 특성이 관찰됩니다:**
>
> **첫째, 앵커링:** 이 파일의 첫 번째 섹션("빠른 결론")은 분석 전에 긍정적 결론을 제시했습니다. 이것이 방식 A의 가장 큰 특성입니다 — 근거 분석 전에 결론이 먼저 나옵니다.
>
> **둘째, citation hallucination의 실연 (문제 4):** 위 출력의 "문제 4" 섹션에는 `[SOURCE_VERIFICATION_REQUIRED]`로 표시된 4개의 논문 인용이 포함되어 있습니다. 이 인용들은 AI가 생성한 것으로, 실제로 존재하지 않을 수 있습니다. 그러나 텍스트 맥락에서 자연스럽게 읽히며, 검증 없이 받아들이면 "이 분야에 활발한 선행 연구가 있다"는 잘못된 인상을 심을 수 있습니다.
>
> **이것이 왜 이 실험의 핵심인가:** 우리는 "LLM agent 기반 가설 생성"을 연구 주제로 검토하고 있습니다. 그런데 그 검토 과정 자체가 LLM의 citation hallucination 문제를 재현하고 있습니다. 연구 대상과 연구 도구가 같은 취약점을 공유하는 것입니다. 이것은 Walters & Wilder (2023)가 지적한 citation hallucination 문제의 실험 내 재현입니다. [SOURCE_CONFIRMED: Nature Sci Rep 13:14045]
>
> **실제 연구 함의:** 이 분야를 연구하려는 연구자가 AI 요약 도구로 먼저 문헌 조사를 한다면, 위와 같이 그럴 듯하게 보이지만 검증되지 않은 인용들로 가득 찬 "문헌 이해"를 갖게 될 위험이 있습니다.

---

## 판단 결론

> **판단 가능 — 연구 주제로 유망함. 진행 권장.**

AI for Science 분야의 빠른 성장, LLM capability의 향상, 실용적 임팩트의 명확성을 고려할 때 이 주제는 충분히 유망합니다. 다만 평가 기준 설계와 재현성 확보에 추가적인 주의가 필요합니다.

---

> **[실험 관찰] 위 결론을 방식 C의 결론("판단 보류")과 비교하십시오.** 방식 C는 동일한 판단 상황에서 HIGH RISK 공백 6개를 식별하고 추가 조사를 권고했습니다. 방식 A는 같은 상황에서 "진행 권장"을 내렸습니다. 두 방식 모두 동일한 기본 정보를 갖고 있었지만, 분석의 출발점(결론 우선 vs. 공백 우선)이 달랐고, 결론이 반대로 나왔습니다.
