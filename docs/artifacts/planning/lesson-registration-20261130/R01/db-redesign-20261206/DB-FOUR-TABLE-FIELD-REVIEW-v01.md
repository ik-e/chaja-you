# 4개 테이블 필드 필요성 재검토 (2026-12-08)

독립 후보, 승인된 팀 DB 설계 아님. 기준 27d3965a9d61c6a2d380fd4c07226d1be5287789; [기존 CRUD](db-data-crud-inventory-v01.json) blob 70bb332fb32ed37f7a875fcb57a7421b4c63e873, [A6](a6-effective-contract-review-v02.json) blob 0f2bf9ceb7748736d6b984e60a98d42f54e299c7, [K01~12](a6-contract-gap-amendment-v01.json) blob 5afec2605d5d16d553e5b79b349e198337cf50b0. 사용자 명시: 생성/수정 시각 필요, token·SSO·operations 필드 필요성 재검증. 작성자 선택: Google 단일 SSO 전제 google_sub, 저장본별 단조 증가 revision, operations 25 필드, retire 시점과 사건 발생 시점 및 작업 종료 시점 구분. 최종 채택/이관 승인 아님. 기존 후보 및 검증 보존.

## 판단
61 -> 53 물리 컬럼: accounts 8->10, lessons 9->12, platforms 6 유지, operations 38->25. UUID token은 제거하되 기존 K10과 PG05의 정확 현재 기준/ABA 차단 유지: 두 bigint revision, 삭제해도 초기화하지 않음, 관련 저장본만 증가, 트랜잭션 WHERE 조건으로 비교. 잠금만으로는 이전 조회를 보호하지 못함; content equality는 ABA 허용; 전체 updated_at은 반영본 변화로 거짓 충돌; 일반 시간 동일값 재현. 사용자가 동일 내용 ABA 허용 정책을 명시 변경하면 revision 제거 대안 가능. source 기준(재개된 draft의 base latest 저장 필요 여부)은 별도 확인.

Google 단일 SSO(K07): 검증된 Google sub 대소문자 구별, UNIQUE, issuer 허용 두 표기 검증 후 동일 provider 대응. 일반 OIDC 다중 provider는 (issuer,sub) 유일쌍 필요. 비밀번호, raw ID/access/refresh token 미저장. 실제 서명/aud/exp/nonce 검증은 인증 모듈 책임; 이메일 표시/연락 수요 있을 때만 추가. https://openid.net/specs/openid-connect-core-1_0.html 및 https://developers.google.com/identity/openid-connect/reference / https://developers.google.com/identity/openid-connect/openid-connect 확인. 최초 이용 조건 별도 정책 미결. 설정 키 및 장기 권한/접근 근거는 조건부; runtime 비밀 외부.

