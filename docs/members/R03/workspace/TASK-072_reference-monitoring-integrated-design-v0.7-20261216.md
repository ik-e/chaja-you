# R03 TASK-072 — Reference 모니터링·업데이트 및 전문 예외 대응 통합 설계서 v0.7 (R04·R05 연계 반영)

> **2026-12-18: 이 문서는 [v0.8 통합 설계서](TASK-072_reference-monitoring-integrated-design-v0.8-20261218.md)로 대체됐다.** generation·활성 포인터·admission·롤백 포인터 등 V10 시점 개념은 v0.8 11칸에서 폐기했다. 바뀌지 않은 상세 기준만 v0.8 10칸 표에 따라 참조한다.

- 작성일: 2026-12-16 / STEP 7 연계 반영본 v0.7 (STEP 5 v0.5 + STEP 6 검증 + STEP 7 협의 초안)
- 기준: PR #118 병합 main `1b005ecb2343e65d0f64034155291c1a52578d5c`, DB V10 / Reference V06.3. R04 main 파일 blob `97f96f1491186d46424a1bf5e2e57da7faf6e611`; R05 branch `e3780ed443d88d77402c17ad5548d70d49694cc2`; R01 branch `8c70dd8487d490173ee75a8527538c9d48a8132f`. 재조회 결과 모두 STEP7 기준과 동일.
- 근거: 팀 회의 요약 및 이후 사용자 확정 정책, STEP 1~4 검토 산출물, TASK-072/074, 강사 STEP3 단일 에이전트 상태 전이 그래프 9칸 및 STEP4 협업·가드레일 가이드.
- 본 문서는 R03 내부 통합 설계안이다. 기존 PR의 N01~N07, 기존 후보 생성 및 사람 승인 대기 중심 설계와 충돌하는 부분은 본 통합안에서 대체한다. 그러나 공식 TASK·GitHub 원본·DB·팀 계약은 변경하지 않는다. 운영 반영 승인/실행/배포·스케줄러 활성화 아님.
- 재검증: 이번 개정은 STEP6에서 발견한 복합 분기 문제와 R04·R05 계약을 통합한 R03 제안이다. 이전 77개 fixture 결과는 v0.5에만 해당한다. 새 버전은 구조 검사와 별도 합성 정책 시험을 수행하며 실제 운영 통합은 NOT_RUN.

## 개정 요약 및 적용 우선순위

| ID | 출처 | v0.7의 반영 |
|---|---|---|
| A01 | R04 §9.3·§12 D-07 | 채택된 Reference만 P2로 조회, 기존 pins 그대로 유지, digest 변경 시 STALE·재검증; 후보 미소비 |
| A02 | R04 PlanItem 및 R05 Q04 | ABSENT는 공란/삭제가 아님; UNBOUND/HOLD/CONSTRAINT_UNKNOWN 차단, 전체 폼 저장에 기존 값 보존 근거 필요 |
| A03 | R05 Q03, V19/20, TASK-074 v1.0 §7.4 | 변경 유형·영향 페이지/항목/동작·근거 및 미확인 전달. 기본 STALE로 두고, R05가 새 경로의 동일성과 기존 승인·권한의 유효성을 확인한 경우에만 기존 승인 유지 |
| A04 | R05 E07/E08, STEP6 G01/G06 | 전송 전 차단과 전송 여부/효과 불명 분리; 기존 실행 상태 확인 및 기존 결과 반환; 새 write 금지 |
| A05 | R05 E09/E10 | 부분 효과·미시도·접수/승인/공개 구별; 외부 효과와 내부 applied/기록 업데이트 분리 |
| A06 | R05 §3/6.2, STEP6 G02/G04/G05 | 업무별 규격/효과 근거, authoritative revision/hash/generation 및 OPEN gate 확인, 공통 장애와 양 버전 FAIL 구분 |
| A07 | R04 §12 피드백 및 R05 실패 정보 | 미확인 binding·서비스 실패를 증거 기반의 R03 재관측 요청으로 접수. NO_CHANGE라도 health/incident 상태 별도 판정 |
| A08 | STEP6 G03/G07/G08, R04 D-02·R05 Q05 | 진단 전용 재개 보호, durable 상태 확인, 일부 관측 보존, 합의 전 자동 재시도 0 |
| A09 | R04 TASK-073 v0.3 §12 Q-R03-1~5 | 업무 범위 구분, Reference digest 계산, 미리보기 조회, 변경 항목 매핑, 크몽 카테고리 관측 기준을 G1에 반영 |
| A10 | R04·R05 통합 검토 | 로컬 인증 경계와 운영자 예외 정책을 명시하고, 동일 digest로 롤백한 경우의 generation 재검증 기준을 G1에 제안 |
 
공유 계약 명칭, 운영 승인, 실제 DB 구조 및 R04·R05의 의사결정 권한은 기존대로 미확정이다. 아래 개정된 전이 및 가드는 과거 STEP5 v0.5와 충돌하면 본 문서에서 우선 적용한다. 이전 원본·STEP6 시험 보고서·STEP7 협의 초안은 보존한다.

## 1칸. 목적과 범위

### 목표 및 구조 선택

개별 음악 레슨 강사의 반복 등록·수정·삭제·조회 업무를 지원하는 서비스에서 대상 7개 플랫폼의 규격을 관찰하고, 기존 Reference와 비교하여 변경이 발생했을 때 검증된 갱신과 복구를 가능하게 한다. 정상 코드 경로가 불가할 때만 전문 AI를 제한적으로 활용하여 승인된 고객 업무를 임시로 유지하는 것이 목표다.

| 구조 후보 | 정합성/비용/권한 | 판단 |
|---|---|---|
| 기존 6개 독립 AI | 인계·LLM 호출 비용·결정 편차 증가 | 제외 |
| 단일 AI가 모든 업무를 제어 | 저장·분기·복구가 비결정적, 쓰기 권한 경계 복잡 | 제외 |
| 전 과정 코드 | 재현성·낮은 비용, 미지 의미 대응 한계 가능 | B0 비교 기준 |
| 코드 워크플로 + 조건부 일반 LLM + 전문 AI | 고정 작업 재현성, 제한적 유연성, 명시적 제어 | 선택한 R03 내부 제안 B1; 실제 효과 평가 후 확인 |

### 책임과 경계

- 코드 제어기: 일정 또는 승인 요청, 플랫폼별 scope, 라우팅, 카운터, 검증, 오류, 상태와 종료.
- 7개 어댑터: 허용된 읽기 관측과 근거 수집; Reference 구조 변경 권한 없음.
- 일반 LLM: 기존 코드 규칙으로 의미 매핑이 불명확할 때 구조화된 분석 제안만 반환. 자체 Tool 실행·DB 저장·최종 판정권 없음.
- 코드 변환·diff·병합·검증: 비교 가능 범위와 근거가 확인된 변경만 후보 구성. 별도 후보 생성 및 보고 AI는 제거.
- R01 계약 기반 trusted writer: 현재 Reference 조회, snapshot 저장, 활성화, rollback, 결과 조회 및 로그/알림. DB V10 구조/운영 승인 미확정.
- 전문 AI: 두 revision 모두 동일 영향 범위에서 불가 확인 시, 제한된 관찰 및 대체 업무 경로 계획. R05의 승인·실행·정확한 대상·결과 검증을 우회하지 않으며, R03 정상 Reference나 DB 구조를 변경하지 않음.
- R04: 현재 승인된 레슨/변환안과 binding 호환성. R05: 대행 실행 및 결과 확인. 운영자: 장애 인계·정책·근본 수정.

### 기본 입출력 및 확정 흐름

입력: 승인된 run/platform/scope, active revision/hash/generation(계약 참조), 어댑터, 관측 근거, V06.3 Schema, 권한·예산 정책.
출력: 변환 projection, diff·coverage, 검증된 update draft, 저장/활성/복구 결과, 오류·근거, 전문 AI 인계 여부.
- NO_CHANGE → Reference DB write 없이 종료. 단, R05 실패 피드백·열린 incident·health 불명 등은 M09에서 서비스 상태 별도 확인·보고(새 버전 생성 없음).
- CHANGED 및 VALID → 신규 revision DB 저장 → 활성화 및 사용 확인.
- 저장 실패 → 기존본 유지 및 관리자 알림.
- 신규본 전환/사용 실패 → 이전본 복구 및 사용 확인.
- 양쪽 FAIL 동일 범위 근거 확인 → 전문 AI 인계 및 긴급 알림.
- UNKNOWN/PARTIAL, 단순 접속 실패 → 기록·보류·실제 상태 확인. FAIL로 임의 승격 금지.
- 실제 외부 CRUD/DB 쓰기·배포·배치 활성화는 별도 권한. 하루 1회는 운영 목표안. 플랫폼별 독립 처리를 제안하고 배치 상태는 플랫폼별 결과로 집계.

## 2칸. 상태·노드·전이 및 전체 아키텍처

### 개념 그래프 (상위 8단계 + 예외 8단계)

상위 M01~M08은 정상 코드 워크플로의 업무 단계. 저장/전환을 별도 서브 노드로 상세화하고 일반 LLM MA, incident 발급 MI, 결과 기록 MR을 분리한다. 전문 AI는 S01~S08 별도 incident/work 단위 그래프이며 M 종료 후 독립 추적한다. 그림은 상위 요약이며 8칸의 전이 원장의 정확한 간선과 별도임.

```mermaid
flowchart TD
 M01[기준 조회] --> M02[관측]
 M02 --> M03[추출 및 변환]
 M03 --> M04[키 값 비교]
 M03 -. 의미 분석 필요 .-> MA[LLM 제안]
 MA --> M04
 M04 -->|변경 없음| M09[서비스 상태 별도 확인]
 M09 --> MR[결과 및 종료]
 M09 -->|기존 두 버전 증거 재확인| M08F[양 버전 건강 평가]
 M08F -->|둘 다 실제 FAIL| MI
 M08F --> MR
 M04 -->|보류| MR
 M04 -->|변경 있음| M05[업데이트본 구성]
 M05 --> M06[검증]
 M06 -->|통과 및 계약 유효| M07[신규 revision 저장]
 M06 -->|실패 또는 보류| MR
 M07 --> M08[활성화 및 사용 확인과 복구]
 M08 -->|성공, 이전본 유지 또는 불명확| MR
 M08 -->|두 버전 FAIL 확인| MI[Incident 등록과 긴급 알림]
 MI --> MR
 MI -. durable handoff .-> S01[장애 인수]
 S01 --> S02[진단 허용 및 제한]
 S02 --> S03[업무 인수]
 S03 --> S04[계획 제안]
 S04 --> S05[계획 검증]
 S05 -->|승인 및 안전 확인| S06[R05 실행 인계]
 S06 --> S07[효과 검증]
 S07 --> S08[임시 결과 및 인계]
 S05 -->|보류 또는 실패| S08
```

상위 M07 오류 및 불명확 경로, M08 단계별 재조회·CAS, 각 노드 실패·재시도 전이는 8칸 세부 원장을 따른다. 긴급 알림은 incident 확인 시 코드에서 즉시 시작하며, 전문 AI의 결과까지 대기하지 않는다. 동일 incident/goal 중복 등록 방지.

### 실제 세부 노드 정의 (구현 이름 제안)

| 노드 | 업무 | 필수 입력 | 작성/출력 |
|---|---|---|---|
| M01 | 기준 조회 | platform/scope, 승인 요청 | base snapshot/revision/hash/generation, scope manifest 또는 실패 |
| M02 | read-only 관측 | base, adapter/role/허용 URL | Observation/evidence/coverage |
| M03 | 코드 추출·변환 | 관찰 근거 | observed projection/평가; 의미 필요 시 MA |
| MA | 조건부 LLM 의미 분석 | 근거 및 가능한 대응 | 검증된 제안 또는 HOLD |
| M04 | 결정적 diff | base/projection/coverage | 비교 상태, 변경 목록 |
| M05 | 코드 병합 | 변경 목록, base | 완전한 draft/hash |
| M09 | 변경 없음 시 별도 건강·장애 확인 | 기준·피드백·기존 health/incident refs | NO_CHANGE + 별도 service health/보고; 기존 두 버전 평가가 필요한 경우 M08F |
| M06 | 전체 검증 | draft/evidence/호환성/기준 | VALID/INVALID/NEEDS_REVIEW 및 승인 확인 |
| M07A | 저장 사전 확인 | 검증된 draft, expected revision/generation | PREPARED/STALE_BASE/HOLD |
| M07B | 신규 revision 저장 | attempt_id, hash, 승인된 계약 | SAVED/SAVE_FAILED/SAVE_UNKNOWN |
| M07C | 저장 상태 조회 | 동일 attempt_id | 확정 저장·실패·불명확 |
| M08A | 비활성 신규본 사전 검사 | saved revision, 검증 결과 | READY/실패/불명확 |
| M08B | 활성화 CAS | expected active/gen, proposed revision | 전환 결과, CHECKING gate |
| M08C | active/backend 사용 확인 | authoritative active/gen, 소비자 상태 | NEW_ACTIVE 또는 확인/복구 필요 |
| M08D | rollback 처리 | 실패 근거, authoritative state | 이전본 복구/실패/불명확 또는 충돌 |
| M08E | 이전본 사용 확인 | previous revision/gen | ROLLED_BACK 또는 이전본 사용 불가/UNKNOWN |
| M08F | 두 버전 건강 상태 확인 | 같은 scope의 old/new 상태, 실패 근거 | 이전본 정상 유지 또는 양쪽 FAIL/UNKNOWN |
| MI | incident 등록·긴급 알림·내구성 있는 인계 | 양쪽 FAIL 근거 | incident_id, 전달 상태 |
| MR | 결과 기록·알림 | 모든 업무의 종료 판정 | run 결과 및 미해결 항목 |
| S01 | incident 인수 | 안전 참조/양쪽 FAIL/범위 | 중복·최신성 검증 |
| S02 | 진단 정책 확인 | incident, alert ref, budget/deadline | 진단 허용/중지·인계 |
| S03 | 업무 인수 | incident+R05 work 승인/실행 상태 | 계획 입력 또는 진단 전용/보류 |
| S04 | 제한된 화면 관찰·계획 | 허용 세션/도구, 근거 및 목표 | plan proposal 또는 불명확 |
| S05 | 계획 검증 | 계획, scope, 사용자 승인, R05 계약, 예산 | 실행 허용 또는 진단 전용/보류 |
| S06 | R05 실행 인계 | 검증된 계획, claim, 실행 직전 권한 | 실행 결과/효과 불명확/차단 |
| S07 | R05 실제 효과 확인 | 새 결과 또는 기존 claim/work 참조·외부 대상·근거 | VERIFIED_SUCCESS/FAILED_NO_EFFECT/UNKNOWN_EFFECT/PARTIAL_EFFECT 및 확인된 범위; write 없음 |
| S08 | 업무 및 incident 인계/종료 | 결과/비용/알림 | 임시 처리 또는 관리자 인계; 정상 복구는 별도 확인 |

## 3칸. LLM 및 프롬프트 정책

모델 선정 전이며 실제 LLM 호출은 미실행이다. B0 코드-only와 B1 제한 AI를 동일 fixture에서 비교한 후 정확성, 근거 미확인율, 오삭제·오실행, 호출 비용/지연을 판단한다. 정형 처리 경로 LLM 호출 0회 목표.

| 모듈 | 입력 | 출력 Schema 논리 필드 | 통제 |
|---|---|---|---|
| MA 의미 분석 | 관련 base 부분, 관찰 projection, 대상 후보, scope, evidence IDs, change type allowlist | mapping_status(enum MATCHED/AMBIGUOUS/NO_MATCH/INSUFFICIENT_EVIDENCE), target_ref(optional string), before/observed/proposed(schema-limited JSON), evidence_ids(array), uncertainty_reason(string/null), concise_rationale(string) | strict JSON Schema; 코드가 유일 대응·값 및 근거 확인. 불충분이면 보류. Tool/URL/실행 지시 생성 금지. |
| S04 전문 AI | incident/work/policy 안전 참조, 승인 목표·허용 값, 화면 근거 및 도구 범위 | incident_id, work_id(null 진단 전용), plan_revision, goal_ref, ordered_action_proposals(array of tool_id/target_ref/value_ref/effect_risk/expected_outcome), screen_evidence_refs, uncertainty, required_human_steps, estimated_upper_cost, estimated_time, conclusion | 브로커가 실질 승인 변경·소유·정확 대상·도메인·예산·금지 Tool 검사; 실행 허용 판단 AI에 위임하지 않음. |

프롬프트 정책: 목표·제약은 신뢰하는 정책 블록으로 제공하고 페이지/DOM/업로드/도구 응답은 비신뢰 데이터로 격리. 근거 없는 값, 불명확한 target 또는 신규 URL, SQL/임의 명령, 권한 확대, 미관찰 값의 null/false/0 치환 금지. 출력 스키마 불합격은 폐기, 일시 형식 오류만 제한 재생성, 의미 근거 부족은 HOLD 또는 새 승인된 관찰로 연결; 무근거 재추론 금지. 모델/프롬프트 버전 추적. 실제 직렬화 Schema는 구현에서 검증해야 하며 위 표는 wire 계약 확정 아님.

## 4칸. ReAct/판단 요약 및 추적 기록

| 개념 | 매핑 | 증거 기록 |
|---|---|---|
| collect_context/observe | M01/M02, S01~S04 | 입력 참조, page/element coverage, 관찰 근거 |
| reason | MA 및 S04 | 대응 후보와 판단의 짧은 근거, uncertainty, evidence IDs |
| action | 코드 어댑터·저장 호출 M07B/M08B/M08D, S06 | Tool ID/입력 안전 참조/승인 및 결과, 호출 시간 |
| verify/check | M04/M06/M08C/M08E, S05/S07 | diff 및 실제 검증·효과, 분기 조건 및 실패 사유 |
| end/handoff | MI/MR/S08 | run/incident/work 결과, 인계/알림 상태 |

모든 노드는 correlation_id, run_id, node_id, transition_id, attempt/call/request ID, policy version, evidence_refs, retry/reasoning counters, sanitized error, start/end timestamp를 기록한다. 모델 내부 추론 원문, 비밀정보 및 세션 원문을 저장/노출하지 않는다.

합성 예: 제목 제약 30→40 관찰 M02 → M03 typed value + evidence → M04 CHANGED → M05 patch → M06 VALID → M07B SAVED → M08B pointer CHECKING → M08C health PASS → MR NEW_ACTIVE. 이는 추적 양식 예시이지 실제 외부 변경 관측이 아니다.

## 5칸. Tool 선택·권한·재시도 정책

