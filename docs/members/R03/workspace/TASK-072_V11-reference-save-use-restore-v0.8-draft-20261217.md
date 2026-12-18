# TASK-072 v0.8 초안 — DB V11 기준 Reference 저장·사용 확인·복구 절차

- 작성일: 2026-12-17 / 작성: R03
- 상태: **R03 설계 초안**. v0.7 M07~M08을 대체하는 변경분이다. v0.7 본문은 수정하지 않았다. 구현·DB 실행 검증 NOT_RUN.
- 개정 2026-12-18: R01 "Reference 저장 및 사용 정책 변경" 반영. **0절이 4·5·6절보다 우선한다.**
- 기준
  - R01 결정(2026-12-17 `#일반`, R03 검토 의견 회신): 게시 상태를 DB에 저장하지 않고, 런타임에서 검증을 통과한 Reference만 신규 버전으로 저장
  - DB V11: `origin/r01/db-reference-minimal-20261216` @ `d1bd072c`, `db-review-v11/schema.sql`, `integrity-rules-20261217.md`
  - 선행 검토: `TASK-072_DB-V11-reference-version-rules-review-20261217.md`
- 대체 범위: v0.7 노드 M07A~M08F, 전이 MT-22~MT-52·MT-60. M01~M06, MA, M09, MI, MR, S01~S08은 유지한다(용어만 V11 기준으로 바꿈).

## 0. 2026-12-18 정책 변경 반영 (이 절이 우선)

R01 정책 변경: 모니터링·업무 실행 시점에 레슨 변환과 대행 업무의 모든 동작을 검증할 수 없으므로, **저장 시점에는 확인 가능한 구조·규격·관측 근거만 검증하고, 실제 동작 검증은 사용 시점(R04 변환, R05 대행)에 한다.** DB 구조와 최대 버전 = 활성본 정책은 그대로다.

### 0.1 바뀌는 것

| 구분 | 이전(4·5절) | 변경 |
|---|---|---|
| 저장 조건 | M07U U1~U4 모두 통과(사용 가능성 확인) | **M07V 저장 시점 검증**: U1 구조(V11 Schema·SQL 규칙), U2 규격·의미(제약 모순·참조·locator 중복), U3 관측 근거(변경 항목마다 관측 근거 존재·범위 일치). 통과하면 저장 |
| U3 실화면 재해석 | 저장 전 필수 | 필수 아님. 변경 항목의 관측 근거(M02)로 대신한다. 실화면 재확인은 비용이 허용될 때 보조로만 |
| U4 R04·R05 dry-run | 사용 가능성 판단(미제공 시 binding 영향 변경은 저장 보류) | **보조 수단**. 제공되면 결과를 기록하고 실패 시 운영자 요약에 표시하되 저장은 막지 않는다. binding 영향은 O3 통지로 R04에 알린다 |
| 저장 후 확인(M08C) | readback + 최대 버전 + U3 재실행, 실패 시 복구 | **저장 확인만**: readback digest 일치 + 최대 버전 여부. 사용 가능 여부는 R04·R05 사용 시점에 판정 |
| 사용 실패 감지 | 주로 R03 M08C | **R04 변환·R05 대행의 사용 시점 실패 피드백**(I2, 신규 I9)이 주된 입구 |
| 신규 Reference 생성 시점 | 00:00 모니터링 run | 00:00 run + **업무 실행 중 변경 감지 시 대상 범위 즉시 관측 run**(0.2) |

판정 값도 바꾼다: M07V는 `VALID_FOR_SAVE` / `INVALID`(구조·규격 위반) / `INSUFFICIENT_EVIDENCE`(관측 근거 부족) / `PARTIAL`(필수 범위 미관측). `VALID_FOR_SAVE`만 M07A로 간다.

### 0.2 사용 시점 실패 처리 (M09 확장)

R04 또는 R05가 "현재 최대 버전으로 변환·대행이 안 된다"고 알리면 다음 순서로 처리한다.

