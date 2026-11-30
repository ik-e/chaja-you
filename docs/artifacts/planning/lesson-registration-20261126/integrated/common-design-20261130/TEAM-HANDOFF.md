# 팀원별 필수 참조 및 설계 인계

첫 참조: [COMMON-DESIGN-BASELINE.md](COMMON-DESIGN-BASELINE.md) → [TERM-DELTA.md](TERM-DELTA.md) → 본인 항목 → 관련 IF. 모든 참조는 고정 commit. 기존 TASK 소유·작업 경로 변경 없음; 신규 TASK 등록 및 팀 합의 전 분배 후보.

## R01 — 공통 기준·의존성·통합

- 먼저: 공통 의미/범위 충돌 및 미결정만 의사결정
- 필수 입력: [SCOPE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/service-scope-v1.0.json) · [RULE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/TERM-NORMALIZATION-VALIDATION-V1.1.md) · [REVIEW](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-review-overlay-v1.3.json) · [TRACE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-source-trace-v1.2.json) · [STORY](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/v3.1/user-stories.json) · [WORK](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/system-work-v1.0.json)
- 본인 산출물: 공통 기준 ACK·변경 원장·양방향 추적 및 통합 검증
- 협의 계약: 모든 IF
- 일정: 11/30 착수 확인; 12/4 통합 목표(제안)
- 소유 경로 제안: docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/workstreams/R01/ (TASK 승인 후 사용; 같은 파일 동시 수정 금지)
- 완료: 공통 ID, 입력/출력/상태/효과/오류, 시험 및 인계, 소비자 ACK; 미결정 명시.

## R02 — 데이터·DB·정보 준비

- 먼저: 전체 확정 버전·임시저장·기존 12 테이블 영향; 전체 vs 최신+이전5 근거; 자료 중복/권리
- 필수 입력: [DEF](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-definition-contracts-v1.2.json) · [DATA](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/data-contract-v4.json) · [DB](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/db-minimal-v5.json) · [PHYSICAL](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/db-physical-v5.3.json) · [WORK](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/system-work-v1.0.json) · [PLATFORM](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/platform-work-v1.0.json) · [R02](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R02/user-stories-20261127.json) · [SCOPE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/service-scope-v1.0.json)
- 본인 산출물: 데이터 사전·필드 제약/관계·ERD/스키마/이관 후보·버전 보존 비교·정보 준비 계약/fixture
- 협의 계약: IF-02,03,04,07,08
- 일정: 12/4 부재 전 인계 목표(제안)
- 소유 경로 제안: docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/workstreams/R02/ (TASK 승인 후 사용; 같은 파일 동시 수정 금지)
- 완료: 공통 ID, 입력/출력/상태/효과/오류, 시험 및 인계, 소비자 ACK; 미결정 명시.

## R03 — 시스템 업무·API·상태·시험

- 먼저: 신규 저장/삭제/조회 명령, 효과/관측/판정 분리, mock-only
- 필수 입력: [ACT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json) · [AXIS](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-contract-verification-v1.2.json) · [WORK](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/system-work-v1.0.json) · [STATE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/logical-state-v1.0.json) · [ERROR](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/error-response-v1.0.json) · [PORT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/interface-contract-v3.json) · [IMPL](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/contract-v0.5.json) · [STORY](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/v3.1/user-stories.json) · [R03](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R03/user-stories.json) · [DB](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/db-minimal-v5.json)
- 본인 산출물: 동작/상태·OpenAPI/내부 port/Store 계약·오류/복구·시험·기존 H1~H9/I3/I4 영향표
- 협의 계약: IF-01,02,03,05,06,08
- 일정: 12/2 교차 검토; 12/4 목표(제안)
- 소유 경로 제안: docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/workstreams/R03/ (TASK 승인 후 사용; 같은 파일 동시 수정 금지)
- 완료: 공통 ID, 입력/출력/상태/효과/오류, 시험 및 인계, 소비자 ACK; 미결정 명시.

## R04 — 사용자 스토리·UI

