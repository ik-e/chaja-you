> **2026-12-16 현행 DB:** [V10 확정 기록](db-review-v10/freeze-20261216.json) · [상위 설계 연결 기준](../DESIGN-BASELINE-20261216.md). 아래 이전 후보는 이력으로 보존한다.

> **계정 설정 후속 검토 (2026-12-12):** [settings 상세 계약](accounts-settings-review-20261212.md) · [검증 결과](accounts-settings-validation-20261212.json). 104/104 원천·합성 기대 일치. 기존 3키·7컬럼 유지; 날짜/locator 의미 검증 및 LOCAL PRESERVE_AUTH 결과 충돌 재현. Q06/Q40/V16 binding·실제 인증/저장소/writer·L13 미결.

> **플랫폼 규격 후속 검토 (2026-12-12):** [버전·변경 계약](platform-reference-review-20261212.md) · [검증 결과](platform-reference-validation-20261212.json). 기존 V04 및 8개 컬럼 유지. 80/80 원천·합성 검사 기대 일치. table-wide release allocation/target row pin 구분, scoped monitor/review/activation 및 approval 보호. B02/B05/B06/L13 실제 검증 미결.

> **자료 후속 검토 (2026-12-12):** [materials 계약](materials-review-20261212.md) · [검증 결과](materials-validation-20261212.json). 기존 URL 배열 및 MaterialRef 유지. 73/73 원천·합성 검사 기대 일치. 실제 storage·B04/B06·Q42 stage API binding·H04/L13 미결.

> **반영본 상세 후속 검토 (2026-12-12):** [applied 저장·참조 계약](applied-review-20261212.md) · [검증 결과](applied-validation-20261212.json). 기존 content 1개 + applied_refs 유지; 정확한 현재 head/관계·공통값 계산·부분 효과 및 불확실성 규칙 구체화. 48/48 정적·합성 검사 기대 일치. B04/B06 실제 관측·writer·PG 검증 및 L13 미결.

> **현재 레슨 상세 규격 검토본 V02 (R01 상위 구조 합의):** [공통 레슨 + options[], 커리큘럼/가격 귀속 및 상세 JSON](lesson-content-v02/README.md). design.json은 새 JSON 규격/대응표를 가리킨다. 기존 json-values.schema.json/lesson-field-crosswalk.json 및 이전 검증은 비교 이력으로 보존. 기존 SQL 손상 L13과 실제 API/DB/실행 검증 미결.

> **레슨 구성 재검증(2026-12-12):** [7개 플랫폼 역구성·175개 항목 재대응·단순 구조 비교](lesson-content-structure-review/README.md). 기존 스키마를 변경하지 않은 R01 구성 후보 검증. 기존 DDL 손상 L13 및 실제 실행 검증 미결 유지.

> **레슨 상세 후속 검증(2026-12-12):** [검증 결과 및 미결 사항](LESSON-DETAIL-VALIDATION-20261212.md). 기존 통합 설계는 검토 후보이며, 저장 SQL 손상 L13 및 레슨 정보 구조/의미 관련 보완 사항이 확인되었다. 이전 42개 검사는 원래 범위의 이력으로 보존; DDL 실행 가능 또는 전체 설계 완료를 뜻하지 않는다.

# DB 통합 설계 검토본 — 2026-12-12 (R01)

**현재 검토 기준:** 기존 4테이블 33컬럼 V09/V16에 플랫폼 reference V04 저장값을 반영. [물리 SQL](schema.sql) · [전체 데이터 정의](design.json) · [JSON 상세 규격](json-values.schema.json) · [175개 입력 대응 검토](lesson-field-crosswalk.json) · [검증 결과](validation.json). 팀 채택/제품 반영/운영 마이그레이션 이전 후보.

