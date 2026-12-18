# TASK-072 DB V11 Reference 버전 규칙 확인 (R03)

- 작성일: 2026-12-17 / 작성: R03
- 요청: R01 2026-12-17 08:05 `#일반` "DB V11 변경 사항 및 후속 설계 안내" — R03은 Reference 버전 관리, 저장·조회·변경·복구 규칙 확인
- 확인 대상: `origin/r01/db-reference-minimal-20261216` @ `d1bd072c`, `.../db-integration-20261212/db-review-v11/` (`schema.sql`, `json-values.schema.json`, `integrity-rules-20261217.md`, 검증 JSON 4종)
- 비교 기준: `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md`(DB V10 기준), `TASK-072_AI-judgment-scope-expansion-A-v0.8-draft-20261217.md`
- 상태: 정적 문서·DDL 대조. PostgreSQL 실행 검증은 하지 않았다.

## 1. V11의 Reference 규칙 요약

| 항목 | V11 규칙 | 근거 |
|---|---|---|
| 저장 위치 | `platforms.reference` JSONB. 내용은 `{version, pages}`만 허용 | `schema.sql` `valid_platform_reference`, JSON Schema `PlatformReference` additionalProperties=false |
| 세대 단위 | 버전마다 `platforms` 행 1개. 행 `id`가 세대 식별자 | `integrity-rules` 2행 |
| 플랫폼 그룹 | 정확히 일치하는 `homepage_url`로 묶음. Reference가 있는 행은 `homepage_url` 변경 불가 | `platforms_identity_guard` |
| 버전 유일성 | 같은 `homepage_url` 안에서 `reference.version` 유일 | `platforms_reference_generation_unique` |
| 신규 세대 | 그룹 단위 직렬화 후 기존 최대 버전+1로 INSERT | `integrity-rules` 3행 |
| 불변·보존 | Reference가 있는 행은 `reference` 수정 불가, 행 삭제 불가 | `immutable reference generation`, `preserve reference generation` 트리거 |
| 활성 조회 | **게시된** 최대 버전 | `integrity-rules` 3행. 단 "검토 후보이며 기존 합의 확인 필요" |
| 복구 | 이전 `pages`를 복사한 **신규 버전**을 게시 | `integrity-rules` 3행 |
| 실행 고정 | 외부 실행 TASK(`execution_claim=true`)는 `platforms_version` 필수 | `operations` CHECK |
| 등록물 연결 | `applied.platform_id`는 저장 당시 세대 행 참조 | `integrity-rules` 4행 |

R01 자체 검증 기록도 다음을 미정으로 남겼다.
- `verification-20261217.json`: "active selection not defined in DDL; is_supported alone does not establish activation semantics"
- `static-review.json`: "active generation selection and restoration contract not verified"
- `integrity-recheck-20261217.json`: "Confirm homepage_url grouping and max published version policy"

## 2. v0.7 설계와 맞는 부분

| v0.7 | V11 | 판정 |
|---|---|---|
| 신규 revision은 immutable snapshot으로 저장(M07B) | 행 단위 불변·삭제 금지 | 일치 |
| 저장 전 기준 최신성 확인(G7 Freshness, expected revision) | 최대 버전+1, 그룹 직렬화, 유일 인덱스 | 일치. `expected_version = 현재 최대 버전`, 유일 인덱스 위반을 `STALE_BASE`로 처리 |
| 이전본·활성본 삭제 금지(771행), 보존 기간 미정 | 삭제 불가 | 일치. 보존 기간 질문은 "영구 보존"으로 해소 |
| 관측 근거·FieldAssessment는 스키마 바깥에 기록 | Reference 안에는 `version`, `pages`만 허용 | 일치 |
| R05 실행 시 Reference 버전 고정 | `platforms_version` 필수 | 일치 |

## 3. v0.7과 충돌하거나 비어 있는 부분

### C1. "게시" 상태를 표현할 곳이 없음 (가장 중요)

- V11은 "검증·승인된 세대만 게시하고, 활성은 게시된 최대 버전"이라고 하지만 게시 여부를 담는 컬럼·테이블이 없다. `is_supported`는 활성 의미가 아니라고 R01 검증 기록이 명시했다.
- 이대로면 INSERT된 최대 버전이 곧 활성본이 된다. v0.7은 M07B(비활성 저장) → M08A(비활성 신규본 사전 검사) → M08B(활성화)로 저장과 활성화를 나눴는데, 이 구분이 사라진다. 사전 검사 실패한 버전도 이미 "최대 버전"이 된다.
- 행 삭제가 금지돼 있어 실패한 신규 버전을 지울 수도 없다.

