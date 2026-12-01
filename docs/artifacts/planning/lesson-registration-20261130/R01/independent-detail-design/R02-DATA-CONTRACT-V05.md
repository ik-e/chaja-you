# R01 독립 데이터 계약 보완 v0.5 (2026-12-01)
상태: 독립 DB v0.4 + 서비스 처리 v0.2의 보완 후보. 기존 9관계 DDL/제품/API/공통 기준선 미변경. 기준 5ef43477644694f07a9285c60eec3d4970416114. [서비스 처리 상세](R03-INDEPENDENT-SERVICE-PROCESS-DETAIL.md) · [팀 대조 TC01~16](R02-NINE-TEAM-INTEGRATION-REVIEW.md) · [기존 fixture 경계 검사](R03-INDEPENDENT-FIXTURE-BOUNDARY-REVIEW.md).

## 1. 최소 구조 유지
9관계 후보는 유지한다. 새로운 테이블이나 전체 레슨 이력을 추가하지 않는다. 이번 결과는 데이터 표현 계약 및 차이 후보이며 기존 DDL의 완전한 대체나 PG 적용은 아니다. 기존 원본 SourceView/등록/Job 데이터의 무손실 이관이 증명되기 전 기존 저장소를 제거하거나 9관계를 최종 채택하지 않는다. 필요한 레거시 alias 인덱스/별도 물리 제약은 실측과 구현 검증에서 결정.

