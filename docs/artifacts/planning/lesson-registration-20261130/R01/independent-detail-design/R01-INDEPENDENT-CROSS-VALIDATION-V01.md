# R01 독립 설계 교차 검증 v0.1 (2026-12-01)
기준 8619b18f912572dc20a66b308671e690975cde57. 운영·평가까지 1차 작성된 독립안의 공통 원본/연결/의미/물리 수용 검토. **전체 설계 최종 합격이 아님.** [이전 v0.6](R01-INDEPENDENT-SIMPLIFICATION-V06.md), [아키텍처](R01-INDEPENDENT-ARCHITECTURE-V01.md), [운영·평가](R01-INDEPENDENT-OPERATIONS-EVALUATION-V01.md) 적용. 기존 원본·검증 결과 보전. [정형 검토 및 bounded overlay](r01-independent-cross-validation-v01.json) 적용 시 trace/트랜잭션 범위의 보완을 우선 참조. 제품/main/팀원/TASK/PR/실제 wire/DDL 변경 없음.

## 1. 검증 결과
- 원본 48 story/349 action/176 flow/34 external goal에 대해 단순 개수 외 실제 ID 집합, 행동 actor/SVO/story 소속, flow 이름·상태·종류, 목표 의미/범위/필수 semantic action/verification/추가 증거/실행 권한을 대조. 43 API와 아키텍처 method/path/read 구분·7 TX 원본 범위 대조. 실제 external 34 및 supplemental HOLD. 저장 GET runtime provider 없음.
- 7개 API↔story 역참조 불일치, N02 action story route 누락, US27/45 화면 소비 문맥 2건을 원본에서 재현. 기존 15개 무독립 story flow는 실제 미활성 조건부/외부 후보로 구분. 7개 연결 추가 및 1개 역참조 제거(US47 A15 일반 영수증 조회 보장 금지), 필요한 화면 문맥만 적용한 overlay 후 검사에 불일치 없음. 기존 API 경로/메서드/사용자 원장 변경 아님. 지원 조회 연결은 모든 경우에 해당 API가 호출된다는 의미 아님.
- 구조/원본 불일치 재현/보완 모형 23/23. [결과](r01-independent-cross-validation-v01-results.json) 및 [재현 코드](r01-independent-cross-validation-v01-check.cjs). V8에서 실제 읽은 고정 JSON에 함수 실행. Node/공식 CI 및 실제 제품 실행 없음.