| 순서 | 노드 | 처리 | 결과 |
|---|---|---|---|
| 1 | M09 | 피드백 검증: 대상 `reference_row_id`가 현재 최대 버전인지, 실패 범위(page·item·action)와 근거가 있는지. 이미 더 높은 버전이 있으면 이전 버전 문제로 기록만 | 처리 대상 확정 |
| 2 | M08E | R03 관측 어댑터로 같은 실패 범위를 읽기 전용 관측하고 직전 버전 사용 가능 여부 판정. R05가 보낸 적용 버전·실패 범위·마스킹 근거는 관측 대상 특정에 활용 | PREV_USABLE / PREV_FAILED / NO_PREVIOUS / UNKNOWN |
| 3a | M08D | PREV_USABLE → 직전 pages를 복사한 복구 버전 저장(5.3·5.1 절차) | RESTORED → 최대 버전 변경 통지(RESTORE), R04·R05 STALE 재검증 |
| 3b | MI | PREV_FAILED·NO_PREVIOUS → **해당 업무 범위 정상 실행 중단 + 운영자 알림**, 전문 AI 진단·대체 경로 제안은 기존 합의대로(실행 중 진입이면 대체 경로 후보, 아니면 진단 전용) | incident 등록 |
| 4 | M01~M07 | 3b와 병행해 **대상 범위 즉시 관측 run**: 실패 page를 R03 관측 어댑터로 다시 읽고, 변경이 관측되면 일반 흐름(M03~M06 → M07V → 저장)으로 신규 버전 생성 | 신규 버전 저장 → 통지(UPDATE). 근거 부족이면 저장 안 함 |
| - | UNKNOWN | 직전 버전 확인 불가 | 중단하지 않고 보류, 운영자 보고. 재확인은 다음 run 또는 운영자 요청 |

새로 저장된 버전(복구·갱신)도 사용 시점 검증 대상이다. 다시 실패하면 같은 순서를 밟는다. 같은 incident 안에서 R03이 저장하는 신규·복구 버전은 범위당 **1회**로 제한하고, 그 뒤에도 실패하면 운영자 조치 전까지 추가 저장을 하지 않는다(반복 생성 방지).

### 0.3 사용 불가 Reference의 반복 사용 방지와 재개 (R03 제안)

R01이 통합 설계에서 정리하기로 한 항목에 대한 R03 제안이다. DB에 상태 칸을 추가하지 않는 범위에서 제안한다.

