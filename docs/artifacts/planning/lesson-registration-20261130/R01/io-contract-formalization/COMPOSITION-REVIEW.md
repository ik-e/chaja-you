# 입출력 계약 합성 및 설계 필요성 검토 V0.1

2026-12-03 / R01 · TASK-058. 기준 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 보완 V0.1 `1009c9e2e2418e8c357d4e0c165efba0c038beab`. **후보 검토이며 공유 계약/제품 코드/직접 IF 합의·실제 실행 승인 변경 없음**.

[합성 검토 원장](composition-review-v01.json) · [보완 후보 Schema V0.2](internal-io-v02.schema.json) · [반례 입력](composition-fixtures-v01.json) · [검증 결과](composition-validation-v01.json) · [재실행 검사기](verify-composition.cjs)

## 발견 사항

| ID | 문제 | 조치 |
| --- | --- | --- |
| G-C01 | 기존 수락 mutation 후 독립 확인 READ가 I4 V0.1에 표현되지 않음 | VERIFICATION_READ 논리 변형, 새 API 없음 |
| G-C02 | A22 독립 탐색에 업무 goal/permission 강제 및 query 중복 | 지원 읽기 rule/standalone 권한 후보, 기존 nested query만 사용 |
| G-C03 | 이전 I2 검사기가 unrelated revision 변경까지 거절 | 정확한 relevant-basis 동등성 증명과 원래 locator 유지, 참조 검사 수정 |
| G-C04 | 준비값 → Store_preparation에 rule/effect/impact/consent/answer 문맥 부족 | 기존 AC03/04/05/06 조합 및 AC07 fence 의무 명시, 별도 저장/호출 강제 없음 |
| G-C05 | 외부 evidence 후보 → 신뢰 evidence ref 연결 불명확, occurrence 없는 shape 통과 | occurrence 요구, 기존 AC06/03/07 독립 적격 및 authoritative 기록 연결; 실제 proof 별도 |
| G-C06 | 새로운 consume과 과거 consume 응답 구별 부족 | ALREADY_CONSUMED는 과거 결과만; live exclusive one-shot gate 별도 |
| G-C07 | 실제 material representation 및 정확 복수 scope/claim 증명 | 관련 owner 및 actual 검증 대기, 새 저장 구조 결정 없음 |

G-C01~03은 보완 후보/검사기의 직접 확인된 누락 또는 과잉 조건이다. G-C04~06은 조합/안전 계약 구체화이고 기존 정본의 명시적 규칙을 대체하지 않는다. G-C07은 실제 증명 필요 항목으로 확정 결함 아님.

## 합성 및 필요성

16개 연결 의무, 11개 필요성 검토. 기존 F/US/action 및 route 참조와 대응: 48개 US, 349개 action, 260개 직접 API 미지정(내부 처리·local·hold 등 포함). 직접 API 없는 action은 누락으로 자동 판정하지 않는다. 전수 참조 확인은 동작·기획 요구 충족의 증명이 아니다.

```mermaid
flowchart LR
 R[I1 규칙] --> P[I2 준비값]
 P --> V[기존 coordinator 조합 / 검토]
 V --> A[명시 승인·수락]
 A --> F[새 consume + 현재 one-shot gate]
 F --> E[I4 외부 변경]
 E --> Q[I4 독립 확인 READ]
 Q --> K[AC06 독립 적격 / AC03·07 기록]
 E --> K
 K --> J[I5 판정 후보]
 J --> S[TX04A 조건부 확정]
 S --> O[업무 결과·APPLIED·근거]
```

불명/실패 및 별도 독립 READ 분기는 기존 규칙을 따른다. 위 조합은 논리적 책임과 데이터 관계이며 반드시 별도 함수/호출/트랜잭션으로 분리하지 않는다. 증거 참조는 권한·실제 사실 자체가 아니다. G-C03 동등성은 실제 trusted proof로 확인해야 하며 단순 같은 revision/digest만으로 충족하지 않는다.

- 기존 DB 9개 관계/97개 컬럼 및 40개 API 유지. 물리 최소성은 아직 입증되지 않음. 실제 소비자·필드별 write/lock·부하 검토 후만 삭제/병합 제안.
- 새 endpoint/테이블/저장본/별도 강제 모듈 없음. Discovery 외부 query 중복 제거, ReviewView 파생, accepted 입력과 LATEST/APPLIED 의미 분리, receipt와 current 분리.
- V0.2는 V0.1 대비 4개 schema 정의 추가(52→56) 및 기존 envelope 일부 수정. 형식으로 표현된 데이터 분기이지 신규 4개 모듈이나 정책 활성화가 아님. V0.1은 검토 근거로 유지.

## 검증

구조 검사 13/13, V0.1/V0.2 비교 반례 14/14, 기존 shape 회귀 35/35, synthetic 참조 시나리오 30/30. RB-03 원본 4개 blob 일치. 판정 `PASS_TARGETED_COMPOSITION_REVIEW_ONLY`.

실제 제품이나 전체 형식 검증이 아니다. 이전 35개 시험의 shape 기대값만 재검사했고 모든 semantic suite를 재실행하지 않았다. synthetic state/guard 모델은 일부 의미 제약의 예시이며 실제 concurrent DB, runtime, provider, trust resolver, 완전한 계약 합성, action-level lock 또는 요구 충족 증명이 아니다. 검사기는 제한된 JSON Schema 구현(date-time format annotation)이며 실제 Node CLI는 이번에 실행하지 않음. 실제 H04/H06, IF 직접 ACK, 구현 승인 별도.

다음: 후보의 변경점과 명확해진 조합 의무를 기존 문서에 참조로 연결하는 통합 보완 단계. 미확정 owner 계약과 제품 검증은 실제 승인/테스트에 맡기고, 새 공통 기준을 임의 확정하지 않는다.
