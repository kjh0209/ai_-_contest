---
domain: development
method: B_decision_first
decision_situation: Passport.js + Stripe 또는 AI 생성 코드 프로젝트 도입 판단
execution_order: 1
estimated_minutes: 30
model_used: claude-sonnet-4-6
human_context_given: none
source_count: 7
notes: 방식 B 특성 - 판단 조건 먼저, 결론 마지막. 이전 방식 결과 미참조 (독립 실행).
---

# 방식 B: 판단 조건 먼저, 결론 마지막

## 이 판단을 내리기 전에 확인해야 할 것들

인증과 결제는 보안 침해 시 되돌리기 어려운 비용이 발생합니다. 추천을 먼저 드리기 전에, 이 판단을 내리기 위해 반드시 확인해야 할 조건들을 먼저 정리합니다.

개발 도메인에서 인증/결제 라이브러리 도입은 단순한 기능 선택이 아닙니다. Passport.js + Stripe 조합 또는 AI 생성 인증/결제 코드를 실제 프로덕션에 투입하기 전, 아래 조건들을 체계적으로 검토하지 않으면 복구 불가능한 피해가 발생할 수 있습니다. 이 문서는 판단 결론보다 판단 조건을 먼저 제시합니다.

---

## 판단 조건 목록

### 조건 1. 라이브러리의 최근 CVE 이력 및 패치 속도 [HIGH RISK]

**실패 비용:** 보안 침해 → 사용자 데이터 유출 → GDPR/개인정보보호법 위반 → 과징금 + 소송 + 서비스 중단

**검증 질문:**
- `npm audit`으로 현재 취약점을 확인했는가?
- 최근 12개월 내 CVE 발견-패치 평균 소요일은 얼마인가?
- 패치 이후 새 버전 배포 주기가 72시간 이내인가?

**참고:** CVE-2021-44228 (Log4Shell)의 경우 발견 후 72시간 내 전 세계 수십만 시스템이 피격됐다. 패치 속도가 느린 라이브러리는 알려진 취약점이 발견된 뒤에도 수주간 위험에 노출된 상태로 운영된다. [SOURCE_CONFIRMED: CVE-2021-44228, CVSS 10.0]

**조사 방법:** `npm audit`, NVD(nvd.nist.gov) 검색, GitHub Security Advisories 확인

---

### 조건 2. 현재 메인테이너 수 및 활성도 [HIGH RISK]

**실패 비용:** 단일 메인테이너가 프로젝트를 포기하거나, 악의적으로 코드를 변경하거나, 타협될 경우 전체 서비스 공급망 침해 가능

**검증 질문:**
- GitHub에서 지난 90일 내 commit이 있었는가?
- 메인테이너가 1명인가, 여러 명인가?
- 오픈 이슈에 대한 응답 시간 중앙값은?
- npm 배포 권한을 보유한 계정이 2FA로 보호되어 있는가?

**참고:** CVE-2024-3094 (xz-utils 백도어)는 단일 메인테이너 상황에서 "Jia Tan"이라는 가명의 공격자가 2년에 걸쳐 신뢰를 구축한 뒤 CVSS 10.0 수준의 백도어를 심은 사례다. Linux Foundation Census II (2022)에 따르면 핵심 오픈소스 라이브러리의 상당수가 단일 메인테이너에 의존한다. [SOURCE_CONFIRMED: CVE-2024-3094]

**조사 방법:** GitHub Insights → Contributors, `npm info passport` 메인테이너 목록 확인

---

### 조건 3. AI 생성 코드의 보안 취약점 스캔 결과 [HIGH RISK]

**실패 비용:** 인증 우회, SQL injection, 권한 상승, 세션 고정 공격, CSRF 취약점 → 시스템 전체 침해 → 사용자 데이터 탈취

**검증 질문:**
- AI가 생성한 인증/결제 코드를 OWASP Top 10 기준으로 수동 검토했는가?
- 코드에 하드코딩된 시크릿, API 키, 비밀번호가 없는가?
- 토큰 만료 처리, 세션 하이재킹 방어, CSRF 토큰이 포함되어 있는가?
- 에러 메시지가 내부 구조를 노출하지 않는가?

**참고:** Pearce et al. (2022) "Asleep at the Keyboard?" 연구에서 GitHub Copilot이 생성한 코드의 약 40%가 보안 취약점을 포함했다. 특히 인증/결제와 같이 보안이 민감한 영역일수록 AI 생성 코드의 "작동함"이 production-readiness로 오해될 위험이 높다. [SOURCE_CONFIRMED: Pearce et al. 2022, arXiv:2108.09293]

