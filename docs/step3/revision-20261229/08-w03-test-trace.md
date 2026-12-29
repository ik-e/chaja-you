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