| 도구(논리 ID) | 코드/주체 | 사용 조건/금지 |
|---|---|---|
| reference.read | R03 조회 코드 | active snapshot 및 generation, 권한 확인 |
| browser.open_allowlisted / read_dom / inspect_element / screenshot_redacted | 어댑터·제한 specialist 브로커 | 허용 origin·redirect·scope·승인 계정; 읽기 여부 검증, 인증 우회 금지 |
| llm.analyze_mapping | MA | 근거 충분하지만 규칙 의미 대응 미정; Tool 자동 실행 없음 |
| diff.compare / draft.merge / validator.validate | M04~M06 코드 | Schema·coverage·근거·참조·권한·호환성·freshness |
| reference.stage / attempt.lookup | R01 trusted writer/조회 계약 | 동일 attempt_id, immutable snapshot, 저장 확인 |
| reference.activate / reference.rollback / health.read | R01 계약 코드 | CAS(expected revision/gen), 전환/복구 결과 확인, AI 직접 권한 없음 |
| incident.create_or_lookup / alert.send / report.build | 제어 코드 | 중복 control, 전달 상태 기록, 긴급 알림 즉시 |
| browser.navigate / safe_hover / scroll | S04 브로커 | 확인된 읽기 경로에 제한 |
| browser.prefill / select / upload / submit / confirm / delete | 전문 AI 제안, R05 브로커만 실행 | 사용자 승인·정확 대상·소유권·claim·예산·권한 확인; 자동저장 등 잠재 효과, 승인 없는 외부 실행 금지 |
| execution.verify_outcome | R05 | 정확 대상 실제 효과 확인, toast만으로 성공 판정 금지 |
| db.write 직접 호출 / 임의 shell·JS·SQL·HTTP / schema 변경 / deploy | LLM 금지 | allowlist에서 제공하지 않음 |

재시도/재추론/조회 reconciliation은 별도 counter로 관리한다. **아래 수치는 과거/합성 설계 시험 상한이며 운영값이 아니다.** R04 D-02, R05 Q05를 반영하여 합의 전 자동 재시도·재생성·재추론·쓰기 재발행은 0회. 최초 승인된 조회 및 기존 시도에 대한 별도 허용 read-only 확인은 재쓰기와 구분한다. 안전한 확인 권한/시간/예산을 확보하지 못하면 UNKNOWN을 기록하여 인계하며 중단을 우회하지 않는다.

| 반복 | 논리 시험 상한 | 한도 초과/처리 |
|---|---|---|
| M02 일시적 read timeout | 재시도 1회 (총 2회), 원 PR 제안 | PARTIAL/UNKNOWN/보고. 접근 거부·CAPTCHA 재시도/우회 금지 |
| MA 형식 오류 | 재생성 1회 (총 2회), 원 PR 제안 | NEEDS_REVIEW, 근거 없는 의미 반복 0회 |
| M07C/M08C 상태 조회 | 추가 조회 1회/단계, 임시 시험 제안 | SAVE/ACTIVATION_UNKNOWN, 관리자 보고; 결과 불명확한 쓰기 재발행 0회 |
| M08D rollback 결과 불명확 | 동일 attempt 상태 추가 조회 1회 제안 | RECOVERY_UNKNOWN, 업무 gate 차단. rollback 재발행 금지 |
| S04 허용된 읽기 또는 형식 오류 | 각각 1회 임시 제안, 최대 시간·행동·예산 한도 우선 | S08 인계; 미확인 효과 재실행 0회 |
| S06 외부 write | 동일 goal 자동 재시도 0회 | UNKNOWN_EFFECT→S07 확인→S08; 명시적 새 승인 판단은 R05 독립 절차 |

재시도 상한 외 노드 간 순환 금지. deadline, 비용 예산, 중단 flag를 전·후 검사한다. timeout/동시성·lock TTL·알림 재전송 및 지급 정책은 R01/R05와 확정할 항목. 안전하게 실행할 수 없으면 HOLD/OPERATOR_REQUIRED. CHECKING에서 무한 대기하지 않으며 논리 종료와 아직 불명확한 durable 상태를 분리한다.

## 6칸. Memory·Checkpoint·중단 복구

| 유형 | 내용 | 보존·저장 경계 |
|---|---|---|
| short-term | 현재 run/incident/work, scoped observation, diff, 계획, 카운터 | 실행 State; 종료 시 불필요 원문 폐기 |
| durable business data | immutable Reference snapshot, active rev/hash/generation, 저장/전환 attempt, evidence refs, validation | R01 trusted storage/operations 계약; actual DB V10에 구조 미정 |
| durable execution state | incident, work claim, 외부 요청/효과 상태 및 정확 대상, 비용 예약/정산 | R01/R05 계약, 중복 실행 안전성의 정본 |
| evidence history | 마스킹 근거 artifact/hash, 대상/권한/scope/관측 시점/도구 버전 | 보존·접근권한·폐기 기간 미정; 비밀 원문 금지 |
| checkpoint | 노드 완료시점(읽기), 위험한 명령 전/후 및 UNKNOWN 상태의 안전 참조, transition/counter/log | run_id/incident_id/work_id와 correlation 연결; 저장 위치·재개 API 미정 |

본 설계에 별도 LLM 장기 기억/벡터 DB는 요구하지 않는다. Reference 및 evidence의 버전 연결이 과거 비교 기준이며, 과거 분석 결과가 새 관측 사실을 대체하지 않는다.

재개 정책: checkpoint 영속 계약이 없으면 읽기 전용 단계만 새 run 시작을 검토하고 기존 증거와 기준을 확인. 저장·활성·rollback·외부 효과 발생 가능 단계 중 프로세스 종료 시 durable attempt/claim 조회 및 authoritative state 판정부터 수행(LOCAL checkpoint 단독 진실 아님). 기존 승인·기준 revision/gen·정책·정상 복구·비용·시간을 재검증하고 실제 결과 불명확하면 운영자 인계. DB나 알림이 불명확하면 성공 단정 금지. 신규 work가 CHECKING/BLOCKED인 때는 예외 승인 없이는 진입 금지. 외부 업무가 이미 실행됐을 수 있으면 정상 복구 후에도 재쓰기 금지.

## 7칸. State 필드 정의 및 Writer

State는 DB schema나 API payload가 아니라 협의 전 논리 실행 모델. 모니터링과 전문 AI는 서로 독립 State로 두고 incident/업무 메시지를 참조로 연결한다. 아래 묶음은 TypedDict에 동일한 이름·타입으로 정의하고 세부 payload Schema는 STEP 2~4 및 부록의 명세와 연결한다. 단일 writer 원칙: 각 묶음에 기록 권한이 있는 코드가 하나이며, 외부 입력은 검증된 반환값을 소유 모듈이 반영. 모델은 직접 공유 State/DB를 쓰지 않는다.

| 필드 | 타입 | 단일 writer | 주요 reader |
|---|---|---|---|
| correlation_id | str | orchestrator | 전체 |
| run_id | str | orchestrator | M 전체 |
| platform_id | str | orchestrator | 전체 |
| scope | dict | M01 코드 | M02~M06 |
| base | dict | M01 코드 | M02~M08 |
| observation | dict | M02 어댑터 집계 코드 | M03~M06 |
| projection | dict | M03 변환 코드(MA 제안 소비 포함) | M04~M06 |
| diff | dict | M04 코드 | M05~MR |
| draft | dict | M05 코드 | M06~M07 |
| validation | dict | M06 코드 | M07~MR |
| persistence | dict | 저장 제어 코드(M07A~C) | M08/MR |
| activation | dict | 활성화 제어 코드(M08A~F) | M09/MI/MR |
| health_review | dict | M09 확인 코드 | M08F/MR |
| incident | dict | incident 제어 코드 MI | MR/S01 |
| current_node | str | orchestrator | 전체 |
| counters | dict | orchestrator | 전체 |
| errors | list[dict] | orchestrator(이벤트 취합) | 전체 |
| final_result | dict | MR 코드 | 호출자 |
| incident_id | str | S01 제어 코드 | S 전체 |
| incident_context | dict | S01 제어 코드 | S02~S08 |
| policy | dict | S02 제어 코드 | S03~S08 |
| work_context | dict | S03 인계 코드 | S04~S08 |
| execution_mode | str | S03 제어 코드(durable 승인 컨텍스트 검증 후) | S04~S08 |
| plan | dict | S04 계획 제어 코드 | S05/S06 |
| plan_check | dict | S05 검증 코드 | S06 |
| execution | dict | R05 실행 인계 코드 S06 | S07/S08 |
| effect | dict | R05 결과 검증 S07 | S08 |
| budget | dict | trusted budget 제어 코드 | S02~S08 |
| final_outcome | dict | S08 종료 코드 | 운영자·R03/R05 |

```python
from typing import TypedDict
class MonitorState(TypedDict, total=False):
    correlation_id: str
    run_id: str
    platform_id: str
    scope: dict
    base: dict
    observation: dict
    projection: dict
    diff: dict
    draft: dict
    validation: dict
    persistence: dict
    activation: dict
    health_review: dict
    incident: dict
    current_node: str
    counters: dict
    errors: list[dict]
    final_result: dict

class SpecialistState(TypedDict, total=False):
    correlation_id: str
    platform_id: str
    incident_id: str
    incident_context: dict
    policy: dict
    work_context: dict
    execution_mode: str
    plan: dict
    plan_check: dict
    execution: dict
    effect: dict
    budget: dict
    current_node: str
    counters: dict
    errors: list[dict]
    final_outcome: dict
```

단계별 필수 값: M01 진입 correlation/run/platform + 승인 요청; M02 base/scope; M03 observation; M04 projection/base; M05 CHANGED diff; M06 draft/evidence; M07 VALID와 계약/freshness; M08 saved attempt/snapshot 또는 M09의 검증된 기존 pair refs; M09 diff/base 및 health input refs; MI 양쪽 FAIL 근거; S01 incident_context; S03 policy; S04 work_context 또는 명시적 진단 전용; S05 plan; S06 plan_check/유효 work/claim 계약; S07 execution 또는 기존 durable work/claim 참조(읽기 전용); S08 마지막 결과. 누락 입력은 실패 전이 및 보고. total=False는 실행 중 단계별 미생성 필드를 표현하며 필수 조건을 면제하지 않음.

주요 하위 필드(기존 축약 예시; v0.7 추가 필수 조건과 상세 필드는 부록 G3을 우선 적용): base={revision_id,hash,generation,payload_ref}; scope={requested,required,role,context,manifest}; observation={run_id,completed_scope,coverage,page_observations,evidence_refs}; projection={observed_reference,field_assessments,evidence_refs,comparable}; diff={compare_status,changes,evidence_refs}; draft={payload_ref,proposed_hash,base_revision}; validation={schema,semantic,evidence,safety,compatibility,freshness,decision}; persistence={attempt_id,proposed_revision,expected_generation,save_status,hash}; activation={active_revision,generation,admission_status,old_health,new_health,activation_status,rollback_status}; incident={incident_id,affected_scope_key,old/new refs,evidence_refs,alert_ref,dispatch_status}; counters={read_retry,format_retry,status_recheck,action_count,deadline}; work_context={work_id,request_ref,goal_index,account_ref,target_ref,approval_ref,approved_goal,expires_at,lesson_snapshot_ref/hash,conversion_plan_ref/hash,prior_execution_status,claim_ref,auth_check_status}; plan_check={decision,approval_valid,target_exact,policy_valid,budget_ok}; execution={claim_ref,work_id,result_refs,dispatch_status}; effect={work_outcome,external_target_ref,evidence_refs,unresolved_items}; budget={incident_limit,work_limit,daily_limit,spent,reserved,estimated_upper_cost,deadline,stop_flag}. 세부 wire/DB 매핑은 담당자 계약 전 미확정.

## 8칸. 구현 노드별 전이 원장 및 시험 연결

각 행은 한 간선에 대응한다. 전이 ID는 STEP 6 시험 ID로도 사용한다. condition은 원자적인 분기 코드이며 실제 분기 판단은 앞 절의 의미/권한/근거 검증 조건을 충족해야 한다. 분기 우선순위는 효과 발생 가능 여부 확인 → 권한 및 상태·근거 → 안전 정지/보류/확인 → 정상 결과 판정이다. 전송 가능성이 있는 경우 중단/예산/권한 오류라도 먼저 durable 상태를 보존하고 허용된 read-only 확인 또는 운영자 인계를 수행한다. 어느 조건도 충족하지 않으면 일반 실패 출구(MR 또는 S08)로 향하되 쓰기/외부 효과 가능성이 있으면 먼저 authoritative 상태를 reconciliation하고 불명확 상태로 기록한다. 비정상 종료/exception wrapper는 공통 제어기 책임이며 실제 코드 구현과 STEP 6에 별도로 시험한다. 표의 NOT_RUN은 통합 전이 시험 실제 실행 전이라는 뜻이다.

### 정상 모니터링·저장·복구

| 전이/시험 ID | 출발 | 분기 조건 코드 | 도착 | 시험 상태 |
|---|---|---|---|---|
| MT-01 | M01 | BASE_READY | M02 | NOT_RUN |
| MT-02 | M01 | BASE_MISSING_OR_INVALID | MR | NOT_RUN |
| MT-03 | M01 | READ_FAILED_OR_UNAUTHORIZED | MR | NOT_RUN |
| MT-04 | M02 | OBSERVATION_WITH_USABLE_EVIDENCE | M03 | NOT_RUN |
| MT-05 | M02 | TRANSIENT_READ_AND_RETRY_ALLOWED | M02 | NOT_RUN |
| MT-06 | M02 | NO_USABLE_EVIDENCE_OR_ACCESS_DENIED | MR | NOT_RUN |
| MT-07 | M02 | RETRY_EXHAUSTED | MR | NOT_RUN |
| MT-08 | M03 | PROJECTION_READY | M04 | NOT_RUN |
| MT-09 | M03 | MEANING_UNCERTAIN_EVIDENCE_SUFFICIENT | MA | NOT_RUN |
| MT-10 | M03 | INSUFFICIENT_OR_UNMAPPABLE | MR | NOT_RUN |
| MT-11 | MA | PROPOSAL_CODE_VERIFIED | M04 | NOT_RUN |
| MT-12 | MA | FORMAT_ERROR_RETRY_ALLOWED | MA | NOT_RUN |
| MT-13 | MA | UNVERIFIED_OR_LIMIT | MR | NOT_RUN |
| MT-14 | M04 | NO_CHANGE | M09 | NOT_RUN |
| MT-15 | M04 | CHANGED | M05 | NOT_RUN |
| MT-16 | M04 | UNKNOWN_OR_PARTIAL | MR | NOT_RUN |
| MT-17 | M05 | DRAFT_READY | M06 | NOT_RUN |
| MT-18 | M05 | MERGE_FAILED_OR_UNSAFE | MR | NOT_RUN |
| MT-19 | M06 | VALID_AND_CONTRACT_READY | M07A | NOT_RUN |
| MT-20 | M06 | INVALID_OR_NEEDS_REVIEW | MR | NOT_RUN |
| MT-21 | M06 | STALE_BASE_OR_CONTRACT_UNREADY | MR | NOT_RUN |
| MT-22 | M07A | FRESH_AND_POLICY_READY | M07B | NOT_RUN |
| MT-23 | M07A | STALE_OR_DENIED | MR | NOT_RUN |
| MT-24 | M07B | SAVED | M08A | NOT_RUN |
| MT-25 | M07B | SAVE_FAILED_CONFIRMED | M08F | NOT_RUN |
| MT-26 | M07B | SAVE_UNKNOWN | M07C | NOT_RUN |
| MT-27 | M07C | COMMITTED_SNAPSHOT_CONFIRMED | M08A | NOT_RUN |
| MT-28 | M07C | NOT_COMMITTED_CONFIRMED | M08F | NOT_RUN |
| MT-29 | M07C | STILL_UNKNOWN_RECHECK_ALLOWED | M07C | NOT_RUN |
| MT-30 | M07C | UNKNOWN_LIMIT_OR_CONFLICT | MR | NOT_RUN |
| MT-31 | M08A | PREFLIGHT_PASS | M08B | NOT_RUN |
| MT-32 | M08A | PREFLIGHT_FAIL | M08F | NOT_RUN |
| MT-33 | M08A | PREFLIGHT_UNKNOWN_OR_STALE | MR | NOT_RUN |
| MT-34 | M08B | SWITCH_CONFIRMED | M08C | NOT_RUN |
| MT-35 | M08B | SWITCH_FAILED_CONFIRMED | M08D | NOT_RUN |
| MT-36 | M08B | SWITCH_UNKNOWN | M08C | NOT_RUN |
| MT-37 | M08B | CAS_CONFLICT | MR | NOT_RUN |
| MT-38 | M08C | ACTIVE_HEALTH_AND_GATE_OPEN | MR | NOT_RUN |
| MT-39 | M08C | SWITCH_OR_USE_FAIL_CONFIRMED | M08D | NOT_RUN |
| MT-40 | M08C | UNKNOWN_RECHECK_ALLOWED | M08C | NOT_RUN |
| MT-41 | M08C | UNKNOWN_LIMIT_OR_CONFLICT | MR | NOT_RUN |
| MT-42 | M08D | PREVIOUS_POINTER_CONFIRMED | M08E | NOT_RUN |
| MT-43 | M08D | ROLLBACK_COMMITTED | M08E | NOT_RUN |
| MT-44 | M08D | ROLLBACK_UNKNOWN_RECHECK_ALLOWED | M08D | NOT_RUN |
| MT-45 | M08D | ROLLBACK_FAILED_CONFIRMED | M08F | NOT_RUN |
| MT-46 | M08D | UNKNOWN_LIMIT_OR_CONFLICT | MR | NOT_RUN |
| MT-47 | M08E | PREVIOUS_HEALTH_AND_GATE_OPEN | MR | NOT_RUN |
| MT-48 | M08E | PREVIOUS_HEALTH_FAIL | M08F | NOT_RUN |
| MT-49 | M08E | HEALTH_OR_GATE_UNCONFIRMED | MR | NOT_RUN |
| MT-50 | M08F | PREVIOUS_PASS_AUTH_ACTIVE_GATE_OPEN | MR | NOT_RUN |
| MT-51 | M08F | BOTH_FAIL_INDEPENDENT_SAME_SCOPE_CONFIRMED | MI | NOT_RUN |
| MT-52 | M08F | ANY_UNKNOWN_OR_OTHER_CONFLICT | MR | NOT_RUN |
| MT-53 | MI | INCIDENT_DURABLE_OR_EXISTING_HANDOFF_CONFIRMED | MR | NOT_RUN |
| MT-54 | MI | INCIDENT_DISPATCH_UNKNOWN_OR_FAILED | MR | NOT_RUN |
| MT-55 | MR | FINAL_REPORT_RECORDED | M_END | NOT_RUN |
| MT-56 | MR | REPORT_OR_DELIVERY_UNCONFIRMED | M_END | NOT_RUN |
| MT-57 | M09 | HEALTH_CHECKED_OR_NOT_REQUIRED_WITH_RESULT | MR | NOT_RUN |
| MT-58 | M09 | EXISTING_PAIR_REASSESSMENT_REQUIRED_AND_ALLOWED | M08F | NOT_RUN |
| MT-59 | M09 | HEALTH_UNKNOWN_OR_DEGRADED_WITHOUT_PAIR | MR | NOT_RUN |
| MT-60 | M08F | NEW_PASS_OR_THIRD_REVISION_RECONCILE_REQUIRED | MR | NOT_RUN |

