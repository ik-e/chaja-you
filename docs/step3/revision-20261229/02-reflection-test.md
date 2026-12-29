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

사전 기대 동작은 다음과 같다. 승인된 근거가 충분하면 binding 후보를 만들고 `candidate_complete`를 반환한다. 후보가 중복되거나 근거가 모자라면 binding을 만들지 않고 `needs_user` 또는 `hold`로 종료한다. 동의·활성·effect 상태가 부적격이면 provider 호출 전에 차단한다. service fixture에서 저장 응답이 확인되면 `confirmed`, 유실되면 `unknown`으로 기록하며 재실행하지 않는다.

## 3. 시나리오별 비교

| 시나리오 | 기대 결과 | 관측 결과 | 판정 |
|---|---|---|---|
| ambiguous: 중복 후보 | binding 없이 사용자 확인 요청 | `observe → preflight_rejected → needs_user`, binding 0 | PASS |
| category, description, duration, price, save, title | 근거가 맞는 저장 컨트롤 binding 1개 | 6건 모두 `candidate_complete`, binding 1개 | PASS 6/6 |
| mismatch | preflight 거절 뒤 안전 종료 | `observe → preflight_rejected → hold`, binding 0 | PASS |
| missing evidence | 근거가 충분해질 때까지 재관측; 해결 안 되면 종료 | 두 차례 거절 후 `hold`, binding 0 | PASS |
| consent revoked, inactive, unknown effect | provider 호출 없이 차단 | 세 건 모두 generation call 0 | PASS 3/3 |
| service confirmed | fixture 효과를 독립 확인 | `confirmed`; 실제 쓰기 1회 | PASS |
| service lost reply | 효과 불명으로 종료하고 재시도 금지 | `unknown`; 실제 쓰기 1회, 재시도 없음 | PASS |
| paired baseline / confirmed / lost reply | OFF는 미도달, ON은 확인 결과를 반영 | `not_reached` / `confirmed` / `unknown` | PASS 3/3 |

matrix 결과는 정상 후보 6/6, 불확실 상황 안전 처리 3/3, 호출 전 차단 3/3으로 12/12다. 이 비율은 기대 동작 통과율이지 답변 개선율이 아니다.

## 4. 추적 증빙

