# TASK-072 설계 문서 묶음 전체 검토 (R03)

- 작성일: 2026-12-18 / 작성: R03
- 검토 대상
  1. `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md` (본문, DB V10·V06.3 기준)
  2. `TASK-072_AI-judgment-scope-expansion-A-v0.8-draft-20261217.md` (A안)
  3. `TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md` (V11 저장·복구)
  4. `TASK-072_MA-prompt-draft-v0.2-20261217.md` (프롬프트)
  5. `TASK-072_DB-V11-reference-version-rules-review-20261217.md` (V11 검토·R01 회신)
- 검토 기준
  - R01 2026-12-17 02:14 R03 요청 ①관측·Reference 변환 ②전문 AI 오류 대응, 완료 기준 "설명하고 검증할 수 있는 수준"
  - R01 2026-12-17 회신(게시 상태 미저장, 최대 버전 = 활성본, 복구 = 신규 버전)
  - DB V11 `json-values.schema.json`, `schema.sql` (`origin/r01/db-reference-minimal-20261216` @ `d1bd072c`)
- 방법: 문서 간 대조와 V11 스키마 대조. 실행 검증은 하지 않았다.

## 요약

| 등급 | 건수 | 내용 |
|---|---|---|
| 높음 | 6 | 스키마와 맞지 않는 설계 2건, R01 결정과 충돌하는 v0.7 잔존 개념 1건, 검증 근거 부족 1건, R01 요청 미충족 2건 |
| 중간 | 6 | 필드명·형식 불일치, R01 결정과의 해석 차이, 누락된 운영 조건 |
| 낮음 | 4 | 문서 구성·버전 표기 |

R01에게 공유하기 전에 높음 6건은 고쳐야 한다. 특히 H6(전문 AI 대체 경로)은 R01 요청의 절반이며 아직 작업하지 않았다.

## 높음

### H1. 조건부 필수를 잘못된 위치에 기록하도록 설계함

- 위치: A안 3.2 "CONDITIONAL (조건을 `requires`로 함께 기록)", 부록 A·B
- 문제: V11에서 item의 `requires`는 **항목이 나타나는 조건**이다. 조건부 필수는 INPUT action의 `constraints` 안 `value_required` 제약의 `when` 필드로 표현해야 한다(`{kind: "value_required", value: true, when: [expectation…]}`). 지금 설계대로면 "오프라인 선택 시 필수"가 "오프라인 선택 시에만 항목이 존재"로 잘못 저장된다.
- 추가: `constraints`는 INPUT action에만 있다. MA-REQ 판정 대상은 INPUT action으로 한정해야 한다.
- 조치: A안 3.2 반영 위치를 "INPUT action의 `value_required`(조건부는 `when`)"로 수정. 프롬프트 v0.2의 `condition_ref`(문자열)를 코드가 `Reference_expectation` 구조로 변환하는 규칙 추가.

### H2. MA-CLS의 `item_kind`가 V11 구조와 맞지 않음

- 위치: A안 3.3, 프롬프트 v0.2 4절
- 문제: V11 item에는 종류 속성이 없다. INPUT·READ·CLICK·HOVER·PRESS는 **action 유형**이고, item 하나가 action 여러 개를 가질 수 있다. 출력이 item 하나에 유형 하나를 정하는 구조라서 그대로 병합할 수 없다.
- 조치: 출력을 `action_types[]`(허용값 5개)로 바꾸고, INPUT이 있을 때만 `value_type`을 둔다. `allowed_value_types`는 V11 enum 12개(`string`, `integer`, `number`, `boolean`, `file`, `object`와 각 배열형)로 확정해 프롬프트에 직접 넣는다.

### H3. v0.7 본문이 V10·V06.3 형식을 전제로 함

- 위치: v0.7 A5 "JSON root는 배열", 부록 B 서두 "reference는 단일 nullable V06.3 배열", 1칸 입력 "V06.3 Schema"
- 문제: V11 Reference는 `{version, pages}` 객체이고 `pages`가 배열이다. M05 병합 결과와 U1 검증 대상이 바뀐다. V11 `Reference_*` 정의가 V06.3과 내용까지 같은지는 이번에 대조하지 않았다.
- 조치: (1) V06.3 ↔ V11 `Reference_*` 차이 대조, (2) A5·B·1칸 문구를 V11 기준으로 개정, (3) M05 출력을 `{version: base_version+1, pages}`로 명시.

