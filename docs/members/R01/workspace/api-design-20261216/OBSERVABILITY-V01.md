# Observability V01 — 운영 관측 설계 후보
## 책임 및 저장
Operations는 업무 사실의 정본이며 큐/실시간 자원 상태/디버그 로그 저장소가 아니다. 시스템 로그는 Python logging 구조화 JSON stdout 및 컨테이너 로그 회전, 자원 지표는 OS/container exporter, 앱 지표는 Prometheus client, 수집/저장은 Prometheus, 시각화는 Grafana(별도 관리자 UI 개발 없음). 초기 추적은 request_id/work_ref/goal_ref 연결 로그; OpenTelemetry 및 Loki/Tempo는 필요 시 확장. 운영 통계는 Operations 읽기 전용 집계, 원본 복제 금지. 별도 업무 DB 테이블/API 추가 없음.
## 계측 계약
| 지표 | 종류/단위 | 생성 주체 | 제한 라벨 |
|---|---|---|---|
| http_requests_total | counter/건 | API | route template, method, status class |
| http_request_duration_seconds | histogram/초 | API | route template, method |
| http_inflight_requests | gauge/건 | API | service |
| domain_calls_total, domain_duration_seconds | counter/histogram | 업무 모듈 경계 | module, operation, outcome(고정 열거) |
| ai_calls_total, ai_duration_seconds | counter/histogram | AI Runtime | configured model profile, outcome |
| ai_tokens_total | counter/token | AI Runtime | model profile, input/output |
| ai_cost_estimated_total | counter/USD 추정 | AI Runtime | model profile; 가격 기준 별도 |
| ai_inflight, ai_capacity | gauge/건 | AI Runtime | service |
| browser_active, browser_capacity | gauge/슬롯 | 서버 관리 관측 실행기(존재 시) | service |
| browser_command_duration_seconds, browser_commands_total | histogram/counter | 관측 실행기 또는 안전한 로컬 업무 결과 수신 경계 | command kind, outcome |
| db_pool_active, db_pool_capacity | gauge/연결 | repository | pool |
| db_query_duration_seconds, db_errors_total | histogram/counter | repository | operation class |
| host/container CPU, memory, disk, network | exporter native units | OS/container | bounded instance/service |
| PostgreSQL connections, locks, storage | exporter native units | DB exporter | bounded database/service |
| work_pending, work_running, work_wait_seconds | gauge/gauge/histogram | 실제 dispatch 상태 제공자 | service; 구현 확정 후 활성 |
| telemetry_failures_total | counter | 계측 경계 | signal, reason class |
모든 duration은 monotonic clock, histogram bucket은 실측 후 조정. 카운터 재시작은 rate/increase로 처리. p95는 histogram 기반. 알 수 없는 사용량/비용은 0으로 기록하지 않고 누락 및 coverage 확인. 다중 프로세스 계측은 각 인스턴스 수집/합산 또는 검증된 multiprocess 방식. 계정/작업 ID, URL, 자유 오류문, 입력값은 metric label 금지.
## 시스템 로그
timestamp UTC, severity, service, event, outcome, safe_error_code, request_id/work_ref/goal_ref(해당 시), duration_ms(해당 시). 구조화 allowlist, 비밀/토큰/쿠키/인증 증명/원본 DOM·프롬프트·개인정보 제외. 로그 접근 제한 및 회전. 업무 기록 실패 자체는 별도 사건으로 남기되 외부 효과를 변경하지 않음.
## 운영 통계 정의
| 지표 | 원천 및 계산 |
|---|---|
| 활성 사용자 | 기간 내 기록된 유효 업무 계정 distinct; 일반 조회 제외로 전체 활성 사용자와 다름 |
| 레슨 생성 | 확인된 생성 결과 수 |
| 플랫폼 수요 | 요청된 목표 수, 플랫폼별; 재전송 중복 제외 |
| 완료율 | 종료된 confirmed 목표 / 수락된 동일 cohort 목표; 미종료 별도 |
| 부분 효과율/불명률 | 부분 확인/unknown 효과 목표 / 수락 cohort; 미시도 별도 |
| 무개입 완료율 | 추가 사용자 조치 없이 완료된 업무 / 수락 cohort; 개입 근거 확보 필요 |
| 업무 시간 | 수락~종료, 미종료 제외 및 coverage 표시 |
| 사용자 절감 시간 | 수동 기준 시간 - 실제 사용자 투입 시간; 별도 평가 실측 필요 |
| AI 활용률/후보 채택률 | AI 사용 업무 / 대상 업무; 검증 채택 후보 / 생성 후보; 분모 및 업무 연결 근거 필요 |
| 예외 복구율 | 복구 확인 업무 / 예외 대응 업무; 불명 별도 |
| 완료당 AI 비용 | 동일 cohort 관련 AI 비용 / 완료 목표; 추정 및 누락 표시, 비용 연결 근거 필요 |
| Reference 변경 감지 | 정기(매일 00시) 및 업무 중 변경 감지에 따른 Reference 관측에서 변경 확인된 사건 수; 사용자 등록물 자동 조회 제외 |
업무 통계의 필요한 사실은 Operations 상세 설계에서 기존 계약으로부터 추출. 근거 없는 통계는 미지원으로 표시. 시스템 사용량은 telemetry 정본, 업무별 비용 귀속이 필요할 때만 최소 참조/요약 기록 검토.
## 통신 및 장애
- Prometheus → private metrics endpoint: HTTP scrape, 원격 경계 TLS/인증 또는 격리 네트워크, 공개 사용자 API 아님. DB exporter는 최소 읽기 권한.
- Grafana → Prometheus: private HTTP query; Operations 통계는 제한 읽기 SQL/별도 운영자 조회, 일반 사용자 접근 금지.
- 앱/worker → stdout: JSON lines, 런타임 수집 및 회전. 향후 OTLP는 확장 후보.
- 운영 알림: 기존 HTTPS webhook, 사건 중복 억제 및 제한 재시도, 업무 결과 불변. 초기 알림 임계값은 실측 후 확정.
- telemetry 실패는 업무 실패로 바꾸지 않음; 필수 Operations 기록 실패는 기존 업무 정책 적용. 관측성 지표를 승인/실행 권한의 정본으로 사용 금지.
## 초기 운영 후보 및 검증
scrape 15초, metrics 30일, system logs 14~30일(용량 상한 및 회전 필수), 상세 trace 도입 시 7~14일. 실제 배포/비용/보존 정책에 따라 조정. Operations 보존 기간 별도. 초기 검증: 정상/오류/timeout/용량 초과/재시작에서 카운터 및 지연, 비밀 마스킹, 라벨 상한, scrape 장애 격리, cohort 집계 및 중복 방지. 현재 설계만 작성, 배포·실측 미수행.

## R01 최소 계측 적용
기본 HTTP/프로세스/DB 지표는 기존 라이브러리 및 exporter를 우선 사용한다. 사용자 PC 자원 원격 수집은 기본 범위에서 제외하며 서버에서 확인 가능한 업무 결과만 계측한다. 업무별 추가 계측은 실제 통계 근거가 필요한 경우에만 적용한다. Reference 정기 실행은 기존 스케줄러 활용 후보이며 중복 실행 방지 및 실패 보고를 유지한다. 제품 및 보존 수치는 배포 검증 전 확정하지 않는다.