## 필드 근거 (PG 자료형 후보, SQLite 실제 프로토타입은 TEXT/INTEGER)
| 테이블.필드 | 후보 타입 | 사용 시점/근거 |
|---|---|---|
| accounts.id | bigint PK | W12 생성, W02/W16/W21 및 관계 소유 확인 |
| accounts.google_sub | text UNIQUE | W10/W12/W14 인증된 동일 Google 주체 대응, issuer 고정 |
| accounts.status | text | W02/W13/W21 현재 이용 허용/종료 |
| accounts.settings | jsonb | W16/W17 설정 조회·저장, 허용 키 미결 |
| accounts.external_connections | jsonb | W18/W20 연결 수명과 정확 외부 계정; W25/W42 확인 |
| accounts.authorizations | jsonb | W33/W34/W55 조건·결정 참조·종료 근거, 현재 권한 정본; 승인 원문은 불변 이벤트에서 참조, 임의 승인 생성 금지 |
| accounts.access_contexts | jsonb | W31/W32/W35~38 정확 접근/차단/보존/폐기 근거만 조건부 보존; 비밀·임시 세션은 별도 |
| accounts.created_at | timestamptz | 생성 시각 |
| accounts.updated_at | timestamptz | 실제 변경 시각, 서버 기록 |
| accounts.retired_at | timestamptz nullable | W21 논리 종료 시각, 후속 정리 업데이트와 구별; 파기 허용 조건 별도 |
| lessons.id | bigint PK | W23 생성, W24/W43 식별 |
| lessons.account_id | bigint FK | W22/W24/W43 소유 확인 |
| lessons.status | text | W28 이용 종료 및 W43 신규 작업 차단 |
| lessons.draft | typed lesson content | W23 임시 저장, W24 조회, W28 제거, 누락 허용 |
| lessons.draft_revision | bigint | W22/W23/W28 현재 편집본 기준, 제거/재생성 시에도 증가 |
| lessons.latest | typed lesson content | W23 확정, W40/W43 준비 출처 |
| lessons.latest_revision | bigint | W22/W23/W43 현재 확정본 기준 |
| lessons.applied | jsonb | W26/W27/W46 정확 외부 관계 수명 및 확인 사실; 불명으로 덮지 않음 |
| lessons.materials | jsonb | W22/W23/W38/W43 불변 자료 참조/권리/정리; 실물 별도 |
| lessons.created_at | timestamptz | 최초 생성 |
| lessons.updated_at | timestamptz | 실제 변경 |
| lessons.retired_at | timestamptz nullable | W28 논리 종료 기준, 후속 변경과 독립 |
| platforms.id | text PK | W39/W40/W43 정확 플랫폼 식별 |
| platforms.name | text | W39 지원 목록 표시 |
| platforms.is_supported | boolean | W39 카탈로그 지원 표시; 환경/행동/권한 실제 가능성 별도 |
| platforms.homepage_url | text | W39 목록 및 사이트 연결 |
| platforms.created_at | timestamptz | 카탈로그 등록 |
| platforms.updated_at | timestamptz | 카탈로그 변경 |
| operations.id | bigint PK | W03/W05/W07/W48 제어 또는 개별 사건 식별 |
| operations.type | text | REQUEST_CONTROL/WORK/REQUEST/APPROVAL/START/END, kind/event_type 통합 |
| operations.account_id | bigint FK nullable | W02/W03/W07/W48 계정 귀속 |
| operations.preaccount_ref | uuid nullable | W09/W12 계정 생성 전 요청 및 사건; 안전한 auth flow 참조만 |
| operations.operation | text | W03/W07/W43 대상+행동의 정의 코드; target으로 정확 대상 |
| operations.parent_id | bigint self FK nullable | WORK->REQUEST_CONTROL, REQUEST/APPROVAL/START->관련 control(조건부), END->정확 START; scope/type 검사, END control은 START에서 도출 |
| operations.approval_id | bigint self FK nullable | W43/W44 정확 변경 승인 참조; 승인값 중복 저장 방지. 추가 접근/보존 등 권한은 별도 현재 권한 평가 |
| operations.related_ids | bigint[] nullable | W07/W48/T12 주 관계 외 실제 관련 사건 다수 참조 시만, 종류/scope 검증 |
| operations.request_key | text nullable | W03 멱등, 주체/operation/key 부분 UNIQUE |
| operations.state | text nullable | W03/W05/W48 현재 제어 상태; 사건에는 없음 |
| operations.result_account_id | bigint FK nullable | W12 사전 계정 요청의 생성 결과 연결; receipt 내 같은 ID 중복 불필요, 참조 보호 |
| operations.lesson_id | bigint FK nullable | W43/W48/W38 정확 소유 레슨 조회 및 자료 보호 |
| operations.platform_id | text FK nullable | W39/W43/W05 정확 플랫폼 및 충돌 조회 |
| operations.environment | text nullable | W05/W44 실제와 MOCK 효과 분리 |
| operations.identity_namespace | text nullable | W05/W43 외부 identity 범위 충돌 구별 |
| operations.native_account_key | text nullable | W05/W43 cross-owner 실제 외부 계정 기준, 연결 해제 후에도 정확 보호 |
| operations.target | jsonb nullable | W03/W43 정확 대상/관계 수명/효과 action·scope 목록; effect_kind 통합, 단순 JSON 만능 아님 |
| operations.input | jsonb nullable | W03 요청 의미; W34 불변 승인 snapshot; W43 WORK 승인 항목 참조 또는 별도 읽기 고정 입력; W07 사건 입력 |
| operations.attempts | jsonb nullable | W05/W44 실행 시도, 진입 가능성, 각 effect 보호·해제 근거. 열린 효과는 여기서 계산, open_effects 제거 |
| operations.observations | jsonb nullable | W45 정규 근거, 정확 시도/대상/인과; 재관측/목표 단독 관측도 가능 |
| operations.result | jsonb nullable | W03 receipt, W45/W47 목표 판정 및 독립 반영 결과, W07 END의 실제 과거 결과. 유형별 구조; 결과 경로별 갱신 |
| operations.created_at | timestamptz | DB 행 생성 시각 |
| operations.updated_at | timestamptz | 현재 제어 변경; EVENT는 생성과 같음 |
| operations.occurred_at | timestamptz nullable | W07 실제 사건 발생 시각, 늦은 기록 구별 |
| operations.ended_at | timestamptz nullable | 요청/작업 제어 종료 시점; 이후 판정/반영 변경과 독립 |