| ID | 보완 계약 | TC | 저장 후보 | 처리 규칙 | 잔여 조건 |
|---|---|---|---|---|---|
| DC01 | 편집 문맥과 저장 | TC01, TC02, TC03 | lessons.copies.DRAFT; draft_generation; last_save_token; latest_change_no | DRAFT.edit_id만 추가. 0/NULL·세대·토큰은 기존 물리 표현에서 투영. 같은 문맥과 CAS; 폐기 뒤 새 edit_id, 세대 재사용 금지. 동일 내용 no-op은 기존 제안 응답 유지, 자동 DRAFT 폐기 금지(확정 시 정리 계약 직접 합의 별도). | 기존 편집본/서버 확인값 보전; 로컬 복구 및 명시 임시저장 영수증 활성 HOLD. |
| DC02 | 준비값·I2 원본 계약 | TC04, TC05 | works.preparation[goal]; works.accepted_inputs[goal] | I2 원본 형식을 canonical로 저장/참조, 의미 값은 정확 projection. 정확 source_id/profile_ref/lesson_revision/prep_generation/input_digest와 output ready/values/facts/provenance/issues. 수락 시 승인에 필요한 불변 내용과 wire 근거 고정. 원문 전체 중복 금지; mutable latest 참조 금지. | H4/H5 pair 및 기존 계약 변경 승인 전 유지; 영향 기반 검증 대안 별도. 실제 native 제약/60분 지원 HOLD. |
| DC03 | 목표별 수락과 기존 ID | TC06 | works.accepted_at; accepted_inputs; current_state; selection; history | works.accepted_at은 최초 수락 시각 후보(기존 nullable 제약 유지). accepted_inputs 각 goal에 admission 및 frozen target/query/operation/approval/basis, opaque registration_id/source_id 및 goal별 accepted_at; job ID·registration revision·H8 progress 원천은 current_state. 수락 goal만 결과/실행 단위. 미수락 selection 변경과 이미 수락된 goal 불변 분리. | 기존 H1~H9 저장/라우트 유지. 기존 sources의 raw_text/assets, 등록/job identity 및 legacy reference의 무손실 이관은 별도; 후보 DB에 raw 전체본 복제하지 않음. |
| DC04 | 명령 영수증·불명 | TC07 | command_records; history | 기존 owner+kind+key·digest·expires_at 유지. receipt의 resolution/effect proof, 확정/거부 payload를 기존 wire 형태로 투영. no_commit_proven은 실제 미반영 및 늦은 커밋 불가 입증 후에만. reserved는 만료/재예약 금지; 기한 도달은 정리와 독립 410, lesson_id 미포함. | 30일은 기존 영수증 합의 범위 후보. 일반 보존 기간·법적 조건 HOLD. 자동/명시 draft receipt 미합의. |
| DC05 | 정확 증거·환경 | TC08, TC12, TC15 | history.source; scope; correlation; proof_ids | source.environment을 명시(MOCK/ACTUAL/INTERNAL), source.kind와 독립. qualification은 별도 검증 사건과 범위/목적/검증자·규칙/시간 및 proof refs. 사용자 진술 단독은 충분하지 않음; 독립 검증한 사용자 제공 근거는 허용 후보. 동일 범위·환경·owner 확인, 무순환 증거 graph. 이벤트와 현재 판정 분리. | 실제 검증자 권위·증거 원천·보존/삭제 상세 및 SV 활성 HOLD; 로그에 비밀/본문 불필요 복사 금지. |
| DC06 | 반영본·역사 연결 | TC08 | lessons.copies.APPLIED.targets[target]; external_targets; history | active scope와 historical binding token/evidence를 구별. 확인 필드의 observation ref로 work/goal/attempt/basis/native path/value/time 귀속을 유도; 실제 필요한 참조만 추가. 최신/과거 확인 필드 혼합 시 RegisteredTarget 단일 revision/time으로 투영 불가, 계약 조정 HOLD. 연결 해제 후 최소 근거는 history 보전, 활성 APPLIED에 과거값 부활 금지. | 같은 외부 공유 프로필도 레슨별 확인값 독립. 현재 연결 아님을 표시. 이전 관측 시의 연결 증거 없이 복사 금지. |
| DC07 | 목표 결과·진행·조회 | TC09 | works.current_state; history | ST03 5값 그대로. 미수락/진행/종료 결과 분리; FAILED를 NOT_REACHED로 축약 금지. H8 current_step/completed_steps/total_steps 유지. last_observed_at, can_check_observation, 대표 blocking issue는 정확 관측·권한·허용 및 I2 issue 정렬 규칙에서 파생. | 새 enum·UI/응답 개편은 IF 합의 전 HOLD; 기존 wire에서 무손실 불가 시 명시적 conflict, 가짜 성공 금지. |
| DC08 | 삭제·정리·보존 | TC10, TC15 | accounts.deletion_gate; lessons.deletion_gate; materials.cleanup; access_contexts; history | impact_ref/affected_refs/blockers와 검증 시점/수락 및 완료 증거 연결; 충돌 새 수락 제한과 실제 권한 상실 별도. 필요 reference anchor 유지 또는 승인된 최소화 이관, 무단 cascade 금지. logical deletion vs physical purge/backup 별개. | 일반 삭제·외부 삭제·연결 해제 독립; H04 보존/법적 조건 및 실제 purge HOLD. |
| DC09 | 정확 효과·claim·fence | TC11, TC12 | works.accepted_inputs.effect_plan; current_state.effects/dispatches; history | effect UUID와 안정 logical effect key(환경/정규 계정/정확 대상·부모·effect·업무별 의미 키) 구별. required flag/선행/분쟁, canonical claims 겹침 판정. confirmed와 proven absent는 release 이후에도 구별; same confirmed/unknown effect 새 예약 금지. 새 합법 효과는 정확 다른 의미 및 독립 안전 확인. permit/lease/generation/unknown-first fence durable metadata, 비밀값 제외. | 전역 lock order·alias/NEW/quota 세부·native 허용 미검증은 HOLD. PG 동시성/worker recovery 미검증. |
| DC10 | 계정·권한·접근·폐기 | TC13 | access_contexts.scope; cleanup_state; history | 계정 확인 matched/mismatched/unverified, 작업 권한 granted/denied/unverified/not_applicable을 세대별 exact work/goal/target/path/effect에 결합. 차단과 실제 폐기 판정 독립; 실패/미시작은 cleanup event로 구별(ST16 유지). verified ID 후보 구별. SNS 정확 동의 범위·목적·기간·정책·환경 + 허용·격리·별도 활성 필요. | H6 grant memory only, URL/log 금지. 모든 실제 쓰기 및 SNS 공유 기존 HOLD. |
| DC11 | 대행/직접 안내 | TC14 | works.preparation; selection; history | 지원/허용/권한/실행 경로 독립. 직접 안내 결과/next_action는 업무 목표 완료 아님; 기존 외부 초안 SUBMIT만, 자동 CREATE/SAVE 금지. 구조화 reason과 검증 근거 저장, 사용자 표현 파생. | 외부 실제 지원/권한 미확인, 직접 안내도 확인된 절차만. |
| DC12 | 운영 평가 및 이관 게이트 | TC15, TC16 | history; 기존 SV·WIRE·제품 저장소 | 모의/실제/내부 환경 및 목적/관측 자격/consent/manifest ref 유지, 운영 최소 근거와 사용자 부담 측정 분리. history 독립 수명 유지. 기존 schema/DDL/제품·실제 수용시험 변경 없음. | 실제 PostgreSQL/동시성/부하/이관/HTTP/UI/직접 ACK 및 법적·SV 활성 HOLD. |

