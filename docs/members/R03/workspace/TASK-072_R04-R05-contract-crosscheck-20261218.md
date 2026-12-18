# TASK-072 R04·R05 최신 설계와 R03 계약 대조 (2026-12-18)

- 작성: R03 / 계약 정리 문서 U-6 처리
- 대조 대상
  - R04 TASK-073 v0.4: `origin/r04/design-20261216` (12-17 11:15) `docs/members/R04/workspace/2026-12-17_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.4.md`
  - R05 TASK-074 v1.0: `origin/r05/design-20261216` (12-18 09:31) `docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md`
  - R03: `TASK-072_R03-module-contract-summary-20261218.md`
- 결론: **R05는 V11 결정과 맞음**(3.1절에 12/17~18 결정 반영). **R04 v0.4는 V10 시점 용어(채택·admission·revision·generation·ReferenceChangeNotice phase)가 남아 있어** 아래 R03 제안으로 대응 관계를 정한다.

## 1. 일치하는 항목

| 항목 | R04 | R05 | R03 |
|---|---|---|---|
| 활성본 = 같은 `homepage_url` 그룹의 최대 `reference.version` | (v0.4 이후 결정) | 3.1절 일치 | 일치 |
| 후보 검증 실패 시 저장 안 함, 활성본 유지 | — | 일치 | 일치 |
| 복구 = 이전 pages 복제, 최대값+1 신규 버전 | — | 일치 | 일치 |
| 복구 저장 불명 시 실제 저장 확인 전 중복 저장 금지, 그동안 미전송 실행 보류 | — | 일치 | 일치(M07C) |
| 양쪽 불가 시 운영자 알림 + R03 AI 진단·검토 제안, 실행은 R05 관문만 | — | 일치 | 일치(A5) |
| 기준 변경 시 기본 STALE, 동일성 검증 시에만 기존 승인 유지 | 일치(E29) | 일치(3.1, 7.4) | 일치 |
| pins = `{lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob}` | 제안 | 수용 | 수용(아래 C1 해석 조건) |
| R05 → R03 Reference 오류 피드백(적용 버전, 실패 페이지·항목·동작, 마스킹 기대값·관측값) | — | 7.4절 일치 | I2 일치 |

## 2. 차이와 R03 제안

R01 12/18 지침("모듈 간 계약에 필요한 사항만 협의")에 따라, 모듈 간 계약에 걸리는 항목만 R03 제안으로 낸다. 통합 설계 시점까지 이의가 없으면 제안대로 적용한다.

### C1. pins의 `platform_id`가 무엇을 가리키는가

- 현황: R04 예시는 `"platform_id": "prompie"`(플랫폼 이름 문자열). V11에서 `platform_id`(applied 등)는 **버전 행 id(`platforms.id`)**다. pins에는 `reference_version`이 따로 없다. R05는 "버전 행 ID·reference.version을 별도로 대조"한다고 적었다.
- R03 제안: **pins의 `platform_id` = 변환에 사용한 Reference 버전 행의 `platforms.id`**. 버전이 바뀌면 행 id가 바뀌므로 pins 대조만으로 버전 변경이 STALE로 잡힌다. 플랫폼 그룹은 그 행의 `homepage_url`로 판단한다(V11 무결성 규칙). pins 필드 추가는 필요 없다.

### C2. digest 계산 방식 표현 통일

- 현황: R04·R03은 Q-R03-2에서 "객체 키 정렬·무공백 UTF-8 JSON SHA-256"으로 합의했다. R03 v0.8 초안과 12/18 R04 회신에는 "RFC 8785(JCS)"로 적었다. Reference 데이터(ASCII 키, 정수·문자열·불리언·null)에서는 두 방식 결과가 같지만, 표현이 둘이면 구현이 갈릴 수 있다.
- R03 제안: **기존 합의(Q-R03-2)를 정본으로 유지**하고 대상을 V11 `reference.pages` 배열로 명시한다. 기준 구현:
  `sha256(json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))` → `sha256:<hex>`.
  `version`은 넣지 않는다(복구본 digest = 원본 digest). RFC 8785 표기는 R03 문서에서 이 정의로 바꾼다.

