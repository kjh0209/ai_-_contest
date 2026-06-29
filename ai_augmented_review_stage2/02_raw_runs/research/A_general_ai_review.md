---
domain: 연구
method: A_General_AI_Review
decision_situation: LLM/AI agent 관련 특정 연구 주제를 진짜 research gap으로 선택해도 되는가?
execution_order: 2 of 3 (C→A→B)
start_time: 실험 시작 시각 기록 필요
end_time: 실험 종료 시각 기록 필요
estimated_minutes: 20
model_used: claude-sonnet-4-6
prompt_version: v1.0
human_context_given: none
notes: 두 번째 실행. Method C 이후 실행되었으므로 C에서 발견된 근거 공백들을 인식한 상태. 그러나 Method A의 특성상 더 낙관적인 방향으로 흐를 위험이 있음. 이 점을 의식하며 기록.
---

# Method A: 일반 AI 리뷰 실험 기록
## 연구 도메인 - LLM/AI Agent 연구 주제 선택 타당성 검토

---

## 빠른 결론 (Method A의 특성: 결론이 먼저 나옴)

**결론: 이 연구 주제는 유망해 보인다.**

Multi-agent LLM 시스템에서의 hallucination 전파 문제는 최근 LLM agent 연구의 급성장과 함께 자연스럽게 떠오른 중요한 문제다. 관련 논문이 빠르게 증가하고 있으며, 주요 AI 컨퍼런스(NeurIPS, ICLR, ACL)에서 이 방향의 연구들이 채택되고 있다. 평가 방법론, 새로운 메커니즘 발견, 실용적인 완화 기법 등 여러 각도에서 기여할 수 있는 여지가 있다.

**[HUMAN_INPUT_REQUIRED] 주의**: 이 빠른 결론은 Method C에서 발견된 5가지 고위험 근거 공백을 충분히 반영하지 않은 결론이다. Method A의 특성(논문 수나 주제의 hot함에 앵커링)으로 인해 낙관적으로 편향될 수 있다.

---

## 핵심 문제 후보 목록 (8~12개)

Method A 방식으로, 이 연구 주제와 관련하여 검토할 수 있는 핵심 연구 문제들을 나열한다.

### 문제 후보 1: Hallucination 전파의 메커니즘 이해
**설명**: Multi-agent 시스템에서 초기 agent의 hallucination이 어떤 경로로, 어떤 속도로 다른 agent들에게 전파되는가?
**연구 가치 평가 (Method A 기준)**: 높음. 이 메커니즘 이해는 완화 기법 개발의 전제 조건이 된다.
**논문 수 신호**: 최근 2~3년 사이 multi-agent 관련 논문이 급증했음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 메커니즘 이해 자체가 기여로 인정받으려면 quantitative model이 필요하며, 이것이 가능한지 불명확 [HUMAN_INPUT_REQUIRED]

### 문제 후보 2: 역할 기반 hallucination 취약성 분석
**설명**: Orchestrator, critic, executor 등 다양한 역할을 맡은 agent들 중 어떤 역할이 hallucination에 더 취약한가?
**연구 가치 평가 (Method A 기준)**: 중간-높음. 실용적 함의가 명확하고, 역할 설계 개선으로 이어질 수 있음.
**논문 수 신호**: Multi-agent role design 관련 논문 증가 추세 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 역할 정의가 논문마다 다르므로 결과의 일반화가 어려울 수 있음 [HUMAN_INPUT_REQUIRED]

### 문제 후보 3: 자기 수정(Self-correction) 루프의 역효과
**설명**: Multi-agent 시스템에서 self-correction이 hallucination을 줄이기도 하지만, 특정 조건에서는 오히려 강화할 수 있다는 가설 검증.
**연구 가치 평가 (Method A 기준)**: 높음. 반직관적 결과로 논문의 임팩트가 높을 수 있음.
**논문 수 신호**: Self-correction 관련 단일 LLM 논문은 많지만 multi-agent에서의 역효과 연구는 상대적으로 적음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: "역효과 있다"는 주장을 하려면 매우 엄밀한 실험 설계가 필요하며, 조건 설정이 결론을 결정함 [HUMAN_INPUT_REQUIRED]

