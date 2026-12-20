# 17 API 시퀀스 데이터 흐름 정적 검증
대상 sequence blob a8f432d9408c0c009784c0cee560a81c9ab0dd2f, detailed contract ac66df429d6bc48d31245ba73ac4fb65c4ae5cfe, module interfaces bb28f73dd221f0dafdbe8a823598a7e960e53f38. 직접 문서 대조. 출처/필요성/충분성/정합성/연속성 기준. PASS는 구현 보증 아님.
| API | 판정 | 근거 및 보완 |
|---|---|---|
| A01 | 부분 | CSRF cookie 및 proof 검증 결과, DB active/absent/retired 분기 명시; Google 호출은 키 조회 필요 시만 |
| A02 | 부분 | DB account facts 반환 및 A2/A3 내부 결과와 HTTP projection 구분 |
| A03 | 부분 | retirement gate 및 동일 transaction의 L5/O1 참여, cleanup obligation과 실제 결과 구분 |
| A04 | 부분 | Origin/CSRF 검증 입력 및 waiting work safe stop, accepted running 독립 처리 |
| L01 | 부분 | UI body, DB UUID/commit 반환, Location 및 내부 결과와 HTTP 분리 |
| L02 | 부분 | DB row 반환, O2 exact link scope, review/student_requests projection 및 changed/attempted_at 조건 |
| L03 | 부분 | DB row 반환, full observation, platform anchor projection, record_id 제거 |
| L04 | 부분 | UI body, L7 protected refs 및 commit outcome 반환; 미연결 자료 보존 |
| L05 | 부분 | L04와 동일 + nonempty latest 검사 |
| L06 | 부분 | owned active gate, commit outcome, external posts untouched |
| L07 | 부분 | absent draft no-op, last draft conflict, material pointer removal |
| P01 | 부분 | DB rows/evidence 반환, IMPORT 독립 support, anchor invariant 미검증 |
| W01 | 실패 | L2 입력/반환 누락, support gate 누락, DELETE/CREATE/UPDATE 대상 분기, O1 preparation failure와 per-target result 구분 |
| W02 | 실패 | AccessDecision 생산 전 소비, P2/L2 반환 누락, 로그인 재검증/timeout 및 수락 실패 분기 누락 |
| W03 | 실패 | 동일 preparation replay 분기 누락, D8 순서/재확인, claim 기록 전 외부 쓰기 금지, D7 nonconfirmed END 누락, L6 rollback/unknown 및 대표 END 집계 누락 |
| W04 | 부분 | O2 중복 반환, live state producer 및 lost ownership 구분, END 우선/결과 union projection |
| I01 | 실패 | P2/D8/D7 입력 출처 누락, 역변환 실패에도 L6 호출 가능, 신규/기존 저장 실패 및 모든 대상 END 누락 |
## 보완 우선순위
1. W01/W02/W03/I01 필수 생산자와 분기 보완. 수락 전 오류는 HTTP, 수락 후는 대상 결과. 모든 수락 대상 END 또는 복구 의무.
2. A/L/P 내부 결과와 HTTP projection 분리, DB 응답 및 조건 명시. 불필요한 미사용 O participant 제거.
3. W04 durable/live 구분, 중복 O2 응답 제거. 사용자 로그인 완료는 D8 재검증 후만 진행.
4. P anchor 보존/이관 및 L6 transaction, I01 역매핑 실제 규칙, live state authority는 별도 구현/데이터 검증 필요.
정적 판정: 17개 대조, 부분 13, 실패 4, 완전 통과 0. 현재 설계는 보완 필요. Mermaid 렌더, 자동 schema, 실행/DB 검증 미수행. 기존 설계 변경 없음.
