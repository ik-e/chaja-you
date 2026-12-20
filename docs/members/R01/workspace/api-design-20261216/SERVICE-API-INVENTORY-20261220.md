# 서비스 API 목록 — 설계 작업 정본
16개 후보: 개별 정적 설계 16, 통합 충분성 미확정. 기본 완료는 정적 설계이며 구현/통합 확정 아님.

| ID | 명칭 | Method | URL | 상태 |
|---|---|---|---|---|
| A01 | Google 로그인 | POST | /auth/google | 기본 완료 |
| A02 | 서비스 인증 확인 | GET | /account | 기본 완료 |
| A03 | 계정 탈퇴 | DELETE | /account | 기본 완료 |
| A04 | 서비스 로그아웃 | DELETE | /auth/session | 기본 완료 |
| L01 | 레슨 생성 | POST | /lessons | 기본 완료 |
| L02 | 레슨 목록 조회 | GET | /lessons | 기본 완료 |
| L03 | 레슨 상세 조회 | GET | /lessons/{lesson_id} | 기본 완료 |
| L04 | 임시본 저장 | PUT | /lessons/{lesson_id}/draft | 기본 완료 |
| L05 | 최신본 저장 | PUT | /lessons/{lesson_id}/latest | 기본 완료 |
| L06 | 레슨 삭제 | DELETE | /lessons/{lesson_id} | 기본 완료 |
| L07 | 임시본 삭제 | DELETE | /lessons/{lesson_id}/draft | 기본 완료 |
| P01 | 플랫폼 목록 조회 | GET | /platforms | 기본 완료 |
| W01 | 외부 업무 준비 | POST | /preparations | 기본 완료 |
| W02 | 연결된 외부 레슨 관리 정보 조회 | POST | /external-targets/observe | 통합 검토 중 |
| W03 | 외부 업무 실행 | POST | /executions | 통합 검토 중 |
| W04 | 업무 진행 및 결과 조회 | GET | /works/{work_ref} | 통합 검토 중 |

## 상세 계약
- A01~04 AUTH-DETAILED-CONTRACT-20261220.md
- L01~07 LESSON-API-DESIGN-20261220.md
- P01 PLATFORM-API-DESIGN-20261220.md
- W01 PREPARATION-API-DESIGN-20261220.md
- W02 EXTERNAL-OBSERVATION-API-DESIGN-20261220.md
- W03 EXECUTION-API-DESIGN-20261220.md
- W04 WORK-RESULT-API-DESIGN-20261220.md

## 제외 및 후속
레퍼런스 조회, 외부 인증 확인, 브라우저 자원 관리, AI 변환/예외는 내부 처리. 로컬 실행기 폐기, 자동 모니터링 제외. 원격 화면 연결 및 Google 외부 인터페이스는 별도 통신 계약. W05 독립 API 제거: 실행 결과 검증 및 응답 유실 대응은 W03 내부 처리, 기록된 진행/결과 조회는 W04, 현재 외부 관리 정보 조회는 W02. 현재 관측만으로 과거 업무 성공 확정 금지. 종료 후 불명 결과는 근거 없이는 UNKNOWN 유지. READ/REFRESH 의미 및 실제 목표 범위 후속 검증. 기존 V16 OpenAPI는 역사적 후보이며 본 목록과 아직 미동기화.

## 관리 규칙
목록→상세 계약→개별 시퀀스→필요충분 검증→보완→목록 상태 갱신. 추가/삭제/변경은 근거와 커밋 기록. 전체 사용자 API 이후 내부 모듈/통신/OpenAPI 통합. 통합 검토 SERVICE-API-INTEGRATION-REVIEW-20261220.md. 사용자 검토 및 승인 전 내부 모듈/OpenAPI 통합 금지.
