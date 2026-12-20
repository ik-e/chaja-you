# 시퀀스 상세 데이터 매핑 검토본
기준 MODULE-INTERFACES-V04 bb28f73dd221f0dafdbe8a823598a7e960e53f38, DATA-SEMANTIC-CATALOG-V02 d2e750d819bf8155216ec840314b11f6daa4f582, REQUEST-DATA-FLOWS-V02 8ed9e9ee1778c383c86eb7b23a674e124d7674f6, 최신 상세 계약 ac66df429d6bc48d31245ba73ac4fb65c4ae5cfe. 기존 통합 계약의 논리 타입을 재사용. 아래 각 행은 송신→수신, 데이터/출처→사용처. 물리 schema 미정은 명시.
## 공통
UI cookie → A2: 검증된 account_id, resource(요청 path/body), action(method/operation) → AuthorizedContext(서버 내부, 대상/행위 제한). 계정 ID는 클라이언트 입력 아님. O1: recording context,event_type,action(REQUEST/TASK),facts,record_refs → RecordId; RESPONSE/END action null 최신 DB 기준. O2: context,query,record_id? → RecordFacts[]. 오류는 내부 근거에서 안전한 code/message로 투영. 모든 쓰기 성공은 커밋 근거 필요.
## 계정 및 레슨
| API | 호출 및 입력 출처 | 출력 및 소비 |
|---|---|---|
| A01 | UI→A1 GoogleProof(credential, CSRF 검증); A1→NF007 verified sub; accounts 조회/생성 | 계정 활성/커밋→세션 sub/iat/exp/iss/aud/CSRF hash→303 cookies; retired 거절, 복원 없음 |
| A02 | A2→A3 context; NF007 account_id | 활성 계정 사실→200 null; 실패→오류 |
| A03 | A2→A5 context; A5→L5 restricted context, owned lesson IDs, ALL; O1 retirement facts | 계정/레슨 retired_at 및 기록 원자 커밋→200 cookie 만료; cleanup obligation→정리; 외부 삭제 없음 |
| A04 | UI→A4 session cookie, Origin/CSRF | 검증 결과→cookie 만료; 연결 정리 별도, 서버 revocation 결과 요구 제거 |
| L01 | A2→L1 context,snapshot_type,Content,Material[]; L1→L7 selected snapshot,proposed materials,protected links | L7 validated merge→lessons insert UUID/account_id/snapshot/materials→201 lesson_id |
| L02 | A2→L2 context; lessons account_id/active filter; L2→O2 context,current linked targets | lesson rows + RecordFacts→title,snapshots,review/student_requests observations→list |
| L03 | A2→L2 context,lesson_id; L2→O2 context,exact applied targets | rows + RecordFacts→draft/latest/applied/materials/observations; record_id 제외 |
| L04 | A2→L3 context,lesson_id,Content,Material[]; L3→L7 draft,proposed,protected links | merge→draft/materials atomic commit→200 null |
| L05 | A2→L4 context,lesson_id,Content,Material[]; L4→L7 latest,proposed,protected links | merge→latest/materials atomic commit→200 null |
| L06 | A2→L5 context,lesson_id,ALL | retired_at commit→200 null; snapshots 보존 |
| L07 | A2→L5 context,lesson_id,draft | other snapshot existence + material refs→draft null/scoped links commit→200 null; last snapshot conflict |
| P01 | A2→P1 context,ListQuery(account scope); platforms rows + support evidence | PlatformView→stable platform_id,name,operations; evidence insufficient unverified |
## W01 준비
| 송신→수신 | 입력/출처 | 출력→소비 |
|---|---|---|
| UI→RC | operation,Target[] | A2 및 대상별 반복 |
| RC→L2 | context,lesson_id | latest Content,Materials,applied target,change basis→D2/D3 준비 |
| RC→P2 | platform_id,purpose,target? | ReferenceSnapshot + SupportFacts 필요(기존 P2 output은 snapshot만 명시, support 제공 위치 미확정) |
| RC→D2 | context,content,materials,snapshot,support,purpose,target,lesson_id,account_id(context),request correlation, fixed rules blob, current max version; UPDATE exact applied URL; observations? only available | run_status/readiness, items,unresolved,pins,signals,feedback,error→RC projection; task_overrides 없음(기존 계약 optional) |
| RC→O1 | preparation basis: selected targets, PlanItems,pins,approval effects,ownership,expiry | RESPONSE record ID→preparation_id; 실패 시 승인 ID 금지 |
| RC→UI | items→inputs, unresolved→missing/errors, readiness+checks→executable, impact→effects | 사용자 선택/승인 |
DELETE D2 미호출; applied exact target, support, effect/retirement basis 필요. W01 외부 조회 없음. D2 target 후보 중 실제 연결과 다른 URL 승인 금지.
## W03 실행
| 송신→수신 | 입력/출처 | 출력→소비 |
|---|---|---|
| UI→RC | preparation_id,Target[] | O2 owned preparation, selected subset |
| RC→D3 | context,prepared,target,purpose,confirm=true(명시 요청),reference_basis,impact | ApprovalScope→수락 및 실행; 변경 시 409 |
| RC→O1 | REQUEST/RESPONSE/TASK facts, refs, selected approval | work_id=REQUEST id; durable acceptance→202 |
| RC→P2 | platform_id,purpose,target | current ReferenceSnapshot→D8/D4~6 |
| RC→D8 | context,target,purpose,work,execution | AccessDecision→D1/D4~6; login required→interaction |
| RC→D4/5/6 | context,work,approval,execution,reference,access; prepared for CREATE/UPDATE, exact target UPDATE/DELETE | AttemptEvidence→D7; credential not payload |
| D→D7 | context,goal,target?,approval,attempt,attempt_state,observations,observation_scope,execution,identity_match | CurrentObservation,VerifiedEffect?,goal_outcome→L6/O1 |
| D→L6 | context,lesson_id,basis,record_id,target,confirmed VerifiedEffect | applied/materials commit result→external_effect/applied_update; record_id atomic END allocation unresolved |
| RC→O1 | per-target END and representative END, exact confirmed effects,errors,refs | W04 result projection |
| D→browser | isolated work resource, approved actions | observation/attempt facts; release result→O1/N1 if failure |
R03 P3 failure feedback and S04 candidate only existing integrated scope, no AI direct effect. Unknown transmission no repeat. D8 login interaction state producer/expiry/resume proof exact interface pending.
## W02 조회
UI→RC targets(platform_id,lesson_id?)→A2/O1 acceptance work_id. RC→L2 context,lesson_id?→exact applied target or owned link facts. RC→P2 platform_id,READ,target?→ReferenceSnapshot. RC→D8 context,target,purpose,work,execution→AccessDecision. RC→D1 context,target,execution,snapshot,access,observation_scope=list|detail→target, Evidence[]. D1→D7 context,goal,target,observations,scope,execution,identity_match→CurrentObservation/goal_outcome. RC projects scope items URL/title/lesson_id/observation/error; unknown linkage omit ID. O1 target and representative END→W04. No L6 mutation. Existing Target type list scope without URL needs explicit union check.
## W04 결과
UI→RC work_id→A2/O2 context,record_id/query→REQUEST, TASK, END facts. END→operation/status/results. Active runtime state→accepted/running/interaction_required; source contract missing for live ownership and authorized remote view URL/expiry. No external calls. Inconsistent state 503. Historical END immutable.
## I01 불러오기
UI→RC source work_id, selected platform_id/url/destination UUID|null→A2/O2 exact owned confirmed READ evidence, destination check, O1 acceptance→new work_id. RC→P2/D8/D1/D7 same read inputs as W02 detail→verified external content and target evidence. Reverse mapping observed fields→Content/Materials with provenance: existing integrated D2 forward only, new internal contract gap, no AI assumption. RC→L6 existing destination context,lesson_id,basis,record_id,target,confirmed; new destination UUID allocation and applied-only create not covered by existing L1/L6; extension gap. Confirmed atomic save and END→W04 import result. No external write.
## 정적 검토 판정
17/17 API에 producer/consumer 경로 매핑. 기존 계약 이름 및 입력/출력 의미 재사용. 미해결: P2 SupportFacts 공급, D1 list Target union, D8 live interaction state, W04 live state authority, I01 reverse mapping/new applied-only save, L6 record_id allocation/atomicity, stable platform ID projection. 기존 상세 계약 및 seq 문서 미변경; 이 문서는 시퀀스 보완용 상세 매핑. 모든 내부 타입의 실제 필드 스키마/조건/렌더/실행 검증 미완료. 개별 팀원 설계 재검토 없음.