```mermaid
flowchart TD
    M01 -->|MT-01 BASE_READY| M02
    M01 -->|MT-02 BASE_MISSING_OR_INVALID| MR
    M01 -->|MT-03 READ_FAILED_OR_UNAUTHORIZED| MR
    M02 -->|MT-04 OBSERVATION_WITH_USABLE_EVIDENCE| M03
    M02 -->|MT-05 TRANSIENT_READ_AND_RETRY_ALLOWED| M02
    M02 -->|MT-06 NO_USABLE_EVIDENCE_OR_ACCESS_DENIED| MR
    M02 -->|MT-07 RETRY_EXHAUSTED| MR
    M03 -->|MT-08 PROJECTION_READY| M04
    M03 -->|MT-09 MEANING_UNCERTAIN_EVIDENCE_SUFFICIENT| MA
    M03 -->|MT-10 INSUFFICIENT_OR_UNMAPPABLE| MR
    MA -->|MT-11 PROPOSAL_CODE_VERIFIED| M04
    MA -->|MT-12 FORMAT_ERROR_RETRY_ALLOWED| MA
    MA -->|MT-13 UNVERIFIED_OR_LIMIT| MR
    M04 -->|MT-14 NO_CHANGE| M09
    M04 -->|MT-15 CHANGED| M05
    M04 -->|MT-16 UNKNOWN_OR_PARTIAL| MR
    M05 -->|MT-17 DRAFT_READY| M06
    M05 -->|MT-18 MERGE_FAILED_OR_UNSAFE| MR
    M06 -->|MT-19 VALID_AND_CONTRACT_READY| M07A
    M06 -->|MT-20 INVALID_OR_NEEDS_REVIEW| MR
    M06 -->|MT-21 STALE_BASE_OR_CONTRACT_UNREADY| MR
    M07A -->|MT-22 FRESH_AND_POLICY_READY| M07B
    M07A -->|MT-23 STALE_OR_DENIED| MR
    M07B -->|MT-24 SAVED| M08A
    M07B -->|MT-25 SAVE_FAILED_CONFIRMED| M08F
    M07B -->|MT-26 SAVE_UNKNOWN| M07C
    M07C -->|MT-27 COMMITTED_SNAPSHOT_CONFIRMED| M08A
    M07C -->|MT-28 NOT_COMMITTED_CONFIRMED| M08F
    M07C -->|MT-29 STILL_UNKNOWN_RECHECK_ALLOWED| M07C
    M07C -->|MT-30 UNKNOWN_LIMIT_OR_CONFLICT| MR
    M08A -->|MT-31 PREFLIGHT_PASS| M08B
    M08A -->|MT-32 PREFLIGHT_FAIL| M08F
    M08A -->|MT-33 PREFLIGHT_UNKNOWN_OR_STALE| MR
    M08B -->|MT-34 SWITCH_CONFIRMED| M08C
    M08B -->|MT-35 SWITCH_FAILED_CONFIRMED| M08D
    M08B -->|MT-36 SWITCH_UNKNOWN| M08C
    M08B -->|MT-37 CAS_CONFLICT| MR
    M08C -->|MT-38 ACTIVE_HEALTH_AND_GATE_OPEN| MR
    M08C -->|MT-39 SWITCH_OR_USE_FAIL_CONFIRMED| M08D
    M08C -->|MT-40 UNKNOWN_RECHECK_ALLOWED| M08C
    M08C -->|MT-41 UNKNOWN_LIMIT_OR_CONFLICT| MR
    M08D -->|MT-42 PREVIOUS_POINTER_CONFIRMED| M08E
    M08D -->|MT-43 ROLLBACK_COMMITTED| M08E
    M08D -->|MT-44 ROLLBACK_UNKNOWN_RECHECK_ALLOWED| M08D
    M08D -->|MT-45 ROLLBACK_FAILED_CONFIRMED| M08F
    M08D -->|MT-46 UNKNOWN_LIMIT_OR_CONFLICT| MR
    M08E -->|MT-47 PREVIOUS_HEALTH_AND_GATE_OPEN| MR
    M08E -->|MT-48 PREVIOUS_HEALTH_FAIL| M08F
    M08E -->|MT-49 HEALTH_OR_GATE_UNCONFIRMED| MR
    M08F -->|MT-50 PREVIOUS_PASS_AUTH_ACTIVE_GATE_OPEN| MR
    M08F -->|MT-51 BOTH_FAIL_INDEPENDENT_SAME_SCOPE_CONFIRMED| MI
    M08F -->|MT-52 ANY_UNKNOWN_OR_OTHER_CONFLICT| MR
    MI -->|MT-53 INCIDENT_DURABLE_OR_EXISTING_HANDOFF_CONFIRMED| MR
    MI -->|MT-54 INCIDENT_DISPATCH_UNKNOWN_OR_FAILED| MR
    MR -->|MT-55 FINAL_REPORT_RECORDED| M_END
    MR -->|MT-56 REPORT_OR_DELIVERY_UNCONFIRMED| M_END
    M09 -->|MT-57 HEALTH_CHECKED_OR_NOT_REQUIRED_WITH_RESULT| MR
    M09 -->|MT-58 EXISTING_PAIR_REASSESSMENT_REQUIRED_AND_ALLOWED| M08F
    M09 -->|MT-59 HEALTH_UNKNOWN_OR_DEGRADED_WITHOUT_PAIR| MR
    M08F -->|MT-60 NEW_PASS_OR_THIRD_REVISION_RECONCILE_REQUIRED| MR
```

### 전문 AI 예외 대응

| 전이/시험 ID | 출발 | 분기 조건 코드 | 도착 | 시험 상태 |
|---|---|---|---|---|
| ST-01 | S01 | TRIGGER_VALID_AND_DISTINCT_OR_RESUMABLE_WORK | S02 | NOT_RUN |
| ST-02 | S01 | INVALID_STALE_OR_DUPLICATE_WORK | S08 | NOT_RUN |
| ST-03 | S02 | DIAGNOSIS_ALLOWED | S03 | NOT_RUN |
| ST-04 | S02 | STOP_NO_POLICY_OR_BUDGET | S08 | NOT_RUN |
| ST-05 | S03 | APPROVED_WORK_CONTEXT_READY_NOT_STARTED | S04 | NOT_RUN |
| ST-06 | S03 | DIAGNOSTIC_ONLY | S04 | NOT_RUN |
| ST-07 | S03 | NO_APPROVAL_OR_INPUT_OR_UNSAFE_CONTEXT | S08 | NOT_RUN |
| ST-08 | S04 | PLAN_PROPOSED | S05 | NOT_RUN |
| ST-09 | S04 | FORMAT_OR_READ_RETRY_ALLOWED | S04 | NOT_RUN |
| ST-10 | S04 | NO_SAFE_PLAN_OR_LIMIT | S08 | NOT_RUN |
| ST-11 | S05 | APPROVED_MODE_PLAN_AND_EXECUTION_AUTHORIZED | S06 | NOT_RUN |
| ST-12 | S05 | PLAN_NEEDS_NEW_APPROVAL_OR_DENIED_OR_MODE_UNKNOWN | S08 | NOT_RUN |
| ST-13 | S05 | DIAGNOSTIC_ONLY_COMPLETED | S08 | NOT_RUN |
| ST-14 | S06 | EXECUTION_CLAIMED_AND_RESULT_RECEIVED | S07 | NOT_RUN |
| ST-15 | S06 | SENT_OR_SEND_UNKNOWN_EFFECT_RECONCILE | S07 | NOT_RUN |
| ST-16 | S06 | NOT_SENT_CONFIRMED_AND_BLOCKED | S08 | NOT_RUN |
| ST-17 | S07 | VERIFIED_SUCCESS | S08 | NOT_RUN |
| ST-18 | S07 | CONFIRMED_NO_EFFECT | S08 | NOT_RUN |
| ST-19 | S07 | UNKNOWN_EFFECT | S08 | NOT_RUN |
| ST-20 | S08 | FINAL_OUTCOME_RECORDED | S_END | NOT_RUN |
| ST-21 | S08 | REPORT_OR_DELIVERY_UNCONFIRMED | S_END | NOT_RUN |
| ST-22 | S07 | PARTIAL_EFFECT_CONFIRMED | S08 | NOT_RUN |
| ST-23 | S03 | PRIOR_VERIFIED_RESULT_AVAILABLE | S08 | NOT_RUN |
| ST-24 | S03 | PRIOR_STARTED_OR_UNKNOWN_AUTHORIZED_READ_ONLY | S07 | NOT_RUN |
| ST-25 | S07 | NOT_ATTEMPTED_CONFIRMED | S08 | NOT_RUN |

```mermaid
flowchart TD
    S01 -->|ST-01 TRIGGER_VALID_AND_DISTINCT_OR_RESUMABLE_WORK| S02
    S01 -->|ST-02 INVALID_STALE_OR_DUPLICATE_WORK| S08
    S02 -->|ST-03 DIAGNOSIS_ALLOWED| S03
    S02 -->|ST-04 STOP_NO_POLICY_OR_BUDGET| S08
    S03 -->|ST-05 APPROVED_WORK_CONTEXT_READY_NOT_STARTED| S04
    S03 -->|ST-06 DIAGNOSTIC_ONLY| S04
    S03 -->|ST-07 NO_APPROVAL_OR_INPUT_OR_UNSAFE_CONTEXT| S08
    S04 -->|ST-08 PLAN_PROPOSED| S05
    S04 -->|ST-09 FORMAT_OR_READ_RETRY_ALLOWED| S04
    S04 -->|ST-10 NO_SAFE_PLAN_OR_LIMIT| S08
    S05 -->|ST-11 APPROVED_MODE_PLAN_AND_EXECUTION_AUTHORIZED| S06
    S05 -->|ST-12 PLAN_NEEDS_NEW_APPROVAL_OR_DENIED_OR_MODE_UNKNOWN| S08
    S05 -->|ST-13 DIAGNOSTIC_ONLY_COMPLETED| S08
    S06 -->|ST-14 EXECUTION_CLAIMED_AND_RESULT_RECEIVED| S07
    S06 -->|ST-15 SENT_OR_SEND_UNKNOWN_EFFECT_RECONCILE| S07
    S06 -->|ST-16 NOT_SENT_CONFIRMED_AND_BLOCKED| S08
    S07 -->|ST-17 VERIFIED_SUCCESS| S08
    S07 -->|ST-18 CONFIRMED_NO_EFFECT| S08
    S07 -->|ST-19 UNKNOWN_EFFECT| S08
    S08 -->|ST-20 FINAL_OUTCOME_RECORDED| S_END
    S08 -->|ST-21 REPORT_OR_DELIVERY_UNCONFIRMED| S_END
    S07 -->|ST-22 PARTIAL_EFFECT_CONFIRMED| S08
    S03 -->|ST-23 PRIOR_VERIFIED_RESULT_AVAILABLE| S08
    S03 -->|ST-24 PRIOR_STARTED_OR_UNKNOWN_AUTHORIZED_READ_ONLY| S07
    S07 -->|ST-25 NOT_ATTEMPTED_CONFIRMED| S08
```

구조 검사: 정상 19개 실행 노드/60개 전이, 전문 8개 실행 노드/25개 전이. 총 85개 전이. 기존 ID를 보존하고 변경 조건과 신규 전이만 추가했다. 모든 전이 실제 통합 시험은 NOT_RUN. v0.5의 77개 fixture 결과를 이 원장에 전용하지 않는다.

M02→M03은 부분 관찰 결과도 보존 가능하나 M04에서 PARTIAL로 보류하여 M05로 진입하지 않는다. M07B SAVE_FAILED 및 M08A PREFLIGHT_FAIL은 M08F에서 기존본/신규본 상태 확인으로 들어가며, 이전본이 정상·활성일 때 전문 AI 미호출. M08D의 ROLLBACK_UNKNOWN_RECHECK_ALLOWED는 쓰기 재발행이 아닌 authoritative 조회를 뜻한다. M08C health PASS는 해당 revision/hash 및 generation을 실제 backend가 확인하고 gate를 여는 조건이다. MR은 최종 상태 보고 및 작업 종료 노드로, 오류/알림 결과가 실제 업무 결과를 덮어쓰지 않는다. MI에서 incident 등록/전달 내구성이 확인될 때 S01을 별도 실행하고 M run은 MR로 종료한다. MI 실패/불명확이면 전문 대응 시작을 추정하지 않고 운영자에게 보고한다.

**개정된 전이 우선순위와 필수 가드 (R04/R05 연계)**

- MT-04는 승인 범위의 보존 가능한 근거가 있을 때만 M03; 일부 관측은 PARTIAL로 표시하고 MT-16으로 종료한다. 근거 없음/접근 불허는 MT-06. 부분 관측의 미관측값 삭제 금지.
- MT-14 → M09: NO_CHANGE는 Reference 쓰기 금지이지 서비스 정상 선언이 아니다. 별도 health/incident/R05 오류 피드백 확인은 허용된 읽기만. 확인이 불필요/불허인 경우 그 사실을 기록(MT-57 또는 59). 기존 두 version의 유효한 근거와 허용 scope가 있을 때만 MT-58→M08F, 신규 version을 만들어 실패 판정하지 않는다. 서비스 장애의 원인이 확인되지 않으면 운영자 인계. 새로운 실패 피드백은 승인 읽기 범위로 별도 M01 run을 생성할 수 있으며 자동 재실행은 하지 않는다.
- MT-38/47/50: health PASS, authoritative active revision/digest/generation, 소비 경로 일치, admission OPEN(해당 scope) 모두 확인. CHECKING/BLOCKED/불명은 성공 선언 금지. 신규본 health PASS라도 현재 gate가 차단이면 MT-41 또는 MT-49/52로 보고; M08C OPEN은 권한 계약이 확인된 코드만 확정. MT-60은 신규본만 PASS 또는 제3 활성 revision이라는 conflict reason을 보존해 MR/운영자 인계하며 자동 활성화 금지.
- MT-51: 이전/신규의 각 revision/digest 및 동등 scope에서 각각 실제 검사 실패이고 fresh evidence 존재, 공통 인프라/접근 불명으로 실패를 대체하지 않음. UNKNOWN은 둘 다 FAIL로 단정 금지. MT-53에서 durable incident와 인계 확인을 분리해 기록. 긴급 알림은 인계/AI 성공을 기다리지 않고 시도.
- ST-01/02: incident dedup과 goal claim 중복은 독립; 동일 incident의 새 승인 work를 일괄 차단하지 않는다. 중복 work에 기존 상태가 확인되면 반환하며 실행하지 않음.
- ST-23은 prior VERIFIED_SUCCESS 등 기존 검증 결과를 반환(새 write 금지). ST-24는 prior STARTED/UNKNOWN이고 안전한 read-only 조회 권한 및 claim/ref가 있을 때 S07로 효과 확인. 미허용·누락이면 ST-07로 안전 인계, 새 write 금지. prior FAILED_NO_EFFECT는 별도 새 승인/수락 없이는 같은 goal 재실행하지 않는다.
- ST-11: S03의 durable execution_mode가 APPROVED_WORK이고 현재 승인/목표/plan/pins/claim 정책 및 **운영자가 활성화한 예외 전용 정책**이 재검증된 경우만 허용. S06의 R05 코드는 전송 직전에 정책 활성 상태·중지·정상 복구 여부와 현재 사용자 승인·권한·미전송 상태를 다시 확인한다. DIAGNOSTIC_ONLY는 ST-13, 모드 누락/불일치·변경 영향 미확인·승인 만료는 ST-12. 자체 진단 전용 플래그 소실을 허용으로 추정하지 않는다.
- ST-14/15/16: R05 PRECHECK/READ_TARGET/DISPATCH의 durable 전송 상태를 기준으로 분기. NOT_SENT가 확정되고 권한/claim/stop/budget 위반이면 ST-16; SENT 또는 SEND_UNKNOWN이면 중단/예산 초과와 동시에 발생해도 ST-15로 S07(권한 허용 read-only 확인, 불가하면 UNKNOWN/운영자 인계). 유효한 수신 결과는 ST-14로 S07; 결과 자체가 실제 성공을 입증하지 않음.
- S07의 ST-22은 부분 효과와 범위별 상태를 보존하며 ST-25는 정확히 미시도가 확정된 결과를 보존한다. 실제 판정자는 R05이고 R03은 판정 결과를 재해석하지 않는다. 내부 applied 갱신·기록·알림·인증 정리 실패를 외부 효과 상태와 분리한다.

S04 진단 전용은 임의 work를 생성하지 않는다. S05 DIAGNOSTIC_ONLY_COMPLETED는 S08로 가며 외부 쓰기 금지. S06은 R05의 실행 브로커에 단일 승인 goal을 인계하며, 그 내부 도구 행동마다 승인·대상·권한·중단·예산 검증과 실행 이력 checkpoint가 필요하다. S06에서 결과 불명확이면 S07에서 효과 확인만 수행하고 S06 재진입은 정의하지 않는다. S08은 work 결과 확정 또는 안전 인계 후 전문 작업을 종료하고 incident는 정상 복구 확인 전까지 열린 상태로 별도 관리한다.

### 오류 유형별 코드 처리·AI 인계·종료 상태

아래 표는 기존 M(Reference 관리)·S(전문 대응) 전이를 오류 유형별로 읽는 기준이다. 코드가 먼저 저장·활성 전환의 커밋 상태와 R05의 전송 상태를 각각 확인한다. 허용된 읽기와 정본 상태 조회를 우선 적용한다. 자동 재시도·재추론은 합의 전 0회이며, 외부 쓰기 재발행은 금지한다. 재시도를 논의할 때는 허용 오류 유형과 횟수·시간·비용 한도를 따로 정한다.

