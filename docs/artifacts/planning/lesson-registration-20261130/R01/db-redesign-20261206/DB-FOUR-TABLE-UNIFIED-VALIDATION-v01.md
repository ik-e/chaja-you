# 4개 테이블 통합 검증 — REQUEST/WORK/EVENT (2026-12-08)

상태: 독립 설계 후보 / SQLite 구조·트랜잭션 검증 / 실제 PostgreSQL 미실행 / 팀 미채택.
기준 [7489120b39](https://github.com/ik-e/chaja-you/tree/7489120b399383267d68aaa36cd2ce9e3772bea2). 기존 4/6/9/20개 후보를 삭제하지 않는다. 직전 5개안은 로컬 검토 및 원격 반영 실패 기록이 있으며 이 문서는 존재하지 않는 원격 산출물을 참조하지 않는다.

## 사용자 방향과 작성자 선택

R01: 테이블 분리의 필요성을 데이터의 독립 식별·관계·실질적 무결성/수명 요구로 판단하고, 트랜잭션 및 작업 순서로 해결되는 조건을 분리 근거로 삼지 않는다. operations와 operation_records의 통합 가능성 검증을 요청했다. 본 검증은 4개안을 확정하거나 팀 적용을 승인받은 것이 아니다.

작성자 선택: accounts, lessons, platforms, operations 4개 실제 테이블. operations.kind=REQUEST/WORK/EVENT. 같은 행으로 상태와 사건 배열을 섞기보다 독립적으로 식별 가능한 행으로 구분. EVENT.event_type=REQUEST/APPROVAL/START/END, 일반 변경/삭제 금지. REQUEST는 정확 의미/멱등 키/receipt, WORK는 목표/고정 입력/시도/관측/열린 효과/판정·반영, EVENT는 실제 발생 사실. 논리 책임과 저장 테이블은 독립. 개별 사건의 필수 참조는 control_id, start_id, approval_id와 동일 scope/종류 복합 FK 및 사건 타입 검증, 부가 관련 사건 목록은 서비스 검증. REQUEST에는 WORK 0..N, 사전 계정 scope는 REQUEST/EVENT 가능; 인증 전 WORK 금지. 운영 사건은 제어 정본이 아니다. 제어 행이 없는 사건도 표현한다. 사건 payload에는 실제 사건만, 동일 불변 요청 정보는 참조 가능; 역사적 종료 관측값과 현재 판정은 의미가 달라 둘 다 필요할 수 있음.

## 실제 시험

SQLite 3.46.1 파일 기반 임시 DB, 별도 연결, BEGIN IMMEDIATE. 38/38 단일 실행 통과; 새 DB로 30회 반복: 30/30 성공, 1,140/1,140 검사, 두 경쟁 검사/회 총 60/60. 이는 단순 정적/합성 모델이 아닌 실제 SQLite SQL 및 트랜잭션 실행이지만 외부 효과와 scope/approval은 합성 fixture. PostgreSQL 서버/클라이언트/psycopg 부재. PostgreSQL 0/14, 실제 외부 실행 0.
 
| ID | 확인 범위 |
|---|---|
| V01 | 실제 4개 테이블 catalog 확인 |
| V02–V05 | 내부 요청 단독, 동일 키 재응답, 다른 내용 충돌, 사전 계정 요청/기록 |
| V06–V11 | 요청 1:N, 불변 입력 참조, 부모/소유/레슨/기록 범위 |
| V12–V16 | 정확 START 연결, 사건 불변, 독립 사건/승인, 관련 사건, 참조 보호 |
| V17–V19 | 요청·작업·사건·레슨 원자 롤백, receipt 불변, 미수락 요청 실행 차단 |
| V20–V22 | 두 연결의 실제 경쟁, UNKNOWN 보호 유지, 다른 플랫폼 진행 |
| V23–V27 | 같은 작업의 과거 기록과 최신 판정 독립, 반영 실패, 고정 입력, 자료 보호, 3본 독립 |
| V28–V32 | 중복 요청 경쟁, 범위 제한, 종료 차단, 사건 상태 구분, FK 검사 |
| V33–V38 | 비겹침 진행, wildcard 겹침 차단, 잘못된 사건 참조, 기록 실패 독립, 승인값 불일치/잘못된 승인 종류 차단 |

두 DB 연결에서 동일 내부 요청 키 경쟁은 신규 1, 기존 결과 1. 다른 내부 계정이 공유하는 같은 실제 외부 identity/scope 보호 경쟁은 획득 1, 차단 1. UNKNOWN 상태에서도 열린 보호 유지; 비겹침 scope는 진행. 이 테스트는 SQLite 전역 writer lock과 합성 범위 비교의 검증이며 PG row/advisory lock의 성능·안전성 또는 실제 브라우저 진입 fencing을 입증하지 않는다. 미수락 부모의 WORK는 raw SQL로 삽입 가능하나 claim 트랜잭션에서 거부한다. 같은 identity의 보호는 인덱스 자체의 배제 제약이 아니라 정해진 트랜잭션의 lock→최신 상태 확인→예약 순서에서 보장한다. 직접 SQL이 서비스 guard를 우회할 수 있으므로 쓰기 권한 및 transaction 경계 구현 필요.

### 시험 산출물 무결성
실제 로컬 재현 파일은 사용자에게 별도 ZIP으로 제공한다. 이 GitHub 문서에는 해당 파일의 SHA-256만 기록한다(시험 코드와 DDL의 원격 업로드는 이번 커밋에 포함하지 않음).
- schema.sql: a1538bb2186fc5eb0f27bf07c4822476bd1a1bf1466c646fccc8fb9f0d9ea7ca
- probe.py: 7b75d0906349d38ad00dd9dca1f0d383a92cb771efeabb742f59f7b556fdd3a3
- results.json: 8a9c784d41ad392a467fe937c1b94c861f59190e18e21db3985ee8145c98a011
- repeat-results.json: ada4011d8f9a6a0af93b74553ccf972fafd553ee402febd20792a2b3453586bb
- four_table_validation.zip: 3f984d02c8f108b875884c192e7d3179d852249de29846e9bc2df6961db2d71d
재현: ZIP 추출 후 `python probe.py`. SQLite 스키마는 최소 관계 검증용이며 accounts 8/lessons 9/platforms 6/operations 38(생성 컬럼 포함) 컬럼으로 최종 필드 최소성을 의미하지 않는다.

## 기존 논리 데이터/CRUD의 위치 보존

고정 [기존 41/59 CRUD 원본](https://github.com/ik-e/chaja-you/blob/7489120b399383267d68aaa36cd2ce9e3772bea2/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/db-four-core-comparison-v01.json) (blob 52b631ec177fe17a2aafaab909a3a826c2f28170)에서 41/41 단위 및 59/59 동작의 모든 CRUD 참조 ID를 대조. 아래는 이전 위치를 새 논리 행 타입에 대응한 것으로 **논리 위치 매핑**이며 실제 프로토타입이 모든 필드 및 257분기를 구현하거나 검증했다는 의미가 아니다. 정확 컬럼 이름/보존 및 정책은 후속 P03에서 정제.
 
| 데이터 ID | 의미 | 논리 저장 위치 |
|---|---|---|
| A01 | 계정 식별 | accounts.identity_issuer/identity_subject/id |
| A02 | 계정 이용 상태 | accounts.status/retired_at |
| A03 | 서비스 설정 | accounts.settings |
| A04 | 외부 계정 연결 | accounts.external_connections[connection_ref] |
| A05 | 최초 이용 자격 근거 | accounts.onboarding_condition_ref/onboarding_record_id; operations[EVENT] |
| A06 | Google 인증 시도 | TEMP_AUTH: Google attempt |
| A07 | 서비스 세션 | TEMP_AUTH: service session |
| A08 | 재인증 충족 근거 | TEMP_AUTH: exact reauthentication proof |
| A09 | 외부 인증 시도/확인 | accounts.access_contexts[access_ref].verification (only required normalized facts); TEMP_AUTH: attempts |
| A10 | 제한 외부 접근 | accounts.access_contexts[access_ref] |
| A11 | 인증 보존·전달 및 폐기 사실 | accounts.access_contexts[access_ref].lifecycle_facts (approved preservation/transfer/cleanup only) |
| A12 | 외부 인증 비밀·세션 실물 | ISOLATED_RUNTIME: secret/session material |
| A13 | 제시된 권한 조건 | accounts.authority_decisions[condition_ref].condition (persist only necessary); TEMP_AUTH: undecided condition if not needed durably |
| A14 | 실제 권한 결정 | accounts.authority_decisions[condition_ref].decision (immutable); operations[EVENT]: necessary APPROVAL evidence only |
| A15 | 권한 종료·제한 근거 | accounts.authority_decisions[condition_ref].limitations/end_facts |
| L01 | 레슨 식별·소유·이용 상태 | lessons.id/account_id/status/retired_at |
| L02 | 편집본 내용·변경 기준 | lessons.draft_content/draft_token/draft_base_latest_token |
| L03 | 최신본 내용·변경 기준 | lessons.latest_content/latest_token |
| L04 | 레슨 자료 식별·내용 참조 | lessons.materials[material_id]; OBJECT_STORE: immutable blob |
| L05 | 저장본별 자료 참조 | lessons.draft_content.material_refs; lessons.latest_content.material_refs |
| L06 | 외부 등록물 관리 관계 | lessons.applied[binding_ref].relation |
| L07 | 대상별 확인된 반영 사실 | lessons.applied[binding_ref].facts |
| T01 | 명령 식별·의미 비교 | operations[REQUEST].owner or preaccount_ref/operation/request_key/request_semantics/status |
| T02 | 명령 처리 결과(receipt) | operations[REQUEST].receipt/resolved_at/result_account_id |
| T03 | 수락된 작업 목표 | operations[WORK].id/account_id/lesson_id/operation/target/external identity |
| T04 | 고정된 실행 입력·승인 근거 | operations[WORK].frozen_input/profile_ref/profile_sha256 (approval/material refs) |
| T05 | 작업의 필요한 진행 사실 | operations[WORK].phase/wait_reason/accepted_at/started_at/ended_at |
| T06 | 실행 시도·claim·진입 근거 | operations[WORK].attempts[attempt_ref] |
| T07 | 겹치는 외부 효과 보호 | operations[WORK].open_effects (canonical scope; identity-wide transaction gate) |
| T08 | 정규 관측·효과 근거 | operations[WORK].observations[observation_ref] if goal/attempt evidence; accounts.external_connections/access_contexts or lessons.applied facts for standalone confirmed identity/fact, own normalized evidence only; no fake goal |
| T09 | 목표·개별 효과 판정 | operations[WORK].goal_outcome/confirmed_effects/possible_effects/verdict_evidence/judged_at |
| T10 | 필요 내부 반영 결과 | operations[WORK].reflection_status/reflection_detail |
| T11 | 필요 운영 사건 | operations[EVENT] |
| T12 | 운영 사건의 연결 | operations[EVENT].referenced_record_ids (typed meanings validated by owner) |
| P01 | 플랫폼 식별·지원 정보 | platforms |
| P02 | 플랫폼별 규칙·프로필 | VERSIONED_CONFIG: rule/profile + digest |
| P03 | 실행 정보 준비 후보 | TEMP_PREPARATION: until acceptance; frozen_input thereafter |
| P04 | 외부 실행·조회 문맥 | ISOLATED_RUNTIME: raw execution/observation |
| P05 | 실행 자원 참조·상태 | RUNTIME_REGISTRY: resource facts; necessary evidence referenced by access_contexts/operations[WORK] |
| P06 | 격리 실행 자원 실물 | ISOLATED_RUNTIME: physical resources |
| F01 | 의견 및 접수 근거 | HOLD: feedback scope/retention undecided; no table added |

기존 TX1~TX8 및 D01~D18의 정책은 보존한다. 외부 인증 비밀, 물리 자료, 런타임, 설정 규칙은 업무 DB 외부 정본. 의견 접수는 조건부 HOLD. 실제 7개 플랫폼 필드·권한 정책·관측 인과/복구·실제 PG transaction 검증은 미결.

## 남은 결정과 작업

4개안은 현재 구조적 가능성의 근거가 있는 우선 후속 후보. 4개가 최솟값임을 증명하지 않았다. 같은 테이블 안의 세 가지 행 유형에 따른 넓은 희소 스키마/조건부 제약, 다른 접근 권한, 서로 다른 보존 기간, 참조 행 삭제 문제는 후속 검증할 대상이다. FK가 control 참조의 조기 삭제를 차단하지만 실제 법/서비스 보존·파기 정책과 권한 있는 정리 절차는 미구현. 사건의 전체 복합 참조 및 불변 조건, 중복 승인 입력/종료값의 최소화, 실제 PostgreSQL DDL 및 transaction 순서와 락, 실제 외부 경계는 별도 시험. 기존 세부 6개/20개 후보의 JSONB 등 문제도 자동 해소되지 않는다. P03 후보, P04 PostgreSQL 미실행, P05 실제 구조별 동일 조건 비교 미실행, P06 HOLD. main, 제품 코드, 공통 계약, TASK, 실제 외부 실행 변경 없음.
