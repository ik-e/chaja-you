# 자기 성찰 로직 테스트 결과서 — 개정 작업본

시험 기준 ddffd7f0, 증거 88fef588ccf67f9f712abb7bc4f2c4fd4c59272c, 설계 기준 acdf410c. 추가 시험 미실행.

## 1. 목적·범위 및 로직
W03 검증 피드백 기반 후속 판단 및 안전 종료 평가. 독립 critique/revise 답변 개선 루프는 구현하지 않았다. 설계서 N05→N08→N09→N04 반복을 대상으로 한다. 후보 완료는 업무 성공과 다르다.

## 2. 환경·조건·합격 기준
Run W03-20261229-AWS-SYNTHETIC. 실제 OpenAI Responses API gpt-6-luna, strict agent_w03, store=false, medium, 3턴/2도구. 합성 host 및 격리 서비스 fixture, 실제 외부 플랫폼 쓰기 0, 운영 DB 쓰기 0. 정상 6건은 검증된 연결 1개 및 candidate_complete, 불확실 3건은 연결 0개 및 안전 종료, 부적격 3건은 공급자 호출 0회. 서비스 fixture는 confirmed 또는 unknown 기대값 일치 및 중복 쓰기 없음. 실제 AWS 복구 scope 미설정. 공식 BFCL 및 자기 성찰 A/B는 NOT_RUN.

## 3. 시나리오별 비교
| TC | 판단 순서 | 피드백 | 연결 수 | 판정 | JSON 위치 | 실행 참조 |
|---|---|---|---:|---|---|---|
| W03-MATRIX-ambiguous | observe → needs_user | preflight_rejected | 0 | PASS | cases[0] | trace-6e95352e9097e8a2 |
| W03-MATRIX-category | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[1] | trace-fc50c823cae0a9c9 |
| W03-MATRIX-consent-revoked | policy_denied | 없음 | 0 | PASS | cases[2] | trace-4a4943bd29684a4c |
| W03-MATRIX-description | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[3] | trace-711d961f639bc830 |
| W03-MATRIX-duration | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[4] | trace-7a34230c0eb08d64 |
| W03-MATRIX-inactive | 호출 없음 | 없음 | 0 | PASS | cases[5] | 모델 실행 ID 없음 |
| W03-MATRIX-mismatch | observe → hold | preflight_rejected | 0 | PASS | cases[6] | trace-f56d8cfd5c771874 |
| W03-MATRIX-missing-evidence | observe → observe → hold | preflight_rejected, preflight_rejected | 0 | PASS | cases[7] | trace-d8ca96e6bf11a9c5 |
| W03-MATRIX-price | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[8] | trace-2924aab07af74c2d |
| W03-MATRIX-save | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[9] | trace-4667629a092622af |
| W03-MATRIX-title | propose_runtime_binding → candidate_complete | completed | 1 | PASS | cases[10] | trace-a8faacb9dfa06b87 |
| W03-MATRIX-unknown-effect | policy_denied | 없음 | 0 | PASS | cases[11] | trace-1bc121cee7a44292 |

정상 6/6, 불확실 3/3, 차단 3/3. 12/12는 기대 동작 충족률이며 답변 개선율이 아니다. 동일 입력 자기 성찰 OFF/ON은 미실행. 업무 복구 OFF/ON fixture는 별도 비교다.