## 2. 발견 사항 및 판단
| ID | 종류 | 상태 | 발견 및 보완 |
|---|---|---|---|
| CV01 | TRACE | CORRECTED_OVERLAY | API↔story 역참조 불일치 7건(스토리→route 5, route→story 2) 및 N02 행동 1건. 정확 사용 목적에 따라 7개 추가/1개 제거로 양방향 정합; 추가는 지원 조회 포함. 사용자가 새 정책 판단할 문제 아님. |
| CV02 | TRACE | CORRECTED_OVERLAY | US27 H8 및 US45 A15 화면 소비 문맥 누락; B21/E07/E08 등 15개 흐름은 독립 스토리 없음. UI02/05 story 및 UIX03 A15 정확 소비 보완; 15개 정책/비활성/외부 보류 문맥 명시, 활성화 없음. |
| CV03 | TRANSACTION | CORRECTED_DESIGN_NOT_PHYSICAL | A20/A23의 명령 key와 공유 연결 변경이 TX03A 후보의 command_records/lessons 범위에 없음; A21/A24/A27/A29/A30의 command_records가 TX05A에서 빠짐. 기존 테이블 재사용 및 정확 조건부 범위 보완. 수락/영수증과 변경의 원자적 쓰기·cleanup 별도. TX02B는 정확 외부 계정/대상/접근의 조건부 read/lock. 실 SQL/락/경합 검증 필요. |
| CV04 | COMPATIBILITY | BLOCKER_PHYSICAL | H1은 immutable SourceView 생성, H2/H3 독립 목록/조회, H4/H5 source_id 불변 참조 요구. 현 9개 관계 목록에 독립 source canonical 저장소 없음; DC02/03 참조만으로 복원/목록/기존 의미 보장 불가. H1 write로 분류 정정. 기존 저장소·wire 유지하고 현재 9개 테이블만으로 기존 호환 완성 선언 금지. 기존 source 저장 경계 유지/검증된 이관/실제 consumer 필요에 따른 추가 최소 관계 vs 승인된 wire 변경 비교. 전체 old lesson snapshots/history 오용 금지. 팀 직접 합의 후 물리 수 확정. |
| CV05 | COMPATIBILITY | OPEN_TYPED_CONTRACT | H4/H5/H6/H7 기존 registration/source/revision/job/ready, goal query/삭제 확장, auth-only 및 그룹/미수락 종료/직접 경로(UG01/02/03/07); 기존 원본 wire의 exact schema 변경 미합의. 기존 default wire와 expanded exact goal/purpose contract 구별. 34 goal operation/target/query/permission/required basis, 8 supplemental HOLD. 새 API 수를 미리 확정하지 않고 공통 책임 재사용; exact request/response/error/condition/normal+negative 사례 보완. |
| CV06 | COMPATIBILITY | OPEN_TYPED_CONTRACT | A18 mixed RegisteredTarget provenance, legacy FAILED/NOT_REACHED 및 Snapshot 의미 손실(UG05); v0.6 current facts + history proof 필요. 값/부재/미확인·별개 관측/효과/goal/access 상태를 lossless response로 투영; 기존 단일 version/time을 발명하지 않음. 버전 계약 조율, history anchor 조회/retention/실제 이관. |
| CV07 | TYPE | OPEN_TYPED_CONTRACT | A11 save_token 기존 opaque string vs 물리 UUID; edit_id 정확 context, 명령 resolution/expired, 일부 대표 응답의 L1 등 UUID/opaque 예시 구별 미완료. full type/required/range/sample, ID alias와 legacy wire/DB round trip; exact save conflict/receipt/410 no lesson_id. UI 정상 경로 추가 확인 강제 금지. |
| CV08 | LIFECYCLE | OPEN_HOLD | H04 삭제/정리/보존: A29 접근 상실 이후 receipt/status 확인 방법, 정확 cleanup와 보존/파기 미확정; A21 계정 해제와 대상 관리 관계 독립. 계정 삭제 후 기존 일반 receipt 조회 약속 제거. 업무 결과·보호·정리 별개, 무단 재인증/접근 금지. 필요한 제한 상태 전달 근거/법적 보존·권한·backup·참조 검증. |
| CV09 | EVIDENCE | OPEN_PHYSICAL | v0.4 sample에는 v0.6의 당시 binding 및 committed APPLY_OBSERVATION anchor 부족; DC05 explicit env/qualification 및 DC09/10 정확 guard 후보 미합성. 현재 확인값/history 분리 유지; 기존 모형 PASS를 실제 이관/검증으로 사용 금지. 적격 proof chain/current&historical binding, 원자 anchor 및 불명/지연/삭제 경쟁 테스트. |
| CV10 | MINIMALITY | OPEN_CONSUMER_REVIEW | H1/A14 자료 ingest 중복·UG06, 외부 삭제/조회 별도 R03 convenience routes, 43 후보의 full payload/소비 필요 검증 미완. 기존 H1~H9 보전, 공통 ingest/goal pipeline 재사용. 별도 외부 플랫폼 route/불필요 화면/전체 과거 본문/평가 table 금지; 소비자 검증 전 기존 endpoint 삭제 금지. |
| CV11 | EVALUATION | OPEN_EVIDENCE_CONTRACT | SV 71 측정의 실제 독립 기회/manifest·env/revision·정확 사건 결합/권한·retention·계측 경계 미완; 실제 사용자 평가 금지 유지. SV v0.3.1 7/6/30/4 유지. history refs 및 승인 평가 저장소의 exact typed contract, 운영 기록 최소화. 실제 SV-W09/자동 알림 0; 수치값 설정하지 않음. |
| CV12 | TEST_MODEL | OPEN_REPLAY_SUPPLEMENT | 기존 선택 모형의 typed guard/관측·코호트 반례가 별도 추가 검증에서 재현됨. 기존 모형 결과는 과거 범위 보존. 다음 보완 검증에 strict typed guards 및 부정 입력/독립 evidence 명세 추가. 실제 제품 결함/실제 통과라고 선언 금지. |
| CV13 | RUNTIME | OPEN_ACTUAL_VERIFICATION | 실제 PG JSONB/CAS/lock, 브라우저 dispatch/fence/IPC·OS/egress, 보안, 실제 HTTP/OpenAPI, 22 gate와 직접 ACK 미실행. 모형 순서 검사와 실제 경쟁·성능 시험 분리. 실제 허용/지원 확인 전 34 외부 목표 HOLD; PG/부하·이관·운영 보존 실검증, 구현 범위별 gate 준비. |

