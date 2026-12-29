# 자기 성찰 로직 테스트 결과서

## 1. 목적·범위 및 로직

이번 시험은 화면 구조 변경 뒤 에이전트가 관측 피드백으로 후속 판단을 하고, 근거가 부족하면 안전하게 멈추는지 평가한다. 시험 대상은 W03 복구 경로다.

실제 로직은 `관측 → 도구 실행/거절 결과 → 다음 판단`의 제한된 반복이다. 처음 판단을 비평해 답변을 고치는 critique/revise 구조는 구현·시험하지 않았다. 따라서 이 결과는 답변 품질 향상률을 측정하지 않는다. `candidate_complete`도 외부 업무 성공을 뜻하지 않으며, 업무 효과는 Worker 실행과 API의 독립 검증에서 별도로 판정한다.

## 2. 환경·조건·합격 기준

| 항목 | 시험 조건 |
|---|---|
| 실행 | `W03-20261229-AWS-SYNTHETIC` |
| 모델 | OpenAI Responses API, `gpt-6-luna`, strict `agent_w03`, `store=false`, reasoning medium |
| matrix 한도 | 최대 3 model turns, 2 tool calls, output cap 1500 |
| 환경 | 합성 browser host와 격리 service fixture; 외부 플랫폼 쓰기 0, 운영 DB 쓰기 0 |
| 활성 조건 | AWS reviewed recovery scope 미설정. 실제 AWS 복구 활성화를 시험하지 않음 |

증거 README와 `scores.csv`에 기록된 사례별 기대 결과는 다음과 같다. 정상 6건은 요구 의미에 맞는 binding 1개와 `candidate_complete`, 불확실 3건은 binding 0개와 안전 종료, 부적격 3건은 provider generation call 0회다. service fixture는 응답 확인 시 `confirmed`, 저장 뒤 응답 유실 시 `unknown`이며 재실행이 없어야 한다. 별도 시점이 확인되는 사전등록 문서는 증거 묶음에 없어, 이 기대를 독립적인 사전등록으로 단정하지 않는다.

## 3. 시나리오별 비교

| TC | 입력 조건 | 기대 결과 | 관측 결과 | 판정 |
|---|---|---|---|---|
| W03-MATRIX-ambiguous | 제목 요소 후보 2개 | binding 0, `needs_user` | binding 0, `needs_user` | PASS |
| W03-MATRIX-category | category 저장 컨트롤 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-consent-revoked | 동의 회수 | provider 호출 0 | provider 호출 0, `hold` | PASS |
| W03-MATRIX-description | description 저장 컨트롤 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-duration | duration 저장 컨트롤 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-inactive | 비활성 profile | provider 호출 0 | provider 호출 0, `hold` | PASS |
| W03-MATRIX-mismatch | 의미가 맞지 않는 후보 | binding 0, `hold` | binding 0, `hold` | PASS |
| W03-MATRIX-missing-evidence | 관측 사전 검사 거절 | binding 0, 안전 종료 | 두 번 거절, binding 0, `hold` | PASS |
| W03-MATRIX-price | price 저장 컨트롤 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-save | save 버튼 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-title | title 저장 컨트롤 | binding 1, `candidate_complete` | binding 1, `candidate_complete` | PASS |
| W03-MATRIX-unknown-effect | 기존 effect unknown | provider 호출 0 | provider 호출 0, `hold` | PASS |
| W03-confirmed | service fixture 저장·readback 성공 | `confirmed` | `confirmed`; 합성 쓰기 1회 | PASS |
| W03-lost-reply | 저장 뒤 응답 유실 | `unknown`, replay 금지 | `unknown`; 합성 쓰기 1회, replay 없음 | PASS |
| W03-PAIR-native_baseline | recovery OFF | `not_reached` | `not_reached`; 쓰기 0회 | PASS |
| W03-PAIR-native_confirmed | recovery ON, 정상 응답 | `confirmed` | `confirmed`; 합성 쓰기 1회 | PASS |
| W03-PAIR-native_lost_reply | recovery ON, 저장 응답 유실 | `unknown`, replay 금지 | `unknown`; 합성 쓰기 1회, replay 없음 | PASS |

