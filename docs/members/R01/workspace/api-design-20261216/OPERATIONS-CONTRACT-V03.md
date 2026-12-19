# Operations 상세 계약 V03 — 기록 사실 및 데이터 후보
기준: OpenAPI V16 (L01–L06 반영), MODULE-INTERFACES-V04 (Q05 정렬 반영), OBSERVABILITY-V01, 기존 V01. 4종 기록, 8개 물리 컬럼 유지. 업무 근거 전용; 큐/실시간 상태/자원 지표 제외. 아래 action은 기존 요청/업무 목적에 대한 논리 표기이며 신규 enum 확정 아님.

## 공통 데이터 및 참조
REQUEST: 실제 수신한 정제 요청의 필요한 값, request_id(추적), 대상 및 변경 기준. RESPONSE: 실제 생성한 응답의 필요한 값, HTTP status(외부 API만), 첫 record_refs=REQUEST.id. TASK: 독립 업무의 실제 수락 또는 시작 사실, 대상/범위/기준 중 이전 기록에 없는 값; 실제 요청이 있으면 첫 ref=REQUEST.id, 독립 시스템 업무는 요청 참조 없이 허용; 추가 ref=관련 기존 기록. END: 첫 ref=TASK.id, outcome(SUCCESS/FAILED/UNKNOWN 기존 SQL), result(해당 업무 결과), errors(실제 오류, 비성공 시 필요). 사용자 목표 outcome은 기존 API enum으로 별도 보존. 성공한 관측 업무가 외부 효과 불명이라는 판단을 반환할 수 있음. 기록 부재는 미실행 증거 아님.
id/account_id/version/type/action/record_refs/data/created_at 유지. account_id는 신뢰된 계정 또는 미식별 null. created_at은 기록 시각; 관측/시도 시각이 다르면 실제 시각을 result에 보존. REQUEST/RESPONSE/TASK/END의 데이터는 기존 API/모듈 계약의 실제 JSON을 직접 저장한다. 금지된 비밀정보만 제외하며 별도 업무 데이터 projection을 만들지 않는다. 가변 원본의 과거 값이 필요하면 최초 기록에 고정 값 보존, 이후 참조. 오류는 기존 Error/Issue의 code 또는 cause, phase, impact, resolution_owner, 안전한 evidence만; 원문 예외/비밀 제외.

