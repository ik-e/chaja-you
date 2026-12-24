# 상세 설계 실행 계획 — API 중심

기준: [설계 기준](00-design-baseline.md), [논리 아키텍처](H-architecture.md), [상태 및 흐름](H-state-and-flows.md).

| 단계 | 산출물 | 상태 |
|---|---|---|
| 논리 구조 | H-architecture.md | 채택 |
| 모듈 계약 | H-api-centered-module-interfaces-v01.md + V02 | 작성, 의미 검증 필요 |
| 내부 기능 | H-api-centered-module-functions-v01.md | 작성 |
| 내부 흐름 | H-api-centered-internal-flows-v01.json | 추적 완료 |
| **선행: 전체 흐름 연결 검증** | **D-overall-flow-verification-v01.md** | **8개 큰 흐름·10개 연결 관문 검증. 충돌 1건, 조건부 보완 남음** |
| **통합 상세 설계** | **D-api-centered-integrated-detail-v01.md** | **W01~W04/I01 내부 입출력 및 Operations 시도별 TASK/END, 레슨 원자 반영, 조건부 2회 시도 DB/코드 충돌까지 검증. 대행 업무 공통 논리 상세 설계 완료 후보(§5D), 레슨 정·역변환 공통 인터페이스 및 6개 seed INPUT 135개 대조 완료(§5E: 48개 위치 연결·87개 미연결, 탈잉 미고정); R02 7개 플랫폼 실제 공고 기반 정방향·역변환 대조 완료(§5G), 프람피 selector/변환 규칙 동기화 및 연결 회귀 시험 추가(미실행). 7개 플랫폼 전체 필드·실행·142분기·DDL 시험은 남음** |
| 최종 검증 | H-api-centered-verification-v01.json 및 후속 검증 | 구조 검증 완료, 의미/타입/원자성 미완료 |
| 물리 설계 | 파일·함수·시험 계약 | 미착수 |
| 구현 대조 | 기존 코드 차이 및 시험 | 대행 업무 reader/writer/recovery 코드 차이 식별, 변경 및 테스트 미착수 |

우선 전체 사용자·시스템 흐름과 교차 연결을 확인한 뒤 정확한 필드·오류·AI·변환·레퍼런스 로직으로 진행한다. API/DB/사용자 흐름/상태 및 보안 계약을 기준으로 검증한다. 기존 4분류와 10책임, 22개 하위 구성, 131개 연산 수는 강제하지 않는다. 기록·정리는 호출자/자원 소유 모듈 내부 책임. 외부 I/O와 DB 트랜잭션 분리. 기존 API/DB/코드 변경은 별도 승인 필요.
