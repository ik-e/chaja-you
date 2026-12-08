# 찾아you · 멀티 에이전트 협업 아키텍처 설계서 — 후보

> DLV-07 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

## 1. 협업 목표

강사의 반복 등록 부담을 줄이되 정확한 입력·권한·결과를 유지한다. 모든 시스템 모듈을 AI 에이전트로 명명하지 않는다. 확정된 논리 책임과 선택적 AI 역할 분리 후보를 구별한다.

```mermaid
flowchart LR
 U[강사] --> UI[웹 UI]
 UI --> API[백엔드 API / 요청 처리]
 API --> I[계정 · 인증 · 권한]
 API --> L[레슨 · 자료]
 API --> T[작업 처리 · 판정 · 기록]
 I --> DB[(PostgreSQL)]
 L --> DB
 T --> DB
 T --> PREP[AI 정보 추출 · 규칙 검증]
 PREP --> RULE[플랫폼 규칙]
 T --> EX[격리 실행환경 · 플랫폼 어댑터]
 I -. 승인된 비밀 저장 후보 .-> S[(격리 인증 저장소)]
 S -. 제한 복원 후보 .-> EX
 EX --> M[모의 외부 플랫폼]
 EX --> O[독립 관측]
 O --> T
```

그림은 목표 논리 구조다. 기존 서버 임시 인증·모의 실행은 재사용 대상, Google SSO 및 서버 인증 장기 보존 경로는 구현·검증 전 후보. 프론트엔드/백엔드/DB/런타임의 실제 운영 배포는 미검증.

| 역할 | 판단/입력/출력 | 권한과 책임 |
| --- | --- | --- |
| 정보 추출·변환 AI | 원본+규칙 → 사실 후보·문안·근거 | 원본/DB/외부 효과 직접 변경 금지 |
| 독립 검토 역할 후보 | 후보+원문+규칙 → 이슈·제한 보정 후보 | 실제 모델 독립성/추가 효과 검증 전 후보 |
| 결정적 검증 코드 | 사실/가격/제약/권리 대조 → ready 또는 문제 | 업무 기준·정확한 결과 소유 |
| 요청/작업 처리 코드 | 독립 요청·승인·조건 → 실행권·작업 결과 | 정확 승인, 효과 보호 |
| 플랫폼 어댑터/실행환경 | 승인된 값+인증 → 결과/관측 | 범위 내 외부 효과, 임의 확대 금지 |

## 2. 세 협업 시나리오

| 사례 | 전달·판단 | 실패와 종료 | 검증 |
| --- | --- | --- | --- |
| 정상 등록 준비 | 추출 후보 → 규칙 검증 → ready 준비 END | 확정된 준비값 반환 후 종료; 실제 외부 변경은 별도 승인 | 동일 원본·필드·준비값 일치 |
| 가격 단위 또는 자료 충돌 | AI 후보 → 검증 이슈 → 근거 내 제한 보정 또는 질문 | 근거 부족/충돌은 질문 후 종료; 새 보완 요청 | 임의 가격 생성 0, 동일 기준 A/B |
| 모의 등록과 결과 확인 | 정확 승인 → 결정적 실행권 → 어댑터 → 독립 관측 | 접수 불명은 추가 쓰기 차단; 자동 재실행 금지 | 동일 목표의 단일 효과 및 별도 관측 |

메시지/도구 입력은 03 및 IO v04와 일치시키며 현재 모델을 추가로 호출할 실익·비용·품질·실패 격리 검증이 있어야 새 AI 역할을 채택한다. 12/11 제출 목표. 실제 다중 AI 협업·효과 측정 및 강사 최신 PPT 상세 양식 최종 점검 전.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