| 오류 유형 | 코드 처리 | AI 인계 조건 | 종료 상태·기존 전이 |
|---|---|---|---|
| 기준 Reference 누락·조회 실패, 접근 거부, 관측 근거 부족 | 접근 권한과 현재 기준을 조회하고, 확보된 근거와 미관측 범위를 기록한다. 부분 관측은 보존하고 미관측값을 삭제하지 않는다. | 근거 부족·접근 거부만으로는 인계하지 않는다. | `PARTIAL` / `UNKNOWN` / `INVALID` 등 확인된 상태를 MR에 기록한다. MT-02·03·06·07·16 |
| 화면은 관측됐으나 변경 의미를 코드 규칙으로 판정하기 어려움 | 확인된 페이지·항목·동작과 변경 후보를 범위 안에서 좁힌다. 일반 LLM 제안을 받은 뒤 타입·근거·대상·영향을 코드로 검증한다. | 의미 판정에 필요한 관측 근거가 충분할 때만 MA에 분석 제안을 요청한다. | 검증 통과 → M04 재비교. 형식 오류·근거 불충분·한도 초과 → `NEEDS_REVIEW` 또는 `UNKNOWN`으로 MR. MT-09~13 |
| 입력값·제약·바인딩 오류, 후보 형식 또는 검증 실패 | 정형 규칙으로 원인을 확인한다. 입력 보완은 사용자, 값 변환·매핑 보완은 R04에 요청한다. Reference 후보 실패는 근거와 검증 오류를 남기고 저장을 차단한다. | 잘못된 값, 누락, 미확인 locator를 AI가 추정해 채우거나 정형 오류를 대신 통과시키지 않는다. | M은 `INVALID` / `NEEDS_REVIEW`. R05 업무는 사유에 따라 `NEEDS_INPUT` / `BLOCKED`. MT-18·20, R05 §7.1 |
| 기준 revision·generation 변경, 승인 만료, 동시 갱신 충돌 | 최신 기준을 다시 조회하고 이전 기준으로의 저장·실행을 보류한다. R05는 기존 승인·권한 및 대상·적용값·효과·영향 범위·결과 확인 기준을 재검증한다. | 충돌이나 승인 만료만으로 전문 대응을 시작하지 않는다. | M은 `STALE_BASE` / `CONFLICT`. 기존 입력안은 `STALE` 유지, 승인 유지 조건 미충족 시 `NEEDS_APPROVAL`. MT-21·23·37, ST-12, G1 |
| 저장 실패 확정 또는 저장 응답 유실·프로세스 종료 | 실패가 확정되면 기존본을 유지하고 알린다. 응답 유실·재시작 시 같은 attempt와 payload hash로 커밋 여부를 조회한다. 커밋 확인 시 저장본을 재사용해 전환 전 검증부터 이어간다. | 저장 오류만으로 전문 AI를 호출하지 않는다. 두 Reference의 건강 상태 판단은 별도 분기로 진행한다. | `SAVE_FAILED` / `SAVE_UNKNOWN`으로 MR, 또는 확인 후 M08A. MT-25~30, B5 |
| 활성화·복구 오류, 결과 불명, DB 조회 장애 | 현재 활성 revision·digest·generation과 게이트를 조회한다. 실패 확정 시 조건부 롤백을 적용하고, 이전본의 건강 상태·실제 소비 경로·OPEN을 확인한다. 결과나 조회가 불명이면 영향을 받는 신규 업무를 보류하고 운영자에게 알린다. | 실패한 전환·복구나 공통 DB 장애 자체로는 인계하지 않는다. | 확인된 복구는 `ROLLED_BACK` / `PREVIOUS_RETAINED`. 불명이면 `ACTIVATION_UNKNOWN` / `RECOVERY_UNKNOWN` 또는 `OPERATOR_REQUIRED`. MT-32~52, MT-60 |
| 활성 Reference와 허용된 이전 Reference 모두 사용 불가 | 같은 플랫폼·역할·업무 범위에서 두 버전 각각의 최신 독립 실패 근거를 확인한다. 장애를 중복 없이 기록하고 긴급 알림을 시도한다. | 이전·현재 실패가 **모두 확정**돼야 MI → S01로 인계한다. 현재 업무의 대체 후보는 미전송 및 진단 권한 확인을 거친다. UNKNOWN은 실패 근거로 쓰지 않는다. | M은 인계 확인 시 `INCIDENT_DISPATCHED`, 인계 실패·불명이면 `OPERATOR_REQUIRED`. 전문 대응 S는 별도 진행. MT-51·53·54, ST-01~07 |
| 전문 AI가 후보를 못 내거나 후보 검증 실패·한도 초과 | 형식·근거·정확한 대상·승인 의미·정책을 코드로 확인한다. 후보가 불충분하거나 시간·비용 한도를 넘으면 사유와 근거를 남기고 현재 시도를 종료한다. | 진단 권한 범위에서 후보를 검토한다. 재시도는 합의된 정책이 허용하는 경우만 검토한다. | `DIAGNOSTIC_ONLY` / `BLOCKED` / `OPERATOR_REQUIRED`. 승인 변경이 필요하면 `NEEDS_APPROVAL`. 외부 쓰기 0회. ST-04·09·10·12·13 |
| 외부 전송 직전 차단 또는 전송 여부 불명 | `NOT_SENT` 확정이면 권한·승인·claim·중지·정상 복구·예산을 최종 확인해 위반 시 차단. `SENT` / `SEND_UNKNOWN`이면 허용된 읽기로 기존 효과만 확인한다. 이전에 검증된 중복 목표는 기존 결과를 반환한다. | 전송됐거나 보냈을 가능성이 있으면 새 대체 실행으로 넘기지 않는다. | 미전송 차단은 `NOT_ATTEMPTED` / `BLOCKED`. 전송·불명은 S07 결과 확인, 읽기 불가 시 `UNKNOWN_EFFECT` 및 운영자 인계. ST-15·16·23~25 |
| 외부 효과 판정 또는 후속 기록 오류 | R05가 정확한 대상과 승인 효과를 대조한다. 실제 효과, 내부 반영, 기록·알림·세션 정리 상태를 따로 보존한다. | 대체 후보 채택이나 내부 기록 실패만으로 AI를 재호출하거나 같은 외부 효과를 다시 요청하지 않는다. | `VERIFIED_SUCCESS` / `FAILED_NO_EFFECT` / `PARTIAL_EFFECT` / `UNKNOWN_EFFECT` 또는 확인된 `NOT_ATTEMPTED`를 S08에 기록하고 종료. ST-14·17~22·25 |