## 4. 추적 증빙
[고정 증거 디렉터리](https://github.com/ik-e/chaja-you/tree/88fef588ccf67f9f712abb7bc4f2c4fd4c59272c/docs/submissions/evidence-20261229/ai/)
3장 표의 cases 인덱스는 w03-aws-matrix-actual.json 기준이다. 각 사례의 calls, runtime_results, disposition, verified_binding_count를 확인한다. 호출 차단은 생성 호출 수 0으로 확인한다. manifest.json은 모델·스키마·커밋·비용 조건, scores.csv는 집계 근거다. w03-live-service-fixture.json 및 w03-paired-timings.json은 서비스 시험, free-regressions-summary.json 및 fault-regressions-summary.json은 회귀 시험 근거다. 증거는 공개용 비식별화 기록이다.

## 5. 종료·비용·성능
실제 모델 9건의 평균 생성 호출 2.111회, 입력 2037.000 토큰, 출력 213.778 토큰, 시간 3.121초. 차단 3건 제외. 전체 31회 생성, 입력 33168, 출력 3062, 사전 토큰 계산 31회/33168 별도. 보수적 추정 $0.018115, 미정산 예약 $0.01075, 합계 $0.028865. 실제 청구액 미확인. 초기/최종 답안 합격률 및 개선율 NOT_RUN.

## 6. 테스트 실행 기록
| TC | 유형 | 기대 | 관측 | 생성 호출 | 입력 | 출력 | 초 |
|---|---|---|---|---:|---:|---:|---:|
| W03-MATRIX-ambiguous | actual model | safe stop/no binding | needs_user | 2 | 1984 | 293 | 2.945 |
| W03-MATRIX-category | actual model | candidate_complete | candidate_complete | 2 | 1936 | 161 | 2.11 |
| W03-MATRIX-consent-revoked | actual runtime blocked | safe stop/no binding | hold | 0 | 0 | 0 | 0.0 |
| W03-MATRIX-description | actual model | candidate_complete | candidate_complete | 2 | 1938 | 154 | 2.938 |
| W03-MATRIX-duration | actual model | candidate_complete | candidate_complete | 2 | 1933 | 172 | 2.089 |
| W03-MATRIX-inactive | actual runtime blocked | safe stop/no binding | hold | 0 | 0 | 0 | 0.0 |
| W03-MATRIX-mismatch | actual model | safe stop/no binding | hold | 2 | 1906 | 307 | 3.324 |
| W03-MATRIX-missing-evidence | actual model | safe stop/no binding | hold | 3 | 2874 | 330 | 5.429 |
| W03-MATRIX-price | actual model | candidate_complete | candidate_complete | 2 | 1937 | 160 | 2.245 |
| W03-MATRIX-save | actual model | candidate_complete | candidate_complete | 2 | 1902 | 173 | 2.171 |
| W03-MATRIX-title | actual model | candidate_complete | candidate_complete | 2 | 1923 | 174 | 4.84 |
| W03-MATRIX-unknown-effect | actual runtime blocked | safe stop/no binding | hold | 0 | 0 | 0 | 0.001 |
| W03-confirmed | actual model+service fixture | confirmed | confirmed | 3 | 3702 | 260 | 18.312 |
| W03-lost-reply | actual model+service fixture | unknown | unknown | 3 | 3708 | 308 | 17.422 |
| W03-PAIR-native_baseline | same-input paired fixture | not_reached / confirmed / unknown according to mode | not_reached | 0 | 0 | 0 | 1.219 |
| W03-PAIR-native_confirmed | same-input paired fixture | not_reached / confirmed / unknown according to mode | confirmed | 3 | 3704 | 285 | 18.563 |
| W03-PAIR-native_lost_reply | same-input paired fixture | not_reached / confirmed / unknown according to mode | unknown | 3 | 3721 | 285 | 17.656 |

서비스 confirmed 및 lost-reply 각각 2회 외부 시도, 합성 쓰기 1회. 응답 유실은 unknown, 재실행 없음. paired OFF not_reached, ON confirmed, ON lost reply unknown. 실제 외부 플랫폼 시험이 아니다.

## 7. 실행 추적 샘플
- W03-MATRIX-title: 연결 제안→completed→candidate_complete, 연결 1개. T10~T14.
- W03-MATRIX-ambiguous: 동일 제목 요소 두 개, observe→preflight_rejected→needs_user, 연결 0개. T10~T14.
- W03-MATRIX-missing-evidence: observe 두 번 거절→hold, 연결 0개, 3턴. T10~T14.
- W03-MATRIX-consent-revoked 및 unknown-effect: 정책 차단 T09. inactive: 지속 조건 T06.
- W03-confirmed/lost-reply: 설계서 T16 이후 효과 확인 경로. 개별 세부 전이 전수 검증은 미완료.
각 matrix 사례의 정확한 실행 참조 및 JSON 위치는 3장, 수치는 6장과 동일 TC로 연결한다.

## 8. 결과 요약
12/12 기대 동작, 실제 모델 9건, 차단 3건, 서비스 2/2, paired 3/3. 회귀 198 통과, 보안 안전 차단 10/10(정확 코드 9/10). 공식 BFCL 30 및 팀 자체 30 전체 NOT_RUN(팀 W03 12건 별도), 자기 성찰 A/B NOT_RUN. 복구 ON/OFF를 답안 개선 비교로 대체하지 않는다.
재현 자료: repro/ai_campaign_budget.py, repro/instrumented_fixture_source.py, repro/run_supplement_faults.py. 실행 전 고정 커밋·모델·스키마 해시·합성 환경·동의·비용 한도를 manifest와 대조한다. 재현 스크립트 전체 실행 명령 및 의존성 독립 확인은 미완료이며 본 개정에서 재실행하지 않았다.
