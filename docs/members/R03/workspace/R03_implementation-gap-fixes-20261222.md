# R03 구현 차이 반영 및 시험 기록 (2026-12-22)

팀장 지침(12/22)에 따라 문서 작성·실사용 시험에서 발견한 설계↔구현 차이를 기존 합의 범위 안에서 반영했다. 신규 기능은 추가하지 않았다.

- 기준: `main` `1c11af86`
- 브랜치: `r03/a01-ignore-unknown-google-fields-20261222`
- 환경: Windows 11, Python 3.12.7, uv 0.13.1, `product/lesson-registration-next/backend`에서 `uv run pytest -q`

## 1. 반영 항목

| ID | 발견 경로 | 근거(합의 문서) | 차이 | 반영 | 커밋 |
|---|---|---|---|---|---|
| FIX-A01 | R05 실제 구글 계정 로그인 시험 (12/22) | OpenAPI v17.5 A01, Google GIS 실제 전송 항목 | 구글이 `clientId`, `select_by`를 함께 보내 허용 목록 밖이라 전체 BAD_REQUEST | 모르는 항목 무시. 필수 항목·허용 항목 중복 거절·CSRF·토큰 검증 유지. OpenAPI `/auth/google` `additionalProperties: true`(두 사본 동일) | `8bb272cc` |
| FIX-G08 | Step 3 설계서 §8.4, Step 4 인계서 §7 | `AI-RUNTIME-GUARDRAILS-V01`: "unknown distinct from zero", "retain conservative reservation for unknown usage until reconciliation" | `ModelResult` 토큰 기본값 0, 응답 수신만으로 사용량을 알려진 것으로 보고 예약 해제 | 토큰 기본값 `None`; 입력·출력 사용량이 모두 보고될 때만 예약 해제, 아니면 보존 | `1ef3c149` |
| FIX-A2-1to1 | Step 3 설계서 §4.1·§8.4, Step 4 인계서 §7 | R04 TASK-073 v0.8 §5.3 1단계, E25, CV-26, CP-04 | 중복 task_id(마지막 값 채택)·미요청 task_id·객체 아닌 항목을 그대로 수용 | 형식 오류(E25)로 처리: AI 대상 항목만 `NEEDS_INPUT · AI_UNAVAILABLE`, 코드 항목 보존 | `a36e6755` |

## 2. 시험 결과

| 시험 | 기대 | 결과 |
|---|---|---|
| 신규 시험 선실패 확인 | 수정 전 실패 | A01 2건, G08 4건, A2 3건 FAIL 확인 |
| A01: 실제 구글 5개 항목 | 303 → `/` | PASS |
| A01: 모르는 항목 중복 | 무시, 로그인 성공 | PASS |
| A01: `credential`/`g_csrf_token`/`client_id` 중복 | BAD_REQUEST | PASS (3건) |
| A01: 필수 누락·빈 값 | BAD_REQUEST | PASS (3건) |
| G08: 사용량 미보고 (없음/입력만/출력만) | 예약 보존, 다음 호출 용량 초과 | PASS (3건) |
| G08: 0 보고 | 알려진 사용량, 예약 해제 | PASS |
| G08: `ModelResult` 기본값 | `None` | PASS |
| A2: 미요청·중복·비객체 결과 | AI 항목만 NEEDS_INPUT/AI_UNAVAILABLE | PASS (3건) |
| backend 전체 (`main` + 3커밋) | 회귀 없음 | **661 passed, 1 skipped** |
| PR #146(`3fd94125`) 시험 병합 후 전체 | 충돌·회귀 없음 | **779 passed, 91 skipped** (브라우저·PostgreSQL 시험은 이 환경에서 건너뜀) |

실제 구글 계정 재확인은 R05가 수정본으로 수행 예정(NOT_RUN).

## 3. 공유·결정이 필요한 사항 (미정, 추론해서 반영하지 않음)

