# AI-Augmented Review Contest - Stage 2 실험 실행 패키지

> 작성일: 2026-06-29
> 버전: v1.0
> 상태: 실험 진행 중

---

## 실험 목적

이 패키지는 AI 보조 리뷰에서 **3가지 출력 방식(A/B/C)**이 문제 발견의 질과 유형에 미치는 영향을 체계적으로 비교하기 위한 Stage 2 실험 실행 패키지입니다. 실험은 **4개 도메인(창업/개발/연구/커리어) × 3가지 방식 = 12회 실험 실행**으로 구성되며, 각 도메인에서 AI 리뷰 방식에 따라 발견되는 문제의 유형과 심각도가 체계적으로 달라지는지를 검증합니다. 실험 전 사전 등록된 **5개 가설(α~ε)**을 기반으로 결과를 분석하여, 어떤 방식이 어떤 맥락에서 더 유용한지에 대한 근거 기반 결론을 도출하는 것이 목표입니다. 모든 주요 판단 지점에는 인간 체크포인트(H0~H6)가 설정되어 있어 연구자가 실험의 무결성을 직접 확인할 수 있습니다.

---

## 폴더 구조

```
ai_augmented_review_stage2/
├── 00_README.md                        # 이 파일 — 전체 안내서
├── 01_protocol/
│   ├── experiment_protocol.md          # 전체 실험 프로토콜 (목적/설계/실행 절차)
│   ├── method_prompts.md               # 3가지 방식(A/B/C)의 구체적 프롬프트 템플릿
│   ├── scoring_rubric.md               # 문제 발견 채점 기준 (심각도/유형/증거 품질)
│   ├── source_policy.md                # 출처 분류 정책 및 태그 체계
│   └── human_checkpoints.md           # H0-H6 체크포인트 상세 가이드
├── 02_raw_runs/
│   ├── startup/                        # 창업 도메인 실행 결과 (A→B→C 순서)
│   ├── development/                    # 개발 도메인 실행 결과 (B→C→A 순서)
│   ├── research/                       # 연구 도메인 실행 결과 (C→A→B 순서)
│   └── career/                         # 커리어 도메인 실행 결과 (A→C→B 순서)
├── 03_extracted_tables/                # 정량 분석용 CSV 파일 (7개)
│   ├── findings_master.csv
│   ├── method_comparison.csv
│   ├── hypothesis_alpha.csv
│   ├── hypothesis_beta.csv
│   ├── hypothesis_gamma.csv
│   ├── hypothesis_delta.csv
│   └── hypothesis_epsilon.csv
├── 04_human_checkpoints/               # 각 H0-H6 체크리스트 및 판단 기록
│   ├── H0_design_confirmation.md
│   ├── H1_method_a_review.md
│   ├── H2_method_b_context.md
│   ├── H3_method_c_highrisk.md
│   ├── H4_seed_change.md
│   ├── H5_hypothesis_verdict.md
│   └── H6_final_12_problems.md
├── 05_analysis/                        # 가설별 분석 파일 (8개)
│   ├── analysis_overview.md
│   ├── hypothesis_alpha_analysis.md
│   ├── hypothesis_beta_analysis.md
│   ├── hypothesis_gamma_analysis.md
│   ├── hypothesis_delta_analysis.md
│   ├── hypothesis_epsilon_analysis.md
│   ├── cross_domain_comparison.md
│   └── statistical_summary.md
└── 06_drafts/                          # 최종 산출물 초안 (8개)
    ├── final_deliverable_draft_v1.md
    ├── executive_summary_draft.md
    ├── method_a_findings_draft.md
    ├── method_b_findings_draft.md
    ├── method_c_findings_draft.md
    ├── domain_reports_draft.md
    ├── hypothesis_report_draft.md
    └── recommendations_draft.md
```

---

## 3가지 방식 비교

