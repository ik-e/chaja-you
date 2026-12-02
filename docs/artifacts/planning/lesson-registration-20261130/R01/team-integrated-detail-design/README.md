# 팀 통합 상세 설계 v0.2 — 상태·동작·사용자 스토리 연결

2026-12-02 / R01. 1차 의견 반영 후보 [v0.1](https://github.com/ik-e/chaja-you/blob/a7d972fea9ee5a976ddc1ebd18d8920fe1ce7b70/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) 이후 변경 범위 검증. 팀 정본 확정·직접 ACK·제품 승인 아님.

## 활성 후보

- [공통 의미/상태/동작/스토리/흐름 반영](semantics-v02.json): 기존 공통 48개 스토리·349개 동작 검토 항목·62개 상태 전이·176개 흐름에서 직접 영향 받는 스토리 30개, 동작 48개, 흐름 21개, 상태 전이 16개, 의존 연결 8개를 정확 범위로 변경. 원래 승인된 비영향 규칙 유지. 추가 상태·동작·스토리 없음.
- [논리 계약](contract-v02.json), [추적 연결](trace-v02.json): 상태/업무/조회/삭제 변경 및 R02 차이를 반영한 활성 후보. 기존 9관계/97컬럼/40 논리 API/7 TX/11 컴포넌트/8 UI/4 패널 유지; 물리 최소성 입증 아님. 실제 DDL/교환 스키마는 v0.11 고정 참조로 유지; 다음 단계 변경 영향 검증.
- [v0.1 의견 원장](integration-v01.json) 및 [R02 추가 근거](semantics-v02.json#r02_addendum), [R04 체크리스트](R04-INTERACTION-CHECKLIST.md): R02 TASK-060 96ed659/PR 댓글; 9678102의 26/26 재실행은 R02 보고, 본 단계 시험 아님.

## 발견 및 처리

| 항목 | 해결 방향 |
|---|---|
| 삭제 수락 전 기존 업무 종료 요구 | LESSON_RETIRE만 예외: 정확 승인·참조 보호 검증 후 기존 업무 유지, K-005/K-024 동일 원자 경계. 계정·연결 해제 그대로. |
| FAILED 목표 내 미확인 효과 | 목표와 개별 효과 독립. 종료 FAILED/CONFIRMED의 exact unresolved effect는 별도 안전 READ 후보(H06), J-017은 원래 UNKNOWN 목표만 판정 변경. |
| 삭제 이후 조회 | 활성 OWN 계정의 정확 이전 업무 조회 유지, 새 읽기 필요 시 target-only prior effect/query, 레슨 관리 재생성 금지. A17 범위 부족 시 명시적 Problem, 가짜 0건/완료 금지. |
| 30일 조건 | 모든 수락 종료와 열린 원래 목표/효과 해소 또는 안내 전달 확인, 삭제 수락 이후 시작; 실제 파기·안전 fence·키 기록 독립. |
| R02 신규 token/legacy NULL | 새 저장 필수 1~64, legacy 이관 후 실제 저장 채움; native NULL 허용 아님. |
| R02 닫힌 초안 | 실제 has_open_draft=false/edit_id=null 및 기준 버전, 사용자 작성분 보호. |
| R02 복수 크몽 대상 | owner/lesson/account/target/binding/field 별 정확 근거, A/B 분리. |
| 60분 안내/화면 증거 | 기존 안내 계약 유지, 체크리스트 20→25건, R02 5장면 연결. |

## 이번 검증

- 실행된 의미 모형 45/45, 원본 및 참조 검사 20/20 통과([결과](semantics-v02.json#verification), [모형 재현 스크립트](check-v02.cjs)). 원본 48/349/62/176 대조 및 명시 변경 참조 검사; 전체 경로 도달 가능/완전한 의미 검증 아님.
- 실제 제품 PG/HTTP/browser/provider 시험 0건. R02 26/26 및 v0.1 64/64, v0.11 1286/1286는 별도 과거 범위이며 합산하지 않음. 신규 실제 파기/외부 실행 승인 없음.

## 다음 단계

논리·물리 데이터와 교환 계약: same-row key patch/CAS, 정확 대상 연결, legacy token 이관, 기존 작업-레슨 관계, 승인 고정본/참조 보호·삭제 경합, 보존 근거의 정확 표현/폐기 독립성. 필요하면 구조 보완(기존 9관계 수에 얽매이지 않음). R01 정책 최종 결정과 직접 IF ACK/실제 PG/HTTP/browser/플랫폼은 별도 gate. H04/H06 및 모든 미해결 HOLD 유지. R04 브라우저 결과 대기 중에도 다른 설계 계속 진행.