### H4. R01이 채택하지 않은 "활성 상태·게이트" 개념이 v0.7에 남아 있음

- 위치: v0.7 B3 "활성 상태"(active_revision_id, activation_generation, admission_status), B5 CHECKING 게이트, B6 활성화 확인, G1 `ReferenceChangeNotice.phase`(SAVED_INACTIVE, ACTIVATION_CHECKING 등), 983행 M08→R04/R05 인계의 admission status, MT-38·47·50의 GATE_OPEN 조건, 199행 "신규 work는 CHECKING/BLOCKED이면 진입 금지", 7칸 `activation` 필드
- 문제: R01은 게시 상태를 DB에 두지 않기로 했다. 그런데 V11 저장·복구 초안은 M07~M08만 대체했고, 위 항목들을 폐기한다고 명시하지 않았다. 특히 R05는 지금 계약상 admission 게이트로 신규 업무 진입을 막는데, 이 게이트가 없어지면 무엇으로 막는지 정해야 한다.
- 조치: V11 저장·복구 초안에 "폐기 목록"과 대체 규칙을 추가한다. 대체 규칙 제안: admission 게이트 폐기, R05는 "고정한 `platforms_version` = 현재 최대 버전"만 확인, 확인 중 구간 위험은 V11 초안 6절의 완화책으로 수용. `ReferenceChangeNotice`는 V11 초안 7.2 "최대 버전 변경 통지"로 대체.

### H5. 새 저장·복구 흐름에 전이 원장과 시험 연결이 없음

- 위치: V11 저장·복구 초안 5·8절
- 문제: v0.7은 모든 전이에 ID(MT-xx)와 시험 상태를 붙이고 G5 합성 회귀(V07-xx)로 검증했다. 새 초안은 흐름도만 있고 전이 ID·분기 조건 코드·시험 사례가 없다. R01 완료 기준("검증할 수 있는 수준")에 못 미친다. A안의 MT-09a·11a도 시험 사례가 없다.
- 조치: M07U~M08F 전이 원장(ID, 출발, 조건 코드, 도착)과 최소 시험 사례(정상 저장, 동시 저장 패배, 저장 불명→저장 확인, 저장 불명→미저장 재시도, 저장 후 실패→복구, 복구 중 경합, 양쪽 실패, 첫 버전 실패)를 추가한다.

### H6. R01 요청 ② 전문 AI 대체 경로 설계가 진행되지 않음

- 위치: v0.7 S01~S08, 부록 C. v0.8 문서에는 없음
- 문제: R01이 요구한 항목 중 v0.7에 계약·상태 그래프는 있으나 다음이 비어 있다.
  - 화면 관측 → 분석 → 추가 관측의 반복 절차와 반복 상한
  - 대체 업무 경로를 탐색·생성하는 방법(무엇을 근거로 후보 경로를 만들고 어떻게 고르는지)
  - 단계별로 쓰는 도구 목록(현재 5칸 표는 도구 범주만 있음)
  - 구체적 시간·비용 한도(C9는 산식과 가정 표만 있음)
  - R05와 주고받는 입출력의 V11 용어 반영(IncidentContext의 revision·activation_generation 등)
- 조치: R05 TASK-074 v1.0 오류 대응과 맞춰 S04~S07 상세화. R01이 R05와 협의하라고 했으므로 R05와 먼저 범위를 맞춘다.

## 중간

### M1. R01 요청 ①의 내용이 여러 부록에 흩어져 있음

- 관측 대상·방법(A2), 수집 정보(A4), 매핑·변환(A5), 비교(A6), AI 사용(A5·3칸·A안)이 나뉘어 있다. R01이 "어떤 정보를 어떻게 수집하고 Reference로 변환하는지"를 한 흐름으로 볼 수 없다.
- 조치: "관측 → 수집 → 변환 → 비교 → AI 판단 → 검증" 한 장 요약과 크몽 A5.1 사례를 처음부터 끝까지 이어 붙인 예시 1개.

### M2. 매일 00:00 실행 주기가 어느 문서에도 없음

- v0.7 서두는 "스케줄러 활성화 아님"이라고 적고 있다. 사용자 결정(매일 00:00 1회)이 반영되지 않았다.
- 조치: M01 진입 조건에 실행 주기, 이전 run이 끝나지 않았을 때 겹침 방지, 실패 시 당일 재시도 여부를 추가.