### C3. R04의 "채택·검증·admission 상태" 입력

- 현황: R04 v0.4는 Reference 메타데이터로 `revision`, `digest`, 채택·검증·`admission` 상태를 받아 `admission != OPEN`이면 `PREVIEW_ONLY`로 고정한다. V11에는 채택·검증·admission을 저장할 곳이 없다(R01 결정).
- R03 제안
  - **채택·검증 상태 = 저장 여부**: DB에 저장된 버전은 모두 R03 검증을 통과한 채택본이다. 저장되지 않은 후보는 R04·R05가 읽을 수 없다.
  - **admission(외부 실행 허용) → 최대 버전 행의 `is_supported`**: `is_supported=false`이면 R04는 `PREVIEW_ONLY`, R05는 외부 쓰기 차단. R03은 `is_supported`를 바꾸지 않으며(직전 행 값 복사), 변경은 R01·운영자가 한다. 현재 7개 플랫폼이 모두 `PREVIEW_ONLY`인 R04 판정은 `is_supported=false`로 그대로 유지된다.
  - **업무 범위(`operation_scope`, Q-R03-1)**: V11 Reference에 별도 칸이 없으므로 해당 page의 `actions[].effect.operation`(CREATE/UPDATE/DELETE)에서 코드로 도출한다. effect가 없는 page·동작은 `UNKNOWN`.

### C4. `ReferenceRead`·`ReferenceChangeNotice` 대체

| R04 v0.4 | R03 제안(V11) |
|---|---|
| R03 `ReferenceRead`(revision·digest·generation·채택·admission·operation_scope) | R01 API로 최대 버전 행 직접 조회. 메타는 `reference_row_id`(=`platforms.id`), `reference_version`, `is_supported`. digest는 소비자가 런타임 계산. operation_scope는 C3 규칙으로 도출 |
| `ReferenceChangeNotice` phase `ACTIVE_CONFIRMED`·`ROLLBACK_CONFIRMED` + generation | "최대 버전 변경 통지" `change_kind` = `UPDATE`·`RESTORE`, `reference_version`·`previous_version`·`reference_digest`·`restored_from_version`. R04 E29·CV-29는 "통지 수신 또는 사용 직전 조회에서 기준 `reference_version`(=pins `platform_id` 행) ≠ 최대 버전"이면 STALE |
| D-04 동일 digest 롤백 시 `generation` 보존 위치 | **해소**: generation 없음. 복구는 새 버전 행이므로 pins `platform_id`가 바뀌어 STALE로 잡힘 |

### C5. R04 → R03 Reference 보완 신호(D-12)

- 현황: R04는 익명 집계 신호(`platform_id`, `field_id`, `operation`, `reference_revision_id`, `reference_digest`, `rules_blob`, `issue_code`, `unknown_part`, `binding_ref`, 카운트·시각)를 API 로그 집계 → R03 보완 큐로 보내자고 제안했다. R03 계약 입력 목록에 없었다.
- R03 제안: **수용**. 입력 I8로 추가하고 `reference_revision_id` → `reference_row_id`로 이름만 바꾼다. 용도는 다음 00:00 run의 관측 우선순위 조정이며, 신호만으로 Reference를 바꾸지 않는다(관측 근거 필요).

### C6. R05의 "채택 상태 별도 대조" 표현

- 현황: R05 1·7.4절은 "실제 채택 상태를 별도로 대조"한다고 적었다.
- R03 제안: C3과 같이 **저장 = 채택**이므로 별도 채택 상태 대조는 필요 없다. R05는 (1) pins `platform_id` 행 = 현재 최대 버전 행, (2) 최대 버전 행 `is_supported=true`만 확인한다. 이는 계약 정리 A1과 같은 규칙이다.

## 3. R04·R05에 요청하는 반영

| 대상 | 반영 요청 |
|---|---|
| R04 | C1~C5를 v0.5에 반영(용어: revision → `reference_row_id`/`reference_version`, generation 삭제, admission → `is_supported`, ReferenceChangeNotice → 최대 버전 변경 통지). Q-R03-6(프람피 고정 질문)은 R03 관측 후 공유 |
| R05 | C1·C6 확인. 3.1절은 수정 불필요 |
