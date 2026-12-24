# D01 분해 검증 — 2026-12-24
판정: 구조적 연결 통과, 의미적 충분성 및 모듈 확정 보류.
근거: H-architecture.md (33bba7e), H-state-and-flows.md (1965d5e), FILE-TRANSFER-CONTRACT-V01.md (0d61ec4), D-function-composition.json (1b677c3). 기존 131 처리/127 순서 연결은 독립 원본 분기 검증이 아님.

## 22개 책임별 판정
| 책임 | 판정 | 근거/수정 |
|---|---|---|
| service_session | 유지 | 토큰 검증/발급과 계정 변경 구분; Google proof와 로컬 검증 내부 기능 |
| account_lifecycle | 유지 | 계정 관문과 폐기/동의 원자성; 레슨 폐기 협력 |
| lesson_content | 유지 | 소유 스냅샷 불변식 |
| lesson_reflection | 내부 기능으로 유지 | 동일 lessons 변경 권한, target END 원자성은 호출 계약이지 독립 모듈 근거 아님 |
| material_lifecycle | 레슨 하위 책임으로 수정 | FILE-01 명시: lesson module owns file authorization and lifecycle; storage adapter object operations. 별도 서비스 금지 아님, 별도 모듈 강제 근거 없음 |
| reference_generation | 유지 | 공유 세대 조건부 변경 |
| reference_observation | 조정 기능 | 외부 읽기/AI 후보 검증 위임, 독립 패키지 근거 부족 |
| reference_incident | 유지할 내부 경계 | incident identity와 차단/종료 판정은 세대 변경과 독립 |
| conversion_engine | 유지 | 계산/후보, 영속 변경 없음; AI 허용 호출만 |
| approval_basis | 유지 | 승인 증거 고정/만료/비교, 계산과 독립 |
| work_admission | 내부 기능 경계 | 영속 수락, dispatch 별도; S06 occurrence 조건 구분 |
| work_execution | 유지 | 실행 소유권 및 효과 관문; 직접 AI/S3/browser 권한 합산 금지 |
| work_completion | 내부 기능 경계 | 조회와 종료를 별도 함수로, 조회는 업무 상태 변경 금지 |
| work_recovery | 유지 | 신규 효과 금지, 독점 복구 및 기존 END 불변 |
| external_access | 유지 | native profile 및 신규 활성화 gate |
| viewer_interaction | 유지 | grant 발급/소비/종료 및 독립 연결 수명 |
| external_read | 유지 | 읽기 허용 범위, 관측 증거 |
| external_write | 유지 | 승인/claim/효과 관문; 재전송 금지 |
| session_maintenance | 외부 접근/읽기 조정 기능 | 동일 native profile/worker, 동의·기한 조건 별도; 직접 DB 접근은 API 측 |
| record_integrity | 공통 내부 책임 | browser/monitor 직접 접근 제거, 관측/알림 협력; caller transaction |
| resource_lifecycle | 조정 기능 | 삭제는 각 자원 소유자에 위임; 정리 의무 독립 |
| operational_telemetry | 유지 | 비밀 제외, 업무 상태 변경 없음 |

## 반례 및 수정 요구
- V01: FILE-01의 레슨 소유 파일 권한과 별도 최상위 materials 후보 충돌. 레슨 하위 자료 책임, S3 adapter 별도 실행 경계.
- V02: record_integrity 환경에 browser_worker/monitor 포함. 외부 관측과 기록 저장, 알림 전달 분리. API 측 기록 저장만 DB 접근.
- V03: work_execution 환경 합집합 AI/browser/S3/fetch는 조정 의존이지 직접 권한 아님. 호출/실행 권한 별도 표시.
- V04: work_completion의 profile 변경 및 browser 사용은 S06 반환 복합 처리에서 유래. 상태 조회/종료/자원 반환 구분.
- V05: W03 외부 현재값 비교, W04 grant 발급, S02 gate/closure, 수락/dispatch, S06/S07 종료 순서 명시 필요.
- V06: 신규 retained profile gate, field observation 최신 확정값, 과거 END 불변을 별도 상태 판정으로 추적해야 함.
- V07: FILE-01 owner/file gate가 외부 I/O를 가로질러 유지되나 DB transaction은 유지하지 않음. Worker의 scoped file delivery는 API/storage 측 권한과 격리 worker 사이 계약으로 명시.
- V08: 모든 오류 경로의 안전 대응/알림 및 AI 허용 caller/guard, 원본 142 분기, 35 상태 구분, OpenAPI/DDL 전수 대조 미완료.
## 결론
22개 논리 책임을 삭제하지 않고 내부 기능/조정/독립 경계로 구별한다. 물리 모듈 수 미확정. V01–V08 수정 및 원본 근거 대조 전 D01 완료 금지. API/DB/코드 변경 없음. CI 및 manifest 미검증.