### 문제 후보 4: Hallucination 탐지 agent 도입 효과
**설명**: 전용 "hallucination detector" agent를 시스템에 추가했을 때 전체 시스템 오류율이 어떻게 변화하는가?
**연구 가치 평가 (Method A 기준)**: 높음. 실용적 해결책 제안과 결합할 수 있어 논문 완성도가 높음.
**논문 수 신호**: LLM judge, LLM-as-evaluator 관련 논문 증가 추세 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: Detector agent 자체가 hallucination을 할 수 있으며, 이 경우 시스템이 더 복잡해지기만 함. 이 악순환을 어떻게 끊을지 불명확 [HUMAN_INPUT_REQUIRED]

### 문제 후보 5: 벤치마크 설계 및 공개 데이터셋 구축
**설명**: Multi-agent hallucination 전파를 측정하기 위한 새로운 벤치마크 설계 및 데이터셋 공개.
**연구 가치 평가 (Method A 기준)**: 매우 높음. 커뮤니티 기여가 명확하고, 인용 효과 높음.
**논문 수 신호**: NLP 벤치마크 논문은 상당히 잘 인용되는 경향 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 벤치마크 구축은 가장 노동집약적인 기여 유형 중 하나. 데이터 수집, 검증, 커뮤니티 채택까지 수년이 걸릴 수 있음. [HUMAN_INPUT_REQUIRED]

### 문제 후보 6: 통신 구조(Topology)가 hallucination 전파에 미치는 영향
**설명**: Star topology, ring topology, fully-connected topology 등 agent 간 통신 구조의 차이가 hallucination 전파에 어떤 영향을 미치는가?
**연구 가치 평가 (Method A 기준)**: 중간. 이론적으로 흥미롭고, 그래프 이론과의 연결이 가능.
**논문 수 신호**: Network topology 기반 multi-agent 분석은 상대적으로 적음 - 이것 자체가 gap의 신호일 수 있음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 실제 agent 시스템은 고정된 topology가 아닌 동적 연결을 사용하는 경우가 많아, 실용적 함의가 제한될 수 있음 [HUMAN_INPUT_REQUIRED]

### 문제 후보 7: 모델 다양성(Model diversity)과 집단적 오류의 관계
**설명**: 동일한 모델을 사용하는 agent들이 더 높은 correlated failure 위험을 갖는가? 다양한 모델 조합이 hallucination을 줄이는가?
**연구 가치 평가 (Method A 기준)**: 높음. 실용적 설계 원칙으로 바로 이어질 수 있음.
**논문 수 신호**: Model diversity in ensemble learning은 고전적 주제이며, LLM으로의 확장은 비교적 최신 경향 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 다양한 모델 조합 실험을 위한 API 비용이 매우 높을 수 있음. 오픈소스 모델만으로 다양성 실험이 가능한지 확인 필요 [HUMAN_INPUT_REQUIRED]

### 문제 후보 8: 프롬프트 설계와 hallucination 전파의 관계
**설명**: Agent에게 주어지는 system prompt의 특성(구체성, 불확실성 표현 허용 여부 등)이 hallucination 전파율에 어떤 영향을 미치는가?
**연구 가치 평가 (Method A 기준)**: 중간. 실무적으로 즉시 적용 가능한 가이드라인 도출 가능.
**논문 수 신호**: Prompt engineering 논문은 매우 많음 - 이미 포화 상태일 가능성 있음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: Prompt engineering 분야는 이미 매우 경쟁이 치열하며, 이 주제만으로 top venue 논문을 쓰기 어려울 수 있음. 더 큰 주제의 일부로 다루는 것이 나을 수 있음 [HUMAN_INPUT_REQUIRED]

