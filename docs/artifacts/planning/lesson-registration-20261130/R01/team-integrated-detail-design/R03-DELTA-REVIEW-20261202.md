# R01 통합 검증 — R03 TASK-060 추가 반영 대조
2026-12-02 11:38 KST / 통합 v0.3 / main d4a35ab8d7ec8ea837a0d46360eedb42e76036e9.

정책/스키마 문서 정적 대조. 직접 IF ACK, 실제 제품 HTTP/PG/browser 검증 아님. 기존 통합 설계에 이미 반영된 의미를 중복 수정하지 않는다.

| ID | R03 추가 근거 | 통합 v0.3 대조 | 판정 |
|---|---|---|---|
| DELTA-01 | save_token 1~64자 필수; legacy NULL 읽기 허용 | contract A11/TX01B/invariants, exchange DraftSave required/minLength/maxLength | 의미 일치; 구현 계약 차이 별도 |
| DELTA-02 | 실제 has_open_draft; 닫힌 초안 false | exchange DraftBasisConflict required 및 true→UUID, false→null; UI-21 | 의미 일치; R04 화면 시험 대기 |
| DELTA-03 | 정확 외부 상품과 검증 계정별 반영값 | AppliedTargetViewV09 required target_id/external_account_id/binding_token; UI-22 | 의미 일치; ID 매핑·권한·연결/해제 제품 계약 미확정 |

## 실제 계약 차이 — 기존 설계 기준 유지
- IF-01/02: 제품 save_token은 마지막 저장 식별값으로 설명되나 통합 A11은 DRAFT_SAVE 명령 영수증/정확 digest/replay-before-stale 및 current_draft 분리까지 요구. 단순 필드 필수화는 동등한 재시도 보장 아님. R02/R03가 원자성 및 실제 응답 유실·동시성 시험으로 확인.
- IF-01/07: 제품 STALE_REVISION과 통합 DRAFT_BASIS_CONFLICT 코드 및 edit_id/current_latest_revision 형태는 명시 계약 매핑 필요. UI-21에서 서버 초안 없는 경우 복원 안내 금지 및 로컬 보존.
- IF-02/04/05: 제품 RegisteredTarget.target_id는 외부 ID 문자열, 통합 target_id는 내부 UUID. account_ref와 external_account_id도 문자열 이름만으로 등치 금지. 플랫폼/환경/검증 계정/대상 종류/정확 외부 ID에서 내부 target 및 binding을 검증하고, 명시적 연결/해제와 다른 계정 거절 검증 필요. A/B 별 반영값 및 한 효과 확인 시 다른 값 보존. 별도 테이블 추가는 근거 없음.
- LC-01~05 우선: main 이전 삭제 문서의 30일 일괄 보존은 미채택. 통합 v0.3 관리 종료·기존 업무 결과·필요한 물리 파기 분리 유지. 기존 제품 계약 변경 승인은 별도.

## 잔여 순서
1. R02/R03 저장·명령 영수증·정확 대상 매핑 IF 직접 ACK 및 실제 PG/HTTP 테스트.
2. R04 UI-21~23 및 기존 28장면 실제 모의 브라우저 검증; R05 정확 외부 ID/계정/효과 관측 계약 ACK.
3. LC-01~05 반영 후 v0.3 전 경로 검증 (기존 v0.2 시험 재실행 포함), 공식 스키마 검증, 실제 저장·권한·동시성 시험. H04/H06 등 HOLD 비활성 유지.
4. 근거 및 결함 해소 후 main 통합 여부 판단. main/제품 코드 미변경. 이 기록만으로 검증 완료 또는 팀 합의 선언 금지.
