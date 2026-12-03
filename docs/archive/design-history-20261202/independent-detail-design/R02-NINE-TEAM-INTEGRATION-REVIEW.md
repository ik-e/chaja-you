# R01 독립 R02 물리 설계 — 팀 상세 설계 통합 검토

상태: 대조 완료, 보완 필요, 채택/실제 구현 승인 아님.

independent v0.4 00f51d9 + counterexamples c517723; common f810716; R02 a726020; R03 1320738; R04 main 5948ddb; R05 design branch a090852 (prior 974205c comparison); SV 42c56c7

9 table physical candidate remains plausible but not integrated baseline. No demonstrated need for additional table from this review. Prior 691/691 existing selected checks remain valid in scope; six newly targeted cases falsely accepted by snapshot checker, so overall integration not passed.

## 비교 결과

| ID | IF | 담당 | 판정 | 발견 | 보완 |
|---|---|---|---|---|---|
| TC01 | IF-01/02/07 | R02/R03/R04 | ALIGNED | 3종 저장본과 첫 유효 저장 시 안정 레슨 ID, 과거 본문 미누적, 각 본 독립 변경은 일치. R03의 오래된 OBJ.LESSON 최초 확정 생성 문구는 최신 공통 C03 의미로 정리. | 단일 lessons 유지. draft-only 조회·목록·삭제 및 빈 copies ID 유지. 최신본 유무는 조회 조건이지 생애주기 아님. |
| TC02 | IF-01/02/07/08 | R02/R03/R04 | CHANGE | Draft와 LessonDraftListItem에 edit_id 필수 응답(초안은 nullable 가능, 목록 nonnull). 독립 DRAFT에 edit_id 없음; 같은 lesson_id로 초안을 폐기·다시 생성하는 경우 세대만으로 편집 문맥 식별 재현 계약 없음. | DRAFT 내 서버발급 edit_id 또는 동등한 안정 편집문맥의 기존 API 매핑, 세대/토큰/기준값·서버 성공을 정확히 결합. 물리 테이블 추가 불필요. 0/NULL, 409 has_open_draft, 422 no_change, 목록 title projection, 폐기 후 새 edit_id 시험. |
| TC03 | IF-01/02/07 | R02/R03/R04 | ALIGNED | 마지막 save_token 하나, 세대 CAS, 반복 동일 내용 무추가 쓰기, 실제 충돌 시만 사용자 선택 및 최신 로컬 작성 보호 방향 일치. 저장 간격/로컬 폐기와 명시 임시저장 영수증 범위 미합의. | 기존 5 SQLite/8 화면 모형 증거 재사용, 실제 API/브라우저 및 확정 시 초안 정리 규칙 추가 시험. 3초/30초는 후보, 로컬 활성 HOLD. |
| TC04 | IF-02/03 | R01/R02/R03/R04 | DECISION_HOLD | H4/H5 lesson_id+lesson_revision 쌍은 제공자·소비자 상세 합의 있으나 R01 공통 채택 대기. 독립안 실제 영향값 비교 지향과 R03의 최신 revision 일괄 재검사 차이. accepted_input에 준비 기준 식별/출처가 불충분. | 실제 영향 범위 변경 시 재준비/재승인이라는 공통 원칙 유지. 기존 pair를 폐기하거나 채택하지 않음. 준비 기준의 최소 참조를 고정하고 비영향 변경/legacy 양립 검증, 수락 후 mutable latest 참조 금지. |
| TC05 | IF-03/07 | R02/R03/R04/R05 | CHANGE | I2는 profile_ref(version,digest,environment,object_kind), source_id, prep_generation, input_digest, facts/provenance/Issue 및 정확 native values를 갖는다. 독립 rule_ref/prep_token/semantic apply_values만으로 원본 계약의 무손실 복원 불충분. 가격 period=month·participant 등 의미, 자료 asset digest·권리, 원본 fact 출처/정확 native 필드 경로 유지 필요. | 기존 I2 wire 유지, 실제 준비값·정확 프로필/근거·변환 및 준비 문맥 참조의 손실없는 저장/투영 명세. 전체 원본 중복 금지. 20만/4회/60분/month/VAT 입력 그대로; 60분 실제 지원 미확인, mock v2 90분 제한을 사용자 오류/실제 규칙으로 승격 금지. JSON Pointer·Issue code/message/issue_id 등 기존 응답 계약 확인. |
| TC06 | IF-01/02/03/05 | R01/R02/R03/R04 | CHANGE | 기존 H1~H3 불변 SourceView raw_text/assets 및 H4~H9 등록별 ID/revision/job_id/progress(H8) 계약과 제품 SQLite sources/jobs/registrations 존재. works 한 행=요청, goal UUID별 관리와 직접 1:1 아님. 독립안에 legacy source_id/opaque registration_id 또는 안정 alias, 등록별 변경 revision, job/lease/progress 원천 명세 부족. H7은 목표별 등록 수락, 독립안은 요청 전체 수락 1회 가정. | 물리 통합과 wire 동작 변경 분리. 기존 SourceView/registration/Job ID·revision·H8 progress의 대응 및 보존/이관 계획; 일괄 목표 선택 vs 목표별 독립 수락/재전달을 표현 가능하도록 보완, 필요 시 요청별 admission event/goal별 frozen input, 전체 원자 일괄 수락 강제하지 않음. 현재 9개는 독립 장기 후보, 즉시 제품 SQLite 교체 금지. |
| TC07 | IF-01/02/08 | R02/R03/R04 | CHANGE | 명령 key/digest/receipt 독립은 일치. R03 Resolution rejected/no_commit_proven, 202/200/409/410, 만료 응답 kind/expires_at만, 기존 command_kind 이름 lesson.commit 등과 독립 예시 COMMIT_LESSON이 다름. 미발생·지연 커밋 불가 근거의 명시 대응 부족. | 기존 이름/응답 투영, 30일 잠정 영수증만, 410 lesson_id 생략, no_commit_proven 정확 입증 및 reserved 보존. 성공 영수증과 요청 발생 history 구별. 기존 확정 계약 유지; 미합의 명시 draft receipt만 HOLD. |
| TC08 | IF-01/02/08 | R02/R03/R04 | CHANGE | APPLIED 필드별 target/path/value/evidence 보존 방향 일치. R03 RegisteredTarget 요구 registration_id, lesson_revision, confirmed_at 단일값 및 Preparation.values 형태는 서로 다른 작업/시각의 필드가 누적된 실제 반영본에 무손실 대응 안 됨. X02/X03/X06. | 필드별 작업·준비 기준·정확 native/semantic 값·관측 근거 투영 또는 RegisteredTarget 계약 조정; 단일 revision/시각을 모든 값의 확정 근거로 만들지 않음. 정확 이전 관리 연결 근거와 현재 연결 구별. 접수만으로 전체 반영 금지. |
| TC09 | IF-01/02/08 | R03/R04/R02 | CHANGE | 공통 ST03 FAILED와 R03 묶음 goal_verdict confirmed/unknown/not_reached enum 차이. 단순 FAILED→not_reached는 실패/미도달 혼동. 종료된 수락 목표만 집계·미수락 null은 일치. last_observed_at/can_check_observation 및 representative blocking issue는 파생 가능하나 규칙 명세 필요. | 상태 매핑표·오류 이유·H8 progress/종료 유지 및 UI 문구 검토. 공통 상태 의미 유지, 실제 API enum 변경은 R01 공유 계약 절차. 관련 목표만 계속/차단 근거 보존. |
| TC10 | IF-01/02/06/08 | R02/R03/R04/R05 | CHANGE | 삭제 gate와 cleanup 존재하나 9개 모델의 account/lesson gate에 정확 impact_ref/affected_refs/blockers·재평가·수락/정리 증거 연결 계약 및 retained anchor 처리 부족. R03 assessRetirement/retireLesson는 별도 내부 종료 경로. | 내부 삭제 vs 외부 삭제/연결 해제/접근 차단 독립, 정확 충돌 제한·기존 업무 안전 종료·자료 및 증거 보호, 논리 삭제/실제 파기 분리. FK anchor 유지 또는 안전 정리·비민감 참조로 이관, no cascade. H04 보존 정책 HOLD. |
| TC11 | IF-04/05/08 | R02/R03/R05 | CHANGE | 정규 외부 ID/부모/NEW/공유 영향 및 전역 claim 방향 일치. R05 상품번호 후보/정확 ID 미확인 상태, 탈잉 일정·숨고 서비스·대표 관계/뮬 한도 등 상세 subtype/namespace 및 필드 규칙, 정확 logical effect key/required flag/disputed, confirmed 기존 효과 재예약 방지 계약 부족. 현재 effect claim_state RELEASED는 confirmed와 proven absent 차단 구분 불충분. | 후보 관측과 검증 identity anchor 구별. 외부 효과의 안정 key, 필요 효과/선행/분쟁/확정 효과 중복 금지, 이전 owner·parent/NEW alias/quota 전역 범위 명세. 실제 지원/ID/권한 HOLD; 실제 검증 실패시에만 효과 별도 관계 재검토. |
| TC12 | IF-04/05/08 | R02/R03/R04/R05 | CHANGE | R03 Snapshot effect confirmed/none_confirmed/unknown/not_attempted, unknown_reason, attempt_linked, observation_ref와 정확 계정·대상. 독립 effect_state ST03형 판정만으로 미발생 증명과 실패/불명 구별 부족; history correlation.attempt_id만으로 이번 쓰기 귀속 근거 아님. X02/X03/X04. | 효과 판정과 목표 판정 독립, exact effect/attempt linkage verdict+proof+source kind/environment, 미발생/지연 불가 근거 별도, pre-effect durable fence/one-shot permit/lease/recovery, 기존 confirmed 동일 의미 중복 차단. 접수·승인·공개 분리, 늦은 증거 종료 유지, 자동 재실행 0. |
| TC13 | IF-05/06/08 | R02/R03/R04/R05 | CHANGE | R03 AccessState account_check/work_permission/access_block/session_revoke 독립. 독립 expected/verified_account_id 및 session_usage/cleanup_state로 일부 표현되나 세대별 정확 업무 권한 판정·증거, mismatch/unverified, cleanup failed/not_started와 접근 차단 상태 구별 부족. X01/X05. | 기존 access_contexts 또는 typed scope/evidence에 정확 목표/대상/권한 판정과 세대, 차단/실제 폐기 시도 실패 근거. ST15/16 상태 자체 변경 불필요. 권한 미확인 직접 제출, grant memory-only, same-origin/owner/generation/expiry/single-use/lease runtime에서 보호. SNS 승인 exact scope/policy/expiry 및 허용·격리 전 HOLD. |
| TC14 | IF-01/03/04/05/08 | R02/R03/R04/R05 | CHANGE | R05 7곳 실제 대행 허용·권한 미확인, 힙합LE 직접 제출 등. 독립 preparation.ready/eligible 및 disposition은 있지만 직접 안내/대행 방식, unsupported/blocked/reason/next_action 및 정확 승인 전 안내 완료 vs 외부 목표 완료의 계약 부족. | 직접 지원 경로/가이드 결과와 외부 목표 판정 분리, 지원/권한/허용 근거와 next_action 투영. 신규 외부 초안 제출은 US35/H06/기존 target + SUBMIT, 새 CREATE/SAVE 금지; 탈잉 센터 경유 등 직접 경로 표현. 모두 외부 실행 HOLD. |
| TC15 | IF-02/08 | R01/R02/R03/R04/R05 | PARTIAL | history 독립 수명, occurrence/opportunity/measurement/manifest/incident 및 비밀 제외 방향 일치. 독립 평가 manifest·관측 적격·필수 위반·build/fixture/consent revision 충분성, 비용/사용자 부담/수동 안내 성과는 운영 로그만으로 판정 불가. X04 환경 오염. | 기존 history 유지, 실제 기록 출처/환경/목적/권한·정확 독립 증거/보존·결측 계약 보완; 별도 SV 원장 및 동의된 관측 연결, 운영/SV-W09 활성 HOLD. 별도 history 테이블 추가 금지. |
| TC16 | IF-01~08 | R01/R02/R03/R04/R05 | HOLD | 독립 JS 691 검사와 팀 SQLite/HTTP/모형/기존 제품 시험은 서로 다른 스키마/환경. 9개 PostgreSQL DDL·트랜잭션/lock/JSONB refs/retention/부하/이관/통합 HTTP/UI 미수행. R05 원본 직접 검토는 확인했으나 독립 v0.4 직접 ACK 아님. | 기존 팀 시험을 해당 범위만 재사용, 동일 revision과 입출력/정상·오류·불명/영향별 직접 ACK. 6개 반례 및 positive 역사 연결/사용자 독립 증거/권한 변경/새로운 합법 효과 구별 시험 추가. 실제 PG/제품/외부/SV 평가 별도. |