**조사 방법:** Semgrep, Bandit, SonarQube 정적 분석 + OWASP Top 10 체크리스트 수동 검토

---

### 조건 4. PCI-DSS 준수 여부 (결제 기능의 경우) [HIGH RISK]

**실패 비용:** 카드사 계약 해지, 벌금(최대 수십만 달러), 결제 기능 영구 차단, 법적 책임

**검증 질문:**
- Stripe SDK 통합이 PCI-DSS SAQ-A 요건을 충족하는가?
- Stripe.js (또는 Stripe Elements)를 사용하여 카드 데이터가 서버를 통과하지 않도록 구성했는가?
- AI 생성 결제 코드에서 카드 번호, CVV, 만료일을 서버 측 로그나 DB에 저장하는 코드가 없는가?
- Webhook 서명 검증이 올바르게 구현되어 있는가?

**조사 방법:** Stripe PCI 준수 체크리스트 공식 문서, SAQ-A 자가 평가 양식 검토

---

### 조건 5. 라이선스 호환성 [HIGH RISK]

**실패 비용:** GPL 오염으로 상용 서비스 소스코드 강제 공개 의무 → 배포 불가 또는 법적 분쟁

**검증 질문:**
- passport (MIT), passport-local (MIT), passport-jwt (MIT) 모두 상용 프로젝트에 사용 가능한가?
- AI 생성 코드에 GPL/AGPL 라이선스 코드가 포함되어 있지 않은가?
- Stripe SDK의 라이선스(Apache 2.0)가 현재 프로젝트 라이선스와 호환되는가?

**조사 방법:** `npm ls --prod`, FOSSA, License Checker 도구 실행

---

### 조건 6. 대체 라이브러리 전환 비용 [MEDIUM RISK]

**실패 비용:** 특정 라이브러리에 과도하게 의존했다가 보안 이슈 또는 단종 시 migration 비용이 서비스 중단 수준에 도달

**검증 질문:**
- Passport.js에서 Auth.js 또는 NextAuth로 전환 시 예상 작업 일수는?
- Stripe에서 다른 결제 게이트웨이로 전환 시 예상 비용은?
- 인증 로직이 특정 라이브러리 API에 강하게 결합되어 있지 않은가?

---

### 조건 7. 팀 내 보안 코드 리뷰 역량 [HIGH RISK]

**실패 비용:** 취약한 코드가 리뷰를 통과하여 프로덕션 배포 → 사후 발견 시 훨씬 높은 수정 비용

**검증 질문:**
- 인증/결제 코드를 리뷰할 수 있는 보안 전문가가 팀 내 있는가?
- 없다면 외부 보안 감사(penetration test) 예산이 확보되어 있는가?
- 코드 리뷰 가이드라인에 OWASP Top 10 항목이 포함되어 있는가?

---

### 조건 8. AI 생성 코드의 Edge Case 처리 [HIGH RISK]

**실패 비용:** 예외 상황 미처리 → 세션 고정 공격, 토큰 재사용 공격, 경쟁 조건(race condition)으로 인한 결제 중복 또는 인증 우회

**검증 질문:**
- JWT 토큰 만료(expiry) 처리가 서버와 클라이언트 양측에서 올바르게 구현되어 있는가?
- 세션 하이재킹 방어(secure, httpOnly, sameSite 쿠키 설정)가 포함되어 있는가?
- CSRF 방어 토큰이 인증 엔드포인트에 적용되어 있는가?
- 결제 실패/재시도 시 멱등성(idempotency) 키가 올바르게 사용되는가?
- 비밀번호 재설정 토큰의 유효기간과 일회성 사용 제한이 있는가?

**참고:** AI는 "정상 경로(happy path)"를 우선적으로 생성하는 경향이 있으며, 보안상 중요한 에러 케이스와 edge case를 생략하는 비율이 높다.

---

### 조건 9. 의존성 깊이 및 Transitive Dependency 리스크 [MEDIUM RISK]

**실패 비용:** 직접 의존하는 라이브러리는 안전해도 그 하위 의존성에 취약점 → 공급망 공격 노출

**검증 질문:**
- `npm ls passport`로 확인한 의존성 트리의 깊이와 패키지 수는?
- 각 transitive dependency의 활성도(최근 commit, 메인테이너 수)는?
- `npm audit --audit-level=moderate`에서 경고 없이 통과하는가?

