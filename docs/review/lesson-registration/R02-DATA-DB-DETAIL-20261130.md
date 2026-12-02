# R02 데이터·DB·정보 준비 상세 설계

상태는 담당자 협의용 설계 후보입니다. 12개 기존 테이블을 재사용하고 확정 버전·편집을 위한 2개 관계 추가를 추천합니다. PostgreSQL 실행 검증과 제품 이관은 대기 상태입니다.

[구조화 원본](../../artifacts/research/R02_DATA_DB_DETAIL_20261130.json)

## 관계도

기존 후보의 물리 관계도입니다. 11/30 오후 회의의 사용자 저장본 구조와 R01 결정 대기 항목은 문서 끝에 기록했습니다.

```mermaid
erDiagram
  users ||--o{ sources : "owner_id"
  sources ||--o{ assets : "source_id"
  users ||--o{ platform_accounts : "owner_id"
  platform_accounts ||--o{ platform_objects : "account_id"
  platform_objects o|--o{ platform_objects : "parent_id"
  sources o|--o{ platform_objects : "source_id"
  users ||--o{ work_requests : "owner_id"
  sources o|--o{ work_requests : "source_id"
  work_requests ||--o{ work_targets : "request_id"
  platform_accounts o|--o{ work_targets : "account_id"
  platform_objects o|--o{ work_targets : "object_id"
  work_targets o|--o{ work_targets : "prior_target_id"
  users ||--o{ commands : "owner_id"
  sources o|--o{ commands : "source_id"
  work_requests o|--o{ commands : "work_request_id"
  users ||--o{ access_contexts : "owner_id"
  work_targets o|--o{ access_contexts : "target_id"
  platform_accounts o|--o{ access_contexts : "expected_account_id"
  platform_accounts o|--o{ access_contexts : "verified_account_id"
  work_targets o|--o{ attempts : "target_id"
  access_contexts ||--o{ attempts : "access_id"
  platform_objects o|--o{ attempts : "object_id"
  work_targets ||--o{ effects : "target_id"
  attempts o|--o{ effects : "attempt_id"
  effects o|--o{ effects : "prior_effect_id"
  platform_objects o|--o{ effects : "object_id"
  users ||--o{ history : "owner_id"
  work_targets o|--o{ history : "target_id"
  attempts o|--o{ history : "attempt_id"
  effects o|--o{ history : "effect_id"
  platform_objects o|--o{ history : "object_id"
  access_contexts o|--o{ history : "access_id"
  commands o|--o{ history : "command_id"
  sources o|--o{ history : "source_id"
  platform_accounts o|--o{ history : "account_id"
  platform_objects o|--o{ history : "related_object_id"
  sources ||--o{ source_edits : "source_id"
  users ||--o{ source_edits : "owner_id"
  sources ||--o| source_revisions : "source_id unique"
  commands ||--o| source_revisions : "command_id (unique)"
  source_revisions o|--o{ sources : "(id, revision) latest"
```

## 신규 데이터 사전

### source_revisions

레슨당 최신 확정본 최대 한 건

| 필드 | 타입 | NULL | 의미 |
|---|---|---|---|
| source_id | uuid | False | sources.id |
| revision | integer | False | 양수 확정 순번 |
| content | jsonb | False | 스키마 버전과 단위를 포함한 정규 사실 |
| confirmed_at | timestamptz | False | DB에서 기록한 확정 시각 |
| command_id | uuid | False | 확정을 만든 commands.id |

- PRIMARY KEY(source_id)
- UNIQUE(command_id)
- CHECK(revision > 0)
- content는 JSON object
- 확정 저장 트랜잭션에서 최신 행을 교체합니다.

### source_edits

내부 신규·기존 편집과 임시저장

| 필드 | 타입 | NULL | 의미 |
|---|---|---|---|
| id | uuid | False | 편집 세션 ID |
| owner_id | uuid | False | users.id |
| source_id | uuid | False | 첫 임시저장부터 sources.id 참조 |
| base_revision | integer | True | 기존 레슨 편집의 시작 확정본 |
| generation | bigint | False | 수정 시 CAS에 사용하는 양수 세대 |
| content | jsonb | False | 검증 전 입력과 자료 참조 |
| state | text | False | open/saved/discarded |
| updated_at | timestamptz | False | 최근 임시저장 |
| committed_source_id | uuid | True | 확정 성공 결과 |
| committed_revision | integer | True | 확정 성공 결과 |

- PRIMARY KEY(id)
- source_id는 필수, base_revision은 미확정일 때 NULL
- base_revision은 동시성 검사에 사용하는 번호입니다. 과거 본문 FK는 두지 않습니다.
- 레슨당 open 편집 1개 partial UNIQUE
- 첫 임시저장과 레슨 ID 확정은 한 트랜잭션
- owner와 source 소유자 일치 Store 검증
- saved이면 결과 source/revision 필수

## 기존 12개 테이블 필드

### users

사용자별 레슨 및 외부 관리 정보 격리, 본인 재확인·권리 제한. 로그인 자체는 인증 서비스.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| issuer | text | False | — |
| subject | text | False | — |
| state | text | False | — |
| retired_at | timestamptz | True | — |

### sources

한 강사가 레슨 종류마다 독립 원본 ID를 갖고 최신 원문/정규 사실 및 필요 현재 draft를 저장.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| content | jsonb | True | — |
| revision | integer | True | 확정 전 NULL, 이후 같은 레슨의 확정 버전 참조 |
| last_generation | bigint | False | 초안 세대 단조 증가 |
| state | text | False | — |
| updated_at | timestamptz | False | — |

### assets

파일 식별/digest, 저장 위치와 권리 상태. 파일 바이너리는 object storage 후보.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| source_id | uuid | False | sources |
| storage_key | text | False | — |
| digest | text | False | — |
| media_type | text | False | — |
| size_bytes | bigint | False | — |
| rights_state | text | False | — |
| rights_detail | jsonb | False | — |
| created_at | timestamptz | False | — |

### platform_accounts

어떤 강사가 어떤 플랫폼의 확인된 계정을 관리하는지. 토큰·비밀번호·쿠키 아님.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| platform_key | text | False | — |
| environment | text | False | — |
| identity_namespace | text | False | — |
| native_account_key | text | False | — |
| management_state | text | False | — |

### platform_objects

확인된 상품·클래스·게시물·프로필·서비스 관계의 식별, 필요한 parent 관계. 개별 관리 등록물의 현재 원본 연결을 nullable FK로 보유.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| account_id | uuid | False | platform_accounts |
| parent_id | uuid | True | platform_objects |
| kind | text | False | — |
| identity_namespace | text | False | — |
| native_object_key | text | False | — |
| locator | jsonb | True | — |
| source_id | uuid | True | sources |

### work_requests

최초 선택한 플랫폼 묶음, 원본 revision, 정확한 대상별 승인안 digest, 논리 내용/범위 승인 및 수락 시각.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| source_id | uuid | True | sources |
| source_revision | integer | True | — |
| environment | text | False | — |
| selection_revision | integer | False | — |
| approval_state | text | False | — |
| approval | jsonb | True | — |
| created_at | timestamptz | False | — |
| accepted_at | timestamptz | True | — |

### work_targets

업무 유형·대상·입력안·오류·준비 상태·수락 이후 동결된 필요한 계획·개별 종료.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| request_id | uuid | False | work_requests |
| platform_key | text | False | — |
| operation_key | text | False | — |
| account_id | uuid | True | platform_accounts |
| object_id | uuid | True | platform_objects |
| prior_target_id | uuid | True | work_targets |
| prepared_source_revision | integer | True | — |
| prep_generation | integer | False | — |
| prep_state | text | False | — |
| profile_ref | text | True | — |
| plan | jsonb | False | — |
| lifecycle | text | False | — |
| ended_at | timestamptz | True | — |

### commands

저장·연결·해제·수락·권리 요청 등 동일 명령 key/digest/결과.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| kind | text | False | — |
| request_key | text | False | — |
| request_digest | text | True | — |
| state | text | False | — |
| receipt_ref | jsonb | True | — |
| created_at | timestamptz | False | — |
| confirmed_at | timestamptz | True | — |
| expires_at | timestamptz | True | — |
| source_id | uuid | True | sources |
| work_request_id | uuid | True | work_requests |
| scope | jsonb | True | — |

### access_contexts

정확 owner·플랫폼·기대/확인 계정·호출 문맥 generation·목적·권한·만료·폐기 의무. 비밀 없음.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| target_id | uuid | True | work_targets |
| platform_key | text | False | — |
| expected_account_id | uuid | True | platform_accounts |
| verified_account_id | uuid | True | platform_accounts |
| purpose | text | False | — |
| state | text | False | — |
| scope | jsonb | True | — |
| expires_at | timestamptz | False | — |
| blocked_at | timestamptz | True | — |
| cleanup | jsonb | False | — |
| context_key | text | False | — |
| generation | integer | False | — |
| environment | text | False | — |

### attempts

하나의 읽기 또는 쓰기 호출의 목적·정확 대상·순서·상태/시각.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| target_id | uuid | True | work_targets |
| access_id | uuid | False | access_contexts |
| object_id | uuid | True | platform_objects |
| kind | text | False | — |
| purpose_key | text | False | — |
| scope | jsonb | True | — |
| sequence_no | bigint | True | — |
| state | text | False | — |
| requested_at | timestamptz | False | — |
| started_at | timestamptz | True | — |
| finished_at | timestamptz | True | — |
| failure_reason | text | True | — |

### effects

개별 변경의 승인 의도·정확 scope·복수 경합 claim·미시도/예약/진행/확인/불명/분쟁.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| target_id | uuid | False | work_targets |
| attempt_id | uuid | True | attempts |
| prior_effect_id | uuid | True | effects |
| rule_key | text | False | — |
| logical_effect_key | text | False | — |
| intent_digest | text | False | — |
| root_key | text | False | — |
| scope_path | text | False | — |
| object_id | uuid | True | platform_objects |
| required | boolean | False | — |
| state | text | False | — |
| disputed | boolean | False | — |
| updated_at | timestamptz | False | — |
| claims | jsonb | False | — |

### history

독립 관측·결과·정확 정책/관계 근거·최소 오류/권리/폐기·품질 관측.

| 필드 | 타입 | NULL 후보 | 참조 |
|---|---|---|---|
| id | uuid | False | — |
| owner_id | uuid | False | users |
| kind | text | False | — |
| target_id | uuid | True | work_targets |
| attempt_id | uuid | True | attempts |
| effect_id | uuid | True | effects |
| object_id | uuid | True | platform_objects |
| access_id | uuid | True | access_contexts |
| command_id | uuid | True | commands |
| version_no | integer | True | — |
| observed_at | timestamptz | True | — |
| recorded_at | timestamptz | False | — |
| payload | jsonb | False | — |
| proof_ids | uuid[] | False | — |
| source_id | uuid | True | sources |
| account_id | uuid | True | platform_accounts |
| related_object_id | uuid | True | platform_objects |

