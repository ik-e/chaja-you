# TASK-072 R04·R05 최신 설계와 R03 계약 대조 (2026-12-18)

> 이 문서는 R04 v0.6 대조 이력이다. R04 v0.7에서 C1~C3 및 열린 incident A8 반영을 확인했다. 최신 R01·R04·R05 대조와 미확정 사항은 [최종 검증 §3](./TASK-072_final-closeout-20261218.md#3-모듈-간-계약-최종-대조)에 있다.

- 작성: R03 / 계약 정리 문서 U-6 처리
- 대조 대상
  - R04 TASK-073 **v0.6**: `origin/main` (12-18 09:46, `f00529cd`) `docs/members/R04/workspace/2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.6.md`
  - R05 TASK-074 v1.0: `origin/r05/design-20261216` (12-18 09:31) `docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md`
  - R03: `TASK-072_R03-module-contract-summary-20261218.md`
- 개정: 첫 판은 브랜치에 남아 있던 R04 v0.4로 대조했다. main의 v0.6으로 다시 대조해 이 판으로 교체한다.
- 결론: **R05 v1.0과 R04 v0.6 모두 V11 핵심 결정(최대 버전 = 활성본, generation 없음, 복구 = 새 버전, STALE)과 맞는다.** 남은 차이는 R04 v0.6이 아직 쓰는 "채택·검증·admission 메타", `operation_scope` 메타, R03 통지 이름 3가지다.

## 1. 일치하는 항목

| 항목 | R04 v0.6 | R05 v1.0 | R03 |
|---|---|---|---|
| 활성본 = 같은 `homepage_url` 그룹의 최대 `reference.version` | §5.8, Q-V11-08 해소 | 3.1절 | 일치 |
| `platform_id` = 버전 행(`platforms.id`), 플랫폼 그룹 = `homepage_url` | C-08, S2 | 3.1·3.2절 | 일치 |
| generation·revision_id 미사용 | §5.8, D-04 해소 | 3.1절 | 일치 |
| pins = `{lesson_id, latest_digest, lesson_updated_at, platform_id, reference_version, reference_digest, rules_blob}` (+UPDATE면 `target_url`, `applied_digest`) | §5.8 | 수용 | 수용 |
| 요청 버전 ≠ 최대 버전이면 최신으로 몰래 바꾸지 않고 `STALE` | E05, §5.8 | 3.1절 | 일치 |
| 복구본은 digest가 같아도 `reference_version`이 달라 `STALE` | CV-51 | 3.1절 | 일치 |
| `reference_digest` = `reference.pages`만, `version` 제외, **RFC 8785 정규화 후 SHA-256** | §5.8(후보 7개에서 기존 키 정렬·무공백 방식과 동일 결과 확인) | 런타임 digest | 일치(아래 C0) |
| 양쪽 불가 시 운영자 알림 + R03 AI 진단·검토 제안, 실행은 R05 관문만 | — | 3.1절 | 일치(A5) |
| R05 → R03 Reference 오류 피드백 | — | 7.4절 | I2 일치 |
| R04 → R03 Reference 보완 신호(익명 집계) | §13 | — | I8(필드명 v0.6 기준으로 맞춤) |

### C0. digest 정규화 기준 (정리)

R04 v0.6이 RFC 8785를 기준으로 정하고, 후보 7개에서 기존 방식과 결과가 같음을 확인했다. R03도 **RFC 8785**를 기준으로 유지한다. 현재 데이터에서 동일 결과가 나오는 참고 구현은 `json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`이며, 소수·보충 평면 문자 키가 들어오면 RFC 8785 구현을 따른다. (첫 판의 "기존 방식으로 되돌리자"는 제안은 철회한다.)

## 2. 남은 차이와 R03 제안

통합 설계 시점까지 이의가 없으면 제안대로 적용한다.

### C1. "채택·검증·admission 상태" 메타 (R04 R-06, S2, 8.5절)

- 현황: R04 v0.6은 Reference 메타로 채택·검증·`admission`을 받아 `admission != OPEN`이면 `PREVIEW_ONLY`로 고정한다. R-06에서 "V11에는 이 상태가 없다"고 적고 담당을 R03으로 두었다.
- R03 제안(계약 정리 A7)
  - **채택·검증 상태 = 저장 여부.** DB에 저장된 버전은 모두 R03 검증을 통과한 채택본이다. 저장되지 않은 후보는 읽을 수 없다.
  - **admission(외부 실행 허용) → 최대 버전 행 `is_supported`.** `false`면 R04 `PREVIEW_ONLY`, R05 외부 쓰기 차단. R03은 `is_supported`를 바꾸지 않는다(직전 행 값 복사). 현재 7개 플랫폼 전체 `PREVIEW_ONLY` 판정은 `is_supported=false`로 그대로 유지된다.

### C2. `operation_scope` 메타 (R04 R-05, E14)

- 현황: R04는 페이지별 CREATE/UPDATE 메타가 없어 `OPERATION_SCOPE_UNKNOWN`으로 실행을 막고, 담당을 R03으로 두었다.
- R03 제안: V11 Reference에 별도 칸이 없으므로 **해당 page의 `actions[].effect.operation`(CREATE/UPDATE/DELETE)에서 코드로 도출**한다. effect가 없는 page·동작은 `UNKNOWN`. R03은 관측 시 effect 근거가 확인된 경우에만 `effect`를 채운다(읽기 관측만으로 효과를 확정하지 않는 v0.7 원칙 유지).

### C3. R03 통지·조회 이름 (R04 §13 표, E29, CV-29)

| R04 v0.6 표기 | R03 제안 |
|---|---|
| R03 `ReferenceRead` | R01 API로 버전 행 직접 조회(`platforms.id`, `homepage_url`, `reference`, `is_supported`). R03 별도 조회 API는 두지 않음. digest는 소비자가 런타임 계산 |
| `ReferenceChangeNotice` `ACTIVE_CONFIRMED`·`ROLLBACK_CONFIRMED` | "최대 버전 변경 통지" `change_kind` = `UPDATE`·`RESTORE` (필드: `platform_key`, `reference_row_id`, `reference_version`, `previous_version`, `reference_digest`, `restored_from_version`, `changed_scope[]`). R04 E29 처리 내용은 그대로 유효 |

## 3. 반영 요청

| 대상 | 반영 요청 |
|---|---|
| R04 | C1·C2·C3을 다음 판에 반영. Q-R03-6(프람피 고정 질문)은 R03 관측 후 공유 |
| R05 | 1·7.4절의 "채택 상태 별도 대조"를 C1 기준(저장 = 채택, 실행 허용 = `is_supported`)으로 읽어 주면 됨. 3.1절은 수정 불필요 |
