# Operations 상세 계약 V02 — 기록 사실 및 데이터 후보
기준: OpenAPI V15 (36a2b799814792672b1eeb2770b5cf5851f68c3d), MODULE-INTERFACES-V04 (234019a9d86396eeb80ade6a5abeace93c24fbe7), OBSERVABILITY-V01, 기존 V01. 4종 기록, 8개 물리 컬럼 유지. 업무 근거 전용; 큐/실시간 상태/자원 지표 제외. 아래 action은 기존 요청/업무 목적에 대한 논리 표기이며 신규 enum 확정 아님.

## 공통 데이터 및 참조
REQUEST: 실제 수신한 정제 요청의 필요한 값, request_id(추적), 대상 및 변경 기준. RESPONSE: 실제 생성한 응답의 필요한 값, HTTP status(외부 API만), 첫 record_refs=REQUEST.id. TASK: 독립 업무의 실제 수락 또는 시작 사실, 대상/범위/기준 중 이전 기록에 없는 값; 첫 ref=REQUEST.id, 추가 ref=관련 기존 기록. END: 첫 ref=TASK.id, outcome(SUCCESS/FAILED/UNKNOWN 기존 SQL), result(해당 업무 결과), errors(실제 오류, 비성공 시 필요). 사용자 목표 outcome은 기존 API enum으로 별도 보존. 성공한 관측 업무가 외부 효과 불명이라는 판단을 반환할 수 있음. 기록 부재는 미실행 증거 아님.
id/account_id/version/type/action/record_refs/data/created_at 유지. account_id는 신뢰된 계정 또는 미식별 null. created_at은 기록 시각; 관측/시도 시각이 다르면 실제 시각을 result에 보존. REQUEST/RESPONSE/TASK/END의 데이터는 기존 API/모듈 타입의 allowlist projection; 원본 전체 복제 금지. 가변 원본의 과거 값이 필요하면 최초 기록에 고정 값 보존, 이후 참조. 오류는 기존 Error/Issue의 code 또는 cause, phase, impact, resolution_owner, 안전한 evidence만; 원문 예외/비밀 제외.

## 요청별 기록 대상 (18/18)
| 요청 | REQUEST | RESPONSE | 독립 TASK → END (필요 시) |
|---|---|---|---|
| Q01 로그인 | request_id, 인증 방식만 | 계정 ID, 성공/실패, 안전 오류 | 계정 생성/복구 실제 변경 → 결과; 인증 증명/세션 비밀 금지 |
| Q02 계정 조회 | 정상 제외 | 정상 제외 | 중요 권한 거부 사건만 |
| Q03 로그아웃 | 자체 종료 요청 | Cleanup 결과 | 자체 자원 회수 → 결과(독립 수행 시) |
| Q04 레슨 생성/저장 | LessonCreate 또는 DraftSave/LatestSave의 kind/content/materials/creation_ref/basis 및 lesson_id 해당 시 | lesson_id, 저장 결과/기준, 오류 | 비동기 또는 독립 저장 시도만 → 실제 결과; 동기 원자 저장은 요청/응답으로 충분 |
| Q05 레슨 조회 | 정상 제외 | 정상 제외 | 중요 권한 거부 사건만 |
| Q06 자료 변경 | lesson_id, MaterialChange의 action/basis/old_url/material 해당 시 | 변경 결과 및 기준 | 독립 작업일 때만 |
| Q07 레슨/본 폐기 | lesson_id, kind 또는 ALL, 변경 기준 | Mutation 결과, 실제 폐기 범위 | 독립 작업일 때만 |
| Q08 저장 확인 | 정상 제외 | 정상 제외 | 새로운 확인 근거 발생 시에만 별도 기록 |
| Q09 플랫폼 조회 | 정상 제외 | 정상 제외 | 중요 오류만; 업무에서 사용한 Reference는 해당 업무에 기록 |
| Q10 준비 | PreparationGoal purpose/target/lesson_id/supplement 해당 시 | Preparation status/candidate/provenance/impact/required_action 해당 시; 고정 후보 정본 | 독립 변환/관측 필요 시 → 결과/근거; 후보 중복 금지 |
| Q11 접근 확인 | ExternalAccessCheck | AccessResult | 독립 접근 판정 시 → 비밀 없는 근거 |
| Q12 외부 관측 | ExternalObserveRequest | Observation 또는 오류 | 독립 관측 시 → Evidence; 응답은 동일 사실 참조 |
| Q13 실행 | command_ref, goals의 goal/read_scope/approval 및 후보 참조; 후보 원문은 기존 준비 기록과 일치 확인 후 참조 | Acceptance 또는 AcceptanceDecision/Error; HTTP status | 수락 목표 → 최종 결과; 실제 외부 시도/검증/내부 반영은 독립 근거가 필요할 때만 하위 TASK/END |
| Q14 상태 조회 | 정상 제외 | 정상 제외 | 신규 실행 없음 |
| Q15 신규 검증 | work_ref, VerifyRequest | VerificationResult | 신규 관측/검증 → 현재 관측과 과거 효과 판단 구분; 확인 범위 반영 → 결과 |
| Q16 계정 폐기 | 대상 계정 및 요청 | AccountRetirement | 독립 자원 정리 → 결과 |
| S01 Reference 관측 | 운영자 요청, 정확 플랫폼 행/Reference.version, 범위 | 내부 응답 실제 존재 시만 | P3 관측 → changed/candidate/evidence; P4 보류 |
| S02 자원 회수 | 실제 독립 내부 요청 시 대상/원인 | 내부 응답 실제 존재 시만 | 회수 대상/범위 → cleanup 결과 |
일반 조회 제외는 정책 후보. 중요한 보안 거부는 최소 정제 REQUEST/RESPONSE 또는 관련 업무 END에 기록; 미식별 계정 허용. 내부 요청 없는 독립 사건의 TASK 첫 ref 규칙은 DB와 추가 검증 필요.