## 2. 후보 추가 표현
정형 원장에 19개 변경 후보의 타입/필수 조건/값 범위·의미/sample/변경 범위를 기록. 기존 사전·정확 native 스키마와 함께 검토할 delta이며 범용 JSON 덤프가 아니다. 모든 후보는 독립 설계 검토 상태. 같은 의미의 기존 필드는 재사용/파생하며 중복 canonical source를 만들지 않는다.
| 계약 | 위치 | 필드 | 타입/필수 조건 |
|---|---|---|---|
| DC01 | draft_copy | edit_id | uuid; DRAFT 존재 시 required |
| DC02 | preparation / accepted_input | i2_basis | object; 정보 준비 의존 목표 required |
| DC02 | preparation / accepted_input | i2_output | versioned I2 object or immutable ref; I2 결과 재현/승인 근거 필요 시 required |
| DC03 | accepted_input | admission | object; goal 수락 시 required |
| DC03 | goal_state | legacy_projection | object; 기존 등록/job 경로 해당 시 required |
| DC04 | receipt / command history | resolution_proof_refs | array<uuid>; no_commit_proven 시 required |
| DC05 | record_source | environment | enum; 관련 기록 required |
| DC05 | history qualification record (existing history; proposed facts extension) | qualification | object; 확정 근거로 쓰는 사건에 연결 required |
| DC06 | applied_target | binding_ref | uuid; 활성 APPLIED 정확 관리 관계 required |
| DC06 | confirmed_fact / observation scope | binding_token | uuid; 관리 연결에 귀속된 확인 필드 required |
| DC08 | deletion_gate | impact_basis | object; 삭제 수락 판단 전 required |
| DC09 | effect_plan | logical_effect_key | string; effect required |
| DC09 | effect_plan | required | boolean; effect required |
| DC09 | effect_state | effect_assessment | object; effect 판정 시 required |
| DC09 | dispatch | execution_guard | object; managed write before call required |
| DC10 | access_scope | account_check | object; external context assessment required |
| DC10 | access_scope.goals[] | permission | object; exact work/goal access decision required |
| DC10 | access_scope | sns_consent_ref | uuid; SNS candidate only |
| DC11 | preparation / selection | route_basis | object; supported route decision required |

