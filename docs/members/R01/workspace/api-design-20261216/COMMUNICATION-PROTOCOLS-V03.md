# 통신 프로토콜 V03 — 구현 기준 후보

기준: OpenAPI V16, MODULE-INTERFACES-V04, AI-MODULE-BOUNDARIES-V02, IMPLEMENTATION-RUNTIME-ARCHITECTURE-V02. 내부 알고리즘 제외. 외부 플랫폼 인증정보는 사용자 로컬에서만 처리하며 서버 수신·저장·관리 금지. 자체 Google 인증은 별도.

| 경계 | 선택 | 계약 및 순서 | 장애·부하·보안 |
|---|---|---|---|
| 브라우저–CDN/웹 호스트 | HTTPS HTTP/2, HTTP/3 지원 시 협상 | 정적 리소스 GET, 버전 자산 | 공개 자산만 캐시, 개인 응답 캐시 금지 |
| UI–API (CDN 프록시 경유 가능) | HTTPS REST JSON | OpenAPI V16; Q13 202 Location, Q14 GET polling | 자체 세션, 객체 인가, CSRF 방어; GET 제한 재시도, 쓰기 자동 재시도 금지; 요청 크기/동시성 제한 |
| UI–Google / API–Google | GIS/OIDC HTTPS | 기존 Q01 ID token 검증 및 자체 세션; 검증키 조회/캐시 | 서명/aud/iss/exp/sub 검증; 증거 로그 금지; 실제 GIS 방식 검증 필요 |
| Core–업무 모듈 | typed function / awaitable | V04 48 계약 및 AI V02 경계; 호출자 결과 분기 | I/O 비동기, CPU 블로킹 분리 필요 시; 네트워크 재시도 없음 |
| 업무 모듈–AI Runtime | typed async function | invoke 요청/결과, 호출자 소유 schema | 공유 admission, deadline, 비용/토큰 제한; 자동 재시도 없음 |
| AI Runtime–제공자 | HTTPS JSON SDK | 구조화 요청/응답, 사용량 | 비밀/불필요 개인정보 제외, SDK 자동 재시도 비활성, 늦은 결과 폐기 |
| Core–로컬 실행 코드 | 기존 HTTPS 및 로컬 연결 기술 검토 | 기존 승인·실행·관측 I/O 재사용 | 사용자 PC 연결 실증 전 실제 실행 금지 |
| Core–장시간 업무 실행 | UI 주도 로컬 실행(B안) | Q13 영속 수락, NF063 시작, Q14 상태 확인 | 기본 큐·브로커 제외; 원자 수락 및 복구 입증 필요 |
| Reference 관측 실행기–브라우저 | Playwright (필요 시) | 허용된 규격 관측 및 회수 | 사용자 인증정보 없는 관측만 서버에서 허용; 인증 필요 시 기존 로컬 정책 적용 |
| 브라우저–외부 플랫폼 | HTTPS, 허용 웹 경로 또는 공식 API | 기존 Reference 및 승인 범위 | CAPTCHA/차단 중단; 효과 불명 재쓰기 금지; 인증 연결 입증 전 모의 실행 |
| 사용자 로컬–서버 | 기존 HTTPS API 상태 전달 | Q11/Q13 auth_required 및 사용자 환경 인증 요청; 인증 후 새 요청 | 인증정보·쿠키·토큰·세션 복제 자료 전송 금지; 상태는 권한 증명 자체가 아님 |
| 사용자 PC 내 실행기–전용 브라우저 | Playwright / Chromium | B안: 직접 로그인, 승인된 작업 실행, 작업 종료 후 브라우저 자원 반환 | 외부 인증정보는 사용자 PC에만 존재; 서버에는 승인 명령과 최소 결과만 전달; 실제 인증 업무는 실증 전 비활성 |
| Core–PostgreSQL | native driver + pool | repository, 짧은 트랜잭션, 원자 비교/변경 | 최소 권한, 외부 I/O 중 트랜잭션 금지, 연결 제한, 원격 연결 TLS |
| Core–운영 알림 | HTTPS webhook 비동기 | 비민감 사건 및 전달 결과 | 원 업무 결과 불변, 제한 재시도 후보, 재귀 금지 |

## 요청별 연결
Q01 Google/DB; Q02 DB; Q03 자체 세션/자원 회수; Q04–09 DB; Q10 변환 및 조건부 AI/관측; Q11 로컬 인증 필요 판정; Q12 제한 관측; Q13 영속 수락 및 작업 전달/브라우저/조건부 AI/DB; Q14 DB 상태 조회; Q15 새 관측 및 확인된 범위 반영; Q16 계정 은퇴/자체 자원 회수; S01 Reference 관측/조건부 AI(매일 00시 및 업무 중 변경 감지 시 해당 범위 재관측, 운영자 요청 포함; 사용자 등록물 자동 조회 제외; P4 검증 통과 시 코드 저장·복구 허용); S02 자체 자원 회수. Q10/Q12/Q15는 동기 최종 결과(200)만 반환하고 202/polling job을 만들지 않는다. 구성 deadline 또는 전송 유실은 unknown이며 자동 재시도하지 않는다. Q11은 접근 상태 확인 요청-응답이다.

