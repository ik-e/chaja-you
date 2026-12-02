# 06 · 평가 체계 검증 및 미결정

- 상태: **v0.1 검토 후보 · R01 승인 전**
- 정본: [validation.json](validation.json) · TASK-058 · 2026-11-30
- 이 문서는 위 JSON에서 작성한 사람 검토용 투영이며 승인·실측·구현 지시가 아니다.

Code Mode JavaScript에서 작성된 자료 구조의 실제 정적 검사와 결함 주입 실행; repository 공식 Python/Node 검증·제품 시험·실사용자 평가·실제 외부 실행 미실행.

| 구분 | 수량 |
| --- | --- |
| sources_internal | 10 |
| sources_external | 12 |
| values | 10 |
| criteria | 24 |
| scenarios | 11 |
| operations | 7 |
| features | 34 |

| 정적 검사 | 결과 |
| --- | --- |
| unique_ids | PASS |
| value_links | PASS |
| feature_trace | PASS |
| source_links | PASS |
| common_refs | PASS |
| test_refs | PASS |
| meaning_and_measure | PASS |
| scenario_links | PASS |
| operation_links | PASS |
| no_fabricated_targets | PASS |
| guard_and_unknown | PASS |
| scope_hold | PASS |
| no_result_claim | PASS |

| 결함 주입 | 기대 검사 | 검출 |
| --- | --- | --- |
| duplicate_criterion | unique_ids | PASS |
| dangling_value | value_links | PASS |
| missing_feature | feature_trace | PASS |
| bad_source | source_links | PASS |
| bad_invariant_ref | common_refs | PASS |
| bad_test_ref | test_refs | PASS |
| no_meaning | meaning_and_measure | PASS |
| scenario_dangling | scenario_links | PASS |
| ops_dangling | operation_links | PASS |
| invented_target | no_fabricated_targets | PASS |
| guard_missing | guard_and_unknown | PASS |
| p2_active | scope_hold | PASS |
| fake_result | no_result_claim | PASS |

## 미결정 및 의미 검증

| ID | 질문 | 권장안 | 책임 |
| --- | --- | --- | --- |
| OPEN-01 | 가치 가설 및 평가 영역 채택 범위 | 초안 전수 검토 후 승인 | R01 |
| OPEN-02 | 초기 pilot 대상·표본·업무/대안 설정 | 3~5명 측정 절차 탐색 제안, 실제 동의·조건 별도 | R01 |
| OPEN-03 | 시간 절감·완료·비용의 합격 목표 | 실측 기준선과 사용자 중요 차이 확보 후 사전 승인 | R01 |
| OPEN-04 | 관측 계약·로그·비식별 수집/보존 | 용어 및 IF 합의 후 필요한 최소 신호 | R01+affected owners |
| OPEN-05 | 운영 기간/최소 표본/SLO/알림 책임 | 운영 가능성/실측 후 승인; 안전 제약 보존 | R01+affected owners |
| OPEN-06 | TASK-058 및 생성 인덱스 연결 | 병행 용어 작업과 충돌 방지 위해 새 하위 디렉터리만 추가; 기존 TASK 원본/공식 프로젝션 통합은 독립 문서 검토 후 | R01 |

- 가치 가설의 타당성/누락/반례 의미 검토
- 정량 단위·측정 지점·분모·기간 및 실제 자료 존재 검증
- 정성 질문의 편향/이해도·독립 코딩 pilot
- 비교 조건 동등성·학습효과·안전 보류의 공정성
- 기존 22개 시험 및 신규 D04/P2 구간 의미 매핑
- 운영 임계값·수집 최소화·권한 및 대응 실제 가능성 검토
- 용어 정규화 완료 후 정확 행위/객체/관측 상태 연결

구조 검사 범위 내 PASS 여부만 기록. 의미·측정 타당성/제품 가치/운영 가능성은 미확인. 승인 기준이나 구현 재개 결정 아님.
