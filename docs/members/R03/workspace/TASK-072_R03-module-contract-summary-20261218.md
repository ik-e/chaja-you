# R03 모듈 책임·외부 계약 정리 (통합 설계 입력용)

- 작성일: 2026-12-18 / 작성: R03 / 대상 TASK: TASK-072
- 목적: R01 2026-12-18 오전 요청(11시까지 5개 항목 정리)에 대한 R03 제출본. 논리 설계 기준이다. 0.1절에 R01 후속 회신과 R03 검토 근거를 기록했다. 실제 모듈 연동은 미검증이다.
- 기준: DB V11(`origin/r01/db-reference-minimal-20261216` @ `6837c4ed`, 2026-12-18 확정 무결성 규칙), R01 2026-12-17 회신(게시 상태 미저장·최대 버전 = 활성본·복구 = 신규 버전), R01 2026-12-18 09:28 검토 결과, TASK-072 v0.7 및 v0.8 초안
- 상세 근거 문서
  - 저장·사용 확인·복구: `TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md`
  - AI 판단 범위(A안): `TASK-072_AI-judgment-scope-expansion-A-v0.8-draft-20261217.md`
  - AI 프롬프트: `TASK-072_MA-prompt-draft-v0.2-20261217.md`
  - 전체 검토: `TASK-072_design-set-review-20261218.md`

## 0. 협의가 필요한 사항 (공통 정책·모듈 간 계약)

R03 내부 설계는 R03이 확정한다. 아래 4건은 다른 모듈에 영향을 주므로 **R03 제안**을 먼저 제시한다. 통합 설계 시점까지 이의가 없으면 R03 제안을 기준으로 적용한다.

| # | 사항 | R03 제안(이의 없으면 적용) | 영향 대상 |
|---|---|---|---|
| A1 | 실행 게이트(admission OPEN/CHECKING/BLOCKED) 폐기 후 신규 업무 진입 기준 | 게이트를 두지 않는다. R05는 전송 직전 "고정한 `platforms_version` = 현재 최대 버전"을 확인하고, 다르면 STALE로 보류·재준비 | R05 |
| A2 | ~~저장 전 사용 가능성 검증 기준~~ | **R01 정책 변경(12/18)으로 대체**: 저장 시점에는 구조·규격·관측 근거만 검증해 저장, 실제 동작 검증은 R04·R05 사용 시점. dry-run은 보조 | — |
| A8 | 사용 불가 Reference의 반복 사용 방지·재개 | 양쪽 불가 시 R03이 incident를 기록한다. R04·R05는 사용 직전 해당 범위의 열린 incident를 조회한다. 새 버전 저장 후에도 중단 상태를 유지하고, 현재 최대 버전의 일반 경로에서 원래 실패 범위의 해소 근거가 확인되면 닫는다. 종료 근거와 버전을 기록한다(0.1절·상세안 0.3절). | R01(API·operations), R04, R05 |
| A3 | Reference 변경 통지 전달 수단 | DB 이벤트를 쓰지 않으므로 API 계약에 "최대 버전 변경 통지"를 포함. 통지는 참고 신호이고 소비자는 사용 직전에 최대 버전을 직접 조회 | R01(API) |
| A6 | ~~pins의 `platform_id` 의미~~ | **해소**: R04 v0.6이 `platform_id` = 버전 행, pins에 `reference_version` 추가로 반영 | — |
| A7 | admission(외부 실행 허용)·채택 상태·업무 범위 대체 | 저장 = 채택·검증 완료. 외부 실행 허용은 **최대 버전 행 `is_supported`**(false면 R04 `PREVIEW_ONLY`, R05 쓰기 차단). 업무 범위(`operation_scope`)는 page의 `actions[].effect.operation`에서 도출, 없으면 `UNKNOWN`. R04 v0.7 §5.8 및 §12.3 반영 확인. R05 전송 직전 관문 적용은 통합 확인 | R01, R05 |
| A5 | 양쪽 Reference 사용 불가 시 대응 범위 | V11 규칙(해당 범위 실행 중단 + 운영자 알림)에 더해, R01 12/17 회신대로 **전문 AI 진단·대체 경로 제안을 시작**한다. 대체 경로의 실제 실행은 R05 승인·검증 경로로만 하며, 정책 미활성 시 진단 결과로 종료 | R01, R05 |

### 0.1 R01 후속 회신 대조 및 통합 설계 입력

