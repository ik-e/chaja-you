# 서비스 가치·평가·검증·운영 기준

## 채택된 서비스 기준 (V0.3 · 2026-12-01)

- **[서비스 기준 V0.3 — 7개 상위 기준](16-SERVICE-CRITERIA-V0.3.md)** / [정형 정본](service-criteria-v0.3.json): 현재 기준, 세부 평가·수용·개선 방향 및 기존 상세 참조. SV-W07/08의 기준선.
- [운영 기준 및 대응 정책 V0.3](17-SV-W07-OPERATIONS.md) / [정형 원본](operations-v0.3.json): 4개 공통 대응, 기존 EP/OP와 6개 목표 연결; 실제 운영/알림 비활성. SV-W08 설계 채택 완료; 실제 활성화는 별도.
- **[최종 서비스 기준 통합 검토 V0.3](18-SERVICE-CRITERIA-FINAL-REVIEW.md)**: 7개 기준·6개 목표 후보·4개 대응, 통합 적용과 검증 및 잔여 의무. R01 설계 기준선 채택 완료. SV-W09 별도 승인 대기. [검증기](validate-service-criteria-v0.3.mjs).
- **[독립 검수 후 검증 보완 V0.3.1](19-SV-VERIFICATION-FOLLOWUP.md)**: 현재 판정/적용 규칙과 검증 결과. 7개 기준·6개 목표 후보·4개 대응 불변; 상세 measurement/acceptance V0.2.1, 이전 검수 수치는 이력.
- [현재 설계 계획 및 작업 기록](08-SERVICE-CRITERIA-DESIGN-PLAN.md): 승인/후속 검증 상태.
- 상세 참조: [가치 모델](09-SV-W02-VALUE-MODEL.md), [기존 상세 기준](10-SV-W03-W04-CRITERIA.md), [측정 명세](12-SV-W05-MEASUREMENT.md), [수용 설계](14-SV-W06-ACCEPTANCE.md), [판정 검증](15-SV-W06-DECISION-REVIEW.md). V0.3에서 상위 지위와 목표 후보 재분류, 이전 원본/ID/상태 소급 변경 금지.
- 기존 30개 직접 필수 조건 및 실행 제약/제품 gate 22개 유지. 실제 목표값·운영/실행/출시 승인 없음.

## V0.1 초기 설계 및 기존 근거 (이력)

**TASK-058 · R01 독립 설계 작업 · 검토 후보 (2026-11-30).** 목적은 강사의 반복 업무 부담 감소라는 기획 의도를 실제 측정/의미 해석/운영 판단으로 연결하는 것이다. 현행 [TASK-058](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/tasks/TASK-058.json) 및 [Phase](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/human/phase-intents/PHASE-20261130-01.md)를 따른다. 기존 정책·담당자 TASK·PR·제품 코드·용어 원장 변경 없음. 기존 mock-only/P2 비활성 및 별도 구현 재개 승인 유지.

## 읽기 순서

| 문서 | AI 정본 | 내용 |
| --- | --- | --- |
| [01 근거 조사](01-RESEARCH.md) | [research.json](research.json) | 내부 10 / 외부 공식 12개 근거, 적용 및 한계 |
| [02 가치 모델](02-VALUE-MODEL.md) | [value-model.json](value-model.json) | 10개 가치 가설·원인·피처·반증 |
| [03 기준 원장](03-CRITERIA.md) | [criteria.json](criteria.json) | 24개 정량·정성·기능·품질·위험·운영 기준, 전수 검토 |
| [04 평가 절차](04-PROTOCOL.md) | [protocol.json](protocol.json) | 비교 A/B/C·11 시나리오·인터뷰·측정·종합 판정·기록 양식 |
| [05 운영 기준](05-OPERATIONS.md) | [operations.json](operations.json) | 7개 운영 대응 후보·SLO·변경 관리 |
| [06 검증 및 미결정](06-VALIDATION.md) | [validation.json](validation.json) | 정적 검사 13개, 결함주입 13개, 남은 검토 |

## 핵심 관계

```mermaid
flowchart TD
  A[기획: 사용자 문제·원인·피처] --> B[가치 가설·반증]
  B --> C[정량 관측]
  B --> D[정성 해석]
  C --> E[독립 근거와 동등 완료 검토]
  D --> E
  F[기능·품질·불변 안전 기준] --> E
  E --> G[판정과 미확인]
  G --> H[운영 기준·개선]
  H --> A
```

## 검토 순서와 변경 관리

1. R01은 가치 가설 및 평가 질문 전수 검토. 기획에서 의도한 가치와 반증 확인.
2. 각 기준의 실제 측정 가능성, 명세·용어·IF 연결, 측정 책임을 관련 owner와 확인. 팀원 작업을 다시 만들거나 소급 승인하지 않음.
3. mock pilot 측정 절차를 점검하고 실측 기준선/사용자 중요 차이를 확보한 뒤 목표값·SLO·최소 표본/기간을 사전 승인.
4. 정확 revision과 근거를 기록해 평가. 운영상 기준 미달은 영향 범위·증거·대응·종료·재검증 연결.
5. 평가/운영 결과로 가치 가설 및 설계를 개선. 이전 기준/결과 이력 보존.

안전 위반 0은 기존 방향의 연결 후보이지 관측된 성과가 아니다. 일반 정량 목표는 미확정. 조사·설계·실제 제품·실사용자·운영 판단을 각각 분리. 개인정보·원시 로그는 공개 GitHub 금지. 기존 TASK/공식 생성 인덱스 편집은 병행 작업과 충돌하지 않도록 후속 통합 검토로 남겼다.