- 먼저: 사용자/시스템 행동 분리, 임시저장/확정/외부 임시저장 분리, 외부 삭제 영향·불명, UA-223 이력 UX 후보
- 필수 입력: [UA](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/action-candidates-v0.1/action-candidates.json) · [STORY](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/v3.1/user-stories.json) · [ACT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json) · [INDEX](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/TERM-REVIEW-INDEX-V1.3.md) · [WORK](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/system-work-v1.0.json) · [SCOPE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/service-scope-v1.0.json) · [ERROR](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/error-response-v1.0.json) · [R02](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R02/user-stories-20261127.json) · [R03](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/R03/user-stories.json)
- 본인 산출물: 기존330+변경 SVO 사용자 행동, 정상/오류/반복·조건부 흐름, 화면 입출력·UI–API 연결
- 협의 계약: IF-01,06,07,08
- 일정: 12/1 핵심 스토리 인계 목표(제안)
- 소유 경로 제안: docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/workstreams/R04/ (TASK 승인 후 사용; 같은 파일 동시 수정 금지)
- 완료: 공통 ID, 입력/출력/상태/효과/오류, 시험 및 인계, 소비자 ACK; 미결정 명시.

## R05 — 플랫폼·실행·인증 보안

- 먼저: 크몽 우선, 기존 조사 활용, 삭제/갱신/신청/인증 유지 근거 부족 표시; 실제 계정 접근 금지
- 필수 입력: [PLATFORM](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/platform-work-v1.0.json) · [SCOPE](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/service-scope-v1.0.json) · [DEF](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-definition-contracts-v1.2.json) · [ACT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-action-contracts-v1.2.json) · [AXIS](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/term-contract-verification-v1.2.json) · [PORT](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/interface-contract-v3.json) · [IMPL](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/contract-v0.5.json) · [DATA](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/design/lesson-registration-20261124/data-contract-v4.json) · [ERROR](https://github.com/ik-e/chaja-you/blob/4e9e00720a09627fce206432e012a3c96802fedd/docs/artifacts/planning/lesson-registration-20261126/integrated/error-response-v1.0.json)
- 본인 산출물: 7 플랫폼별 지원·정확 대상/규격/공식 허용·완료 근거, 신규 삭제 7행/조건부 조회14행 조사, Adapter/Runtime/인증/보안/독립 관측 mock fixture
- 협의 계약: IF-04,05,06,08
- 일정: 12/2 핵심 인계; 12/4 목표(제안)
- 소유 경로 제안: docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/workstreams/R05/ (TASK 승인 후 사용; 같은 파일 동시 수정 금지)
- 완료: 공통 ID, 입력/출력/상태/효과/오류, 시험 및 인계, 소비자 ACK; 미결정 명시.

## 인터페이스별 책임
| ID | 계약 | 제공 | 소비/합의 | 논리 입출력 |
| --- | --- | --- | --- | --- |
| IF-01 | UI–API | R03 | R04 | 사용자 행동 ID·대상·의도·입력→요청/응답·상태/오류·후속 조건 |
| IF-02 | API–DB | R02 | R03 | owner/lesson/revision/edit/job/goal/attempt/observation ID·정본·조회/쓰기 효과 |
| IF-03 | 정보 준비–API | R02 | R03 | 확정 revision+scope+규칙→입력안/근거/누락·충돌·대안 |
| IF-04 | 플랫폼 규격–데이터 | R05 | R02 | 대상 subtype/공식 필드/필수 조건/공유 영향/지원·허용·완료 근거 |
| IF-05 | Coordinator–실행기 | R05 | R03 | 수락 목표+고정 입력+접근/효과 예약→attempt·관측·오류·정리 근거 |
| IF-06 | 인증 뷰어–UI/API | R05 | R04,R03 | 직접 인증 조건, viewer mount/event 및 서버 상태 |
| IF-07 | 필드–UI | R02 | R04 | 필드 의미·필수/조건·단위·권리·변경 범위→입력/표시 |
| IF-08 | 오류·복구·P2 확장 | R03 | R02,R04,R05 | 스토리 확정 후 정확 오류/대상/결과/복구 조건 및 책임 |

### IF-01 UI–API
- 유지 의미: draft/commit, 승인, 결과 불명/효과 구별; I02,I04,I07,I08,I10,I11
- 직접 합의할 상세: API 경로·JSON·오류 코드·화면 전이
- 인계 시험: UI 정상/오류/불명 fixture

### IF-02 API–DB
- 유지 의미: 버전 원자 갱신, 임시저장, 승인 고정, 멱등/효과 예약, 보존/삭제; I03~I11
- 직접 합의할 상세: 스키마/타입/Store/트랜잭션/락/이관
- 인계 시험: 동일 키·충돌·삭제·불명 시험

### IF-03 정보 준비–API
- 유지 의미: 정확 필드/버전·영향 범위; 준비 종료≠ready; I02,I04,I07
- 직접 합의할 상세: PrepareInput/Preparation 타입·오류
- 인계 시험: 동일 원본 플랫폼 변환/가격 충돌

### IF-04 플랫폼 규격–데이터
- 유지 의미: 정확 native ID·가격/단위·권리·삭제≠비공개; unknown/unsupported 구별; I01,I03,I06,I10
- 직접 합의할 상세: 필드 맵·규격·fixture
- 인계 시험: 7 플랫폼 규격·삭제 영향 시험

### IF-05 Coordinator–실행기
- 유지 의미: 효과 범위/fence, 실행≠판정, owner/generation/expiry, 불명 차단; I07~I14
- 직접 합의할 상세: Runtime/Adapter ports, progress, timeout/readback/cleanup
- 인계 시험: mock partial/delayed/unknown/session cleanup

### IF-06 인증 뷰어–UI/API
- 유지 의미: H6 same-origin grant 메모리 전달, URL/로그 금지; H8 progress; finish/refresh/close; I12,I13
- 직접 합의할 상세: 뷰어/WS/endpoint·오류 메시지
- 인계 시험: grant owner/generation/expiry/single-use 및 finish 차단

### IF-07 필드–UI
- 유지 의미: 부재/빈/0/CLEAR 분리; 반복 항목 ID, 임시저장/확정 구별; I02,I04,I05,I07
- 직접 합의할 상세: 폼 규격/필드 UX
- 인계 시험: 가격·자료·보완 저장/복귀

### IF-08 오류·복구·P2 확장
- 유지 의미: Auto-healing 안전·개인정보 최소·읽기/쓰기 독립; P2 비활성; I08~I15
- 직접 합의할 상세: 오류 코드/복구/모니터 범위·인증/보존
- 인계 시험: 오류·부분 성공·불명·P2 비활성

## 합의 권한/기록

| 상황 | 처리 |
| --- | --- |
| 담당 내부 설계 | 담당자가 자율 결정. |
| IF 세부 계약 | 제공자 및 영향 소비자 모두 직접 합의. 해당 소유자가 기록, ACK. 공통 의미 변화 없으면 R01 별도 승인 불필요. |
| 범위/공통 의미/불변/보안 경계 변경 | 영향 분석 후 R01 결정 및 기준선 개정. |
| 외부 실제 접근/쓰기/지속 인증/P2 활성 | 공식 근거·권한·보안·권리 검증 및 R01 별도 승인 전 차단. |
| 미합의/충돌 | 해당 구간 HOLD, 나머지 독립 구간 진행. |

합의 기록 필드: agreement_id, baseline_commit, interface_id, provider, consumers, decision, before_after, term_refs, affected_artifacts, compatibility, evidence, tests, ack_by, status. PROPOSED→ACKED/CONFLICT/HOLD. 대리 ACK 금지.

예: R02–R03 IF-02의 transaction/타입; R03–R04 IF-01 저장 결과 불명 및 UI; R03–R05 IF-05 삭제/효과 예약/readback. 공통 불변 조건 유지하면 직접 결정 가능.

## 착수 순서

11/30 공통 확인 및 TASK/경로 확정 후 R04 핵심 사용자 스토리·UI 논리 요구 우선 인계; R02 버전/데이터, R05 플랫폼 규격 병행, R03 기존 업무 재사용해 API/상태 병행. 상세 오류·Auto-healing은 스토리 기반 후속. 12/4 통합/인계, 12/8 크몽 MVP는 기존 목표에 맞춘 제안 일정이며 팀 확인 필요. 팀원이 모두 설계 완료할 때까지 기다리는 방식 금지; 각 IF를 합의한 구간부터 진행.