회신 근거는 사용자가 전달한 R01 메시지다. [인계서 5절](./TASK-072_handoff-20261218.md#5-대기-중인-회신)의 R01 확인 항목 중 열린 incident 조회, 최대 버전 변경 통지, R03 저장 권한, run 결과 기록이 통합 설계 범위에 해당한다. R01은 R03에 호출 시점·조건, 입출력, 결과 처리와 오류 대응을 정의하도록 요청했다. 기존 API나 operations 후보에 맞출 의무는 없으며, 신규 Reference 저장만으로 incident를 닫는 기준은 재검토하도록 했다. 운영 PostgreSQL 버전은 회신에 제시되지 않았다. [검토 근거 원본](../../../artifacts/planning/lesson-registration-20261130/R03/TASK-072-r01-feedback-review-20261218.json)

| 항목·기존 근거 | 시점·조건 및 입력 | 결과·오류 대응(R03 제안) |
|---|---|---|
| 열린 incident 조회(A8, 3.1절) | R04 정상 변환 시작 전, R05 외부 전송 직전. 입력은 플랫폼 그룹(`platform_key`)과 대상 업무 범위(페이지·항목·동작) | 일치하거나 겹치는 열린 incident의 식별자·범위·상태를 반환한다. OPEN이면 R04는 PREVIEW_ONLY, R05는 전송 보류. 조회 실패·범위 판정 불명도 같은 보류를 적용하고 원인을 기록한다. 열림 없음이면 기존 버전·지원 여부·승인 검사를 이어간다. |
| 최대 버전 변경 통지(A3, O2) | 갱신·복구 저장 후 M08C에서 digest와 최대 버전 일치를 확인한 시점. 입력은 확정된 버전 행, 이전 버전, 변경 범위, 실행 참조 | O2의 UPDATE/RESTORE 정보를 전달한다. 수신자는 영향 범위를 재검증하고 사용 직전 최대 버전을 직접 조회한다. 전달 불명·실패는 저장 결과와 별도로 기록하고, 중복 수신이나 뒤늦은 도착은 버전 비교로 처리한다. |
| R03 저장 권한(O1, M07V·M07A/B·M08D) | 구조·규격·관측 근거를 통과한 갱신 또는 확인된 직전 pages의 복구 저장 시. 입력은 기준 행·버전, 대상 플랫폼, 후보 pages와 digest | 신뢰된 R03 저장 모듈에 신규 행 INSERT가 필요하다. 성공 시 행·버전을 반환한다. 기준 변경은 재비교, 응답 유실은 목표 버전·digest 재조회 후 미저장일 때만 1회 재시도한다. 권한 거부·확정 실패는 기록하고 운영자에게 보고한다. |
| run 결과 기록(O6, MR) | 모니터링·갱신·복구 run이 끝날 때. 입력은 run ID, 플랫폼·범위, 결과·코드, 관련 버전, 근거·오류 | 결과 기록 참조 또는 기록 실패를 반환한다. 저장 성공과 incident 해소 여부를 독립적으로 기록한다. 기록 실패 시 원래 처리 결과를 보존하고 운영자에게 보고한다. |

**종료 조건 교정 근거.** M07V는 구조·규격·관측 근거를, M08C는 저장 행의 digest와 최신성을 확인한다. 두 검사는 R04 변환 또는 R05 실행에서 관측된 원래 실패가 해소됐다는 증거를 제공하지 않는다. 기존 MV-17/T13은 저장 확인과 incident 닫기를 묶고 있어 분리했다. 새 버전 저장·변경 통지는 MV-17, 같은 범위의 최신 버전 사용 가능 확인과 종료는 MV-35, 실패·미확인·범위 또는 버전 불일치는 MV-34다. [저장·복구 상세안 0.3절](./TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md#03-사용-불가-reference의-반복-사용-방지와-재개-r03-제안) · [전이 원장](./TASK-072_v0.8-save-restore-transition-ledger-20261218.md)

**통합 및 검증 후 재검토할 사항.** 범위 겹침 기준과 R04·R05가 확인할 구체 증거는 넓게 보류하거나 잘못 재개할 위험이 있어 플랫폼·업무별 사례로 확인한다. 최신 버전 비교와 incident 종료 기록을 결합하는 방법, 통지의 재전달·중복 처리, 권한 주체 등록 및 결과 기록 방식은 R01 통합에서 결정한다. 기존 운영 권한 안에서 동작을 입증할 수 없는 범위는 열린 상태로 유지한다.

## 1. 최근 합의 및 DB V11 반영 내용

### 1.1 반영한 결정

| 결정 | R03 설계 반영 |
|---|---|
| 게시 상태를 DB에 저장하지 않음 | 저장 = 활성화. 저장 전에는 저장 시점 검증(M07V)만 하고, 실제 동작 검증은 사용 시점(아래 12/18 정책) |
| 저장 시점 검증 후 신규 버전 저장(R01 12/18 정책 변경) | M07V: 구조(V11 Schema·SQL 규칙), 규격·의미, 변경 항목별 관측 근거를 검증하고 통과하면 저장. 실제 동작 검증은 R04·R05 사용 시점. R04·R05 dry-run은 보조 |
| 사용 시점 실패 시 복구·중단 | R04·R05 실패 피드백 → 직전 버전 사용 가능하면 복구 버전 저장, 아니면 해당 범위 정상 실행 중단 + 운영자 알림 + 전문 AI(기존 합의). 병행해 대상 범위 즉시 관측 run으로 신규 버전 생성 시도 |
| 최대 버전 = 활성본 | 활성본 조회 = `platforms`에서 같은 `homepage_url`의 최대 `reference.version` |
| 기존 행 삭제 금지 | 실패한 버전도 이력으로 보존(V11 트리거와 일치) |
| 복구 = 이전 pages 복사 신규 버전 | 신규본 사용 실패 → 직전 버전 실화면 확인 → 직전 `pages` 복사본을 새 버전으로 저장 |
| 양쪽 불가 → 운영자 알림 + 전문 AI | 기존 incident 인계(MI → S01) 유지 |
| `revision_id`·`generation` 미도입 | `platforms.id`, `reference.version` 사용 |
| digest 런타임 계산 | `reference_digest` = `pages`만 RFC 8785 정규화 후 SHA-256(R04 v0.6과 동일) |
| AI는 제안만, 코드가 검증·병합·저장 | 유지. AI 판단 범위는 의미 매핑 + 필수/선택 판정 + 신규 항목 분류(A안) |
| 모니터링 주기 | 매일 00:00 1회 실행(사용자 결정). 이전 run이 끝나지 않았으면 새 run을 시작하지 않고 보고 |
| 구체 검증·동시성 처리는 담당 모듈이 정의(V11 무결성 규칙 2026-12-18) | 저장 트랜잭션(그룹 단위 advisory lock + 최대 버전 재확인 + INSERT)은 R03 저장 모듈이 수행. 유일 인덱스가 최종 방어선 |
| 하나의 레슨은 동일 플랫폼에 등록물 하나, 플랫폼 동일성은 `homepage_url`(V11 무결성 규칙 2026-12-18) | R03 `platform_key` = `homepage_url` 기준과 일치 |
| 신규 버전 행의 `name`·`is_supported` (R03 결정) | 직전 최대 버전 행 값을 그대로 복사. R03은 두 값을 바꾸지 않음. 지원 여부는 **최대 버전 행 기준**으로 판단하며, 변경은 R01·운영자가 최대 버전 행에 반영 |

### 1.2 용어 통일 (설계서·계약 공통)

| 용어 | DB V11 | 의미 |
|---|---|---|
| `platform_key` | `platforms.homepage_url` | 플랫폼 그룹(버전이 바뀌어도 같음) |
| `reference_row_id` | `platforms.id` | 특정 버전이 저장된 행 |
| `reference_version` | `platforms.reference->'version'` | 그룹 안 버전 번호. 최대값이 활성본 |
| `reference_digest` | (저장 안 함) | `pages` 내용 지문(계산식 O7). 복구본은 원본과 같은 값 |
| `platforms_version` | `operations.data.platforms_version` | R05 외부 실행 TASK가 고정한 버전 |

### 1.3 폐기하는 v0.7 개념

| v0.7 개념 | 대체 |
|---|---|
| 비활성 저장 → 활성화 CAS(M08A·M08B) | 저장 시점 검증(M07V) → 저장(즉시 활성) |
| 활성 포인터·`activation_generation`·`active_revision_id` | 최대 `reference_version` |
| admission 게이트(OPEN/CHECKING/BLOCKED) | 없음. A1 규칙으로 대체 |
| `ReferenceChangeNotice.phase`(SAVED_INACTIVE, ACTIVATION_CHECKING, ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED 등) | "최대 버전 변경 통지"(`change_kind` = UPDATE / RESTORE) |
| 롤백(포인터 되돌리기) | 복구 = 직전 pages 복사 신규 버전 |
| Reference 루트 = 페이지 배열(V10·V06.3) | `{version, pages}` 객체(V11) |

## 2. 모듈 책임과 외부 입출력 계약

### 2.1 책임

| 구분 | R03 책임 | R03 책임 아님 |
|---|---|---|
| 관측 | 7개 플랫폼 화면을 read-only로 관측하고 근거 수집 | 외부 플랫폼 쓰기(등록·수정·삭제) |
| 변환·비교 | 관측 결과를 Reference 형식으로 변환, 활성본과 비교, 변경 분류 | 레슨 정보 → 플랫폼 입력값 변환(R04) |
| AI 판단 | 코드로 정해지지 않는 의미 매핑·필수/선택·신규 항목 분류를 AI 제안으로 받고 코드로 검증 | AI에게 저장·실행 권한 부여 |
| 저장·복구 | 검증된 Reference 저장, 실패 범위 재관측 및 직전 버전 사용 가능 확인, 복구 버전 저장 | DB 물리 구조·API(R01), 외부 업무 실행·결과 확인(R05) |
| 통지 | 최대 버전 변경 통지, R04 binding 영향 표시 | 통지 수신 후 입력안 재검증(R04), 실행 보류(R05) |
| 예외 | 양쪽 Reference 불가 판정, incident 등록, 운영자 알림, 전문 AI 대체 경로 제안 | 대체 경로의 실제 실행과 효과 확인(R05) |

### 2.2 R03이 제공하는 출력

| ID | 출력 | 받는 쪽 | 주요 필드 | 시점 |
|---|---|---|---|---|
| O1 | Reference 신규 버전 저장 | DB(R03 저장 모듈이 V11 규칙대로 INSERT) | `platforms` 행: `homepage_url`, `name`, `is_supported`(복사), `reference = {version: 기준+1, pages}` | M07B·M08D 성공 시 |
| O2 | 최대 버전 변경 통지 | R04·R05 | `platform_key`, `reference_row_id`, `reference_version`, `previous_version`, `reference_digest`, `change_kind`(UPDATE/RESTORE), `restored_from_version`, `changed_scope[]`, `run_id` | O1 직후 |
| O3 | 필수 신규 항목 binding 영향 | R04 | `platform_key`, `page_key`, `target_id`, `requiredness`(REQUIRED/CONDITIONAL), `condition`(`Reference_expectation[]`), `action_types`, `value_type`, `binding_status`(MISSING/PRESENT), `reference_version`, `evidence_ids` | 신규 필수 항목 저장 시 |
| O4 | incident 인계(양쪽 불가) | 전문 AI 제어 코드, R05, 운영자 | `incident_id`, `platform_key`, `affected_scope`, `old_reference`·`new_reference`(각 `{reference_row_id, reference_version, reference_digest}` + 실패 근거), `evidence_refs`, `operator_alert_ref` | M08F BOTH_FAILED |
| O5 | 전문 AI 계획 제안(PlanProposal) | R05 | `incident_id`, `work_id`, `plan_revision`, `goal_ref`, `ordered_action_proposals[]`, `screen_evidence_refs`, `uncertainty`, `required_human_steps`, `estimated_upper_cost`, `estimated_time` | S05 검증 통과 시 |
| O6 | run 결과 기록 | R01(operations 기록) | `run_id`, `platform_key`, `outcome`(SUCCESS/FAILED/UNKNOWN), `result_code`(NEW_ACTIVE, NO_CHANGE, RESTORED, NOT_USABLE, STALE_BASE, SAVE_UNKNOWN 등), `reference_version`, `errors[]` | 매 run 종료 |
| O7 | digest 계산 규칙 | R04·R05 | `reference.pages`만(version 제외) RFC 8785 정규화 → SHA-256 → `sha256:<hex>`. 현재 데이터에서는 `json.dumps(pages, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`와 결과 동일(R04 v0.6 확인) | 계약 공유 시 1회 |

O6의 논리 입력은 0.1절을 따른다. 관측 일부가 실패하면 `PARTIAL`과 미관측 범위·원인·근거를 보존한다(예: 편집 폼 일부 접근 거부). 조회 결과 자체가 불명확하면 `UNKNOWN`과 조회 대상·원인·근거를 보존한다(예: 현재 버전 조회 시간 초과). 두 사례는 쓰기·변경 통지 0회이며 `NO_CHANGE`로 집계하지 않는다. R01 통합에서 outcome/result_code 대응과 기록 구조를 확정한다. MV-17은 저장 결과, MV-34는 `INCIDENT_REMAINS_OPEN`, MV-35는 `INCIDENT_CLOSED_NO_SAVE`를 각각 기록한다. 재개 가능 여부는 열린 incident 조회와 기준 최신성으로 판단한다. `TASK / MONITOR_REFERENCE`와 `END`는 이전 operations 매핑 후보이며, 기록 형식과 전달 방식은 R01 통합 설계에서 정한다.

### 2.3 R03이 받는 입력

| ID | 입력 | 주는 쪽 | 주요 필드 | 용도 |
|---|---|---|---|---|
| I1 | 활성 Reference 조회 | DB(R01 API) | `homepage_url`별 최대 `reference.version` 행 | 비교 기준(M01) |
| I2 | Reference 오류 피드백 | R05 | 적용 버전, 실패 단계, 관측 범위, 기대·관측 결과, 전송 상태, 가린 근거 참조를 담은 JSON(2.4절) | 사용 실패 분류 및 동일 범위 재관측(M09 → M08E 등) |
| I3 | 변환 dry-run 결과(보조) | R04 | 요청 `{platform_key, candidate_reference, lesson_ref}` → `{status: OK/FAIL/NEEDS_REVIEW, unbound_required_fields[], errors[]}` | 저장 전 보조 검증(저장 조건 아님) |
| I9 | 변환 시점 Reference 실패 피드백 | R04 | `platform_id`(버전 행), `reference_version`, `reference_digest`, 실패 page·`field_id`·binding, 오류 코드(E05·E13·E14 등), 근거 | 사용 시점 실패 감지(0.2절 M09) |
| I4 | 실행 계획 dry-run 결과(보조) | R05 | 요청 `{platform_key, candidate_reference, goal}` → `{status, plan_ref, blocked_reasons[]}` | 저장 전 보조 검증(저장 조건 아님) |
| I5 | WorkContext | R05 | `work_id`, `goal_index`, `approval_ref`, `approved_goal`, `target_ref`, `pins`(`platforms_version` 포함), `prior_execution_status`, `claim_ref` | 전문 AI 계획 수립 |
| I6 | 실행 결과(Outcome) | R05 | `work_outcome`(VERIFIED_SUCCESS 등), `result_ref`, `evidence_refs`, `send_phase` | 원래 실패의 재검증 근거 확인. 대체 경로 결과는 재관측 신호 |
| I8 | Reference 보완 신호(익명 집계, R04 D-12) | R04 → API 로그 집계 | `platform_id`(버전 행), `field_id`, `operation`, `reference_version`, `reference_digest`, `rules_blob`, `issue_code`, `unknown_part`, `binding_ref`, 집계 카운트·시각(사용자·레슨 ID·원문 제외) | 다음 run 관측 우선순위 조정. 신호만으로 Reference를 바꾸지 않음 |
| I7 | 실행 정책·예산 | 운영자 / R01 | 허용 도구·도메인, 시간·비용 한도, 중지 상태 | 전문 AI 진단·제안 허용 |

### 2.4 R05 실패 피드백 JSON과 화면 정보 범위 (I2)

R05가 정상 경로 실행 중 Reference 실패를 관측하면 아래 정보를 R03에 넘긴다. R03이 같은 범위를 관측할 수 있도록 논리적인 위치와 맥락을 적는다. 필드명과 전송 상태의 실제 코드값은 R01 통합 API에서 맞춘다.

| 논리 필드 | 필요 조건 및 내용 |
|---|---|
| `feedback_id`, `platform_key` | 필수. 실패 피드백 식별자, 플랫폼 그룹의 `homepage_url` |
| `applied_reference` | 필수. 실제 사용한 `reference_row_id`, `reference_version`, `reference_digest`. R03은 현재 최대 버전과 대조한다. |
| `failed_step` | 필수. 페이지 URL, 실패한 항목 locator, 동작 유형 및 업무 동작. 주소의 사용자 정보나 비공개 매개변수는 제거하고 필요하면 대상 참조를 함께 쓴다. |
| `observation_scope` | 필수. 정확한 대상을 가리키는 참조, 관측 역할과 실패 영역. 활성 탭·열린 모달·부모 컨테이너는 같은 범위를 재현하는 데 필요한 값만 넣는다. |
| `expected`, `observed`, `observed_at`, `evidence_refs` | 필수. 기대한 화면 상태 또는 동작, 관측 결과, 시각, 마스킹된 근거 참조. 문구만으로 구분이 어려울 때 실패 영역만 가린 화면 캡처의 참조를 선택적으로 포함한다. |
| `send_phase`, `send_evidence_refs` | 전송 상태는 필수. 전문 AI 예외 경로를 요청하려면 `NOT_SENT`와 미전송 근거 참조가 필요하다. 전송됐거나 여부가 불명확한 기존 업무는 R05가 결과만 조회한다. |

아래 값은 저장 버튼이 화면에서 보이지 않은 상황을 가정한 예시다.

```json
{
  "feedback_id": "feedback-1042",
  "platform_key": "https://example.invalid",
  "applied_reference": {
    "reference_row_id": 81,
    "reference_version": 8,
    "reference_digest": "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
  },
  "failed_step": {
    "page_url": "https://example.invalid/lessons/42/edit",
    "item_locator": "css=#save",
    "action_type": "CLICK",
    "operation": "UPDATE"
  },
  "observation_scope": {
    "target_ref": "target-42",
    "role": "SELLER",
    "region": "기본 정보 폼",
    "active_tab": "기본 정보"
  },
  "expected": "저장 버튼이 하나 표시됨",
  "observed": "해당 버튼을 찾지 못함",
  "observed_at": "2026-12-18T11:30:00+09:00",
  "evidence_refs": ["evidence-1042"],
  "send_phase": "NOT_SENT",
  "send_evidence_refs": ["send-trace-1042"]
}
```

화면 정보의 경계는 실패한 페이지·단계·폼과 이를 식별하는 최소한의 탭·모달·부모 조건이다. 전체 DOM·화면, 다른 탭의 데이터, 승인 입력값 원문, 계정 정보·인증정보·세션은 인계 대상에서 제외한다. 근거 참조는 받은 쪽이 권한 범위에서만 볼 수 있게 연결한다.

R03은 같은 대상·역할·범위를 허용된 읽기 경로로 재현해 직전 버전 사용 가능 여부와 내부 `screen_snapshot`을 만든다. 스냅샷에서도 실패 폼의 태그·역할·라벨·안정 속성·표시 및 활성 상태 등 판정에 필요한 값만 마스킹해 사용한다. 같은 화면이나 조건을 재현할 수 없거나 관측 근거가 부족하면 `UNKNOWN`으로 기록하고 복구 판단을 보류한다. 과거 버전 피드백은 해당 버전의 이력으로만 남긴다.

I2의 예시를 사용한 [합성 인계 시험](./TASK-072_v0.8-r05-feedback-handoff-tests-20261218.py) 10/10 통과. 같은 범위·직전 버전 근거에서 복구, 재현 불가·범위 불일치·근거 부족에서 보류, 미해소 재검증에서 `INCIDENT_REMAINS_OPEN`, 전송 불명에서 결과 조회만 수행하는 분기를 확인했다. 실제 모듈·API 호출은 이 합성 시험의 검증 범위 밖이다. [검증 근거](../../../artifacts/planning/lesson-registration-20261130/R03/TASK-072-r05-feedback-handoff-validation-20261218.json)

## 3. 다른 모듈에 요청하거나 제공할 것

### 3.1 요청

| 대상 | 요청 | 필요 이유 | 없을 때 R03 동작 |
|---|---|---|---|
| R01 | R03 저장 모듈의 `platforms` INSERT 권한(신뢰된 쓰기 모듈 등록) | V11 "직접 쓰기 권한 제한" 규칙 | — (필수) |
| R01 | 활성 Reference 조회 API(최대 버전) | R03·R04·R05 공통 기준 | — (필수) |
| R01 | 최대 버전 변경 통지 전달 수단(A3) | R04·R05 재검증 시작 신호 | 통지 없이 소비자가 사용 직전 조회 |
| R01 | O6 run 결과의 operations 매핑 확정 | 실행 이력·감사 | 런타임 로그로만 보존 |
| R04 | 변환 dry-run 진입점(I3, 보조) | 저장 전 보조 확인 | 없이 저장(R01 12/18) |
| R04 | 변환 시점 Reference 실패 피드백(I9) | 사용 시점 실패 감지 | 다음 00:00 run까지 감지 지연 |
| R01·R04·R05 | 사용 직전 열린 incident 조회(A8), 원래 실패에 대한 일반 경로 재검증 근거 | 해당 업무 범위 반복 실패 방지 | R04 PREVIEW_ONLY, R05 전송 보류. 조회 실패 또는 재검증 미확인은 기록 |
| R04 | O3 수신 후 binding 추가 여부 회신 | 필수 신규 항목이 업무를 막는지 판단 | 해당 업무 보류 상태 유지 |
| R05 | 실행 계획 dry-run 진입점(I4, 보조) | 저장 전 보조 확인 | 없이 저장(R01 12/18) |
| R05 | 전송 직전 `platforms_version` = 최대 버전 확인(A1) | 게이트 폐기 후 안전 장치 | — (필수) |
| R05 | Reference 오류 피드백(I2)을 2.4절의 구조화된 JSON으로 전달 | 실패한 대상을 식별해 R03이 재관측 | 다음 정기 run에서 확인. 범위·근거를 재현할 수 없으면 판단 보류 |
| R05 | 전문 AI 계획의 실행(S06)과 효과 확인(S07) | R03은 외부 쓰기를 하지 않음 | 계획은 진단 결과로만 종료 |

### 3.2 제공

| 대상 | 제공 |
|---|---|
| R04 | O2 통지, O3 binding 영향, O7 digest 규칙, 필수/선택·조건부 필수의 V11 표현 규칙(INPUT action `value_required`, 조건은 `when`) |
| R05 | O2 통지, O4 incident, O5 계획 제안, O7 digest 규칙, 피드백 처리 결과 |
| R01 | O1 저장 요청 형식, O6 run 결과, V11 보완 의견(필요 시 근거와 함께) |
| 운영자 | 7절 알림 |

## 4. 오류 발생 시 외부 전달 정보와 대응

R03 내부에서 처리가 끝나는 오류(형식 재생성, STALE 재비교 1회 등)는 run 결과(O6)에만 남긴다. 아래는 다른 모듈이나 운영자가 알아야 하는 경우다.

| 상황 | 전달 대상 | 전달 정보 | R03 대응 | 상대 대응 |
|---|---|---|---|---|
| 신규 후보 저장 시점 검증 실패(INVALID·INSUFFICIENT_EVIDENCE) | O6 기록, 운영자(요약) | `platform_key`, 실패 검사(구조·규격·근거), 근거 | 저장 안 함. 활성본 유지 | 없음(활성본 변화 없음) |
| 사용 시점 실패(R04 I9·R05 I2) → 직전 버전 사용 가능 | R04·R05(O2 `RESTORE`), O6 | 실패 버전, 복구 버전, `restored_from_version` | 복구 버전 저장 | STALE 재검증 후 재개 |
| 사용 시점 실패 → 직전 버전도 불가 | 운영자(긴급), R04·R05, 전문 AI(실행 중 진입 시) | 실패 범위, 양쪽 실패 근거, incident 참조 | 해당 범위 정상 실행 중단, incident 등록, 대상 범위 즉시 관측 run | R04 `PREVIEW_ONLY`, R05 보류. incident 닫힘 후 재개 |
| 관측 범위 부족·접근 실패(PARTIAL/UNKNOWN) | O6 기록 | 미관측 범위, 원인 | 저장 안 함. 다음 run 재관측 | 없음 |
| 대규모 변경(FIELD_ADDED 10개 초과 또는 AI 호출 20회 초과) | 운영자 | `platform_key`, 변경 수, 보류 항목 | 전 항목 HOLD | 운영자 검토 |
| 동시 갱신 패배(STALE 재비교 실패) | O6 기록 | 기준 버전, 현재 최대 버전 | 다음 run에서 새 기준으로 처리 | 없음 |
| 저장 결과 불명(SAVE_UNKNOWN) | 운영자 | `platform_key`, 목표 버전, `reference_digest` | 재저장 금지, 해당 플랫폼 다음 갱신 보류 | 운영자가 DB 상태 확인 |
| 저장 후 신규본 사용 실패 → 복구 성공 | R04·R05(O2, `change_kind=RESTORE`), O6 | 실패 버전, 복구 버전, `restored_from_version` | 복구 버전 저장 | R04 재검증, R05 진행 중 작업 STALE 처리 |
| 복구 결과 불명·경합(RECOVERY_UNKNOWN/SUPERSEDED) | 운영자 | 실패 버전, 현재 최대 버전 | 추가 쓰기 중단 | 운영자 확인 |
| 신규·이전 모두 사용 불가(BOTH_FAILED) | 운영자(긴급), 전문 AI 제어 코드, R05(O4) | O4 전체 | incident 등록, 전문 AI 진단·대체 경로 제안 | R05: 해당 범위 업무 보류, 승인된 업무만 S06 실행 |
| 활성본 조회 불가(DB 장애) | 운영자 | 실패 시각, 오류 | run 시작 안 함 | 운영자·R01 확인 |
| R05 피드백이 이미 지난 버전 대상 | R05(처리 결과) | 피드백 ID, 현재 최대 버전 | 이전 버전 문제로 기록만 | R05가 최신 버전으로 재준비 |
| 전문 AI 계획 불가·한도 초과 | 운영자, R05(O5 없음 통지) | incident_id, 사유 | 진단 결과로 종료 | 업무 보류 또는 사용자 안내(R05) |

## 5. 미확정 사항과 추가 검증 필요 사항

### 5.1 미확정

| # | 사항 | 담당 | 비고 |
|---|---|---|---|
| U-1 | R01 네 항목 통합 설계 범위 확인, R03 논리 계약과 종료 조건 교정 완료(0.1절). 물리 계약 및 전달 수단은 통합 설계에서 결정 | R01·R03 | R04·R05의 적용 확인과 운영 PostgreSQL 버전 확인 대기 |
| U-7 | ~~양쪽 불가 시 전문 AI 포함 여부~~ → 0절 A5로 R03 제안 제시 | R01 | — |
| U-2 | 전문 AI 진입 전 직전 버전 관측과 진단용 추가 읽기는 R03 관측 어댑터가 수행. [전문 AI 제안](./TASK-072_specialist-ai-alternative-path-proposal-20261218.md) | R03·R05 | R05의 실패 정보 인계 필드와 동일 화면·대상 재현 가능 여부 확인 대기 |
| U-3 | 플랫폼별 필수 표시 신호의 DOM 판정 방법 | R03 | 현재는 관측 기록 문구 수준. 숨고·프람피는 신호 미확립 |
| U-4 | U3 표본 크기(변경 없는 page당 3개) | R03 | 평가 후 조정 |
| U-5 | AI 모델·비용 단가 | R03 | B0/B1/B1-A 평가 후 결정 |
| U-6 | ~~R04·R05 필드 대조~~ → 완료(R04 v0.6, R05 v1.0 기준): `TASK-072_R04-R05-contract-crosscheck-20261218.md`. V11 핵심 결정은 양쪽 일치, R04에 A7·operation_scope·통지 이름 반영 요청 | R03 | 완료 |

### 5.2 추가 검증 필요

| # | 검증 | 방법 |
|---|---|---|
| V-1 | ~~저장 트랜잭션과 유일 인덱스 경합~~ → **완료**: PostgreSQL 14 일회용 클러스터 + V11 `schema.sql`, `TASK-072_v0.8-v11-postgres-save-tests-20261218.py` D2·D3 통과 | — |
| V-2 | ~~U1 런타임 검증과 V11 규칙 일치~~ → **완료**: `TASK-072_v0.8-v11-representation-check-20261218.py`(JSON Schema 10/10), PG 시험 D8(SQL 규칙). page_url 중복은 SQL 규칙만 거부함을 확인 → M07V는 두 규칙 모두 적용 | — |
| V-3 | **DB 검증 완료**. PG 시험 D4와 Windows 저장 프로세스 강제 종료 시험 5/5 통과. 일반 저장·M08D 복구 저장의 커밋 전후 재조회, 중복 방지, advisory lock 해제를 확인했다. [시험 코드](./TASK-072_v0.8-v11-postgres-restart-tests-20261218.py) | 운영 PostgreSQL 버전 재검증 및 실제 모듈 재기동은 미실시 |
| V-4 | ~~복구 경합~~ → **완료(DB 부분)**: PG 시험 D5·D6 | — |
| V-5 | ~~조건부 필수 V11 표현~~ → **완료**: 표현 검사 V1·V5 | — |
| V-6 | A안 코드 판정 합성 시험 **13/13 통과**. [시험 코드](./TASK-072_v0.8-a-plan-validation-tests-20261218.py) | 실제 모델 B1-A 평가 미실시. 필수→선택 오판정 0건 목표 |
| V-7 | ~~새 저장·복구 흐름 전이 원장과 합성 회귀~~ → 완료: `TASK-072_v0.8-save-restore-transition-ledger-20261218.md`, 합성 시험 31/31 통과(전이 35개 전부 실행, 저장 후 열림 유지와 최신·동일 범위 해소 근거 확인 포함) | 노드별 판정 정확성·실제 DB 동시성은 V-1·V-3·V-4 |
