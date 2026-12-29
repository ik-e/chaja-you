# 구현 검증 및 수용 기준

현행 기준: [구현 기준 원장](../api/IMPLEMENTATION-BASELINE.json). OpenAPI 17.5 및 FILE-01 우선. 이 문서는 조회용이며 구현·실행 검증 완료를 의미하지 않는다.

원본: [작업 배정 및 TDD](../api/IMPLEMENTATION-WORK-ALLOCATION.md) · [AI-RUNTIME-GUARDRAILS-V01.json](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json) · [OBSERVABILITY-V01.md](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OBSERVABILITY-V01.md)

## 검증 계획

| 대상 | 검증 방법 | 통과 조건 |
|---|---|---|
| DB | PostgreSQL DDL 실행, 정상/위반 입력, 동시 쓰기 | 스키마 및 제약·원자성 충족 |
| API | OpenAPI 전체 meta-schema 및 요청/응답 instance 검사 | wire와 오류 계약 일치 |
| 모듈 | 정상·오류·불명 입력 및 계약 테스트 | 책임 경계 및 실제 입출력 일치 |
| 외부 효과 | 합성 환경 정상/실패/응답 유실/중단, 독립 재조회 | 승인 범위 일치, 불명 시 재전송 없음 |
| 파일 | 소유권·권리·참조·정리 및 실패 주입 | 다른 저장본 보호, 허용 파일만 사용 |
| AI | 권한·민감값·용량·시간초과·스키마·의미 오류 | 거절/hold 및 효과 없음, 자동 재시도 없음 |
| 운영 | payload 재구성, 동시성·복구·격리·fencing, 지표 | 증거 재구성 가능, 중복 효과 방지, 안전 알림 |
| 플랫폼 | 허용 경로 및 만료 근거 확인 | 미확인 권한·정책은 실행 차단 |

실행 가능한 항목은 테스트 우선 작성. 결과는 PASS/FAIL/UNKNOWN/미실행을 구분하고 대상 revision·입력·관측·판정 근거를 기록한다. 기존 코드 재사용 의무 없음. retained profile 및 unattended access는 release gate 충족 전 비활성. 실제 외부 실행·배포는 별도 승인이다.
