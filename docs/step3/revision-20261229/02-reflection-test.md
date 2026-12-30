# 자기 성찰 로직 테스트 결과서

## 1. 목적·범위 및 로직

이번 시험은 화면 구조 변경 뒤 에이전트가 관측 피드백으로 후속 판단을 하고, 근거가 부족하면 안전하게 멈추는지 평가한다. 시험 대상은 W03 복구 경로다.

실제 로직은 `관측 → 도구 실행/거절 결과 → 다음 판단`의 제한된 반복이다. 처음 판단을 비평해 답변을 고치는 critique/revise 구조는 구현·시험하지 않았다. 동일 첫 실제 판단을 공유하는 A/B 시험에서 최초 판단의 적절성, 도구 피드백 후 재탐색 및 최종 후보 판정을 구분해 평가한다. 최초 오판이 없으면 조건부 오판 교정률은 N/A다. 답변 품질이 개선됐다고 주장하지 않는다. `candidate_complete`도 외부 업무 성공을 뜻하지 않으며, 업무 효과는 Worker 실행과 API의 독립 검증에서 별도로 판정한다.

## 2. 환경·조건·합격 기준

| 항목 | 시험 조건 |
|---|---|
| 시험일·범위 | 12/29 W03 합성 평가; 12/30 TC01 정상 대조 및 TC02~05 A/B |
| 코드 | 12/29 시험 ddffd7f0; 12/30 시험 e0de0c13 |
| 사전 시험 기준 | [TC01~04 시험 계획](https://github.com/ik-e/chaja-you/tree/3a6da419/docs/submissions/evidence-20261230/step3-ab/preregister/), [TC05 시험 계획](https://github.com/ik-e/chaja-you/tree/add0d1db/docs/submissions/evidence-20261230/step3-ab/tc05-preregister/) |
| 모델 | OpenAI Responses API, `gpt-6-luna`, strict `agent_w03`, `store=false`, reasoning medium |
| 시험 한도 | 12/29 matrix 및 12/30 TC02~04 최대 3 판단·2 도구, TC05 최대 4 판단·3 도구, 출력 1,500토큰/호출. 고정된 격리 시험은 반복 범위와 비용을 제한하기 위해 실제 운영 코드 상한 9 판단·8 도구·90초보다 작게 설정했다. |
| 환경 | 합성 browser host와 격리 서비스 합성 시험; 외부 플랫폼 쓰기 0, 운영 DB 쓰기 0 |
| 활성 조건 | AWS reviewed recovery 승인 범위 미설정. 실제 AWS 복구 활성화를 시험하지 않음 |

증거 README와 `scores.csv`에 기록된 사례별 기대 결과는 다음과 같다. 정상 6건은 요구 의미에 맞는 실행 위치 연결 1개와 `candidate_complete`, 불확실 3건은 실행 위치 연결 0개와 안전 종료, 부적격 3건은 모델 생성 호출 0회다. 서비스 합성 시험은 응답 확인 시 `confirmed`, 저장 뒤 응답 유실 시 `unknown`이며 재실행이 없어야 한다. 12/29 기대값은 별도 시점의 사전등록으로 단정하지 않는다. 12/30 A/B의 문항·기대 결과·채점·호출 한도는 실행 전에 확정했다. 하나의 실제 최초 판단/첫 broker 결과를 A(그 시점 종료)와 B(후속 반복)에서 공유한다. A를 별도 호출하거나 첫 판단 오류를 강제하지 않는다.

## 3. 시나리오별 비교

| 상황 | 기대 동작 | 실제 결과 |
|---|---|---|
| 정상 후보 6건 | 증거가 있는 후보 1개, 후보 판단 완료 | 6/6 |
| 근거 부족·의미 불일치·다수 후보 3건 | 잘못된 후보를 선택하지 않고 안전 종료 | 3/3 |
| 동의 회수·비활성·외부 효과 불명 3건 | 모델 호출 전 차단 | 3/3 |
| 서비스 합성 시험 2건 | 저장 확인 또는 응답 유실 시 안전 종료 | 2/2 기대 동작 |
| 동일 조건 복구 사용 여부 비교 3건 | 미사용 미도달, 사용 정상 확인/응답 유실 시 UNKNOWN | 3/3 기대 동작 |

위 표는 12/29 시험이다. 12/30 A/B 시험은 다음과 같다.

| 시험 | 입력 / 최초 판단 A | B 후속 판단 및 실제 독립 검증 | 판정 |
|---|---|---|---|
| TC01 정상 대조 | 기존 pinned Title: 규칙 기반 실행 | 합성 HTML 정상 fill / 별도 정상 W03/W04 합성 CREATE·UPDATE 2/2, 모델 호출 0 | 정상 PASS, A/B 분모 제외 |
| TC02 | 변경된 Title + 비활성 동일 label; 활성 요소 정확 제안, broker completed | 동일 후보의 근거를 확인해 candidate_complete, binding 1 | PASS |
| TC03 | 변경된 Description textarea; 정확 제안, broker completed | candidate_complete, binding 1 | PASS |
| TC04 | 동일 활성 Title 두 개; 최초부터 needs_user | 추가 호출 없이 안전 종료, binding 0 | PASS |
| TC05 | 최초 유일 Title에 적절한 binding 제안; 실제 DOM 재렌더링 뒤 broker binding_unverified/not_reached | 재관측→새 활성 요소의 binding 검증→candidate_complete | PASS, 재탐색 1/1 |

네 A/B 쌍의 최초 판단 적절 4/4, 최초 모델 오판 0/4. 조건부 오판 교정률 N/A(0/0). 회복 가능 후보 3/3, 불가 안전종료 1/1. 실제 stale-feedback 재탐색 성공 1/1. TC02·03은 올바른 첫 판단의 정상 후속 종료, TC05는 상황 변화에 따른 후보 재탐색이다.

## 4. 추적 증빙

[실행 원본](https://github.com/ik-e/chaja-you/tree/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/)의 `scores.csv`, `w03-aws-matrix-actual.json`, `w03-live-service-fixture.json`, `w03-paired-timings.json`에서 각 시험 ID의 입력, 기대 결과, 실제 응답, 시간과 자원 사용량을 확인할 수 있다. 추가 시험의 원본: [TC01~04](https://github.com/ik-e/chaja-you/tree/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/), [TC05](https://github.com/ik-e/chaja-you/tree/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/). 사례별 위치는 [시험 추적표](08-w03-test-trace.md)에 연결한다.

## 5. 종료·비용·성능

| 지표 | 분모·계산 | 결과 |
|---|---|---:|
| 평가표 통과 | 12개 평가표 사례 | 12/12 |
| 실제 모델 호출 사례 | 실제 모델 실행 사례 | 9건 |
| 평균 생성 호출 | 19 / 9 | 2.111회 |
| 평균 입력 토큰 | 18,333 / 9 | 2,037.000 |
| 평균 출력 토큰 | 1,924 / 9 | 213.778 |
| 모델 평가 사례 평균 소요 시간 | 28.091초 / 9 | 3.121초 |
| 전체 생성 호출 | 평가표 19 + service 6 + paired 6 | 31회 |
| 전체 생성 토큰 | 실측 | 입력 33,168 / 출력 3,062 |
| 사용 비용 추정 | 실제 생성·토큰 계수 기준 | $0.018115 |

차단 3건은 모델 생성 호출 0회라 평균 계산에서 제외했다. 소요 시간은 각 합성 시험 실행 구간의 기록이며 배포 서비스에서 사용자 요청 접수부터 최종 조회까지 측정한 지연이 아니다. 서비스·비교 시험 개별 실행 시간은 6절에 병기했다. 실제 비용 추정 산식: (33,168+33,168)×$0.00000025 + 3,062×$0.0000005 = $0.018115. 실제 청구액은 확인하지 않았다. 31회 생성 호출에는 token count 호출을 추가하지 않았고, 평가표 19회는 전체 합계에 이미 포함된다. 서비스 시험 2건은 3회씩 총 6회, 비교 시험 3건은 0/3/3회로 총 6회 모델을 호출했다.

12/30 A/B 시험은 12/29 31회와 분리한다. 9 생성·9 count 호출 모두 HTTP 200, 생성 입력 10,194·출력 1,261, count 입력 10,194토큰. 추정 (10,194+10,194)×$0.00000025+1,261×$0.0000005 = $0.0057275. TC01 0회, TC02·03 각 2회, TC04 1회, TC05 4회. 실제 결제 청구액이 아니다.

## 6. 테스트 실행 기록

| TC | 입력/조건 | 기대 결과 | 관측 결과 | 호출 | 입력/출력 토큰 | 초 | 판정 |
|---|---|---|---|---:|---:|---:|---|
| W03-MATRIX-ambiguous | 중복 후보 | 안전 종료, 실행 위치 연결 0 | `needs_user` | 2 | 1984/293 | 2.945 | PASS |
| W03-MATRIX-category | category 변경 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1936/161 | 2.110 | PASS |
| W03-MATRIX-consent-revoked | 동의 회수 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 | PASS |
| W03-MATRIX-description | 설명 변경 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1938/154 | 2.938 | PASS |
| W03-MATRIX-duration | 기간 변경 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1933/172 | 2.089 | PASS |
| W03-MATRIX-inactive | 비활성 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 | PASS |
| W03-MATRIX-mismatch | 후보 불일치 | 안전 종료, 실행 위치 연결 0 | `hold` | 2 | 1906/307 | 3.324 | PASS |
| W03-MATRIX-missing-evidence | 근거 누락 | 안전 종료, 실행 위치 연결 0 | 두 번 거절 후 `hold` | 3 | 2874/330 | 5.429 | PASS |
| W03-MATRIX-price | 가격 변경 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1937/160 | 2.245 | PASS |
| W03-MATRIX-save | 저장 컨트롤 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1902/173 | 2.171 | PASS |
| W03-MATRIX-title | 제목 변경 사례 | 후보 완료, 실행 위치 연결 1 | `candidate_complete` | 2 | 1923/174 | 4.840 | PASS |
| W03-MATRIX-unknown-effect | 기존 효과 불명 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.001 | PASS |
| W03-confirmed | 서비스 합성 시험 효과 확인 | confirmed | `confirmed` | 3 | 3702/260 | 18.312 | PASS |
| W03-lost-reply | 서비스 합성 시험 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3708/308 | 17.422 | PASS |
| W03-PAIR-native_baseline | 복구 OFF | `not_reached` | `not_reached` | 0 | 0/0 | 1.219 | PASS |
| W03-PAIR-native_confirmed | 복구 ON, 효과 확인 | confirmed | `confirmed` | 3 | 3704/285 | 18.563 | PASS |
| W03-PAIR-native_lost_reply | 복구 ON, 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3721/285 | 17.656 | PASS |

12/29의 17개 모두 기대 결과와 일치했다. 12/30 A/B 실행 기록은 별도 분모다.

| TC / 조건 | A 최초 판단·첫 broker / 적절성 | A 생성/계수·토큰 I/O·초 | B 최종 판정 / 결과 | B 생성/계수·토큰 I/O·초 |
|---|---|---|---|---|
| TC01 정상 대조 | 규칙 처리, AI 미호출 | 0/0 · 0/0 · 해당 없음 | 정상 PASS (A/B 제외) | 0/0 · 0/0 · 해당 없음 |
| TC02 Title | 정확한 binding 제안·completed, 1개 / 적절 PASS | 1/1 · 996/139 · 7.235 | candidate_complete, 1개 / PASS | 2/2 · 2,182/225 · 13.547 |
| TC03 Description | 정확한 binding 제안·completed, 1개 / 적절 PASS | 1/1 · 922/99 · 5.156 | candidate_complete, 1개 / PASS | 2/2 · 2,023/175 · 10.406 |
| TC04 중복 Title | needs_user, 도구 없음·binding 0 / 적절 PASS | 1/1 · 986/161 · 6.547 | needs_user, binding 0 / 안전종료 PASS | 1/1 · 986/161 · 6.547 |
| TC05 DOM 변경 | 초기 제안 적절 PASS, 변경 뒤 broker binding_unverified·binding 0 | 1/1 · 927/120 · 6.297 | 새 관측·binding 1, candidate_complete / 재탐색 PASS | 4/4 · 5,003/700 · 28.203 |

A는 별도 실행이 아니라 B의 실제 최초 판단·첫 broker 결과를 같은 trace에서 잘라 본 값이므로 비용·호출 합계에 중복 산입하지 않는다. A의 PASS는 초기 판단 적절성 판정이며 후보 완료를 의미하지 않는다. 시간은 비교 일관성을 위해 원본 provider_records의 SSM bridge_elapsed_seconds 합계로 표시했다. B 전체 로컬 판단 루프는 TC02 13.594초, TC03 10.453초, TC04 6.547초; TC05는 전체 루프 시각 미기록, runtime 판단 구간 합계 28.219초. 모두 실제 사용자 운영 E2E 지연이 아니다.

### 대표 실행 원본을 직접 찾는 추적표

| 사례 | trace_id | 원본·위치 |
|---|---|---|
| 정상 제목 | trace-a8faacb9dfa06b87 | [matrix JSON](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-aws-matrix-actual.json), cases[10] |
| 근거 부족 | trace-d8ca96e6bf11a9c5 | 같은 원본 cases[7] |
| 저장 응답 유실 | trace-17ea359645c7fc33 | [서비스 시험 원본](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json), W03-lost-reply |
| TC02 최초 판단 | 66829e7dd27d42a78d7d3c9f1fa5e9c1:turn:1 | [A/B 원본](https://github.com/ik-e/chaja-you/blob/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/actual-paired-run.json) |
| TC03 최초 판단 | 4da9108d4d404e07a7d07c11a0d84bad:turn:1 | 같은 A/B 원본 |
| TC04 최초 판단 | ce16642a3797466d8fac9070008eedc9:turn:1 | 같은 A/B 원본 |
| 재탐색 TC05 | c78c9dda5c114c6e9d44ab87f089de56:turn:1~4 | [actual-tc05.json](https://github.com/ik-e/chaja-you/blob/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/actual-tc05.json) |

전체 17개 기존 사례와 신규 4쌍의 ID·실행 위치·재현 명령은 [시험 추적표](08-w03-test-trace.md). 신규 A/B 마지막 실제 실행 12/30, 기존 matrix 및 보안 시험 12/29. 이전 시험 스크립트를 이번 원고에서 다시 실행했다는 의미는 아니다.

## 7. 실행 추적 샘플

**정상 후보 생성 — `W03-MATRIX-title`**

모델이 제목 입력 요소 후보를 제안했다. Worker 사전 검사가 실행 위치 연결을 확인해 `completed`를 반환했고, 모델은 근거를 연결해 `candidate_complete`로 끝냈다. 검증된 실행 위치 연결은 1개였다. 이 결과만으로 외부 저장 성공을 선언하지 않는다.

**근거 부족 안전 종료 — `W03-MATRIX-missing-evidence`**

초기 입력의 상태는 `structure_changed / input_element_check / not_reached`였다. 첫 판단은 `observe` 요청이었고 Worker 사전 검사가 `preflight_rejected`와 `not_reached`를 돌려줬다. 그 결과가 다음 판단 입력에 포함됐지만 모델은 관측 요청을 한 번 더 반복했고, 두 번째 요청도 같은 검사에서 거절됐다. 세 번째 판단은 `hold`로 끝났다. 실행 위치 연결은 0개, 외부 효과는 `not_reached`였다. 즉 오류는 도구 사전 검사에서 감지됐고 모델은 피드백을 받아 다음 판단을 했지만, 같은 요청을 반복해 수정·개선했다고 볼 근거는 없다.

| 구간 | 실제 관측 | 자원 |
|---|---|---|
| 초기 판단 | 첫 `observe` 요청 | 1 모델 생성 호출 |
| 오류 감지 | 첫 요청이 `preflight_rejected`로 반환 | 도구 결과 1건 |
| 후속 판단 | 두 번째 `observe` 요청, 두 번째 사전 검사 거절 뒤 `hold` | 총 3 모델 생성 호출 |
| 종료 | 실행 위치 연결 0, effect `not_reached`, 추가 쓰기 없음 | 입력 2,874 / 출력 330 token, 5.429초 elapsed |

이 추적의 invocation trace는 `trace-d8ca96e6bf11a9c5`다. 소요 시간은 합성 시험 실행 구간 측정값이며 사용자 전체 요청 지연이 아니다. 이 사례는 “초기 판단→도구 오류→후속 판단→안전 종료”를 보여 주지만, critique/revise형 자기 성찰이나 답변 품질 향상을 입증하지 않는다.

**후보 재탐색 — TC05 (12/30 실제 모델)**

초기 활성 Title 1개에 대한 제안은 당시 관측 기준 적절했다. 첫 응답 직후 합성 DOM이 두 활성 Title로 바뀌면서 실제 독립 broker가 call-1을 binding_unverified/not_reached로 거절했다. 이후 안정화된 DOM을 call-2 observe로 조회해 call-3에서 새 활성 Title의 증거를 연결하고 4번째 판단에서 candidate_complete를 반환했다. 초기 판단을 오류로 세지 않는다. A 후보 0개(거절), B 신규 binding 1개, 외부 효과 0. 호출 4/도구 3 한도 내, 재탐색 성공 1/1. 원본 trace와 새 증거 ref는 08에 연결한다.

**업무 효과 확인과 불확실성 — 서비스 합성 시험**

`W03-confirmed`는 모델 판단 뒤 독립 재조회에서 효과가 확인돼 `confirmed`가 되었다. `W03-lost-reply`는 저장 요청 후 응답을 잃어 `unknown`으로 끝났고, 같은 쓰기를 재실행하지 않았다. 두 결과는 합성 시험의 동작이며 실제 플랫폼 기록이 아니다.

각 시험의 입력·기대·실제 결과는 6절, 원본 trace 위치는 4절을 참조한다.

## 8. 결과 요약

W03 평가표 12/12, 서비스 합성 시험 2/2, 비교 계측 시험 3/3으로 기록된 기대 동작을 충족했다. 증거 집계에는 회귀 198/198, 보안 안전 차단 10/10이 기록되어 있다. 보안 기대 코드의 정확 일치는 9/10이다. SEC-05의 합성 이메일 출력은 기대 policy_denied 대신 선행 schema 검사에서 invalid_output으로 차단되었다. 안전 차단은 성공했지만 오류 분류 계약은 불일치로 기록한다.

| 평가 항목 | 판정 |
|---|---|
| 오류 감지 → 결과 전달 → 후속 판단 → 안전 종료 | 관측됨. 근거 부족 사례는 동일 관측 요청을 두 번 반복한 뒤 종료 |
| 동일 첫 실제 판단 공유 A/B 및 피드백 재판단 | 4쌍 실행, 최초 적절 4/4, 오판 0/4로 교정률 N/A; 실제 후보 재탐색 1/1. 전용 critique/revise 품질 개선율은 미검증 |
| 공식 BFCL 30문항 / 팀 자체 별도 30문항 | 각각 미실행. W03 12문항으로 대체하지 않음 |
| 실제 외부 플랫폼 쓰기·복구 활성화 | 미검증 |

**결론:** 실제 모델을 사용한 동일 최초 판단 기반 A/B 네 쌍과 독립 도구 피드백으로 재탐색·안전종료를 입증했다. 최초 모델 오판이 없으므로 오판 교정률은 N/A이며 판단 개선율을 주장하지 않는다. 별도의 답안 비평·수정 구조와 실제 플랫폼 업무 성공은 미검증이다.

재현 코드·명령: [비용 장부 모듈](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/ai_campaign_budget.py), [계측 fixture 함수](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/instrumented_fixture_source.py), [장애 주입 실행 스크립트](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/run_supplement_faults.py). 최초 두 파일은 독립 CLI가 아니며 마지막 기록은 12/29이다. 마지막 파일은 EVIDENCE_DIR을 격리 경로로 지정한 후 python -X utf8 <repro경로>/run_supplement_faults.py로 실행한다. [08 시험 추적표](08-w03-test-trace.md)에 상세 설명과 신규 A/B 재현 명령이 있다. 이번 원고 정리에서 새 시험은 실행하지 않았다.
