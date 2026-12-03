# R01 최종 교차 검증 라운드 — RB-20261202-01

기준 `8d9c667bc293058574bb0aa99f102aa0408d56e4`; 검토 시작 head `3141c67ed4f1416c1cc0042b22eebfe98c0fccc9`. **R01 STATIC_CROSS_REVIEW_CONDITIONAL / NOT_APPLIED**. 공통 정책 및 고정 설계 변경 없음. 팀 회신/합의 및 실제 수용 별도. 본 라운드는 네 검증 영역을 대상으로 원장과 활성 계약을 직접 읽어 대조했다. 모든 조건의 의미·실행 가능성을 증명한 전수 모델 검사는 아니다.

## A. 행동·상태 (원장 전수 참조)
- 고정 공통 `a478488e`: w05-user-stories, w05-flow-dependencies, w05-state-transition-ledger, w04-semantic-concepts 및 r03-independent-service-process-detail. 활성 trace/semantics/lifecycle/contract와 ID·overlay 범위 비교.
- 48 story, 349 action, 176 flow, 247 dependency links, 62 state transition rows / 16 axes, 48 objects. story-action 819, story-flow 340, flow-stage 444, flow-link endpoint 494, action-story 842, action trace 349, action object/state reference 1381 (plain Oxx, Oxx.field, Oxx#STxx, operation/target object를 구별), transition value references 160, transition actor 62, lifecycle-action 122, lifecycle-axis 22. 해당 참조 오류 0. 30 story overlay가 trace acceptance에 반영(US45 기존 충돌 문구는 LC 승인 내용으로 대체, 다른 29개는 기존 수용 문구와 병존); 52 action/27 flow/8 link/21 transition overlay는 고정 원장의 ID/row와 연결. 무관 범위의 기존 조건 폐기하지 않음.
- 구조 전수와 실행 조건 전수는 구별. 정상/오류 모든 조합, 개별 field scope와 실제 transition guard의 충족 가능성까지 입증하지 않았다. 이번의 선택 의미 대조는 특히 수락 직후/실행/확인 상태와 wire/store 관계, 미수락/종료/불명, 권한/관측 안전 조건이다. 신규 RB-R01-010 아래.

## B. 데이터/API 계약
- DDL CREATE TABLE 문 9개, 데이터 사전 97 field를 순서/이름/type/NOT NULL(조건부 nullable 구분) 단위로 대조, 불일치 0. 17 JSONB 필드 schema ref 존재, 309 정의 / 840 내부 ref 정상. 40 route 요청 path/query/body, success/error ref 존재. 실제 PG 문법 실행/제약 성립/정규 이관 검증 아님.
- 기존 RB-R01-004 (STATUS prior query anchor 저장 누락), 005 (W06 집계 조건), 008 (A11/A15/DB 키) 및 OG-D1/R02-001은 별도 기존 항목 그대로. 신규 RB-R01-010은 동일 상태 wire/store 형식 불일치.

## C. 구조 및 계약 연결
- 40 route / 11 AC / 5 port 식별자 중복 0; HTTP method+path 중복 0. route-story/역방향 각 196, route-UI/역방향 각 121, provider 140, TX 참조 23, TX-table 50, TX-action 189, trace-action API 156, trace-action 화면 219 모두 유효.
- AC02 own identity/transport, AC03 application, AC04 registry, AC05 preparation, AC06 evaluation, AC07 only restricted writer, AC08/09 runtime, AC10 storage, AC11 safety housekeeping를 계약에서 대조. 18 GET 모두 read, provider scope상 stored GET에서 provider I/O 금지; 7 TX 유형은 구현에서 일괄 전체 테이블 잠금/변경 의무 아님. I1~I5의 책임 및 input/output 경계는 기존 계약 유지. 새 테이블, endpoint, 컴포넌트 필요성을 발견하지 않음; 실제 최소성/중복 비용/latency/SQL load/물리 배치까지 입증 아님.

## D. 범위·안전
- 기존 환경 분리 누락 A17(RB-R01-009), 부분 수락 후 새 업무/준비 종료(RB-R01-006/007), 레슨 관리 종료·실제 파기 분리(R02-002/LC-05) 및 외부 허용 HOLD 유지. 모의 시험을 실제 사용자 성공/실제 provider 권한으로 전환하지 않음.
- 실제 schema에서 14개 집중 safety fixture 결과 14/14: 미수락 result 금지, 실행 중 확정 결과 금지, 종료 시 UNDETERMINED 금지, UNKNOWN 유지, 차단/cleanup pending/권한 DENIED에서 USABLE 금지, 인증만으로 GRANTED 금지, access 없음에 permission 금지, 불명에 값 추가/근거 없는 PRESENT 금지. 형식 검증이며 실제 권한과 증거의 정확성·실제 UI/HTTP는 별도.
- DB/운영 저장 범위·승인/근거 보호·법/백업/보존의 정확 조건은 기존 R02/R03 검증 대상.

## 신규 RB-R01-010 — DESIGN_FIX — 수락 직후 실행 결과 projection 불일치

**영향 IF-01/02/08, R02/R03/R04, W05 / WorkGoalView / Store_goal_state / ST01~04.** Store_goal_state는 phase=ACCEPTED에서 READ attempt=NOT_ATTEMPTED, outcome=UNDETERMINED, mutation 효과는 시도하지 않음/판정 미정/assessment 없음(실제 claim 예약만 가능), dispatches empty를 요구한다. WorkGoalView는 accepted=true와 전체 goal result=UNDETERMINED를 검사하지만, read_execution이나 개별 effects의 phase와 시도/판정 관계를 같은 조건으로 제한하지 않는다.

실제 baseline schema의 동일 의미 합성 READ/MUTATION 30개 케이스(phase 3종 × 5종 상태 × 2종 작업)에서 wire와 store 불일치 7건: READ-ACCEPTED-ATTEMPTED-RETURNED, READ-ACCEPTED-UNKNOWN-UNKNOWN, READ-ACCEPTED-NOT_ATTEMPTED-NOT_REACHED, MUTATION-ACCEPTED-ATTEMPTED_UNDETERMINED, MUTATION-ACCEPTED-CONFIRMED, MUTATION-ACCEPTED-UNKNOWN, MUTATION-ACCEPTED-NOT_REACHED. 예: ACCEPTED READ의 ATTEMPTED/RETURNED; ACCEPTED mutation 개별 effect의 ATTEMPTED/CONFIRMED와 assessment. 저장 shape는 거부, wire shape는 허용. 실제 product가 잘못 실행했다는 증거가 아니라 projection 형식의 검증 공백이다.

최소 변경 후보: WorkGoalView.allOf에 phase=ACCEPTED 조건으로 read_execution의 초기값 고정, effects 각 attempt/result 초기값 고정 및 assessment 금지. 기존 accepted goal의 required shape/다른 phase/result 규칙 유지. 실제 귀속 ID 및 proof와 정확 store projection은 gateway에서 검증. 경계 이동은 기존 H-001/dispatch/관측 규칙 유지. 실제 direct_step에 대한 허가도 기존 committed dispatch/fence 조건 충족 전에 표시 금지; 이번 patch에 별도 UI 상태/필드 추가하지 않음.

메모리상 후보 스키마에만 적용한 결과 30개 wire/store 비교 30/30 일치. 전체 공식 validator, actual product HTTP/DB/UI 및 실제 proof/permit 검증은 NOT_RUN. 기존 스키마나 제품 변경하지 않았으며 patch와 fixtures는 [JSON 기록](R01-CROSS-VALIDATION.json). 이 후보의 영향 계약은 팀 검토와 결함 통합 뒤 반영·공식 재실행.

## 다음 판정
R01 추가 정적 교차 검증 라운드 종료(조건부). 004~010 일괄 보완 후보, R02 의견과 나머지 R03/04/05 회신 통합 및 IF 직접 ACK. 수정본 공식 Draft 2020-12/관련 회귀 및 영향 범위 확인이 설계 확정 선행. 실제 PG/HTTP/browser/provider, H04/H05/H06, 가치 실측 등은 수용 조건으로 분리 유지. 새 결함이 필요하면 재현 가능한 구체 근거로 기록하되, 임의 추가 구조·전 범위 반복 검증을 확정 조건으로 확대하지 않는다.
