# 멀티 에이전트 협업 아키텍처 설계서

찾아you · 2026.12.09

## 1. 아키텍처 관계

현재 확인되는 구조는 단일 정보 추출 AI와 서버·실행 코드의 협력이다. 서버 및 실행 코드를 별도 AI로 계산하지 않는다.

```mermaid
flowchart LR
 U[강사·웹 UI] --> S[서버]
 S --> A[정보 추출 AI]
 A --> V[서버 검증]
 V --> U
 U -->|별도 사용자 승인| S
 S --> X[격리 실행환경]
 X --> E[외부 플랫폼]
 E --> O[독립 관측·판정]
 O --> S
 S --> DB[(PostgreSQL)]
```

그림은 현재 서비스의 역할과 재설계 후보의 권한·효과 경계를 설명한다. 실제 다중 AI 협업 그래프는 아니다.

## 2. 구조 선택 근거

확인된 현재 구현은 하나의 교체 가능한 Extractor와 결정적 검사 코드다. 별도 평가 AI 또는 분산 위임 구조는 채택되지 않았다. 추가 역할·의견 계약·비교 시험은 별도 설계 판단 없이 확정하지 않는다. 다중 AI를 요구하는 교육 항목을 충족했다고 주장하지 않는다.

## 3. 역할 · 권한

| 역할 | 책임 |
| --- | --- |
| 사용자 | 레슨 입력 및 정확 승인·인증 동의 |
| 정보 추출 AI | 허용 원문과 필드로 사실 후보·인용 반환 |
| 서버 코드 | 소유권·입력·근거·규칙·승인 확인 및 결과 제공 |
| 실행·관측 코드 | 정확 수락·수행권·인증의 목표만 실행, 독립 관측 |
| DB | 정본과 필요한 업무 기록 보존 |

AI는 승인·인증 비밀·정본 쓰기·외부 변경 권한을 갖지 않는다.

## 4. 라우팅 · 인계 · MCP

기존 준비 코드가 Extractor.extract(source_text, fields)를 호출한다. 후보는 코드가 검사한다. 목표 준비·승인·수락은 [입출력 연결](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json) 및 [writer 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json)의 의미 경계를 따른다. 사용자 보완과 승인은 별도의 요청이다. 현재 MCP 또는 모델 간 직접 호출은 구현되지 않았다.

## 5. 메시지 실패 · 데드락 · 폴백

기존 정보 추출기의 호출·응답 오류는 PortFailure로 반환한다. 목표 외부 효과 보호 정책은 정확 수락 및 현재 권한을 재검증하고 불명 효과의 추가 쓰기를 차단한다. 동일 외부 효과를 자동 재실행하지 않는다. 실제 신규 협업 메시지 큐·에이전트 경합·시간 제한 시험은 없다.

## 6. 협업 검증

기존 단일 추출·검사, 모의 등록 및 합성 보정의 증거는 다중 AI 협업의 증거가 아니다. 실제 다중 AI 정상/실패 테스트·도구 간 메시지 trace·품질 및 비용 비교는 미실행이다. 교육용 협업 구조의 적용 여부는 별도 판단이 필요하다.

## 7. 역할 · 책임 매트릭스

| 처리 | 반환·기록 책임 |
| --- | --- |
| 정보 추출 | Extractor가 후보 배열 반환 |
| 준비 검사 | 서버 코드가 Preparation 또는 오류 반환 |
| 업무 수락·실행·관측 | 목표 writer·실행 코드가 필요한 정확 기록과 관측 사실 생성 |
| 승인 | 사용자 명시 결정, 서버의 정확 승인 검증 |

## 8. 인계 계약

기존 추출기 계약은 source_text: str, fields: list[dict] → field, value, quote 후보 배열이다. 기존 Preparation과 목표 PreparationContinuation은 서로 다른 계약이다. 목표 준비·사용자 결정·수락·실행의 정확 타입은 [통합 스키마](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)에 정의되어 있다. 별도 AI 평가 의견 스키마는 정본에 채택되지 않았으므로 제출 설계에 포함하지 않는다.

## 9. 공유 상태

기존 서비스의 레슨·자료 및 필요한 업무 기록을 사용하며 별도 다중 AI 공유 State를 추가하지 않는다. 새 준비 기록과 외부 효과 보호는 목표 설계 후보이며 실제 공개 연결·전체 이관은 미완료다.

근거: [기존 준비 코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [통합 스키마](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [정책](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 검증](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json).