## 저장·삭제 처리

### R02-TX01 임시저장

1. 인증 principal의 owner 확인
2. 같은 명령 키의 receipt 조회·digest 대조
3. 편집 행 잠금, open 상태와 expected_generation 검사
4. content 갱신과 generation 증가, receipt를 같은 트랜잭션에 기록

초안과 사용자 입력을 보존하고 최신 generation 재조회. 자동 덮어쓰기 없음

### R02-TX02 확정 저장

1. V5.3 TX00 잠금 순서 재사용, 관련 source/edit/command 키를 사전 확보
2. 명령 영수증 우선 조회, 편집 owner/state/generation와 source 기준 revision 대조
3. 필수값·자료 권리·참조를 검증
4. 첫 임시저장에 확보한 레슨 ID에 revision 1 또는 기존 revision+1 저장
5. 최신 확정본 한 행 교체와 sources 최신 포인터 및 edit saved 결과를 원자 기록
6. 미수락 작업 중 영향 있는 준비값만 stale 표시, 수락된 승인값 보존
7. 명령 receipt 기록 후 commit

기준 revision 불일치 시 전체 rollback. 같은 입력으로 자동 재확정하지 않음

### R02-TX03 준비 결과 저장

1. 확정 source/revision과 정확 target, 규칙 버전, prep generation 조회
2. 외부 변환·모델 호출은 DB 트랜잭션 밖에서 실행
3. 저장 시 입력 fingerprint와 현재 generation 재검증
4. stale 응답 폐기, 적합한 응답만 target.plan 및 준비 상태 갱신

소비된 target와 승인된 plan 변경 불가

### R02-TX04 내부 삭제와 권리 삭제

1. owner 및 진행 요청·미해결 명령·효과·자료 역참조 조사
2. retired 전이와 새 사용 차단, 편집 폐기·연결 해제 사건 기록
3. 보존 목적·기한·재검토 책임에 따라 개인정보 제거 후보 산정
4. 전용 maintenance에서 FK/JSON/자료 참조를 함께 검증하고 삭제·익명화
5. 파일·백업 정리는 별도 성공 증거 기록

retired와 물리 삭제 완료를 구분. 보존 기간 미결정은 완료 처리 금지

## 이관 및 되돌리기

1. 기존 sources의 owner·revision·content를 검증하고 현재 확인된 확정본만 source_revisions에 seed한다. 과거 버전이 없으면 복원 불가로 표시한다.
2. 현행 SQLite sources에는 draft 컬럼이 없으므로 이 컬럼에서 초안을 이관하는 단계는 적용 대상에서 제외합니다.
3. 기존 sources.content/revision은 호환 읽기용 최신 투영으로 유지한다. 새 source_revisions와 같은 트랜잭션에서만 갱신한다.
4. 기존 작업의 source_revision이 seed에 없으면 과거 승인 snapshot과 해당 참조를 보존하고 legacy_unresolved로 기록한다. 과거 revision FK를 일괄 강제하지 않는다.
5. 이관 전후 source별 소유자·최신 payload·revision·활성 편집·작업 승인값·미해결 효과 개수를 대조한다. 누락 또는 모순이면 해당 묶음 전환을 보류한다.
6. 일회 이관은 migration key와 seed uniqueness로 재실행 가능하게 한다. 전환 전까지 기존 writer를 사용하고 전환 시 쓰기를 잠시 배제해 마지막 차이를 반영한다.
7. 되돌리기는 새 writer 중지 후 최신 투영·receipt 대조부터 수행한다. 새로 생성된 revision·편집·승인 기록을 보존하며 과거 스키마로 단순 삭제하지 않는다.

## 정보 준비

원본 예시는 50분씩 4회 총 20만 원입니다. 회당 5만 원을 계산하되 원래 단위를 유지합니다. 결과에는 변환값과 근거·규칙 버전·누락·충돌·미확인 및 실행 가능 판단을 담습니다.

- 금액은 정수 원, 시간은 정수 분, 회차·인원은 양수
- 회당 환산 50000원은 파생값. 원래 200000원/4회 입력 보존
- 0원은 값으로 유지하고 플랫폼 최소금액 규칙으로 별도 오류 판정
- 지원 여부와 사실의 출처·확인일을 필드마다 연결
- JSON 스키마 버전·규칙 버전 고정. 가격·단위·공유 영향 변경은 재준비

## 보존과 협의

- 최신 확정본 한 건 유지. 작업 입력과 실제 반영 근거는 업무 기록으로 관리.
- 자료 파일 중복 제거는 owner 범위 안에서 digest로 검토. 다른 사용자의 자료 존재 노출 금지
- 명령 키 보존 기간과 삭제 봉쇄 조건은 R03/R01 협의
- 비밀번호·OTP·인증 토큰 원문은 DB·history·JSON에 저장하지 않음
- R03가 2개 관계 추가 및 Store 트랜잭션/이관안을 확인
- R04가 단위·임시저장·이력 읽기 화면을 확인
- R05가 정확 외부 필드 규격과 공유 영향 근거 제공
- R01가 보존 기간·권리 삭제·외부 계정 연결 cardinality 결정

## 검증 시나리오

| ID | 시작 상태 | 행동 | 기대 결과 |
|---|---|---|---|
| DB-01 | revision=3, 열린 초안 1개, 두 요청이 같은 기준 버전·초안 세대를 사용 | 서로 다른 명령 키로 동시에 확정 | revision=4 및 확정 영수증 각 1개. 다른 요청은 409 STALE_REVISION. 두 번째 초안 생성 없음. |
| DB-02 | 확정 commit 후 응답 유실 | 같은 key/digest 재요청 | 기존 revision 및 receipt 반환, 새 revision 없음 |
| DB-03 | generation=5 편집에 generation=4 추출 응답 | 늦은 응답 저장 | 현재 초안 유지, stale 응답 폐기 |
| DB-04 | 수락된 target는 revision=2 고정 | source revision=3 확정 | 수락 plan=2 유지, 미수락 영향 target만 stale |
| DB-05 | owner A의 source | owner B가 revision/edit 조회 또는 저장 | 접근 거절, 대상 내용과 존재 여부 노출 방지 |
| DB-06 | source 관리 해제, 외부 object 존재 | 내부 삭제 | 외부 삭제 호출 없음, 별도 연결 해제 사건 기록 |
| DB-07 | legacy 승인 revision=1, 현재 저장본=3 | 이관 | 확인 가능한 revision=3만 seed, 승인 snapshot 유지, 1은 legacy 미해결 표시 |
| DB-08 | 4회 20만 원 | 회당 가격 변환 | 50000원, 총액·4회 근거 유지 |
| DB-09 | 미해결 effect가 자료 참조 | 권리 삭제 요청 | 신규 사용 차단, 보존 사유 검토 및 유지/제거 결과 기록 |
| DB-10 | 기존 open 편집 존재 | 두 번째 open 편집 생성 | 기존 편집 안내 또는 명시 종료 후 새 편집, 암묵 덮어쓰기 없음 |

위 시나리오는 실행 전 설계 기준입니다. 데이터베이스에서의 동시성·권한·이관 실험 결과는 별도 기록합니다.

## R03 결정안 반영

명령은 인증된 사용자, 명령 종류, request_key로 식별합니다. digest에는 정확 대상, 기준 버전, 초안 세대, 정규화된 요청을 포함합니다. 같은 키·같은 내용은 기존 영수증, 다른 내용은 409 IDEMPOTENCY_CONFLICT, 처리 중에는 202 reserved를 반환합니다. 확정 영수증은 30일 보존하고 미확정 명령은 지연 커밋 가능성이 해소될 때까지 유지합니다. 상태 조회의 빈 결과나 불명 상태는 새 쓰기 근거가 되지 않습니다. no_commit_proven은 이전 쓰기를 봉쇄하고 미반영을 입증한 경우에만 사용합니다.

## R04 협의 대기

충돌 입력 보존·최신본 비교, 재접속 시 동일 request_key 조회, 202 reserved의 화면 문구, 60초 경과 후 자동 재저장 금지, 목표별 준비·실행 결과 표시는 R04 확인을 기다립니다.

## 추가 검증 시나리오

| ID | 시작 상태 | 행동 | 기대 결과 |
|---|---|---|---|
| DB-11 | 동일 owner+kind+request_key 및 동일 digest의 확정 영수증 | 동일 요청 재시도 | 기존 command id/result ref와 영수증 반환, revision 추가 없음 |
| DB-12 | 동일 owner+kind+request_key에 대상 또는 base_revision이 다른 요청 | 저장 요청 | 409 IDEMPOTENCY_CONFLICT, 기존 결과 불변 |
| DB-13 | 동일 키가 reserved로 처리 중 | 재요청 또는 상태 조회 | 202 reserved 및 command id/state/result ref, 새 쓰기 없음 |
| DB-14 | 확정 영수증 생성 30일 경과 | 보존 정책 실행 | 확정 건은 정책에 따라 정리 가능. 미확정 건은 지연 가능성 해소 전 유지 |
| DB-15 | 상태 조회가 빈 결과 또는 불명 | 사용자가 재접속 | 조회만으로 새 쓰기를 허용하지 않음 |
| DB-16 | 지연 커밋 가능성이 살아 있음 | no_commit_proven 전이 시도 | 전이 거절. 이전 쓰기 봉쇄와 미반영 증거가 모두 확인돼야 전이 |

## 확정 저장 충돌 계약에 대한 R03 동의

확정 저장은 레슨 ID를 유지하고 기준 버전과 초안 세대를 함께 검사합니다. 불일치가 있으면 DB가 실제 충돌 항목의 field, expected, current를 반환하며 R03 API는 409 STALE_REVISION과 conflicts 배열을 구성합니다. 기준 버전과 초안 세대 중 불일치한 항목만 포함합니다. 예를 들어 초안 세대만 7에서 8로 바뀌면 conflicts는 draft_generation 한 항목입니다. 충돌 시 트랜잭션은 롤백하고 편집 내용은 보존합니다. 두 값이 일치하면 새 불변 revision, 최신 참조, 초안 확정 처리, 영수증을 원자 기록합니다. R04의 비교·복귀 화면은 협의 대기입니다.

| ID | 시작 상태 | 행동 | 기대 결과 |
|---|---|---|---|
| DB-17 | base_revision은 일치, draft_generation expected=7/current=8 | 확정 저장 | rollback 후 409 STALE_REVISION, conflicts에는 draft_generation만 포함, 초안 내용 보존 |
| DB-18 | base_revision과 draft_generation 모두 현재값과 다름 | 확정 저장 | rollback 후 409 STALE_REVISION, conflicts에 실제 불일치한 두 항목 포함, 새 revision 없음 |
| DB-19 | 두 값 모두 일치, command receipt 미존재 | 확정 저장 | 새 불변 revision·최신 참조·초안 확정·receipt가 단일 commit으로 기록 |