**R03 제안**: 게시 상태를 Reference JSON 밖에 둔다. 후보는 두 가지다.
1. `operations`에 게시 이벤트(`type=TASK, action=PUBLISH_REFERENCE`, `record_refs=[세대 행 id]`)를 남기고, 활성 = "게시 이벤트가 있는 최대 버전"으로 정의. 새 컬럼이 필요 없다(V11 "no new columns" 방향과 맞음).
2. `platforms`에 게시 시각 컬럼 추가. 단순하지만 V11 물리 구조(32개 컬럼) 변경이다.

R03은 1번을 권장한다. 결정은 DB·API 담당인 R01에게 근거와 함께 공유한다.

### C2. 복구 방식이 포인터 전환에서 신규 버전 게시로 바뀜

- v0.7 M08D는 활성 포인터를 이전 revision으로 되돌린다(CAS). V11은 이전 `pages`를 복사해 버전 N+2를 새로 게시한다.
- 영향:
  - M08D 노드 정의를 "이전 pages 복사 → 신규 버전 저장 → 게시"로 바꿔야 한다. 복구도 저장 실패·불명확(SAVE_UNKNOWN) 분기를 갖게 된다.
  - 복구본은 이전 버전과 내용은 같지만 버전 번호가 다르다. R05 진행 중 작업이 고정한 `platforms_version`과 비교할 때 "내용 동일"을 판정할 digest가 필요하다.
  - 복구 버전은 v0.8 B1-A 평가와 건강 확인(M08E)에서 "새 버전"이 아니라 "복구본"으로 구분해 기록해야 한다. Reference JSON 안에 표시할 수 없으므로 `operations` 기록으로 남긴다.

### C3. revision·hash·generation 용어 정리

- v0.7은 `revision_id`, `hash`, `generation`을 따로 쓴다. V11에는 `reference.version`(그룹 안 번호)과 `platforms.id`(세대 행)만 있고 hash 저장 위치가 없다.
- **R03 결정**: v0.7의 `revision_id` → `platforms.id`, `generation` → `reference.version`으로 대응한다. `hash`는 저장하지 않고 Reference JSON의 정규화 직렬화로 매번 계산하며, 계산 규칙은 R03이 정해 R04·R05에 통보한다(R04 Q-R03 digest 질문과 같은 항목).

### C4. 배열 순서 외의 순서 표현 불가

- `Reference_item` 허용 속성은 `locator`, `requires`, `actions`뿐이다(additionalProperties=false).
- 오늘 논의한 `observed_ordinal` 같은 순서 필드는 넣을 수 없다. 신규 항목 위치는 **배열 위치로만** 표현한다(부모 그룹 → 관측 화면 순서, 근거 없으면 그룹 끝). v0.8 문서에 이 제약을 반영해야 한다.

### C5. 플랫폼 식별

- 플랫폼의 안정 식별자는 `homepage_url`이고 행 `id`는 세대마다 바뀐다. v0.7의 `platform_id`는 "`homepage_url` 그룹"을 뜻하도록 바꾼다. 행 `id`를 플랫폼 ID로 쓰면 버전마다 플랫폼이 달라 보인다.

## 4. R01 회신 (2026-12-17)

R01이 C1·C2·C3에 대해 다음과 같이 결정했다.

- C1: 게시 상태를 DB에 저장하지 않는다(컬럼·operations 이벤트 모두 추가 안 함). 런타임에서 후보를 검증하고 **사용 가능이 확인된 Reference만 신규 버전으로 저장**하며, 최대 버전이 활성본이다. → R03 제안 ①·② 모두 채택되지 않았고, 저장 전 검증으로 해결한다.
- C2: 복구 = 이전 pages를 복사한 신규 버전 저장(V11 규칙 확정). 양쪽 불가 시 운영자 알림 + 전문 AI.
- C3: `revision_id`·`generation`을 따로 두지 않고 `id`·`reference.version` 사용, 용어는 V11 기준으로 통일, digest는 런타임 계산.

반영 문서: `TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md`

## 5. R03 후속 작업

| # | 작업 | 대상 문서 |
|---|---|---|
| 1 | M07~M08 노드를 V11 기준으로 재정의(게시 이벤트, 복구=신규 버전) | v0.7 후속 개정 |
| 2 | Reference digest 계산 규칙 확정 후 R04·R05 통보 | 신규 |
| 3 | v0.8 A안 문서에 C4(배열 위치만 사용) 반영 | v0.8 |
| 4 | C1 게시 상태 표현 방식을 R01에 근거와 함께 공유 | Discord `#일반` |
