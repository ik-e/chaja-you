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


## 12/29 원본 재현 파일과 실행 여부

| 고정 파일 | 실행 방법·역할 | 마지막 관측 |
|---|---|---|
| [repro/ai_campaign_budget.py](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/ai_campaign_budget.py) | provider runner가 import하는 비용 장부 모듈; 단독 CLI 명령 없음 | 12/29 실제 공급자 캠페인 사용 |
| [repro/instrumented_fixture_source.py](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/instrumented_fixture_source.py) | observed_fixture(tmp_path, monkeypatch, mode, provider_override=...) 함수 정의; 단독 CLI 없음. 격리 driver에서 호출 | 12/29 복구 OFF/ON 및 수신 유실 계측 |
| [repro/run_supplement_faults.py](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/run_supplement_faults.py) | 코드 ddffd7f0의 backend 환경·시험 의존성에서 EVIDENCE_DIR을 새 격리 출력 폴더로 지정하고 python -X utf8 <repro경로>/run_supplement_faults.py. 실제 모델/외부 쓰기 없이 4개 controlled fault 측정 | 12/29 최초 3/4·보정 후 4/4 |

[증거 README](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/README.md) 및 원본 파일의 함수/환경 변수 사용법 기준이다. 앞의 두 파일은 모듈/함수이며 이를 단독 실행 명령으로 꾸미지 않는다. 원본 driver 전체 실행 명령이 고정 evidence에 없는 경우 재현 가능성을 확정하지 않는다. 이번 문서 정리에서는 세 파일을 재실행하지 않았다.
