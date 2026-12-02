# 팀 통합 상세 설계 v0.1 — 2026-12-02 (1차 반영 후보)

R01 / TASK-058, TASK-060~063. **의견 수렴 종료 후 통합 진행 중, 최종 정본·팀 ACK·제품 승인 아님.** [검토 기준선](https://github.com/ik-e/chaja-you/blob/f54cd10d611807655bf80db56d42ed73a6a5a332/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/INTEGRATED-DESIGN-REVIEW-BASELINE-20261202-V1.md), [독립 v0.11](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-active-design-index-v11.json), [PR #69](https://github.com/ik-e/chaja-you/pull/69) 유지. 의견 추가 대기로 전체 작업 중단하지 않되 미응답을 동의로 간주하지 않는다.

## 활성 입력과 권위

[정형 통합 원장](integration-v01.json) → [변경을 실제 적용한 논리 계약](contract-v01.json). v0.11 원본과 팀원 자료는 commit 고정 참조; DDL/데이터 사전/구조/교환/trace는 v0.11 고정 후보를 유지하며 다음 단계에서 변경 영향 확인. main과 독립 브랜치 분기 이력 전체를 합치지 않고 현재 main snapshot 위에 통합 후보만 추가한다. 9관계/97컬럼/40 논리 API는 후보이며 수량 목표 없음. 11시 마감 계획, 사용자의 수렴 종료 지시 기준으로 전환(실제 마감 시각 도달 단정 없음). 10:00~10:37 7건과 별도 R03 전달 1건, R04 17시 작업 계획 반영. 원문 메시지 전문이나 사용자 개인 정보는 복제하지 않는다.

| 의견 | 담당·시각 | 내용 |
|---|---|---|
| O01 | R02 · 10:00 | 세 저장본 독립 물리 검증, 삭제 신규 차단·보존, 60분 보존/필드 안내, 두 창 20/22만원 비교 |
| O02 | R03 · 10:12 | 분리 SQLite 저장본 동시 갱신 20+20/결함주입, DELETING/30일 제안 |
| O03 | R05 · 10:13 | v0.11 기반 동의, 7개 목표/직접 제출/ID·권한·정리/60분 |
| O04 | R02 · 10:21 | 신규 작업 즉시 차단·기존 결과 확인, 30일 시작·최소 항목 R01 공통 결정 요청 |
| O05 | R03 · 10:25 | 30일 시작·보존 목록·DELETED 만료·최소 키 예외 |
| O06 | R03 · 10:29 (10:30 수정) | approved/activated, 롤업 모형 22건, 회당 시간 필드 확정 |
| O07 | R04 · 10:37 | 17시 흐름·처리·시퀀스·브라우저 산출물 갱신 예정, 체크리스트 요청; v0.11 직접 ACK로 간주 안 함 |
| O08 | R03 · 별도 채널 사용자 전달 (정확 시각 미확인) | ST03 failed 제품 승인, H1~H9 유지·별도 Problem, save_token 64자/임시 구조, 60분 경로, AccessState/EvidenceBinding, 실제 레슨-등록 FK 없음/주입 훅, 합성 SQLite 검증 |

## 공통 판단의 변경

**CP-07**: 수락되지 않은 목표에는 결과 없음. 종료 전 UNDETERMINED. 종료 후 모든 필수 효과/판정 근거 충족 CONFIRMED, 실제 시도 + 필수 목표 미달성 독립 입증 FAILED, 전체 범위의 미시도·부분 효과 없음 입증 NOT_REACHED, 나머지 UNKNOWN. 다른 효과의 불명/펜스 및 확인된 부분은 유지. 0개 수락은 완료 아님. READ 독립; 실제 무변경 완료 H06. approved는 ST08 관측(APPROVED), activated는 ST10 관측(ACTIVE); 실제 승인 동작 신규 추가 없음. ACTIVATE는 명시 승인되고 허용된 실제 플랫폼 실행 효과에만 사용. 접수만으로 입력값 반영/승인/공개 추정 금지. 기존 목표 34+8 HOLD, SX02 대표 사례만.

**CP-11**: 유효한 레슨 삭제 수락은 ACTIVE→DELETING과 신규 사용 차단을 동일 원자적 처리로 수행한다. 기존 수락 업무가 있다는 이유만으로 삭제를 거절하지 않으며 고정 입력·참조 보호, 정확 권한·안전성 유지. 기존 승인 범위의 안전한 진행·종료·결과 확인만 허용. 외부 등록물 자동 삭제 금지. DELETED는 안전한 논리 정리 완료 시점, 30일 만료와 독립. 계정 삭제/연결 해제/외부 삭제와 구별. 이 부분은 R03의 30일 뒤 DELETED와 차이가 있어 직접 확인 필요.

**CP-12**: 레슨 삭제 후 결과 확인 정보 30일 기본(30×24시간 UTC). 시작은 삭제 수락, 모든 관련 수락 업무 안전 종료, 각 미확인 결과 해소 또는 정확한 직접 확인 안내 전달 기록 중 필요한 조건을 모두 충족한 시점. 업무가 없거나 이미 끝났으면 삭제 수락부터. 열려 있는 작업/필수 확인 안내 미완료 시 계산하지 않음. 직접 확인 안내는 실제 결과 확인이나 재실행 허가가 아님. 승인 입력 고정본·작업 결과·증거·정확 대상/필드 확인값·필요 키/참조만 보존. 편집본/불필요한 자료는 관리에서 제외하고 안전하게 정리. 종료/30일 만료만으로 불명 효과의 보호 또는 참조를 해제하지 않음. 미해결 지연 효과·멱등 키·법적 의무·백업/참조·실제 폐기 증거 별도. 외부 인증 세션 즉시 접근 차단/폐기 기존 원칙 유지. 법적 보존 및 물리 파기 정책 실제 적용 HOLD.

## 8개 통합 안건 및 직접 계약

| 안건 | 처리 | 핵심 및 차단 조건 |
|---|---|---|
| T01 3종 저장/실제 관계 | KEEP + VERIFY | v0.11 9관계 후보, lessons.copies 독립 key patch; exact owner/target/binding/field anchors, same row CAS under lock. works(owner_id,lesson_id) FK as canonical association; no hook or migration-only table as product authority. R03 separated SQLite table tests are reused cases, not PG proof. Physical selection only after concurrency, refs, load and migration. **검증:** PG exact-row test, target scope and field provenance, FK/transition verification |
| T02 삭제 및 30일 보존 | AMEND | Adopt safe new-use block and 30-day default as working policy; preserve original work and proof, separate logical DELETED from purge; protect unresolved effect/key. R03 proposed DELETED at 30 days; working candidate differs and requires direct confirmation. No proof of legal suitability. **검증:** R01 final policy signoff, R02/R03 ref/lock and retention implementation, R04 result path, R05 exact safe verification, law/backup review |
| T03 준비 필드/원본 보존 | AMEND | R03 legacy Issue field concrete /packages/0/minutes_per_session, code invalid, blocking true, message 회당 수업 시간을 확인해 주세요.; native field_path same, field_key platform.packages, gate INFORMATION. 60 remains, 200000 total, 50000 derived only. No change of shared Error/H1–H9. Mock constraint only. **검증:** R02 prepare change, R03 pass-through, R04 browser; actual platform 60 validity HOLD |
| T04 초안 충돌/복원/키 | KEEP + AMEND ADAPTER | Native nonempty opaque save_token 1–64, last_save_token iff DRAFT, same transaction content/gen/token; clear on discard. Existing command_records exact request receipt authority, not same body, do not silently rotate token/generation on no-change. R03 legacy no-receipt semantics and legacy null migration separate. Exact DraftBasisConflict to STALE_REVISION Problem(conflicts,has_open_draft), re-read current basis before rebase, keep local 220000 and server 200000, explicit select, no auto merge. R04 3s/30s and local deletion after logout/success proposed, HOLD01 not activated. **검증:** IF direct token/receipt and edit_id monotonicity, migration, PG/HTTP/browser; no new table for compatibility |
| T05 플랫폼 목표/롤업 | AMEND | ST03 FAILED already in v0.11; product three-state change required. Rollup CP-07; approved/activated report observations, no new executable platform approval effect; ACTIVATE only actual explicitly authorized provider action. Preserve 34+8, SX02 exact external draft submit is conditional HOLD. 7 platform effects mapped to existing goals; new approval/publication/dates/operation status separate. **검증:** R03 product contract diff and regression authorization; exact provider proof/allowed path HOLD |
| T06 직접 제출/표시 | KEEP + AMEND | Ready is not acceptance, attempt or result; guide click not evidence; unaccepted no ST03 result, zero accepted not terminal, partially accepted count separate. Verified direct guide only; external action and exact proof distinct, uncontrolled user action not system one-shot guarantee. **검증:** UI/HTTP and allowed direct path, no external action activation |
| T07 외부 권한/증거/정리 | KEEP + MAP | Native AccessProjection/EvidenceBinding correspondences not new persisted copies. Candidate id never target authority; exact owner/environment/account/native target/binding+work/goal/effect/attempt and observed field/order/proof. Access block separate from usability and cleanup; failed revoke => PENDING with cleanup_issue FAILED, not DISPOSED. No credential in payload, no unauthorized session reuse. **검증:** R05 platform proof and real runtime, R03 product implementation, R04 UI; H02/H06/H07 remain |
| T08 오류/미확인/전환 | KEEP + AMEND | H1–H9 and closed common Error preserved, lesson-specific Problem only. Internal acceptance uncertain vs external effect unknown vs query failure separate. Exact durable reservation before write, no automatic replay; delayed proof only exact, fresh write only verified absence/no delay + new approval/acceptance. Keep rejected/approval_invalid blockers distinct, not blanket empty impact blockers for other operations. **검증:** Product diff, exact backward compatibility, IF direct ACK, tests |

| IF | 제공 → 소비 | 협의 범위 | 상태 |
|---|---|---|---|
| IF-01 | R03 → R04 | H1–H9 unchanged; Problem/draft/current read + receipt; ST03/zero accepted/partial outcome, direct and cleanup display | 직접 ACK 대기 |
| IF-02 | R02 → R03 | owner lesson-work FK, same-row key patch, CAS, retirement/admission race and protected refs; token/command migration | 직접 ACK 대기 |
| IF-03 | R02 → R03 | source+rule+typed values/provenance, concrete field issue mapping and no overwrite | 직접 ACK 대기 |
| IF-04 | R05 → R02 | 7 exact targets, native field/semantic units and allowed evidence; candidate vs verified | 직접 ACK 대기 |
| IF-05 | R05 → R03 | exact frozen effects/attempt/proof, observed ST08/ST10 vs command, unknown fence/partial | 직접 ACK 대기 |
| IF-06 | R05 → R03, R04 | account, permission, current generation, block/disposal, viewer same-origin/secret boundary | 직접 ACK 대기 |
| IF-07 | R02 → R04 | 60min retained, inline field, current vs local 20/22, exact token/selection | 직접 ACK 대기 |
| IF-08 | R03 → R02, R04, R05 | terminal ST03 4 states, historical read, evidence/unknown/no replay and retirement retention | 직접 ACK 대기 |

기존 H1~H9와 닫힌 공통 Error 변경 없음. R03 레슨 Problem의 충돌/현재 기준·has_open_draft는 후보의 DraftBasisConflict와 이관 대조. 60분 모의 Issue는 /packages/{index}/minutes_per_session, invalid, blocking=true, 안전 문구로 매핑. R03 제품 3종 목표 결과, AccessState/EvidenceBinding, 실제 레슨-업무 연결, 임시 DB/receipt 차이는 구현 인계 항목이며 호환 테이블 추가 근거 아님. R03 22건 롤업 모형, 분리 SQLite 동시성, 후속 HTTP 시험은 각자 범위만 인정.

## 검증 결과 및 다음 단계

- 실제 실행: 선택 의미 모형 46/46, 고정 원본·계약 구조 검사 18/18 통과. 결과/범위는 [원장 verification](integration-v01.json#verification); 재현용 [check-v01.cjs](check-v01.cjs). JS 연결 실행만; Node CLI 독립 재실행은 없음.
- [R04 인터랙션 체크리스트](R04-INTERACTION-CHECKLIST.md) 20건 작성. 17시 제공 산출물과 검증할 예정인 기준이며 브라우저 실행 결과는 아님.
- 독립 v0.11의 1,286건은 기존 고정 검증, 여기서 재실행하지 않았다. PostgreSQL/실제 동시성·부하·권한/이관, 전체 JSON Schema·trace, 실제 제품 수용시험·외부 플랫폼/사용자 평가 미실행. 외부 허용 및 H01~07/HOLD01 유지, H04는 정책 후보만 구체화.
- 남은 작업: R02/R03 물리 저장·삭제 경합/참조·보존 검증 → 상태/동작/DB/교환/trace 정합성 변경 영향 → 8 IF 제공·소비 직접 합의 → UI 및 전체 V01~10 최종 검증 → 별도 제품 구현 승인. 신규 TASK/PR, main 통합, 팀원 소유 코드 변경, 실제 외부 실행 없음.

R01의 작업 판단: v0.11의 설계 기반을 채택해 후보를 구성하되 R02 조건부 물리 채택을 확정으로 보지 않음. DELETED 시점, 명령 영수증 차이, 실제 관측과 실행 효과의 구분은 이유와 반례를 기록했으며 최종 팀 합의를 대리하지 않는다.
