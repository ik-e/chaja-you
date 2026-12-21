# TASK-076 0단계 — 구현 기준 정렬 (R03)

- 작성: 2026-12-21, R03
- 브랜치: `r03/implementation-20261221` (origin/main `05e7c4fc` 기준)
- 근거: `docs/design/api/IMPLEMENTATION-BASELINE.json`, `IMPLEMENTATION-WORK-ALLOCATION.md`, `docs/artifacts/tasks/TASK-076.json`
- 상태: 설계 정렬 문서. 구현·실행 근거 아님.

## 1. 기준 문서 우선순위 (R03 적용 순서)

| 순위 | 문서 | R03 적용 |
|---|---|---|
| 1 | `docs/design/api/openapi-v17.5.json` + `FILE-TRANSFER-CONTRACT-V01.md` + `FILE-01-INTEGRATION.json` | 공개 API 20개 wire 전부, 파일 전송·L01/L04/L05 자료 확정 |
| 2 | `SESSION-LIFECYCLE-CONTRACT-V01.md` (+ N01–N07) → `SESSION-MONITORING-POLICY` | 세션·자동 접근 동의(A05), S06/S07 |
| 3 | `SERVICE-API-DETAILED-CONTRACT`, `AUTH-DETAILED-CONTRACT`, `SERVICE-API-SEQUENCES`/`-SEQUENCE-DATA`, `SYSTEM-SEQUENCES` | 동작 규칙 (FILE-01이 우선) |
| 3' | `EXTERNAL-WORK-COMMON-CONTRACT` | W02/W03/W04 공통 규범 — 개별 문서 충돌 문구보다 우선 |
| 3'' | `SEQUENCE-CONTRACT-CLOSURE`, `INTERNAL-CONTRACT-RESOLUTION-V01` | 내부 인계 보완 (공개 계약이 우선) |
| 4 | `docs/design/api/db-v12-schema-corrected.sql` + `json-values.schema.json` | 물리 DDL 기준 (R05 구현, R03는 트랜잭션 정책) |
| 4' | `OPERATIONS-SEQUENCE-CONTRACT-V03` + `OPERATIONS-ACTION-REGISTRY-V02` | 이벤트 의미 (V01 레지스트리 제외) |
| 5 | `MODULE-INTERFACES-V04`, `IMPLEMENTATION-RUNTIME-ARCHITECTURE-V03`, `AI-RUNTIME-*`, `OPERATIONS-DATA-CONTRACT-V02`, `OPERATIONS-PAYLOAD-PROJECTIONS-V01`, `OBSERVABILITY-V01` | 호환되는 범위에서만 보조 |
| 사용 금지 | `CURRENT-DESIGN.json/.md`, 구 Q/V16 매핑, V10/V11 DB 대상, `MODULE-RUNTIME-BINDINGS-V01`, 로컬 runner 참조 | — |

원칙: 매핑이 해결되지 않은 부분은 **해당 구현을 막는 사유**이고, 추정해서 채우지 않는다. 구현 중 발견한 사항이 기준을 조용히 덮어쓰지 못한다(문서화된 결정 필요).

## 2. R03 구현 범위

**경로**: `backend/app/{api,schemas,services,ports,ai}/`, `main.py`, `config.py`, `pyproject.toml`(+ `uv.lock`)

**공개 API 20개**
- 동기 14: A01–A05, L01–L07, P01, W01, W04 (+ F01/F02 동기)
- 비동기 수락 3: W02, W03, I01 — durable REQUEST/RESPONSE/대표 TASK 확정 후 202

**내부 모듈 (MODULE-INTERFACES-V04 기준)**
| 모듈 | 계약 | 담당 |
|---|---|---|
| identity / auth | A1…, NF001–NF008 | R03 (Google 검증 호출은 R05 어댑터) |
| lesson (+FILE_GRANT/FINALIZE/READ) | L1–L7 | R03 (S3 객체 조작은 R05 어댑터) |
| reference | P1–P4, getSupport | R03 |
| preparation | D2/D3 (+AI A2 조건부) | R03 |
| work_control (+FILE_PIN/FILE_CLEANUP) | 수락·라이프사이클·W04 투영·S03/S04 | R03 |
| verification | D7 | R03 |
| external_access | D8 AccessDecision | **R03/R05 경계 협의 필요** |
| external_execution (+FILE_FETCH) | D1/D4/D5/D6 | R05 (원격 브라우저·외부 명령) — R03는 포트 정의 |
| operations | O1/O2 (append only) | R03 정책 / R05 저장 |
| incident | N1 | R03 |
| ai | 3개 전문 에이전트 어댑터 경계, 가드레일 | R03 (모델 제공자 어댑터는 R05) |

