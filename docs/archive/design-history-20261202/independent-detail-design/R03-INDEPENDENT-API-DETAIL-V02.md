# R01 독립 API 상세 계약 검토 v0.2 (2026-12-01)
기준 9a20c78646e1853b61a91bea2fc8ce5fb14b3f1b; CV01~13 및 CV12 strict supplement. 기존 공통 계약/실제 제품 pin, R03 11/30 OpenAPI, 독립 API/UI/외부 목표/DC/v0.6 원본을 정확 ref/blob으로 대조. **독립 상세 후보, team IF/제품/물리 채택 아님.** 기존 파일·팀원/main/TASK/PR 변경 없음.

## 1. 전수 원장
[정형 상세 원장](r03-independent-api-detail-v02.json): 43 route의 정확 method/path/purpose, path/query/body 필드 타입·의미·필수 조건·범위·sample, 기존 wire 원본 및 HTTP status/error, DC·UI 소비·guard, 상태/보류를 구별. H1~H9는 실제 WORKSPACE가 고정한 data-schema-v4.1의 named definitions 및 공통 HTTP 규칙을 그대로 참조(재정의 없음). R03 15개 후보 중 동일 13개는 원본 parameters/requestBody/responses 및 components ref를 보존, 나머지 2개는 동일 goal pipeline의 대체 adapter 후보. 나머지 21개는 입력/대표 출력 필드 상세 후보, provider·실제 인터페이스/오류 계약 미확정은 HOLD. 전부 구현한다는 의미 아님. 34 외부 목표 정확 scope/operation/mandatory effect/predicate/verification/additional evidence + 8 supplemental HOLD 추적. CV01/02 trace overlay 반영. 전체 생성 OpenAPI나 full JSON Schema validation을 실행한 것은 아님.

## 2. 발견과 보완
| ID | 내용 | 처리 |
|---|---|---|
| APV01 | H1/H2/H3 실제 server/client/coordinator/store/tests, H4/H5 source_id 참조. | 기존 저장 경계 및 ID 보존. 9관계 후보만으로 기존 계약 수용 불가. |
| APV02 | H6 legacy ready/registration 전제, auth-only 및 access_id 획득 gap | 기존 H6 유지. I3 공유 책임, 정확 auth-only context 계약 IF HOLD. 가짜 등록 금지. |
| APV03 | 그룹·미수락 종료/복귀 | local selection 먼저, persisted group/disposition exact read 후보; versioned extension IF. |
| APV04 | A22 기존 sample EFFECT와 discovery 목적 불일치, A20 계정 연결 target 강제 | DISCOVERY 예시로 정정, account link scope에 target 미강제. qualified import→사용자 선택 DRAFT→A11, 저장 성공과 H5 문맥 검증. |
| APV05 | A17 FAILED 누락, A18 단일 등록/시각, A32 Snapshot 제한 | 무손실 projection 후보, 기존 계약으로 억지 변환 금지. 실제 wire IF. |
| APV06 | save_token UUID 불일치, edit_id 추가가 closed schema 위반 | opaque 1..64, legacy save/commit 입력 보존. 세대 CAS/재생 증명 필요. 409 conflict/has_open_draft, 410 no lesson_id 정확 원본. |
| APV07 | 자체 계정 삭제 후 영수증 | A15 일반 경로 보장 금지. H04 권한/cleanup/보존 결정 전 HOLD. |
| APV08 | H1/A14 중복, H2/H3 새 화면 없음 | H1~3 실제 기존 소비 유지, 공통 ingest 구현 경계만 재사용. 2 convenience route 별도 업무 경로 금지. |
| APV09 | 직접 수행/안내 | 안내와 수락된 정확 효과 구별; 독립 확인, 실제 HOLD. |
| APV10 | 실제 고정 H8 Progress vs 독립 DC07/web JS; H6 실제 /authentication vs JS /auth/open 등 | 고정 legacy wire 유지; 화면 소비 adapter/협의된 버전 별도. mock fallback을 통합 성공 근거로 사용 금지. |
| APV11 | A32 purpose/effect_id, A18 include_evidence, A17 page는 R03 원본에 없음; ExpiredReceipt 종류 제한 | 확장 후보로 구분; 기존 wire에서 지원된다고 주장하지 않음. |

## 3. 원본 저장소 판단 (CV04)
[기존 server](../../../../../../product/lesson-registration/src/lesson_registration/app/http/api.py)·Python client는 H1~9 경로 보유. pinned store schema: sources(source_id, owner_ref, previous_source_id, raw_text, created_at, seq), source_assets(source_id, asset_id, ord), assets, registrations.source_id FK. coordinator create_source, list_sources, get_source, create_registration, edit_registration, review 단계의 source 조회. test_s1_source.py는 immutable previous source, owner isolation, cursor order, reopen persistence를 검증하는 코드 존재(미실행). web JS는 demo IDs/합성 fallback이므로 실제 모든 브라우저 소비가 완성됐다는 근거 아님.

