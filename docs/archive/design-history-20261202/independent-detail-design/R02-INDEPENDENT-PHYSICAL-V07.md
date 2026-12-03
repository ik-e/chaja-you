# R02 독립 DB 물리 설계 v0.7 — 기존 원본 호환성 포함 (2026-12-01)

기준 2b513fd1a5641352fb6aab656723848c898a86e0. R01 독립 설계 작업, CV03/04/06/07/08/09/11 및 API v0.2 보완. **물리 통합 후보, 제품·팀 채택 아님.** [DDL](r02-physical-v07-schema.sql), [전체 컬럼 사전](r02-physical-v07-data-dictionary.json), [통합 구조 필드 사전](r02-physical-v07-json-schemas.json), [트랜잭션·부하·이관 검토](r02-physical-v07-plan.json), [합성 delta fixture](r02-physical-v07-fixture.json). 기존 9관계 원본/v0.6/DC/API/검증 결과 보전.

## 최소 구조 판단
- 9개 도메인 관계 유지; 현재 레슨의 DRAFT/LATEST/APPLIED 3종 유지. 기존 SQLite 원본은 H1~3 독립 원본 및 H4/H5/승인 source_id 실제 의존. 호환성 저장 책임 1개 `legacy_sources`를 추가한 **10관계 통합 우선 후보**. 기존 저장소는 승인된 무손실 이관 전까지 별도로 유지. 실제 전체 배포 테이블이 10개라는 뜻 아님.
- 자료 재사용은 ordered_material_ids uuid[] 및 materials legacy_asset_id(opaque)·legacy_rights_confirmed(당시 확인)로 복원. 기존 immutable digest/mime/size/dimensions, exact owner/ordered refs, previous source, timestamp/ID/cursor 보존. 현재 권리는 당시 확인과 별도. works.legacy_contexts는 기존 preaccept registration/source/revision/준비 투영; 기존 ID를 UUID로 바꾸거나 미지원 등록에 목표 수락 생성 금지. provider/active context/mapping/legacy Result exact reconstruction HOLD.
- 9개만으로 H1~3을 수용 불가(기존 저장 경계 유지 제외). 10 후보에서 배열 원소 FK 없음: 제한 writer, exact owner/refs, source/material/retirement 경합의 실제 PG 시험 필수. 실패/부하 문제시 11번째 source_material_refs(순서·복합 owner FK·역참조 인덱스) 비교. 절대 최소 입증 아님; global claim/legacy registration uniqueness도 실제 안전/부하 미확인.

| 관계 | 컬럼 수 | 역할 |
|---|---:|---|
| accounts | 7 | 자체 이용 계정 식별·소유·권리 제한 |
| lessons | 10 | 레슨별 독립 통합 입력과 편집본·최신본·반영본 |
| materials | 12 | 불변 내부 자료 객체와 권리/파기 예약 |
| legacy_sources | 6 | 기존 H1~H3 독립 불변 원본 정본과 H4/H5 source_id 참조. 레슨의 네 번째 저장본이나 모든 과거 최신본 아님. |
| external_accounts | 10 | 검증 외부 계정의 소유별 관리 연결과 전역 정규 식별 |
| external_targets | 11 | 정확 외부 대상과 개별 레슨 관리 연결 정본 |
| works | 14 | 한 요청의 목표 선택·준비·승인·수락과 목표별 현재 실행/효과 상태 통합 |
| access_contexts | 14 | 접근 문맥 식별·기대/검증 계정·권한·만료·폐기; exact multiple work/goal scopes in scope JSONB |
| command_records | 11 | 내부 변경/수락 명령의 단일 재확인 영수증 |
| history | 14 | 독립 운영 사건·관측·판정·근거·계측 원장; 기존 R02 history 보완 |

## 보완
- v0.6 현재 반영 사실만 유지, retired confirmed_fact/observation_pointer 제외; history.record_scope 당시 binding. DC05 source.environment 및 QUALIFICATION 별도 적격 사건; 정확 proof/order 비교. APPLY_OBSERVATION COMMITTED/NO_CHANGE anchor를 값 변경과 원자 저장; 이전 확인값/지연 관측/연결 해제 시 보호. 관측 시각이나 receipt만으로 확인 판정 금지.
- DC01 edit_id 및 save_token opaque 1..64; legacy closed API 요청 그대로. DC02 준비 basis/pinned schema, DC03 per-goal admission/legacy context, DC04 resolution proof/expiry, DC08 impact, DC09 logical effect key/required/assessment/guard, DC10 exact permission/access/consent, DC11 route basis, DC12 평가 manifest refs를 기존 구조 사전에 합성. 새 pinned-schema 참조/일부 provider-specific shape의 실제 positive fixture 및 전체 typed validator는 HOLD. 과거 fixture 전체를 새 정본으로 소급 변환하지 않음.
- TX01~05 및 TXL01의 조건부 실제 영향 범위 반영. A20/A23/A22 및 A21/A24/A27/A29/A30 수락/영수증/정확 변경 원자성, TX02B 조건부 lock/read. global account claim 순서, owner shared/exclusive gate, current binding, no external I/O in transaction. 기존 history 재사용; 별도 운영 테이블·새 관리자 기능 없음.
- 기존 UI와 고정 H8 진행 형식 차이 유지; pinned Progress exact refs; 실제 wire/DB 이관/IF 별도. 자체 계정 삭제 후 일반 receipt 접근 금지; 권한 상실/실제 정리/보존 분리.
- 사용자 요구: 전체 109개 컬럼과 96개 구조/443개 구조 필드의 역할/타입/의미/필수조건/범위/예시/변경 계약을 사전으로 보전. 실제 외부 지원·허용 전부 HOLD.

## 실제 검증 범위
- V8 정적/선택 모형 65/65 (정적 29, 선택 36). [코드](r02-physical-v07-check.cjs) 및 [결과](r02-physical-v07-results.json).
- 별도 로컬 SQLite in-memory synthetic source projection 14/14: 기존 정규화 source/asset 모델과 ordered array 후보의 조회/순서/소유자/권리/참조 검증; SQ14는 direct writer bypass로 dangling ref 재현, **결함 방지 검증 성공 아님**. 실제 PostgreSQL/배포/마이그레이션 아님. 시험 코드는 별도 재현 자료에 연결.
- 실제 PG 실행 환경 없음. PG DDL parse/execute, CHECK/typed validator/privileges, cross-row/claim/lock concurrency, query plan·p50/p95/p99·WAL/TOAST·dead tuple·load·retention/backup, legacy owner/bytes/cursor/HTTP roundtrip, IF ACK 전부 NOT_RUN. PWL01~06 synthetic 부하 조건 및 측정 기준 기록, 생산 수치 목표 아님.
- 기존 9관계의 설계 결과를 이번 결과에 합산해 제품 합격 선언 금지. 10 후보 채택 전 P1~P4 actual gate; 원본 보존 우선. 새 사용자 정책 결정 요구 없음; 물리 관계 수/구현 호환성은 증거 확인 후 팀 합의. 다음 단계 독립 설계 종합 검수에서 CV/UG/APV 잔여 HOLD 및 구현 검증 계획 추적.