**시스템 흐름**: S01–S07 서비스 로직은 R03, 외부 관측·명령 실행은 R05 어댑터.

## 3. 구현 시 반드시 지킬 불변식 (요약)

1. **응답 envelope** `{code,message,data}`, 오류 시 `data:null`; A01은 303 리다이렉트 예외. 미정의 요청 필드는 거부.
2. **인증**: A01 제외 세션 쿠키, 변경 요청은 CSRF + 신뢰 Origin. 클라이언트가 account ID를 보내지 않는다.
3. **불명은 성공이 아니다**: commit 불명 → 503 `MUTATION_UNKNOWN`, 재조회한 뒤에만 다음 변경. 외부 쓰기는 자동으로 재시도하지 않는다.
4. **외부 I/O 중 DB 트랜잭션을 잡지 않는다**. 대신 owner/file, account/platform/target 게이트로 직렬화.
5. **W03 결과 조합표** (external_effect × applied_update) 이외 조합 금지. END는 불변, 복구는 별도 TASK/END.
6. **W04 GET은 상태를 바꾸지 않는다**. 유효 END 우선; 소유권 유실·불일치 → 503, 복구는 S04.
7. **L6/O1 원자성**: target END 삽입 → record_id 할당 → applied/materials 갱신을 하나의 트랜잭션으로.
8. **P01 안정 ID** = homepage_url 그룹의 최소 행 ID(참조 null 포함). 현재 generation = 최대 유효 reference.version. 근거 없음 → `unverified`.
9. **임의 URL 금지**: 대상은 platform_list / linked_detail / external_detail / create 판별 유니온만.
10. **FILE-01**: presigned URL은 저장·로그 금지, 서버 측 UUID, 저장 시점에만 확정(별도 complete API 없음), 최종 객체 불변.
11. **세션**: `accounts.settings.background_access`가 유일한 동의 상태. 철회 시 성공 응답 전에 펜싱하고 영속 purge 의무를 기록한다.
12. **Operations**에 presigned URL, 자격증명, 바이너리, 원시 브라우저 데이터를 남기지 않는다.

## 4. 미확정·차단 항목 (추정 금지)

| 항목 | 영향 | 처리 |
|---|---|---|
| I01 역변환 플랫폼별 규칙 | I01 실제 매핑 | 근거 없이 IMPORT `supported` 표시 금지. 순수 함수 골격 + 차단 동작만 구현 |
| 변환 규칙 199개 V12·Reference 정합 | W01 준비 | `conversion-rules.json`, R04 실행주체 v0.4를 대조한 뒤 사용 (검토용) |
| anchor 이관·그룹 불변식 | P01 | R05 DB 마이그레이션 검증 필요 |
| live work controller 구현 | W04 running/interaction_required | 새 테이블 없이 구현 — 설계 세부는 R03 결정 |
| OpenAPI 17.5 메타스키마·인스턴스 검증 미실행 | schemas 생성 | 1~2단계에서 R03가 계약 테스트로 실행 |
| 릴리스 게이트 | 운영 활성화 | PostgreSQL 전체 스키마 검증, payload 재구성, 동시성·복구·격리·펜싱, 플랫폼 권한·만료 근거, retained profile·무인 접근은 게이트 통과 전 비활성 |
| 실제 외부 실행·배포 | — | 별도 승인 전 금지. 기본 설정은 외부 실행 off |

## 5. 협의 항목

**R05**
1. `ports/` 시그니처: 저장소(계정/레슨/Reference/Operations), Google 증명 검증, S3 스토리지(grant/finalize/read/cleanup), 모델 제공자, 원격 브라우저·프로필·뷰어, 외부 명령·관측
2. Unit of Work·트랜잭션 경계: R03 정책(어떤 변경을 한 트랜잭션에 묶는지) ↔ R05 원자적 저장 구현(account/owner-file 잠금, commit 불명 신호 형태)
3. D8 external_access의 판정 로직 귀속(R03 서비스 vs R05 어댑터)
4. 백엔드 테스트 파일 소유 구분 (`backend/tests/` 하위 디렉터리 분리 제안: `tests/r03/`, `tests/r05/`)
5. PostgreSQL 전용 (SQLite 미사용)

**R04**
1. OpenAPI 17.5를 프론트 계약으로 그대로 사용하는지
2. 상태 표현: draft/latest/applied, accepted/running/interaction_required/ended, external_effect·applied_update·failed/unknown 구분
3. W01 applied_diff 투영 (CHANGED/SAME/UNKNOWN/NOT_APPLICABLE → Change.before 생략 규칙)