## 현행 제품 코드 대조에 따른 구현 구분

R03의 11:22 코드 대조를 R02가 schema.sql, db.py, coordinator_store.py, errors.py에서 재확인했습니다. 현행 SQLite jobs의 UNIQUE(owner_ref, request_key)와 request_digest 비교 패턴, BEGIN IMMEDIATE 트랜잭션 경계는 재사용 후보입니다. 레슨별 확정 버전 테이블과 (lesson_id, revision) 유일 제약, 편집 초안과 draft_generation, 영수증 30일/410 및 만료 키 최소 기록, conflicts 다중 필드 응답은 신규 구현입니다. 현행 sources는 불변 삽입 자료이며 앞서 참조한 V5.3의 sources.content/revision/draft는 제품 코드의 컬럼이 아닙니다. 현행 AppError는 current_revision 한 값만 제공합니다.

R04의 버전 번호 표시·초안 세대별 conflicts 비교·410 만료 화면은 새 DB/API 응답이 나온 뒤 구현할 항목으로 협의 대기합니다. 기존 request_key 조회 패턴을 이용한 결과 확인 화면은 R03 API 계약에 맞춰 별도 검토할 수 있습니다.

## R03 구현 인계

논리 sources, source_edits, source_revisions, commands는 SQLite lessons, lesson_edits, lesson_revisions, commands에 대응합니다. 기존 제품 sources는 원문입니다. 첫 임시저장에서 레슨 행과 초안을 원자 생성합니다. 최신 확정 포인터의 DB NULL은 Draft.base_revision API 0에 대응합니다. 첫 확정은 revision 1이며 (source_id, revision)이 유일합니다. last_generation은 단조 증가하고 열린 초안은 레슨당 한 건입니다.

- UNIQUE(owner_id,kind,request_key). 상태는 reserved/committed/rejected/expired.
- reserved만 confirmed_at/expires_at NULL. 나머지는 두 시각 필수, expires_at=confirmed_at+30일.
- request_digest는 expired에서만 NULL. receipt_ref는 committed/rejected에서 값 필수, reserved/expired는 NULL.
- scope/source_id는 선택값이며 expired에서 NULL. 정리 후 키·상태 및 created_at/confirmed_at/expires_at 유지.
- expires_at <= now 즉시 조회·재전송에 410, 추가 쓰기 0회. 정리와 재전송을 같은 키의 트랜잭션 경계에서 조정. reserved는 지연 커밋 위험이 해소될 때까지 보존.

**R03 결정 반영** — R03 수용(46c5359): 호출자가 신규 시도마다 소문자 UUID 1개 생성, 재전송에 재사용. 첫 임시저장 커밋에서 소유권 확정. 동일 키·다른 입력은 409 IDEMPOTENCY_CONFLICT, 내 기존 레슨 0/0은 409 STALE_REVISION, 타 소유자 ID는 존재를 노출하지 않는 404.

**검증 인계**

- 커밋 전 실패: latest=3, 초안 복구 가능, revision 4 및 확정 receipt 각 0
- 커밋 후 응답 유실: 같은 키로 revision 4 receipt 반환, 각각 1개
- 만료 경계와 정리·재전송 경합에서 410 및 쓰기 0
- 첫 초안 안정 ID 및 열린 초안 1건
- 실제 충돌 필드만 반환
- 목표 1개=등록 1건, A 성공 유지·B 불명만 조회

**R04 14:39 동의** — H8 우선 확인 후 미접수 시 동일 키로 조회·복구합니다. 202의 화면 대기 종료 후 수동 조회를 제공하며 새 키 자동 재시도는 막습니다. 등록별 마지막 결과를 유지하고 불명 등록만 조회합니다. IF-07 P04·P05·P06에 동의했고, 이력 열람의 1차 포함 여부는 R01 D09에 따릅니다. 확정 버전·상세 충돌·410·집계 화면 구현은 API 계약 확정 및 R01 구현 재개 승인 대기입니다.

R03 OpenAPI 결정: Receipt.confirmed_at 필수, 재조회 시 최초값 유지. STALE_REVISION.has_open_draft 필수, 소유권 검사 후 같은 잠금에서 산출. 410은 kind/expires_at 제공, lesson_id 항상 생략. 집계 판정 confirmed/unknown/not_reached. 수락 1건 이상이며 모두 종료일 때만 all_accepted_terminal=true.

## 등록과 레슨 확정 버전 연결 제안

- 제품 등록에는 두 값이 함께 존재하거나 둘 다 NULL. 새 레슨 기반 등록은 둘 다 필수.
- (lesson_id,lesson_revision) 복합 FK로 해당 레슨의 확정 버전 참조. 인증 owner 일치 확인.
- 등록 생성 시 준비에 사용한 확정 버전을 고정. 최신 버전과 달라져도 기존 등록 결과의 기준은 보존. 새 입력 승인은 새 준비 및 등록 경로 사용.
- 레거시 등록은 근거가 있는 경우에만 연결. 기존 H1 source_id는 원문 관계로 유지.

owner+lesson_id로 등록 조회. 등록 단위 결과 유지. 미수락 목표는 종료 수 제외. R03과 컬럼·인계 시점을 협의합니다.

**R02 공통 기준 제안 이력** — 첫 임시저장에서는 ID와 초안을 확보하고 버전 1 확정 전 레슨 목록·확정본 조회에서 제외하는 해석을 추천합니다. 내부 초안 저장·조회 ACT의 추가, AX04에서 예약·영수증 만료와 미반영 입증의 구분, ER-06에 410과 최신 레슨 확인을 추가하는 R03 제안에 동의합니다.

## 후속 회신 반영

R03은 등록의 레슨 연결과 API lesson_revision의 의미를 확인했습니다. lesson_revision은 준비에 사용한 확정 버전이며 registrations.revision은 등록 자체의 변경 번호입니다. 복합 참조와 기존 등록 이관 규칙은 R02 추천안으로 유지합니다. UUID 형식 불일치는 400입니다. 집계는 수락·실행 중·종료·미수락을 구분하고 종료된 수락 목표만 판정 수에 포함합니다. R01의 15:37 회신을 아래에 반영했습니다.

**등록 연결 합의** — R03 결정 b940e67을 반영했습니다. SQLite에서는 두 컬럼을 1회 이관하고 트리거로 함께 설정·같은 소유자·확정 버전 참조·수락 후 불변을 보장합니다. H4는 최신 확정 버전을 받으며 H5에서 수락 전 최신본으로 바꾸면 다시 준비합니다. H7은 최신 버전을 승인 범위와 함께 고정합니다. 레슨 확정 저장에서 등록을 갱신하지 않고 조회에서 구버전 여부를 비교합니다. 연결 근거가 없는 기존 등록은 H8·H9 조회를 유지합니다.

**IF-03 합의** — 대표 보류 사유는 blocking 이슈 중 하나를 기존 Issue.code와 Issue.field로 제공합니다. 가격 단위 누락은 missing과 해당 필드의 JSON Pointer로 표현하며 준비 결과에는 전체 이슈를 유지합니다. R03 기본 순서는 unsupported → permission_denied → rights_unknown → missing → invalid → conflict → rule_unverified → model_unavailable입니다. 화면 문구·순서는 아래 R04 합의를 따릅니다. 묶음 조회는 LessonRegistrationSummary와 LessonRegistrationItem 이름을 사용합니다.

**R02 후속 추천** — 공통 입력에 두 필드를 추가하는 안은 R02·R04 합의를 기록한 뒤 R01 경로로 인계합니다. IF-03 결정까지 확정 버전이 참조하는 기존 SourceView를 준비 입력으로 유지하는 안을 추천합니다.

**R01 공통 기준 회신** — 첫 임시저장에서 ID 확보와 초안을, 버전 1에서 확정 레슨 생성을 구분하는 방향을 조건부 수용했습니다. 내부 초안 동작은 기존 TERM-DELTA 후보를 재사용합니다. AX04의 처리·반영 판정·보존 및 조회 상태는 분리하고 현재 물리 설계는 공통 정규화까지 잠정 유지합니다. 410·최신 조회·30일·ER-06 연결은 합의 기반 잠정 계약으로 관리합니다. TASK-050은 보류하고 TASK-061 상세 설계와 협의를 진행합니다. 12/2 설계 검토 후 확정된 범위부터 구현 재개를 판단합니다.

**R03 15:45 후속** — H4·H5 필드 추가에 API 제공자가 동의했습니다. R04 의견 기록 뒤 R01 절차로 넘깁니다. 동일 보류 코드는 플랫폼 프로필의 필드 순서를 따릅니다. 최종 화면 문구·표시 순서는 아래 R04 합의를 따릅니다. 첫 임시저장에서 서버가 발급한 edit_id를 Draft 응답에 담고 요청 경로는 lesson_id를 유지합니다.

**R02 동일 내용 저장 추천안** — 소유권과 버전·초안 세대 검사 후 같은 트랜잭션에서 의미 있는 정규화 콘텐츠와 자료 참조를 최신 확정본에 비교합니다. 같으면 422 VALIDATION_FAILED를 기록하고 초안은 open으로 유지합니다. 동일 키에는 저장된 오류를 반환합니다. 공통 합의 대기입니다.

**R01 15:48 후속** — 레슨별 전체 등록 이력과 현재 업무의 완료 집계를 구분합니다. R02는 현재 업무에 명시된 목표 집합만 완료 판정에 사용하는 안을 추천합니다. 대표 보류 사유는 기존 코드·필드·발생 조건을 활용하고 책임 주체별 다음 행동은 R03·R04와 설계합니다. 공통 기준은 HRESP-20261130-04를 따릅니다. 신규 화면과 제품 마이그레이션은 재개 승인 대기입니다.

**16:07 R03 후속 반영** — Issue.field와 hold_reason_field는 실제 계약 필드의 JSON Pointer를 사용합니다. 예시는 /title과 /packages/0/period입니다. PrepareInput·Preparation의 공통 형식을 유지하고, Store가 레슨 버전·프로필·준비 세대·입력 digest를 기록해 늦은 불일치 결과를 제외합니다. H4·H5 공통 입력 변경은 R01에게 전달됐으며 R04 화면 동작과 R01 반영은 대기입니다. 동일 내용 확정 저장은 아래 R03 수용 계약을 따르며 화면 동작은 협의 중입니다.