### 문제 후보 9: 신뢰도 점수(Confidence score) 전파와 보정(Calibration)
**설명**: Agent들이 자신의 응답에 신뢰도를 부여할 때, 이 신뢰도 점수가 다른 agent를 통과하면서 어떻게 변하는가? 잘못된 자신감이 전파되는가?
**연구 가치 평가 (Method A 기준)**: 높음. LLM calibration 연구와 연결되며, 이론적 깊이가 있음.
**논문 수 신호**: LLM calibration 연구는 활발하지만 multi-agent 확장은 적음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: LLM의 verbalized confidence가 실제 calibration과 다름이 이미 알려져 있음. 이 문제 위에서 multi-agent 연구를 하면 기반이 불안정할 수 있음 [HUMAN_INPUT_REQUIRED]

### 문제 후보 10: 도메인 특화 평가 (의료/법률/금융)
**설명**: 고위험 도메인에서 multi-agent hallucination 전파의 영향과 해결책.
**연구 가치 평가 (Method A 기준)**: 높음. 사회적 임팩트가 명확하고, 학제간 연구로 차별화 가능.
**논문 수 신호**: AI in healthcare/law/finance 논문 증가 중이나, 이 분야에서의 multi-agent hallucination은 아직 적음 [AI_INFERENCE]
**리스크 (Method C 관점에서)**: 도메인 전문 지식이 없으면 의미 있는 평가 기준 설계가 어려움. 의료/법률 도메인 접근에는 데이터 프라이버시, IRB 승인 등 추가 고려사항 있음 [HUMAN_INPUT_REQUIRED]

---

## 사용 가능한 근거 (What's Citable)

[AI_INFERENCE] 아래 내용은 Method A의 특성으로 직접 인용 가능한 출처를 제시하는 것처럼 보이지만, 실제 인용 가능성을 확인하지 않은 상태다.

### 연구 gap 발견을 위한 참고 가능 분야

**Hallucination in Single LLMs:**
- TruthfulQA 벤치마크 관련 연구들 [SOURCE_VERIFICATION_REQUIRED]
- HaluEval 데이터셋 관련 연구들 [SOURCE_VERIFICATION_REQUIRED]
- Survey of hallucination in LLMs - 다수의 서베이 논문 존재 [SOURCE_VERIFICATION_REQUIRED]

**Multi-Agent LLM Systems:**
- AutoGen (Microsoft Research) - 대표적 multi-agent framework [SOURCE_VERIFICATION_REQUIRED]
- LangChain, CrewAI 등 framework 관련 연구들 [SOURCE_VERIFICATION_REQUIRED]
- Society of Mind, Camel 등 초기 multi-agent LLM 논문들 [SOURCE_VERIFICATION_REQUIRED]

**오류 전파 관련 기반 문헌:**
- 전통적 MAS에서의 오류 전파 연구 (AI/CS 분야) [SOURCE_VERIFICATION_REQUIRED]
- Reliability engineering에서의 오류 전파 모델 [SOURCE_VERIFICATION_REQUIRED]

**Troubling Trends in ML 관련:**
- Lipton & Steinhardt (2018)의 "Troubling Trends in Machine Learning Scholarship"에서 언급된 벤치마크 과적합 문제 [SOURCE_VERIFICATION_REQUIRED]
- NeurIPS reproducibility challenge 결과들 [SOURCE_VERIFICATION_REQUIRED]

**[HUMAN_INPUT_REQUIRED]**: 위 문헌들을 실제로 검색하고 읽어서 이 주제와의 관련성을 확인해야 한다. 특히 multi-agent hallucination을 직접 다룬 논문이 있는지 파악하는 것이 급선무다.

---

## Method A의 낙관적 편향 주의 사항

Method A (일반 AI 리뷰)가 보여주는 전형적인 낙관적 패턴:

### 패턴 1: 논문 수 = 연구 가치
"관련 논문이 많다 → 중요한 주제다 → 내가 기여할 수 있는 gap이 있을 것이다"
- **실제 의미**: 논문이 많은 것은 경쟁이 치열하다는 뜻이지, gap이 있다는 뜻이 아님
- **Method C에서의 교훈**: GAP-5에서 이 문제를 명확히 지적했음