## IF 연결

| IF | 담당 | 판정 | 검토 항목 | 초점 |
|---|---|---|---|---|
| IF-01 | R03↔R04 | CHANGE | TC02, TC03, TC06, TC07, TC08, TC09, TC10, TC14 | 기존 UI/API 계약 보존 및 파생 응답 확인 |
| IF-02 | R02↔R03 | CHANGE | TC01, TC02, TC03, TC04, TC06, TC07, TC08, TC10, TC15 | 저장소 독립 9개 구조와 기존 Store/API/이관 일치 |
| IF-03 | R02↔R03(+R04) | CHANGE | TC04, TC05, TC06, TC14 | I2 계약·준비 근거·H4/H5 채택 별도 |
| IF-04 | R05↔R02 | HOLD | TC05, TC11, TC12, TC14 | 정확 대상/플랫폼 규칙/외부 증거 |
| IF-05 | R05↔R03 | HOLD | TC06, TC11, TC12, TC13, TC14 | 수락 고정/효과/권한/lease 및 직접 지원 |
| IF-06 | R05↔R03/R04 | HOLD | TC10, TC13 | 계정·권한·폐기·viewer/SNS |
| IF-07 | R02↔R04 | CHANGE | TC01, TC02, TC03, TC05 | 입력/보완/복원/필수값 표시 |
| IF-08 | R03↔R02/R04/R05 | CHANGE_EXTERNAL_HOLD | TC07, TC08, TC09, TC10, TC12, TC13, TC14, TC15 | 오류·결과/확인·후속 행동 |