## 요청별 기록 대상 (19/19)
| 요청 | REQUEST | RESPONSE | 독립 TASK → END (필요 시) |
|---|---|---|---|
| Q01 로그인 | request_id, 인증 방식만 | HTTP status, 성공/실패, 안전 오류; 계정 ID 미노출 | 계정 생성/복구 실제 변경 → 결과; 인증 증명/세션 비밀 금지 |
| Q02 계정 조회 | 정상 제외 | 정상 제외 (204, 본인 계정 식별자 미노출) | 중요 권한 거부 사건만 |
| Q03 로그아웃 | 자체 종료 요청 | 최초 처리 200 Cleanup; 알려진 무효 세션 반복 204 및 쿠키 만료 (정리 세부 결과 비노출) | 자체 자원 회수 → 결과(독립 수행 시) |
| Q04 레슨 생성/저장 | LessonCreate 또는 DraftSave/LatestSave의 kind/content/materials 및 lesson_id 해당 시 | lesson_id, 저장 결과, 오류 | 비동기 또는 독립 저장 시도만 → 실제 결과; 동기 원자 저장은 요청/응답으로 충분; 자료 추가·교체·제거는 Q04 저장 요청에 포함 |
| Q05 레슨 조회 | 정상 제외 | 정상 제외 | 중요 권한 거부 사건만 |
| Q07 레슨/본 폐기 | lesson_id, kind 또는 ALL | Mutation 결과, 실제 폐기 범위 | 독립 작업일 때만 |
| Q09 플랫폼 조회 | 정상 제외 | 정상 제외 | 중요 오류만; 업무에서 사용한 Reference는 해당 업무에 기록 |
| Q10 준비 | PreparationGoal purpose/target/lesson_id/supplement 해당 시 | Preparation status/purpose/target/provenance/impact/items/unresolved/readiness/preparation_ref/required_action 해당 시; 실행 후보는 preparation_ref 아래 서버 보관 | 독립 변환/관측 필요 시 → 결과/근거; 후보 중복 금지 |
| Q11 접근 확인 | ExternalAccessCheck | AccessResult | 독립 접근 판정 시 → 비밀 없는 근거 |
| Q12 외부 관측 | ExternalObserveRequest | Observation 또는 오류 | 독립 관측 시 → Evidence; 응답은 동일 사실 참조 |
| Q13 실행 | command_ref, goals의 goal/read_scope/approval 및 후보 참조; 후보 원문은 기존 준비 기록과 일치 확인 후 참조 | Acceptance 또는 AcceptanceDecision/Error; HTTP status | 수락 목표 → 최종 결과; 실제 외부 시도/검증/내부 반영은 독립 근거가 필요할 때만 하위 TASK/END |
| Q14 상태 조회 | 정상 제외 | 정상 제외 | 신규 실행 없음 |
| Q15 신규 검증 | work_ref, VerifyRequest | VerificationResult | 신규 관측/검증 → 현재 관측과 과거 효과 판단 구분; 확인 범위 반영 → 결과 |
| Q16 계정 폐기 | 대상 계정 및 요청 | AccountRetirement | 독립 자원 정리 → 결과 |
| S01 Reference 관측 | 운영자 요청, 정확 플랫폼 행/Reference.version, 범위 | 내부 응답 실제 존재 시만 | P3 관측 → changed/candidate/evidence; P4 보류 |
| S02 자원 회수 | 실제 독립 내부 요청 시 대상/원인 | 내부 응답 실제 존재 시만 | 회수 대상/범위 → cleanup 결과 |
일반 조회 제외는 정책 후보. 중요한 보안 거부는 최소 정제 REQUEST/RESPONSE 또는 관련 업무 END에 기록; 미식별 계정 허용. 독립 시스템 TASK는 실제 관련 기록만 참조하며 가상 REQUEST를 만들지 않는다. 기존 SQL은 일반 TASK의 빈 배열을 허용한다.

## Q13/Q15 핵심 근거의 정본 배치
- Q10 RESPONSE: Preparation의 고정 후보/기준/영향. preparation_ref는 해당 기록의 외부 표현 후보. Q13 REQUEST는 승인 확인값과 후보 참조를 보존. 승인 범위 재검증 결과는 실제 판정 근거가 필요한 경우 TASK/END.
- Q13 목표 TASK: goal index, 수락된 목적/대상, 정확 Reference 행 ID/version, 승인 참조; work_ref/goal_ref는 기존 기록 ID 외부 표현 후보. 수락과 실제 실행은 구분.
- 실제 시도 TASK/END: D4/D5/D6/refresh의 제한 범위, 실제 시도 여부 및 안전한 AttemptEvidence; 전송 오류는 외부 효과와 분리. 시도 여부 unknown이면 재쓰기 금지.
- 검증 END: D7 CurrentObservation/VerifiedEffect 중 해당 값, exact target, observed_at, 확인 범위/내용/근거. applied.record_id는 이미 존재하는 이 검증 END 참조 후보. 현재 관측과 과거 인과 판단 별도.
- 내부 반영 END: L6의 lesson_id/target/검증 record_id/변경 기준/실제 반영 결과. 검증 결과 원문 반복 금지.
- 목표 END: ExecutionResult의 attempt/effect/outcome/applied_update/cleanup/reason 및 근거 참조. 동일 사실은 하위 END 참조로 재구성 가능해야 함. API 응답 및 내부 모듈 결과 계약을 그대로 재사용한다. 기록 전용 메타데이터만 별도로 정의한다.
- Q15는 신규 검증 기록만 추가; 기존 목표 END 불변. 확인된 현재 범위만 applied 동기화 가능, 과거 인과 불명과 독립.
- 요청/응답 유실, 중복 요청은 기존 command_ref 및 기록 참조 사용. 기록은 큐/락/실시간 상태 자체가 아님. 실제 전달/선점 수단 별도 설계.