| 대안 | 판단 |
|---|---|
| 기존 저장 경계 유지 | 호환성 보존 기본. 현재 SQLite 구조는 검토 기준이지 최종 PostgreSQL 구조 채택 아님. |
| 9개 후보 + 독립 immutable source 정본 표현 | 물리 검토 후보: 독립 row/owner/order/previous id/raw/ordered asset refs와 모든 독립 source list/get/registration references 보존. source_assets의 별도 관계 필요성 vs bounded ordered refs + FK/무결성 검증 비교. 실제 이관·보존·권한·부하 후 판단. |
| source_id를 LATEST/DRAFT/history로 대체 | 기존 H1~3 목록/독립 ID/불변 의미 소실, 현 계약에서는 부적합. 기존 wire/consumer 제거가 명시 승인되고 이관 검증될 때만 재검토. |

세 저장본 합의를 바꾸거나 모든 과거 레슨 본문을 보관하자는 것이 아니다. 기존 원본 API의 독립 생애주기만 보전하는 문제다. 최종 테이블 수 미확정.

## 4. 실제 wire / 설계 후보 분리
- H1 multipart 기존 AssetInput(part_name,rights_confirmed), server bytes 검증. 새로운 A14 manifest 후보는 내부 ingest 공유, 별도 legacy snapshot 강제 없음. 권리/자료 ID alias 검증.
- H4/H5 legacy closed RegistrationInput/PreparationEdit; source_id 필수. 신규 goal의 정확 query/target/operation, 조건부 LATEST 및 영향 승인은 기존 원본에 임의 삽입하지 않는다. 34 actual HOLD.
- H6 old action open/refresh/finish/close, generation, grant memory-only; H7 old approved literal true and key 1..128. READ 신규 명시 조회 계약은 old H7 쓰기 승인으로 위장하지 않음. 기존 H8/H9 stored GET 외부 접근 없음.
- H8 pinned Progress step_index/step_count/confirmed_steps/current_step object; 기존 독립 후보 current_step/completed_steps/total_steps 별도 비교. 진행 수는 사용자 보조, 완료의 근거 아님.
- A11/A12 exact R03 candidates save token/opaque type 및 generation. 0/NULL, existing UUID, no-change/409/410 원본 보존. 기존 R03 request_key max 미정, legacy H7의 max128을 무단 이식하지 않음.
- A17 summary only ended accepted, FAILED 분리; A18 current APPLIED verified facts + history derived proof. A32 query/observation/applicability/effect/access independent. mixed provenance cannot be coerced. 결과형 신규 projection은 IF HOLD.
- A29 access loss 이후 일반 owner status/receipt 제공 금지. 신규 receipt 종류/만료 범위 별도 승인·설계; H04.
- 정확 원본 $defs 및 OpenAPI components는 source pin에서 가져온다. 후보 출력 필드 원장은 구현 언어/DB 신규 필드 선언 아님. 실제 provider 계정 입력·복구/권한/동의·정리, goal 상세 실행 및 증거 join 미확정. full per-field content/value contract는 R02/registry, arbitrary JSON 허용 의미 아님.

## 5. 검증
194/194 통과: 고정 소스 정적 대조 41, 선택형 부정 입력/무손실 표현 모형 17, 34 목표 × 4 136. [재현 코드](r03-independent-api-detail-v02-check.cjs), [실행 결과](r03-independent-api-detail-v02-results.json). V8 실제 실행; 실제 HTTP/PG/Node/공식 CI/브라우저 실행, 이관, 전체 JSON Schema/계약 스키마 검증, 팀 direct ACK 미실행. 목표 테스트는 구조/semantic admission only, 실제 지원·허용·권한 및 proof 충족 시험 아님. 기존 CV12 결과 보전.

## 6. 다음 단계
CV03/04/06/07/08/09/11 기반 DB 물리 보완: 기존 source 저장 경계 포함한 정확 수용/대안, 3종 레슨 본 유지, save_token opaque string, 기존 command/영수증/역사·정확 anchor, txn/lock/CAS, field type/meaning/required/range/sample, 변경·부하/보존/이관. 아직 9개 관계 최종 확정 금지. CV05/06/07/08/10의 wire/provider/consumer 관련 IF와 실제 검증은 OPEN으로 이관. 팀원 실제 비교 후 결정 요청, 새 정책/제품 범위 승인 없음.
