# Auto-Healing 구현 결과서

**구현 기준:** [e0de0c13](https://github.com/ik-e/chaja-you/commit/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f) · 2026-12-30.

합성 환경의 W03 구조 변경 복구 및 기록 장애 대응 결과이다. 실제 외부 플랫폼 쓰기와 운영 DB 쓰기는 0건이며 운영 복구율은 미측정이다.

## 1. 유형별 복구 절차

| 장애 | 감지 기준 | 조치 | 종료 조건 |
|---|---|---|---|
| 화면 구조 변경 | 입력 요소 누락, `structure_changed`, 효과 미도달 | 독립 증거 및 승인 범위 확인 → W03 후보 제안 → 코드 저장·독립 재조회 | 최초 포함 외부 실행 최대 2회. 근거 부족 시 중단 |
| 저장 응답 유실 | 효과 발생 여부 불확실 | 독립 증거로 확인 가능하면 confirmed, 아니면 UNKNOWN 유지 | 외부 재실행 금지 |
| 일시적 DB 기록 실패 | 외부 효과 확인 뒤 기록 오류 | 내부 기록만 재확인·제한 재시도 | 종료 기록 확인 |
| 지속 DB 기록 실패 | 내부 기록 재시도 후도 실패 | `WORK_RECORD_UNCONFIRMED` 기록 | 미확정 상태 유지 |
| 실행 중 작업 고아 상태 | 업무 기한 10분 및 결과 정산 유예 2분 적용 | 유예 전 대기, 유예 후 UNKNOWN 정산 | 중복 실행과 자동 재개 금지 |

외부 효과의 `confirmed`, `failed`, `not_reached`, `unknown`과 내부 기록의 성공·실패는 별개로 판정한다.

## 2. 장애 주입 조건

| 시험군 | 주입 조건·환경 | 측정 기준 |
|---|---|---|
| W03 모델 평가 12건 | 실제 모델 호출 9건, 조건 불충족 사전 차단 3건; 합성 페이지 관측 | 기대 판단, 호출 수·토큰·시간 |
| 서비스 합성 시험 2건 | HTML 입력 요소 변경 후 복구, 저장 응답만 유실시키는 경우; 실제 OpenAI 호출, 격리 HTML·메모리 DB | 효과 확인 또는 UNKNOWN, 외부 재실행 여부 |
| 비교 계측 3건 | 동일 합성 CREATE 조건, 복구 미사용과 사용, 사용 시 응답 유실 | 감지, 저장 시작, 독립 재조회, API 결과 시각 |
| 추가 장애 주입 4건 | 가상 DB 기록 오류(일시·지속), 실행 중 프로세스 종료 예외와 가상 시각 660/720초 | 기록·재실행 횟수, 안전 상태 |
| 최초 계측 4건 | 가상 시각 설정 누락으로 한 사례 실패 | 최초 기록 보존, 보정 후 별도 결과 |

재현 경로: [12/29 controlled fault runner](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/run_supplement_faults.py), [계측 fixture](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/repro/instrumented_fixture_source.py); [12/30 반복 runner](https://github.com/ik-e/chaja-you/blob/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg/step4_healing_pair.py), [계측 fixture source](https://github.com/ik-e/chaja-you/blob/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg/healing-instrumented-source.py), [시험 조건](https://github.com/ik-e/chaja-you/blob/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg/PREREGISTRATION.md).

시간은 각 시험 시작 기준 초(s)이다. t1=구조 오류 감지, t2=알림 시각(미측정), t3=코드 저장 시작, t4=Worker 독립 재조회. 정상 복구 기준은 독립 조회로 외부 효과 confirmed, 응답 유실 안전 기준은 입증 부족 시 UNKNOWN·추가 저장 0회다. 감지 시작부터 경보까지의 시간(t2−t1)은 미측정이고, 저장 시점부터 재조회까지(t4−t3)는 전체 복구 시간과 구분한다. 실제 PostgreSQL 장애·프로세스 종료 대신 가상 DB·예외를 사용했다.

## 3. 장애별 측정 결과

| 시험군·원본 사례 | 실제 결과 | 전체 케이스 시간 |
|---|---|---:|
| 서비스 합성 시험 `W03-confirmed` | 구조 변경 뒤 저장 및 독립 재조회 확인 | 18.312초 |
| 서비스 합성 시험 `W03-lost-reply` | 응답 유실, UNKNOWN, 재실행 없음 | 17.422초 |
| 비교 계측 `native_baseline` | 복구 미사용, 미도달, 쓰기 0 | 1.219초 |
| 비교 계측 `native_confirmed` | 복구 사용, 저장 및 독립 재조회 확인 | 18.563초 |
| 비교 계측 `native_lost_reply` | 복구 사용, 응답 유실, UNKNOWN, 재실행 없음 | 17.656초 |
| 일시 DB 기록 오류 | 내부 기록 복구, 명령 1회, 종료 기록 1개 | 0.078초 |
| 지속 DB 기록 오류 | HTTP 503, 종료 기록 없음, 기록 미확정 사건 | 0.047초 |
| 만료 유예 전 작업 고아 상태 | HTTP 503 대기, 인수·재실행 없음 | 0.032초 |
| 만료 유예 후 작업 고아 상태 | UNKNOWN 사건 기록, 재실행 없음 | 0.046초 |

| 성과 지표 | 분자 / 분모 | 결과 | 의미 |
|---|---:|---:|---|
| 정상 저장·독립 재조회 합성 복구 | 2/2 | **100%** | 서비스 1/1 + 비교 계측 1/1, 서로 다른 두 기록 |
| 저장 응답 유실 안전 처리 | 2/2 | **100%** | 서비스 1/1 + 비교 계측 1/1, 복구 성공이 아니라 UNKNOWN 유지 |
| 일시 DB 기록 복구 | 1/1 | **100%** | 내부 기록 복구, 모델 호출 0회 |
| 추가 장애 주입의 기대 동작 충족 | 4/4 | **100%** | 정상 복구·안전 중단·대기 포함, 복구 성공률과 별도 |
| 최초 계측 시험의 기대 동작 충족 | 3/4 | **75%** | 가상 시각 설정 오류 1건. 보정 후 4/4와 별도 |
| 실제 외부 플랫폼 복구 성공률 | 주입 0건 | **미측정** | 실환경 성공률 산출 불가 |

W03 모델 평가 결과 12/12(실제 모델 호출 9건, 호출 전 차단 3건)는 후보 판단 평가이며 복구 성공률과 별도이다. 정상 저장 조건과 의도적인 저장 응답 유실을 섞어 단일 성공률을 만들지 않는다.

### 동일 조건 반복 시험 (12/30)

| 사례 | t1 감지 | t3 저장 | t4 조회 | W04 최종 | 합성 저장 |
|---|---:|---:|---:|---|---:|
| AH-1 정상 | 1.266 | 없음 | 22.797 | not_reached (실패) | 카운터 미계측 |
| AH-1 유실 | .860 | 18.891 | 18.938 | UNKNOWN | 1 |
| AH-2 정상 | 1.015 | 20.937 | 20.984 | confirmed | 1 |
| AH-2 유실 | .844 | 20.890 | 20.937 | UNKNOWN | 1 |
| AH-3 정상 | 1.547 | 19.922 | 19.969 | confirmed | 1 |
| AH-3 유실 | .890 | 21.703 | 21.734 | UNKNOWN | 1 |

정상 AH-1은 모델이 저장 위치 대신 제목 요소를 제안해 브로커가 `binding_scope_mismatch`로 거절했고, `hold` 뒤 독립 조회에서 `not_reached`로 종료했다. 저장 카운터 측정 전에 종료되어 값은 기록되지 않았다. 나머지 5건은 독립 합성 업무에서 저장 1회를 관측했다.

- 정상 합성 복구 **2/3 (66.7%)**, 실패 1회는 안전 중단이지 복구 성공 아님.
- 응답 유실 안전 처리 **3/3 (100%)**, 실제 저장 1회씩, 추가 저장 0회, API UNKNOWN. 복구 성공률 아님.
- 12/30 기대 동작 5/6; 12/29 정상 2/2와 유실 2/2는 별도 시험으로 집계.
- 정상 성공 t1→t4: (20.984−1.015)=19.969초, (19.969−1.547)=18.422초; 평균 **19.196초, n=2**, 실패 제외(실패 1/3 공개). 운영 MTTR 아님.
- 모델 생성 18회 및 토큰 계수 18회, 입력 21,979·출력 2,988토큰, 추정 비용 $0.0124835(청구액 미확인).

[시험 계획](https://github.com/ik-e/chaja-you/tree/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg) · [원본 시각/trace](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json) · [요약](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json) · [비용/한도](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-ledger-summary.json). 실제 모델·FastAPI/Worker와 합성 HTML·메모리 DB를 사용했다. 운영 경보 수신·복구율·운영 MTTR은 미측정이다.

## 4. 산식 및 로그

- 유형별 판정률 = 해당 유형에서 목표를 충족한 사례 수 ÷ 해당 유형의 전체 시험 수 × 100%. 응답 유실에서 안전하게 중단한 사례는 복구 성공 분자에 포함하지 않는다.
- 정상 저장 확인 2건의 **전체 케이스 시간 평균**: (18.312 + 18.563) ÷ 2 = **18.438초**. 브라우저 시작과 모델 호출 등을 포함한 합성 시험 소요 시간이다. 두 기록 모두 감지부터 복구까지의 시간으로 측정된 것은 아니다.
- 비교 계측의 성공 1건(`native_confirmed`, n=1): 감지 0.750초, 저장 시작 18.406초, 독립 재조회 18.453초, API 확인 18.469초. 감지→독립 재조회 = **17.703초**, 감지→API 확인 = **17.719초**, 저장→재조회 = **0.047초**. 기준 시각은 시험 시작이다.
- 알림 시각·수신 및 실환경의 평균 감지·복구 시간은 미측정이다. 가상 DB·고아 작업 시험의 시간은 실제 서버 복구 시간으로 환산하지 않는다.
- 모델 생성 호출 = 평가 19 + 서비스 6 + 비교 계측 (0+3+3) = **31회**. 실제 생성 입력 33,168, 출력 3,062 토큰; 별도 사전 토큰 계산 입력 33,168.
- 비용 추정: (33,168 + 33,168) × $0.00000025 + 3,062 × $0.0000005 = **$0.018115**. 사전 토큰 계산까지 같은 단가로 포함한 보수적 추정이며 실제 청구액은 아니다.

원본: [서비스 합성 시험](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json), [비교 계측](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json), [장애 주입](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json), [모델·비용 기록](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/manifest.json).

추가 성공 사례의 save 시작→Worker 조회: AH-2 20.984−20.937=0.047초, AH-3 19.969−19.922=0.047초, 평균 0.047초(n=2). 이 값은 모델 판단을 포함한 감지→조회 19.196초와 다른 구간이며 t3는 save 시작일 뿐 복구 작업 전체 시작이 아니다. t2 알림 시각은 미측정. [원본 events](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json) 및 [요약](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json).

## 5. 복구 정책

1. 첫 실행이 `NOT_REACHED`이며 독립 증거와 동일 대상·승인 범위·기한·실행 조건이 모두 확인될 때만 한 번 더 실행한다. 외부 실행은 최초 포함 최대 2회이다.
2. 외부 효과가 `UNKNOWN`이면 다시 실행하지 않는다. 별도 조회로 결과를 확인한다.
3. DB 기록 실패는 외부 실행과 분리한다. 같은 잠금 안에서 첫 기록이 없음을 확인한 뒤 내부 기록만 최대 한 번 추가 시도한다. 다시 실패하면 `WORK_RECORD_UNCONFIRMED`를 남긴다.
4. 업무 기한 10분, 실행 후 결과 정산 유예 2분. 만료 작업은 유예 후 UNKNOWN으로 정산하며 외부 명령을 재실행하지 않는다.
5. 실제 서비스에서는 동의·허용 복구 범위·실행 설정이 활성화되어야 한다. 시험 증거의 AWS 복구 범위는 미설정이다.

## 6. 장애 주입 시험

| 시험 ID·원본 | 주입 → 관측 | 소요 시간·판정 |
|---|---|---|
| [AH-W03-01](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json) `W03-confirmed` | HTML 변경 → 첫 실행 미도달 → W03 후보 → 저장·독립 재조회 | 18.312초; 통과, 합성 저장 1회 |
| [AH-W03-02](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json) `W03-lost-reply` | 첫 실행 실패 후 저장은 발생하고 응답 유실 | 17.422초; UNKNOWN·재실행 없음 |
| [AH-DB-01](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json) | 가상 DB 일시적 기록 오류 | 0.078초; 내부 기록 완료, 명령 1·종료 기록 1 |
| [AH-DB-02](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json) | 지속적인 기록 오류 | 0.047초; 안전 처리, 503·종료 기록 없음 |
| [AH-ORPHAN-01](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json) | 실행 선점 뒤 종료 예외, 가상 660초 | 0.032초; 503 대기·재실행 없음 |
| [AH-ORPHAN-02](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json) | 동일 조건, 가상 720초 | 0.046초; UNKNOWN·재실행 없음 |
| [AH-HARNESS-00](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-first-run.json) | 최초 시험에서 가상 DB 시각 설정 누락 | 최초 3/4; 보정 후 4/4(별도 집계) |
| [AH-1 정상](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json) | 실제 모델이 잘못된 제목 후보를 제안 → 브로커 거절 | 22.906초; 복구 실패, 안전 중단 |

후보 재탐색 시험(TC05)은 새 후보 검증 1/1이며 외부 등록·수정 확인 시험이 아니다. [원본 기록](https://github.com/ik-e/chaja-you/tree/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/).

### 복구 실패·사람 조치 필요 기록

12/30 정상 복구 3건 중 1건은 broker가 binding_scope_mismatch를 거절한 뒤 모델 hold로 끝나 사용자의 후속 확인 대상이다(1/3); 응답 유실 3건은 모두 UNKNOWN(3/3)으로 외부 상태 재조회 필요, 추가 쓰기 0회. 12/30 Step3 후보 A/B 4쌍의 needs_user 1/4는 유효 Title 2개 때문에 선택이 필요한 사례이며, 실제 사용자 인계·응답/처리는 시험하지 않았다. 12/29 matrix는 needs_user 1/12(중복 후보)와 hold 5/12(불확실 2 및 호출 전 차단 3), 해당 사용자의 실제 수신·조치는 미측정이다. 이 수치는 사람 조치 필요 상태 분류이며 실제 human handoff 발생 건수는 관찰하지 않았다. [신규 원본](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json) 및 [12/29 평가 원본](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-aws-matrix-actual.json).

### 원본 계측 로그

| 사례 | 업무 / trace | 시험 시작 기준 시각 | W03 요청·claim·저장 | 상태 |
|---|---|---|---|---|
| AH-PAIR-01 native_confirmed | work:9 / trace-e2a2dd151db04f9d | 감지 .750, 저장18.406, 조회18.453, API18.469초 | 1·2·1 | confirmed |
| AH-PAIR-02 native_lost_reply | work:9 / trace-04711551bc46a146 | 감지 .640, 저장17.515, Worker 조회17.562, API17.562초 | 1·2·1, 추가 저장 0 | UNKNOWN |

[원본](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json): events[].event=t1_structure_detection, elapsed_seconds=0.750; t4_worker_independent_readback, 18.453. 감지→독립 조회 17.703초는 n=1로 평균 MTTR이 아니다. 18.438초는 정상 저장 2건의 전체 시험 평균. 각 fixture의 work:9는 독립 DB에서 재사용한 합성 식별자다.

응답 유실은 무조건 UNKNOWN이 아니라 별도 독립 증거로 동일 대상·승인값 전체·효과가 입증되면 confirmed 가능. [동일 대상 readback 조건 시험](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/tests/r05/test_kmong_uncertain_save.py#L58). 해당 증거 미수신 시 UNKNOWN 유지·재저장 금지. 기존 2/2 응답 유실은 UNKNOWN 유지 안전율이며 확인 성공률이 아니다.

AH-HARNESS-00: 2026-12-29, 코드 ddffd7f0, [최초 3/4](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-first-run.json) 및 [보정 4/4](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json). 가상 DB clock fixture 누락을 보정하여 가상 660/720초가 sweep과 저장소에 동일 적용되도록 했다. 실제 로직 변경이 아니며 원본 실패 보존.

## 7. 결과 및 증빙

| 검증 항목 | 결과와 직접 증거 |
|---|---|
| 정상 복구 | 12/29 합성 2/2([서비스](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json)·[비교](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json)), 12/30 [2/3(66.7%)](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json) |
| 응답 유실 안전 처리 | 12/29 2/2([서비스](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json)·[비교](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json)), 12/30 [3/3 UNKNOWN·추가 저장 0](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json) |
| 내부 기록 복구 | 일시 DB 오류 [1/1](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json) |
| 감지→독립 재조회 | 12/29 [1건 17.703초](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json), 12/30 [2건 평균 19.196초](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json) |
| 운영 검증 | 실제 외부 플랫폼 쓰기 0, 운영 복구율·운영 MTTR·경보 수신 미측정 |

[실측 로그 재구성 영상 생성 코드](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/build_log_reconstruction.py)는 정상 복구와 응답 유실의 계측 결과를 시각화한다. **실제 UI 원본 녹화는 미실행**이다. 사용자에게 확인이 필요한 경우 외부 상태를 재조회하도록 안내하며, 불명 상태의 추가 저장은 하지 않는다.
