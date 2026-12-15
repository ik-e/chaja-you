# 현행 설계 연결 기준 — 2026-12-16

R01 작업 기준. [DB 확정 기록](db-integration-20261212/db-review-v10/freeze-20261216.json)과 [정형 연결 원장](design-baseline-20261216.json). 이전 기획/공통 정책은 명시 대체 범위 외 유지. 실제 실행 승인 또는 팀 전체 채택 아님.

| 영역 | 이전 근거 | 현행 적용 | 다음 설계 |
|---|---|---|---|
| 목적·범위 | C01/D01 | 개별 음악 레슨 강사의 반복 등록·수정·삭제·조회 부담 감소; 7개 조사와 실제 지원 구분 | API 기능 범위 |
| 계정·인증 | C02/D02, CP-06 | Google 단일 SSO; 외부 인증 작업 중 유지·종료 폐기; settings 없음; 승인·권한 분리 | 인증 수명·세션·폐기 계약 |
| 레슨 | C03/D03, CP-09, LR01/02 | UUID, draft/latest/applied 독립; 마지막 본 논리삭제; V09 규격; 활성 행 최소 한 본, 각 SQL NULL 허용 | 저장/조회/삭제 계약 |
| 변환 | D05, CP-10 | 공통 레슨 정보와 Reference 입력 규격 연결; 불명 값 생성 금지; 승인 전 확인 | AI 변환 및 검증 |
| 실행 | D06, CP-02/03/04/06 | 명시 승인, 정확 대상 확인, 불명 효과 재쓰기 차단, 자동 재시도 없음; 범용 멱등키 의무 없음 | API/실행 계약 |
| 결과 | D07, CP-07 | 접수/승인/공개 구별; 확인된 결과만 반영; 기록과 실제 상태 분리 | API 결과 및 operations |
| 삭제 | D08, CP-11 | 내부 삭제와 외부 삭제 독립; 소유권·참조 보호 | API 삭제 계약 |
| 플랫폼 | C01/C04 | V06.3 URL/locator/actions; 공통 실행 조건은 실행 모듈; 후보 데이터 완성과 실제 지원 별도 | AI 실행·Reference 보완 |
| 작업기록 | OR01~08, SS01~11 | 사용자 입력/승인 대기 시 작업 종료; API 계약 확정 후 operations 상세; 이전 기록 enum 및 wire 미확정 | API 후 로그 |
| 모니터링 | C01, CP-03 | 장기 자동 모니터링 제외; 플랫폼 규격 변경 감지 배치의 범위·활성 별도 확인 | AI 설계 범위 확인 |

## 정보 접근

- 현행: 이 문서, DB V10 freeze/DDL/JSON Schema, 기존 공통 기준의 유지 항목.
- 참고: 이전 API/IO/operations 후보 및 플랫폼 관측 원본. 현행 계약으로 자동 채택하지 않는다.
- 작업본: 후속 API, AI 활용 설계, operations, Reference 후보 데이터.
- 이력: 이전 통합본과 검증 결과는 원본 보존.

## 남은 확인

- Confirm latest meeting/main state before project-wide state or phase synchronization
- Resolve snapshot nullability against any contrary earlier instruction before API contract if needed; frozen DDL currently permits SQL NULL individually
- Operations detailed outcome and record contract after API
- Reference candidates incomplete, no execution admission
