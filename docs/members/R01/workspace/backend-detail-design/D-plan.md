# 상세 설계 실행 계획 D01–D10

상태: R01 승인, H07 확정 기준으로 진행 (2026-12-24).
기준: [상위 아키텍처](H-architecture.md), [상태 및 흐름](H-state-and-flows.md), [검증 및 승인](H-review.md), [설계 기준](00-design-baseline.md).
기존 API/DB 정본 우선. 참고 자료는 [manifest](manifest.json)에서 필요할 때 조회하며 재검증한다.

| ID | 작업 | 완료 조건 | 산출물 |
|---|---|---|---|
| D01 | 데이터 계약 | 출처, 타입, 필수/조건, 소유, 전달/저장, 실패 조건 | D-data-contracts.json |
| D02 | 상태 판정 | 대상 키, 배타적·완전한 값, DB/runtime 근거, 불명 구분 | D-state-transitions.json |
| D03 | 상태 전이 | 사건, guard, 처리, 변경, no-op/실패/불명, 사용자 표시 | D-state-transitions.json |
| D04 | 기능 명세 | 책임, 입력, 처리, 출력, 선후조건 | D-function-specifications.json |
| D05 | 기능 연결 | 호출, 데이터 전달, 자원 경계, 동기/비동기, 트랜잭션 | D-function-specifications.json |
| D06 | 예외 | 판정, 안전 대응, 복구, 중단, 알림, 중복 방지 | D-function-specifications.json |
| D07 | 모듈 | 책임, 의존, 경계 및 분리 필요성 | D-implementation-structure.json |
| D08 | 파일 | 경로, 책임, 소유 기능 | D-implementation-structure.json |
| D09 | 함수 | 시그니처, 처리, 호출, 예외, 시험 연결 | D-implementation-structure.json |
| D10 | 검증 | 양방향 추적, 필요성, 충분성, 정합성, 구현 가능성 | D-review.md |

## 진행 방식
D01–D06은 흐름별로 반복하여 상호 검증한다. 계정 A01–A05, 레슨 L01–L07 및 파일 F01–F02, 플랫폼 P01 및 준비 W01, 외부 조회 W02, 변경 W03, 상태 W04, 불러오기 I01, 시스템 S01–S07 순으로 진행하되 공통 계약은 재사용한다. 20 공개 흐름과 7 시스템 흐름, 원본 분기 142개를 추적한다. 분기 개수 일치만으로 의미적 검증을 대체하지 않는다.
D07–D09는 기능 명세를 기준으로 도출하며 기존 코드에 억지로 맞추지 않는다. D10 이후 실제 구현과 대조한다.
계약 충돌은 근거와 영향 범위를 기록하고 승인 없이 API/DB를 변경하지 않는다. 외부 쓰기, 무인 실행 및 운영 활성화는 별도 검증 대상이다.

## 초기 상태
D01 착수 준비. D02–D10 대기. 아직 상세 명세 확정 또는 구현 검증을 주장하지 않는다.