## 3. 중요한 판정
- works의 parent accepted_at을 첫 수락 시각 후보로 유지하고 각 goal admission을 고정한다. 기존 accepted_input의 one atomic admission 및 selection 전체 불변 문구는 해당 후보에서는 goal별로 변경 필요. 수락 전 선택만 편집, 기존 수락 goal/기존 receipt 및 H8 불변. DB CHECK/JSON validation 정비 및 기존 H7 합의 대기.
- I2 결과는 원래 versioned wire를 canonical로 이용해 selected samples에서 역투영. raw_text 등 과거 전체 본문과 파생 semantic/native의 이중 원본을 새로 쌓지 않는다. 필요한 기존 SourceView 참조/보전 범위는 별도. 기존 exact I2/legacy 필드 유지 및 실제 H4/H5 채택 여부는 팀 직접 합의.
- APPLIED는 현재 관리되는 대상의 확인값; 종료된 binding의 과거 증거는 운영/업무 이력과 구별해서 보전. 역사 연결은 현재 권한이나 활성 APPLIED의 부활 근거 아님. 서로 다른 등록 ID/revision/시각의 값은 기존 RegisteredTarget 단일값으로 왜곡 투영하지 않는다. FAILED도 NOT_REACHED로 강제 변환하지 않는다. 둘은 API 단계의 명시 계약 차이로 등록.
- 효과의 확인·미발생·불명·분쟁 및 목표 ST03는 독립. 같은 logical effect confirmed/unresolved는 claim release 이후에도 재예약 차단. 증명된 미발생/지연 불가와 새 명시 승인/수락이 있는 경우만 새 허용 작업 후보. exact key 도출·전역 claim overlap/NEW alias/quota의 실제 규칙은 외부 연동에서 확인. 자동 재실행 0.
- 접근 계정 확인과 세대별 업무 권한, 차단과 폐기는 독립. 외부 비밀/permit capability/Grant는 DB·URL·로그 저장 금지. history에 실제 증거의 판정과 참조만 저장. 증거 자격은 신뢰 검증자에 의해 쓰이며 사용자 보고의 self-declared flag로 확정 금지. 실제 SNS/외부 쓰기 HOLD 유지.
- 보존/삭제·이관: 운영 최소 근거, 정확 참조 및 사건의 별도 수명 보전. 목적 및 보존 조건 종료 시 파기; 법적 근거/기간/백업 미확정. H04 유지. 기존 원장 및 운영 로그 손실을 허용하는 이관 금지.

## 4. 실행한 검사
- TC01~16 분류, 후보 필드 상세 및 기존 구조 참조: 3/3.
- 선택 계약 모형: 42/42. 정확 범위·환경·검증 사용자 자료/원래 보고, 과거 연결, 세대별 권한, 동일 effect/독립 새 effect, 편집 문맥·개별 수락, 실제 R03 고정 IF-03 예시 2개 roundtrip, 지연 준비·단위, legacy wire 제약.
- [입력](r02-data-contract-v05-inputs.json) · [재현 코드](r02-data-contract-v05-check.cjs) · [정형 계약/결과](r02-data-contract-v05.json).
- 선택 합성 모형은 정확 proof 역할과 trusted mock verifier 등 정제된 조건을 사용한다. 이전 v0.2 17개 원본 fixture 재검증이나 v0.4 691 검사와 합산 금지. 이번에는 전체 9개 관계 fixture/DDL 수정·재실행, 실제 PG/lock/load/migration, native proof, 실제 HTTP/브라우저·외부 및 IF ACK 미수행. 원래 검증기의 결함 완전 해결 아님. R03 IF-03 예시의 구조 보전 검사이며 실제 I2 스키마 전체·지원 검증 아님.

## 5. 후속 게이트
API와 외부 연동 독립 설계를 진행할 입력 계약으로 사용하되, 기존 WIRE와 충돌하는 2개 투영(혼합 반영본/FAILED) 및 H4/H5를 별도 결정 후보로 유지. 실제 구현/통합 전에는 v0.5 전체 JSONB/물리 사전·제약 및 원본 fixture의 긍정/부정 확장·PG 실행/동시성·이관 및 직접 IF 합의 필요. 신규 TASK/PR/main/팀원 원본은 수정하지 않는다.