## 공통 통신 규칙
- request_id는 추적, command_ref는 Q13 동일 명령 식별, work_ref/goal_ref는 수락 작업 식별. 서로 대체 금지.
- 전송 성공/실패, 수락, 외부 시도, 효과, 내부 반영을 구분. Q13 응답 유실 시 동일 명령으로 수락 확인; 새 명령 자동 생성 금지.
- 실행 명령은 정확 대상·허용 동작·승인 범위·Reference 기준을 제한. 결과는 관측/시도 근거와 통신 상태를 분리. 직접 업무 DB 쓰기 금지.
- 시간 제한은 연결/응답/전체 작업으로 구분; 남은 deadline 전달. 사용자 업무 취소 기능은 현재 범위에서 제외; 내부 안전 중단은 유지.
- 일반 API 처리 용량 확보, AI/브라우저 별도 동시성 제한, 계정/대상 충돌 제한, 유한 대기. 용량 부족 시 수락 전 거절; 수락 후에는 기록된 상태로 종료/복구.
- Polling은 활성 작업만, 종료 시 중지, 오류 시 backoff. 초기 주기 및 모든 수치 제한은 실측 후 결정.
- AI Runtime이 복수 프로세스에 배치되면 공유 admission 필요. 초기 단일 프로세스 가정.
- 외부 인증정보는 로그·DB·API·AI·서버 브라우저 메모리에도 수신 금지. 사용자 로컬 인증 연결 실증 전 인증 필요한 실제 실행 금지. 기존 보안 정책 변경 없음.

## 미결 및 검증
1. 로컬 인증 연결의 실제 구현 가능성 및 플랫폼 허용 범위.
2. 영속 전달/선점/장애 복구를 기존 Operations 구조로 구현 가능한지 검증. 큐 제품 및 추가 테이블 미확정.
3. 서비스 인증 구현, 자체 세션 방식, 로컬 연결 어댑터의 물리 전송 실증, 알림 제공자 및 파일 전달 구현.
4. 부하/시간 제한 실측, Q10/Q12/Q15 동기 deadline 및 Q11 접근 확인 응답 적합성.
5. V16 전체 schema 및 19 HTTP 작업 의미 검증. Q13 202 Location과 Q03 반복 204 응답을 계약에 명시한다.

## 운영 관측 통신 경계
OBSERVABILITY-V01.md 기준: private HTTP scrape (Prometheus→core/worker/exporters), private query (Grafana→Prometheus), 제한 읽기 SQL(업무 통계), JSON stdout(로그 수집 및 회전). 원격 경계 인증/TLS 또는 검증된 격리. 사용자 API 추가 없음. 기존 webhook 유지. 계측 실패와 업무 근거 기록 실패를 분리한다.

## R01 실행 위치 결정 (2026-12-18)
사용자 로컬 Playwright 실행을 우선 검증한다. 서버는 제한된 업무 명령과 안전한 결과만 교환한다. 설치·연결·인증·작업 종료 후 자원 반환 실증 전 실제 인증 업무는 비활성화한다. 로컬 실행 불가능 시 원격 실행을 재검토하되 서버 인증정보 비수신 조건을 완화하지 않는다.

## 최소 기술 구성
FastAPI/Uvicorn, asyncio, Pydantic, psycopg, Google Auth Library, HTTPX, Playwright, 모델 SDK, Python logging 활용. 자체 pair/poll/claim/permit/report/close 프로토콜은 기본 설계에서 제거한다. UI–로컬 연결 기술 및 영속 수락 실증 후 필요한 어댑터만 정의한다. Celery/Redis/RabbitMQ 및 추가 DB 테이블은 필요성 입증 전 보류. 기존 승인·효과 경계·중복 방지·결과 확인 정책 유지.