## Q13/Q15 핵심 근거의 정본 배치
- Q10 RESPONSE: Preparation의 고정 후보/기준/영향. preparation_ref는 해당 기록의 외부 표현 후보. Q13 REQUEST는 승인 확인값과 후보 참조를 보존. 승인 범위 재검증 결과는 실제 판정 근거가 필요한 경우 TASK/END.
- Q13 목표 TASK: goal index, 수락된 목적/대상, 정확 Reference 행 ID/version, 승인 참조; work_ref/goal_ref는 기존 기록 ID 외부 표현 후보. 수락과 실제 실행은 구분.
- 실제 시도 TASK/END: D4/D5/D6/refresh의 제한 범위, 실제 시도 여부 및 안전한 AttemptEvidence; 전송 오류는 외부 효과와 분리. 시도 여부 unknown이면 재쓰기 금지.
- 검증 END: D7 CurrentObservation/VerifiedEffect 중 해당 값, exact target, observed_at, 확인 범위/내용/근거. applied.record_id는 이미 존재하는 이 검증 END 참조 후보. 현재 관측과 과거 인과 판단 별도.
- 내부 반영 END: L6의 lesson_id/target/검증 record_id/변경 기준/실제 반영 결과. 검증 결과 원문 반복 금지.
- 목표 END: ExecutionResult의 attempt/effect/outcome/applied_update/cleanup/reason 및 근거 참조. 동일 사실은 하위 END 참조로 재구성 가능해야 함. API 응답 스키마와 저장 projection은 구별.
- Q15는 신규 검증 기록만 추가; 기존 목표 END 불변. 확인된 현재 범위만 applied 동기화 가능, 과거 인과 불명과 독립.
- 요청/응답 유실, 중복 요청은 기존 command_ref 및 기록 참조 사용. 기록은 큐/락/실시간 상태 자체가 아님. 실제 전달/선점 수단 별도 설계.

## 운영 통계 근거
계정/생성/플랫폼 수요/수락 목표/종료 결과/수락~종료 시각은 위 기록으로 집계. 추가 사용자 조치 발생 사실은 관련 목표 END 또는 실제 요청 참조로 보존(없음 단정은 관측 범위가 충분할 때만). AI 사용 여부/후보 채택/예외 복구 결과는 해당 변환·관측·실행 END에 필요한 최소 요약만; 시스템 토큰/비용은 telemetry 정본. 업무별 비용 귀속 및 사용자 절감 시간은 근거 확보 전 미지원. CPU/RAM/RPS/큐 길이/전체 프롬프트/DOM/인증정보 저장 금지.

## 기록 실패
필수 요청/승인/수락 근거를 기록할 수 없으면 외부 쓰기 시작 금지. 외부 효과 후 기록 실패는 효과를 실패로 바꾸지 않으며 안전한 운영 사건 알림 및 허용된 재조회로 복구; 재쓰기 금지. 내부 변경과 필수 결과 기록은 가능한 동일 DB 트랜잭션. 응답 생성 기록은 실제 클라이언트 수신 증거가 아님.

## 남은 검증
18 요청 매핑 완료(정적). 정확 action enum, END outcome별 JSON schema, 기존 SQL claim/refs 제약, 내부 사건 연결, 기록 실패 시 복구 및 18 요청 실제 사례 검증은 미완료. V01의 큐/claim 관련 후보는 별도 실행 제어 설계로 이관 검토; 물리 DB 변경 없음.