**R01**
1. 관측성 계측 형식 (Prometheus 메트릭 이름·라벨), Operations와 텔레메트리 분리
2. CI에 백엔드 테스트·OpenAPI 검증 편입 방식
3. 테스트용 PostgreSQL 환경 (compose)

### 5.1 협의 결과 (2026-12-21)

**R05 (확정)**
- ports: R03 초안 → R05 검토. R05는 초안 기준으로 fake 저장소·fake 외부 연동 작성.
- 트랜잭션: 묶는 범위 R03, 실제 저장·잠금 R05.
- 저장 결과 3값: `committed`(성공) / `not_committed`(저장 안 됨이 **입증된** 경우만, 예: 롤백 확인) / `unknown`(조금이라도 불확실). `unknown` 수신 시 서비스는 재실행하지 않고 재조회로 확정 후 진행.
- D8: 판정 규칙(`available/interaction_required/denied/unknown`)은 서비스(R03), 브라우저 관측(로그인 가능 여부·현재 계정·권한)은 어댑터(R05)가 사실만 반환. 자격증명 미포함.
- 테스트: `backend/tests/r03/`, `backend/tests/r05/`; DB 시험은 `database/tests/`(R05).
- DB 스키마명: 현재 `chaja_db_review_v12`(고정 DDL). 백엔드는 `DB_SCHEMA` 설정으로 받아 하드코딩하지 않음. 이름 후보 `chajayou` — R05 제안 → R01 승인(기준 변경 통제).

**R04 (확정)**
- 프론트 계약: OpenAPI 17.5 그대로 (20개 API, envelope, `XSRF-TOKEN`/`X-CSRF-Token`).
- 상태 표현: draft/latest/applied 3슬롯 분리(I01 applied-only 포함), accepted/running/interaction_required/ended 분리, W04 503 = 결과 불명·복구 대기, external_effect·applied_update 2축 분리(confirmed+failed/unknown, effect unknown은 재실행 차단·L03/W02 확인 안내).
- W01 `changes.before`: 이전 값 불명 → **키 생략**, 실제 null → `"before": null`.

**R04 (R03 제안, 회신 대기)**
- UI 분기 오류 코드: BAD_REQUEST(400), AUTH_REQUIRED(401), CSRF_INVALID·ACCOUNT_RETIRED(403), NOT_FOUND(404), CONFLICT·PREPARATION_STALE(409), UNPROCESSABLE·FILE_INTEGRITY_FAILED(422), PAYLOAD_TOO_LARGE(413), UNSUPPORTED_MEDIA_TYPE(415), QUOTA_EXCEEDED(429), INTERNAL_ERROR(500), UNAVAILABLE·MUTATION_UNKNOWN·WORK_STATE_UNKNOWN(503); A01 `/login?error=` 값; 결과 내부 error TARGET_NOT_FOUND·OBSERVATION_UNKNOWN·EXTERNAL_AUTH_REQUIRED. W03/I01 분기는 enum 값 기준.
- 로컬 프록시: `/api` 접두사, 15173 프록시가 `/api` 제거 후 18000 전달. 자료 고정 URL `…/api/materials/{file_id}` (FILE-01 "service origin" 해석 — R01 공유).

## 6. 환경 확인 사항

- 작업 브랜치를 `TASK-076.json`의 `work_branch`(`r03/implementation-20261221`)에 맞춰 이름 변경함 (기존 로컬 `r03/development-20261221`, 원격 미게시).
- `backend/pyproject.toml` 의존성이 버전 미고정(`fastapi`, `uvicorn`). 의존성 잠금은 구현 책임(R03) → 1단계에서 고정.
- 런타임 라이브러리 기준: FastAPI, Uvicorn, asyncio, Pydantic, psycopg, Google Auth Library, HTTPX, Playwright(R05), model SDK, logging.
- 기존 `backend/tests/test_bootstrap.py`, `test_adapter_boundary.py`는 환경 준비(PR #144) 산출물 — 소유자 확인 후 유지.

## 7. 0단계 완료 기준 → 1단계 진입 조건

- [x] 기준 문서 우선순위와 사용 금지 목록 확정
- [x] R03 범위(경로·API·모듈·시스템 흐름) 확정
- [x] 불변식, 미확정 항목, 협의 항목 목록화
- [ ] R05와 포트·트랜잭션 경계 1차 합의 (3단계 전까지; 1~2단계는 fake로 병렬 진행 가능)
- [x] 브랜치를 TASK `work_branch`에 맞춤