- **복구·갱신 버전이 저장된 경우**: 최대 버전은 바뀌고 M08C가 확인하면 O2 변경 통지를 보낸다. 열린 incident가 있으면 해당 업무 범위의 중단을 유지하고 새 최대 버전을 재검증 대상으로 삼는다.
- **양쪽 불가(incident 열림)인 경우**: R03은 실패 버전 행, 적용 범위, 예상·관측 결과와 근거를 기록한다. R04·R05는 사용 직전에 해당 플랫폼·범위의 열린 incident를 조회한다. 일치·겹침 또는 조회 불명이면 R04는 `PREVIEW_ONLY`, R05는 전송을 보류한다. 논리 입출력은 [R03 계약 정리 0.1절](./TASK-072_R03-module-contract-summary-20261218.md#01-r01-후속-회신-대조-및-통합-설계-입력)을 따르고 기록 형식은 R01 통합에서 정한다.
- **재검증과 종료**: 새 버전 저장 또는 운영자의 재개 요청을 계기로 원래 실패 범위의 일반 경로를 확인한다. R04 변환 실패는 해당 입력·binding에 대한 변환 결과, R05 실패는 해당 화면·항목·동작과 원래 실패 신호를 확인한다. R03은 검증 대상 행·버전, 범위, 결과, 근거 참조와 확인 시각을 기록하고, 종료 시점의 최대 버전과 일치하며 동일 범위가 모두 해소됐을 때만 닫는다(MV-35). 실패·부분 확인·근거 부족·최대 버전 변경은 열린 상태를 유지하고 `INCIDENT_REMAINS_OPEN`을 반환한다(MV-34).
- **확인 권한과 후속 처리**: R04 변환 재검증과 R05 읽기 관측은 허용 범위에서 수행한다. 외부 쓰기 결과가 있어야 해소를 입증할 수 있으면 기존 승인에 따른 실행 결과가 확보될 때까지 열린 상태를 유지한다. 운영자 재개 요청, 변경 통지, 대체 경로의 개별 업무 성공은 재검증 신호로 기록한다. 종료 뒤 R04·R05는 최신 버전과 기존 승인·지원 여부를 재확인한다. 이미 전송됐거나 전송 불명인 업무에는 R05 결과 확인 정책을 적용한다.

## 1. R01 결정 사항

| 구분 | 내용 |
|---|---|
| 후보 구성·검증 | 런타임에서 처리 |
| 저장 | 검증을 통과한 Reference만 DB에 신규 버전으로 저장 |
| 활성본 | DB에 저장된 **최대 버전** |
| 보존 | 기존 버전 행 삭제 금지 |
| 복구 | 신규본 사용 실패 시 이전본 사용 가능 여부 확인 → 이전 `pages`를 복사한 신규 버전 저장 |
| 양쪽 불가 | 운영자 알림 + 전문 AI 예외 대응 |
| DB 추가 | 게시 상태 컬럼·operations 게시 이벤트 **추가하지 않음** |
| 식별자 | `revision_id`, `generation`을 따로 두지 않고 `platforms.id`, `reference.version` 사용 |
| digest | 런타임 계산 |

이 결정으로 **저장 = 활성화**가 된다. v0.7의 "비활성 저장 → 사전 검사 → 활성화 전환"은 "사전 사용 가능성 검증 → 저장(즉시 활성)"으로 바뀐다. 따라서 v0.7에서 활성화 전에 하던 검사를 모두 **저장 전**으로 옮긴다.

## 2. 용어 통일 (DB V11 기준)

설계서와 입출력 계약은 아래 이름을 쓴다.

| 이 문서·계약 용어 | DB V11 | 의미 | 대체되는 v0.7 용어 |
|---|---|---|---|
| `platform_key` | `platforms.homepage_url` | 플랫폼 그룹. 버전이 바뀌어도 같음 | `platform_id`(그룹 의미로 쓰인 경우) |
| `reference_row_id` | `platforms.id` | 특정 버전이 저장된 행 | `revision_id` |
| `reference_version` | `platforms.reference->'version'` | 그룹 안 버전 번호. 최대값이 활성본 | `generation`, `active_revision` |
| `reference_digest` | 저장 안 함(런타임 계산) | `pages` 내용 지문. R04 pins의 기존 필드명을 그대로 쓰고 정의를 3절로 고정 | `hash`, `digest`, `proposed_hash` |
| `base_version` | — | 후보를 만들 때 기준으로 삼은 `reference_version` | `expected_revision`, `expected_generation`, `base_revision` |
| `platforms_version` | `operations.data.platforms_version` | R05 외부 실행 TASK가 고정한 버전 | `applied_reference`, pinned revision |

`applied.platform_id`(R05·applied 구조)는 V11대로 **저장 당시 세대 행 id**, 즉 `reference_row_id`를 뜻한다. 플랫폼 그룹을 가리킬 때는 `platform_key`를 쓴다.

## 3. reference_digest 계산 규칙

- 입력: `reference.pages` 배열만. `version`은 넣지 않는다. 그래서 복구본(이전 pages 복사)은 버전이 달라도 이전본과 같은 digest를 가진다.
- 정규화: RFC 8785 JSON Canonicalization Scheme(JCS). 키 정렬, 공백 제거, 숫자·문자열 표준 표기. 배열 순서는 유지한다(항목 위치가 의미를 가짐). R04 v0.6과 같은 기준이며, 현재 데이터에서는 `json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False)` 결과와 같다(R04 후보 7개 확인).
- 해시: SHA-256, 표기 `sha256:<소문자 hex 64자>`.
- 용도: 저장 결과 확인(같은 내용이 저장됐는지), 복구 중복 판단, R04·R05가 "내용이 같은지" 참고하는 값.
- 제한: digest가 같아도 버전이 다르면 R04·R05의 STALE 판정은 그대로 한다(7절). digest는 재검증을 빠르게 하는 참고값이지 승인 유지 근거가 아니다.

> **2026-12-18 변경**: 이 절의 M07U는 0.1절의 M07V(구조·규격·관측 근거 검증)로 대체한다. U4는 보조 수단, U3 실화면 재해석은 필수 아님. 아래는 보조 검증 방법으로 보존한다.

## 4. 저장 전 사용 가능성 검증 (M07U)

R01 요청 "DB 저장 전 신규 Reference의 사용 가능 여부를 검증하는 구체적인 방법"에 대한 정의다. 4단계를 순서대로 통과해야 PASS이며, 앞 단계가 실패하면 뒤 단계를 하지 않는다. 모든 단계는 **외부 쓰기 없이** 수행한다.

| 단계 | 검사 | 방법 | PASS 기준 | 실패 시 |
|---|---|---|---|---|
| U1 구조 | DB가 받아 줄 형식인가 | V11 `json-values.schema.json`의 `PlatformReference` 검증 + `valid_platform_reference` 규칙을 런타임에서 동일하게 재현(`{version,pages}`만, version 정수 ≥1, pages 1개 이상, page_url 중복 없음, page 키는 `page_url`·`items`·`access`만, item 키는 `locator`·`requires`·`actions`만) | 전부 통과 | `INVALID`, 저장 안 함 |
| U2 의미 | 내용이 서로 맞는가 | v0.7 G3·G4·G6 재적용: min/max 모순, `requires`가 가리키는 대상 존재, locator 중복, 변경 항목마다 evidence 연결, R04 binding 영향 표시 | 전부 통과 | `INVALID` / `NEEDS_REVIEW` |
| U3 실화면 해석 | 실제 화면에서 이 Reference대로 대상을 찾을 수 있는가 | 승인된 계정·역할로 대상 page를 read-only로 열고, 각 item의 `locator`가 **정확히 1개** 요소로 해석되는지, `requires` 부모 조건이 관측 근거와 일치하는지, 제약 표시(글자 수·선택지 등)가 후보 값과 일치하는지 확인 | 아래 범위의 모든 item이 유일하게 해석 | `FAIL`(해석 실패·복수 매칭) / `UNKNOWN`(접근 실패·로딩 오류) |
| U4 소비자 dry-run | R04·R05가 이 Reference로 일을 할 수 있는가 | R04 변환을 후보 Reference로 실행해 입력안 생성까지만(저장 안 함), R05 실행 계획을 생성까지만(전송 안 함) | 필수 목표의 binding이 모두 해석되고 계획 생성 성공 | `FAIL` / `NEEDS_REVIEW`(binding 미존재 필수 항목) |

**U3 검사 범위**

- 변경된 page: 그 page의 **모든 item**.
- 변경되지 않은 page: page를 열 수 있는지와 item 중 표본(page당 최대 3개, 필수 항목 우선)만. 전체 재검사는 비용이 크고 변경 없는 page는 기존 버전에서 이미 사용 확인됐기 때문이다.
- `requires` 조건 분기: 부모 선택이 필요한 분기는 **선택 조작을 하지 않는다**. 자동저장 등 숨은 쓰기 위험이 있어 v0.7(967행)이 입력을 잠재적 쓰기로 취급하기 때문이다. 해당 분기는 M02 관측 근거로만 확인하고, 근거가 없으면 `UNKNOWN`.

**U4 범위와 한계**

- R04·R05가 dry-run 진입점을 제공해야 한다(7절 계약 항목). 제공 전에는 U4를 `NOT_AVAILABLE`로 기록하고 U1~U3 통과만으로 저장할지 여부는 R03 정책으로 둔다. **R03 결정: U4 미제공 기간에는 U1~U3 PASS면 저장하되, 실행 결과에 `u4=NOT_AVAILABLE`을 남긴다.**
- dry-run 성공은 외부 등록 성공을 뜻하지 않는다. 서버 측 제약은 여전히 미확인이다.

**판정**

| U1~U4 결과 | M07U 판정 | 다음 |
|---|---|---|
| 모두 PASS(U4 NOT_AVAILABLE 허용) | `USABLE` | M07A 저장 사전 확인 |
| 하나라도 FAIL·INVALID | `NOT_USABLE` | MR. 저장 안 함, 활성본 그대로 |
| UNKNOWN 포함(FAIL 없음) | `UNVERIFIED` | MR. 저장 안 함. 다음 run에서 재시도 |
| NEEDS_REVIEW | `NEEDS_REVIEW` | MR. 운영자 검토 |

저장하지 않은 후보는 DB에 흔적이 없으므로, 후보 JSON과 검증 결과는 런타임 실행 기록(evidence history)에 보존한다.

## 5. 새 노드 정의 (v0.7 M07A~M08F 대체)

| 노드 | 업무 | 입력 | 출력 |
|---|---|---|---|
| M07U | 저장 전 사용 가능성 검증 | VALID 후보, `base_version`, 관측 근거 | USABLE / NOT_USABLE / UNVERIFIED / NEEDS_REVIEW |
| M07A | 저장 사전 확인 | `platform_key`, `base_version` | FRESH / STALE_BASE |
| M07B | 신규 버전 저장 | 후보 pages, `base_version`, base 행 | SAVED / STALE_BASE / SAVE_FAILED / SAVE_UNKNOWN |
| M07C | 저장 결과 조회 | `platform_key`, 목표 version, 후보 `reference_digest` | SAVED / NOT_SAVED / OTHER_WRITER / STILL_UNKNOWN |
| M08C | 저장 후 사용 확인 | 저장된 `reference_row_id` | NEW_USABLE / NEW_FAILED / UNKNOWN |
| M08E | 이전본 사용 가능 확인 | 직전 버전 행 | PREV_USABLE / PREV_FAILED / UNKNOWN / NO_PREVIOUS |
| M08D | 복구 버전 저장 | 직전 버전 pages, 현재 최대 버전 | RESTORED / ALREADY_RESTORED / STALE_BASE / SAVE_UNKNOWN / SAVE_FAILED |
| M08F | 두 버전 불가 판정 | 신규·이전 각각의 FAIL 근거 | BOTH_FAILED / NOT_BOTH |

삭제되는 노드: v0.7 **M08A**(비활성 신규본 사전 검사 → M07U로 이동), **M08B**(활성화 CAS → 저장이 곧 활성화이므로 불필요).

### 5.1 M07A·M07B 저장 절차 (동시 갱신 방지)

DB 구조를 바꾸지 않고 런타임 트랜잭션으로 처리한다.

```sql
BEGIN;
-- 같은 플랫폼 그룹의 저장을 한 번에 하나로 직렬화(런타임 잠금, 스키마 변경 없음)
SELECT pg_advisory_xact_lock(hashtextextended(:platform_key, 0));
-- M07A: 기준이 여전히 최대 버전인지 확인
SELECT max((reference->>'version')::bigint) FROM platforms
 WHERE homepage_url = :platform_key AND reference IS NOT NULL;
-- 결과 ≠ :base_version 이면 ROLLBACK → STALE_BASE
-- M07B: base 행의 name, is_supported, homepage_url을 복사하고 version = base_version + 1
INSERT INTO platforms (version, name, is_supported, homepage_url, reference)
SELECT 1, name, is_supported, homepage_url,
       jsonb_build_object('version', :base_version + 1, 'pages', :pages)
  FROM platforms WHERE id = :base_row_id
RETURNING id;
COMMIT;
```

- advisory lock이 없어도 유일 인덱스 `platforms_reference_generation_unique`(homepage_url, version)가 최종 방어선이다. 동시 INSERT 중 하나만 성공하고 나머지는 유일성 위반 → `STALE_BASE`.
- 행의 `version` 컬럼(행 낙관적 잠금용)은 신규 행이므로 1로 둔다. `reference.version`과 다른 값이다.
- `name`·`is_supported`는 base 행(직전 최대 버전)에서 그대로 복사한다(**R03 결정, 2026-12-18**). R03은 두 값을 바꾸지 않으며, 지원 여부는 최대 버전 행 기준으로 판단한다.

> **2026-12-18 변경**: M08C는 아래 1·2번(readback digest, 최대 버전)만 수행한다. 3번(U3 재실행)과 사용 가능 판정은 R04·R05 사용 시점 검증으로 넘어갔다(0.2절).

### 5.2 M08C 저장 후 사용 확인

저장 직후 활성본이 바뀌었으므로 바로 확인한다.

1. 저장된 행을 다시 읽어 `reference_digest`가 후보와 같은지 확인.
2. 현재 최대 버전이 저장한 버전인지 확인. 더 큰 버전이 있으면 다른 작업이 이미 갱신한 것이므로 `SUPERSEDED`로 MR 종료(우리 버전은 이력으로 보존).
3. U3를 변경된 page 대상으로 한 번 더 실행(저장 전 검증과 저장 사이에 화면이 바뀌었는지 확인).

모두 통과하면 `NEW_USABLE` → MR `NEW_ACTIVE`. U3 실패는 `NEW_FAILED` → M08E.

저장 후 나중에 문제가 드러나는 경우도 같은 경로로 들어온다. R05가 실행 중 Reference 오류를 보내면(R03-R05 계약 6절 피드백) v0.7 M09가 받아 현재 최대 버전을 대상으로 M08C의 3번을 수행하고, 실패하면 M08E로 간다.

### 5.3 M08E → M08D 복구

1. **M08E**: 실패한 버전 바로 아래 버전(직전 버전)을 대상으로 U3를 실행한다. 직전 버전이 없으면(첫 버전이 실패) `NO_PREVIOUS` → M08F에서 양쪽 불가로 취급.
2. **M08D**: `PREV_USABLE`이면 직전 버전의 `pages`를 그대로 복사해 5.1 절차로 저장한다. 이때 `base_version`은 실패한 버전(현재 최대 버전)이다.
   - 유일성 위반·STALE이면 최대 버전을 다시 읽는다. 새 최대 버전의 `reference_digest`가 직전 버전 digest와 같으면 다른 작업이 이미 복구한 것이므로 `ALREADY_RESTORED` → MR.
   - 다르면 상황이 바뀐 것이므로 복구를 멈추고 MR로 보고한다(새 최대 버전을 다시 M08C 대상으로 하는 것은 다음 run).
3. 복구 버전도 저장 후 5.2의 1·2번(digest·최대 버전 확인)을 한다. U3는 M08E에서 막 확인했으므로 반복하지 않는다.
4. 결과 기록에는 "복구본, 원본 버전 = 직전 버전"을 남긴다. Reference JSON 안에는 표시할 수 없으므로 런타임 실행 기록에 둔다.

### 5.4 M08F 양쪽 불가

- 신규본 `NEW_FAILED`이고 이전본 `PREV_FAILED`(또는 `NO_PREVIOUS`)이며, 두 실패가 같은 scope의 실제 검사 실패이고 공통 장애(로그인 만료, 네트워크, 사이트 전체 점검)가 아닐 때만 `BOTH_FAILED` → MI(운영자 알림 + 전문 AI 인계). v0.7 MT-51 조건을 그대로 쓴다.
- 어느 한쪽이 UNKNOWN이면 양쪽 불가로 단정하지 않는다 → MR 보고, 활성본은 그대로 둔다.

## 6. 예외 처리

| 상황 | 감지 | 처리 | 종료 상태 |
|---|---|---|---|
| 동시 갱신(다른 run이 먼저 저장) | M07A 최대 버전 ≠ base, 또는 INSERT 유일성 위반 | 저장 안 함. 새 최대 버전을 base로 M04부터 **1회** 재비교. 재비교에서 또 STALE이면 MR | `STALE_BASE` |
| 같은 내용이 이미 저장됨 | 재비교 시 새 최대 버전 digest = 후보 digest | 저장하지 않고 M08C로 진행(이미 활성) | `ALREADY_SAVED` |
| 저장 실패 확정(제약 위반·권한 오류) | DB 오류 코드 | 저장 안 됨. 활성본 그대로. 제약 위반은 U1 재현 규칙 누락이므로 R03 결함으로 기록 | `SAVE_FAILED` |
| 저장 결과 불명(응답 유실·연결 끊김) | COMMIT 응답 없음 | M07C: (platform_key, base+1) 행 조회. 있고 digest 같음 → SAVED. 있고 digest 다름 → `OTHER_WRITER`(STALE 처리). 없음 → `NOT_SAVED`, 같은 절차로 **1회** 재시도(유일 인덱스 덕분에 중복 저장 불가) | `SAVED` / `STALE_BASE` / 재시도 |
| 조회 자체 실패 | M07C DB 조회 오류 | 1회 재조회. 계속 실패하면 해당 플랫폼의 다음 갱신을 보류하고 운영자 보고. 재저장 시도 금지 | `SAVE_UNKNOWN` |
| 복구 저장 불명 | M08D COMMIT 응답 없음 | M07C와 같은 조회. 직전 버전 digest와 같은 새 최대 버전이 있으면 RESTORED | `RESTORED` / `RECOVERY_UNKNOWN` |
| 복구 중 다른 갱신 끼어듦 | M08D STALE, 새 최대 digest ≠ 직전 digest | 복구 중단, MR 보고 | `RECOVERY_SUPERSEDED` |
| 저장 후 R05 실행 중 오류 | R05 Reference 오류 피드백 | M09 → M08C 3번 → 실패 시 M08E | 5.2~5.4 |
| 활성본 조회 불가(DB 장애) | M01 최대 버전 조회 실패 | run 시작 안 함. 모니터링 보류, 운영자 보고 | `READ_FAILED` |

재시도 상한은 v0.7 179행 원칙을 따른다: STALE 재비교 1회, 저장 불명 재조회 1회, 결과 불명확한 쓰기를 확인 없이 다시 보내지 않는다. 5.1 절차는 유일 인덱스로 중복 저장이 불가능하므로 "조회 후 재시도 1회"는 허용한다.

**저장과 실패 감지 사이의 구간**: 저장 순간부터 신규본이 활성이므로, M08C가 실패를 감지하기 전에 R05가 신규본으로 실행할 수 있다. 별도 게시 상태를 두지 않기로 했으므로 이 구간을 DB로 막지 않는다. 대신 (1) M07U에서 저장 전 검증을 최대한 하고, (2) M08C를 저장 직후 바로 실행하며, (3) R05는 전송 직전에 고정한 `platforms_version`이 여전히 최대 버전인지 확인한다(7절). 복구가 일어나면 버전이 올라가므로 R05의 진행 중 작업은 STALE이 된다.

## 7. R04·R05 입출력 계약 동기화

### 7.1 공통 필드 변경

| 기존 필드(R03-R05 계약 v0.1, 인계 보고서) | 변경 |
|---|---|
| `old_reference` / `new_reference`: revision/digest | `{platform_key, reference_row_id, reference_version, reference_digest}` |
| `applied_reference`: pin된 revision/digest/schema version | `{reference_row_id, reference_version, reference_digest}`. DB 기록은 `operations.data.platforms_version` |
| 활성화 통지(generation 변경) | **"최대 버전 변경 통지"**. 별도 활성화 단계가 없으므로 저장 성공(M07B·M08D) 시점에 발행 |
| 롤백 통지 | 복구도 "최대 버전 변경 통지"로 발행하고 `restored_from_version`을 함께 보냄 |
| `generation` 비교 | `reference_version` 비교 |

### 7.2 최대 버전 변경 통지 (R03 → R04·R05)

| 필드 | 형식 | 설명 |
|---|---|---|
| `platform_key` | string | homepage_url |
| `reference_row_id` | integer | 새 최대 버전 행 |
| `reference_version` | integer | 새 최대 버전 |
| `previous_version` | integer 또는 null | 바로 전 최대 버전 |
| `reference_digest` | string | sha256 |
| `change_kind` | enum `UPDATE` / `RESTORE` | 일반 갱신 또는 복구 |
| `restored_from_version` | integer 또는 null | RESTORE일 때 원본 버전 |
| `run_id` | string | R03 실행 기록 참조 |
| `changed_scope` | array | 바뀐 page_url·item 경로(UPDATE일 때) |

통지는 참고 신호다. 통지를 못 받아도 R04·R05는 사용 직전에 최대 버전을 직접 조회해 판단해야 한다(인계 보고서의 "통지 유실 시에도 전송 직전 최신 기준과 다르면 차단" 규칙 유지).

### 7.3 R04에 요청·통보

- 판단 규칙: 입력안이 기준으로 삼은 `reference_version` ≠ 현재 최대 버전이면 **STALE**. `reference_digest`가 같아도(복구로 같은 내용이 된 경우 포함) 재검증 후 사용한다. 기존 합의(인계 보고서 "이전 generation의 비교 근거 재사용 차단")와 같다.
- 요청: U4용 dry-run 진입점. 입력 `{platform_key, candidate_reference(JSON), lesson_ref}`, 출력 `{status: OK|FAIL|NEEDS_REVIEW, unbound_required_fields[], errors[]}`. 외부 쓰기·DB 저장 없음.
- 통보: v0.8 A안 부록 B(필수 신규 항목 binding 미존재 영향 표시)의 `reference_revision` 필드는 `reference_version`으로 이름을 바꾼다.

### 7.4 R05에 요청·통보

- 실행 직전 확인: 고정한 `platforms_version` = 현재 최대 버전인지 확인. 다르면 STALE로 보류하고 재준비. 현재 최대 버전을 조회할 수 없으면 전송 보류(인계 보고서 PASS 사례 유지).
- 피드백: Reference 오류 피드백의 `applied_reference`를 7.1 형식으로 보냄. R03은 `reference_version`이 현재 최대 버전인지에 따라 처리한다. 이미 더 높은 버전이 있으면 해당 피드백은 이전 버전 문제로 기록만 한다.
- 요청: U4용 dry-run 진입점. 입력 `{platform_key, candidate_reference, goal}`, 출력 `{status, plan_ref, blocked_reasons[]}`. 전송·claim 생성 없음.
- 양쪽 불가 인계(MI → S01): `old_reference`·`new_reference`를 7.1 형식으로 보냄. 전문 AI 인계 계약의 나머지 필드는 v0.7 그대로.

## 8. 흐름도

> **2026-12-18 변경**: 아래 그림은 정책 변경 전(M07U) 흐름이다. 현재 흐름은 [v0.8 통합 설계서](TASK-072_reference-monitoring-integrated-design-v0.8-20261218.md) 2칸 그림과 [전이 원장](TASK-072_v0.8-save-restore-transition-ledger-20261218.md)(MV-01~35)을 따른다.

```mermaid
flowchart TD
    M06["M06 코드 검증 VALID"] --> M07U["M07U 저장 전 사용 가능성 검증<br/>U1 구조 · U2 의미 · U3 실화면 · U4 dry-run"]
    M07U -->|NOT_USABLE / UNVERIFIED / NEEDS_REVIEW| MR
    M07U -->|USABLE| M07A["M07A 기준 최신성 확인<br/>advisory lock + max version"]
    M07A -->|STALE_BASE| RE{"재비교 1회 남음?"}
    RE -->|예| M04["M04 새 기준으로 재비교"]
    RE -->|아니오| MR
    M07A -->|FRESH| M07B["M07B 신규 버전 INSERT<br/>version = base + 1 · 저장 = 활성"]
    M07B -->|유일성 위반| RE
    M07B -->|SAVE_FAILED| MR
    M07B -->|SAVE_UNKNOWN| M07C["M07C (platform_key, base+1) 조회"]
    M07C -->|digest 같음| M08C
    M07C -->|다른 내용 존재| RE
    M07C -->|없음, 재시도 1회| M07B
    M07C -->|조회 불가| MR
    M07B -->|SAVED| M08C["M08C 저장 후 사용 확인<br/>readback digest · 최대 버전 · U3"]
    M08C -->|NEW_USABLE| MR
    M08C -->|SUPERSEDED| MR
    M08C -->|NEW_FAILED| M08E["M08E 직전 버전 U3"]
    M09["M09 R05 오류 피드백 등"] --> M08C
    M08E -->|PREV_USABLE| M08D["M08D 직전 pages 복사<br/>신규 버전 저장"]
    M08E -->|PREV_FAILED / NO_PREVIOUS| M08F["M08F 같은 scope 실제 실패 확인"]
    M08E -->|UNKNOWN| MR
    M08D -->|RESTORED / ALREADY_RESTORED| MR
    M08D -->|SUPERSEDED / UNKNOWN| MR
    M08F -->|BOTH_FAILED| MI["MI 운영자 알림 + 전문 AI 인계"]
    M08F -->|NOT_BOTH| MR
    MI --> MR
    MR["MR 결과 기록 · 최대 버전 변경 통지"]
```

## 9. 남은 확인 사항

| # | 항목 | 담당 |
|---|---|---|
| 1 | ~~신규 버전 행의 `name`·`is_supported` 복사 규칙~~ → R03 결정으로 확정(5.1) | 완료 |
| 2 | R04·R05 dry-run 진입점 제공 여부와 시점(제공 전 U4 = NOT_AVAILABLE) | R04·R05 |
| 3 | 최대 버전 변경 통지의 전달 수단(런타임 메시지·API) — DB 이벤트를 쓰지 않으므로 API 계약에 포함 필요 | R01(API) |
| 4 | U3 변경 없는 page 표본 수(page당 3개)의 적정성 | R03, B1-A 평가 때 측정 |
| 5 | v0.7 본문 개정(용어 일괄 치환, M07~M08 교체) | R03, 이 초안 합의 후 |
