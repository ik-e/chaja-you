# 독립 서비스 처리 — 원본 합성 행 경계 검사
기존 X01~X06 변이 함수를 변경하지 않고 같은 DB fixture에 적용. 기존 DB-FIXTURE 검사와 새 선택 MOCK 검사 결과를 비교. 17/17 기대값; 기존 6개 false accept 재현 및 차단, 추가 정상 4개/거부 7개. D09~D10 2/2; [상세 추적 D01~D08](R03-INDEPENDENT-SERVICE-PROCESS-DETAIL.md)과 합쳐 구조·선택 검사 10/10. 기존 691/691 또는 v0.1 38/38과 합산 금지.

| ID | 기존 검사 | 추가 경계 검사 | 기대값 |
|---|---|---|---|
| X01 access target not in verified account/work scope | ACCEPT | REJECT/HOLD | PASS |
| X02 goal judgment evidence explicitly points to wrong target | ACCEPT | REJECT/HOLD | PASS |
| X03 unqualified user report with no independent observation proofs updates APPLIED | ACCEPT | REJECT/HOLD | PASS |
| X04 mock proofs used to present ACTUAL account/work/access | ACCEPT | REJECT/HOLD | PASS |
| X05 unrelated SNS consent used for exact access scope | ACCEPT | REJECT/HOLD | PASS |
| X06 exclusive target observation copied to another never-linked lesson | ACCEPT | REJECT/HOLD | PASS |
| Y01 wrong field path | REJECT | REJECT/HOLD | PASS |
| Y02 wrong query target | ACCEPT | REJECT/HOLD | PASS |
| Y03 wrong attempt correlation | ACCEPT | REJECT/HOLD | PASS |
| Y04 attempt after access block | ACCEPT | REJECT/HOLD | PASS |
| Y05 value mismatch | REJECT | REJECT/HOLD | PASS |
| Y06 identity namespace mismatch | REJECT | REJECT/HOLD | PASS |
| Y07 original valid sample | ACCEPT | ACCEPT | PASS |
| Y08 independent DRAFT edit | ACCEPT | ACCEPT | PASS |
| Y09 unrelated unused consent | ACCEPT | ACCEPT | PASS |
| Y10 consistent changed sample value | ACCEPT | ACCEPT | PASS |
| Y11 cyclic proof | REJECT | REJECT/HOLD | PASS |

MOCK 기존 대상 관리 조회의 정확 계정·목표·대상·값·시점·query/attempt/access 관계와 증거 그래프 검사. ACTUAL, SNS 공유, 과거/공유 관계, 비조회 완료 proof는 이 모형의 표현 범위를 넘어 보류. 합법적 과거 연결이나 검증된 사용자 증거 자체를 거부하는 정책 변경 아님. 기존 DB 검증기 및 DDL 수정 없음. 실제 PG/제품/API/외부/경합 검증 아님. 실제 권한·증거 자격 및 활성/역사 관계 표현 보완 후 positive/negative 검증 추가 필요.

[재현 코드](r03-independent-fixture-boundary-check.cjs) (node 실행) · [정형 결과](r03-independent-fixture-boundary-results.json)