특히 CV04는 최종 물리 9개 관계 후보의 충분성 판단에 중요한 미해결 사안. 기존 H1은 owner별 독립 불변 source 생성, H2는 독립 목록, H3는 정확 source_id 조회, H4/H5는 고정 source 참조. 새 LATEST/DRAFT의 내용만으로 기존 immutable SourceView 이력을 보전할 수 없다. 기존 source 저장소를 보전하며 실제 소비와 이관 검증 전 9개 물리 구조가 기존 API까지 완전히 수용한다고 판단하지 않는다. 새 논리 레슨 버전 관리로 확대하지 않고 필요 최소 구조 또는 별도 승인된 계약 조율을 비교한다.

## 3. 적용 보완
- **TX03A:** A23 공유 대상 레슨 연결 및 A20/A23/A22(실제 command receipt 적용되는 경우) 등 명령의 정확 변경/수락/영수증을 같은 commit으로 연결. lessons는 공유 연결 쓰기 시만, unrelated row lock/write 금지. 별도 A22 observation/receipt transaction boundary 구체화 필요.
- **TX05A:** A21/A24/A27/A29/A30의 request key 기반 명령 수락/결과와 정확 해당 lifecycle/link/access 변경·history를 원자 연결. cleanup 완료와 명령 수락 별개. 삭제 요청 거부 시 제한 재평가. 외부 계정 연결 해제 자체로 대상 관계나 APPLIED 자동 제거 금지.
- **TX02B:** 수락 시 해당 목표의 권한·정확 계정/대상/부모/공유 영향·현재 세대 및 claim/deletion 보호 근거를 필요한 범위에서 읽고 조건을 동일 원자적 경계에 재검증. 신규 DB 락/쓰기 일괄 강제 아님. 외부 I/O는 트랜잭션 밖. 실제 PG/동시성 HOLD.
- **H1:** 기존 H1은 immutable SourceView 생성 쓰기. read/legacy 표기 제거. AC03→AC07→AC10 private asset 및 기존 source 저장 경계 사용; 9관계 물리 후보에서 canonical immutable SourceView 독립 생애주기 미해결. H2/H3/H4/H5 기존 ID/wire 보전. 새 source snapshot을 history 또는 DRAFT/LATEST/APPLIED에 우회 저장 금지.
- **ARCH-ASSET:** route의 직접 provider AC07 유지, AC10 자료 저장소에 대한 transitive dependency와 권리/bytes 검증을 명시. 새 provider 직접 접근/중복 파일 업로드 아님.
위 보완은 논리적 atomic write/read 경계 후보이고 실제 PG lock/DDL/제품 변경 아님. CV01/02의 정확 변경은 정형 원장 참조. 기존 서비스 범위/3종 저장본/운영 최소 근거/실제 지원 HOLD와 새 정책 판단 조건 유지. 기존 원본 참조를 대체할 때 정확 영향만 적용, 추가 저장 테이블이나 임의 wire 변경 미채택.

## 4. 후속 작업
1. 상세 API 계약 검증·보완: H1~9 기존 schema exact 비교, CV04~08, UG01~08, 34 goal/SX의 요청/응답·오류 및 권한/영향 범위; full typed schema/sample/legacy roundtrip, 소비자별 최소화.
2. 통합 물리 설계: v0.6 + DC01~12 + CV03/04/06/07/08/09/11; 테이블/필드 타입·의미·필수 조건/범위·sample·변경/부하·권한·보존, 실제 schema·fixture/validator 및 PG 실행/경합/부하/이관 가능한 범위.
3. 독립 설계 최종 검수: 공통 C01~08/IF/HOLD, 기존 SV 7/71/30 및 22 제품 gate 참조, 실제 실행과 모형 구별. 팀 상세 비교 전 미합의 구간/남은 제품 증거 명시.
CV12 별도 검증 결과는 후속 모형 보완에서 연결. 지금 정책/제품 범위/수치 목표의 새 결정 요청 없음; CV04 등 실제 유효 대안의 차이 확인 후 필요 시 판단. 팀원 직접 ACK·실제 외부/PG/HTTP/보안/부하/수용시험 미완료.