### M3. digest 필드명이 R04 기존 계약과 다름

- R04 pins는 `reference_digest`를 쓰고(v0.7 1056행), V11 초안은 `pages_digest`를 새로 정의했다. 계산 방식도 R04 기존 값과 같은지 확인하지 않았다.
- 조치: 계약에서는 R04 기존 이름 `reference_digest`를 유지하고 정의만 "`pages` JCS + SHA-256"으로 고정하거나, 이름 변경을 R04에 통보. R03이 정해 통보하면 된다.

### M4. U4 없이 저장하는 정책이 R01 결정과 어긋날 수 있음

- V11 초안 4절은 "R04·R05 dry-run 미제공 기간에는 U1~U3만으로 저장"을 R03 결정으로 적었다. R01은 "사용 가능 여부가 확인된 경우에만 저장"이라고 했다. U1~U3는 화면에서 대상을 찾을 수 있는지까지만 보며, R04 변환·R05 실행 가능성은 보지 않는다.
- 조치: 이 해석을 R01에게 명시적으로 알리고 동의를 받거나, U4 제공 전까지 "변경 항목에 R04 binding 영향이 있는 경우는 저장 보류"로 좁힌다.

### M5. 프롬프트 `condition_ref`와 V11 `Reference_expectation` 형식 불일치

- H1과 연결. 프롬프트는 문자열(`EXAMPLE-P01-F02=오프라인`)로 내지만 V11은 target·property·expected 구조다. 변환 규칙이 없으면 코드 검증에서 매번 실패한다.

### M6. IncidentContext·R05 계약 필드가 V11 용어로 바뀌지 않음

- v0.7 부록 C 4.1 `previous_revision`, `new_revision`, `hashes`, `activation_generation`과 R03-R05 계약 v0.1의 `old_reference`·`applied_reference`가 아직 revision·generation 기준이다. V11 초안 7.1에 변경 표는 있으나 원 문서 반영 전이다.

## 낮음

| ID | 내용 | 조치 |
|---|---|---|
| L1 | v0.8 변경분이 문서 2개(A안, V11 저장·복구)로 나뉘어 있고 둘 다 "v0.8 초안" | R01 공유 전 v0.8 통합본 1개로 합치거나, 두 문서의 관계를 표시한 목차 추가 |
| L2 | 프롬프트 v0.1은 v0.2로 대체됐지만 표시 없음 | v0.1 머리에 "v0.2로 대체" 표시 |
| L3 | V11 초안 5.1 INSERT가 `name`·`is_supported`를 기준 행에서 복사(R01 확인 대기) | R01 회신 후 확정 |
| L4 | v0.7 B3 "동일 hash면 신규 revision 미생성", "ABA 방지 generation" 규칙이 V11에서 어떻게 유지되는지 미기재 | V11 초안에 "NO_CHANGE면 저장 안 함, 복구는 새 version이라 ABA 없음" 한 줄 추가 |

## 문서 간 일치 확인 결과 (문제없음)

- AI 권한 원칙(제안만, 검증·병합·저장은 코드): v0.7, A안, 프롬프트 v0.2 모두 일치
- 형식 오류 재생성 1회, 근거 부족 재추론 0회: v0.7 179행, A안 5절, 프롬프트 5절 일치
- AI 호출 상한(플랫폼당 run별 20회, FIELD_ADDED 10개 초과 시 중단): A안과 프롬프트 v0.2 일치
- 배열 위치로만 순서 표현: A안 3.3과 V11 `Reference_item`(additionalProperties=false) 일치
- 동시 저장 방어: V11 초안 5.1의 advisory lock과 V11 유일 인덱스 `platforms_reference_generation_unique` 일치
- 버전 보존·삭제 금지: V11 트리거와 V11 초안 일치

## 권장 처리 순서

1. H1·H2·M5 — A안·프롬프트 수정(스키마 오류라 작고 확실함)
2. H4·L4 — V11 저장·복구 초안에 폐기 목록과 대체 규칙 추가
3. H5 — 전이 원장·시험 사례 추가
4. H3·M3·M6 — V11 용어·형식으로 v0.7 개정(통합본 작성과 함께, L1)
5. M1·M2 — 요청 ① 한 장 요약, 실행 주기 반영
6. M4 — R01에게 U4 해석 공유
7. H6 — R05와 범위 맞춘 뒤 전문 AI 대체 경로 설계