## 통신 경계 필요성 및 사례 검증 (2026-12-18)
- Core–장시간 업무는 별도 wire protocol이 아니라 기존 업무 생명주기 계약이다. Core–로컬 실행 및 로컬–서버 상태 전달은 하나의 연결 경계 후보로 관리한다. 연결 기술 자체는 미확정이다.
- 정적 호스팅 CDN 선택 사항, 내부 함수 호출 및 DB driver/SDK 재사용. 운영 관측 scrape/query/stdout은 사용자 API가 아니다.
- 로컬 명령 전달은 수락 응답 전달과 별개다. 실제 로컬 실행기 연결 및 독점 실행 권한이 확인되지 않으면 외부 효과를 발생시키지 않는다. 수락 응답 유실만으로 로컬 명령 수신을 가정하지 않는다. 연결 복구 후 기존 수락 확인은 가능하나 효과 불명 시 재쓰기 금지.
- 자체 세션 cookie의 Secure/HttpOnly/SameSite, CSRF 및 Origin 검증, 로컬 실행기 연결 인증·명령 무결성·재전송 방지, 안전한 자료 전달, 운영 알림 제공자는 구현 검증 필요. 외부 인증정보 서버 비수신 유지.
- Q13 상위 그래프 사례 순회 7/7: replay=PASS; changed=PASS; lookup unknown=PASS; auth required=PASS; acceptance unknown=PASS; lost delivery then auth lost=PASS; write unknown observation=PASS. 이는 분기 도달성 검사이며 실제 전송/DB/권한/효과 판정 검증이 아니다.
- Q13 handoff의 응답 전달과 로컬 명령 전달 구분, Q14 재접속 시 전체 수락 목표 복원, Q10/11/12/15 동기 지연, S01 중복 실행 방지, 실제 브라우저 및 DB 장애 실증은 미완료.

## R01 정책 확정
자체 인증은 Google 인증 증명 검증과 표준 요청 인증을 사용한다. 외부 인증정보 및 인증 세션 자체는 서비스 관리 대상이 아니다. 작업 종료 후 반환 대상은 브라우저 자원이며 외부 플랫폼 로그아웃을 요구하지 않는다. 연결 복구 시 사용자 확인 및 미시도 입증, 현재 승인·권한 재검증을 모두 충족한 미종료 목표만 재개 가능하다. 인증 필요로 종료된 목표의 자동 재개 및 효과 불명 재쓰기는 금지한다.


## R01 operation-scoped idempotency and synchronous results (TASK-071)

- `X-Request-ID` is tracing only. Q13 continues to use `command_ref`. Only Q16 requires `Idempotency-Key` because it revokes the caller’s own session. Q13 uses `command_ref`; Q03 is idempotent by session identity; Q10/Q12/Q15 repeats create fresh non-executing results.
- The key is scoped by authenticated account and operation and bound to canonical path/body. Same key and same request returns the original durable response; same key with a changed request returns 409. A completed side-effect stage is never repeated. For Q16 only, after the first request revokes the session, the high-entropy key is a recovery-only capability for that retirement result. It cannot authorize a new action or reveal an account identifier; store only a keyed hash and never log the raw key. Q03 uses a known-revoked session identity to return 204 without repeating cleanup.
- Q10/Q12/Q15 are synchronous final-result APIs: 200 contains a completed result; no 202 polling resource is created. The server uses a configured bounded deadline. A transport timeout means unknown to the caller; automatic retry is disabled. The caller may deliberately issue a new request according to operation semantics: new unapproved preparation (Q10), read observation (Q12), or verification only (Q15). No automatic retry and no external execution replay.
- Key/result retention lasts at least as long as the linked preparation, observation, verification, or operation record remains replayable. Expired keys are rejected, never treated as new commands.


## TASK-071 흐름 동기화 재검토 (2026-12-18)

Q03의 알려진 무효 세션 반복은 204와 세션/XSRF 쿠키 만료를 반환하며 Cleanup body는 없다. Q04 생성 응답 유실은 Q05로 현재 상태를 확인하되 특정 생성 요청과 연결할 수 없으면 unknown으로 유지하고 자동 재생성하지 않는다. Q10/Q12/Q15는 모두 동기 최종 결과 계약을 따른다.

## Local runner logical wire integration (2026-12-19)
- [LOCAL-RUNNER-WIRE-V01.schema.json](LOCAL-RUNNER-WIRE-V01.schema.json): server command / local response, seven atomic action types. [LOCAL-RUNNER-PROTOCOL-V01.md](LOCAL-RUNNER-PROTOCOL-V01.md): paired validation, authorization, recovery and artifact rules. These are internal adapter contracts, not new HTTP operations.
- Q10/Q11/Q12/Q15 use authorized observations; Q13 uses approved execution commands; Q14 remains server record lookup. NF054/S02 cleanup maps to close for owned resources. D8/D1/D4–D7 retain their existing domain I/O; the server translates to/from wire messages, and retains business effect judgment.
- command_id is atomic wire identity, distinct from Q13 command_ref and request_id. subject_command_id links transmission observation to the original atomic command. No external credentials cross this boundary.
- LR01–LR17 changes are reflected in the adopted logical wire baseline. Targeted synthetic checks and exact-source standard regression (36/36) passed. See [logical closeout](LOCAL-RUNNER-CLOSEOUT-V01.md). No repository-wide freeze or production enablement implied. Physical transport and artifact transfer implementation remain open.