기준 고정: [작업기록 V16](https://github.com/ik-e/chaja-you/blob/bbcb1182bb7be44b265c04126adadc0b8300627d/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/operations-recording-contract-v16.json), [기존 DB 독립 합의](https://github.com/ik-e/chaja-you/blob/bbcb1182bb7be44b265c04126adadc0b8300627d/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-independent-refinement-20261211.json), [V04 레퍼런스](https://github.com/ik-e/chaja-you/blob/32026734482b051db766b107e3716ebc91cbfbf4/docs/artifacts/research/platform-reference-20261212/db-reference-v04/README.md), [기존 공통 Content](https://github.com/ik-e/chaja-you/blob/bbcb1182bb7be44b265c04126adadc0b8300627d/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json). 과거 파일은 비교/검증 이력. 본 검토본은 DB 설계 통합 범위에 한정; V16 API·서비스 계약/권한/HOLD의 대체 아님.

## 물리 테이블 (4/33)
### accounts (7)
| 컬럼 | 타입 | 제약/의미 |
|---|---|---|
| id | BIGINT | PK identity; 불변 |
| version | INTEGER | 양의 정의 버전, 명시 |
| google_sub | TEXT | UNIQUE; verified subject |
| settings | JSONB | StoredSettings; non-secret |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |
| retired_at | TIMESTAMPTZ | nullable; 현재 종료 |

### lessons (10)
| 컬럼 | 타입 | 제약/의미 |
|---|---|---|
| id | UUID | PK |
| version | INTEGER | 양의 정의 버전, 명시 |
| account_id | BIGINT | NOT NULL FK accounts |
| draft | JSONB | nullable common Content |
| latest | JSONB | nullable common Content; 명시 확정 |
| applied | JSONB | nullable Applied; 공통 Content 1개 |
| materials | JSONB | Materials URL 배열 |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |
| retired_at | TIMESTAMPTZ | nullable; 마지막 본 보존 후 논리 종료 |

### platforms (8)
| 컬럼 | 타입 | 제약/의미 |
|---|---|---|
| id | BIGINT | PK identity; 불변 |
| version | INTEGER | 양의 테이블 정의 버전 |
| name | TEXT | 표시명 |
| is_supported | BOOLEAN | 전체 지원 표시; default false |
| homepage_url | TEXT | 대표 URL |
| reference | JSONB | nullable PlatformReference; exact V04 bundle |
| created_at | TIMESTAMPTZ | 최초 생성 |
| updated_at | TIMESTAMPTZ | 실제 변경 |

### operations (8)
| 컬럼 | 타입 | 제약/의미 |
|---|---|---|
| id | BIGINT | PK identity |
| account_id | BIGINT | nullable FK accounts.id, restricted system/pre-account exceptions |
| version | INTEGER | NOT NULL >0 |
| type | TEXT | REQUEST/RESPONSE/TASK/END |
| action | TEXT | REQUEST/TASK required, RESPONSE/END null |
| record_refs | BIGINT[] | NOT NULL default []; distinct prior exact references |
| data | JSONB | NOT NULL object |
| created_at | TIMESTAMPTZ | NOT NULL record creation time |

- accounts.id, platforms.id, operations.id: DB bigint identity, 안전 정수 범위. lessons.id: 기존 UUID. 내부 platform_id는 numeric PK, 표시명/문자열 코드 아님.
- version은 테이블별 정의 릴리스 버전, 데이터 revision 아님. V04/V16은 검토본 번호일 뿐 실제 DB version 할당 아님. 명시적 활성 버전 검증 및 이전 버전 registry 유지.
- draft/latest/applied는 독립. SQL NULL은 해당 본 없음, 빈 공통 content는 미확인/부분 구조 가능; 실제 최초 저장/명시 확정은 서비스 검증. 마지막 본의 명시 제거는 데이터 보호 및 retired_at 처리(기존 정책). 외부 삭제와 내부 삭제 독립.
- accounts 설정과 operations V16의 구체 데이터/작업 의미 유지. 새로운 업무 타입/계정 토큰/승인 단계/대기 테이블 추가 없음.

## 플랫폼 reference — 정확한 V04 값
다음 파일은 원본 blob 그대로 포함한 고정 배포 검토 번들(별도 정본 수정본 아님). 각 파일 루트가 해당 platforms.reference JSONB 전체. 실제 PK·지원 플래그·운영 버전 미할당.

| 플랫폼 | reference | 화면 | 입력 | 전이 | 결과 미정 업무 |
|---|---|---:|---:|---:|---|
| 크몽 | [JSON](reference-data/kmong.json) | 9 | 56 | 10 | register, delete |
| 탈잉 | [JSON](reference-data/taling.json) | 16 | 26 | 19 | — |
| 숨고 | [JSON](reference-data/soomgo.json) | 8 | 18 | 10 | register, delete |
| 프람피 | [JSON](reference-data/prompie.json) | 16 | 38 | 15 | register, delete |
| 뮬 | [JSON](reference-data/mule.json) | 7 | 13 | 9 | update |
| 힙합플레이야 | [JSON](reference-data/hiphopplaya.json) | 7 | 15 | 9 | update |
| 힙합LE | [JSON](reference-data/hiphople.json) | 7 | 9 | 8 | update |

screens/results만 저장. 순차 절차 없음. required는 관측 폼 표시/조건, null은 미확인, effect.write 생략은 읽기 전용 증명이 아님. 화면/필드/rules/groups/transition/outputs 및 결과 조건에 대한 형식/내부 참조 검사. DB root CHECK는 기본 방어; 전체 규격 검증은 writer. null reference 및 비어 있는 outcomes는 실제 실행 가능성으로 해석하지 않음.

## 레슨 공통 내용 — 기존 Content 보완 후보
기존 profile + lesson 구조 재사용. 새로운 물리 컬럼 없이 JSON 내부에 다음 후보만 반영.
- profile: display_name, introduction, credentials, links, material_refs 유지; headline(공개 프로필 제목/한 줄 소개) 선택 추가. 공유 외부 프로필 변경은 별도 사용자 의사 및 정확 대상 확인. 인증/직원 수/고객 연락 시간/계정 설정을 개별 레슨으로 자동 매핑하지 않음.
- lesson: 기존 title, description, summary, recruitment, delivery, locations, audience, participants, packages, price_conditions, curriculum, preparations, links, material_refs 유지. subjects, tags, FAQ 질문/답변, availability(요일+시간대) 선택 추가. curriculum은 제목 또는 설명으로 나타낼 수 있고 회차별 자료/링크 참조 가능. 기존 패키지의 가격 basis/session_count/count_basis/minutes_per_session 유지(시간당/회당/패키지 등 구분). 플랫폼 가격 제한을 공통 레슨 제한으로 강제하지 않음.
- Content는 세 본에 동일한 공통 필드 카탈로그, 부분값 허용. latest의 명시 확정 및 등록 가능성은 별개. applied.content는 공통 확인된 값 1개만, 확인되지 않거나 플랫폼 간 불일치 값은 누락. applied_refs는 platform_id, 실제 URL, 현재 근거 record_id. exact provenance/target check before update. materials는 별도 중복 없는 stable HTTPS URL 배열; content의 MaterialRef는 id 대신 url+role(해당 위치에서의 용도) 참조. 소유/불변/사용 중 폐기 방지 검사 writer 필수.
- [입력 대응표](lesson-field-crosswalk.json)는 175개 항목 각각의 후보 의미/출처 구분을 제공. 직접 공통 경로 55, 변환 53, 플랫폼 고유 입력 50, 외부 계정/프로필 14, 행동/사용자 의사 3. 직접 경로는 후보 Content 안에서 실제 존재 검사; 변환은 의미·단위·제약 검증/승인 필요. 실행 변환기나 최종 API 계약으로 해석하지 않음. 반복행/그룹은 플랫폼 reference의 동일 행·범위에 결합; 제목을 고유 id로 사용 금지. 고유 입력은 실제 변환 결과/요청의 기존 V16 typed input 경계에서 필요한 경우만 수집/보존, 새로운 공통 레슨 속성 강제 없음.

## 레퍼런스 변경과 operations
기존 MONITOR_PLATFORM_REFERENCE (platform_id, platforms_version) → 결과 actual changed, observation_ref, observed_digest (+ 변경 필드 필요시), UPDATE_PLATFORM_REFERENCE (정확 baseline version 및 review_ref) → V16 SUCCESS result.platforms_version. 변경 여부는 실제 baseline/적용 version 비교로 도출; 이전 버전 보존. 기존 계약 유지, 자동 관측·갱신·외부 쓰기 권한 활성화 없음. 동일한 pin은 반드시 exact release+platform PK에서 같은 bytes로 해석. 현재 규격 변경 시 기존 준비/승인 입력을 새 버전으로 몰래 재해석하지 않음. 공통 요청/응답/실제 TASK/END 기록과 reference effect/observed outcome은 역할이 다름.

## 검증 결과
42/42 자체 정적/합성 검사 통과. 실제 JSON 7개 구조, 화면/부모/반복/규칙/결과 참조, 175개 입력 대응, 변환 사례, 음수 테스트, 버전/최신 물리 구조 일치. [정확한 결과](validation.json). PostgreSQL 엔진 실행 불가(도구 미설치 및 패키지 네트워크 차단); SQL 실행 및 제약 실증을 완료로 표시하지 않음. 실제 운영 적용 없음.
- **B01 물리 DDL 실행 — OPEN**: 현재 실행환경에 PostgreSQL 서버·클라이언트가 없고 패키지 네트워크 접근 불가. SQL은 정적 대조만 수행. 실제 PG 구문·CHECK·trigger·index 및 동시성/권한 시험 필요.
- **B02 플랫폼 참조 규격 — OPEN**: 175개 중 required=null 89개, 결과 기준 미정 9개 업무, 목적 화면 미확인 3개 행동. reference는 관측 범위 모델이며 전체 서버 규격 또는 자동 실행 가능성 확정 아님.
- **B03 레슨 콘텐츠/IO — REVIEW**: 기존 Content에 profile/lesson 필수, MaterialRef.id, 문자열 PlatformId 등 구형 API 정의 남음. DB 후보의 공통 콘텐츠/URL 참조/numeric PlatformId와 실제 API DTO·서비스 registry를 맞춰야 함. V16 API authority 유지; 기존 파일 일괄 치환하지 않음.
- **B04 APPLIED 실제 대상 — OPEN**: 공통 content 1개 + applied_refs(platform_id,url,record_id). 숨고·프람피 공유 프로필/제공 서비스/가격 행의 정확한 외부 자원·등록 범위 미결. 동일 URL이 여러 하위 자원을 나타낼 수 있으므로 URL만으로 relation uniqueness 확정 금지. 실제 source END ancestry/owner/platform/lesson/field equality writer 검증.
- **B05 정의 버전·변경 모니터링 — OPEN**: V04를 실제 platforms.version=4로 쓰지 않음. immutable exact platform id+release version 참조, 이전 배포 정의 보존, 변경 감지와 검토 반영 분리. 실제 릴리스 등록·동시성·기준 변경 중 승인 재검증·자동 감시 cadence/허용 읽기 범위 미확정.
- **B06 권한·운영 writer — OPEN**: JSON 내부 플랫폼/record FK, 계정 없는 기록의 제한 역할, 동일 owner/scope 및 실제 prior durable 기록, 승인/입력/버전 pin, 소재 불변 URL, 자료/인증 폐기, 순차 수락/실행 fence와 불명 결과 복구는 기존 V16 및 정책 writer 의무. DDL 기본 검사만으로 충족 아님. runtime/API binding과 독립 검증 미실행.

신규 정의 판단: reference 구조/V04 실제 값 고정, 공통 lesson optional 필드 및 content partial root 후보, V16 물리 구조의 fresh DDL 투영. 기존 API/서비스 binding·제품 파일은 수정하지 않았음. 검토 후 채택 및 실제 PostgreSQL/서비스 검사 필요.
