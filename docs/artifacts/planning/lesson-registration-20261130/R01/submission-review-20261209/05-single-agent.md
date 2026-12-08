# 찾아you · 단일 에이전트 상태 전이 그래프 설계서

> DLV-05 · 2026-12-08 기준 / 12-09 제출 준비 · **팀장 검토용 개정 후보. 승인·공식 제출·배포 아님.**
> 설계 방향 1db8af53 / 구현 후보 153db7c1 / 기존 제출 기준 RB-03. 서로 다른 기준의 검증 결과를 합산하지 않는다.

## 1. 목적과 범위

단일 에이전트의 책임은 원본 사실 추출, 대상 플랫폼 후보 변환, 결정적 규칙 검증, 제한적 근거 보정이다. 모델은 계정 인증·원본 정본 변경·외부 제출 권한을 갖지 않는다. 실제 프레임워크 구현/모델 종류는 코드 및 실측 증거에 따라 기록한다.

## 2. 상태·노드·전이

```mermaid
flowchart TD
 A[독립 준비 요청] --> B[원본·규칙·현재 권리 검사]
 B -->|유효| C[모델 후보 생성]
 B -->|불가| E[안전 종료]
 C --> D[근거·필수값·규칙 검사]
 D -->|정상| R[준비 결과 반환·종료]
 D -->|근거 부족 또는 충돌| Q[질문 반환·종료]
 D -->|근거 내 보정 가능| F[제한 보정]
 F --> G[같은 기준 재검증]
 G -->|정상| R
 G -->|보정 실패 또는 한도| E
 C -->|실패·timeout| E
 Q -. 새 사용자 요청 .-> A
```

질문/승인/인증 안내는 사용자 응답을 기다리는 영속 WAIT 작업이 아니다. PREPARE END에 정확한 결과를 필요한 만큼 한 번 기록하고 새 요청에서 참조한다.

## 3. 모델·프롬프트 정책

원본에 없는 사실·가격·시간·VAT·이미지 권리 등을 생성하지 않는다. 플랫폼별 규칙과 원문을 구분하여 structured 후보와 근거 locator를 출력한다. 원문 및 외부 콘텐츠는 신뢰되지 않는 데이터다. 모델/프롬프트/설정/제한시간·토큰·비용은 실제 실행별 기록. 구체 신규 모델과 수치 성과 미확정.

## 4. 추론·도구 선택 및 기록

계획/행동/검사/선택 결과만 구조화해 기록하고 내부 비공개 추론 원문은 저장·공개하지 않는다. Tool은 읽기·후보 생성·검증·제한 보정 범위. 시스템은 결정적으로 규칙/출처/권한을 검사하고 필요하면 사용자에게 질문한다.

## 5. 메모리와 상태 정의

| 상태·값 | 수명 | 용도 |
| --- | --- | --- |
| 원본, 대상, 규칙, 자료 참조 | 요청 및 정본 | 현재 입력과 기준 |
| 후보·근거·검증 이슈 | 작업 중 | 후보 평가 및 질문 |
| 보정 횟수·종료 이유 | 작업 중 및 필요한 END 근거 | 상한, 결과 추적 |
| preparation_end_id, items | 필요 사실 한 번 보존 | 보완/정확 승인 참조 |
| 사용자 보완·승인 | 새 독립 요청 | 정확한 END·항목·현재 권리 재검증 |

장기 모델 대화/graph checkpoint를 기본 영속 상태로 강제하지 않는다. 수락된 작업 및 인증 challenge는 필요한 별도 수명만 유지. 실제 준비 결과와 새 실행 효과를 구분한다.

## 6. 구현 노드·종료 조건·검증

기존 PreparationPort와 deterministic validators, 선택적 1회 field remapping wrapper 및 합성 테스트를 재사용 검토. 정상 ready, 사용자 보완 질문, 근거 없는 후보 차단, 모델 실패/한도/timeout의 안전 종료. 기존 코드와 새 END/후속 요청 연결을 구현·시험해야 한다. 실제 모델 A/B 효과는 06 결과서에 분리. [기존 9항목 설계서](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/step3/submission-rb03/%EB%8B%A8%EC%9D%BC%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8_%EC%83%81%ED%83%9C%EC%A0%84%EC%9D%B4%EA%B7%B8%EB%9E%98%ED%94%84_%EC%84%A4%EA%B3%84%EC%84%9C.md)의 유효한 프롬프트/도구/종료 정책은 상속하며 이전 generation/receipt/대기 경계의 충돌 사항은 교체.

## 기준 및 증거
- [통합 설계와 적용 경계](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md) · [정책 v04](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/effective-policy-v04.json) · [구현 순서](https://github.com/ik-e/chaja-you/blob/1db8af5362d93ffe1ae5bd1828c4f4c40b90dc5e/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/implementation-order-v01.json)
- [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) (대상 09dc8d65), [보완 후보/미실행 기록](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) (153db7c1)
