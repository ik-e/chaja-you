# DB 재설계 독립 검증 최종 보고서

**chaja-you | 음악 레슨 등록 지원 서비스 | 2026-12-11 (KST)**

- 요청자: R01
- 문서: 8단계 통합 최종 보고서 (1~7단계 독립 검증 결과 취합)
- 검증 대상: DB 설계 V03 및 물리 DDL V02의 지정 고정 커밋
- 판정: **정적·스키마·모의 검증 범위 완료 / 실제 DB 및 서비스 통합 검증 미완료 / 구현·배포 적합성 승인 보류(REAL 및 기존 HOLD 유지)**
- 근거: [검증 인계서](00-handoff.md), [1~7단계 산출물 및 증거](#12-증거-목록과-재현-방법), 최신 7단계 체크포인트. 본 보고서는 원본 수정안의 채택·구현 또는 배포 승인을 의미하지 않는다.

## 1. 최종 결론 및 의사결정 요약

### 1.1 전체 판정

DB 설계 V03은 업무 요청과 영속 작업을 분리하고, 5개 테이블과 33개 컬럼을 중심으로 계정·레슨·플랫폼·작업 정의·작업 기록을 표현한다. 43개 요청 유형, 75개 이벤트 정의(REQUEST 29, START 23, END 23), 18개 의미 가드 및 10개 트랜잭션 계약을 정적으로 추적하였다. 주요 참조 대상의 존재, 그래프 구조와 종료 연결, V02 물리 구조의 대응 관계는 확인되었다. 단, 구조상의 정합성은 업무 의미의 완전성이나 실행 가능성과 동일하지 않다.

현재까지의 증거에서 **확인된 정적 설계/DDL 결함 2개**, **문서 설명 오류 1개**, **설계 누락 5개 근본 원인**, **버전 차이 및 조건부 버전 위험 2개**, **잠재 위험 12개**, **별도 구현·정책 미확인 4개**를 관리한다. 실제 DB 또는 실제 서비스 실행에 의해 확정된 결함은 0개다. 이는 결함이 없다는 뜻이 아니라 실제 환경에서 검증하지 못했다는 뜻이다.

V03의 연결 전 조회 규칙 충돌, 최초 승인 기록과 권한 사용의 경계, 불명 외부 효과의 안전 관측, 실제 효과와 DB 종료 기록의 복구 계약은 구현 전 명확화할 필요가 있다. 특히 동일 외부 대상에 대한 실행 경합과 철회된 권한의 실제 수행 차단은 업무의 핵심 안전 조건이다. 모의 테스트에서 위험을 설명하고 보완 원리를 검토했으나 정확한 PG14/Trusted Writer/Worker에서 이를 입증하지 못했다. 현재 자료로는 실사용에 안전하다는 판정이나 REAL 활성화 승인을 내릴 수 없다.

### 1.2 주요 결과 수치

| 지표 | 결과 | 해석 |
|---|---:|---|
| 요청 유형 / 영속 이벤트 정의 | 43 / 75 | 전체 목록 및 참조 추적 |
| 업무 START/END 쌍 | 23 | 구조 경로·상태 계약 추적 |
| 물리 테이블 / 컬럼 | 5 / 33 | 양방향 선언 수준 매핑 |
| 확인된 정적 결함 | 2 | V03 설계 1, V02 DDL 1 |
| 설계 누락 그룹 | 5 | 실제 서비스 오류 확정 아님 |
| 전체 추적 그룹 | 26 | 문서 오류·버전·위험·미확인 포함; 26개 결함 아님 |
| 6단계 schema / 모델 / guard | 168 / 88 / 49 | 전부 기대값 일치; 반례 포함 |
| 7단계 정적 / schema / 모델 | 9 / 21 / 50 | 전부 기대값 일치; 반례 포함 |
| 실제 PostgreSQL 계획 | 250 (233 + 17) | 전부 미실행/환경 차단; 중복 근본 원인 재현 계획 포함 |
| 실제 PostgreSQL / 실제 앱 실행 | 0 / 0 | 실제 SQLSTATE·EXPLAIN·서비스 통합 결과 없음 |

### 1.3 팀 의사결정 요청

1. **안전 관련 설계 계약을 먼저 보완:** G13의 조회·생성·반영 anchor 규칙, G17의 최초 의사 수락/기존 권한 사용 분리, 퇴역 계정의 제한적 안전 확인, 정확한 effect/END 복구 규칙 및 준비 시 외부 identity 고정.
2. **V03 대응 물리 구조 및 버전 발행 계획 확정:** V-01의 수락 항목별 START 유일성, canonical scope, 이미 발행된 정의의 버전 정책 검증. V02를 그대로 V03 구현의 최종 DDL로 승인하지 않는다.
3. **실제 격리 실행 검증을 완료한 뒤 재판정:** 원본 확보, PG14, 정확한 앱·Writer·Worker·저장소·Registry 환경, 복수 연결/프로세스 경합·fault injection·권한·복원 증거가 필요하다. 보존 기간과 실제 외부 플랫폼 활성화는 본 검증이 결정하지 않는다.

## 2. 검증 기준, 독립성 및 대상 버전

### 2.1 대상 고정

공통 저장소 경로: `docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/`.

| 항목 | V03 논리/업무 설계 | V02 물리 DDL |
|---|---|---|
| 파일 | `db-operations-review-v03.json` | `db-physical-review-v02.sql` |
| 고정 커밋 | `a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f` | `98c3bb826e03b1f5cadf974bdab3211657a90350` |
| Git blob SHA-1 | `962961f61b1cfb3abf01ae379d5541e1d963572a` | `faf3c06e689c7e87f20229687091480acf43b908` |
| SHA-256 | `c8814c8a2a124e06efe07b0a0003f976b68fb8a6bae1b65e5ce6dbba2e730be1` | `09066dd0c35882d56d60a5d114c818caa9681148cb125888aef0f8f0f569832e` |
| 크기 / LF 수 | 524,927 bytes / 92 | 6,828 bytes / 99 |
| 원본 확인 | 1~7단계 커넥터 원문 Base64 decode·hash·JSON parse 확인 기록 | 고정 원본 직접 조회 기록 및 로컬 raw 사본 보존 |
| 8단계 확인 | 전체 로컬 raw 없음. 기존 원문 확인 기록과 추출 증거를 취합 | 로컬 raw 바이트 SHA-256 및 Git blob SHA-1 독립 재계산 일치 |
| 상태 | `PLATFORM_INDEPENDENT_REFINED_REVIEW_CANDIDATE` | PostgreSQL 14 fresh-schema review candidate; 배포·migration 아님 |

[고정 V03 원본](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json) · [고정 V02 DDL 원본](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql).

4단계에서만 추가적으로 DDL L2의 원천 논리 V02(`9345f56c3fbb3b430d2d4ca5c7b58185e1a4667e`, blob `33f5796645c447b18968a2431c441d31c6f9daa2`, SHA-256 `6f9a79c3740e9071651984f6d10fdc503055ab1300b4512ccbe5da1187c3312b`)를 직접 조회하였다. 목적은 버전 차이의 원인 확인이며 지정 검증 대상을 변경한 것이 아니다. 7단계의 기존 제품 계약 일부 확인은 정확 구현 버전의 확보 가능성 확인을 위한 것으로 이전 SQLite 제품의 검증 결과를 V03 결과로 사용하지 않았다.

### 2.2 독립성 및 8단계 자체 확인

- 동일 독립 검증의 인계 자료(01~07 보고서, 체크포인트, 소스·투영·테스트·로그)를 사용하였다. 다른 검증자의 결론, 플랫폼 조사 보고서, 원본 자체의 validation 성과를 검증 결과로 대체하지 않는다.
- 8단계 입력: `independent-db-validation-stage07-revalidated(1).zip` 162개 파일, 별도 첨부 `checkpoint(20261211-082751).md`, `07-deep-review(1).md`, 8단계 인계서. ZIP CRC 검사 성공, 두 별도 보고서 및 인계서의 ZIP 내부 대응 파일과 바이트 동일 확인.
- `evidence/stage07/file-manifest.json`의 160개 해시를 다시 계산해 모두 일치 확인. 매니페스트 자신과 packaging-verification 파일은 원래 제외 대상이다. 파일이 일치한다는 것은 내용의 독립적 실험 재실행을 의미하지 않는다.
- 8단계에서 기록된 schema/model/guard/PG 상태값과 근본 원인 목록을 직접 재집계하였다. 전체 V03 raw의 신규 다운로드, PG 실행, 모델 테스트의 신규 실행 또는 실제 앱 검증은 하지 않았다. 1~7단계의 직접 관측 기록과 8단계의 파일·집계 확인을 구별한다.
- 원본/저장소/운영 DB 수정, 커밋·PR 생성, 실제 외부 플랫폼 로그인·등록·게시·제출은 하지 않았다. 이전 보고서의 원문과 ID는 보존하고 최신 체크포인트만 새로 작성한다.

### 2.3 방법과 판정 단위

정적 분석은 선언/규칙/반례로 판단하며, 표준 스키마 검사는 해당 입력의 형식 허용·거절을 판단한다. Python 참조 모델은 원본의 추적 가능한 규칙 또는 명시한 보완 가정에 대한 논리적 검증이다. 실제 PG14 및 서비스 테스트와 분리한다. 심각도는 영향 기준이며 증거 확실성과 독립적이다. `D`는 정적 결함(문서 설명 오류 D-03 별도), `O`는 설계 누락, `V`는 버전 차이, `R`은 잠재 위험, `U`는 미확인이다. 명시적 HOLD와 플랫폼 의존 사항은 별도 관리한다.

## 3. 1~7단계 수행 결과 통합

| 단계 | 수행 및 산출물 | 남은 범위 / 최종 상태 |
|---|---|---|
| 01 원본 고정 | 두 지정 커밋/hash/blob 확인, V03 JSON parse, V02 raw 보존, DB 목표 버전 PG14 확인 | BLK-01 V03 전체 로컬 원문 미확보. 완전한 오프라인 재현 불가 |
| 02 V03 단독 | 14 top-level keys, 75 이벤트·43 요청·18 guards·10 tx, 구조·업무 의미 추적. 기존 DB-201~209. 대표 schema 16개 입력 검사 | 전체 END envelope/모든 조건 조합·실제 writer 미검증. 의미 수정 필요 |
| 03 V02 단독 | 99행 원문, 5 테이블·33컬럼·24 CHECK·키/함수/트리거/인덱스 전수 검토. DB-V02-001~015; 2단계 schema 재실행 | PG 카탈로그·제약·권한·삭제·경합 실행 미확인 |
| 04 교차 검증 | 5/33 양방향 매핑, 요청/이벤트/상태/tx/guard 책임 분리. 원천 논리 V02와 V03 비교, 25개 근본 원인 그룹 | V03 대응 DDL/발행/배포 구현 미확인. 버전 차이 자체는 결함 아님 |
| 05 실제 DB 실행 | 233개 계획 및 격리 runner, fixtures·경합·commit/abort·dump/restore 계획. 실제 실행 시도는 DB 생성 전 exit 2 | 233개 전부 BLK-02, 실행 0. 스크립트의 실제 PG 호환성도 미검증 |
| 06 서비스 시나리오 | 353 구조 경로, 108 전역 예외, 295 오류 비교; schema 168, 모델 88, 가드 49 검사. 신규 근본 원인 0 | 실제 앱/Writer/DB 미실행. 전체 END envelope 표준 검사 미완료 |
| 07 심층 검증 | 정적 9, schema 21, 모델 50 및 Python thread 경합. 원본/투영 검사 15개. 6단계 재실행. DB-701/O-05 추가 | 신규 PG 계획 17개 모두 차단. 실제 executor/권한/store/성능 미확인 |
| 08 최종 통합 | 근본 원인 재검토, 커버리지·집계·증거 연결, 보고서 및 체크포인트 작성 | 보고서 완료와 전체 검증 통과는 구별. BLK-01/02 및 기타 구현 검증 보류 |

## 4. 전체 검토 대상 및 구조적 검증

### 4.1 V03 업무/스키마 커버리지

| 대상 | 관측된 검토 범위 | 결과 및 해석 |
|---|---:|---|
| JSON 최상위 구조 | 14 | 원문 파싱 확인 기록 |
| 객체 / 배열 / 키 | 7,619 / 2,738 / 21,152 | 원문 토큰 스캔 중복 키 0 (2단계) |
| 전체 이벤트 정의 | 75 | REQUEST 29 + START 23 + END 23; ID 중복 없음 |
| 요청 유형 | Q01~Q43 | 영속/조회/일시/HOLD 구분; 43개 요청이 모두 별도 영속 REQUEST는 아님 |
| 내부 JSON Schema 참조 | 304 | 미존재 참조 0; 만족 가능성 전체 입증 아님 |
| allowed_ops_ids 역할 연결 | 179 | 미존재 대상 0; 실제 역할·값 정합성은 writer 책임 |
| START graph / 노드 / 분기 | 23 / 108 / 376 | 구조적으로 미도달 노드 0, 종료 경로 없는 노드 0 |
| 유한 구조 경로 | 353 | RECORD_END 290, RECONCILE_WITHOUT_END 51, DIAGNOSTIC_ONLY 10, NO_WORK 2 |
| 전역 예외 선언 / END 오류 코드 비교 | 108 / 295 | 오류 코드 대조 불일치 0; 예외 주입 결과 아님 |
| 의미 가드 / 트랜잭션 계약 | 18 / 10 | 정의와 책임을 추적; 실제 writer/DB tx 증명 없음 |
| 전체 이벤트 END | 23 | 직접 계약 추적, 일부 END.data 표준 schema 검사; 전체 END envelope 표준 테스트 미완료 |

전체 요청/작업 명칭, 입력·출력·ref 역할 및 조건은 [02 보고서](02-v03-design-review.md) 5~7절, [04 보고서](04-design-ddl-mapping.md) 5~7절, `evidence/04-event-mapping.psv`, `evidence/stage07/requests-coverage.tsv`, `tasks-coverage.tsv`, `guards-coverage.tsv`, `transactions-coverage.tsv`에 전수 기록되어 있다. 관계 대상이 존재한다는 사실과 정확한 의미 계약이 성립한다는 사실은 다르다.

### 4.2 물리 테이블 및 컬럼 필요성

| 테이블 / SQL 위치 | 컬럼(전수) | PK/FK/UNIQUE/CHECK | 필요성 및 검증 경계 |
|---|---|---|---|
| `accounts` L27–35 | id, google_sub, settings, created_at, updated_at, retired_at (6) | 1/0/1/4 | 자체 계정·주체·설정·생명주기. 인증정보 본문 저장소와 분리. 실제 principal/세대/secret 관리 확인 필요 |
| `lessons` L36–48 | id, account_id, draft, latest, applied, materials, created_at, updated_at, retired_at (9) | 1/1/0/6 | 편집본·확정본·관측 반영본의 의미 차이, 자료와 소유. 마지막 본/anchor/관측 고유성은 추가 계약 필요 |
| `platforms` L49–56 | id, name, is_supported, homepage_url, reference, created_at, updated_at (7) | 1/0/0/5 | 플랫폼 식별·지원 여부·규칙 참조. 지원 플래그는 실제 실행 허용과 다름 |
| `operations` L57–64 | id, type, actions, data_schema, ref_rules (5) | 1/0/0/5 | 불변 버전 정의와 실행/검증 계약. seed/registry 발행·복원 확인 필요 |
| `operation_records` L65–73 | id, account_id, ops_id, record_refs, data, created_at (6) | 1/2/0/4 | 의사·시작·종료/증거/인과·소유 기록. role/현재 권한/실행 claim은 단순 형태 제약 이상의 검증 필요 |
| 합계 | **33** | **5/3/1/24** | 선언 전수 대조, 실제 카탈로그 아님 |

추가 집계: 명시 NOT NULL 21 + PK 5, nullable 7, DEFAULT 11, IDENTITY 2, 명시 인덱스 5(END partial unique 포함) + PK/UNIQUE 자동 인덱스 예상 6, 함수 5, 트리거 3. FK 3개 모두 선언상 `ON DELETE RESTRICT`. 실제 실행에 의한 검증은 미완료.

- 5개 물리 JSON 계약: `accounts_settings`, `lessons_materials`, `lessons_draft_latest`, `lessons_applied`, `platforms_reference`.
- 5개 인덱스: `uq_operation_records_end_start`, `ix_records_account_time`, `ix_records_ops`, `ix_records_refs`(GIN), `ix_lessons_owner`(활성만 partial).
- 5개 함수: `valid_refs`, `valid_material_urls`, `valid_settings`, `guard_record_insert`, `reject_mutation`.
- 3개 트리거: `records_insert_guard`, `immutable_operations`, `immutable_records`.

선언된 데이터의 업무상 용도는 추적 가능하다. 별도 queue/claim table, 자격 증명 테이블이나 모든 의미 규칙의 DB CHECK가 없다는 사실만으로 결함으로 판정하지 않는다. 별도 writer/registry/isolated storage에 책임을 부여한 원본 구조를 존중하되 실제 책임 이행을 별도 검증해야 한다. 전체 컬럼 및 객체별 원문 위치·책임은 [03 보고서](03-v02-ddl-review.md) 2절, [04 보고서](04-design-ddl-mapping.md) 3~4절 및 `evidence/stage07/column-coverage.tsv`, `physical-object-coverage.tsv`를 참조한다. 실제 운영 데이터량이 없으므로 필드의 비용 최적성이나 인덱스의 충분성은 확정하지 않는다.

## 5. R01 공통 8개 검증 기준별 판정

| 기준 | 수행한 검증 및 대표 근거 | 평가 | 남은 검증 |
|---|---|---|---|
| 1. 서비스 동작 및 작업 정의의 충분성 | Q01~43/23 작업 추적, 정상/실패/사용자 개입/취소/복구. D-01, O-02/03/05, R-03 | 정의 범위는 구조화, 일부 핵심 계약 불충분 | 최초 권한·identity·안전 관측·staged 취소, HOLD 정책 및 실제 시나리오 |
| 2. 물리 테이블·필드 필요성 | 5/33 전수 양방향 매핑, DRAFT/LATEST/APPLIED 및 event 정의/기록 분리 | 저장 책임 대응 확인, 운영 최적성 미확인 | JSON 크기·조회 부하·보존·중복 비용, writer/외부 저장소 필요성 검증 |
| 3. 데이터 형식 및 제약의 정확성 | PK/FK/CHECK/인덱스 등 전수 정적 검토, 2/6/7단계 schema, D-02, R-04/06/11, V-01 | 정적 결함·형식과 의미의 격차 존재 | PG14 250개 계획, 전체 END envelope, schema+writer 강제 및 실제 값 검증 |
| 4. 동작 순서·분기·입출력·상태 변화 | 그래프 108노드/376분기/353경로, 88개 모의. D-01, O-01/04/05 | 구조 연결 확인, 의미·복구 분기 보완 필요 | 실제 state transition, causal/commit 순서, fault injection, END exactly-once 기록 |
| 5. 작업 간 참조 및 의미적 정합성 | 304 schema refs, 179 역할 링크, G01~18. O-01/02/03/05, R-04/06/08 | 존재 검사와 의미적 문제 구분; 일부 누락/위험 | principal, exact role/anchor/identity/version, cross-owner, payload refs 일치 |
| 6. 오류 대응·동시성·복구 | 6단계 guard 및 장애 시나리오, 7단계 C4-T08 thread 모델, O-04, R-02, V-01 | 모의 반례와 원리 확인; 실제 안전성 미확인 | PG 다중 연결, 실제 handoff gate/fencing, crash/commit unknown/복원, SQLSTATE |
| 7. 정보 중복 및 불필요한 보존 | 3본 의미 구분, 최소 원본·version pin, STAGED 보호, R-03/04/11/15, U-03 | 개념은 확인, 실물/보존 정책 미결 | 목적별 보존·파기, 로그/PII/secret, 백업 삭제, 실제 정책 H04 |
| 8. 실제 구현 및 검증 가능성 | 원본·추출·테스트·모형·runner 준비, V02/03 매핑, U-01/02/04 | 재현 자료 확보, 실제 구현 가능성 최종 확인 불가 | BLK-01/02, 정확한 V03 앱/Writer/Worker/Registry, 배포 권한, 성능/restore |

**8개 기준 모두 검토 범위에 포함되었지만 8개 기준 모두 통과했다는 판정은 아니다.** 특히 3·4·5·6·7·8번은 실제 시스템 및 보존 정책에 대한 증거가 부족하다. 임의 가중치나 점수로 전체 통과율을 산출하지 않는다.

## 6. 검증 방법, 실행 결과 및 시나리오

### 6.1 실행 수준별 증거

| 수준/단계 | 수행·기대 일치 | 무엇을 확인했는가 / 한계 |
|---|---|---|
| 원문 정적 (2~4단계) | 구조 전수 추적 및 양방향 매핑 | 대상/규칙의 존재와 정적 반례. 실제 제약 실행 아님 |
| 대표 schema (2단계) | 16/16, 5개 조각 meta 검사 | 의도적 허용/거절 포함. 3단계 재실행을 신규 수로 합산하지 않음 |
| 설계 추적 (6단계) | 353 경로, 108 global exits, 295 비교 | 선언 조건 라벨 추적. 모든 조건이 실데이터로 충족된 것은 아님 |
| schema (6단계) | 168/168 (허용 85, 거부 83) | 52개 REQUEST/START + 11 END.data + APPLIED/CREATE_GOAL 2개, 65 roots. 전체 END envelope 아님 |
| 모델/guard (6단계) | 88/88 및 49/49 | 233개 모의 메서드 단계와 상태 assertion; PG 계획 233과 다른 숫자 |
| 정적/schema/model (7단계) | 9/9, 21/21, 50/50 | 80개 신규 수준별 검사, 일부 약한 모델 반례·보완 후보·thread 경합 포함 |
| 원본/투영 검사 (7단계) | 15/15 | raw V02 및 일부 V03 투영 canonical hash 확인; V03 raw 로컬 대체 아님 |
| 실제 PostgreSQL (5/7단계) | 0 실행, 233+17 계획 차단 | 실제 통과 0, 실제 실패 0, 미실행 250; SQLSTATE·EXPLAIN 없음 |
| 실제 앱/Writer/Worker | 0 실행 | 정확한 V03/PG14 대응 구현과 환경 미확보 |

환경 기록: Debian GNU/Linux 13, Python 3.13.5, jsonschema 4.26.0 (6/7단계). `Draft202012Validator`, `FormatChecker` 사용. PG14 서버·클라이언트 및 Docker/Podman 부재, 네트워크 DNS 제한. 이전 5단계 runner 실행 시 DB 생성 전 `docker executable unavailable`, exit 2. 7단계 기존 runner 재시도와 신규 runner 역시 차단. 원본 DDL 설치/fixture SQL/actual concurrency/복원/권한 검증 결과가 없다. 8단계는 실행 기록을 재집계했으며 환경 개선이나 실행 재시도는 요청 범위에 포함하지 않았다.

### 6.2 서비스 시나리오 검증 결과

| 업무 범위 | 모의/정적 관측 | 실제 검증의 경계 |
|---|---|---|
| 계정 가입·설정·퇴역·복원 | 가입 중복, 가상 소유/세대 차단, 마지막 권한·현재 lifecycle | 실제 Google 검증·계정+event 원자 커밋·동시 가입 미검증 |
| 레슨 저장·삭제·변환 | DRAFT/LATEST 분리, UUID 충돌, 마지막 본 보호, CONVERT 후보와 SAVE 분리 | 실제 PG 제약/접수 순서/권한 미검증 |
| 자료 저장·STAGED·정리 | 자료 첨부·취소·고아 자원·attach/dispose 경합 후보 | 실제 immutable storage·취소 tombstone 계약·파기 H04 미확정 |
| 승인·인증 자원 | ACCESS/RETAIN/외부 변경 승인 분리, 만료/철회·재인증, 최초 의사 G17 반례 | 실제 인증·비밀 저장소/권한 gate 미검증 |
| 연결 및 조회 | unbound READ→LINK 규칙 충돌, 지연 UNLINK A→B, stale reflection | exact anchor 및 실제 조회·연결 writer 미검증 |
| AI/준비 | source/rule/model/asset pin, 복수 identity 입력 모호, grounding·변환 후보 | AI 실제 호출·전송·모델 사용 근거·검증된 규칙 미확인 |
| 외부 변경 승인·수락·실행 | 목표 partition, exact accepted item, claim, duplicate, partial/unknown, 취소·철회 | 실제 PG unique, multi-worker/dispatch/external effect 미실행 |
| 관측·반영·복구 | VERIFY/REFLECT 분리, commit/rollback/unknown, 오래된 관측 차단, 재전송 금지 후보 | 실제 트랜잭션·외부 관측·복원·stale worker fencing 미실행 |
| 비영속 조회 및 HOLD | 단순 조회/진단과 업무 event 구분, 보류된 요청/실행 범위 유지 | 실제 활성화 여부 별도 결정, 플랫폼 사실 제외 |

6단계 88개 시나리오 주분류: 정상 22, 실패 22, 복구 11, 취소 5, 중복 4, 부분 4, 불명 6, rollback 6, HOLD 3, 중단 2, 지연 1, 사용자 입력 2(주분류는 `evidence/stage06/coverage.json` 참조). 상세 fixture 및 before/after, DB 기록 기대, 실행 수준은 [06 보고서](06-service-scenarios.md) 7절 및 `scenario-index.tsv`, `scenario-state-deltas.json`, `model-results.json`에 있다. 모형에 삽입한 정책 후보는 원본 요구로 승격하지 않는다.

### 6.3 핵심 동시성/복구 실험 (7단계 C4-T08)

| 테스트 | 사전조건/기대 | 모의 실제 관측 | 판정 한계 |
|---|---|---|---|
| S7-M01 / M02 | 서로 다른 owner 및 LOCAL/SERVER가 같은 검증된 외부 namespace·identity·target이라는 가정. 동일 scope 한 번만 claim | 환경별 분리키는 fake handoff 2; canonical 공유키 후보는 1 | 약한 비교 모델의 반례와 후보 원리. 실제 외부 namespace 동일 여부 및 DB/worker 미검증 |
| S7-M03 | 동일 accepted ref+item_index, 서로 다른 버전 | CLAIMED + DUPLICATE_ITEM, fake handoff 1 | 실제 PG partial index 및 concurrency 미실행 |
| S7-M05 / M06 | 철회와 handoff 경합, 공유 gate vs 검사 후 lock 해제 | 공유 gate: handoff→revoke commit; 약한 모델: revoke commit→handoff | DB 락 수명만으로 외부 효과 보호 불가. 실제 원본 구현이 약한 모델이라는 뜻 아님 |
| S7-M07 / M43 | old worker token/lease 상실·재시작, 미해결 효과 | old FENCED_OR_REVOKED, 신규 SCOPE_BLOCKED | Python JSON round-trip은 실제 process crash/외부 fencing 재현 아님 |
| S7-M08 / M41 | 정확 효과 해소 전 새 실행 금지; 목록 부재만으로 no effect 추정 금지 | 해소 전 SCOPE_BLOCKED; 정확 관측·새 독립 승인 가정 후 claim 가능. 목록 부재는 UNKNOWN | 기존 attempt 자동 재실행이 아님, 실제 관측 및 승인 계약 필요 |
| S7-M26 / M48~50 | 실제 차단/저장소 효과와 DB 기록의 독립 실패, known rollback/commit unknown | 후보 receipt/cleanup/정확한 END 조정 모의 | 독립 durable journal, 실제 crash/DB commit·rollback·store 미검증 |
| S7-S08 / M35 | 이전 accepted APPROVE 없이 최초 APPROVE/DENY 기록 | use guard 문언 적용 시 둘 다 거절, issuance 구분 후보는 둘 다 기록 허용 | 신규 O-05 설계 누락. 실제 writer 실패 및 보안 취약점 확정 아님 |

스레드 순서는 Python `Barrier`/`Event`로 통제했다. 실제 외부 호출 대신 가상 리스트 추가를 사용했다. 원본 계약의 ACCOUNT_GATE → LESSON_GATE → RESOURCE_GATE → EXTERNAL_SCOPE_GATE 순서 및 종류별 정렬은 설계상 경합 감소에 유용하나 DB isolation/lock lifetime 및 실제 dispatch gate의 안전성 증거가 아니다. `deep-results.json` 및 `deep-test-index.tsv`에서 개별 입력, 기대/관측, 가정과 trace를 확인할 수 있다.

## 7. 발견 사항 통합 및 중복 제거

### 7.1 분류 집계 (최종)

| 분류 | 그룹 | 건수 | 판단 |
|---|---|---:|---|
| 확인된 정적 설계/DDL 결함 | D-01, D-02 | 2 | 원문 규칙 충돌/형식 제약 결함, 실제 DB·서비스 재현 없음 |
| 문서 설명 오류 | D-03 | 1 | 별도 집계, 실제 스키마 결함 아님 |
| 설계 누락 | O-01~05 | 5 | 필요한 계약 누락/적용 범위 불명확, 실제 구현 결함 미확정 |
| 버전 차이·조건부 버전 위험 | V-01~02 | 2 | V02 원래 버전의 결함으로 자동 판정 금지 |
| 잠재적 위험 | R-01/02/03/04/05/06/08/09/11/13/14/15 | 12 | 전제·실제 강제 계층에 따라 영향이 달라짐 |
| 별도 구현·정책 미확인 | U-01~04 | 4 | 자료/환경 부족, 해당 통제가 실패할 경우의 조건부 영향 |
| **추적 그룹 합계** | | **26** | **고유 결함 26건이라는 의미가 아님** |

중복 제거 기준: 단계별 DB-201~209(9), DB-V02-001~015(15), DB-701(1)의 원래 ID는 보존한다. 4단계 25개 그룹 + 7단계 O-05(1)로 최종 추적. DB-204/206은 독립 효과와 영속 종료 기록의 복구 경계인 O-04 하나로 합쳤다. DB-208/DB-V02-004는 R-04의 같은 스냅샷 의미 계약으로 연결한다. DB-V02-007은 V-01의 구체적 버전 요구와 R-02의 실제 수행권 위험에 연결되지만 동일 증거를 두 결함으로 합산하지 않는다. DB-V02-005는 버전 발행(V-02)과 정의 유효성 위험(R-05)으로 구분하며 U-04 실제 registry 증거 부재와 연결된다. R-06 같은 넓은 writer 위험은 구체적인 D/O/V와 겹쳐 별도 확정 결함 수에 더하지 않는다.

DB-701/O-05는 기존 O-02와 관계가 있으나 검증 조건이 다르다. O-02는 퇴역 계정의 미해결 효과 관측에 필요한 제한 권한 계약, O-05는 활성 계정에서 최초 승인/거절 기록에 G17 use guard를 적용하는 문제다. 같은 G17과 연관되더라도 수정·검증 대상이 구별되므로 **별도 설계 누락 그룹 유지**. 실제 구현에 작업별 예외가 있다면 재평가한다.

### 7.2 확인된 정적 결함 및 문서 설명 오류

#### D-01 — 연결 전 외부 조회와 null anchor의 규칙 충돌 (DB-201)

- 분류/심각도: 확인된 정적 설계 결함 / High. 기준 1·3·4·5.
- 위치: V03 `/operations/60/actions/semantic_rules`, 해당 START의 `data_schema.binding_anchor_id`, `/semantic_guards/12`(G13), Q16; V02 L70은 null을 JSON으로 표현할 수 있음.
- 사전 조건·기대: 아직 연결하지 않은 외부 공고를 READ하여 LINK에 필요한 사실을 확인할 수 있어야 한다.
- 관측: READ 규칙은 unbound일 때 null을 허용하나 G13은 명시적인 신규 생성에만 null을 허용한다고 기술한다. G13을 문언대로 READ에도 적용하면 정상 최초 조회가 거부된다. 이는 원본 내부 충돌이며 실제 외부 조회는 실행하지 않았다.
- 재현/영향: 02 §8 DB-201, 04 §8.1, S6-J130/131 및 M045/046, S7-M36 관련. 최초 연결과 반영 단계의 의미 혼동, 정상 연결 불가 가능성.
- 개선: G13을 READ/EXECUTE/REFLECT별로 분리하고, READ unbound 예외와 CREATE 최초 관계 규칙을 별도 명시한다. old binding의 지연 반영은 기존 anchor 비교를 유지한다. 실제 writer에서 정상/비정상 null 테스트 필요.

#### D-02 — URL 제약의 hostless 주소 허용 (DB-V02-010)

- 분류/심각도: 확인된 정적 DDL 결함 / Medium. 기준 3.
- 위치: V02 L11~16(`valid_material_urls`, L14 정규식), L52(`homepage_url` CHECK).
- 사전 조건·기대: URL로 저장되는 값은 최소한 요구된 scheme/유효한 호스트를 갖춰야 한다. 자료 URL의 실제 저장소 소유/불변성은 별도 계층 책임이다.
- 관측: `https:///`, `https:///path`와 같이 호스트가 없는 값이 금지 문자가 아닌 `/`로 정규식에 들어갈 수 있다. Python ASCII 근사 및 일반 URI schema 검사에서 반례를 확인했다. 실제 PostgreSQL 정규식 수용과 SQLSTATE는 미실행이다.
- 재현/영향: 03 §4 DB-V02-010, 04 §8.1, 05 S05-076/077/104/105 계획, S7-S07/J18. 잘못된 홈페이지/자료 참조를 저장할 수 있는 정적 제약 문제.
- 개선: 실제 URI 파서와 유효 host 검사, 저장소 URL은 허용 authority 및 immutable/non-bearer 조건까지 writer/store에서 검사. 정상 URL/hostless/서명·query 조건을 실제 PG/앱에서 검증.

#### D-03 — settings default에 대한 설명과 DDL 값의 불일치

- 분류/심각도: 문서 설명 오류 / Low. 기준 3·5.
- 위치: V03 `/shared_rules/account/physical/0` 및 `/physical/tables/accounts/2`, `/shared_rules/account/physical/1`; V02 L30.
- 기대/관측: 설명은 기존 SQL이 이전 settings default라고 하지만 고정 V02에는 이미 `SERVER/null/null`과 대응하는 기본값이 있다. 기존 04 §8.1 근거 보존(별도 새 실행 없음).
- 개선: 설명이 참조한 SQL 버전 또는 문구 정정. 실제 default 불일치나 서비스 오류로 재집계하지 않는다.

### 7.3 설계 누락 (5개 근본 원인)

#### O-01 — 사용자가 확인한 UNLINK 연결 세대 미고정 (DB-202)

- 분류/심각도: 설계 누락 / High. 기준 1·4·5.
- 위치: V03 `/operations/17` Q17, `/operations/18` Q18, `/operations/40` SET_EXTERNAL_BINDING.
- 입력/기대: 사용자 UNLINK 의사가 anchor A일 때 기록되고 실행 전에 RELINK로 B가 만들어져도 B를 제거하면 안 된다.
- 관측: Q17에는 요청 시 기대 anchor가 없고 Q18에는 previous_anchor_id가 있다. UNLINK 작업은 실행 당시 previous_binding을 사용하여 의사와 대상의 연결 세대가 어긋날 수 있다. S6-M048/049, J127~129; S7-M36은 지연 반영과 관련한 보완 모델이다.
- 영향/개선: 사용자 의사의 대상과 다른 현재 연결을 제거할 위험. Q17에 expected anchor 또는 정확한 불변 접수 기준을 명시하고 현재 값과 다르면 거절·재확인. 실제 ingress/writer 구현은 미확인.

#### O-02 — 퇴역 계정에서 미해결 효과를 확인할 안전 관측 권한 계약 부족 (DB-203)

- 분류/심각도: 설계 누락 / High. 기준 1·5·6.
- 위치: V03 `/operations/68` VERIFY_EXTERNAL `ref_rules`, G17, `/shared_rules/account/lifecycle`.
- 입력/기대: 외부 효과 불명 상태에서 계정을 종료하면 일반 접근권한은 차단되면서 가능한 범위의 안전 관측 또는 안전 차단 유지가 명확해야 한다.
- 관측: retired safety observation은 허용하지만 필수 current_access_approval와 identity, G17의 현재 권한, 이전 activation 불허가 함께 요구된다. 종료 후 좁은 권한을 생성·검사하는 계약이 불명확하다. S6-M044/077, S7-M09/M41.
- 영향/개선: 미해결 효과가 영구 차단되거나 기존 종료 권한을 잘못 되살릴 위험. 목적·수명·scope·감사·발급 근거가 명확한 제한 조회 계약 또는 권한 부재 시 fail-closed 및 운영 해소 경로를 명시. 플랫폼의 실제 허용과 실제 권한은 미확인.

#### O-03 — 준비 목표에서 정확한 외부 identity 선택 근거 부족 (DB-205)

- 분류/심각도: 설계 누락 / High(복수 후보 조건). 기준 1·4·5.
- 위치: Q28 `/operations/26/data_schema/$defs/CreateGoal`, PREPARE START/END `/operations/62`, `/operations/63`.
- 입력/기대: 같은 플랫폼에 계정/환경 후보가 복수일 때 사용자가 승인할 정확한 identity를 결정·고정할 근거가 필요하다.
- 관측: CreateGoal의 명시 필드와 PREPARE START refs에는 선택 근거가 없으나 READY의 ReviewedGoal에는 identity가 필수다. 입력 요구 분기는 존재하나 정확 선택·인증 근거를 기록하는 계약이 불명확하다. S6-M059/J132~135, 7단계 추가 구현 시험 없음.
- 영향/개선: 의도하지 않은 외부 계정 대상으로 준비/승인할 가능성. 단일 후보 정책 또는 사용자 명시 선택과 exact identity END를 pin, 모호하면 READY 금지. 실제 UI/단일 계정 제한·외부 계정 정책 미확인.

#### O-04 — 실제 효과/권한 차단과 영속 종료 기록 사이의 복구 계약 누락 (DB-204 + DB-206)

- 분류/심각도: 설계 누락 / High. 기준 4·5·6.
- 위치: V03 `/operations/56/actions/nodes` A32 BLOCKED→A33 ROLLED_BACK, `/operations/57/data_schema` nonconfirmed END; 관련 U05/U07, D05/D06; `/operations/66/actions/nodes` X24 CONFIRMED→X25.
- 입력/기대: (a) 실제 접근을 차단했지만 DB 종료 기록이 rollback되는 경우 (b) 실제 외부 변경을 확인했지만 END commit이 known rollback인 경우. 실제 효과를 잃거나 반대 사실을 기록하지 않고 안전하게 복구해야 한다.
- 관측: (a) nonconfirmed END가 changed=false와 빈 effects/evidence로 실제 독립 차단 사실을 자체 보존하기 어렵다. 별도 종료 기록의 자체 실패와 durable proof 경계 불명. (b) X25에 COMMITTED/COMMIT_UNKNOWN만 있고 알려진 rollback의 구체적 분기·기록 조정 규칙이 부족하다. 두 현상은 실제 효과와 영속 기록의 동일한 원인 경계로 묶는다.
- 증거: S6-M008/013/043/073~076, J149, S7-S09/M08/M11~21/M26/M43/M48~50; C4-T07, 05 내부 atomic SQL 계획. 실제 외부 효과 발생/DB rollback은 미실행.
- 영향/개선: 실제 접근 차단의 소실, 잘못된 성공·실패 표시, 효과가 존재하는 상태의 재전송 위험. 실제 gate의 durable receipt·정확 이전 START/자원/세대/권한 증명, confirmed rollback과 unknown 구별, 재관측·정확 END 조정과 새 전송을 분리. 저장소/worker 독립 기록의 durability와 실제 실패 주입 입증 필요.

#### O-05 — 최초 승인 의사 기록과 기존 권한 검증 G17의 적용 범위 불명확 (DB-701)

- 분류/심각도: 설계 누락 / High. 기준 1·4·5·8.
- 위치: V03 `/semantic_guards/16` G17, `/operations/50/ref_rules/semantic_guard_ids`, `/operations/50/ref_rules/roles`, `/operations/50/actions/nodes` P01/P02/P03, semantic_rules, Q24/Q25/Q27 및 G02.
- 입력/기대: 정상 활성 계정에서 동일 종류의 이전 accepted APPROVE 없이 처음 유효한 APPROVE 또는 DENY를 입력한다. 둘 다 의사로 기록되고 DENY는 권한을 부여하지 않아야 한다.
- 관측: G17은 exact accepted APPROVE, kind/identity/scope/purpose/expiry/activation/current gate 확인을 요구하고 `ACCEPT_AUTH_DECISION@1.START`에도 연결된다. START의 causal REQUEST는 하나뿐이고 P02는 APPROVE/DENY 모두 기록하도록 정의한다. 문언대로 적용하면 최초 승인 전 이미 승인된 동일 의사가 필요하거나 최초 DENY 기록도 막히는 순환 가능성이 있다. phase별 guard 분리 규칙이 명확하지 않다.
- 증거: S7-S08 원문 연결 검사, S7-M35 최초 수락/사용 조건 비교. use predicate 해석에서 두 입력 거절, issuance validation 후보에서 두 의사 기록 허용. 6단계 S6-G033/34/46/47/48은 기존 승인 사용 검사이며 최초 발급 테스트가 아니다.
- 영향/개선: 초기 권한 기록 경로 중단 또는 우회 구현에서 권한 확인 누락 위험. 의사 수락은 인증 주체·현재 세대·identity/prep·scope·의사 진위 및 G02 결과를 확인하고, 권한 사용은 정확 accepted APPROVE 및 현재 gate를 별도 검증한다. 최초 승인·거절, 이전/다른 종류, 만료/퇴역/복원, 철회 경합을 실제 writer에서 테스트해야 한다. 실제 서비스 실패·보안 취약점은 미확정. O-02와 별도 원인 유지.

### 7.4 버전 차이 및 조건부 버전 위험

| 그룹 / 기존 ID / 심각도 | 원본 위치, 입력 및 관측 | 영향·제안 / 근거·한계 |
|---|---|---|
| V-01 / DB-V02-007 / High | V03 `/physical/transaction_protocol/rules/4`, G15, `/operations/66`은 동일 first accepted ref+item_index across versions에 대해 START unique를 요구. V02 L74는 END 유일성만 보장한다. 원천 논리 V02에는 해당 신규 요구 없음. | V03 대응 partial unique index 및 정확한 key shape/canonicalization 필요. 동일 수락 항목 중복 방지의 물리 버전 미반영. S7-S01/J04~11/M03/M46, C4-T01 및 PG7-I01 계획. JSON Schema 정수 0.0/1.0 허용과 후보 `(data->>'item_index')::bigint` 호환성 실측 필요. 실제 PG 실행 없음; 후보 index만으로 scope·권한/fencing 보장 못함. |
| V-02 / DB-V02-005 관련 / High(조건부) | 원천 V02→V03 동일 75 ID 중 37개(49.3%) 변경: actions 11, data_schema 12, ref_rules 34(중복 포함). V03 `/physical/constraints/3`은 의미 변경 시 새 ID, V02 L58/L93은 PK/불변성. | 이미 발행·참조한 ID면 동일 ID 내용 변경은 불가; old exact bytes 보존 및 새 버전/참조 closure 필요. 미발행 후보면 같은 @1 최초 발행 가능. `evidence/04-version-diff.psv`, S7-M28/29, C4-T02. 실제 seed/발행/migration 상태 미확인. |

V03의 모든 의미 guard·transaction·registry 요구를 V02 DDL에서 찾을 수 없다는 이유로 개별 결함으로 분류하지 않는다. 물리 제약과 writer 등 별도 계층에서의 구현 요구를 구별한다.

### 7.5 잠재 위험 전수 목록 (12개)

아래에서 기대 결과는 통제의 목적, 관측은 원문 또는 모의 반례이고 실제 서비스 실패를 의미하지 않는다. 자세한 입력·기대·관측·SQL 계획은 각 기존 ID 및 증거 파일에서 조회할 수 있다.

| 그룹 / ID / 심각도 | 원본 위치·조건과 관측 | 기대 통제·개선 및 재현 근거 |
|---|---|---|
| R-01 / DB-V02-001 / High | V02 L5~26,79,84 unqualified names 및 search_path. TEMP/권한에 따라 shadowing 가능 | schema qualification, 안전한 path/최소 권한; S7-S03, PG7-P04, C4-T11. 실제 privilege/SQLSTATE 미확인 |
| R-02 / DB-207 + DB-V02-007 / High | V03 `/operations/66/actions/semantic_rules`, G15 및 tx protocol. 동일 외부 namespace가 execution environment로 갈리거나 검사 후 실제 handoff 전 revoke/old worker가 남으면 중복 가능 | canonical scope cross-owner, actual dispatch gate와 stale executor fencing, unresolved 해소 전 차단. S7-M01~10/M40/43/44, C4-T08. Python 약한 모델 반례 및 보완 모델, 실제 PG/worker 미확인 |
| R-03 / DB-209 / Medium | V03 `/operations/42` STAGED, 44 M12, 46 cleanup_basis. 레슨 행 생성 전 명시 취소 경로 불분명 | 필요 시 exact STAGED END+owner/lesson/url tombstone, attach/dispose 동일 gate 및 H04 분리. S6-M026/032/033, S7-M22~24/42/48, C4-T10. 제품 범위/스토리지 미확인 |
| R-04 / DB-208 + DB-V02-004 / High(envelope), Medium(중복 키) | V02 L39~47, V03 `/physical/json_contracts/lessons_applied`. 동일 관계 중복 및 같은 필드/시각 다른 값은 schema 통과 가능 | 관계/field canonical key, 최신 확인 사실만, 같은 시각 충돌 fail-closed. S6-J163~168, S7-J01~03/J19/M36. 실제 writer 허용 미확인 |
| R-05 / DB-V02-005 / High | V02 L57~64/93. 정의 object/불변성은 내부 graph/schema/ref 유효성 입증 아님 | publication 검증 및 pinned artifact 확인. S7-J20/21/M28/29, C4-T02. 실제 registry 및 seed 검증 미확인 |
| R-06 / DB-V02-006 / High | V02 L65~73/79~90. same-owner/exact START 외 role/payload ref equality/outcome/현재 권한은 writer | 정확한 schema·causal role·주체·ACK correlation·승인 내용 검증. S7-J12/M27/M31/M33/M46, C4-T09. 개별 D/O/V와 중복 확정 금지 |
| R-08 / DB-V02-008 / High | V02 L33~47/67/79~86. FK 존재와 퇴역/owner 변경·마지막 본 보호는 별개 | lifecycle/owner 불변 검증, 퇴역 전후 새 세대 보호. S7-S05/M09/M25/M33/M34/M38/M45/M47. 실제 direct SQL/앱 권한 미실행 |
| R-09 / DB-V02-009 / Medium | V02 L31~34/43~46/54~55/71/75. timestamp 형식·순서만, 유한성/실제 변경/인과 순서 미강제 | 유한 시각/clock skew/접수·commit·causal 순서 분리, S7-M34/47 및 T17/18 등 기존 계획. 실제 PG 시간·경합 미확인 |
| R-11 / DB-V02-011 / Medium | V02 L17~26/30 및 settings 계약. 정규식 형식과 calendar/미래 기한/opaque resource 실제 소유가 다름 | FormatChecker+실제 자원/승인/기한 확인, 비밀 미저장. S7-J13~15, 기존 T04. 실제 store/권한 미실행 |
| R-13 / DB-V02-013 / Medium | V02 L50 `btrim` 기반 비공백 검증, ID/case/탭/공백 정책 미확인 | canonical platform key catalog와 정규화/길이 규칙. C4-T12/T09, 기존 정적 반례; 새 실제 SQL 없음 |
| R-14 / DB-V02-014 / Medium | V02 L38 FK, L78 partial active owner index. retired 포함 조회/FK 검사 부하 조건부 | 실제 workload 및 EXPLAIN 후 full owner index 필요성 결정. S7-S06, PG7-E02/E03. 성능 결함 확정 금지 |
| R-15 / DB-V02-015 / Medium | V02 L6~16/39~42/50/58/60~62/69~70/77. 큰 JSON/배열/텍스트·GIN 비용·처리한도 미확정 | 합리적 입력 한도·쿼리 shape·대량 부하/backup·vacuum 검증. PG7-E04~E12, T19, C4-T12. 실제 SLA/plan 없음 |

### 7.6 별도 구현·정책 미확인 (4개)

| 그룹 / ID / 심각도(조건부) | 관측·미확인 이유 | 필요한 증거·후속 검증 |
|---|---|---|
| U-01 / DB-V02-002 / High | V02 L67/85 row owner 비교는 authenticated caller의 권한과 다름. L95~98 주석 및 V03 writer 책임만, 실제 배포 역할 미확보 | 운영 역할/GRANT/ACL, 직접 접근 통제, authenticated principal와 data owner 검증. S7-S02/05/M33/M45, PG7-P01/02. RLS는 가능한 방법 중 하나이며 부재만으로 침해 확정 금지 |
| U-02 / DB-V02-003 / High | V02 L93/94 immutable trigger는 UPDATE/DELETE; L96 TRUNCATE 금지는 주석. 실제 owner/role/통제 경로 없음 | runtime non-owner 및 TRUNCATE/DDL 권한 거부, migration/erasure 역할 통제, PG7-P01/03. S7-S02/04, C4-T11. 실제 권한/복구 미실행 |
| U-03 / DB-V02-012 / High | V02 L29~47/57~73/93~98, H04. 보존·물리 파기·backup·로그/secret 최소화 정책 미정 | 목적별 수명, logical retire/실제 차단/폐기 구별, backup TTL·복원/재등장 방지. S7-J14/J16/M25/M39/M42, C4-T10. 기간과 법적 정책 임의 결정 금지 |
| U-04 / registry 구현 미확인 / High | V03 `/physical/definition_registry`, PREPARE/CONVERT pin. 실제 immutable artifact registry/정확 버전 해석/restore 증거 없음 | exact bytes/digest, publish before use, missing/mismatch fail-closed, old refs/backup 복원, AI provenance/actual usage. S7-M28~31, C4-T02. 이전 SQLite 제품 결과 대체 불가 |

모든 그룹의 기존 ID, 6/7단계 구체 테스트 및 처리 관계는 [finding-crosswalk.tsv](evidence/stage07/finding-crosswalk.tsv)에서 확인한다. 신규 ID 부여는 O-05/DB-701 한 건을 기존 기록에서 유지한 것이며, 8단계 취합으로 새로운 실제 서비스 결함을 추가하지 않았다.

## 8. 버전 차이 및 책임 계층 평가

### 8.1 V03과 V02의 호환/이행 원칙

- V02는 V03 보완 이전 DDL이다. 5/33 기본 저장 구조는 대응하지만 V03 의미 계약의 실제 구현 여부까지 확인된 것은 아니다.
- V03의 accepted item START unique 요구와 old definition 발행/변경 여부는 별도 이행 검증이 필요하다. 기존 75 IDs 중 변경 37개의 상세 목록을 검토하고 발행 이력 확인 전 버전 migration 결함을 확정하지 않는다.
- 실제 배포 DDL의 버전, migration/seed 상태, 운영 role, 앱 버전은 미확인. V03용 최종 물리 설계 및 구현 조합을 승인하는 절차가 필요하다. 최신 브랜치 파일을 지정 원본 대신 사용하지 않는다.

### 8.2 책임 계층과 확인해야 할 사항

| 계층 | 원본에서 기대하는 역할 | 완료 판정을 위한 증거 |
|---|---|---|
| PostgreSQL | 형식/키·기본 제약, 일부 참조/END unique·불변성; V03에서 START unique 요구 | 정확 PG14 DDL 설치, catalog, SQLSTATE, 다중 세션·rollback·restore |
| Trusted Writer | exact schema/role/payload, 현재 인증된 주체·lifecycle, 승인/anchor/identity, admission/atomic mutation+END | 모든 guard와 envelope, first approval, stale refs, cross-owner, direct write 차단 테스트 |
| 앱/API | 인증, 접수 및 사용자 의사·권한 구별, 정확 결과/오류 응답 | 정확 버전 API 통합, 접수 순서, ACK 손실/재조회, 오류·로그 redaction |
| Worker/Executor | durable claim, canonical scope, 실제 수행권·handoff·fencing, unknown 결과 해소 | 복수 프로세스/lease/revoke 경합·실제 실행기 정지/재시작, 효과 중복 차단 |
| 격리 auth/material storage | opaque pointer, 자원 세대/소유, attach/dispose 및 cleanup, 실제 비밀·파일 보호 | 실제 권한·삭제/복구·durable receipt, URL immutability 및 non-bearer 보장 |
| Definition Registry/AI | exact immutable definitions/schema/prompt/rule/pipeline/model pin, actual usage, grounding | 발행/복원/버전 검증, 실제 사용 근거·입출력 보호·도구 권한 제한 |
| 외부 시스템 | 허용 권한과 실제 effect/관측의 진위 | 플랫폼 사실 확인은 별도 범위, 현재는 모의 응답만 |

## 9. 정보 보존·보안·운영 관점 종합

- **정보 중복:** DRAFT/LATEST/APPLIED는 편집·사용자 확정·실제 확인의 구별을 위한 정보이므로 존재 자체는 불필요한 복제로 보지 않는다. 다만 동일 관계/field 중복, 같은 시각의 충돌, PREPARE에서 승인한 값/자료와 이후 변경의 혼동을 막아야 한다. 모든 과거 원문/모델 raw 응답을 중복 저장할 필요성은 확인되지 않았다. 필요한 승인·관측 근거와 exact version을 남기는 원칙은 유지한다.
- **권한·비밀:** row owner 비교는 요청자 인증/인가와 별개다. V02의 주석은 실제 GRANT/ACL/role/RLS 배포 증거가 아니다. `settings` opaque ref 및 자료 URL의 형식 검사는 실제 자원 소유권, non-bearer, 비밀 미포함을 증명하지 못한다. 실제 secret store·자료/로그·AI 입력 redaction·SQL parameter binding을 별도 테스트한다. SQL injection의 가능·불가능을 현재 확정하지 않는다.
- **보존/삭제:** H04의 목적별 보존과 실제 파기, backup TTL·삭제 tombstone·복원 후 재등장 방지·정확 이전 자원 제거는 미결이다. immutable 기록과 보존 의무는 실제 파기 경로와 별도 설계한다. 논리 종료, 신규 사용 차단, 실물 폐기를 동일한 사실로 처리하지 않는다. 기간은 임의 지정하지 않는다.
- **운영 성능:** V02 인덱스의 선언은 확인했으나 조회 패턴/데이터량/SLA에 따른 실제 성능은 미확인이다. 7단계 12개 EXPLAIN query shape는 합성 데이터 accounts 100/lessons 10,000/records 20,000 계획이며 실제 plan/시간/비용 없음. retired 포함 owner 조회, open START, scope/자원/관측 JSON 검색과 GIN 쓰기 비용을 실측한 후 인덱스를 결정한다. 후보 인덱스 전부를 추가해야 한다고 결론 내리지 않는다.

## 10. 차단·보류·제외 및 잔여 검증

| ID/범위 | 현 상태와 근거 | 완료에 필요한 조치 |
|---|---|---|
| BLK-01 | V03 전체 decoded bytes의 hash/parse 확인 기록은 있으나 로컬 전체 raw 없음. raw DNS 실패/인증 gh·repo 미확보 기록 | 지정 commit/blob/SHA를 만족하는 raw 파일 제공 또는 인증 환경에서 추출. 전체 표준 schema 검사와 독립 오프라인 재현 |
| BLK-02 | PG14 실행 환경 미확보. 233 기존 계획 + 17 신규 계획 미실행 | PG14 격리 서버 또는 사전 설치 이미지. 실제 runner 검증 후 SQLSTATE·결과·lock/EXPLAIN·restore 기록 |
| 실제 V03 구현 | 기존 제품의 이전 SQLite 계약 확인뿐, 정확 V03/PG14 앱·Writer·Worker·store·registry 미확보 | 동일 버전 artifact/commit 및 test role, fault injection 환경, DB와 실제 executor 통합 |
| 전체 END schema | 23개 END의 구조/오류 추적, 일부 END.data 표준 검증. 전체 envelope 실행 미완료 | 정확 전체 schema로 각 outcome/조건·필수값·refs와 실제 writer 검증 |
| H04 | 실제 보존/파기/backup/migration, 운영 정책 미확정 | 팀의 정책 및 구현·검증 결정. 물리 파기나 보존 기간 임의 활성화 금지 |
| REAL 및 기타 HOLD | Q07/08/26/34/35/39, 실제 외부 실행, 필드 카탈로그·TypedValues/Fact.value의 최종 규칙, 일부 자동 취소/수정/재시도/재개 정책 등 | 원본 보류를 유지하며 정책과 내부 안전 조건을 별도 검증 |
| 실제 플랫폼 사실 (범위 제외) | 필수 항목, 등록 화면, 권한·정책, 실제 외부 identity equivalence/효과/최종 등록 허용 경로는 조사하지 않음 | 별도 담당 검증 범위; 모의 내부 처리 결과를 실제 플랫폼 증거로 표현 금지 |
| 실제 성능/운영 | workload/SLA·role·복원·로그·정확 모델/저장소 구현 미확인 | 실제 부하·백업 복구·운영 권한·보안 관측 로그로 재검증 |

이상의 차단/보류는 자체적으로 실제 결함 건수에 합산하지 않는다. 반대로 차단 상태에서 실행 통과 또는 실제 서비스 안전성을 주장하지 않는다.

## 11. 후속 조치 및 승인 조건 (검증자 제안)

다음 순서는 검증 결과에 기반한 우선순위 제안이다. 담당자·일정·정책 채택은 R01/팀의 결정이 필요하며 이 보고서가 임의 배정하지 않는다. `P0`는 활성화 판단에 앞서 확인이 필요한 사항, `P1`은 핵심 의미·무결성, `P2`는 운영/정책 검증이다. 결함 심각도와 별개의 작업 우선순위이다.

| 우선순위 / 작업 | 관련 그룹 | 완료/수용 조건 |
|---|---|---|
| P0-A 정확 원본·격리 환경·버전 대응 | BLK-01/02, V-01/02, U-04 | 원문 hash 일치 및 전체 schema, 정확 PG14 설치와 V03 대응 DDL/seed/release 버전. 기존 발행 여부 확인 및 immutable migration/restore |
| P0-B 동일 수락 및 외부 범위 중복 차단 | V-01, R-02, C4-T01/T08 | 동일 accepted item across versions START 한 개, 검증된 동일 외부 scope의 다른 owner/env/의사는 하나만 실제 handoff, 서로 다른 scope는 불필요 차단 없음, canonical key 경계 확인 |
| P0-C 실제 수행권 및 미해결 결과 복구 | O-04, R-02, C4-T07/T08 | revoke 선행 시 새 handoff 금지, 오래된 worker 실제 효과 방지, process crash/ACK loss/commit unknown에서 정확 기록/관측 조정, unresolved 자동 재전송 0, known rollback 구별 |
| P0-D 권한 발급·사용·퇴역 경계 | O-02, O-05, U-01, R-06 | 최초 APPROVE/DENY 모두 정상 기록, DENY 권한 부여 안 됨, 정확 current APPROVE만 사용, 퇴역/복원에서 이전 권한 차단. 안전 관측은 제한 권한 또는 차단 유지 |
| P1-A 연결/준비/관측 의미 | D-01, O-01, O-03, R-04/06 | unbound READ→LINK 가능, old anchor UNLINK/REFLECT가 새 관계에 영향 없음, 모호한 identity는 READY 금지, 중복 field/관계 및 동일 시각 충돌 안전 처리 |
| P1-B DDL 형식 및 권한 경계 | D-02, R-01/08/09/11/13, U-01/02 | 호스트 없는 URL 거부, exact calendar/resource/owner/time/key 검사, search_path/TEMP 및 타 계정/직접 write/immutable/TRUNCATE 실제 격리 시험 |
| P1-C 자료/registry/AI | R-03/05/06, U-04, V-02 | STAGED 취소/attach·dispose 안전성 및 고아 자원 복구, exact immutable registry resolve, 승인 후 내용/digest 바뀌면 재준비, actual grounding/tool 권한·로그 보호 |
| P2-A 정보 보존 및 운영 정책 | U-03, H04, R-03/04/11 | 목적별 보존·파기·감사·백업 정책 승인, 실제 폐기/복원·권한 테스트. 기존 HOLD는 승인 전 유지 |
| P2-B 실제 부하 및 인덱스 검증 | R-14/15/09 | 현실적인 workload/SLA 확정, PG EXPLAIN 및 lock/write cost·복구 결과 기반 인덱스 결정. 임의 성능 합격 기준 없음 |
| P2-C 문서 정합성 | D-03 | settings 기본값 설명과 버전/원문 일치 정정 |

**재판정 원칙:** ① 정확한 고정 원문/후속 수정본의 버전을 구별, ② 실제 PG14 및 앱·writer/worker/storage 통합 결과를 수집, ③ 확정 정적 결함 및 핵심 설계 누락 수정 후 재현, ④ 위험과 미확인 사항을 책임 계층별로 해소 또는 팀이 명시적으로 잔여 위험 수용, ⑤ HOLD/플랫폼 별도 범위를 자의로 해제하지 않는다. 실제 외부 실행 활성화의 최종 판단은 내부 검증 외 별도 허용 근거와 운영 결정도 요구한다.

## 12. 증거 목록과 재현 방법

### 12.1 단계별 보고서 및 증거 탐색

| 단계 | 보고서 | 주요 증거/재현 파일 |
|---|---|---|
| 1 | [01-source-baseline.md](01-source-baseline.md) | `sources/manifest.json`, `sources/db-physical-review-v02.sql`, `evidence/v02-source-verification.txt` |
| 2 | [02-v03-design-review.md](02-v03-design-review.md) | `evidence/02-revalidation-observations.json`, `02-schema-tests.txt`, `tests/schema-fragments.json`, `tests/schema-test-results.json` |
| 3 | [03-v02-ddl-review.md](03-v02-ddl-review.md) | `evidence/v02-numbered.sql.txt`, `v02-static-inventory.txt`, `03-v02-revalidation.txt`, `03-stage2-schema-rerun.txt` |
| 4 | [04-design-ddl-mapping.md](04-design-ddl-mapping.md) | `evidence/04-event-mapping.psv`, `04-version-diff.psv`, `04-state-transitions.txt`, `04-source-and-qa.txt` |
| 5 | [05-ddl-runtime-tests.md](05-ddl-runtime-tests.md) | `tests/stage05/test-matrix.csv`, `cases.json`, `special-cases.json`, `runtime-tests.sql`, `candidate-tests.sql`, `evidence/stage05/results-current-session.json`, `runs/` |
| 6 | [06-service-scenarios.md](06-service-scenarios.md) | `evidence/stage06/graph-results.json`, `schema-results.json`, `model-results.json`, `guard-results.json`, `scenario-index.tsv`, `scenario-state-deltas.json`, `reproduction.log` |
| 7 | [07-deep-review.md](07-deep-review.md) | `evidence/stage07/deep-results.json`, `deep-test-index.tsv`, `deep-run.log`, `finding-crosswalk.tsv`, `prior-233-test-crosswalk.tsv`, `prior-plan-crosswalk.tsv`, `pg14-plans.tsv`, `coverage-summary.json`, `prior-stage06-rerun.log`, `source-verification.json` |
| 8 | 본 보고서 | `evidence/stage08/integration-verification.json`, `finding-register.tsv`, `README-stage08.md`, 새 `checkpoint.md` |

표에서 파일명만 표기한 후속 파일은 동일 행의 앞에 명시한 evidence/tests 디렉터리에 속한다. 통합 ZIP 안에서 상대 경로를 사용한다. [원본 7단계 체크포인트](prior-stage8/checkpoint.md)에는 취합 전 상태가 그대로 보존된다. 이전 검증에서 언급했으나 전달받지 못한 초기 일부 환경 로그/도구를 새로 만들어 원본으로 주장하지 않는다.

### 12.2 재현 절차 (현재 실행하지 않음)

원본 및 증거를 수정하지 않기 위해 통합 ZIP을 새로운 작업 폴더에 복사하여 실행한다. 실제 외부 플랫폼이나 운영 DB에 연결하지 않는다. 단계별 README의 요구 조건/범위를 우선 확인한다.

1. 원본 확보: 정확한 commit을 보유한 승인된 Git repository 또는 인증 gh 환경에서 아래 중 하나로 V03 raw 확보. V02 raw는 포함되어 있다. V03 전체 raw를 투영 파일로 대체하지 않는다.

```sh
python tests/stage05/fetch_v03.py --git-repo /path/to/authorized/repo
# 또는
python tests/stage05/fetch_v03.py --gh
```

2. 정적·스키마·참조 모델 재현: Python 3.13.5 및 jsonschema 4.26.0 사용 기록 기준. 복사본에서만 실행(일부 스크립트는 출력 파일을 재생성한다).

```sh
sh tests/stage06/run_all.sh
python -B tests/stage07/verify_sources.py
python -B tests/stage07/run_deep.py
python -B tests/stage07/build_coverage.py
```

3. PG14 환경 probe 후 기존 233 및 신규 17 계획 실행. 이미 설치된 `postgres:14` 이미지와 Docker를 사용하는 격리 환경에서만 아래 runner를 실행한다. 자동 pull/운영 DB/host port/host mount/외부 network 없음 조건을 기존 README에 따라 점검한다. 실제 engine path 미검증이므로 harness 오류와 DB 기대 불일치를 분리해야 한다. 실제 실행 결과는 기존 증거를 덮어쓰지 않는 별도 작업 공간에 보존한다.

```sh
python -B tests/stage05/run_stage05.py --probe
python -B tests/stage07/run_pg14.py --probe
python -B tests/stage05/run_stage05.py --execute-docker
python -B tests/stage07/run_pg14.py --execute-docker
```

4. 정확한 V03 대응 앱 및 Worker·store/registry 통합 테스트는 위 SQL·모형 runner만으로 완료되지 않는다. 별도 실제 구현 환경을 확보하고 P0/P1 수용 조건, C4-T01~12 및 guard별 사례를 실행해야 한다. 권한 경계 및 실제 외부 효과 검증은 승인된 모의 외부 시스템/test double에서만 먼저 수행한다.

### 12.3 실제 PG 계획 구성

기존 233 = 단일 228(원본 225, 후보 3) + 특별 5(경합 3, commit/abort 1, dump/restore 1). 원본 모드 230 + 후보 3. 분류는 DDL 직접 제약 171, URL 반례 4, 버전 차이 7, writer 책임 23, 권한/정책/운영 관측 28. 일부 10개 probe는 관측값 자체를 자동 합격으로 판정하지 않는다. 신규 17 = role/catalog 4 + 후보 index 1 + EXPLAIN 12. 250은 준비된 시험 계획 수이지 실행 수나 독립 결함 수가 아니다. 모든 SQL 결과/SQLSTATE와 신규 plan은 아직 미관측이다.

## 13. 최종 확인 및 보고서 완료 조건

- 고정 버전·원본 해시, 검증 기준·대상·방법·환경, 수행 범위 및 미수행 범위, 발견 사항·중복 제거·심각도 및 증거, 버전 차이·책임 계층, 후속 조치·승인 조건을 통합 기록했다.
- 8단계 보고서 작성은 완료했다. 다만 1단계의 raw 로컬 보존, 5단계의 실제 DB 검증, 6/7단계의 실제 앱·Writer·Worker 및 전체 END 스키마, 권한·성능·복원·H04 정책 검증은 완료 처리하지 않는다.
- 검증자 결정: 기존 25개 그룹의 분류를 보존하고 O-05를 별도 설계 누락으로 유지했으며, P0~P2 우선순위는 후속 제안이다. 가중 점수, 보존 기간, 제품 정책, 플랫폼 허용, 구현 담당자와 일정을 임의 확정하지 않았다.
- 전체 결론: **현재 구조는 구체적인 구현 검토와 수정의 기반으로 활용 가능하나, 수정과 실제 검증이 완료될 때까지 서비스 안전성 및 배포 적합성은 확정할 수 없다. REAL/HOLD 유지.**