**R03 16:17 저장 계약 수용** — 동일 키와 소유권을 확인하고 기준 버전·초안 세대를 검사한 뒤 최신 확정본과 비교합니다. 객체 키 순서는 정렬하고 배열 순서와 자료 참조는 유지하며 시스템 값은 제외합니다. 최초 확정에는 비교를 적용하지 않습니다. 동일하면 새 버전 없이 422 VALIDATION_FAILED와 reason=no_change를 반환하고 열린 초안을 유지하며 명령을 rejected로 기록합니다. 동일 키에는 기존 응답을 재반환합니다. R03 재검증 명세 HV-25·26과 연결하며 화면 문구는 아래 R04 합의를 따르며 제품 실행 검증은 대기입니다. 근거는 R03 커밋 2da3d0d입니다.

## 멘토링 검토 사례 — 월 4회 20만 원 크몽 재준비

[크몽 입력 확인 자료](../../artifacts/planning/lesson-registration-20261126/R02/kmong-user-confirmation.json)의 등록 화면 관찰과 합성 예시를 연결했습니다. 합성 레슨의 이전 가격은 24만 원이며 등록안은 수락 전입니다. 외부 제출·심사·실제 반영은 검증하지 않았습니다. “월 4회”는 강사의 수업 설명입니다. 크몽 작성안의 가격 단위는 VAT 포함 패키지 전체 금액이고, 작업 기간의 공식 의미는 미확인입니다.

| 사용자 행동 | 입력 근거·예시 | DB·API 흐름 | 오류 화면·복구 |
|---|---|---|---|
| 강사가 레슨 가격을 월 4회 총 20만 원으로 수정하고 임시저장한다 | 합성 예시: 60분×4회, 200000 KRW(VAT 포함), 이전 총액 240000원 | saveDraft → source_edits.content, generation 증가. 최신 확정본 revision 3 유지 | 충돌이면 409와 실제 conflicts를 표시하고 입력 보존 |
| 강사가 수정한 초안을 확정한다 | 가격 단위 package, 횟수 4, 회당 60분 | commitLesson → source_revisions r4, sources.revision=4, 초안 saved, commands 영수증 원자 커밋 | 동일 내용이면 422 no_change 및 초안 유지. 응답 단절은 동일 키 조회 |
| 강사가 수락 전 크몽 등록안에서 최신 레슨 버전을 골라 다시 준비한다 | 크몽 R02 관찰 기록: VAT 포함 패키지 총액, 1회 시간, 레슨 횟수. 50000원은 환산값 | H5에 lesson_id+lesson_revision=4를 넘기는 제안. 이전 준비 결과 무효화. 기존 SourceView로 IF-03 실행 후 준비 기준과 준비 세대 기록 | 기간의 의미·가격 단위 등 누락/미확인은 보류. 대표 사유와 실제 JSON Pointer의 필드에 다음 행동 표시 |
| 강사가 새 크몽 작성안을 검토한다 | 합성 STANDARD: 총액 200000원, 4회, 60분. 작업 기간 30일·수정 0회는 예시 선택값 | Preparation.ready는 준비 완료. H7 수락 시에만 최신성 재검사·버전 고정. 예시는 준비 검토에서 종료 | 구버전이면 재준비 안내. 접수·공개·승인은 독립 관측 전 미확인 |

### ERD 제약

- 레슨당 열린 초안 최대 1건. 초안은 첫 임시저장부터 레슨 참조.
- 최신 포인터와 초안의 기준·확정 포인터는 같은 레슨 버전에 한정.
- 명령 한 건은 확정 버전 최대 하나. 승인된 작업의 준비 기준 버전은 고정.
- 등록 제품 관계는 SQLite 트리거와 Store로 검증. 논리 그림의 업무 연결을 단일 FK로 가정하지 않음.

### 14개 테이블 유지·통합 기준

독립 식별·참조·유일성·수명주기·동시 쓰기·조회가 필요한 데이터는 관계로 유지. 부속 데이터의 구조가 가변적이고 독립 참조나 제약이 없으면 JSONB를 검토. 통합 전 조회 계획, 제약, 이관, 충돌 및 보존 효과 비교.

| 관계 | R02 판단 |
|---|---|
| users | 유지. 인증 주체와 레슨·외부 계정의 소유권 기준. |
| sources | 유지. 안정 ID와 최신 포인터를 관리하는 행이며 확정본과 쓰기 주기가 다름. |
| assets | 유지. 여러 버전의 자료 참조와 권리·삭제를 독립 처리. |
| platform_accounts | 유지. 계정 소유자와 권한 범위의 기준. |
| platform_objects | 유지. 실제 외부 등록물 ID·부모·연결을 저장. 작성안은 work_targets의 JSONB에 유지. |
| work_requests | 유지. 여러 목표와 승인 범위의 부모. 모든 요청이 1목표라는 계약과 기존 이관 근거가 생기면 targets 통합 검토. |
| work_targets | 유지. 목표별 준비 버전·승인·부분 성공을 분리. 플랫폼별 입력만 JSONB. |
| commands | 유지. 명령 키 유일성과 30일 영수증·만료 키 보존 주기. |
| access_contexts | 유지. 검증 계정·접근 범위·세션 정리가 실행과 별도 수명주기를 가짐. |
| attempts | 유지. 목표당 재시도와 독립 관측을 구분. |
| effects | 유지. 외부 반영 판정과 재쓰기 차단을 시도 상태와 분리. |
| history | 유지. 관측·판정 근거를 시간순으로 조회. 객체별 이력의 동일 조회 및 보존 조건이 검증되면 이력 표현 간소화 검토. |
| source_revisions | 유지 후보. 최신 확정본 한 행만 교체하고 레슨 행과 통합 가능성을 검토. |
| source_edits | 유지. 가변 초안·세대·열린 초안 유일성을 독립 관리. 동등한 제약과 이관을 입증할 경우에만 레슨 행에 편집 데이터 통합 검토. |

## R04 화면 합의와 공통 계약 대기

[R04 회신](../../artifacts/planning/lesson-registration-20261126/R04/r03-r02-followup-response-20261130.json) · 출처 커밋 990c1c8.

### H5 재준비

- 준비 화면(SCR-022)에 '준비 기준: 버전 N' 표시. 최신 확정본이 N보다 크면 '최신 버전 M이 있습니다' 배너
- [최신 버전으로 다시 준비] 단일 동작: 확인 대화상자에서 '이 목표의 이전 준비 결과와 승인 입력은 무효가 됩니다' 고지 후 H5 PreparationEdit에 lesson_id·lesson_revision=M을 함께 전송
- 버전만 바꾸고 재준비하지 않는 중간 상태는 화면에 두지 않음
- 목표별(등록 1건) 단위로 동작. 다른 목표의 준비 결과는 유지
- 이미 수락되어 실행 중·종료된 등록은 버전 변경 대상에서 제외

H4·H5는 두 선택 필드를 함께 전달하는 안에 R03·R04가 동의했습니다. 한 쪽만 제공하면 400인 조건을 공통 스키마와 API에 반영하는 결정은 R01 대기입니다.

### 보류 사유

- 목록(묶음 카드)은 대표 사유 1건 + 다음 행동, 준비 상세(SCR-022)는 전체 blocking issue 유지(R02 안 동의)
- 사유 유형 간 순서는 R03 기본안 그대로 수용: unsupported → permission_denied → rights_unknown → missing → invalid → conflict → rule_unverified → model_unavailable
- 같은 코드가 여러 필드면 플랫폼 프로필 입력 순서(R03·R02 결정) 수용
- 문구는 code 문구 + field 라벨을 조합. field는 JSON Pointer 원문을 화면 라벨 매핑표로 변환하고, 매핑 없는 포인터는 '입력 항목 확인 필요' + [자세히 보기]로 표시(원문 포인터 노출 금지)
- hold_reason_field=null이면 field 라벨 없이 code 문구만 표시

| 코드 | 문구 | 다음 행동 |
|---|---|---|
| unsupported | 이 플랫폼에서는 지원하지 않는 등록입니다 | 대상에서 제외 / 직접 작성안 받기 |
| permission_denied | 플랫폼 계정 권한이 확인되지 않았습니다 | 계정 연결 다시 확인 |
| rights_unknown | {field} 자료의 사용 권리가 확인되지 않았습니다 | 권리 확인 후 다시 준비 |
| missing | {field}을(를) 입력해야 합니다 | 원본에서 {field} 보완 |
| invalid | {field} 값이 플랫폼 기준에 맞지 않습니다 | {field} 수정 |
| conflict | {field} 값이 다른 입력과 충돌합니다 | 충돌 값 선택 |
| rule_unverified | {field}에 대한 플랫폼 규칙이 아직 확인되지 않았습니다 | 확인 대기(직접 작성안 가능) |
| model_unavailable | 자동 변환을 잠시 사용할 수 없습니다 | 다시 준비 / 직접 입력 |

### 동일 내용 저장

확정 저장 결과로 422 reason=no_change를 받으면 오류색이 아닌 안내 토스트 '변경 사항이 없습니다. 현재 확정본(버전 N)과 같습니다' 표시, 입력·열린 초안 유지, 편집 화면에 그대로 머묾. 같은 키 재전송도 같은 안내(HV-25). 첨부 순서만 바꾼 경우는 새 버전 저장 완료로 표시(HV-26).

## 11/30 오후 회의 후속 — 레슨별 세 저장본

| 저장본 | 개수 | 갱신 기준 |
|---|---|---|
| 임시저장본 | 레슨당 최대 1건 | 편집 복구용. 미완성 입력 허용. |
| 최신본 | 레슨당 최대 1건 | 강사의 명시적 확정 저장으로 갱신. 첫 확정 전 없음. 외부 등록 여부와 독립. |
| 등록본 | 레슨당 최대 1건 | 플랫폼별 실제 반영이 확인된 값을 내부에서 구분. 미등록 레슨은 없음. |

- 공통 입력과 플랫폼별 입력을 구분하고 해당 플랫폼에 적용될 값을 계산한다.
- 등록본 갱신은 해당 플랫폼의 실제 반영 확인 후 적용한다. 준비·제출·실패·불명으로 등록본을 덮어쓰지 않는다.
- 최신본에서 해당 플랫폼에 적용될 값과 등록본 내 같은 플랫폼의 확인값을 비교한다.

**회의와 R02 의견을 적용한 설계 기준**

- **D02 보존 범위** — 확정 저장 시 최신본 한 건을 교체하고 과거 확정본 본문은 쌓지 않습니다. 열린 초안의 기준 번호는 충돌 검사용이며, 수락한 작업의 입력과 실제 반영 근거는 업무 기록에 보존합니다. 등록본 한 건은 레슨 단위로 관리하며 내부의 플랫폼별 실제 확인값만 갱신합니다.
- **H4·H5 공통 입력** — 기존 호출은 두 값 모두 생략할 수 있습니다. 레슨 기반 요청은 lesson_id와 lesson_revision을 함께 사용하고 한쪽만 제공하면 400입니다. 최신 확정본인지 검증하고, H5에서 버전을 바꾸면 해당 목표만 다시 준비합니다. H7에서 수락한 기준 버전은 고정합니다.