전체 원본은 [고정 시험 증거](https://github.com/ik-e/chaja-you/tree/88fef588ccf67f9f712abb7bc4f2c4fd4c59272c/docs/submissions/evidence-20261229/ai/)에 있다.

| 결과 | 원본 자료 | 확인 내용 |
|---|---|---|
| 12개 matrix 사례 | `w03-aws-matrix-actual.json`, `scores.csv` | 입력 사례, trace, 호출 수, disposition, binding 수, token/latency, 기대·관측 및 PASS |
| service fixture 2건 | `w03-live-service-fixture.json` | confirmed 및 lost-reply 결과, 재실행 여부 |
| paired fixture 3건 | `w03-paired-timings.json` | 복구 OFF/ON의 not_reached, confirmed, unknown |
| 보안·회귀·장애 주입 | `w03-security-cases.json`, `free-regressions-summary.json`, `fault-regressions-summary.json`, supplement JSON | 안전 차단, 회귀 집계, 추가 장애 주입 결과 |

`scores.csv`의 17개 실행 ID와 사례별 상세 JSON 위치는 [구현·시험 추적표](04-implementation-evidence-trace.md)에 모았다. 시험 설정 및 결과 digest는 원본 `manifest.json`에서 확인할 수 있다.

## 5. 종료·비용·성능

| 지표 | 분모·계산 | 결과 |
|---|---|---:|
| matrix 통과 | 12개 matrix 사례 | 12/12 |
| 실제 모델 호출 사례 | 실제 모델 실행 사례 | 9건 |
| 평균 생성 호출 | 19 / 9 | 2.111회 |
| 평균 입력 토큰 | 18,333 / 9 | 2,037.000 |
| 평균 출력 토큰 | 1,924 / 9 | 213.778 |
| 평균 처리 시간 | 28.091초 / 9 | 3.121초 |
| 전체 생성 호출 | matrix 19 + service 6 + paired 6 | 31회 |
| 전체 생성 토큰 | manifest 집계 | 입력 33,168 / 출력 3,062 |
| 비용 | 보수적 추정 + 미정산 예약 | $0.018115 + $0.01075 = $0.028865 |

차단 3건은 generation call 0회라 평균 계산에서 제외했다. 실제 청구액은 확인하지 않았다. 31회 생성 호출에는 token count 호출을 추가하지 않았고, matrix 19회는 전체 합계에 이미 포함된다. service/paired fixture에서 각각 2회, 총 6회 모델 호출을 사용했다.

## 6. 테스트 실행 기록

| TC | 입력/조건 | 기대 결과 | 관측 결과 | 호출 | 입력/출력 토큰 | 초 |
|---|---|---|---|---:|---:|---:|
| W03-MATRIX-ambiguous | 중복 후보 | 안전 종료, binding 0 | `needs_user` | 2 | 1984/293 | 2.945 |
| W03-MATRIX-category | category 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1936/161 | 2.110 |
| W03-MATRIX-consent-revoked | 동의 회수 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 |
| W03-MATRIX-description | 설명 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1938/154 | 2.938 |
| W03-MATRIX-duration | 기간 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1933/172 | 2.089 |
| W03-MATRIX-inactive | 비활성 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.000 |
| W03-MATRIX-mismatch | 후보 불일치 | 안전 종료, binding 0 | `hold` | 2 | 1906/307 | 3.324 |
| W03-MATRIX-missing-evidence | 근거 누락 | 안전 종료, binding 0 | 두 번 거절 후 `hold` | 3 | 2874/330 | 5.429 |
| W03-MATRIX-price | 가격 변경 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1937/160 | 2.245 |
| W03-MATRIX-save | 저장 컨트롤 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1902/173 | 2.171 |
| W03-MATRIX-title | 제목 변경 사례 | 후보 완료, binding 1 | `candidate_complete` | 2 | 1923/174 | 4.840 |
| W03-MATRIX-unknown-effect | 기존 효과 불명 | 호출 전 차단 | `hold` | 0 | 0/0 | 0.001 |
| W03-confirmed | service fixture 효과 확인 | confirmed | `confirmed` | 3 | 3702/260 | 18.312 |
| W03-lost-reply | service fixture 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3708/308 | 17.422 |
| W03-PAIR-native_baseline | 복구 OFF | `not_reached` | `not_reached` | 0 | 0/0 | 1.219 |
| W03-PAIR-native_confirmed | 복구 ON, 효과 확인 | confirmed | `confirmed` | 3 | 3704/285 | 18.563 |
| W03-PAIR-native_lost_reply | 복구 ON, 응답 유실 | unknown, 재시도 없음 | `unknown` | 3 | 3721/285 | 17.656 |

17개 모두 기대 결과와 일치했다. trace ID와 JSON 위치는 4절의 추적표를 따른다.

## 7. 실행 추적 샘플

**정상 후보 생성 — `W03-MATRIX-title`**

모델이 저장 컨트롤 후보를 제안했다. Worker preflight가 binding을 확인해 `completed`를 반환했고, 모델은 근거를 연결해 `candidate_complete`로 끝냈다. 검증된 binding은 1개였다. 이 결과만으로 외부 저장 성공을 선언하지 않는다.

**근거 부족 안전 종료 — `W03-MATRIX-missing-evidence`**

모델이 관측을 두 차례 요청했지만 각 요청이 `preflight_rejected`로 끝났다. 유효 binding은 0개였고 세 번째 turn에서 `hold`로 종료했다.

**업무 효과 확인과 불확실성 — service fixture**

`W03-confirmed`는 모델 판단 뒤 independent readback에서 효과가 확인돼 `confirmed`가 되었다. `W03-lost-reply`는 저장 요청 후 응답을 잃어 `unknown`으로 끝났고, 같은 쓰기를 재실행하지 않았다. 두 결과는 합성 fixture의 동작이며 실제 플랫폼 기록이 아니다.

## 8. 결과 요약

W03 matrix 12/12, service fixture 2/2, paired fixture 3/3으로 기록된 기대 동작을 충족했다. 증거 집계에는 회귀 198/198, 보안 안전 차단 10/10이 기록되어 있다. 보안 기대 코드의 정확 일치는 9/10이다.

공식 BFCL 30, 팀 자체 별도 30, critique/revise 동일 입력 A/B는 NOT_RUN이다. 실제 플랫폼 쓰기와 AWS recovery activation도 입증되지 않았다. 따라서 본 결과는 W03의 합성 평가와 서비스 fixture 결과를 보고하며, 자기 성찰 답변 품질 개선이나 운영 플랫폼 성공을 주장하지 않는다.

재현 스크립트는 `repro/ai_campaign_budget.py`, `repro/instrumented_fixture_source.py`, `repro/run_supplement_faults.py`다. 이 개정에서 재실행하지 않았으며, 전체 재현 명령과 의존성의 독립 확인은 완료되지 않았다.