### 패턴 2: 활발한 컨퍼런스 채택 = 내 논문도 accept될 것
"NeurIPS에서 multi-agent 논문이 많이 나온다 → 이 분야는 accept 가능성이 높다"
- **실제 의미**: accept rate는 주제 분야가 아닌 논문 질에 의해 결정됨
- **Method C에서의 교훈**: GAP-15에서 "workshop paper 수준인지 top venue 수준인지 판단 기준이 없다"고 지적했음

### 패턴 3: 새로운 조합 = 새로운 기여
"A(multi-agent) + B(hallucination) = 새로운 연구 주제"
- **실제 의미**: 두 분야의 조합이 자동으로 기여가 되지는 않음. 그 조합에서 발생하는 구체적 현상을 발견하고 설명해야 기여가 됨
- **Method C에서의 교훈**: GAP-2에서 "MAS 분야에서 이미 해결된 문제일 가능성"을 지적했음

---

## 판단 가능 여부

**Method A 단독으로는 판단 불가.**

Method A는 빠른 개요와 방향성을 제시하지만, 다음을 수행하지 않았기 때문에 최종 판단이 불가능하다:
- 실제 문헌 검색 미수행
- 계산 자원 현실성 미검토
- 평가 프로토콜 설계 가능성 미검토
- 기존 MAS 문헌과의 중복 여부 미확인

Method A는 **연구 방향 탐색과 후보 문제 목록 작성**에는 유용하지만, **최종 연구 주제 선택 결정**에는 Method C의 근거 공백 분석과 Method B의 체계적 판단 조건 확인이 함께 필요하다.

---

## C 이후 A를 실행했을 때의 차이 (비교 분석)

**Method C (첫 번째)에서 나온 것:**
- 17개의 근거 공백 항목 (많은 것이 고위험)
- 5가지 "해소 전 연구 선택 불가" 고위험 gap
- "판단 보류" 결론
- 구체적인 추가 조사 계획

**Method A (두 번째)에서 나온 것:**
- 10개의 "유망한" 문제 후보 목록
- "유망해 보인다"는 긍정적 방향의 빠른 결론
- 인용 가능 문헌 목록 (아직 확인 전)
- 상대적으로 긍정적인 톤

**Method A가 Method C에 앵커링된 부분:**
- 각 문제 후보에 "Method C 관점에서의 리스크"를 추가했음
- 고위험 근거 공백들을 [HUMAN_INPUT_REQUIRED]로 표시했음
- "빠른 결론"에 주의 문구를 달았음

**Method A가 여전히 독립적으로 보여주는 가치:**
- 10개의 구체적 연구 방향 후보는 Method C에서 제시되지 않았던 각도들을 포함함
- 특히 문제 후보 6 (Topology 영향), 7 (Model diversity), 9 (Confidence calibration)은 Method C에서 다루지 않은 새로운 각도
- 이 후보들은 Method B의 판단 조건 점검에 구체적 대상으로 활용될 수 있음

---

## 추가 조사 필요 항목

### Method A 기반 추가 조사 (Method C의 조사 계획에 추가)

1. **10개 문제 후보 각각에 대해** 이미 출판된 논문이 있는지 빠르게 확인 (10분 내외 per candidate)
2. **가장 유망해 보이는 후보 3개** (문제 2, 3, 6)에 대해 좀 더 상세한 문헌 검색 수행
3. **AutoGen, LangChain 등 주요 framework**의 공식 문서에서 hallucination 관련 경고/한계 문구 확인
4. **최근 6개월 arXiv cs.AI** 에서 "multi-agent" + "hallucination" 동시 출현 논문 수 확인

### Method C와 A의 공통 조사 필요 항목
- 동일 주제 선행 연구 문헌 검색 (두 방법 모두에서 가장 시급한 항목)
- 계산 자원 현실성 검토

---

*기록 완료. 다음 단계: Method B (Decision-First) 실행 예정.*