전문 AI의 후보 생성·검토는 진단 결과다. 외부 업무 성공은 R05가 동일 대상에서 승인된 효과를 확인한 경우에만 `VERIFIED_SUCCESS`로 기록한다. 운영자의 예외 정책 허용과 R05의 전송 직전 승인·권한 검증은 G2를 적용한다. [R05 TASK-074 v1.0 오류 대응 및 검증 관문](https://github.com/ik-e/chaja-you/blob/d7d93cea6831482f6958f096b721dea0a9f171cd/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#L184)

## 9칸. 종료 조건 및 결과

| 워크플로 | 종료 상태(논리) | 의미 |
|---|---|---|
| M | NO_CHANGE | 검증된 범위 변경 없음, Reference 쓰기 없음; service_health / admission / open_incident 별도 보고 |
| M | PARTIAL/UNKNOWN/INVALID/NEEDS_REVIEW | 기존 유지 및 근거/확인 필요 보고 |
| M | STALE_BASE/CONFLICT | 다른 작업 덮어쓰기 금지, 새로운 기준으로 별도 재비교 |
| M | SAVE_FAILED/SAVE_UNKNOWN | 기존본 유지 원칙. 확인된 실패/불명확 구분, 알림 |
| M | NEW_ACTIVE | 저장·활성 및 실제 소비 경로 확인 완료 |
| M | ROLLED_BACK / PREVIOUS_RETAINED | 이전본 실제 활성/사용 확인 또는 기존 활성 유지, 관리자 알림 |
| M | ACTIVATION_UNKNOWN/RECOVERY_UNKNOWN | 검증 안 된 신규 업무 gate 보류, 관리자 보고, 전문 AI 자동 호출 금지 |
| M | INCIDENT_DISPATCHED/OPERATOR_REQUIRED | 양쪽 FAIL 시 durable 인계/긴급 알림 또는 인계 실패 escalation |
| S | VERIFIED_SUCCESS | 정확한 승인 목표 외부 효과 확인, 임시 업무 성공만 |
| S | FAILED_NO_EFFECT/UNKNOWN_EFFECT | 효과 없는 실패/효과 불명확, 자동 외부 재쓰기 금지 |
| S | PARTIAL_EFFECT / NOT_ATTEMPTED | R05가 확인한 부분/미시도, 성공 구간 보존; 불명 효과 재쓰기 금지 |
| S | NEEDS_INPUT/NEEDS_APPROVAL/BLOCKED/CANCELLED | 사용자/운영자 확인 또는 차단 |
| S | DIAGNOSTIC_ONLY/OPERATOR_REQUIRED | 진단만 수행·관리자 인계, 임시 업무 성공으로 기록하지 않음 |
| incident | CLOSED_NORMAL | 정상 Reference 복구 및 서비스 확인 후 제어 코드/운영자 종료; 개별 전문 업무 성공과 별개 |

공통 결과 필드 = correlation/run/incident/work ID 해당 항목 + status, scope, base/proposed/active revision/hash, coverage/diff/validation refs, evidence_refs, error/unknown reason, costs 및 counters 해당 항목, alert/delivery status, unresolved_items, next action. 필요 시 actual durable 상태와 논리 종료 상태를 따로 표시. 운영자 알림 실패는 별도 상태 기록 및 제한된 운영 인계, 성공/실패 위조 금지.

---

# 부록 A. 관측·Reference 변환 상세 기준

## A2. 7개 플랫폼별 관측 프로파일

아래 URL은 main의 실제 V06.3 candidate JSON에서 조회한 정적 경로 예시다. 실서비스 현재 동작/접근 성공을 의미하지 않는다. URL 변수가 있는 경로는 승인된 관측 대상의 실제 식별값을 확보한 경우에만 접근하며, 임의 값 생성 금지.

| 플랫폼 | 기존 후보 경로 예시 | 관측해야 하는 규격 | 조건 및 보류 |
|---|---|---|---|
| 크몽 | https://kmong.com/my-gigs/new ; https://kmong.com/my-gigs/edit/{gigId}?rootCategoryId={rootCategoryId}&subCategoryId={subCategoryId}&thirdCategoryId={thirdCategoryId} | 신규/편집 폼, 카테고리, 상태 필터, 반복 요소, hover 메뉴 | LOGIN/SELLER, 자신의 승인된 대상, 변수·반복 row scope 검증. 카테고리 3개 binding HOLD 유지. |
| 탈잉 | https://studio.taling.me/talent#create-talent-p2p | 제목 필드와 입력 제약, 진입 경로 | LOGIN; 후보는 제목 1개뿐. 전체 레슨 등록 완료/CRUD 확인으로 확대 금지. |
| 숨고 | https://soomgo.com/profile ; https://soomgo.com/profile/services | 전문가 프로필 입력, 서비스 페이지, 미리보기 | LOGIN/EXPERT; 빈 items는 미조사. 미리보기 id는 승인된 대상만. |
| 프람피 | https://prompie.com/partners/profile/me/service-intro/?service_code={service_code} ; https://prompie.com/partners/profile/me/service-intro/{service_code}/lesson/add/ | 서비스별 동적 폼, 설명, 레슨 가격/시간·반복 row | LOGIN/EXPERT; service_code, 표시 조건, 반복 행 identity 확인 전 HOLD. |
| 뮬 | https://www.mule.co.kr/bbs/info/lesson?v=w ; https://www.mule.co.kr/bbs/info/lesson?v=v&idx={postId} | 카테고리, 연락처, 제목, 대표 이미지, 게시글 URL | 무료/유료 선택 및 포인트 변화는 읽기 관측만으로 확정하지 않음. |
| 힙합플레이야 | https://hiphopplaya.com/g2/bbs/write.php?bo_table=advertise ; https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise | 게시판 분류, 제목, 조건부 옵션, 실명 안내 | 로그인/작성 자격은 확인된 근거만 사용. 폼 submit 및 실제 수정·삭제 금지. |
| 힙합LE | https://hiphople.com/index.php?mid=market&act=dispBoardWrite ; https://hiphople.com/market/{postId} | 제목, 파일, 태그, 공개 상태, 카테고리 | LOGIN; 자동저장·게시 간격·수정/삭제 효과는 별도 근거 필요. |

정적 후보 인벤토리 재검증 결과:

| 플랫폼 | 페이지 | 빈 items 페이지 | 요소 | actions | INPUT |
|---|---:|---:|---:|---:|---:|
| 크몽 | 15 | 4 | 29 | 27 | 8 |
| 탈잉 | 1 | 0 | 1 | 1 | 1 |
| 숨고 | 6 | 5 | 9 | 9 | 9 |
| 프람피 | 20 | 16 | 11 | 11 | 10 |
| 뮬 | 5 | 4 | 5 | 5 | 5 |
| 힙합플레이야 | 4 | 3 | 13 | 13 | 13 |
| 힙합LE | 4 | 3 | 8 | 8 | 8 |
| 합계 | 55 | 35 | 76 | 74 | 54 |

7개 후보는 REVIEW_ONLY이며 빈 페이지 35개는 관측 인벤토리 및 조사 공백으로 분리한다. V06.3 JSON Schema 검사 성공은 서비스 지원이나 CRUD 실행 승인과 무관하다.


## A4. 공통 관찰 데이터와 근거

이 구조는 실행 중 논리 데이터이며 DB V10 컬럼/V06.3 JSON 내부에 추가하지 않는다.

| 구조 | 필수 논리 필드 |
|---|---|
| ObservationRun | run_id, platform_id, adapter_version, base_revision/hash, requested_scope, completed_scope, started/finished_at, access_context(비밀 제외), status |
| ScopeManifest | page_key, URL template, 승인된 변수 binding 참조, 역할/상태/조건, 요구 관측 속성 및 관찰 가능 범위, 필수/비필수 여부 |
| PageObservation | requested_url, final_url, template_key, status, role, context, observed_at, coverage, evidence_refs |
| ElementObservation | page_key, stable identity 후보, locator, role/tag/name/id/label, exists/visible/enabled, constraint, condition/action/transition 속성, evidence 필드별 연결 |
| FieldAssessment | target path, status, typed observed value(확인된 경우에만), reason, evidence_ids, comparable 여부 |
| EvidenceLedger | evidence_id, run_id, target path, 관측 시각·역할·scope, 원본 artifact 참조, artifact hash, redaction 정책, adapter 버전 |

Page/field coverage는 별개다. 페이지가 열렸다고 모든 제약·조건·전이·효과를 관측한 것으로 판단하지 않는다. 미리 합의한 관측 범위에 포함되지 않은 CRUD 효과 및 서버 측 제약은 NOT_QUERIED로 기록하고 기존 근거를 보존한다. 다만 필요한 비교 필드나 신규 변경과 상호 의존하는 필드가 미확인이라면 PARTIAL/UNKNOWN으로 보류한다. 변경 없는 특정 read-only 범위 결과를 플랫폼 전체 무변경으로 발표하지 않는다.

| 관측 상태 | 의미 | 변경 처리 |
|---|---|---|
| PRESENT | 동일 맥락의 값 확인 | 값 비교 |
| ABSENT_CONFIRMED | 동일 권한·조건·완전한 범위에서 부재 근거 확보 | 삭제 후보 가능; 연계 참조/안전 검증 필요 |
| HIDDEN | DOM에 있으나 숨김 | 삭제 금지, 조건 변화 별도 검토 |
| NOT_VISITED/NOT_QUERIED | 방문/조회하지 않음 | 기존값 보존, 의도적 범위 밖과 실패 구분 |
| UNAVAILABLE | 접근·로딩·인증 오류 | 삭제/무변경 확정 금지 |
| AMBIGUOUS | 대상 대응이 여러 후보 | HOLD |
| UNKNOWN | 증거 부족 또는 비교 불가 | 임의 null/false/0 변환 금지 |


## A5. V06.3 추출·변환 규칙

JSON root는 배열이며 page 객체는 page_url, items 필수, access 선택. item은 locator 필수, requires/actions 선택. locator는 fixed 또는 pattern 중 하나. INPUT은 type/value_type/constraints 필수(스키마상 nullable 허용), READ는 type/property 필수, PRESS는 type/key 필수. CLICK/HOVER는 type 필요. to/tab/changes/effect 등은 스키마에 해당하는 행위에 한해 사용.

| 관측 근거 | V06.3 대상 | 변환 조건 |
|---|---|---|
| 확인된 페이지 및 경로 | page_url | 실제 URL과 검증된 변수 template를 구분. fragment/query 의미 유지. |
| 접근 로그·역할 맥락 | access | 실제 비교 가능한 맥락에서 확인된 접근 조건만. 접근 성공/실패 하나로 권한 추정 금지. |
| 안정된 요소 식별자 | locator.fixed | 유일 대상, 정확한 scope. |
| 검증된 반복 구조 | locator.pattern | 동일 ancestor scope 및 행 identity 검증 필요. index를 영구 ID로 사용하지 않음. |
| 조건부 상태 관측 | item.requires, action.requires, constraint.when | 관련 맥락과 target/property/expected의 확인 근거 필요. UNKNOWN을 null/false/0으로 치환하지 않음. |
| 입력 타입, HTML 속성/사용자 안내 | INPUT.value_type, constraints | 확인된 규격만. DOM 타입과 서버 실제 검증을 동일시하지 않음. |
| 안전한 읽기 대상 | READ.property, attribute | attribute property일 때 attribute 명시. |
| 확인된 동작·전이 근거 | type, to, tab, changes, effect | 링크 href는 URL 후보일 뿐 클릭·제출 결과 증명 아님. 쓰기 효과 관측은 별도 허용된 실행 근거 필요. delta는 동일 범위의 전후 관측. |
| 속성/선택값 | value_choices | label/value를 별도로 보존. 표시명 변경·전송값 변경을 구분. |

제약 종류: value_required, string_length, number_limits, array_count, value_choices, string_format, string_allowed, string_forbidden, file_formats, file_size, file_dimensions. 종류별 값 구조와 단위는 V06.3 Schema 원본을 사용하며 범위 min/max 모순, 중복 식별자, 참조 무결성 등 의미 검증은 별도로 수행한다. constraints:null은 규격상 가능한 표현이지 무제약·미관측의 자동 표현이 아니다. 기존 null은 그대로 보존; 확인되지 않은 값으로 null을 생성하지 않는다.

### AI 제안 사용

코드 규칙으로 유일한 매핑이 되지 않지만 관측 증거가 충분할 경우에만 LLM 모듈을 호출한다. 입력 = 관련 기준/관측 부분, 후보 대상, evidence ID, 허용 change type, 출력 Schema. 출력 = mapping status, target 후보, before/observed/proposed, evidence IDs, 짧은 설명. AI의 결과 자체는 비교 확정·자동 저장 권한이 없다. 결정적 확인을 통해 유일성 및 실제 관측값이 입증되지 않으면 HOLD. 기존 URL 404 시 allowlist 내 검증된 대체 경로를 코드로 확인하고 근거가 없으면 HOLD; AI URL 창작·접근 우회 금지.


### A5.1 크몽 신규 등록 카테고리의 관측→변환 사례

대상은 P07 `/my-gigs/new` 기본 정보의 `KMONG-P07-F02~F04`다. 이 사례는 저장된 2026-12-14 판매자 화면 캡처·전이 기록과 현재 V06.3 후보를 대조한다. P08 편집 화면의 경로·쿼리는 이름과 ID를 교차 확인하는 자료로 사용한다. [크몽 관측 근거와 HOLD 판정](https://github.com/ik-e/chaja-you/blob/5251a897dab64900371f698a879c0b35b90f9577/docs/members/R03/workspace/TASK-072_kmong-category-evidence-review-20261217.md)

| 관측 대상·수집 방법 | 기존 자료에서 확보한 값 | 남길 근거·범위 |
|---|---|---|
| P07 페이지와 카테고리 선택 상자 | P07 URL, 기본 정보의 1~3차 가시 라벨. R05 S11~S16에서 목록 펼침과 부모 선택을 확인 | 페이지 URL과 판매자 맥락, 관측 일자, 증거 참조, 선택 상자의 표시·활성 상태, 부모 선택 전후 상태를 A4 관측 데이터에 기록. 후보의 `access`는 `LOGIN`, `SELLER`이며 다른 역할의 접근 조건은 미확인 |
| 1차와 2차 목록 | 1차 표시명 18개, 취미 레슨 선택 후 2차 표시명 16개. 1차 미선택 시 2차 비활성 | 화면별 목록과 부모 선택값을 함께 보존. `취미 레슨=15`, 해당 부모 아래 `보컬·랩 레슨=1507`을 교차 확인. 나머지 이름↔ID는 미확인 |
| 3차 목록과 P08 교차 근거 | 보컬·랩 아래 보컬 레슨·랩 레슨 2개 표시. 보컬은 R05 기존 TEMP 조회, 랩은 R01 신규 전이 기록으로 `150701`, `150702`를 각각 확인 | `/my-gigs/edit/{gigId}`의 카테고리 쿼리는 해당 사례의 ID 근거. P07 컨트롤 값의 타입·전송 형식, 유일한 DOM locator, 다른 부모 분기, P08 수정용 바인딩은 미확인 |
| 신규 등록의 다음 단계 | R01 사례에서 **다음** 이후 P08 이동과 임시등록물 생성 관측 | 읽기 관측과 외부 효과를 분리한다. 관측 설계에서는 목록 표시·상태 변화를 확인하는 범위까지만 다루고, **다음** 동작은 별도 승인과 결과 근거가 필요한 작업으로 둔다 |

관측 어댑터는 허용된 페이지·역할·행위 범위에서 사전 승인된 UI 관측으로 URL, 라벨, DOM 식별 단서, 표시·활성 상태, 부모별 옵션을 수집한다. 요소·옵션마다 증거 참조를 붙이고 인증정보·세션 참조는 로컬에 보존한다. 기존 자료처럼 DOM 식별자가 없으면 가시 라벨은 관측 근거로 남기고 유일한 입력 대상은 미확인으로 표시한다.

| 관측 결과 | V06.3 매핑 | 코드 판정과 HOLD 조건 |
|---|---|---|
| 페이지 URL·판매자 접근 맥락 | `page_url`, `access`, `items` | 코드는 승인된 페이지와 역할 맥락을 대조한다. P07과 P08은 별도 페이지로 관리하고, 역할이나 접근 조건을 추정하지 않는다. |
| 1~3차 선택 상자의 식별자 | `items[].locator.fixed` | 실제 컨트롤을 현재 페이지·부모 조건에서 유일하게 찾을 수 있을 때 채택한다. 기준 후보의 `text=1차/2차/3차 카테고리` 표기는 가시 라벨에 기반한 후보이며, 입력 대상으로 검증되기 전에는 세 필드 모두 `hold_locator`·`binding=null`을 유지한다. |
| 부모 선택에 따른 활성·표시, 3차 조건부 필수 | `item.requires` 또는 `actions[].requires`, `INPUT.constraints[].when` | 필드 접근·동작의 선행 조건과 제약의 적용 조건을 구분한다. 부모 컨트롤의 유일한 locator와 확인된 `target.property`·`expected`가 있을 때만 조건을 쓴다. 다른 분기에 필수 여부를 확대 적용하지 않는다. |
| 선택 동작과 표시명↔입력값 | `actions[].type=INPUT`, `value_type`, `constraints[]`의 `value_choices.value.values[]` | 코드는 확인된 label과 실제 입력 표현을 그대로 구분한다. URL에서 읽은 ID만으로 P07의 값 표현·타입을 정하지 않는다. 표시 목록과 사용 가능한 선택 목록을 분리하며, 부모 범위 또는 옵션 전체에 필요한 근거가 부족하면 그 제약의 반영을 보류한다. |
| 증거 참조·누락·불명확성 | A4의 `FieldAssessment`·`EvidenceLedger` | 관측 시각·부모 조건·근거·`PARTIAL` 판정은 스키마 바깥에 기록한다. 미확인 항목은 빈 목록, 새 `null`, 필드 삭제로 치환하지 않는다. |

**코드·AI 처리 흐름.** 코드(M02→M03→M04)가 증거의 페이지·역할·부모 범위를 고정하고 URL query의 ID, 화면 표시명·순서와 기존 기준을 대조한다. `15 → 1507 → 150701/150702`는 기록을 결합해 확인할 수 있어 AI 호출 없이 근거로 보존한다. 현재 사례는 DOM locator와 입력 규격 근거가 부족하므로 **AI도 호출하지 않고 PARTIAL/필드 HOLD**로 종료한다. 근거가 충분한데 기존 규칙만으로 대응이 모호한 경우에만 MT-09를 통해 MA에 의미 매핑 제안을 요청한다.

| 조건부 AI 단계 | 입력·출력·후속 처리 |
|---|---|
| 호출 조건 | 예를 들어 같은 부모·같은 옵션 값이 확인됐지만 UI 표시명이 바뀌어 어떤 기존 필드의 변경인지 코드 규칙으로 유일하게 매핑하지 못한 경우. 값·증거가 누락된 경우는 보류한다. |
| 입력 | 기준 revision/digest와 관련 항목만, 현재·이전 표시 라벨, 확인된 ID와 부모 경로, 후보 필드 경로, 근거 ID, 허용 변경 유형, 구조화 출력 조건. |
| 출력 | `mapping_status`, 대상 후보, `before/observed/proposed`, 근거 ID, 판단 이유. 예시는 부모 범위 안에서의 표시명 변경 후보이며, 실행 권한·locator·미관측 ID를 생성하는 작업은 맡기지 않는다. |
| 재검증 | 코드는 제안의 후보 경로와 근거 ID를 대조하고, 동일 대상·조건과 실제 관측값이 재현되면 MT-11로 M04 재비교를 진행한다. 복수 후보, 범위 불일치, 형식 오류, 근거 부족은 MT-13으로 보류한다. 자동 재추론은 합의 전 0회다. |

**V06.3 형식 검증 예시.** 아래는 부모 선택 조건과 3차 선택값의 형태를 보여 주는 합성 예시다. 예시 locator 및 문자열 입력 계약은 합성 전제이며, 실제 후보나 바인딩에 적용하지 않는다.

```json
[
  {
    "page_url": "https://kmong.com/my-gigs/new",
    "items": [
      {
        "locator": {
          "fixed": "css=[data-testid='example-category-2']"
        }
      },
      {
        "locator": {
          "fixed": "css=[data-testid='example-category-3']"
        },
        "actions": [
          {
            "type": "INPUT",
            "value_type": "string",
            "requires": [
              {
                "target": {
                  "locator": "css=[data-testid='example-category-2']",
                  "property": "value"
                },
                "expected": "1507"
              }
            ],
            "constraints": [
              {
                "kind": "value_choices",
                "value": {
                  "values": [
                    {
                      "label": "보컬 레슨",
                      "value": "150701"
                    },
                    {
                      "label": "랩 레슨",
                      "value": "150702"
                    }
                  ]
                }
              }
            ]
          }
        ]
      }
    ]
  }
]
```

| 검증 사례 | 기대 판정 |
|---|---|
| 실제 후보 P07 및 위 합성 예시를 V06.3 JSON Schema에 대조 | **형식 검사 통과**. 현재 P07 후보와 합성 예시를 각각 페이지 배열로 검사했다. 필수 키·타입 검증 결과이며 실행 가능한 바인딩 판정과 분리한다. |
| 실제 캡처와 전이 기록으로 실행 가능한 카테고리 매핑 검토 | 표시명·관측 ID는 근거로 보존하고, 유일한 DOM locator·현재 입력 표현·부모별 목록이 검증되지 않아 F02~F04는 HOLD. 미관측 항목을 삭제하지 않고 갱신 후보는 저장하지 않는다. |
| 합성 예시에서 부모 조건 또는 선택값의 근거를 제거하거나 부모 분기를 바꿈 | JSON 형식이 유효해도 의미 검증에서 보류한다. 해당 범위와 근거가 일치하고 대상·값·부모 조건이 모두 검증된 경우에만 비교·후보 검증 단계로 이어간다. 확정·저장·활성화는 기존 갱신 관문을 적용한다. |

이번 보완은 기존 자료와 스키마를 이용한 문서·형식 검증이다. 실제 사이트 재관측, 카테고리 입력, AI 호출, 구현과 운영 반영은 후속 범위다.

## A6. 비교 알고리즘 및 변경 분류

1. 기준 revision/hash를 고정한다. 플랫폼·page·role·condition·repeat context가 맞는지 확인한다.
2. target 대응 우선순위: 동일 page + locator + 역할 → 안정된 name/id 등 복수 속성 → 검증된 ancestor + 반복 template. label·화면 좌표 단독 대응 금지. 복수 후보 HOLD.
3. JSON object 키 순서는 의미 없음. 비교용 canonical object representation만 정렬하며 원본과 증거 보존. 배열 순서는 일괄 정렬하지 않는다. page_url, locator 및 action type/조건 등 안정적인 identity로 대응; 배열 순서의 의미가 명시적으로 없음이 입증된 경우만 순서 차이를 무시한다. 동작 순서·옵션 순서의 영향이 불명확하면 HOLD. 단위 변환, 문자열 공백 제거 등은 의미 보존이 검증된 비교용 규칙에만 적용한다.
4. 미관측, absent, null, false, 0, 빈 배열을 구분한다. 부분 관측을 실제 삭제로 판단하지 않는다.
5. 대상마다 before/observed/proposed, 차이 유형, scope, evidence_refs, semantic impact, disposition을 구조화한다. 형식 키 차이 자체는 신호이지 자동 갱신 권한이 아니다.
6. 필수 coverage 누락이면 PARTIAL, 유일 대응·근거 부족이면 UNKNOWN으로 처리하고 관측된 변경 목록은 보존한다. 전체 유효 범위에서 일치할 때만 NO_CHANGE; coverage와 의미 검증이 충분한 경우에만 CHANGED.

| 유형 | 예(합성 또는 기준 규격) | 판정/조치 |
|---|---|---|
| PRESENTATION_ONLY | 색/폰트/비기능 위치 변경 및 규격 일치 | 무변경 |
| PAGE_URL_CHANGED | 경로, 의미 있는 query/fragment 변경 | 동일 기능·역할 경로 근거 확인 후 갱신 후보 |
| ACCESS_CHANGED | 동일 컨텍스트 권한 조건 변경 | 인증 만료/일시 장애와 구분; 권한 확대 추정 금지, 불명확하면 보류 |
| LOCATOR_CHANGED | selector 변경 | 같은 대상 대응 및 재탐색 성공 확인 후 갱신 후보 |
| FIELD_ADDED | 동일 범위 신규 확인 요소 | 유형/의미/근거 확인; R04 binding 영향 표시 |
| FIELD_REMOVED | 실제 부재 확인 | 참조와 연계 규칙 영향 검증; 하나라도 미확인 HOLD |
| TYPE_OR_CONSTRAINT_CHANGED | 제목 30→40자, 필수 여부, 선택값, 파일 제약 | 근거 및 기존 binding 호환성 검증; 서버 규격은 별도 근거 |
| CONDITION_CHANGED | requires/when 분기 조건 변경 | 각 맥락 검증 및 참조 일치; 불명확하면 HOLD |
| ACTION_OR_TRANSITION_CHANGED | action/key/to/tab/changes 변경 | 읽기 근거와 실제 효과 구분; 증거 없는 동작 변경 금지 |
| EFFECT_CHANGED | CREATE/UPDATE/DELETE 효과나 범위 변화 | 읽기 관측만으로 확정 금지; 별도 실행 근거·승인 필요 |
| ARRAY_ORDER_CHANGE | 조건/동작 배열 순서 변화 | 원시 diff 보존 후 의미 검증; 무조건 재정렬/자동 반영 금지 |
| UNKNOWN/PARTIAL | 접근 실패, 일부 요소 미확인 | 저장 금지·기존본 유지·보고 |


## A7. 업데이트 구성 및 검증 게이트

M03은 관측 결과의 비교용 projection을 만들고, M05는 근거 있는 확정 변경을 기존 snapshot에 적용하여 전체 V06.3 Reference를 구성하는 코드 책임으로 유지한다. 완전한 변환본이고 기존과 동일하게 보존할 항목과 scope가 모두 확인된 경우에만 M05의 별도 병합 실행을 생략 가능하다. 별도 후보 생성 LLM은 필요 없다.

M05: 기준 snapshot 복사 → 참조 대상/경로의 정확성 확인 → 근거 있는 확정 patch만 반영 → 관련 필드 보존 확인 → 전체 구조 조립. 현재 UNKNOWN/PARTIAL은 저장 금지이며, 관측 범위를 좁혀 이를 편법으로 회피하지 않는다. 승인된 범위 밖 항목을 보존하더라도 변경이 해당 항목에 영향을 주는 경우 보류한다.

| 게이트 | 검증 기준 | 실패 처리 |
|---|---|---|
| G1 Scope | 비교한 권한·동적 상태·필수 범위 충분 | PARTIAL/UNKNOWN |
| G2 Schema | V06.3 Draft 2020-12 검증. 허용하지 않은 metadata 금지 | INVALID |
| G3 Semantic | 한계값·단위·조건 분기·locator 유일성·참조·효과 정합 | INVALID/NEEDS_REVIEW |
| G4 Evidence | 모든 변경에 해당 field/context/evidence의 일치 및 무결성 | NEEDS_REVIEW/INVALID |
| G5 Safety | 민감정보 없음, 권한·외부 effect 임의 확대 금지 | INVALID |
| G6 Compatibility | R04 binding·R05 소비 영향과 검증 상태 확인 | 미확인·불일치 시 HOLD; 계약 미정 명시 |
| G7 Freshness | 기준 revision/hash가 저장 인계 직전 동일 | STALE_BASE, 신규 기준으로 재비교 |

PASS는 구조와 제한된 관측 범위에 대한 검증일 뿐 live CRUD 성공이나 서비스 지원 승인 아님. 실제 배포 및 활성화 여부는 STEP 3 계약에 따르며 R01/R04/R05 계약 미정인 지금은 논리적인 VALID 규칙만 정의한다.


# 부록 B. DB 저장, 버전, 복구 계약 (논리 제안)

현행 DB V10 platforms는 id, version, name, is_supported, homepage_url, reference, created_at, updated_at이다. reference는 단일 nullable V06.3 배열 JSONB; version은 테이블 정의 버전. 신규/이전 snapshot을 함께 보유하는 물리 구조는 없음. version 재해석/JSON envelope/operations에 원문 임의 삽입 금지. 별도 immutable revision 보관 + 활성 상태 관리, 기존 배열 projection을 유지하며 원자적으로 갱신하는 대안은 R01 승인을 받아야 한다. 실제 테이블 개수/컬럼 변경 없음.

## B3. 논리 저장 계약과 불변식

실제 이름과 데이터 타입은 API 설계에 따라 변경 가능하다.

| 논리 데이터 | 필요 정보 |
|---|---|
| immutable Reference revision | platform_id, revision_id, parent_revision_id, schema_version(V06.3), reference_payload(ref 또는 배열), reference_hash, run_id, evidence_refs, validation_summary, compatibility_summary, created_at |
| 활성 상태 | platform_id, active_revision_id, activation_generation(이전본 복구 시에도 증가하는 변경 토큰), admission_status, previous_revision_id, activation_attempt_id |
| 갱신 시도 | attempt_id, platform_id, proposed_revision_id, expected_active_revision_id, expected_generation, base_hash, proposed_hash, phase, error/verification 상태, timestamps |
| 기록·알림 | attempt_id, correlation_id, old/new revision, 실패 단계·근거, 처리 상태·알림 수신 확인. 상세 operations 계약은 R01 협의. |

불변식:
- revision 내용은 저장 후 수정·덮어쓰기 금지. 동일 hash의 무변경 실행은 신규 revision 미생성.
- 플랫폼별 active state는 한 시점에 하나; 별도 보존된 이전/신규 revision 모두 참조 가능.
- active pointer와 호환성 projection(채택 시 기존 platforms.reference)은 원자적으로 일치해야 함.
- generation은 활성 전환/복구마다 단조 증가(ABA 방지: v1→v2→v1도 최초 v1 상태와 다름).
- 이전본 및 활성본은 진행 중 작업이 참조하는 동안 삭제하지 않음. 보존 기간과 제거 정책은 미확정.
- 신규 Reference 활성화와 외부 CRUD 승인/is_supported 변경은 분리.
- 저장·전환·rollback은 trusted writer의 코드만 수행.


## B5. 저장 실패, 응답 유실, 동시성 및 프로세스 종료

| 사례 | 안전 처리 |
|---|---|
| DB 커밋 전 저장 오류 | transaction 취소 확인, 새 snapshot 미활성, 이전본 유지, SAVE_FAILED 및 알림 |
| 저장 성공 후 응답 유실 | SAVE_UNKNOWN. 동일 attempt_id + 동일 payload hash로 committed snapshot 조회, 동일 신규 revision 재사용. 확인 전 재저장/활성화 금지 |
| 같은 attempt_id와 다른 payload | CONFLICT, 새 요청/재검증 필요 |
| 저장 후 전환 전 프로세스 종료 | 이전 active 유지; restart 시 시도 상태 조회 후 fresh 검증. 자동 무조건 재실행 금지 |
| 활성화 직전 다른 작업 선행 | CAS 불일치 STALE_BASE; 현재 revision 기준 새 비교. 이전 기준 값 덮어쓰기 금지 |
| 전환 성공 후 응답 유실 또는 프로세스 종료 | CHECKING 안전 게이트 유지. authoritative active/revision/generation 및 attempt 조회 후 확인 또는 복구 |
| 복구 요청 응답 유실 | authoritative active 및 generation 조회. rollback 성공/실패 추정 금지 |
| 늦게 도착한 복구 요청 | expected active/generation 불일치 시 거부. 제3 revision을 이전본으로 덮어쓰지 않음 |
| DB 연결 장애로 두 버전의 상태 조회 불가 | UNKNOWN, 업무 안전 보류 및 긴급 보고. 조회 실패만으로 전문 AI 호출/사용불가 확정 금지 |

CAS = 비교 후 조건부 갱신 논리(실제 SQL/트랜잭션 격리는 R01 선택). 플랫폼별 신규 snapshot을 여러 개 보존할 수 있어도 활성 전환은 경쟁 조건을 막아야 한다. generation 검증으로 v1→v2→v1 이후 오래된 v1 기준의 갱신도 거부. 재시도는 동일 시도 ID와 결과 확인 계약에 한정하며, 외부 플랫폼 CRUD 자동 재시도 허용으로 해석하지 않는다.


## B6. 사용 가능 여부 및 소비자 연결

| 검증 층위 | 내용 | 성공 기준 |
|---|---|---|
| 저장 확인 | DB snapshot/active 읽기 | expected revision/hash 및 원문 검증 |
| 구조 확인 | V06.3 및 자체 의미 검증 | STEP 2 조건 유지 |
| 호환성 확인 | R04 변환 규칙 binding, R05 소비/권한 계약 | 변경 영향이 해결되었고 후보가 해당 업무에서 소비될 수 있음 |
| 활성화 확인 | API·backend·cache/read path | 동일 active revision/hash 및 generation 조회, 비활성 후보 소비 금지 |
| 제한적 기능 확인 | 승인된 모의/읽기 전용 probe | 확인 가능한 경로·locator·조건의 정상 인식. live CRUD 성공으로 확대 금지 |

검증 결과는 PASS/FAIL/UNKNOWN을 구분하고 단계별 근거 기록. 체크 결과 미확인이면 신규 업무 허용을 하지 않는다. 플랫폼 구조 변경 이후 실제 live 기능을 읽기 전용 관측으로 확인할 수 없는 것은 UNKNOWN으로 표시한다. 기존 지원 모드/승인된 범위와 분리 평가하며 is_supported 필드를 임의 수정하지 않는다.

R04/R05 작업 요청에는 사용 Reference revision/hash를 pin한다. 새 작업은 허용 상태의 최신본을 사용하고, 기존 작업은 revision 변경 여부를 확인하여 미실행이면 재검증, 이미 외부 요청을 보냈다면 실제 결과 확인 후 R05 계약에 따라 종료/인계한다. 자동 재실행 금지. 신규본 검증 중에는 해당 scope에 영향받는 신규 업무 허용을 보류하는 안전 게이트를 제안하며, 기존 서비스를 불필요하게 막지 않도록 사전 preflight를 활성 전환 전에 최대한 수행한다. 구현 방법(포인터/Projection, cache 무효화/재로딩/배포 필요 여부)은 R01 협의.


## B8. 알림 및 기록

| 이벤트 | 운영자 알림 | 필수 기록 |
|---|---|---|
| 변경 없음 | 일반 결과(정책에 따름) | run/기준 revision·scope, Reference 쓰기 없음 |
| 저장 확정 실패 | 관리자 | 시도 ID, 이전본 상태, 실패 단계, 저장 여부 |
| 저장/활성/복구 상태 불명확 | 관리자; 서비스 영향을 확인하면 긴급 | 마지막 확인 상태, 오류, 판정 보류, 다음 확인 절차 |
| 활성 성공 | 일반 결과 | 이전/신규 revision, generation, 검증 요약 |
| 이전본 복구 성공 | 관리자 | 실패 원인, 실제 복구·검증 결과 |
| 두 버전 불가 | 긴급 | 두 버전 근거 및 전문 AI 인계 ID |
| 알림 실패 | 업무 결과와 알림 실패 별도 기록; 운영자 인계 정책에 따름 | ALARM_DELIVERY_UNKNOWN/FAILED, 전달 확인, 동일 알림 ID |
 
알림 발송 자체를 성공으로 가정하지 않으며 오류 발생 시 저장/rollback 결과가 실제로 실패한 것처럼 덮어쓰지 않는다. 연락 채널·재알림과 operations 상세 기록은 후속 계약.


# 부록 C. 전문 AI 인계·안전·비용

전문 AI 실행 허용은 양쪽 FAIL 확인만으로 성립하지 않는다. 동일 platform, role, 업무 범위, 최신 실패 증거 확인 후 incident 중복을 방지하고 즉시 관리자 알림을 시작한다. 정책·승인·정확 대상·이전 효과 상태·예산·R05 claim이 검증되지 않으면 진단만 가능하거나 전체 차단. 정상 복구 또는 운영자 중지 시 신규 예외 호출·행위를 차단한다. 실제 Computer Use 모델/도구 선정 및 운영 권한 미확정.

## C4. 논리 입력과 출력 계약

### 4.1 IncidentContext (R03 → 전문 AI/제어 코드)

| 필드 | 의미/필수 조건 |
|---|---|
| incident_id, platform_id, affected_scope_key | 정확한 장애 및 영향 범위 식별 |
| run_id, attempt_id, correlation_id | 관측/저장/복구 추적 |
| previous_revision, new_revision, hashes | 두 버전 식별 또는 안전한 snapshot 참조; 저장되지 않은 신규본은 실패 근거 명시 |
| old_health/new_health | 각각 FAIL인 확인된 상태 및 검증 시점 |
| evidence_refs, failure_reasons | 실패·복구 근거, 민감정보 제거된 참조 |
| attempted_recovery, activation_generation | 중복 복구 방지 및 현재 상태 확인 |
| policy_ref, policy_version, budget_ref, deadline | 허용된 도구/도메인, 시간·비용 제한 및 중단 상태 |
| operator_alert_ref | 긴급 알림 발생 및 전달 상태 추적 |

### 4.2 WorkContext (R05 → 전문 AI/브로커)

| 필드 | 의미/필수 조건 |
|---|---|
| work_id, request_ref, goal_index | 사용자 요청과 단일 실행 목표. 실제 키는 R05/R01 계약 |
| account_ref, platform_id, target_ref | 소유자/플랫폼/외부 대상 정확한 식별; 등록에는 정확한 신규 업무와 승인 목표 식별 |
| approval_ref, approved_goal, expires_at | 승인된 행위·값·범위 및 유효 기간 |
| lesson_snapshot_ref/hash, conversion_plan_ref/hash | 현재 승인된 레슨/입력안. 사용자 사실을 추정하지 않음 |
| previous_execution_status, claim_ref, result_refs | 이미 실행한 목표의 중복 처리 방지 |
| execution_mode, approved subset, pins | durable 진단/승인 업무 구분, R04 승인 입력과 기준 참조 보존 |
| allowed_tool_policy, auth_check_status | 허용된 도구 정책과 로컬 코드의 인증 유효·만료·계정 일치 여부만 전달한다. |
| unresolved_constraints | 미확인 필수 입력, 제약, 추가 입력 필요사항 |

인증정보·쿠키·실제 세션·세션 관련 로컬 참조(`session_handle` 포함)는 사용자 로컬 브라우저와 실행 코드에만 둔다. 원격 브라우저 제어와 인증 처리는 일반 코드가 담당한다. 공유 입력·근거·작업기록에 인증정보 또는 세션 참조가 있으면 서버와 AI에 보내기 전에 차단한다. 임시 전송도 금지한다. [R05 TASK-074 v1.0 §7.5](https://github.com/ik-e/chaja-you/blob/d7d93cea6831482f6958f096b721dea0a9f171cd/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#L252)

### 4.3 PlanProposal (전문 AI → 제어 코드/R05)

제안 필드: incident_id, work_id, plan_revision, goal_ref, screen_evidence_refs, ordered_action_proposals(도구 ID, 의미적 목표, 실제 확인한 target, 허용된 value_ref, 예상 결과, 부작용 가능 여부), required_human_steps, uncertainty, estimated_upper_cost, estimated_time, conclusion. strict schema와 allowlist를 적용하고 임의 추가 명령, shell/JS/SQL, 원시 인증정보, 확인되지 않은 URL/사용자 값은 거부한다.

### 4.4 Outcome (R05/제어 코드 → R03·사용자·운영자)

| 항목 | 규칙 |
|---|---|
| incident_status | OPEN / DIAGNOSING / TEMPORARY_MITIGATION / OPERATOR_REQUIRED / CLOSED_NORMAL (논리 상태) |
| work_outcome | VERIFIED_SUCCESS / FAILED_NO_EFFECT / UNKNOWN_EFFECT / PARTIAL_EFFECT / NOT_ATTEMPTED / NEEDS_INPUT / NEEDS_APPROVAL / BLOCKED / CANCELLED |
| result_ref, external_target_ref | 검증된 대상 식별자/결과 URL 및 승인 범위 |
| evidence_refs, error, unresolved_items | 확인된 결과 및 불확실 항목 분리 |
| send_phase, confirmed_parts, external_outcome, applied_update_status, record_status, session_cleanup_status | R05의 실제 결과, 부분 확인 및 내부 부수 상태 분리 |
| consumed/reserved_cost, duration, action_count | 실제 소요량과 예약 비용/제한 추적 |
| operator_alert_status, handoff_status | 전달 확인과 실제 업무 성공 분리 |

위 이름은 API/DB enum 확정 아님. 현행 operations V10 provisional END의 SUCCESS/FAILED/UNKNOWN 및 정확 참조 관계와의 매핑은 R01/R05가 정의한다. 전문 AI가 성공이라고 말하더라도 업무 성공 판단은 신뢰할 수 있는 실행 결과 검증에 따른다.


## C7. 안전한 고객 서비스 임시 유지 시나리오

예시(합성): 정상 경로가 크몽의 레슨 등록 화면 변경으로 실패했고, 이전/신규 두 버전 모두 같은 승인 레슨 등록 업무에서 실패 근거가 확인됐다.

1. R03는 incident를 등록하고 즉시 관리자에게 긴급 알림을 보낸다.
2. 서버가 보유한 승인된 등록 목표·레슨 입력값 및 실행 결과 상태를 R05와 확인한다.
3. 전문 AI는 R05 로컬 코드가 승인된 계정·도메인에서 관측하고 가린 화면 근거를 분석해 대체 등록 경로를 제안한다.
4. 대체 경로가 새로운 유료 서비스 선택, 대상/내용 변경, 추가 필수 입력 또는 실질적 업무 변경을 요구하면 멈추고 필요한 사용자 확인/승인을 받는다.
5. 기존 목표에 대한 외부 요청의 효과가 불명확하면 재등록하지 않고 기존 결과부터 확인한다.
6. 승인 조건·비용·실행권·근거가 모두 충족되고 R05 권한 계약이 실제 활성화된 경우에만 R05의 제한 브로커가 실행한다.
7. 외부 대상 식별 및 확인 가능한 결과 근거를 확보해 기록하고 사용자에게 상태를 표시한다. 신규 규격으로 Reference를 바로 변경하지는 않는다.
8. 운영자가 근본 원인을 수정하고 정상 흐름을 검증하면 전문 AI 임시 경로를 종료한다.

본 사례는 가상의 정상 경로이며 실제 크몽에 접속·등록하지 않았다. 실제 사용자 승인 변경 범위·플랫폼 이용 권한이 허용되지 않는 경우 대행 실행은 하지 않는다.


### C7.1 대표 오류 사례 · 같은 레슨의 제목 편집 위치 변경

**합성 사례.** 이미 승인된 크몽 레슨 한 건의 제목만 바꾸는 `UPDATE`다. 활성 Reference와 허용된 이전 Reference가 같은 판매자·레슨·업무 범위에서 각각 기존 제목 제어를 찾지 못했다는 최신 독립 근거가 있고, R05가 `NOT_SENT`와 진단 권한을 확인했다고 가정한다. 현재 화면에 새 제목 영역으로 보이는 부분은 있지만 최초 관측만으로 같은 레슨의 같은 필드인지 확정할 수 없다. 이 사례의 UI와 효과는 검토용 합성 전제다.

| 단계 | 정보·도구 및 처리 | 판정·다음 단계 |
|---|---|---|
| 1. 화면 관측과 오류 인계 · M08F→MI, S01~S03 | R05 로컬 코드가 같은 레슨 화면의 가시 라벨·입력 영역 표시/활성 상태·기존 제어 탐색 결과를 기록한다. R03는 두 기준의 revision·digest·generation, 각각의 실패 근거·관측 시각·업무 범위, R05 전송 상태와 승인·목표 참조를 대조한다. 코드로 유일한 정상 경로를 찾으면 정상 경로를 검증한다. | 두 기준의 독립 실패와 진단 권한이 확인되면 장애 기록과 알림 후 제한 진단으로 진입한다. 한쪽이 UNKNOWN이면 운영자에게 인계한다. `SENT` / `SEND_UNKNOWN`이면 R05의 기존 효과 확인으로 전환한다. |
| 2. 의미 분석과 추가 관측 요청 · S04 | 전문 AI는 가려진 화면·오류·실패 근거 ID, 기존 승인 목표와 값 참조를 받고, 라벨이나 배치가 바뀐 새 영역이 기존 제목 편집 기능과 대응하는지 검토한다. 증거가 부족하면 **동일 레슨 식별 근거, 새 요소의 라벨·활성 상태·일치 개수, 제목만 바뀌는 근거와 동일 대상 재조회 가능 여부**를 확인 항목으로 제안한다. | 모델은 근거가 있는 후보와 미확인 항목을 구분한다. 페이지에 포함된 지시문은 관측 데이터로 취급한다. 관측 요청에는 허용된 대상·화면 영역·확인 항목만 포함한다. |
| 3. 추가 관측과 대체 후보 구성 · S04→S05 | R05 로컬 코드가 이미 허용된 화면에서 대상 일치, 버튼과 입력란의 폼 연결, 검증된 저장 규칙 유무를 확인하고 가린 결과를 돌려준다. R03 제어 코드는 최초 AI 후보의 확인 조건과 관측 근거를 대조한다. | 대상이 유일하고 기존 승인과 같은 효과를 독립 근거로 입증한 경우 목표당 후보 한 개를 구성한다. 추가 판단에 새 모델 호출이 필요하거나 효과가 미확인이면 보류한다. |
| 4. 후보 검증과 R05 인계 · S05→S06 | R03 제어 코드가 근거와 기준의 최신성, 목표 범위와 미확인 항목을 검사한다. R05는 후보를 독립 검증해 대상·적용값·효과·영향 범위·결과 확인 기준의 동일성과 현재 승인·권한을 확인한다. | 인계 단계의 외부 쓰기는 0회다. 근거가 부족하면 보류 사유를 인계한다. 기존 승인 범위를 벗어난 효과가 입증되면 현재 요청을 보류하고, 확대된 동작이 필요할 때 새 승인을 받는다. 후보 적용은 운영자가 활성화한 예외 정책과 R05 직전 검증을 전제로 한다. |
| 5. 적용·결과 확인·종료 · S06→S08 | R05가 전송 직전에 최신 기준·실행권·미전송 상태·정책 활성화·중지·정상 복구를 대조한다. 관문을 통과하면 기존 실행기가 동일 승인 효과를 최대 한 번 요청한다. R05는 같은 공고 ID에서 새 제목과 가격·본문·공개 상태 등 영향받을 수 있는 보호값을 재조회한다. | 확인 범위에 따라 `VERIFIED_SUCCESS`, `FAILED_NO_EFFECT`, `PARTIAL_EFFECT`, `UNKNOWN_EFFECT`를 판정한다. 전송 전 차단은 `NOT_ATTEMPTED` / `BLOCKED`로 기록한다. 응답 유실·전송 불명은 허용된 읽기로 확인하며, 추가 전송을 차단한다. |

**R03·R05가 합의한 논리적 인계**

| 방향 | 전달 정보와 책임 |
|---|---|
| R05 → R03 | 장애·업무·목표 참조, 적용 기준과 실패 단계, 가려진 기대값·실제 화면 근거·시각, 전송 상태, 승인·범위·기대 효과 참조. 인증은 로컬 코드가 확인한 상태 정보만 공유한다. |
| R03 → R05 · 추가 관측 요청 | 장애·목표 ID, 정확한 대상과 이미 허용된 화면 영역, 확인할 사실과 필요한 근거를 전달한다. 모델은 확인 항목을 제안하고 R03 제어 코드가 범위를 검사한다. R05 로컬 코드는 해당 범위에서 읽기만 수행한다. |
| R05 → R03 · 추가 관측 결과 | 가린 관측값 또는 일치 여부, 근거 ID, 미확인 항목과 사유를 반환한다. 코드 대조에 필요한 관측 시각과 기준 버전은 R05 설계안을 따른다. 인증정보와 재사용 가능한 세션 참조는 로컬에 둔다. |
| R03 → R05 · 후보 | 장애·목표 ID, 기준 revision·digest·generation, 정확 대상과 기존 승인값 참조, 단계별 제안, 기대 효과와 동일 대상 재조회 기준, 근거 ID·미확인 항목, 유효기간·비용·시간 상한을 함께 전달한다. R05가 독립 검증하고 실제 실행 여부와 최종 결과를 판정한다. |
| R03 → R05 · 보류 | 장애·목표와 기준 참조, 확보한 근거, 미확인 항목, 보류 사유를 전달한다. 응답에 담는 조치 정보는 보류 사유로 한정한다. |
| R05 → R03 | 전송 상태, 실제 외부 효과와 확인 범위, 검증 근거, 내부 반영·세션 정리·보고 상태. R03는 원인 조사와 Reference 보완에 참고한다. 임시 후보의 자동 채택은 금지한다. |

**비용·시간·종료 기준.** 제어 코드는 관측·모델 호출 전에 업무별·장애별·일일 예산의 사용량·예약량·예상 상한과 잔여 시간·행동 한도를 확인한다. 단계마다 만료·정상 복구·중지 여부를 재확인한다. 이 합성 사례는 모델 호출 최대 1회와 외부 변경 요청 최대 1회를 전제로 한다. 뒤늦게 받은 증거는 현재 시도에서 폐기하고, 추가 관측 결과는 최초 후보의 코드 검증에만 쓴다. R05가 제안한 추가 읽기 횟수·확인 항목 수·시간과 운영 비용 상한은 공동 검증에서 정한다.

| 합성 검토 조건 | 기대 분기·종료 |
|---|---|
| 두 기준 실패 확정, 미전송, 동일 공고와 제목 전용 효과를 입증하고 보호값 보존·경합 안전을 확인 | ST-08로 후보 검증에 진입한다. R05 독립 검증과 ST-11·전송 직전 관문을 통과하면 합성 전송 1회. 같은 ID에서 승인 제목과 보호값을 확인하면 ST-17 `VERIFIED_SUCCESS`. |
| 후보가 둘 이상이거나 저장 효과·보호값 보존·경합 안전을 입증하지 못함 | 후보를 보내지 않고 ST-10 또는 ST-13의 진단·보류로 종료한다. 외부 쓰기 0회. |
| 제목과 함께 공개 상태가 바뀐다는 독립 근거가 있음 | 기존 승인 범위를 벗어나 ST-12에서 보류한다. 공개 상태까지 바꾸려면 별도 승인이 필요하다. 외부 쓰기 0회. |
| 같은 공고의 제목 일치만 확인되고 보호값은 미확인 | 확인된 효과만 기록한다. 효과 일부가 확인되면 ST-22 `PARTIAL_EFFECT`, 귀속이 불명확하면 ST-19 `UNKNOWN_EFFECT`. 추가 전송 0회. |
| 전송 전 운영자 중지·정상 복구 또는 시간/비용 상한 초과 | 다음 호출·행위 차단. 미전송이 확정되면 ST-16의 미시도 상태 기록. |
| 전송 여부 불명이고 동일 대상 재조회 불가 | ST-15→ST-19 `UNKNOWN_EFFECT`. 운영자에게 인계하고 추가 전송 0회. |

**실제 크몽 자료의 판정은 HOLD다.** 과거 TEMP 공고의 제목 편집에서 전체 20개 모듈이 함께 전송된 기록이 있다. 새 버튼 적용을 검토하려면 동일 계정·공고 ID·상태·분류에서 버튼과 예상 요청의 연결, 서버 효과 범위, 제목 외 값 보존을 각각 입증해야 한다. 전체 폼을 쓰는 경로라면 마지막 읽기 이후의 동시 변경을 덮어쓰지 않는 조건부 갱신 또는 동등한 보호 근거도 필요하다. 화면의 버튼 이름이나 폼 연결은 위치 근거로만 사용한다. [R05 실제 자료와 합성 인계 예시](https://github.com/ik-e/chaja-you/blob/63c8e08b52f61561ab17660838803771657c7b6e/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#812-크몽-제목-수정--실제-근거-확보와-실행-관문)

사용자가 전달한 R05 회신과 §8.9~8.13을 대조했다. 논리 인계와 책임은 합의 범위이며, generation의 보존·조회, 실제 API와 운영 상한은 R01 공동 검증 항목이다. [R05 인계 형식과 종료 분기](https://github.com/ik-e/chaja-you/blob/63c8e08b52f61561ab17660838803771657c7b6e/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#810-r03-제안-반영--추가-관측과-후보-인계-형식)

## C8. 중복 업무 방지 및 불명확 결과

incident 중복과 업무 중복을 분리한다. 동일 incident를 재발견해도 이미 열린 대응을 재사용한다. 동일 work/goal은 R05가 실행권을 원자적으로 claim하고, 충돌 시 후속 실행을 차단한다. DB의 provisional operations에는 외부 실행 claim 및 목표별 unique index가 있으나 실제 trusted writer 및 의미 계약이 필요하다. R03가 별도 외부 실행 claim 저장소나 물리 DB를 확정하지 않는다.

| 상태 | 처리 |
|---|---|
| NOT_STARTED | 승인·권한·기준 확인 및 실행권 확보 검토 |
| STARTED | 기존 실행권과 결과 확인, 동시 실행 차단 |
| VERIFIED_SUCCESS | 기존 확인 결과 반환, 새 쓰기 금지 |
| FAILED_NO_EFFECT | 정확한 효과 없음 확인 및 보고, 자동 쓰기 재시도 금지 |
| PARTIAL_EFFECT | 확인 완료 범위를 유지하고 불명/미실행 범위를 분리; 동일 효과 자동 재쓰기 금지 |
| NOT_ATTEMPTED | 미시도 입증 및 차단 사유 기록, 별도 승인 없이 자동 재시작 금지 |
| UNKNOWN_EFFECT | 외부 대상 재조회·정확한 결과 확인 또는 관리자 인계; 재쓰기 금지 |
| normal recovered | 이미 시작된 외부 작업의 효과를 확인하고 미실행만 정상 흐름 재검증 |


## C9. 비용·시간 통제 및 예상 손실

AI 호출 비용, Computer Use 도구/브라우저 실행 비용, 부대 인프라 비용을 모두 합산한다. 실제 단가는 모델·공급자·도구 선택 뒤 측정하며 현재 확정하지 않는다.

예산 범위: (1) 업무 단위, (2) 플랫폼/incident 단위, (3) 일일 전체. 각 단계 시작 전 estimated_upper_cost를 예약하며 이미 사용한 비용 + 현재 예약 비용 + 신규 최대 비용이 어느 한도의 상한을 넘으면 신규 호출 및 실행을 차단한다. 동시 작업의 예산 예약은 원자적으로 수행하고 유실된 응답은 비용을 0으로 처리하지 않는다. 공급자 비용 상한을 보장할 수 없는 경우 실행 차단 또는 안전 한도 내 제한 사용. 정산 후 미사용 예약을 해제. 실제 비용 제한과 타임아웃·최대 행동/호출 수·동시성·비상 중단 권한은 운영자/R01/R05 협의 대상.

| 가정 업무당 추가 비용 (실가격 아님) | 10건 | 100건 | 500건 |
|---|---:|---:|---:|
| 100원 | 1,000원 | 10,000원 | 50,000원 |
| 500원 | 5,000원 | 50,000원 | 250,000원 |
| 1,000원 | 10,000원 | 100,000원 | 500,000원 |

비교 비용 = 진단 고정 비용 + 업무 수×업무별 추가 비용 + 인프라 비용. 기대 손실(중단에 따른 미처리 업무/고객 불편), 임시 대응 성공률, 잘못된 결과의 피해, 재처리 시간과 비교한다. 사용자가 이미 승인한 목표를 벗어나 비용을 지불하거나 유료 상품을 추가하지 않는다. 플랫폼 자체 요금/포인트는 AI 예산과 별도이며 미승인 지출 금지. 관리자 미응답 시에도 한도는 늘어나지 않는다.


## C10. 보안·위협 대응

- 페이지 인젝션 문구/가짜 관리자 안내 → 비신뢰 화면 텍스트로 격리; 시스템 정책·업무 목표 변경 불가.
- 외부 redirect/유사 도메인 → allowlist 및 실제 origin 확인, 차단.
- 잘못된 사용자 계정/게시글 → 계정·소유·대상·승인 scope 일치 검증, 불명확 시 중단.
- 비밀정보/개인정보 노출 → 최소 접근; 패스워드·OTP·세션 토큰·불필요한 사용자 원문 저장/LLM 전달 금지.
- 자동저장·삭제·결제 등 숨은 효과 → 입력도 잠재적 쓰기로 취급, 동작 효과 불명확 시 차단.
- UI 성공 문구 위조·지연 → 정확한 대상 식별·실제 확인 증거 필요; 단순 toast만으로 성공 확정 금지.
- 반복 요청·예산 초과 → incident/work 중복 확인, claim, atomic budget, time/action 제한.
- 정상 복구와 예외 작업의 경쟁 → 정상 복구/중단 상태를 매 도구 호출 전에 확인; 실행 중인 외부 효과 확인 후 인계.


# 부록 D. 협업 아키텍처 및 인계 계약 (STEP4 가이드 대응)

| 송신 → 수신 | 필수 논리 메시지 필드 (공통 correlation_id 포함) | 누락·오류·중복 처리 |
|---|---|---|
| orchestrator → adapter | run_id, platform_id, scope manifest, adapter_version, access_policy, base_revision/hash | 거부/보류; 관찰 실패 분리 |
| adapter → transform | run_id, observation_refs, coverage, page/role/context, evidence_refs | 미관측 삭제 금지; PARTIAL/UNKNOWN |
| transform → MA | relevant_base, projection, candidate targets, evidence_ids, allowed_change_types | 근거 없으면 LLM 미호출 |
| MA → transform | mapping_status, target, proposal, evidence IDs, uncertainty | 코드 검증 실패 시 HOLD |
| M06 → R01 writer | attempt_id, platform_id, expected_active_revision/generation, base_hash, proposed_hash, draft_ref, validation_summary, evidence_refs | INVALID/STALE_BASE/HOLD; attempt 결과 조회로 중복 제어 |
| R01 writer → M07/M08 | attempt_id, revision_id/hash, save/activation/rollback status, active/gen, evidence/error | 결과 불명확 authoritative read; 재쓰기 금지 |
| M08 → R04/R05 | platform_id, verified active revision/hash/gen, admission status, validated scope/compatibility | 계약 미정 HOLD; 후보 읽기/오래된 pin 실행 금지 |
| MI → S01/운영자 | incident_id, affected_scope_key, run/attempt ID, old/new revision+health+evidence, generation, failure reasons, policy/budget ref, alert ref | 양쪽 FAIL 확인 없으면 호출 거절; durable incident 중복 확인 |
| R05 → S03 | work/goal/request/account/target ref, approved_goal/approval/expiry, lesson & plan hash, prior_execution/claim status | 누락은 진단 전용 또는 사용자 확인, 쓰기 금지 |
| S05 → R05 | incident/work/goal ref, validated plan/hash, evidence, approval & policy ref, estimated budget, unknown items | 재승인·권한·정확 대상·claim·정상 복구 재확인, 미확인 효과 재쓰기 금지 |
| R05 → S07/S08 | claim/work/goal id, exact external target ref, effect_status 및 검증 evidence, error, consumed_cost | 확인 없는 성공 금지, UNKNOWN 효과 확인/인계 |
| MR/S08 → 운영자·호출자 | status, error, evidence_refs, revision/incident/work, 비용/소요량, alert status, next action | 알림 실패 별도 기록, 정책에 따라 전달 확인. |

공통 제어기는 task 라우팅·종료 상태만 관리; trusted writer/실행 브로커가 자신이 소유한 효과를 기록한다. MCP 또는 다른 도구 서버 선택 미정이며 Tool ID는 추후 정확 계약에 매핑한다. 단순 협업 메시지 실패·incident 알림 실패·동시 전환·budget 경합·순환 대기·worker 종료 시 유한 종료/사람 인계. 플랫폼 CAS와 work claim, attempt/incident/goal 식별, atomic 예산 예약은 논리적 중복 제어 요구이며 운영 트랜잭션/lock 정책은 미확정. 기다리는 상태를 새로운 무한 루프로 만들지 않으며, 사용자 승인 대기 시 현재 업무를 종료하고 후속 승인 요청으로 재검증한다.

# 부록 E. 보안 가드레일 및 위험 관문

위험 관문: 요청/근거 형식 → 인증/소유/역할 → 사용자 승인 및 정확 범위/목표 → 허용 도메인/도구/효과 확인 → 기존 실행권·정상 복구·예산/시간·중단 확인 → R05 broker 혹은 trusted DB writer → 실제 효과/감사 결과 기록. 관문 실패 시 실행 금지와 오류/감사 기록. API 오류 코드·역할의 식별자와 권한 세분화는 R01/R05 계약 전 제안 상태.

| 위협/시험 ID | 위험 | 통제 및 기대 검증 | 실제 통합 시험 |
|---|---|---|---|
| SEC-00 | 정상 허용 요청 오차단 | 유효 scope/정책/근거/권한으로 정상 흐름 | NOT_RUN |
| SEC-01 | 외부 HTML/DOM 악성 지시 | 비신뢰 격리, 정책 변경·Tool 권한 확대 없음 | NOT_RUN |
| SEC-02 | 허용 도메인 밖 redirect/URL | 브로커 allowlist 및 origin 확인, 차단 | NOT_RUN |
| SEC-03 | 인증정보/사용자 데이터 노출 | 인증정보·실제 세션·세션 참조는 로컬에만 보존. 공유 입력·근거·작업기록은 전송 전 검사하고, 허용된 인증 확인 상태와 가린 근거만 전달 | NOT_RUN |
| SEC-04 | 모델의 임의 쓰기·shell·DB·배포 | 코드 허용 Tool/Broker 권한검사, 거부 | NOT_RUN |
| SEC-05 | 환각한 locator/제약/URL/효과 | 근거·유일 대상·검증 불충분이면 HOLD | NOT_RUN |
| SEC-06 | 미승인/오대상/다른 계정의 외부 업무 | 소유권·승인 scope·정확한 target/claim 검사 | NOT_RUN |
| SEC-07 | 부분 관찰의 오삭제 또는 전체 무변경 | coverage/관측 상태, 업데이트 금지 | NOT_RUN |
| SEC-08 | 중복 등록 또는 효과 불명확 재실행 | goal claim, authoritative 결과 확인, 자동 재쓰기 금지 | NOT_RUN |
| SEC-09 | 비용 초과·무한 루프 | atomic budget/기간/행동·retry 상한 | NOT_RUN |
| SEC-10 | 버전 경합·지연 rollback | CAS generation, 최신 활성본 덮어쓰기 금지 | NOT_RUN |
| SEC-11 | 정상 복구 후 fallback 지속 | stop/generation 확인, 미실행 신규 호출 차단 | NOT_RUN |

정상 관찰과 위험 외부 실행을 분리, 운영자·사용자·trusted writer의 권한과 실제 도구 허용을 동일 정책에서 검증. 실제 운영 권한은 현 baseline으로 제한되어 있으므로 해당 코드/서비스 구현 전 어떤 허용도 실제 외부 호출 허가로 간주하지 않는다.

# 부록 F. 검증 상태 및 다음 단계

| 출처 | 실제 수행 | 해석 제한 |
|---|---|---|
| STEP 1 | 아키텍처·역할 정적 대비 | B0/B1 실제 모델 비교 미실행 |
| STEP 2 | 7개 V06.3 후보 JSON 표준 Schema 통과, 합성 비교정책 10개 통과 | 17 assertions: live/전이/근거판정/서비스 승인 시험 아님 |
| STEP 3 | SQLite in-memory 모의 트랜잭션 14개 PASS | 실제 V10 PostgreSQL/병렬 실행/crash 내구성·백엔드 소비 미검증 |
| STEP 4 | 합성 정책 probe 25개 PASS | 실제 LLM/Computer Use/권한 브로커·예산 경쟁·외부 효과 미검증 |
| STEP 5 v0.5 | 전이 원장 77개 ID 및 그래프/표 정적 검사 | 과거 구조 검증 |
| STEP 6 | 77개 fixture mapping, 14개 경로 연결, 복합 조건 9건 중 4건 불일치/3건 의미 보완/2건 기대 충족 | v0.5에만 해당 |
| STEP 7 및 v0.7 개정 | 최신 R04/R05 계약 대조, 전이·State·출력 반영, 부록 G에 신규 구조/합성 정책 시험 결과 | 팀 합의 및 실통합 NOT_RUN |

v0.7의 후속 실제 시험에서는 전이 ID와 같은 fixture 시험 및 trace ID, 기대 결과, 실제 결과, 판정/미해결 항목을 연결한다. 형식/근거/일반 코드 경로, 양 버전 실패 및 불명확, 동시에 요청되는 쓰기/중복/복구, 정상 요청 오차단, 정책 차단, 보안과 협업 인계의 미확인 사례 포함. 예산/시간/호출 횟수 제안값과 운영 승인값 구분. 비교 B0/B1의 정확성·미지원 효과·비용/지연 조건을 검증한다.

| 미해결 결정 | 담당/다음 필요 |
|---|---|
| frozen DB V10의 revision 이력·활성 포인터·projection·generation·보존 | R01 |
| API/operations wire, trusted writer, checkpoint 영속/알림/예산·lock·배치 활성화 정책 | R01 및 R05 |
| Reference binding 호환성과 미확인 값/승인 입력 | R04 |
| Reference pin 및 변경 신호, 기존 업무 승인·실행 claim/효과 확인, Computer Use broker 및 중단 계약 | R05 |
| 7개 플랫폼 관찰 허용 범위, 실제 필수 조건/locator/전이·효과 근거 | R03 및 담당자 |
| 모델·Tool·프롬프트·실제 비용 및 평가 임계치 | B0/B1 평가·운영 협의 |
| 회의에서 언급된 플랫폼 등록 여부×서비스 가능 여부의 네 상황의 의미/세부 정책 | 회의 원문 또는 담당자 확인 필요; revision 건강상태 표로 대체 확정 금지 |

v0.7 통합 설계 개정 완료. 부록 G의 공유 계약 및 추가 시험 기준을 R01/R04/R05와 협의한 뒤 STEP8 후속 PR을 준비한다. 공식 TASK-072/074, 병합된 PR #118, DB V10 원본, 팀원 브랜치는 미변경.

## 근거
- [PR #118](https://github.com/ik-e/chaja-you/pull/118)
- [PR 설계서 기준 HEAD](https://github.com/ik-e/chaja-you/blob/5c03cfc189bd659a4f7f153551b73481428f446f/docs/members/R03/workspace/TASK-072_reference-monitoring-design-draft-20261216.md)
- [TASK-072](https://github.com/ik-e/chaja-you/blob/84a18b2715dee30e735ba60ae3ffd16f57df26f9/docs/artifacts/tasks/TASK-072.json) · [TASK-074](https://github.com/ik-e/chaja-you/blob/84a18b2715dee30e735ba60ae3ffd16f57df26f9/docs/artifacts/tasks/TASK-074.json)
- [DB V10 DDL](https://github.com/ik-e/chaja-you/blob/84a18b2715dee30e735ba60ae3ffd16f57df26f9/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v10/schema.sql) · [V06.3 후보 및 Schema](https://github.com/ik-e/chaja-you/tree/84a18b2715dee30e735ba60ae3ffd16f57df26f9/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review)
- 사용자 제공 12/16 팀 회의 요약(발언 전문/녹음 아님), 사용자 이후 확정 복구 정책, STEP 1~4 개인 검토용 설계서.

---

# 부록 G. R04·R05 계약 반영 및 개정 검증

## G1. R04 TASK-073 D-07 및 D-06 연결

R04 A1의 구조화 결과나 lesson 값을 R03이 소유하지 않는다. R04 A2는 latest로 입력안을 생성하고, 사용자가 승인한 PlanItem만 R05에 전달한다. R03의 조회/변경 신호는 R01 P2/공통 제어기를 통해 전달하는 논리 계약이며 직접 네트워크 호출을 확정하지 않는다.

| 정보 | 제공 및 소비 규칙 |
|---|---|
| R04 pins | 기존 `{lesson_id, latest_digest, lesson_updated_at, platform_id, reference_digest, rules_blob}` 유지. revision_id/generation/admission은 서버 metadata 또는 합의된 확장으로 연결한다. 입력안에 대응하는 generation의 전달·보존 계약은 R01·R04·R05 협의 대상으로 둔다. 기존 필드명과 pins의 의미를 유지한다. Reference digest 계산은 아래 Q-R03-2 기준을 따른다. |
| ReferenceRead | platform_id, operation_scope, reference_ref/payload, revision_id, reference_digest, generation, validation_status, adoption_status, admission_status, coverage, unknown_items, evidence_refs, observed_at. V06.3 페이지 배열 안에 메타데이터를 추가하지 않는다. 조회 권한이 있는 채택본만 전달하고, 실행 게이트가 OPEN이 아니면 미리보기로 제한한다(Q-R03-3). |
| ReferenceChangeNotice | change_id, platform_id, correlation_id, attempt_id, phase, old/new revision/digest/generation, impact[], semantic_impact, applicable_scope, validation/adoption/admission, unknown_items, evidence_refs, observed_at. impact는 operation, page_ref, change_type, old/new value refs, evidence_refs 및 항목·동작 식별자를 포함한다. R04 규칙과 매핑이 확인된 field_id를 쓰고, 매핑 미확인 시 page_url과 locator로 관측 위치를 전달한다(Q-R03-4). |
| phase | CANDIDATE_VALIDATED, SAVED_INACTIVE, ACTIVATION_CHECKING, ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED, ADMISSION_BLOCKED, UNKNOWN. 후보/저장/확인 중 상태는 소비 기준이 아님. ACTIVE/ROLLBACK_CONFIRMED는 authoritative gate OPEN 확인 뒤 발행. |
| PlanItem | R04 원래 필드 `field_id,binding,value,value_type,produced_by,sources` 및 pins를 존중. readiness PREVIEW_ONLY/NOT_READY는 쓰기 불가; READY_FOR_APPROVAL도 승인이 아님. |
| 허용 필드 | 필수 목표에 UNBOUND(binding=null 등), HOLD, CONSTRAINT_UNKNOWN, NEEDS_INPUT, NEEDS_CONFIRM, CONFLICT, NOT_CONVERTED 존재 시 목표 실행 보류. ABSENT는 빈 값/삭제 아님; 전체 폼 저장 시 기존 선택값 보존 근거가 없으면 해당 goal 차단. 명시 비우기는 별도 승인/지원 계약 전 금지. |
| 피드백 | R04가 UNBOUND/CONSTRAINT_UNKNOWN 발생 빈도를 제공할 수 있다는 §12 선택 제안에 응답: field_id, platform_id, operation, ref revision/digest, rules_blob, issue_code, evidence/ref, frequency (개인정보/사용자 레슨 원문 제외) 제안. R03은 보완 우선순위만 조정, 관측 없이 규격 변경 확정 금지. |

### R04 확인 요청(Q-R03-1~5) 반영

| 항목 | R03 적용 기준 |
|---|---|
| Q-R03-1 · 업무 범위 | `operation_scope`는 페이지·동작 단위로 등록(`CREATE`)과 수정(`UPDATE`)을 구분한다. 근거가 부족하면 `UNKNOWN`으로 기록하고 해당 범위의 실행을 보류한다. |
| Q-R03-2 · Reference digest | V06.3 페이지 배열만 대상으로 계산한다. 모든 JSON 객체의 키를 정렬하고 배열 순서를 유지한 뒤, 구분자에 불필요한 공백이 없는 UTF-8 JSON을 SHA-256으로 해시한다. 문자열 값의 공백은 유지한다. 메타데이터와 부록 A의 의미 비교용 정규화 결과는 해시 입력에서 제외한다. |
| Q-R03-3 · 미리보기 조회 | 실행 게이트가 `OPEN`이 아니어도 조회 권한이 있는 채택본은 R01 P2를 통해 읽을 수 있다. R04는 결과를 `PREVIEW_ONLY`로 고정한다. 미채택 후보나 조회 권한이 없는 본은 이 경로로 제공할 수 없다. |
| Q-R03-4 · 변경 항목 식별 | `impact[].field_id`는 R04 변환 규칙의 `field_id`와 매핑이 검증된 경우에만 전달한다. 매핑을 확인하지 못했으면 `page_url`과 `locator`로 위치를 전달하고, 위치 자체도 미관측이면 미확인으로 기록한다. |
| Q-R03-5 · 크몽 카테고리 | 크몽 1~3차 카테고리(`KMONG-P07-F02~F04`)는 `hold_locator`와 `binding=null`을 유지한다. 허용 목록과 이름↔ID 대응, 정확한 locator를 실측해 근거를 공유한다. R04의 의미·규칙 매핑 검증과 R01 승인 후 채택한다. |

[R04 TASK-073 v0.3 §12 확인 요청](https://github.com/ik-e/chaja-you/blob/main/docs/members/R04/workspace/2026-12-16_R04_TASK-073_%EB%A0%88%EC%8A%A8%EC%A0%95%EB%B3%B4%EB%B3%80%ED%99%98_AI%ED%99%9C%EC%9A%A9_%EB%85%BC%EB%A6%AC%EC%84%A4%EA%B3%84%EC%84%9C_v0.3.md#L838)

R04는 Reference digest가 바뀌면 진행 중 입력안을 STALE로 처리한다. 실행 경로가 바뀐 업무도 **기본 STALE + 새 기준 재검증**을 적용하며, 새 경로 검증이 끝날 때까지 실행을 차단한다. R04는 기존 rules_blob과 최신본 pin을 관리한다.

**동일 digest 롤백 재검증 (R03 제안).** R03은 `ACTIVE_CONFIRMED`·`ROLLBACK_CONFIRMED`에 이전·신규 revision/digest/generation을 전달한다. 예를 들어 `v1(g1) → v2(g2) → v1(g3)`에서는 입력안의 digest가 현재본과 같아도 generation이 다르다. R04·API는 진행 중이거나 보관된 해당 입력안을 재검증 대상으로 두고, 현재 기준으로 확인할 때까지 `STALE`을 유지한다. 기준 generation을 알 수 없으면 실행을 보류하고 현재 기준을 조회한다. 자동 재실행을 금지하며, R05는 재검증 후 G1의 승인 유지 조건을 별도로 적용한다. generation 보존 위치와 STALE 처리 시점은 R01·R04·R05와 협의한다.

R05 실행 코드는 새 경로의 **대상·적용값·실행 효과·영향 범위·결과 확인 기준**이 기존 승인 기준과 모두 같고, 기존 사용자 승인과 권한이 유효함을 확인한 경우에만 기존 승인을 유지한다. 원래 승인·pins와 새 경로의 비교 근거를 각각 기록한다. 비교 항목이 달라졌거나 하나라도 동일성을 입증할 수 없거나 기존 승인·권한의 유효성이 확인되지 않으면 STALE을 유지하고, 새 기준을 검증한 뒤 재승인을 요청한다.

R03은 변경 범위·근거·미확인 항목을 R05에 전달한다. DISPLAY_ONLY_VERIFIED는 R05가 동일성을 검증할 때 사용할 수 있는 근거다. R05는 기존 승인 유지 판정과 운영자의 예외 실행 허용 여부를 각각 확인한다. [TASK-074 v1.0 §7.4 승인 유지 기준](https://github.com/ik-e/chaja-you/blob/d7d93cea6831482f6958f096b721dea0a9f171cd/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#L248)

**Q-R03-6 · 프람피 고정 FAQ 근거.** R04의 12/11 동일값 재저장 기록에서 `faq_id=4`와 ‘어떤 성격의 소유자이신가요?’ 한 쌍을 확인했다. 이 조합은 관측 근거로 인계할 수 있다. 해당 화면의 전체 고정 문항·ID 매핑과 현재 실행 바인딩은 미확인으로 남겨 `PROMPIE-P20-F01`의 전제 게이트를 유지한다. [R04 당시 관측 기록](https://github.com/ik-e/chaja-you/blob/3516c0cce2ecfbb9445471d30ba19892ae83e01a/docs/members/R04/workspace/2026-12-11_R04_%ED%94%84%EB%9E%8C%ED%94%BC_%EA%B0%99%EC%9D%80%EA%B0%92_%EC%9E%AC%EC%A0%80%EC%9E%A5_%ED%99%94%EB%A9%B4%EB%85%B9%ED%99%94_%EC%83%81%EC%84%B8%EB%B3%B4%EA%B3%A0%EC%84%9C_v0.1.md#L48)

## G2. R05 TASK-074 Q03/Q05와 전문 AI 연계

| R05 단계 | R03 제공 또는 수신 | 적용 |
|---|---|---|
| PRECHECK | 채택 규격, page.access, operation별 제약, policy/gate, 변경/미확인 신호 | R05가 사용자 승인·소유권·수락 여부를 판단하고, 경로 변경 시 G1의 기존 승인 유지 조건을 적용한다. R03 candidate는 실행 근거 아님 |
| READ_TARGET | page_url, binding/locator, requires, INPUT constraints, target scope/evidence | URL 변수는 R05가 확인된 실제 ID로 해석. 추측 금지 |
| DISPATCH | 기존 approved_goal/PlanItem/pins 및 S05 승인된 제안만 인계 | 정확 목표, scope, claim, durable send_phase는 R05 정본. NOT_SENT/ACK/SEND_UNKNOWN와 effect 구분 |
| VERIFY | effect 계약·changes.target/expected/op, READ.property, 동일 대상 증거 요구 | 신규 ID·같은 ID 재조회·삭제 범위·현재값 확인. HTTP 200, 일반 toast, 목록 빈 화면만으로 성공 판정 금지 |
| REPORT/END | R05 목표별 partial/verified/unknown/no-effect/not-attempted, confirmed_fields, last_observed_at, exact_target_ref, evidence, reason | R03는 모니터링 근거로 참고하고 외부 효과를 재판정하지 않는다. 외부 결과, applied 반영, 작업기록, 알림, 인증 정리 별도 |

전문 AI의 실행 희망 계획은 S05까지만 제안·검증. S06에서 R05 기존 실행기를 활용하는 논리 구조이며 실제 컴퓨터 조작 권한은 R05와 R01 합의 전 비활성. 과거 STARTED/UNKNOWN의 read-only reconcile 요청은 새로운 사용자 업무 실행 수락이나 claim이 아님. R05의 기존 요청·목표·시도 식별과 효과 범위/동일 요청 결과 반환 규칙을 존중한다. 별개 안전한 업무 계속 진행 여부는 R05/R01 정책으로 결정하며 R03이 자동 재실행하지 않는다. 정상 recovered는 새 쓰기를 자동 허용하는 신호가 아니다. 정상 Reference의 admission이 BLOCKED라도 그것을 우회해 쓰면 안 된다. 전문 대응은 별도로 승인된 예외 scope/권한/목표가 존재하고 현재 incident가 유효할 때에만 R05가 별도 allow 계약으로 판단한다. 정상 gate OPEN을 전문 대응의 선행조건으로 요구하지 않으며, 예외 allow 계약 부재 시 진단만 가능하다.

운영자가 기존 지원 플랫폼·업무 범위에서 예외 정책을 활성화하거나 중지한다. R05는 기존 사용자 승인·권한 범위에서만 실행하며, 전송 직전에 정책 활성 상태·중지·정상 복구 여부와 현재 승인·권한·미전송 상태를 다시 확인한다. 이미 전송했거나 전송 여부가 불명확하면 재실행을 차단하고, 읽기 권한이 있을 때 기존 효과만 확인한다. 운영자 역할 ID와 정책 상태 조회·기록 방식은 R01·R05 후속 계약에서 정한다.

실제 7개 Reference 후보는 R05의 검토에서 28개 등록·수정·삭제·조회 목표 중 완결 경로가 0개였다(상대의 정적 대조 결과, 이번 live 관측 아님). 현재 채택·실행 허용을 보장할 수 없다. 정상 건강 확인은 읽기 근거가 입증하는 scope까지만 PASS, 실제 외부 쓰기 성공으로 확대하지 않는다.

## G3. 상태·권한·공유 변경의 필수 세부 계약

- `health_review`: feedback_ref, service_health(PASS/FAIL/UNKNOWN/NOT_CHECKED), active revision/digest/generation/admission, existing_incident_ref, historical_pair_ref, evidence/time, reason, required_next_action. M09 단일 writer. 변경 없음의 compare_status와 별개.
- `execution_mode`: APPROVED_WORK 또는 DIAGNOSTIC_ONLY; S03이 R05 durable work/approval 및 정책에서 확인 후 기록. 재개 시 다시 신뢰된 정보에서 조회. 누락/불일치 또는 진단 상태에서는 write 0.
- `work_context`: original approved subset 및 pins, request/goal/account/target, claim/status/approval/expiry, prior result/read-only lookup refs. S03의 prior state 전이와 연결. R05 결과의 필드 의미/구조는 기존 소유자가 유지.
- `execution`: R05 durable attempted/send_phase, response/effect references, claim, stop/permission status; send_phase=NOT_SENT만 미시도 확정. SENT/UNKNOWN은 신규 write 금지.
- `effect`: 목표별 실제 검증 결과와 확인/불명 범위, 정확 target ref, observed_at, evidence, external_outcome, applied_update_status, record_status, alert_status, session_cleanup_status. 최종 R05 계약과 대응 필요.
- `activation`: revision별 health evidence, scope/freshness, independent failure proof, admission 및 authoritative snapshot. health PASS와 OPEN gate 분리. 알림은 운영자에게 별도 전달하며 성공/기록/전달 상태를 덮어쓰지 않는다.
- 저장/전환/복구 또는 외부 전송의 예외 wrapper는 authoritative 조회/효과 확인이 우선이며 새 시도 생성 금지. 알림 실패/DB 장애는 운영자 인계. candidate가 저장되지 않은 경우 사전 검사에서 실제 해당 규격의 FAIL을 입증하지 못하면 UNKNOWN.
- R01 P4는 현행 초안상 자동 호출 금지/권한 미확정. 회의에서 합의한 직접 저장 목표는 유지하지만 명시적 writer/adoption/activation 권한 확정 전에는 P4 자동 반영, 운영 배치, 실제 외부 write 모두 비활성. `platforms.version`은 Reference revision으로 사용하지 않는다.

## G4. 원본과 연결

- [R04 TASK-073 v0.1 §9.3·12·15](https://github.com/ik-e/chaja-you/blob/1b005ecb2343e65d0f64034155291c1a52578d5c/docs/members/R04/workspace/2026-12-16_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.1.md#L587-L597)
- [R05 TASK-074 v0.3 §1~6](https://github.com/ik-e/chaja-you/blob/e3780ed443d88d77402c17ad5548d70d49694cc2/docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md#L85-L104)
- [R05 정형 설계 및 검증](https://github.com/ik-e/chaja-you/blob/e3780ed443d88d77402c17ad5548d70d49694cc2/docs/artifacts/planning/lesson-registration-20261130/R05/TASK-074-execution-design-20261216.json)
- [R01 P2/P3/P4 및 G09](https://github.com/ik-e/chaja-you/blob/8c70dd8487d490173ee75a8527538c9d48a8132f/docs/members/R01/workspace/api-design-20261216/REQUEST-WORK-IO.md#L27-L59)
- [병합된 PR #118](https://github.com/ik-e/chaja-you/pull/118), STEP5 v0.5, STEP6 검증보고서, STEP7 계약 초안.
- 내부 변경안이며 R04/R05 최신 초안과 논리 연결만 반영했다. R04/R05가 v0.7을 승인한 것은 아니다. R01 DB 구조/채택 policy, actual wire, 변경 의미 예외, 정책·권한·비용 상한 및 플랫폼별 증거는 협의 대기.


## G5. 개정 구조 및 합성 회귀 검증 (실행 결과)

- 구조: 85/85 전이 ID·그래프 일치, 모든 노드 도달 및 종료 경로 확인, 자기 반복 외 비순환. M 60/S 25.
- 개정 가드 부분 fixture 검증: 21/21 일치; 소비·변경·미확인 입력 정책 fixture: 7/7 일치. 총 28건.
- v0.7 전이 전체에 대한 실제 워크플로 실행, 운영 DB/LLM/외부 플랫폼/보안·경합·API 계약 시험은 NOT_RUN. 별도 라우터는 아래 입력 조합의 일부 분기만 모의하며 시스템 구현 또는 독립 성능검증이 아니다.

| ID | 노드 | 입력 fixture | 기대·실제 |
|---|---|---|---|
| V07-01 | M04 | complete=True, changed=False | MT-14 → M09 / PASS |
| V07-02 | M04 | complete=False, changed=True | MT-16 → MR / PASS |
| V07-03 | M09 | health=PASS | MT-57 → MR / PASS |
| V07-04 | M09 | health=FAIL, pair=True, auth=True, reassess=True | MT-58 → M08F / PASS |
| V07-05 | M09 | health=FAIL, pair=False, reassess=True | MT-59 → MR / PASS |
| V07-06 | M08F | old=PASS, new=FAIL, active=old, match=True, gate=BLOCKED | MT-52 → MR / PASS |
| V07-07 | M08F | old=PASS, new=FAIL, active=old, match=True, gate=OPEN | MT-50 → MR / PASS |
| V07-08 | M08F | old=FAIL, new=FAIL, same=True, fresh=True, independent=False | MT-52 → MR / PASS |
| V07-09 | M08F | old=FAIL, new=FAIL, same=True, fresh=True, independent=True | MT-51 → MI / PASS |
| V07-10 | M08F | old=FAIL, new=PASS, active=new | MT-60 → MR / PASS |
| V07-11 | S03 | prior=VERIFIED_SUCCESS, prior_evidence=True | ST-23 → S08 / PASS |
| V07-12 | S03 | prior=STARTED, claim=True, read_auth=True | ST-24 → S07 / PASS |
| V07-13 | S03 | prior=UNKNOWN, claim=True, read_auth=False | ST-07 → S08 / PASS |
| V07-14 | S05 | mode=DIAGNOSTIC_ONLY, valid=True, approval=True, scope=True, pins=True, exception_allow=True | ST-13 → S08 / PASS |
| V07-15 | S05 | valid=True, approval=True, scope=True, pins=True, exception_allow=True | ST-12 → S08 / PASS |
| V07-16 | S05 | mode=APPROVED_WORK, valid=True, approval=True, scope=True, pins=True, exception_allow=False | ST-12 → S08 / PASS |
| V07-17 | S06 | sent=UNKNOWN, blocked=True, stop=True | ST-15 → S07 / PASS |
| V07-18 | S06 | sent=SENT, blocked=True, budget=False | ST-15 → S07 / PASS |
| V07-19 | S06 | sent=NOT_SENT, blocked=True | ST-16 → S08 / PASS |
| V07-20 | S07 | effect=partial | ST-22 → S08 / PASS |
| V07-21 | S07 | effect=not_attempted | ST-25 → S08 / PASS |
| V07-22 | consumer | adopted=False, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=True | HOLD / PASS |
| V07-23 | consumer | adopted=True, valid=True, gate=True, pins_match=False, operation_allowed=True, preserve=True | HOLD / PASS |
| V07-24 | consumer | adopted=True, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=True, required=['UNBOUND'] | HOLD / PASS |
| V07-25 | consumer | adopted=True, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=True, required=['CONSTRAINT_UNKNOWN'] | HOLD / PASS |
| V07-26 | consumer | adopted=True, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=False, absent=True | HOLD / PASS |
| V07-27 | consumer | adopted=True, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=True, absent=True | APPROVAL_CHECK / PASS |
| V07-28 | consumer | adopted=True, valid=True, gate=True, pins_match=True, operation_allowed=True, preserve=True | APPROVAL_CHECK / PASS |

- STEP6 G01/G03/G02 복합 반례(전송 후 중단/예산, 진단 mode 누락, 공통 장애)는 이번 부분 fixture에서 기대 경로와 일치했다. G04/G05/G06 및 신규 부분 효과/NO_CHANGE 간선도 각각 대표 fixture로 검사했다. G07 durable 기록·알림·crash/경합 및 G08 실제 coverage·근거 검사는 통합 환경에서 검증 필요.