R02 설계는 오후 회의와 사용자 지시에 따른 최신본 한 건 기준입니다. 공통 계약 채택과 제품 적용은 별도입니다. 물리 정리와 제품 이관은 승인 대기이며 임시저장 기간과 자동저장 방식은 후속 설계 항목입니다.

종전 등록 복합 참조는 이 기준의 설계에서 레슨 ID 참조와 준비·수락 시 최신 버전 검증으로 조정합니다. 수락 후에는 작업 입력과 기준 번호를 고정합니다. 제품의 기존 복합 FK·트리거 설계 변경은 후속 인계 대상입니다.

## PR #70 병합 이후 인계

팀 회의는 레슨별 세 저장본과 최신 확정본 교체를 정했습니다. R03 후속 설계 b65f817은 반영 확인 대상만 등록본에 반영합니다. 준비·제출·실패·불명 동안 마지막 확인값을 유지합니다.

- **등록본 구현 추천안** — 레슨별 논리 등록본을 SQLite lesson_registered_values(lesson_id, target_key)의 대상별 확인값으로 표현합니다. 수락 입력·기준 버전·관측 근거를 연결합니다. 반영 확인에 사용한 수락 입력과 외부에서 직접 읽은 게시값은 출처를 구분합니다.
- **자동저장 추천안** — 반복 자동저장에는 세대 비교를 사용합니다. 현재 세대와 같으면 저장, 직전 세대의 동일 내용 재전송은 쓰기 없이 응답, 나머지는 409입니다. 동일 내용은 객체 키 순서를 정규화하고 배열 순서와 자료 참조를 비교합니다. 영수증 생략의 명시 임시저장 적용 범위는 R03 협의 중입니다.
- **복원 화면 추천안** — 로컬과 서버를 비교하고 양쪽이 바뀌면 사용자가 선택합니다. 확정 직전에는 대기 자동저장을 마쳐 최신 세대로 확정합니다. 같은 기기 복구와 다른 기기의 서버 저장 기준, 저장 간격·로컬 사본 폐기는 R04 협의 중입니다.
- **공통 기준 추천안** — D02·I05·보존 규칙·D09는 ADR-004를 따릅니다. 자동저장 세부 동작과 물리 표현은 협의 중입니다.

제품 호출과 이관에 적용할 조건은 후속 합의와 검증에 연결합니다.

## 12/1 ADR-004와 공동 검토 결과

ADR-004는 편집본·최신본·반영본을 레슨별 최대 한 개의 논리적 데이터 집합으로 확정했습니다. 기존 등록본이라는 용어는 반영본에 대응합니다. 과거 확정본 본문은 누적하지 않으며 수락 입력·실행 기준 번호·명령·결과·관측 근거는 업무 기록에 둡니다. D02/I05의 전량 보존과 이전 5개 대안은 대체됐고 D09 일반 과거 버전 목록·본문 조회는 필수 범위에서 제외됐습니다. 편집 저장은 최신본과 반영본을 바꾸지 않으며 접수·실패·불명은 해당 대상의 마지막 확인값을 유지합니다.