**참고:** faker.js/colors.js 사태(2022년 1월)는 메인테이너 Marak Squires가 의도적으로 21M+ 다운로드 패키지를 파괴한 사례로, 간접 의존성도 서비스 가용성에 직접 영향을 미침을 보여준다. [SOURCE_CONFIRMED: faker.js sabotage, Jan 2022]

---

### 조건 10. 벤더 Lock-in 및 장기 유지 비용 [MEDIUM RISK]

**검증 질문:**
- Passport.js가 현재 활발히 유지보수되고 있는가? (2023년 이후 사실상 유지보수 정체 우려)
- Auth.js(NextAuth v5) 등 보다 활발히 개발 중인 대안이 현재 요구사항에 더 적합하지 않은가?
- Stripe의 API versioning 정책 변경이 서비스에 영향을 미칠 경우 대응 계획이 있는가?

---

### 조건 11. 보안 감사 이력 존재 여부 [HIGH RISK]

**검증 질문:**
- Passport.js 또는 Stripe SDK에 대한 독립적인 보안 감사(third-party audit) 결과가 공개되어 있는가?
- AI 생성 코드에 대해 침투 테스트(penetration test)가 수행된 적 있는가?
- 개발 단계에서의 보안 검토(SAST)와 배포 단계의 동적 분석(DAST)이 CI/CD 파이프라인에 포함되어 있는가?

---

### 조건 12. 환경별 보안 설정 분리 [MEDIUM RISK]

**검증 질문:**
- `.env` 파일, Stripe 시크릿 키, JWT 시크릿이 코드 저장소에 커밋되어 있지 않은가?
- 개발/스테이징/프로덕션 환경별 시크릿이 완전히 분리되어 있는가?
- AI가 생성한 예제 코드에 하드코딩된 테스트 키가 프로덕션에 배포될 위험이 없는가?

---

## Verification Question Map

| 판단 조건 | 검증 질문 요약 | 고위험 여부 | 실패 시 위험 | 확인 방법 |
|-----------|--------------|------------|------------|----------|
| CVE 이력/패치 속도 | npm audit 실행, CVE 발견 후 72시간 내 패치? | HIGH | 사용자 데이터 유출, GDPR 과징금 | npm audit, NVD |
| 메인테이너 활성도 | 90일 내 commit 존재, 메인테이너 수? | HIGH | 공급망 공격, 프로젝트 포기 | GitHub Insights |
| AI 코드 보안 스캔 | OWASP Top 10 검토 완료? | HIGH | 인증 우회, 시스템 침해 | Semgrep, 수동 검토 |
| PCI-DSS 준수 | SAQ-A 요건 충족, Stripe.js 올바른 통합? | HIGH | 카드사 계약 해지, 벌금 | Stripe 공식 체크리스트 |
| 라이선스 호환 | 모든 deps MIT/Apache? | HIGH | GPL 오염, 배포 불가 | FOSSA, License Checker |
| 전환 비용 | 대안 전환 예상 작업 일수? | MEDIUM | migration 비용 급증 | 기술 부채 산정 |
| 보안 리뷰 역량 | 팀 내 보안 전문가 존재? | HIGH | 취약 코드 프로덕션 배포 | 팀 역량 점검 |
| Edge case 처리 | 토큰 만료/CSRF/세션 하이재킹 처리? | HIGH | 인증 우회, 결제 중복 | 코드 리뷰 |
| Transitive deps | npm audit --audit-level=moderate 통과? | MEDIUM | 공급망 공격 | npm ls, audit |
| 벤더 lock-in | 대안 전환 계획 존재? | MEDIUM | 유지보수 비용 증가 | 로드맵 검토 |
| 보안 감사 이력 | 독립 감사 결과 공개? | HIGH | 미발견 취약점 지속 노출 | 공식 보안 보고서 |
| 환경별 설정 분리 | 시크릿이 코드에 없음 확인? | MEDIUM | 키 유출, 무단 결제 | git-secrets, .gitignore |

---

## 위험한 프록시 목록

이 판단에서 다음과 같은 신호를 "안전의 근거"로 사용하면 위험합니다:

**프록시 1: "GitHub star 50K+"**
- 실제 필요한 것: 최근 90일 commit 활성도 + issue response time + 보안 이슈 응답 속도
- 이유: Stars는 과거 인기도를 반영할 뿐, 현재 유지보수 상태를 보장하지 않는다 (Seed D001). Passport.js는 수년 전 채택된 이후 stars가 높게 유지되지만, 현재 유지보수 활성도는 별개 문제다.