| 항목 | 내용 | 대상 |
|---|---|---|
| OpenAPI v17.5 변경 | `/auth/google` 추가 항목 허용. 공용 계약이므로 병합 전 확인 필요 | 팀장(R01) |
| `ModelResult` 기본값 변경 | 포트 인터페이스 변경. 사용량을 안 넣고 만든 결과(예: PR #146 모의 Provider의 비정상 응답)는 이제 "불명"이라 예약이 보존됨. 측정값이 있으면 넣어야 함 | R05 |
| G08 정산 경로 | `reconcile()`을 호출하는 곳이 없음. 불명 사용량 예약을 언제·누가 정산할지 미정 | R01/R05 |
| A2 결과 누락 | 요청한 task_id의 결과가 빠진 경우는 기존대로 해당 항목만 `UNGROUNDED_VALUE`. E25 적용 여부는 설계서에 명시 없음 | R04 |

## 4. r03/implementation-20261221 통합 (2026-12-22)

같은 날 `r03/implementation-20261221`(`8b09f7b4`)에 G08·A2 수정이 따로 있어 PR #149와 충돌했다. 브랜치 `r03/integrate-implementation-20261222`에서 두 쪽을 합쳤다.

| 파일 | 해결 | 결과 |
|---|---|---|
| `app/ai/runtime.py` | implementation 쪽 채택 (`_measured_tokens`, `reconcile` 입력 검사·로그) | PR #149의 포트 기본값 `None`은 충돌 없이 유지. `None`은 `_measured_tokens`에서 불명으로 처리됨 |
| `app/services/preparation/engine.py` | implementation 쪽 채택 (`_validated_answers`) | PR #149의 중복·미요청·비객체 검사를 포함하고, 결과 누락·필드 모양·근거 검사까지 E25로 처리 |
| 테스트 | 두 쪽 모두 유지 | PR #149 신규 시험도 그대로 통과 |

- 시험: backend 전체 **761 passed, 1 skipped**
- 결과 누락을 E25로 볼지는 R04 확인 대기. R04가 "누락은 해당 항목만 차단"으로 답하면 `_validated_answers`의 마지막 검사(`set(answers) == set(expected)`)만 바꾼다.

## 5. R05 PR #146·#152 통합 시험 (2026-12-22)

기준 `main` `09d80713`(PR #146 저장소·어댑터, PR #152 6개 플랫폼 초기 레퍼런스 포함). 로컬 PostgreSQL 14.24 임시 서버(`CHAJA_DB_TEST_DSN`), Playwright `chromium-headless-shell`.

| 시험 | 결과 |
|---|---|
| backend 전체 (DB·브라우저 없음) | 899 passed, 119 skipped |
| backend 전체 (PostgreSQL 켬) | 936 passed, 82 skipped (브라우저 미설치 81, 심볼릭 링크 1) |
| `tests/r05` (브라우저 설치) | 232 passed, 36 skipped (DSN 미설정 33, 심볼릭 링크 1, WebSocket 라이브러리 없음 2) |
| 적재 도구 `--check` → 적재 → `--check` → 적재 | `would_insert` 6 → `inserted` 6 → `unchanged` 6 → `unchanged` 6 |
| R03 `ReferenceService` 조회 | `list_platforms` 6개, `snapshot` 6개 모두 version 1·올바른 `homepage_url`, 지원 상태 `unverified / support_evidence_missing`(`is_supported=false` 유지) |
| OpenAPI `DB_PlatformReference`·`DB_ReferencePages` | 6개 모두 통과 |
| **`websockets==17.4` 추가 후 전체 (PostgreSQL·브라우저 켬)** | **1032 passed, 1 skipped** (심볼릭 링크 1) |

발견 및 조치:
- backend 의존성에 WebSocket 라이브러리가 없어 원격 로그인 화면(WSS)이 실제 서버에서 연결되지 않음 → `websockets==17.4` 추가(R03 의존성 담당). 건너뛰던 실제 WebSocket 시험 2건 통과.
- 변환 엔진의 제약 모양이 계약(`kind` + `value`)과 다름. 계약 모양 제약은 `string_length`·`number_limits`·`string_forbidden`이 검사 없이 통과될 수 있음 → 후속 수정 예정(R03).
- PostgreSQL 17 기준 확인은 CI로 대체(로컬은 14).

## 6. 변환 엔진 제약을 계약 모양으로 정렬 (2026-12-22)

R05 6개 플랫폼 레퍼런스 대조에서, 변환 엔진(`preparation/engine.py`)이 제약을 평탄한 모양(`{"kind", "min", ...}`)으로 읽고 계약 `DB_Reference_constraint`(`{"kind", "value", "when"?}`)와 달라 `string_length`·`number_limits`·`string_forbidden`이 검사 없이 통과될 수 있음을 확인했다.

| 변경 | 내용 |
|---|---|
| 규칙 적재 | 각 제약을 OpenAPI `DB_Reference_constraint`로 검사. 평탄한 모양·필수 값 누락·모르는 종류는 `RuleFormatError` |
| `value_required` | `true`이고 값이 비면 `MISSING_FACT` |
| `string_length` | `value.min`/`max`. `exclude_html_tags`는 기존 HTML 제거 후 길이로 충족 |
| `number_limits` | `min`/`max`, `step`은 `base`(없으면 `min`) 기준. 기준이 없으면 UNKNOWN |
| `value_choices` | `values[]`의 `label` 또는 `value`와 일치. 실행 중 읽는 `from`은 UNKNOWN |
| `string_forbidden` | `match` `contains`/`prefix` 구분 |
| UNKNOWN(차단) | `when` 조건부 제약, 파일 제약, `string_format`(의미 미합의), `string_allowed`·`file_*` 등 엔진이 판정하지 않는 종류 |

- 시험: 엔진 87 passed, backend 전체 1011 passed, 38 skipped(PostgreSQL 미설정)
- 6개 시드의 실제 제약 65개를 그대로 규칙으로 적재 가능, 엔진 판정 확인(파일 제약 1개만 UNKNOWN)
- 미정: `string_format` 값의 의미(형식 이름인지 패턴인지)는 계약에 정의가 없어 UNKNOWN으로 둠

## 7. 실제 서버에 읽기 전용 브라우저 연결 (2026-12-23)

R05 통합 검증에서 `create_runtime_app`에 플랫폼 기능이 연결되지 않은 것을 확인했다. R03 담당(`main.py`)으로 첫 단계인 브라우저 읽기를 연결했다.

| 항목 | 내용 |
|---|---|
| 연결 조건 | `EXTERNAL_EXECUTION_ENABLED=true`일 때만. `BROWSER_PROFILE_ROOT`가 없으면 시작 시 오류 |
| 연결 대상 | R05 `PlaywrightReadAdapter`를 `external_access`(D8)와 `external_commands`(관측)에 연결. 쓰기는 어댑터에서 계속 차단(`browser_write_disabled`) |
| 읽기 프로필 | 조회할 때마다 DB의 최신 레퍼런스와 `read_roles.json`으로 구성(`StoredReadProfiles`). 새 세대가 저장돼도 재시작 불필요 |
| 프로필 보관 | `background_access` 동의가 있으면 보관 프로필, 없거나 탈퇴·없는 계정이면 임시 프로필(`consent_opener`, SESSION-LIFECYCLE-CONTRACT-V01) |
| 원격 로그인 화면 | 연결하지 않음(종료 대기 방식 결정 후) |

- 시험: backend 전체 **1057 passed, 1 skipped**(PostgreSQL 14 임시 서버, 브라우저 포함)
- 이것만으로는 실제 조회가 열리지 않는다. 남은 조건: R05 `account_matches` 판정(답장 대기), 플랫폼 지원 판정 기준(`SupportPolicy`가 `unverified` 고정, 판정 근거 미정)

## 8. R04 요청 반영: D-1 동의 선택, IF-UI-07 자료 사전 차단 (2026-12-23)

| 요청 | 반영 |
|---|---|
| D-1 (R01 결정 2026-12-22: 기존 계약 유지) | `change_work.py`의 `CONSENT_REQUIRED` 차단 제거. 보관 동의가 없으면 임시 프로필로 실행(`consent_opener`, §7), 동의 시에만 보관 프로필 |
| IF-UI-07 | W01 준비 단계에서 최신본(`/latest/...`)에 연결된 사진·자료가 있으면 등록·수정 대상을 `MATERIALS_NOT_SUPPORTED`로 차단. 문구 "사진·자료가 연결된 레슨은 아직 플랫폼에 등록할 수 없습니다. 직접 등록용 작성안을 이용해 주세요." 초안(`/draft/...`)에만 연결된 자료는 차단하지 않음. 실행 직전 차단은 준비 뒤 자료가 붙는 경우를 위해 유지 |
| 파일 저장소 CORS | 코드 변경 없음. S3 버킷 정의가 `infra`(R01)에 아직 없어 버킷 CORS는 R01 인프라 작업. 허용할 화면 주소는 `TRUSTED_ORIGINS`와 같은 값 |

- 시험: 동의 없는 등록·수정이 차단되지 않음, 로그인 중 동의 철회가 쓰기를 막지 않음, 자료 사전 차단(CREATE·UPDATE)·초안 자료 비차단, 실행 중 자료 부착 시 실행 직전 차단 유지
- backend 전체 **1060 passed, 1 skipped**(PostgreSQL 14 임시 서버, 브라우저 포함)
- 참고: 필수 입력 누락 안내 문구 "필수 입력 또는 동의가 필요합니다…"는 그대로 둠. 동의가 더 이상 필수가 아니므로 문구 변경은 R04와 맞춘 뒤 진행