## 순서

- P0-A R01 with R02/R03/R05: exact authorization and effect/observation qualification; fix 6 counterexamples plus positive cases; no external actual writes (TC08, TC11, TC12, TC13)
- P0-B R01 with R02/R03/R04: preserve existing API/Store and legacy IDs, edit/generation/receipt, preparation provenance/units, acceptance granularity and lifecycle mapping; H4/H5 decision separate (TC02, TC04, TC05, TC06, TC07, TC09, TC10)
- P1 R01 with all: derive UI/read models, direct guidance, restoration, SV evidence and integration tests; agree IF and migration (TC01, TC03, TC14, TC15, TC16)

## 증거

- S01 [r02-nine-data-dictionary.json](https://github.com/ik-e/chaja-you/blob/c517723a0a417ab1808958ea4b0481c802c8ff68/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-nine-data-dictionary.json)
- S02 [r02-nine-json-schemas.json](https://github.com/ik-e/chaja-you/blob/c517723a0a417ab1808958ea4b0481c802c8ff68/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-nine-json-schemas.json)
- S03 [r02-nine-team-cross-counterexamples.json](https://github.com/ik-e/chaja-you/blob/c517723a0a417ab1808958ea4b0481c802c8ff68/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r02-nine-team-cross-counterexamples.json)
- S04 [COMMON-DESIGN-BASELINE.md](https://github.com/ik-e/chaja-you/blob/f81071636b6286626008cae1ea73b17fbfd559d8/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-BASELINE.md)
- S05 [DETAIL-DESIGN-INTEGRATION-REVIEW-20261201-01.md](https://github.com/ik-e/chaja-you/blob/f81071636b6286626008cae1ea73b17fbfd559d8/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/DETAIL-DESIGN-INTEGRATION-REVIEW-20261201-01.md)
- S06 [R02_DATA_DB_DETAIL_20261130.json](https://github.com/ik-e/chaja-you/blob/a7260203ae86c65073d49dfba2406bdd67499161/docs/artifacts/research/R02_DATA_DB_DETAIL_20261130.json)
- S07 [R02-DATA-DB-DETAIL-20261130.md](https://github.com/ik-e/chaja-you/blob/a7260203ae86c65073d49dfba2406bdd67499161/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md)
- S08 [2026-11-30_R03_openapi.json](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json)
- S09 [2026-11-30_R03_API_Store_port_계약.md](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_계약.md)
- S10 [2026-11-30_R03_API-DB_대응표.md](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_API-DB_대응표.md)
- S11 [2026-11-30_R03_IF-03_예시.json](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_IF-03_예시.json)
- S12 [flow-sequence-design-20261201.json](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/flow-sequence-design-20261201.json)
- S13 [kmong-submit-restore-flow-20261201.json](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/kmong-submit-restore-flow-20261201.json)
- S14 [ui-api-boundary-design-20261130.json](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/ui-api-boundary-design-20261130.json)
- S15 [three-platform-detail-design-20261130.md](https://github.com/ik-e/chaja-you/blob/a090852b961484a3f83e9643d53855483e76b1a6/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md)
- S16 [19-SV-VERIFICATION-FOLLOWUP.md](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/19-SV-VERIFICATION-FOLLOWUP.md)
- S17 [common-integration-v1.json](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json)
- S18 [2026-11-30_R03_12-02_검토요약.md](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_12-02_검토요약.md)
- S19 [three-platform-detail-design-20261130.md](https://github.com/ik-e/chaja-you/blob/974205cf31c57edb6f9202d4e3228cafa46efc5b/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md)

## 한계

- Read-only content review and actual independent JS snapshot counterexample execution; no team product/DB/UI/provider run. Not full per-action/per-platform field verification.
- R05 design source found on branch a090852; do not equate old R05 product branches with latest review. Direct team ACK of this independent design not obtained.
- Common baseline adoption remains, no new policy/field/physical implementation/migration decision, no owner/main edits or external execution. Actual PostgreSQL runtime and load not tested. Existing 12 relation baseline preserved.
- No new TASK, PR or message; all work in R01 independent branch. Official project docs generator/check not run.

[정형 검토 원장](r02-nine-team-integration-review.json) · [교차 반례 결과](r02-nine-team-cross-counterexamples.json)