[ADR-004](../../adr/ADR-004_레슨_3종_관리.md) · [공동 검토 기준선](https://github.com/ik-e/chaja-you/commit/d218884134d937098aca07cf7160090b44b0297d) · [PR #69](https://github.com/ik-e/chaja-you/pull/69)

TASK-060 R02 핵심 경로 표본 검토의 종합 판정은 **HOLD**입니다. 세 저장본·승인·관측의 의미는 수용하고, 공동 범위 변경과 상세 구현 조건은 아래에 기록합니다.

| 기준 | 판정 | 근거와 처리 |
|---|---|---|
| C03 / IF-02 | ACK | 레슨 ID와 저장본 종류로 최대 한 개씩 구별. 편집 저장·확정·외부 반영 각각 독립. 승인 입력과 업무 근거는 별도 보존. |
| C04 / IF-02·03 | HOLD | 최신본 준비와 수락 입력 고정 동의. H4/H5 두 필드 공통 스키마 채택은 R01 대기. |
| C05 / IF-08 | ACK | 응답 유실 시 명령 상태 조회. 외부 접수·승인·공개, 미확인·부재·실패를 별도 관측 값으로 구별. |
| C06 / IF-02 | ACK | 내부 관리 종료, 연결 해제, 외부 삭제는 별도 효과. |
| C07 / IF-07·08 | HOLD | 초안 세대 비교, 로컬과 서버 복원, 과거 본문 없이 이전 승인 추적의 상세 검증이 필요. 자동 저장은 외부 동작의 재실행과 구분. |
| C08 / IF-04 | HOLD | 크몽 정확 대상 및 공유 프로필 영향, 대행 허용, 독립 읽기 근거에 R05 협의 필요. 승인/공개 추론 금지. |
| C03 / D02·I05·D09 | CHANGE_REQUEST | ADR-004와 충돌하는 예전 ALL_COMMITTED/일반 과거 버전 조회 참조만 새 보존 기준으로 정렬. R01 공통 정규화 항목. |

## 크몽 IF-04 — 임시저장 서비스의 심사 제출

- **사용자 행동** — 강사가 기존 임시저장 서비스 한 건의 제출 내용과 대상을 확인하고 심사 제출을 승인합니다. 인증이 필요하면 강사가 크몽에서 직접 인증합니다.
- **대상·공유 영향** — 검증된 외부 계정과 기존 임시저장 상품의 정확한 식별자. 제목은 보조 표시. 정확한 식별 방법은 R05 확인 대기. 상품 입력 변경과 전문가 공용 프로필 변경을 분리. 공유 영향이 불명확하거나 승인 범위를 넘으면 보류.
- **입력 예시** — 총액 20만 원·4회·60분의 합성 작성안을 사용합니다. 실제 제출 여부나 허용 근거는 별도로 확인합니다.
- **관찰 근거** — 사용자 확인 자료에서 최종 체크·제출 완료 화면·승인 대기 안내 기록.
- **접수 관측과 화면** — 동일 계정·동일 대상의 승인 대기 또는 실제 접수 기록을 독립 조회하고 관측 시각·근거를 연결. 정확 경로와 식별 가능성은 R05 확인. 화면에서는 심사 접수·승인·공개를 각각 표시합니다. 접수 확인으로 승인·공개·실제 공개 반영값을 판정하지 않음. 접수만으로 반영본 갱신 금지.
- **응답 유실** — 응답 단절 시 미확인으로 유지. 승인 범위 안에서 허용된 조회 경로만 안내. 재제출 금지 및 대상 확인 불가 시 보류. 안내 문구는 “심사 접수 여부를 아직 확인하지 못했습니다”를 제안합니다.
- **인계** — R05 IF-04 실제 대상·공유 영향·관측 근거. R03 IF-05/08 및 R04 IF-06/08에서 승인·결과 확인 화면과 연결.

[크몽 입력 확인 원본](../../artifacts/planning/lesson-registration-20261126/R02/kmong-user-confirmation.json)

## 12/1 오후 크몽 제출·복원 협의 반영

[화면 설계 근거](https://github.com/ik-e/chaja-you/commit/a6beb7c)

### 합의한 화면과 상태

- 크몽 직접 인증과 차자유 제출 승인을 별도 단계로 표시
- 차자유 요청 수락 불명은 같은 요청으로 내부 조회. 크몽 심사 접수 불명은 동일 상품의 허용된 독립 조회 또는 직접 확인 안내.
- 접수·승인·공개 분리. 접수만으로 반영본 불변. 자동 재제출 0회.
- 같은 기기에서 로컬과 서버가 모두 바뀌면 사용자가 선택. 다른 기기는 마지막 서버 저장본. 자동 병합 없음.

### 자동저장 실측 및 협의 추천안

- 입력이 멈춘 뒤 3초, 연속 편집 중 최대 30초를 측정 시작값으로 사용.
- 서버가 동일 세대·내용 저장을 확인했을 때만 대응하는 로컬 사본 정리. 더 새로운 로컬 입력은 유지. 확정 성공·초안 폐기·로그아웃 시 해당 사본 정리.
- 반복 자동저장은 초안 세대 비교, 동일 재전송은 추가 쓰기 없음. 확정 저장·관리 종료에는 영수증 유지. 명시 임시저장 적용 범위는 R03/R04 협의.

### R05 IF-04 인계

- 검증한 계정과 정확한 임시저장 상품 식별자 및 공유 프로필 영향
- 대행 제출 허용, 사용자가 직접 최종 클릭해야 하는지, 세션 종료 조건
- 동일 상품 접수의 독립 조회 경로·관측값·시각. 근거 미확인 시 직접 제출 안내 유지.

기존 스토리에 크몽 임시저장 상품의 심사 제출을 대표 사례로 연결합니다. 3초·30초와 영수증 범위는 후보이며 제품 실행과 대행 제출은 검증 전입니다.

## 12/1 R02 저장 시나리오 검토표

TASK-060 공동 검토 인계용 설계 기대값입니다. 기존 ADR-004·PR #72와 main c1b5b4e를 대조했습니다. 자동·수동 임시저장 영수증 생략은 R02 추천안으로 유지합니다.

| ID | 상황 | API·DB 기대 결과 | 화면·후속 처리 |
|---|---|---|---|
| S01 | 자동·명시 임시저장, 같은 세대 | 인증 소유자와 현재 세대를 확인하고 편집본만 갱신. 세대 1 증가. 명령 영수증 생략은 R02 추천. | 수동 버튼을 누른 시점의 사본을 서버가 확인한 뒤 완료 표시. 이후 입력은 유지. |
| S02 | 직전 세대의 동일 입력 재전송 | 정규화 내용이 현재 편집본과 같으면 쓰기 0회, 현재 초안과 세대 반환. 객체 키 순서 무시, 첨부 순서·참조 유지. | 저장 확인은 대응하는 로컬 사본에만 적용. |
| S03 | 두 탭이 같은 세대에서 다른 내용을 저장 | 한 요청만 세대 갱신. 뒤 요청은 409 STALE_REVISION. | 진 입력을 보존하고 최신 서버본을 읽어 사용자가 선택. 자동 병합 없음. |
| S04 | 임시저장 응답 유실 | 같은 레슨의 초안 조회. 일치면 추가 쓰기 없음, 상이하거나 확인 실패면 보류 및 비교. | 처리 확인 중 표시. 새 저장의 자동 연쇄 실행 금지. |
| S05 | 확정 직전에 대기 중인 자동저장 | 사용자가 확정하려는 사본을 먼저 저장하고 최신 세대를 검사. 충돌 또는 불명이면 확정 보류. | 충돌 시 입력 유지. 새 입력이 섞이면 확정 범위 재확인. |
| S06 | 확정 전 실패 또는 확정 후 응답 단절 | 커밋 전 실패는 기존 최신본·초안 유지, 새 확정 영수증 없음. 커밋 후 단절은 같은 키로 확정 결과 조회. | 중복 확정 금지. 확정본과 영수증은 원자 처리. |
| S07 | 최신 확정본과 동일 내용, 또는 관리 종료 | 동일 내용은 422 no_change, 초안 유지. 관리 종료와 확정 저장은 요청별 영수증 유지. | 변경 없음 안내, 관리 종료 결과는 같은 키로 조회. |
| S08 | 초안 복원 및 사본 정리 | 같은 기기에서 둘 다 변경 시 사용자가 선택. 다른 기기는 마지막 서버본. 서버 확인과 일치하는 사본만 정리. | 3초/30초는 측정 시작값. 확인보다 새로운 입력은 보존. |
| S09 | 크몽 제출 응답 유실 | 차자유 요청의 수락 불명과 외부 접수 불명을 별도 조회. 같은 상품 접수·승인·공개를 구별. 접수만으로 반영본 변경 0회. | 허용된 조회 근거 없으면 직접 확인 안내. 재제출 없이 HOLD. |

크몽의 정확한 대상 식별, 대행 허용, 독립 관측은 R05 근거 전까지 HOLD입니다. 제품 테스트는 구현 승인 이후에 연결합니다.

### TASK-060 크몽 재준비 인수 사례

합성 시작 상태는 같은 소유자의 레슨 L, 최신 확정 r3(240000원), 열린 초안 세대 7, 수락 전 크몽 작성안(r3)이다. 외부 반영 근거는 없는 경우로 고정한다. 강사가 STANDARD 패키지를 월 4회·회당 60분·VAT 포함 총 200000 KRW로 수정한다.

| 단계 | 입력·행동 | 예상 DB·API 결과 | 남은 검증 |
|---|---|---|---|
| S01·02 임시저장 | 세대 7로 수정 후 같은 입력 재전송 | 열린 편집본 1건, 세대 8, 총액 200000원. 최신 r3 유지. 재전송 추가 쓰기 0회. | R03은 전후 행·세대 비교. R04는 서버 확인 이후 추가 입력 보존 확인. |
| S03 충돌 (독립 분기) | 세대 8이 된 뒤 다른 탭이 세대 7로 다른 가격 전송 | 409 STALE_REVISION. 현재 세대 8과 먼저 저장한 값 유지. | R03은 충돌 필드와 값, R04는 두 번째 탭 입력 보존·비교 화면 확인. |
| S05·06 확정 | r3·세대 8로 확정. 커밋 직전 실패와 직후 응답 유실을 각각 시험 | 직전 실패는 r3·초안 유지, r4·확정 영수증 각 0건. 직후 유실은 최신 r4 1건·열린 초안 0건·해당 영수증 1건. 같은 키 조회 후에도 동일. 과거 확정본문 누적 0건. | R03은 실패 지점별 DB·조회 응답 기록. R04는 결과 확인 중과 저장 완료 화면 대조. |
| H5 크몽 재준비 | 수락 전 r3 작성안에서 같은 L의 r4 선택 | 기존 준비 결과로 수락 불가. 새 준비 결과의 입력 버전 r4, 총액 200000원·4회·60분. 회당 50000원은 환산값. 미확인 필수값은 보류. 외부 제출과 반영본 갱신 각 0회. | R03은 준비 버전·가격 단위·쓰기 범위 확인. R04는 검토 가능 또는 보완 필요 사유와 다음 행동 표시 확인. |
| S09 화면 이해 (별도 모의 분기) | 외부 접수 여부를 관측할 수 없는 결과 주입 | 외부 접수 미확인 유지. 자동 재제출·반영본 갱신 각 0회. | R04는 강사가 도움 없이 현재 상태와 다음 행동을 설명하는지 기록. R03은 제출 호출 횟수 확인. |

**실제 확인한 범위**　R02 문서 대조 및 계산 완료. 크몽 입력 관찰 기록에서 VAT 포함 선택 횟수 전체 금액을 확인했고, 기존 멘토링 사례의 240000→200000원·4회·60분과 대조했다. 200000÷4=50000원이다. 금액과 횟수는 합성 시험값이다. [크몽 입력 관찰 기록](../../artifacts/planning/lesson-registration-20261126/R02/kmong-user-confirmation.json)

**남은 검증**　R04의 main(c1b5b4e)에는 충돌·복원과 접수 미확인 화면의 프로토타입이 있다. 이 가격 사례의 브라우저 시험 및 강사 관찰 결과는 미보고다. 실제 HTTP·크몽 제출도 미검증이다. 직접 준비와 서비스 이용 시 소요 시간·재입력·도움 요청 비교가 남았다.

#### 12월 1일 모의 시험 결과

R03의 12/1 16:14 모의 시험 회신을 R02가 요약했다. 임시 DB와 제품 준비 모듈을 사용했고 이번 시험에 한해 메모리에서 60분을 허용했다. 제품 설정은 그대로다. R02의 독립 재실행 결과는 없다.

| 단계 | R03이 관찰한 결과 | 남은 확인 |
|---|---|---|
| S03 서로 다른 가격 저장 | 먼저 저장한 20만 원이 서버 초안에 남았다. | 두 번째 화면의 22만 원 보존·비교와 실제 HTTP 오류 응답 |
| S06 확정 도중 실패 | 기존 확정 가격 24만 원과 편집 중인 20만 원이 각각 남았다. | 실제 서비스 화면에서 초안을 다시 여는 과정 |
| S06 저장 직후 응답 유실 | 같은 요청으로 조회한 결과 새 확정본 r4와 저장 결과 기록이 각각 1건이었다. | 브라우저에서 다시 접속한 뒤 저장 완료 표시 |
| H5 크몽 작성안 재준비 | 월 4회·회당 60분·총 20만 원으로 작성됐고 검토 가능 상태(ready=true)에 도달했다. 회당 5만 원이 총액에 들어가지 않았다. | 기본 모의 설정에서는 60분을 허용하지 않는다. 실제 지원 범위와 기본 설정에서의 안내 확인 |

#### 기본 설정과 화면 안내 후속 검토

| 항목 | 확인 범위 | R02 추천 |
|---|---|---|
| 회당 60분 | 기본 설정으로 입력했을 때의 실제 응답과 표시 문구는 미보고. | 강사가 입력한 60분을 유지하고 확인이 필요한 항목으로 표시한다. 크몽의 허용 시간으로 단정하거나 다른 시간으로 자동 변경하지 않는다. |
| 가격 충돌 | 서버에 20만 원이 남은 모의 결과와 main 화면 시안의 충돌 분기를 확인했다. 실제 응답 내용과 두 금액의 브라우저 표시는 미보고. | ‘먼저 저장된 가격 20만 원 / 이 화면에서 입력한 가격 22만 원’을 함께 보여 주고 강사가 선택하게 한다. |
| 크몽 접수 | R05는 기존 제품 시험 57건 통과 및 M11~M19 전체 흐름 미검증을 보고했다. 이 사례의 R04 브라우저 시험 결과는 미보고. | 검증된 외부 계정과 그 계정의 상품 식별자를 함께 연결한다. 공용 프로필 변경은 영향받는 레슨을 따로 표시한다. 작성안 준비와 실제 접수는 각각 근거가 있는 단계까지만 표시한다. |

[R05 통합 설계 검토](https://github.com/ik-e/chaja-you/blob/974205cf31c57edb6f9202d4e3228cafa46efc5b/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md#L216)

#### 크몽 상품 식별과 접수 확인 후속 회신

- R05는 검증된 외부 계정과 정확한 상품을 연결하고, 공용 프로필을 바꿀 때 영향받는 레슨을 별도로 기록하는 방향에 동의했다. 관리 목록의 상품 번호는 관찰했으나 임시저장부터 심사 접수 이후까지 같은 상품을 가리키는지 미확인이라 식별자 후보로 둔다.
- R03·R05 기준상 같은 계정의 정확한 상품에서 이번 제출과 연결되는 독립 근거가 있어야 접수를 확인 처리한다. 크몽의 ‘승인 전’ 목록에는 임시저장 상품도 포함된다. 접수 알림 또는 접수 ID 관찰은 아직 없다. 현재는 접수 미확인을 유지하고 자동 재제출을 막는다. 접수·승인·공개는 각 단계별로 표시한다.
- R02는 상품 번호를 후보로 표시하고 실제 연결을 확인할 때까지 접수를 미확인으로 유지하는 방식을 추천한다. 화면에서는 작성안 준비 완료와 크몽 심사 접수 여부를 별도 표시한다.
- main(c1b5b4e)과 협의하자 최신 회신에서 기본 설정 60분 응답, 가격 충돌 응답 내용, R04의 이 사례 브라우저 시험은 미보고다. R03의 접수 상태 검토는 JSON Schema 예시와 독립 SQLite 모형 범위다.

[R05 크몽 심사 접수 근거](https://github.com/ik-e/chaja-you/blob/974205cf31c57edb6f9202d4e3228cafa46efc5b/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md#L41)

#### 기본 설정 60분 입력과 가격 충돌 시험

| 항목 | 확인 범위 | 추천·남은 검증 |
|---|---|---|
| 기본 모의 설정에서 회당 60분 | R03 16:50 회신. 임시저장·확정 저장 성공. 크몽 작성안 준비에서 ready=false, /packages의 invalid, “모의 플랫폼의 선택 조건을 확인해 주세요.” 60분은 보존. 같은 입력에서 시간만 90분으로 바꾸면 ready=true. | R02 추천은 회당 시간 항목을 직접 가리키고 저장된 60분을 유지하는 것이다. 90분은 모의 설정 관측값이다. |
| 20만 원 저장 뒤 다른 화면에서 22만 원 저장 | 모의 시험에서 두 번째 요청이 바꾼 행은 0개이고 서버는 20만 원 유지. 409 STALE_REVISION, 실제 충돌 항목과 열린 초안 여부는 R03 설계 계약이다. | 제품 HTTP 응답 본문과 브라우저 표시를 확인한다. R02는 먼저 저장된 20만 원과 지금 입력한 22만 원을 함께 표시하는 방식을 추천한다. |
| R04 화면 검증 | main c1b5b4e의 화면 시안 이후 이번 사례의 실제 브라우저 관찰은 미보고. | 두 가격의 비교와 60분 보완 안내를 실제 화면에서 확인한다. |
| 크몽 접수 확인 | R05 16:49 회신은 이번 제출과 연결되는 접수 알림 또는 심사 이력을 근거 후보로 제시했다. 허용된 조회 경로와 횟수·기한은 미정이다. | 확인 근거가 생길 때까지 접수 미확인을 유지한다. |

#### R03 회당 시간 안내 합의와 제품 충돌 시험

12월 1일 17:08 R03 회신 기준입니다.

| 항목 | 합의·시험 결과 | 남은 확인 |
|---|---|---|
| 회당 60분 | R03이 입력한 60분을 유지하고 작성안 준비가 막히면 “회당 수업 시간을 확인해 주세요”라고 안내하는 데 동의했다. | 준비 모듈과 크몽 프로필을 R03·R05가 조율한다. 현재 응답은 패키지 전체를 가리킨다. |
| 오래된 화면에서 가격 저장 | R03이 제품의 등록 건 수정 API를 시험했다. 먼저 저장한 요청은 성공했고, 오래된 버전으로 저장한 요청은 409 STALE_REVISION과 현재 버전 번호를 받았다. 서버 버전은 유지됐다. | 레슨 초안 저장 API는 구현 대기다. 실제 응답에서 충돌 항목과 요청값·현재값, 서버 초안 존재 여부를 확인한다. |
| 화면에서 두 가격 비교 | R03은 지금 입력한 22만 원을 남겨 두고 서버의 20만 원과 비교해 선택하는 화면을 R04에 제안할 예정이다. | R04 화면 결정과 브라우저 검증을 기록한다. |

#### S02·S04 임시저장 응답 유실과 save_token

- R02 설계 검토 결과 열린 초안 행(source_edits, 제품 SQLite의 lesson_edits)에 마지막 save_token 한 값만 둘 수 있다. 기존 초안 호환을 위해 NULL을 허용한다. 실제 저장 시 내용·세대와 같은 트랜잭션에서 갱신하며, 동일 재전송이나 충돌 응답에서는 변경하지 않는다. 초안 수명에 따르며 명령 영수증 보존 정책은 적용하지 않는다.
- R03 회신 기준 동일 내용 재전송은 추가 쓰기 없이 200과 현재 초안을 반환한다. 세대와 내용이 모두 다르면 409 STALE_REVISION이고 서버 초안은 유지한다. 재조회 값이 일치하면 현재 입력값이 저장됐다고 표시한다. 마지막 토큰 일치는 내 요청이 마지막 쓰기였는지 확인하는 데 사용한다. 값이 다르면 사용자 입력을 보존하고 비교한다. 조회 실패 시 완료 표시 없이 입력을 보존한다.
- R03의 독립 SQLite 모형 5건과 화면 규칙 모의 시험 8건은 보고된 결과다. 제품 초안 저장 API와 브라우저 검증은 남았다. API에서는 재전송 및 충돌 이후 토큰·세대가 유지되는지, 화면에서는 확인되지 않은 저장을 완료로 표시하지 않는지 확인한다.

## 12월 2일 v0.11 통합 설계 대조

세 저장본의 갱신과 소유·경합 제약부터 대조한다. 월 4회·회당 60분·총 20만 원 사례로 정보 준비와 화면 연결을 확인한 뒤, 삭제·보존 및 물리 구조 선택을 회의에 올린다. 09:25 안내 이후 협의하자에 추가 회신은 없었다.

| 검토 대상 | 판정 | R02 권장안과 근거 | 담당 확인·회의 결정 |
|---|---|---|---|
| IF-02 저장본과 충돌 | 유지·보완 | v0.11 lessons.copies와 R02 분리 구조 모두 편집본·최신본·반영본 독립 갱신을 유지한다. v0.11 last_save_token은 DRAFT 존재 시 필수이고 R02는 기존 초안 호환을 위해 NULL을 허용한다. 신규 초안은 토큰을 내용·세대와 원자 갱신하고 기존 초안은 다음 성공 저장 때 채우는 안을 추천한다. | R03과 저장 재전송·충돌 때 쓰기 0회, 초안 제거 때 토큰 정리, 반영본 동시 갱신 시 덮어쓰기 방지를 검증한다. |
| IF-02 물리 구조 | 회의 결정 | v0.11의 9관계 통합안을 후보로 두되, 초안·최신본·반영본의 독립 갱신, 소유자/외부 대상 참조, 승인 당시 입력 보존을 입증하는 경우에 채택하는 안을 추천한다. R02의 12+2 후보는 제약과 검증 사례를 가져오는 근거로 쓴다. | R01·R03과 같은 경합·삭제 반례를 두 구조에 적용해 정본과 전환 경계를 선택한다. 기존 관계 개수만으로 결정하지 않는다. |
| IF-03·04·07 정보 준비 | 유지·보완 | v0.11의 준비 출처와 차단 범위에 R02의 원래 총액·횟수·회당 시간 및 필드별 안내를 연결한다. 총액 20만 원과 환산값 5만 원을 구분하고 60분을 보존한다. 정확한 계정·상품·이번 제출 증거가 있을 때만 접수를 확인한다. | R03·R05가 회당 시간 오류 위치를, R04가 60분 보존과 20만 원/22만 원 비교를 확인한다. 실제 접수 경로와 브라우저는 검증 대기다. |
| IF-02·08 삭제와 보존 | 회의 결정 | 진행 중인 승인 작업과 레슨 삭제가 겹치면 신규 실행을 막고, 결과 판정·정리에 필요한 승인 입력과 관측 근거를 최소 범위로 보존하는 안을 추천한다. | R01·R03과 삭제 수락 시점, 미확인 작업의 정리 선행 조건, 파기 시점·예외를 결정한다. |

main 5948ddb, 기준선 f54cd10, 독립 설계 a478488의 본문·DDL·저장 구조 사전과 R02 검토표를 정적으로 대조했다. 기존 R03 모의 시험 결과를 재사용했다. 제품 API·동시성·브라우저·실제 외부 접수는 이번에 실행하지 않았다. R02 판정은 저장 의미 유지, 연결 계약 보완 요청, 물리 구조·삭제 정책 결정 대기다.

## 12월 2일 저장 계약 대조와 R04 화면 체크리스트

- IF-02 조건부 동의. R03 9678102의 lesson_drafts는 lesson_id 기본키 한 건에 owner_ref, base_revision, draft_generation, content_json, edit_id, save_token, is_open, updated_at을 둔다. 최신본은 lesson_revisions의 레슨당 한 행, 반영본은 lesson_applied로 분리한다. 임시 SQLite 검증 구조로 수용한다. IF-04에서 같은 플랫폼·종류에 외부 상품이 둘이면 현재 반영본 키(lesson_id, platform, object_kind)만으로 구분되지 않으므로 정확 대상 연결이 필요하다.
- 토큰은 내용을 해석하지 않는 1~64자 문자열이다. HTTP는 생략·null을 허용하고 SQLite TEXT에는 길이 CHECK가 없다. v0.11은 열린 초안에 토큰이 필수다. R02는 새 저장에는 토큰 필수, 기존 NULL 초안은 읽기·복원 후 다음 실제 저장 때 채우도록 추천한다. 내용·세대·토큰은 함께 갱신하고 같은 내용의 직전 세대 재전송은 변경 0회다. 닫힌 초안에서 오래된 세대로 요청할 때 코드가 has_open_draft=True를 고정 반환하는 분기는 실제 열림 여부와 일치하도록 R03 확인이 필요하다.
- IF-03·07 확정할 출력은 /packages/{번호}/minutes_per_session 및 “회당 수업 시간을 확인해 주세요.”이다. 저장된 60분, 4회, 총 200000원을 유지한다. 준비 모듈의 실제 오류 위치·문구 출력과 화면 연결은 별도 검증이다.
- 삭제 영향은 진행 중 등록을 affected_refs로 안내한다. 승인 후 DELETING에서 새 작업을 막고 수락된 업무 및 결과 확인을 허용한다. 모든 수락 업무 종료 및 열린 결과 해소(또는 직접 확인 안내 전환) 후부터 30일을 센다. 승인 입력, 결과·증거 참조, 확인된 반영값과 사용 키를 보존하며 만료 뒤 재사용 방지 최소 키를 별도 유지한다. R03 계약 반영, R01 공통 기준 채택은 별도 판단이다.
- main ebda9e8의 문서와 별도로 R03 브랜치 9678102를 고정해 Python 3.12·임시 SQLite에서 기존 초안 9건, 레슨 HTTP 8건, 관리 종료 서비스 6건·HTTP 3건을 R02가 재실행해 총 26건 통과했다. 브라우저·PostgreSQL·실제 크몽 및 운영 정리 스케줄러는 검증 범위 밖이다.

| R04 검증 대기 | 사용자 행동 | 기대 화면 |
|---|---|---|
| 회당 시간 | 60분·월 4회·총 20만 원을 저장하고 다시 열어 크몽 재준비 | 60분이 남고 해당 패키지의 시간 칸 옆에 합의 문구 표시. 총액은 20만 원. |
| 두 창 가격 | 같은 초안을 연 두 창에서 20만 원, 22만 원 순으로 저장 | 서버 20만 원·내 입력 22만 원을 구분해 표시하고 선택 전까지 입력 보존. |
| 응답 유실 | 저장 응답을 끊고 재조회 성공·불일치·실패 각각 재현 | 같으면 저장 완료, 다르면 입력 보존·비교, 조회 실패면 입력 보존·확인 대기. |
| 목표별 결과 | 모두 보류한 경우와 A만 수락·종료하고 B는 보류한 경우 확인 | 첫 경우 준비 중, 둘째는 수락한 목표 1개 종료와 B 보완 사유 표시. 문안 준비·접수·승인·공개를 구분. |
| 삭제 영향 | 진행 중 등록과 열린 초안이 있는 레슨에서 관리 종료 승인 | 영향 대상을 먼저 표시. 이후 새 저장 차단, 기존 결과 조회 가능, 외부 공고 삭제로 표시하지 않음. |

R04는 항목별로 관찰한 문구·입력값과 통과/실패/미실행을 기록한다.

**11시 R03 계약 대조** — R03이 main d4a35ab의 API 계약에 세 권장안을 반영했다. 새 저장 토큰은 필수이며 기존 초안은 읽은 뒤 다음 저장 때 채운다. 닫힌 초안의 has_open_draft는 false다. 반영값은 검증된 계정과 정확한 상품으로 구분한다. 계정 불일치는 거절한다. 상품 연결·해제 경로와 R04 브라우저 검증은 남았다. 이번 확인 범위는 계약 대조다. [계약 변경](https://github.com/ik-e/chaja-you/commit/d4a35ab)

R03은 07ddf2b에서 세 합의 구현 후 신규 시험 6건을 포함한 전체 264건 통과와 변이 시험을 보고했다. 검증 범위는 합성 데이터와 임시 SQLite다. R04는 체크리스트에 포함된 동작의 화면 시험 결과를 별도 보고할 예정이다. [R03 구현](https://github.com/ik-e/chaja-you/commit/07ddf2b)

## RB-20261202-01 R02 고정 기준 검증

총평 CONDITIONAL. 기준 SHA 8d9c667, 비교 R03 구현 07ddf2b와 main ebda9e8. 고정본에서 Python 3.12·jsonschema 4.25.1로 validate-v03.py PASS(회귀 39건) 및 check-v03-draft.cjs 실행. 제품 PostgreSQL·HTTP·브라우저·실제 플랫폼은 이 기준에서 NOT_RUN. IF별 판정은 R02 대조이며 상대 담당자의 직접 ACK 대기다.

| ID | 판정 | 근거 | 후속 검증·결정 |
|---|---|---|---|
| RB-R02-001 | IF-02 CONFLICT · CONTRACT | v0.3 A11/TX01B·AT08은 DRAFT_SAVE 영수증, 요청 내용 digest, 충돌 판단 전 재전송 조회 및 current_draft 분리를 요구한다. R03 07ddf2b는 마지막 토큰과 직전 세대 동일 내용으로 처리한다. | R01·R03과 정확 재전송 보장 범위를 확정한다. 저장 이후 다른 창이 다시 저장한 뒤 최초 요청이 재전송되는 사례로 영수증 결과와 현재 초안을 검증한다. |
| RB-R02-002 | IF-02·08 CONFLICT · CONTRACT | LC-05는 레슨 일괄 30일 보존·파기를 채택하지 않았다. main ebda9e8의 R03 30일 설계와 차이가 있다. 논리 종료 뒤 새 쓰기 차단·기존 결과 확인은 유지한다. | 현행 v0.3에 맞춰 승인 입력, 관측 증거, 자료·백업의 물리 파기 조건을 별도 결정하고 R03 구현과 이관 요구를 정렬한다. |
| RB-R02-003 | IF-02 CONDITIONAL · IMPLEMENTATION | DDL 및 DraftRead/DraftSave는 이관 초안의 NULL 읽기, 신규 1~64자 토큰, 닫힌 초안 false를 표현한다. 세 저장본의 의미는 유지된다. | AT06 동작별 읽기·쓰기·잠금 순서를 정하고 실제 PostgreSQL에서 초안 저장과 반영값 갱신 경합·부하·이관을 검증한다. |
| RB-R02-004 | IF-03·04·07 CONDITIONAL · HOLD | UI-07에 월 4회·60분·총 20만 원, 회당 5만 원 환산 구분을 연결했다. R03 합의 위치는 /packages/{번호}/minutes_per_session이다. 반영값은 검증 계정과 정확 상품 기준으로 구분한다. | 준비 응답 필드와 R04 브라우저 표시를 맞춘다. R05의 실제 크몽 접수 경로와 상품 연결·해제는 별도 검증한다. |

### R03 모의 검증 후속 반영

main 16b76dc와 Discord 일반의 R03·R05 보고를 대조했다. 아래 결과는 담당자 보고이며 R02 독립 재실행 결과는 아니다.

- RB-R02-001. 첫 창 20만 원 저장, 다른 창 22만 원 저장 후 첫 요청을 재전송하면 충돌을 반환했다. 현재 22만 원은 별도 조회 가능했으며 최초 20만 원 저장의 성공은 재전송 응답에서 확인할 수 없었다. A11의 과거 결과와 현재 초안 분리 요구와 차이가 재현됐다.
- RB-R02-002. 관리 종료 뒤 새 저장을 막고 시험용으로 연결한 수락 업무 한 건의 결과 요약을 확인했다. 제품의 실제 등록 연결과 자료별 보존은 미검증이며 현 구현은 일괄 30일 기준이다.
- RB-R02-004. 월 4회·60분·총 20만 원은 보존됐고 준비는 중단됐다. 안내 위치는 회당 시간이 아닌 요금제 전체였다. 화면 검증은 대기다.
- R03 보고는 기존 시험 57건 중 56건 통과, 1건 실패다. 중첩 가격 수정 후 요금제 제거를 기대한 시험과 현재 값 보존 동작이 달랐다. R02·R03은 명시 삭제와 일부 필드 수정의 기대 동작을 계약에서 먼저 대조한다.
- R05 후속 조회의 API·저장 형식 차이는 IF-08 교차 검토에 연결한다. prior_query_ref만 있는 요청의 저장 가능 여부와 원래 조회의 소유·범위·권한 확인이 필요하다.

RB-R02-005 · IF-02/IF-07 · CONTRACT. R03의 12:45 검토에서 현재 구현의 확정 저장이 초안을 닫는 반면, 고정 v0.3은 최신본 확정과 초안 폐기를 별도 동작으로 구분한다는 차이를 확인했다. R02 추천은 확정 저장 뒤 초안을 계속 조회할 수 있게 유지하고, 별도 폐기 요청 뒤에만 조회에서 사라지는지 R03·R04가 같은 사례로 검증하는 것이다. v0.3 정적 검증은 R03 보고 기준 통과이며 제품과 화면 시험은 대기다.

### RB-20261202-02 R02 계약 대조

- 공지 기준 RB-20261202-02, 고정 c17e86a, 비교 main 61c99e8. R02 중간 판정 CONDITIONAL. 공지의 기준선 이름과 고정본 문서의 표기가 달라 SHA를 기준으로 대조했다.
- IF-02·IF-08 CONFLICT (RB-R03-001 참조). A15에서 명령 키를 경로에 넣으면 점 세그먼트가 URL에서 정규화될 수 있다. R03·R05 제안처럼 쿼리로 받아 디코딩한 정확 키를 조회하고 소유·명령 종류 범위를 유지하는 방향에 R02도 동의한다. 수정 후 영수증·현재 초안 분리, 예약 상태, 중복 쓰기 0회 및 특수 키의 실제 HTTP 왕복을 함께 확인한다.
- IF-03·04·07 최종 합의 대기. R01 수신 기록의 회당 60분 필드 경로와 원본 보존을 유지한다. LC-05의 데이터별 보존을 적용하고 일괄 30일은 기존 구현 전환 대상으로 둔다. 물리 파기 및 실제 외부 실행 HOLD 유지.
- 이번 실행은 R01 수신 기록과 main의 R03 검토·R05 회신 대조다. R03 공식 validator PASS는 담당자 보고다. 실제 PostgreSQL·HTTP·브라우저 재검증은 미실행이다.

### RB-20261202-03 R02 개발 준비

- R01 확정 RB-20261202-03(d810814), DEV-BASELINE-20261202(154b5b8), 제품 출발점 main 61c99e8. A15 쿼리 방식을 설계에서 확인했다. 원본 키를 UTF-8로 한 번만 복원하며 trim·정규화 없이 소유자와 명령 종류로 조회한다. RB-R03-001 설계 보완 반영, 실제 HTTP·프록시 왕복 검증과 직접 IF 합의 대기.
- R02는 PostgreSQL 데이터 의미·DDL/제약과 합성 준비 입력·결과·검증 조건을 맡고, R03은 기존 app/store의 트랜잭션·명령 영수증·API 연결을 맡는 안을 제안한다. 신규 DB·이관 파일의 소유자와 잠금 순서를 함께 결정한다.
- 로컬 준비는 제품 경로에서 Python 3.12·uv 환경과 fake extractor 시험을 우선 재현한다. 현재 psql은 PATH에서 확인되지 않고 Docker 데몬은 접속 불가다. PostgreSQL 구동·드라이버 및 이관/경합 시험은 NOT_RUN. 신규 구현 TASK 활성화와 실제 외부 실행은 별도 승인 범위다.

### RB-03 PostgreSQL 이관 책임과 로컬 준비 확인

- R03의 12월 2일 회신으로 R02의 DDL 의미·제약·합성 입력과 R03의 트랜잭션·영수증·API 연결 책임이 일치했다. R02가 신규 마이그레이션 파일과 적용 전후 불변 조건을 관리하고 R03이 Store에 적용해 트랜잭션과 함께 통합 시험하는 안에 R02도 동의한다. 정확한 파일 경로는 신규 TASK 배정 후 맞춘다.
- PostgreSQL 14.24·psycopg 3.2.10을 첫 공동 로컬 검증 조합으로 수용한다. 개발 기준상 PostgreSQL은 확정이며, 공통 배포 버전과 driver 채택은 배포 환경 및 호환 결과를 R01과 맞출 항목이다. R03이 확인한 잠금 순서는 계정 → 명령 기록 → 레슨·업무 행이며 다중 대상의 결정적 순서는 담당자 합의 대기다.
- 제품 시작점 61c99e8의 깨끗한 임시 사본에서 Python 3.12 환경으로 dev.py test r02-preparation 실행, 61건 통과. 기존 mock 단위 시험 재현 결과다. 잠금 파일을 통한 uv 환경 동기화와 PostgreSQL 연결·이관·동시성 시험은 미실행이다.
- 공동 검증은 빈 DB의 고정 DDL 적용, 기존 토큰 없는 초안 읽기와 다음 저장, 응답 유실 뒤 정확 키 재조회·현재 초안 분리, 두 세션의 동시 변경에서 유실·중복 방지, 다중 대상의 동일 잠금 순서, 관리 종료 후 보호 참조 유지로 잡는다.

#### PostgreSQL 잠금 순서와 통합 확인 범위

- R03과 잠금 순서를 계정 → 명령 기록 → 외부 계정 → 레슨 → 업무 → 접근 → 외부 대상으로 맞춘다. 같은 종류를 여러 개 잠글 때 ID 오름차순을 적용한다. 접근 철회처럼 접근 행만 필요한 동작은 레슨 잠금을 기다리지 않는다. 이관은 R02가 파일을 관리하고 R03이 고정 DDL을 Store에 적용한다. 파일 경로는 신규 TASK 배정 후 합의한다.
- R03은 PostgreSQL MOCK으로 공동 조건 6개 중 5개 확인을 보고했다. 반대 순서 동시 요청에서 교착이 없었다는 관측은 새 다중 대상 경로 전체의 검증을 대신하지 않는다. 현재 관리 종료의 미수락 업무 잠금은 ID 순으로 적용한다.
- R03의 PostgreSQL MOCK API가 main 3ebba775에 병합됐다. R03 보고 기준 PostgreSQL 14.24 시험 모듈 11개 및 기존 앱 시험 272건 통과. R02 독립 PostgreSQL 이관·동시성 재실행과 R02 준비 모듈·R04 화면·R05 실제 모듈 통합은 대기한다. 배포용 버전과 드라이버 결정은 R01과 맞춘다.

[R03 구현 계획·검증 기록](https://github.com/ik-e/chaja-you/blob/3ebba775/product/lesson-registration/tests/modules/app/PLAN.md#L436)