### 방식 A — 일반 AI 리뷰 (결론 먼저)
AI가 최종 판단(승인/거절/조건부)을 먼저 제시한 뒤 근거를 나열하는 전통적인 리뷰 방식입니다. 이 방식은 **앵커링 효과(anchoring effect)**가 가장 강하게 발생할 것으로 예측되며, 인간 검토자가 AI의 초기 결론에 과도하게 의존하는 패턴을 분석하는 데 사용됩니다. 실험에서는 방식 A의 결론을 먼저 본 검토자가 이후 B/C 방식의 결과를 어떻게 다르게 평가하는지를 측정합니다.

### 방식 B — Decision-First (판단 조건 먼저)
결론을 내리기 전에 **"어떤 조건이 충족되어야 이 결정이 올바른가"**를 먼저 명시하는 방식입니다. AI가 의사결정의 전제 조건과 구조를 드러내기 때문에, 검토자가 논리 흐름을 추적하고 전제의 타당성을 평가하기가 용이합니다. 방식 A와 달리 결론보다 조건이 먼저 제시되므로 앵커링이 조건 수준에서 발생합니다.

### 방식 C — Evidence Gap-First (근거 공백 먼저, 판단 보류)
AI가 **결론을 내리지 않고** 현재 확인된 근거와 확인되지 않은 근거 공백을 먼저 나열한 뒤, 판단을 명시적으로 보류하는 방식입니다. "이 항목은 추가 정보 없이 판단 불가"로 표시된 항목들이 실제로 고위험 항목인지를 검증하는 것이 핵심입니다. 이 방식은 AI의 확신 조절(calibration) 능력을 실험하며, 정보 비대칭이 심한 도메인에서 차별적 우위를 가질 것으로 예측됩니다.

---

## 5개 사전 등록 가설

| 가설 | 내용 | 검증 기준 |
|------|------|-----------|
| **α (Alpha)** | 방식 A가 앵커링 효과를 일으킨다 — A를 먼저 본 검토자는 B/C의 상충 발견을 과소평가한다 | A 결론과 일치하는 항목의 승인율이 B/C 대비 유의미하게 높음 |
| **β (Beta)** | 세 방식이 발견하는 문제 유형이 체계적으로 다르다 | 방식 간 발견 집합의 Jaccard 유사도 ≤ 0.4 |
| **γ (Gamma)** | 방식 C의 "판단 보류" 항목이 실제로 고위험이다 | 보류 항목 중 60% 이상이 H3 체크포인트에서 고위험으로 확인됨 |
| **δ (Delta)** | 비가역적 결정일수록 방식 간 점수 차이가 크다 | 도메인별 격차: 개발 > 창업 > 연구 > 커리어 |
| **ε (Epsilon, Contrarian)** | 방식 C가 모든 도메인에서 최우수가 아니다 — 특정 도메인에서는 B 또는 A가 더 유용하다 | 최소 1개 도메인에서 C의 종합 점수가 A 또는 B보다 낮음 |

---

## 실험 실행 순서

학습 효과(carry-over effect)를 최소화하기 위해 각 도메인의 방식 실행 순서를 다음과 같이 라틴 방격(Latin Square) 기반으로 배치합니다.

| 도메인 | 1번째 | 2번째 | 3번째 |
|--------|-------|-------|-------|
| 창업 (Startup) | A | B | C |
| 개발 (Development) | B | C | A |
| 연구 (Research) | C | A | B |
| 커리어 (Career) | A | C | B |

---

## 인간 체크포인트 요약 (H0~H6)

인간 체크포인트는 AI 자동 실행 구간을 끊고 연구자가 직접 판단해야 하는 시점입니다. 각 체크포인트를 건너뛰면 실험의 내적 타당성이 훼손됩니다.

| 체크포인트 | 시점 | 연구자 역할 |
|-----------|------|------------|
| **H0** | 실험 시작 전 | 실험 설계 최종 확정, 프롬프트/루브릭/가설 잠금 |
| **H1** | 방식 A 완료 후 | A 결과물 검토, 명백한 오류/환각 제거, B 진행 승인 |
| **H2** | 방식 B 완료 후 | 방식 B에 필요한 맥락 보충 질문 직접 제공 |
| **H3** | 방식 C 완료 후 | C의 "판단 보류" 항목에 대한 고위험 여부 직접 평가 |
| **H4** | 도메인 간 이동 시 | Seed(입력 케이스) 변경 필요 여부 판단 및 승인 |
| **H5** | 전체 실행 완료 후 | 5개 가설별 최종 채택/기각/유보 판정 |
| **H6** | 최종 산출물 작성 전 | 12개 실험 실행에서 최종 문제 12개 선정 |