JSONB는 설정·가변 다중 관계·승인 항목·실행 시도/관측 등 구조화 복합값 후보이며, 내부 타입별 키·참조·변경 권한 미확정. 레슨 DRAFT/LATEST는 동일 typed content 후보(19개 공통 의미 필드/243개 연구 묶음), 실제 SQLite는 JSON TEXT. 7개 플랫폼 exact field/requiredness 미결. 현재 scalar identity는 cross-owner 조회/보호를 위해 명시. related_ids와 result_account_id는 실제 참조 필요/파기 정책을 검증할 조건부 물리 후보, 별도 테이블 정당화 아님.

## 제거/통합 및 검증
kind + event_type -> type; scope_key/parent_kind/control_kind/start_kind/approval_kind 제거, 직접 FK와 타입/주체 검사. control_id/start_id -> parent_id; END의 예상 작업은 트랜잭션에서 START의 parent와 대조. receipt/outcome/verdict/reflection/event_payload -> type별 input/result (의미 독립 유지), effect_kind -> target.effects, profile_ref/digest -> immutable approval item 또는 읽기 input. open_effects -> attempts의 held effects 도출, UNKNOWN 및 해제 근거 유지. 상태/기록 원본 중복은 제거하되 현재 판정과 과거 발생 사실은 독립. 승인 snapshot 1곳, 참조로 정확 값과 보호된 자료 조회. 승인 이벤트는 과거 결정 근거이지 현재 접근 권한의 정본 아님. created/updated/occurred/ended 추가/구분.

실제 SQLite 3.46.1: 56/56 기대 관찰(52 정상/제약/guard + 4 약화 반례 재현), 새 DB 20회 1120/1120. 2연결 경쟁: 동일 Google sub 계정, 동일 copy revision 저장, 동일 멱등 요청, 다른 owner 동일 외부 identity의 claim. 승인 항목 정확 대상/입력, 부모 종류/범위 및 exact START, 불변 기록/receipt, rollback, UNKNOWN 보호 및 근거 없는 해제 거부, 자료 보호, 반영 실패/확인 결과 독립, 시각 구분 시험. 로컬 fixture 승인/효과 범위는 합성, SQLite writer lock 사용. PG 0, 실제 Google 서명검증 0, 실제 외부 실행 0. 모든 257분기/59 동작의 실제 필드 CRUD 완전성, 실제 PG DDL/권한/락/이관/정리/중첩 schema 및 성능 미검증. 53 컬럼이 수학적 최소라는 증명 아님. 타임스탬프는 서비스 갱신 계약 필요; 자동 갱신 전체 검증 아님. 승인 보존과 권한 철회 런타임 fencing 미검증. 26컬럼 중간안도 비교 후 25개로 감소.

로컬 재현 ZIP은 사용자에게 제공, 원격에는 이번 보고서/해시만 기록.
schema.sql SHA256 34bc331fd860ece25732531f3be45331a7f5a88ac3f2522c30f26f02a5112f14
probe.py SHA256 b5cbae868e94699ae76fc32242072fc07c6740437142ac3b3c0a1f9a8109d0a4
results.json SHA256 09c89447565100c3bf457d74b393227f46d8000f1f577ea7afab9090ddfc2080
repeat-results.json SHA256 ab7b9d06f06e839df161c221339fb685f29d0923dc5f4f3c9ed6aaf027152d33
ZIP SHA256 e26acdc57c6dea0a8791697976ae5bc564b7b1463b7b161191a44c940a76e840

P03 필드 후보 재검토, P04 PostgreSQL 미실행, P06 HOLD. main/제품/팀 계약 변경 없음.