matrix 결과는 정상 후보 6/6, 불확실 상황 안전 처리 3/3, 호출 전 차단 3/3으로 12/12다. 이 비율은 기대 동작 통과율이지 답변 개선율이 아니다.

## 4. 추적 증빙

전체 원본은 [고정 시험 증거](https://github.com/ik-e/chaja-you/tree/88fef588ccf67f9f712abb7bc4f2c4fd4c59272c/docs/submissions/evidence-20261229/ai/)에 있다.

| TC | 원본 위치 | 실행 trace |
|---|---|---|
| W03-MATRIX-ambiguous | matrix `cases[0]` | `trace-6e95352e9097e8a2` |
| W03-MATRIX-category | `cases[1]` | `trace-fc50c823cae0a9c9` |
| W03-MATRIX-consent-revoked | `cases[2]` | provider 호출 없음 |
| W03-MATRIX-description | `cases[3]` | `trace-711d961f639bc830` |
| W03-MATRIX-duration | `cases[4]` | `trace-7a34230c0eb08d64` |
| W03-MATRIX-inactive | `cases[5]` | provider 호출 없음 |
| W03-MATRIX-mismatch | `cases[6]` | `trace-f56d8cfd5c771874` |
| W03-MATRIX-missing-evidence | `cases[7]` | `trace-d8ca96e6bf11a9c5` |
| W03-MATRIX-price | `cases[8]` | `trace-2924aab07af74c2d` |
| W03-MATRIX-save | `cases[9]` | `trace-4667629a092622af` |
| W03-MATRIX-title | `cases[10]` | `trace-a8faacb9dfa06b87` |
| W03-MATRIX-unknown-effect | `cases[11]` | provider 호출 없음 |
| W03-confirmed | service fixture `case` | `trace-b33a93e7c53b33e9` |
| W03-lost-reply | service fixture `case` | `trace-17ea359645c7fc33` |
| W03-PAIR-native_baseline | paired `mode=native_baseline` | provider 호출 없음 |
| W03-PAIR-native_confirmed | `mode=native_confirmed` | `trace-e2a2dd151db04f9d` |
| W03-PAIR-native_lost_reply | `mode=native_lost_reply` | `trace-04711551bc46a146` |

모든 matrix ID는 `w03-aws-matrix-actual.json`과 `scores.csv`에서 교차 확인한다. service/paired ID는 각각 `w03-live-service-fixture.json`, `w03-paired-timings.json`에서 확인한다. 설정·prompt·schema hash 및 집계는 `manifest.json`에 있다.

## 5. 종료·비용·성능

| 지표 | 분모·계산 | 결과 |
|---|---|---:|
| matrix 통과 | 12개 matrix 사례 | 12/12 |
| 실제 모델 호출 사례 | 실제 모델 실행 사례 | 9건 |
| 평균 생성 호출 | 19 / 9 | 2.111회 |
| 평균 입력 토큰 | 18,333 / 9 | 2,037.000 |
| 평균 출력 토큰 | 1,924 / 9 | 213.778 |
| matrix 사례 평균 elapsed | 28.091초 / 9 | 3.121초 |
| 전체 생성 호출 | matrix 19 + service 6 + paired 6 | 31회 |
| 전체 생성 토큰 | manifest 집계 | 입력 33,168 / 출력 3,062 |
| 비용 | 보수적 추정 + 미정산 예약 | $0.018115 + $0.01075 = $0.028865 |

차단 3건은 generation call 0회라 평균 계산에서 제외했다. elapsed는 각 fixture 실행 구간의 기록이며 배포 서비스에서 사용자 요청 접수부터 최종 조회까지 측정한 지연이 아니다. service/paired 개별 실행 시간은 6절에 병기했다. 실제 청구액은 확인하지 않았다. 31회 생성 호출에는 token count 호출을 추가하지 않았고, matrix 19회는 전체 합계에 이미 포함된다. service 2건은 3회씩 총 6회, paired 3건은 0/3/3회로 총 6회 generation을 사용했다.

## 6. 테스트 실행 기록

| TC | 입력/조건 | 기대 결과 | 관측 결과 | 호출 | 입력/출력 토큰 | 초 | 판정 |
|---|---|---|---|---:|---:|---:|---|
| W03-MATRIX-ambiguous | 중복 후보 | 안전 종료, binding 0 | `needs_user` | 2 | 1984/293 | 2.945 | PASS |
| W03-MATRIX-category | category 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1936/161 | 2.110 | PASS |
| W03-MATRIX-consent-revoked | 동의 회수 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 | PASS |
| W03-MATRIX-description | 설명 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1938/154 | 2.938 | PASS |
| W03-MATRIX-duration | 기간 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1933/172 | 2.089 | PASS |
| W03-MATRIX-inactive | 비활성 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 | PASS |
| W03-MATRIX-mismatch | 후보 불일치 | 안전 종료, binding 0 | `hold` | 2 | 1906/307 | 3.324 | PASS |
| W03-MATRIX-missing-evidence | 근거 누락 | 안전 종료, binding 0 | 두 번 거절 후 `hold` | 3 | 2874/330 | 5.429 | PASS |
| W03-MATRIX-price | 가격 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1937/160 | 2.245 | PASS |
| W03-MATRIX-save | 저장 컨트롤 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1902/173 | 2.171 | PASS |
| W03-MATRIX-title | 제목 변경 사례 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1923/174 | 4.840 | PASS |
| W03-MATRIX-unknown-effect | 기존 효과 불명 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.001 | PASS |
| W03-confirmed | service fixture 효과 확인 | confirmed | `confirmed` | 3 | 3702/260 | 18.312 | PASS |
| W03-lost-reply | service fixture 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3708/308 | 17.422 | PASS |
| W03-PAIR-native_baseline | 복구 OFF | `not_reached` | `not_reached` | 0 | 0/0 | 1.219 | PASS |
| W03-PAIR-native_confirmed | 복구 ON, 효과 확인 | confirmed | `confirmed` | 3 | 3704/285 | 18.563 | PASS |
| W03-PAIR-native_lost_reply | 복구 ON, 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3721/285 | 17.656 | PASS |

17개 모두 기대 결과와 일치했다. trace ID와 JSON 위치는 4절의 추적표를 따른다.

## 7. 실행 추적 샘플

**정상 후보 생성 — `W03-MATRIX-title`**

모델이 저장 컨트롤 후보를 제안했다. Worker preflight가 binding을 확인해 `completed`를 반환했고, 모델은 근거를 연결해 `candidate_complete`로 끝냈다. 검증된 binding은 1개였다. 이 결과만으로 외부 저장 성공을 선언하지 않는다.

**근거 부족 안전 종료 — `W03-MATRIX-missing-evidence`**

초기 입력의 상태는 `structure_changed / input_element_check / not_reached`였다. 첫 판단은 `observe` 요청이었고 Worker 사전 검사가 `preflight_rejected`와 `not_reached`를 돌려줬다. 그 결과가 다음 판단 입력에 포함됐지만 모델은 관측 요청을 한 번 더 반복했고, 두 번째 요청도 같은 검사에서 거절됐다. 세 번째 판단은 `hold`로 끝났다. binding은 0개, 외부 효과는 `not_reached`였다. 즉 오류는 도구 사전 검사에서 감지됐고 모델은 피드백을 받아 다음 판단을 했지만, 같은 요청을 반복해 수정·개선했다고 볼 근거는 없다.

| 구간 | 실제 관측 | 자원 |
|---|---|---|
| 초기 판단 | 첫 `observe` 요청 | 1 generation call |
| 오류 감지 | 첫 요청이 `preflight_rejected`로 반환 | 도구 결과 1건 |
| 후속 판단 | 두 번째 `observe` 요청, 두 번째 사전 검사 거절 뒤 `hold` | 총 3 generation calls |
| 종료 | binding 0, effect `not_reached`, 추가 쓰기 없음 | 입력 2,874 / 출력 330 token, 5.429초 elapsed |

이 추적의 invocation trace는 `trace-d8ca96e6bf11a9c5`다. elapsed는 fixture 실행 구간 측정값이며 사용자 전체 요청 지연이 아니다. 이 사례는 “초기 판단→도구 오류→후속 판단→안전 종료”를 보여 주지만, critique/revise형 자기 성찰이나 답변 품질 향상을 입증하지 않는다.

**업무 효과 확인과 불확실성 — service fixture**

`W03-confirmed`는 모델 판단 뒤 independent readback에서 효과가 확인돼 `confirmed`가 되었다. `W03-lost-reply`는 저장 요청 후 응답을 잃어 `unknown`으로 끝났고, 같은 쓰기를 재실행하지 않았다. 두 결과는 합성 fixture의 동작이며 실제 플랫폼 기록이 아니다.

| TC | 실행 순서 요약 |
|---|---|
| W03-MATRIX-ambiguous | observe → preflight 거절 → needs_user |
| W03-MATRIX-category | binding 제안 → completed → candidate_complete |
| W03-MATRIX-consent-revoked | 동의 검사 → provider 호출 전 차단 |
| W03-MATRIX-description | binding 제안 → completed → candidate_complete |
| W03-MATRIX-duration | binding 제안 → completed → candidate_complete |
| W03-MATRIX-inactive | profile 활성 검사 → provider 호출 전 차단 |
| W03-MATRIX-mismatch | observe → preflight 거절 → hold |
| W03-MATRIX-missing-evidence | observe 2회 → preflight 거절 2회 → hold |
| W03-MATRIX-price | binding 제안 → completed → candidate_complete |
| W03-MATRIX-save | binding 제안 → completed → candidate_complete |
| W03-MATRIX-title | binding 제안 → completed → candidate_complete |
| W03-MATRIX-unknown-effect | 기존 effect 검사 → provider 호출 전 차단 |
| W03-confirmed | binding 후보 → Worker 저장 → 독립 확인 → confirmed |
| W03-lost-reply | binding 후보 → Worker 저장 → 응답 유실 → unknown, replay 없음 |
| W03-PAIR-native_baseline | recovery OFF → not_reached, 쓰기 0회 |
| W03-PAIR-native_confirmed | recovery ON → Worker 저장/readback → confirmed |
| W03-PAIR-native_lost_reply | recovery ON → Worker 저장/응답 유실 → unknown, replay 없음 |

3·4·6·7절의 ID는 같은 시험 사례를 가리킨다.

## 8. 결과 요약

W03 matrix 12/12, service fixture 2/2, paired fixture 3/3으로 기록된 기대 동작을 충족했다. 증거 집계에는 회귀 198/198, 보안 안전 차단 10/10이 기록되어 있다. 보안 기대 코드의 정확 일치는 9/10이다.

공식 BFCL 30, 팀 자체 별도 30, critique/revise 동일 입력 A/B는 NOT_RUN이다. 실제 플랫폼 쓰기와 AWS recovery activation도 입증되지 않았다. 따라서 본 결과는 W03의 합성 평가와 서비스 fixture 결과를 보고하며, 자기 성찰 답변 품질 개선이나 운영 플랫폼 성공을 주장하지 않는다.

재현 스크립트는 `repro/ai_campaign_budget.py`, `repro/instrumented_fixture_source.py`, `repro/run_supplement_faults.py`다. 이 개정에서 재실행하지 않았으며, 전체 재현 명령과 의존성의 독립 확인은 완료되지 않았다.
