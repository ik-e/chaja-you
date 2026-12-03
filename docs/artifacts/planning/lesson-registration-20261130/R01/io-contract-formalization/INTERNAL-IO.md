# 내부 처리 단위 입출력 계약 보완 V0.1

2026-12-03 · R01 · TASK-058. RB-03 `d81081486b7f14b277c367d5b1fdac882022b247` 및 [데이터 lineage](DATA-LINEAGE.md) 기반. **정형 계약 검토 후보**. 기존 API/DB/정책/제품 코드/실행 승인 및 직접 IF ACK 변경 없음.

[정형 계약 원장](internal-contract-v01.json) · [JSON Schema](internal-io-v01.schema.json) · [시험 입력/출력](internal-io-fixtures-v01.json) · [검증 결과](internal-io-validation-v01.json) · [검사기](verify-internal-io.cjs)

## 핵심 결과

| 경계 | 정형 입출력 | 보장 |
| --- | --- | --- |
| I1 규칙 선택 | 정확 goal key, 플랫폼, 업무, 환경 → 고정 rule/manifest/condition/completion refs 및 capability 또는 미해결 | 지원/허용/권한 독립, 실제 HOLD |
| I2 정보 준비 | 정확 범위·규칙·필요 LATEST·현재 답변/자료 근거 → typed values/origins/requirements/issues, ready/eligible | 의미·단위·우선순위 보존, 순수 후보 |
| I3 인증 | 기존 AuthRequest/AuthResponse + 별도 runtime evidence | STATUS 저장 조회, receipt/current/grant 분리, H6 불변 |
| I4 실행 | 고정 WRITE/독립 READ/탐색/공식 미리보기 요청 → 실제 시도·조회·관측 후보 | 소비한 fence, exact correlation, 외부 실제 HOLD, 응답≠결과 |
| I5 판정 | 고정 수락·이전 상태·독립 근거·완료 규칙 → 판정/반영/claim 후보 | 순수 후보, AC03/07만 조건부 확정 |
| STORE | DRAFT 저장·수락·예약/소비·판정 확정·관리 종료·저장 읽기 | 정확 command/guard/receipt, scoped TX, provider I/O 금지 |

I2 검토 구성과 I3 runtime 경계를 포함하여 13개 논리 경계, 14개 하위 변환 후보 및 52개 schema 정의를 작성했다. 새 파일/서비스/테이블/클래스를 이 수만큼 구현하라는 의미가 아니다. 기존 exchange에 URN으로 직접 참조하고 타입을 복제하지 않는다. 참조는 실제 기존 schema와 함께 로드해야 하며, proof reference는 진위나 권한 자체가 아니다.

## 핵심 합성 경로

```mermaid
flowchart LR
 K[I1 규칙] --> P[I2 준비]
 L[LATEST 및 근거] --> P
 P --> V[검토 표현]
 V --> A[명시 승인 / TX02B]
 A --> F[TX03A 실행 보호]
 F --> E[I4 실제 시도·관측]
 E --> J[I5 순수 판정 후보]
 J --> S[TX04A 정확 확정]
 S --> O[반영본·업무 결과]
```

인증·권한·현재 안전은 각 필요한 경계에서 재검증한다. 입력이 필요하지 않은 READ/DELETE에 가짜 최신본을 만들지 않는다. 탐색과 미리보기는 수락 업무 실행과 다른 지원 읽기이며 실제 경로 활성화는 HOLD다. 조회/응답/실제 효과/판정을 분리한다. 반영 후보와 claim 해제 후보도 서로 독립이다.

## 검증 범위

현재 판정: **PASS_TARGETED_SHAPE_AND_GUARD_EXAMPLES_ONLY**. 구조 검사 14/14, 예시 검사 35/35 (형식 거부 13, 선택한 교차필드 거부 10 포함). 첫 예시 검사에서 발견한 A11 v2 타입과 A15 path 이름 오류는 기존 스키마가 아니라 예시를 수정했다. 실제 evidence의 충분성·검증된 rule의 내용·입력값의 의미 변환·동시성·실제 egress·보안은 검증하지 않았다. 합성 테스트는 다음 단계이며 전체 표준 JSON Schema validator 및 제품 실행은 별도다.

대표 transaction 이외에는 40개 route와 7개 TX의 기존 request/response 및 guard/matrix를 참조한다. 나머지 동작의 실제 field read/write/lock 집합은 아직 확정되지 않았다. 내부 포트 및 담당자 사이 8개 IF의 직접 합의는 별도이며 팀원 구현 방법을 결정하지 않는다.

재실행: 저장소 루트에서 `node docs/artifacts/planning/lesson-registration-20261130/R01/io-contract-formalization/verify-internal-io.cjs`. 이번 결과는 동일 검사 함수 실행이며 Node CLI를 실제 실행하지 않았다.

## 다음 작업

1. 계약의 연결별로 제공자 보장이 소비자 전제조건을 만족하는지 확인: 타입뿐 아니라 scope·version·provenance·권한·시간·불명·실제 상태 변화.
2. 정상/오류/부분 성공/동시성/응답 유실 흐름에서 상위 계약 보장 및 미충족 반례 확인. 실제 판정/저장/실행 검증과 구별.
3. 기존 설계가 불필요하게 복잡한지, 미사용 필드/중복 상태/중복 변환이 있는지 근거 기반 검토. 필요한 변경만 owner와 협의.
