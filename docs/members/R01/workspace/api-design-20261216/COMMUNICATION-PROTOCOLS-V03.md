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
| Core–Browser Worker | 실행기 발신 인증 HTTPS JSON Polling | 제한 명령/관측, request/work/goal/execution 참조 및 허용 범위; 외부 비밀 없음 | 작업 범위 단기 실행기 인증, TLS; 제한 동시성, 타임아웃은 효과 불명 가능 |
| Core–장시간 업무 실행 | 영속 수락 및 비동기 전달 | Q13 수락 기록→202; 실행 선점→재검증→시도→관측→종료; Q14 기록 조회 | 수락과 전달 분리, 재시작 복구, 중복 효과 금지; PostgreSQL 기반 전달 우선 검증, 확정 아님 |
| Worker–브라우저 | Playwright | 제한 실행/관측/회수 | 작업별 격리, 권한 범위; 내부 제어 세부사항 제외 |
| 브라우저–외부 플랫폼 | HTTPS, 허용 웹 경로 또는 공식 API | 기존 Reference 및 승인 범위 | CAPTCHA/차단 중단; 효과 불명 재쓰기 금지; 인증 연결 입증 전 모의 실행 |
| 사용자 로컬–서버 | 기존 HTTPS API 상태 전달 | Q11/Q13 auth_required 및 사용자 환경 인증 요청; 인증 후 새 요청 | 인증정보·쿠키·토큰·세션 복제 자료 전송 금지; 상태는 권한 증명 자체가 아님 |
| 사용자 로컬–원격 브라우저 | 구현 검증 전 미확정 | 작업용 연결, 인증 상태 활용, 종료 시 회수 | 서버에 외부 인증정보가 도달하지 않아야 함(메모리 포함); 단순 WebSocket/WebRTC는 이를 보장하지 않음; 불충족 시 실제 인증 업무 비활성 |
| Core–PostgreSQL | native driver + pool | repository, 짧은 트랜잭션, 원자 비교/변경 | 최소 권한, 외부 I/O 중 트랜잭션 금지, 연결 제한, 원격 연결 TLS |
| Core–운영 알림 | HTTPS webhook 비동기 | 비민감 사건 및 전달 결과 | 원 업무 결과 불변, 제한 재시도 후보, 재귀 금지 |

## 요청별 연결
Q01 Google/DB; Q02 DB; Q03 자체 세션/자원 회수; Q04–09 DB; Q10 변환 및 조건부 AI/관측; Q11 로컬 인증 필요 판정; Q12 제한 관측; Q13 영속 수락 및 작업 전달/브라우저/조건부 AI/DB; Q14 DB 상태 조회; Q15 새 관측 및 확인된 범위 반영; Q16 계정 은퇴/자체 자원 회수; S01 운영자 요청 관측/조건부 AI(자동 모니터링 제외, P4 검증 통과 시 코드 저장·복구 허용); S02 자체 자원 회수. Q10/11/12/15는 제한된 요청-응답 후보이며 실제 지연에 따라 비동기 전환 검토.

## 공통 통신 규칙
- request_id는 추적, command_ref는 Q13 동일 명령 식별, work_ref/goal_ref는 수락 작업 식별. 서로 대체 금지.
- 전송 성공/실패, 수락, 외부 시도, 효과, 내부 반영을 구분. Q13 응답 유실 시 동일 명령으로 수락 확인; 새 명령 자동 생성 금지.
- Worker 명령은 정확 대상·허용 동작·승인 범위·Reference 기준을 제한. 결과는 관측/시도 근거와 통신 상태를 분리. 직접 업무 DB 쓰기 금지.
- 시간 제한은 연결/응답/전체 작업으로 구분; 남은 deadline 전달. 취소는 외부 효과 취소를 보장하지 않음.
- 일반 API 처리 용량 확보, AI/브라우저 별도 동시성 제한, 계정/대상 충돌 제한, 유한 대기. 용량 부족 시 수락 전 거절; 수락 후에는 기록된 상태로 종료/복구.
- Polling은 활성 작업만, 종료 시 중지, 오류 시 backoff. 초기 주기 및 모든 수치 제한은 실측 후 결정.
- AI Runtime이 복수 프로세스에 배치되면 공유 admission 필요. 초기 단일 프로세스 가정.
- 외부 인증정보는 로그·DB·API·AI·서버 브라우저 메모리에도 수신 금지. 사용자 로컬 인증 연결 실증 전 인증 필요한 실제 실행 금지. 기존 보안 정책 변경 없음.

## 미결 및 검증
1. 로컬 인증 연결의 실제 구현 가능성 및 플랫폼 허용 범위.
2. 영속 전달/선점/장애 복구를 기존 Operations 구조로 구현 가능한지 검증. 큐 제품 및 추가 테이블 미확정.
3. 서비스 인증 구현, 자체 세션 방식, RPC 상세 wire schema, 알림 제공자 및 파일 전달 경로.
4. 부하/시간 제한 실측, Q10/11/12/15 동기 응답 적합성.
5. V16 전체 schema 및 18 요청 의미 검증. V14의 Q13 202 Location 누락만 복구함.

## 운영 관측 통신 경계
OBSERVABILITY-V01.md 기준: private HTTP scrape (Prometheus→core/worker/exporters), private query (Grafana→Prometheus), 제한 읽기 SQL(업무 통계), JSON stdout(로그 수집 및 회전). 원격 경계 인증/TLS 또는 검증된 격리. 사용자 API 추가 없음. 기존 webhook 유지. 계측 실패와 업무 근거 기록 실패를 분리한다.

## R01 실행 위치 결정 (2026-12-18)
사용자 로컬 Playwright 실행을 우선 검증한다. 서버는 제한된 업무 명령과 안전한 결과만 교환한다. 설치·연결·인증·종료 폐기 실증 전 실제 인증 업무는 비활성화한다. 로컬 실행 불가능 시 원격 실행을 재검토하되 서버 인증정보 비수신 조건을 완화하지 않는다.

## 로컬 실행기 상세 계약
EXECUTION-DISPATCH-CONTRACT-V01.json workerProtocol 참조. pair → poll → claim → permit_effect → report → close. 외부 효과 가능 경계는 permit 발급 전 영속 기록한다. permit 응답 유실 시 쓰기 금지. 기존 4개 업무 테이블 유지; PostgreSQL 영속 상태 구현 입증 전 실제 업무 수락 비활성. 로컬 PC 실증 및 메시지 스키마 검증은 미완료.