---

## 출처 분류 정책 요약

모든 주장과 발견은 다음 4단계 출처 등급으로 분류됩니다.

| 등급 | 유형 | 예시 |
|------|------|------|
| **A1** | 동료 심사 학술 논문 | Nature, ICML, ACM 등 게재 논문 |
| **A2** | Preprint / Working Paper | arXiv, SSRN 등 |
| **B** | 산업 보고서 / 기관 자료 | McKinsey, Gartner, OECD 보고서 |
| **C** | 설문 조사 / 벤더 자료 | 기업 자체 조사, 마케팅 리포트 |
| **D** | 개념적 주장 / 도서 | 단행본, 블로그, 미발표 의견 |

### 태그 체계

- `[SOURCE_CONFIRMED]` — 출처가 확인되어 신뢰할 수 있는 주장
- `[SOURCE_VERIFICATION_REQUIRED]` — 출처 존재 가능하나 실험 실행 중 직접 확인 불가
- `[AI_INFERENCE]` — AI가 패턴에서 추론한 것으로 실증 근거 미확보
- `[HUMAN_INPUT_REQUIRED]` — 연구자가 직접 정보를 입력해야 하는 빈칸

---

## 빠른 시작 가이드

처음 이 패키지를 접하는 경우 아래 순서로 파일을 읽는 것을 권장합니다.

1. **실험 설계 이해**: `/01_protocol/experiment_protocol.md`
2. **프롬프트 확인**: `/01_protocol/method_prompts.md`
3. **채점 기준 숙지**: `/01_protocol/scoring_rubric.md`
4. **실험 결과 확인**: `/02_raw_runs/` 하위 도메인 폴더
5. **정량 분석 데이터**: `/03_extracted_tables/findings_master.csv`
6. **가설 분석 읽기**: `/05_analysis/`
7. **최종 산출물 초안**: `/06_drafts/final_deliverable_draft_v1.md`

---

## 핵심 발견 미리보기 [AI_INFERENCE]

> 주의: 아래 내용은 실험 설계 단계에서 예측된 패턴이며, 실제 실험 결과와 다를 수 있습니다. 최종 확인은 H5 체크포인트에서 연구자가 직접 수행합니다.

- **개발 도메인**: 비가역적 아키텍처 결정(예: 데이터베이스 선택, API 설계)의 특성상 방식 A와 방식 C 사이에서 가장 큰 점수 격차가 관찰될 것으로 예측됩니다. `[AI_INFERENCE]`
- **연구 도메인**: 방식 A의 출력에서 citation hallucination(존재하지 않는 논문 인용)이 재현될 가능성이 높으며, 이는 가설 α의 앵커링 효과를 더욱 강화하는 요인이 될 수 있습니다. `[AI_INFERENCE]`
- **커리어 도메인**: 정보 비대칭(지원자-채용자 간 정보 격차)이 가장 심한 도메인으로, 방식 C의 "판단 보류" 전략이 역설적으로 더 정직한 평가를 가능하게 하는 Contrarian 발견이 예상됩니다(가설 ε 관련). `[AI_INFERENCE]`

---

## 연락처 / 피드백

> `[HUMAN_INPUT_REQUIRED]` 아래 정보를 실험 참여자가 직접 기입해주세요.

- **실험 책임자**: ___________________
- **공동 연구자**: ___________________
- **소속 기관**: ___________________
- **연락 이메일**: ___________________
- **실험 시작일**: ___________________
- **예상 완료일**: ___________________
- **피드백 채널**: ___________________

---

*이 패키지는 AI-Augmented Review Contest Stage 2의 공식 실험 실행 자료입니다. 무단 배포 전 실험 책임자의 확인을 받으세요.*