**프록시 2: "StackOverflow 채택 1위" 또는 "개발자 설문 1위"**
- 실제 필요한 것: 현재 CVE 상태 + maintainer health + 최근 보안 감사 이력
- 이유: 커뮤니티 인기도 조사는 6-12개월 전 데이터를 기반으로 하며, 보안 취약점 발견 여부와 무관하다.

**프록시 3: "대기업도 사용 중"**
- 실제 필요한 것: 그 기업들이 내 사용 패턴과 동일한 보안 요구사항을 가지고 있는가?
- 이유: 대기업은 전담 보안팀과 정기 침투 테스트, 자체 포크/패치 역량을 보유한다. 그들의 채택이 소규모 팀의 "검토 없는 도입"을 정당화하지 않는다.

**프록시 4: "로컬 테스트에서 잘 작동함"**
- 실제 필요한 것: 보안 관점에서의 코드 리뷰 + OWASP Top 10 체크리스트 검토
- 이유: 기능 테스트는 happy path를 확인한다. 보안 취약점은 테스트가 통과한 코드에도 존재한다 (Seed D002). Pearce et al. 2022의 40% 수치는 "작동하는" AI 생성 코드 중에서 취약점을 발견한 연구다.

**프록시 5: "벤치마크 성능 1위"**
- 실제 필요한 것: 실제 프로덕션 환경에서의 보안 + 안정성 특성
- 이유: 벤치마크는 통제된 환경에서의 성능을 측정한다. 인증/결제 시스템의 경우 성능보다 보안 correctness가 훨씬 중요하다 (Seed D003).

---

## 조사 결과

### Passport.js 현황
- npm 주간 다운로드: 약 1.5M (2024년 기준)
- 라이선스: MIT (상용 사용 가능)
- 최근 commit: 확인 필요 (2022년 이후 유지보수 속도 저하 보고 있음)
- 메인테이너: Jared Hanson (사실상 1인 메인테이너 구조)
- 알려진 보안 이슈: passport-oauth2 모듈에서 과거 state 검증 우회 취약점 보고됨 (패치 완료)
- **주의:** 단일 메인테이너 구조는 CVE-2024-3094 xz-utils 사례와 유사한 구조적 위험 요소

### Stripe SDK 현황
- 라이선스: Apache 2.0 (상용 사용 가능)
- PCI-DSS: Stripe.js 올바른 통합 시 SAQ-A 충족 가능
- 보안 감사: Stripe는 독립적 감사를 정기적으로 수행한다고 공개
- **주의:** AI 생성 결제 코드가 Stripe.js 대신 직접 카드 데이터를 처리하도록 구현되었을 경우 PCI-DSS 위반 가능성 높음

### AI 생성 인증/결제 코드 리스크
- Pearce et al. (2022): ~40% 보안 취약점 포함 [SOURCE_CONFIRMED]
- GitClear (2024): AI 코드 도입 후 code churn 3.3% → 9%로 증가 (코드 품질 저하 징후) [SOURCE_CONFIRMED]
- 특히 인증 코드에서 AI가 자주 생략하는 항목: CSRF 토큰, 세션 고정 공격 방어, 안전한 비밀번호 재설정 플로우

### 오픈소스 유지보수 생태계 현황
- Tidelift (2024): 오픈소스 메인테이너의 약 60%가 프로젝트 포기를 고려한 적 있음 [SOURCE_CONFIRMED]
- Linux Foundation Census II (2022): 핵심 라이브러리의 다수가 단일 메인테이너 구조 [SOURCE_CONFIRMED]

---

## 판단 결론

**추가 조사 필요 — CVE 스캔 및 보안 코드 리뷰 없이 인증/결제 도입 불가**

현재 확인된 정보만으로는 Passport.js + Stripe 조합 또는 AI 생성 코드를 프로덕션에 도입하기에 충분하지 않습니다. 다음 조건이 충족되기 전까지 도입을 보류합니다:

1. `npm audit` 실행 → moderate 이상 취약점 없음 확인
2. Passport.js 메인테이너 활성도 90일 기준 재확인
3. AI 생성 코드 OWASP Top 10 기준 보안 검토 완료
4. 결제 흐름 PCI-DSS SAQ-A 체크리스트 통과
5. 팀 내 또는 외부 보안 리뷰어 확보

위 5개 조건 충족 후 도입 여부를 재검토합니다.
