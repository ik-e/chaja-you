# W03 시험별 원본 추적 자료 (검증 부속자료)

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
| W03-confirmed | 서비스 합성 시험 `case` | `trace-b33a93e7c53b33e9` |
| W03-lost-reply | 서비스 합성 시험 `case` | `trace-17ea359645c7fc33` |
| W03-PAIR-native_baseline | paired `mode=native_baseline` | provider 호출 없음 |
| W03-PAIR-native_confirmed | `mode=native_confirmed` | `trace-e2a2dd151db04f9d` |
| W03-PAIR-native_lost_reply | `mode=native_lost_reply` | `trace-04711551bc46a146` |

모든 matrix ID는 `w03-aws-matrix-actual.json`과 `scores.csv`에서 교차 확인한다. service/paired ID는 각각 `w03-live-service-fixture.json`, `w03-paired-timings.json`에서 확인한다. 설정·prompt·schema hash 및 집계는 `manifest.json`에 있다.

## 12/30 추가 실제 모델 A/B 원본

| TC | 최초 invocation | 원본 |
|---|---|---|
| TC01 | 모델 호출 없음 | [정상 대조·서비스 fixture](https://github.com/ik-e/chaja-you/tree/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/) |
| TC02 | 66829e7dd27d42a78d7d3c9f1fa5e9c1:turn:1 | [actual-paired-run.json](https://github.com/ik-e/chaja-you/blob/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/actual-paired-run.json) |
| TC03 | 4da9108d4d404e07a7d07c11a0d84bad:turn:1 | 같은 원본 |
| TC04 | ce16642a3797466d8fac9070008eedc9:turn:1 | 같은 원본 |
| TC05 | c78c9dda5c114c6e9d44ab87f089de56:turn:1~4 | [actual-tc05.json](https://github.com/ik-e/chaja-you/blob/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/actual-tc05.json) |

TC05: call-1 최초 적격 관측 el:9a0c1770842fbdc625db8d29 / ev:9a0c1770842fbdc625db8d29 → DOM 변화 후 binding_unverified/not_reached; call-2 observe completed; call-3 새 el:a33ecf66d7287a2291652596 / ev:a33ecf66d7287a2291652596 → binding:a9fd9012054044d3fc0ad865; 제4 판단 candidate_complete. 실제 외부 효과 없음.

고정 사전등록 3a6da419 / add0d1db, 실제 시험일 2026-12-30. 재현은 동일 후보 backend와 승인된 AWS 키·격리 budget 설정 후에만: python -X utf8 step3_paired_harness.py --mode live --confirm-live --out actual-paired-run.json; python -X utf8 step3_extra_paired_harness.py --mode live --confirm-live --out actual-tc05.json. 유료 재현은 별도 승인 필요. 무료 --mode dry는 하니스 검증이다. 원본 manifest와 ledger는 각 결과 경로에 있다.