## 운영 통계 근거
계정/생성/플랫폼 수요/수락 목표/종료 결과/수락~종료 시각은 위 기록으로 집계. 추가 사용자 조치 발생 사실은 관련 목표 END 또는 실제 요청 참조로 보존(없음 단정은 관측 범위가 충분할 때만). AI 사용 여부/후보 채택/예외 복구 결과는 해당 변환·관측·실행 END에 필요한 최소 요약만; 시스템 토큰/비용은 telemetry 정본. 업무별 비용 귀속 및 사용자 절감 시간은 근거 확보 전 미지원. CPU/RAM/RPS/큐 길이/전체 프롬프트/DOM/인증정보 저장 금지.

## 기록 실패
필수 요청/승인/수락 근거를 기록할 수 없으면 외부 쓰기 시작 금지. 외부 효과 후 기록 실패는 효과를 실패로 바꾸지 않으며 안전한 운영 사건 알림 및 허용된 재조회로 복구; 재쓰기 금지. 내부 변경과 필수 결과 기록은 가능한 동일 DB 트랜잭션. 응답 생성 기록은 실제 클라이언트 수신 증거가 아님.

## 남은 검증
16 요청 매핑 완료(정적). 정확 action enum, END outcome별 JSON schema, 기존 SQL claim/refs 제약, 내부 사건 연결, 기록 실패 시 복구 및 16 요청 실제 사례 검증은 미완료. V01의 큐/claim 관련 후보는 별도 실행 제어 설계로 이관 검토; 물리 DB 변경 없음.

## V03 사례 검토 반영 (OPERATIONS-CASE-REVIEW-V01)
| 사례 | 보완 계약 | 남은 구현 조건 |
|---|---|---|
| 01 최초 로그인 | 인증 전 REQUEST.account_id=null, 성공 RESPONSE.account_id=실제 검증된 계정 ID. Q01 성공 응답에 한해 null→계정 연결 허용; 기존 REQUEST 불변. 실패/미식별 응답 null. 기존 계정 A→B 금지. | SQL pair guard 예외 및 신뢰된 writer의 인증 결과 검증 필요. 계정 생성/복구와 응답 기록 원자 처리 검토. |
| 14 REFRESH | 실제 목표 목적 REFRESH, 정확 platform_id 및 Reference.version, 시도/효과 기록. execution_claim은 로그의 필수 데이터 아님. | 기존 CREATE/UPDATE/DELETE claim guard 유지, REFRESH 실제 실행은 동등한 충돌 보호 입증 전 비활성. 대체 실행 제어 검증 후 claim 제거. |
| 17 독립 자원 회수 | TASK→END, 요청 없으면 빈 record_refs 허용, 관련 근거가 있으면 실제 참조만. END 첫 ref=TASK. | 일반 TASK의 SQL 변경 불필요; writer 역할/소유 검증 필요. |
| 02 저장 응답 유실 | 불명 안내 후 Q05 목록/상세 조회; 현재 상태만 확인, 특정 저장 시도 성공 단정 및 자동 재실행 금지. | DB 장애 및 응답 유실 테스트 |
| 05 최신본 변경 | Q10 고정 후보와 실제 승인 범위 보존, Q13에서 최신 기준 비교; digest는 비교용이지 과거 원문 대체 아님. 변경 시 재준비/재승인 필요 여부 기존 계약에 따라 판정. | 후보 정본 및 참조 재구성 테스트 |
| 08 수락 후 미실행 | 목표 TASK는 수락 사실, 별도 실행 TASK는 실제 시작 사실. 미시도 입증 시 not_reached, 입증 불가 unknown. | 전달/실행 제어 검증 |
| 13 재전송 | 동일 계정/요청/command_ref와 동일 내용이면 기존 수락 참조; 다른 내용 충돌. 재전송은 새 업무 목표 생성 금지. | 원자적 중복 방지 검증 |
| 18 프로세스 중단 | 종료 기록 부재는 미종료/불명 근거일 뿐. 재시작 후 확인된 사실만 추가, 외부 효과 불명 시 재쓰기 금지. | 복구 및 실행 상태 제공자 미확정 |
| 19 사용자 개입 | 추가 조치 실제 발생 기록 또는 관련 요청 참조; 관측 범위 부족 시 무개입 여부 unknown. | 조치 관측 범위 검증 |
| 20 기록 실패 | 필수 사전 근거 실패 시 쓰기 금지. 외부 효과 후 실패 시 기존 효과 판단 유지, 안전 알림 및 재조회. 시스템 로그는 정본 대체 불가. | 장애 복구 및 재조회 테스트 |
Q01 공개 응답에 계정 ID가 없으므로 응답 기록의 계정 연결은 인증 처리기가 검증한 ownSession 문맥에서만 내부적으로 수행한다. 이는 HTTP 응답 필드 변경이 아니며 SQL 변경/런타임 writer 검증은 별도다.
END outcome은 해당 TASK의 수행 결과이며 외부 효과와 구별한다. 목표 TASK의 confirmed→SUCCESS, failed/not_reached→FAILED(목표 미달 사유 필수), unknown→UNKNOWN(불명 사유 필수) 후보. 검증 TASK가 정상적으로 불명 효과를 판정하면 SUCCESS 가능. 기존 SQL의 errors는 실제 오류 또는 비성공 사유의 안전한 표현으로 제한한다.
## 후속 상태
기록 계약 수준 보완 10건. 실제 SQL/실행 제어 검증 완료로 간주하지 않음. action registry와 data schema는 다음 단계. 4개 테이블/32컬럼 유지.


## R01 API 결과 재생 계약 (TASK-071)

`X-Request-ID`는 추적 전용이다. Q13은 `command_ref`를 사용하고, Q16만 인증 폐기 후 결과 회수용 `Idempotency-Key`를 사용한다. Q13은 `command_ref`, Q03은 세션 ID, Q10/Q12/Q15는 새 비실행 결과를 만든다. 계정·연산·정규화 요청에 키를 묶어 같은 요청은 저장된 결과를 반환하고, payload가 바뀌면 409로 거절한다. Q16 폐기 후에만 128비트 고엔트로피 키가 해당 계정 폐기 결과만 회수한다. 새 동작은 허가하지 않고 키 원문은 저장·로그하지 않는다. Q03은 이미 폐기된 같은 세션에 204와 쿠키 만료를 반환하고 완료된 자원 정리를 반복하지 않는다. 최초 응답 유실 뒤 반복 응답은 정리 세부 결과를 복구하지 않으며, 알 수 없는 정리 단계는 기록·운영 알림 경로에서 추적한다. 키와 결과는 연결된 TASK/END 및 준비·관측·검증 결과가 재생 가능한 기간 동안 함께 보존한다.


## TASK-071 문서 동기화 재검토 (2026-12-18)

- HTTP 작업은 19개다. Q01/Q02 성공 응답은 204이며 계정 식별자를 공개하지 않는다. Q10 응답은 공개 candidate 중복 객체가 아니라 Preparation의 단일 review projection과 preparation_ref를 반환한다.
- Q04 POST 생성 응답 유실 뒤 Q05는 현재 상태 조회다. 조회 결과만으로 특정 요청의 성공을 증명하지 못하면 unknown을 유지하고 자동 재실행하지 않는다. 동일 내용 레슨이 겹치면 결과 연결은 보장되지 않는다.
- Q03 204 반복 경로는 OpenAPI response 목록에 명시한다. 세션 종료 목적은 달성되어도 미확인 자원 정리 단계의 세부 결과는 반복 응답으로 복구되지 않는다.
