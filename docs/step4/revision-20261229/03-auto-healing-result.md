# Auto-Healing 구현 결과서

> Step 4 검토용 개정본. 수치는 고정 증거 revision `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11`의 기존 JSON/CSV/manifest를 재정리했다. 시험 source commit은 `ddffd7f0be379a2f7935f0e2a38746e406645160`; 개발 배포 기준 source commit `acdf410cc1db2abccd405c3567b98e41eeef00bd`와 같다고 취급하지 않는다. 실제 플랫폼 쓰기 및 운영 DB 쓰기는 각각 0건이다.

## 1. 유형별 복구 절차

| 장애 | 감지 기준 | 조치 | 시도 상한·끝/폴백 |
|---|---|---|---|
| 첫 입력 요소 누락/화면 구조 변경 | `structure_changed`, `input_element_check`, effect `not_reached` | trusted independent no-effect proof와 동일 target/current access 확인 후 W03가 scoped save 후보를 제안; native code가 두 번째 실행 후 independent readback | 최초 포함 외부 실행 최대 2회(추가 1회). proof 불완전/불일치면 중단 |
| native 저장 후 reply 유실 | write가 도달했을 수 있으나 reply/readback 불확실 | effect UNKNOWN, 결과 기록/incident, W04 재조회로 결과 상태 확인 | UNKNOWN에서 외부 replay 0회; 별도 재조정 |
| 외부 효과 확정 뒤 일시 DB 기록 실패 | injected commit failure 후 effect already confirmed | DB 기록 경로만 제한 재시도해 같은 work의 END 확정 | fixture에서 1회 시나리오 1/1, 외부 command 1회; business operation 재실행 0 |
| 지속 DB 기록 실패 | retry 뒤 기록 미확정 | `WORK_RECORD_UNCONFIRMED` incident 및 503/pending; durable END 미기록 | 외부 command replay 없음; 운영 DB 복구/알림 전달은 이 시험으로 미확인 |
| claim 뒤 worker 고아, settle grace 전 | 10분 deadline + 2분 settle grace 미도달 (virtual 660s) | ownership takeover 하지 않고 pending/503 유지 | 재개·재제출 없음; grace 이후 reconcile 대기 |
| claim 뒤 worker 고아, settle grace 경과 | virtual 720s 도달 | S04 sweep이 UNKNOWN으로 닫고 `EXTERNAL_EFFECT_UNKNOWN` incident 생성 | 자동 재개·재제출 없음; 사람/별도 재조정 경로 |

`confirmed`, `failed`, `not_reached`, `unknown`은 서로 다른 effect 결과다. 이 고정 비교에서 `not_reached`는 recovery OFF; `confirmed`는 정상 synthetic write 뒤 독립 확인; `unknown`은 native 저장 응답 유실 뒤 replay 없는 상태다. 주어진 이 측정군에는 최종 외부 effect `failed` 결과 사례가 없다. 기록 실패는 `WORK_RECORD_UNCONFIRMED`라는 내부 기록 상태로 external-effect UNKNOWN과 별도로 다룬다.

## 2. 장애 주입 조건

- W03 matrix: 12개 고정 합성 문항, 각 1회. 6개 정상 후보, 3개 불확실, 3개 호출 제한. 실제 provider 호출 9건, 사전 차단 3건. 최대 output/input limits, scope/consent synthetic fixtures, isolated Docker runtime.
- Service fixtures: 실제 OpenAI Responses API + W03 backend/Playwright Worker + synthetic HTML and in-memory test DB. `W03-confirmed`와 `W03-lost-reply`; external platform access 차단. 저장 reply만 native RPC에서 유실되도록 주입.
- Paired fixtures: 동일 CREATE input/consent/HTML 조건에서 recovery OFF, recovery ON confirmed, recovery ON native reply loss. `w03-paired-timings.json`의 별도 instrumented repetitions이며 다른 분모와 합산하지 않는다.
- Supplemental controlled faults 4 cases: synthetic DB commit failure(일시/지속), claim 뒤 `ProcessDied` exception, fake clock(660/720초). OS process kill, 실제 PostgreSQL/AWS outage는 아니며 운영 DB write와 외부 write 0.
- First instrumentation record `w03-supplement-first-run.json`: fixture DB clock 누락 때문에 orphan-after-grace expected result가 실패한 최초 run 3/4. source-derived fixture clock correction 뒤 `w03-supplement-fault-injection.json`에서 4/4. 최초 실패 기록을 지우거나 새로운 결과처럼 바꾸지 않았다.
- 시간은 fixture start 기준 monotonic elapsed. DB/orphan fault의 수십 ms 수치는 synthetic harness execution time이며 virtual deadline/grace의 실제 경과 시간이나 production MTTR가 아니다.

## 3. 장애별 측정 결과

| 시험군/장애 | 분모 | 결과·실행 | 소요 시간 | 의미 |
|---|---:|---|---:|---|
| W03 model matrix | 12 | 12/12 expected; actual provider 9, zero-call guard 3 | cases 0.00–5.43s | team-defined W03 matrix, not BFCL |
| Service: structure change → native save | 2 occurrences | confirmed, 1 synthetic write each | 18.312 / 18.563s | two test records/repetitions; not real platform writes |
| Service: save reply loss | 2 occurrences | unknown, no replay, 1 synthetic write each | 17.422 / 17.656s | safe uncertain close, not successful recovery |
| Paired recovery OFF | 1 | not_reached, attempts 1, writes 0, model calls 0 | 1.219s | baseline composition disables recovery |
| Paired recovery ON confirmed | 1 | confirmed, attempts 2, writes 1, model calls 3 | 18.563s | synthetic recovery path |
| Paired recovery ON reply loss | 1 | unknown, attempts 2, writes 1, model calls 3 | 17.656s | external replay 0 |
| transient DB record fault | 1 | expected pass 1/1, API 200/confirmed, command 1, END 1 | 0.078s | internal record retry only |
| persistent DB record fault | 1 | expected pass 1/1, API 503, END 0, internal incident | 0.047s | record unresolved; no business replay |
| orphan before settle grace | 1 | expected pass 1/1, API 503 pending, no takeover | 0.032s | fake clock 660s |
| orphan after settle grace | 1 | expected pass 1/1, API 200 UNKNOWN + incident | 0.046s | fake clock 720s; replay 0 |
| Initial instrumentation attempt | 4 | 3/4; after-grace harness case failed | original record retained | corrected harness's later 4/4 is separate |
| Corrected supplemental controlled fault set | 4 | 4/4 expected behavior | as above | not pooled as model/service trial count |

가이드가 요구하는 복구 성공률을 한 분모로 만들지 않는다. 구조 변경 2건과 일시 기록 fault 1건은 시험 판정상 정상 recovery/record completion; reply loss와 persistent DB/orphan outcomes는 안전 중단·UNKNOWN·pending이지 복구 성공이 아니다. Supplemental 4/4는 네 주입 기대 결과 합격률이다.

## 4. 산식 및 로그

- W03 generation calls = matrix 19 + service fixture 6 + paired instrumented 6 = **31 actual successful generations**. Matrix case count 12는 생성 횟수 31과 다르다.
- Matrix: 12/12 expected; actual model invoked in 9, call preblocked in 3. Security: safe deny 10/10; exact expected reason/status classification 9/10.
- Service fixture: 2 cases × 3 actual generations = 6. Paired: recovery OFF 0 + recovery ON confirmed 3 + recovery ON lost reply 3 = 6 generations. 따라서 31회 total은 matrix 19 + service 6 + paired 6으로 유지된다. OFF case에는 model call이 없고 두 ON case가 각각 3회다. 각 figure는 고정 JSON provider records와 manifest로 확인한다.
- All 31 generated input/output usage: input 33,168, output 3,062 tokens. Preflight count calls 31, input 33,168 tokens; count usage는 실제 generation input과 별도 집계다.
- Conservative estimate formula: `(33,168 + 33,168) × $0.00000025 + 3,062 × $0.0000005 = $0.018115`. 이는 count preflight를 같은 단가로 보수 포함한 추정치이며 invoice 확인 금액이 아니다. Evidence에는 신규 reservation `$0.01075`, combined new reserved+estimate `$0.028865` 및 cap `$1.00`가 기재된다.
- Paired `native_confirmed`: t1 detect 0.750s; t3 save start 18.406s; t4 Worker readback 18.453s; API confirmed 18.469s. Save→readback = `18.453 - 18.406 = 0.047s`.
- Paired `native_lost_reply`: t1 0.640s; t3 17.515s; t4 17.562s; API UNKNOWN 17.562s. End-to-end fixture 17.656s.
- t2 alert timestamp/receipt is not measured; detection-to-alert and alert-to-recovery latency are not calculated. Overall times include browser startup, provider bridge and test fixture overhead, not user-perceived production latency.

Source logs: `w03-aws-matrix-actual.json`, `w03-live-service-fixture.json`, `w03-paired-timings.json`, `w03-supplement-fault-injection.json`, `w03-supplement-first-run.json`, `w03-security-cases.json`, `manifest.json`, `scores.csv`.

## 5. 복구 정책

1. Retry only if the first result is `NOT_REACHED`, `retry_candidate` applies, the independent no-effect proof passes, target/scope/access is still available, the work deadline has not elapsed, and a durable second claim is admitted.
2. External execution cap is **two attempts total**: initial + at most one additional attempt. A model suggestion or a reason string alone never creates proof.
3. If the external effect is `UNKNOWN`, do not replay. Check/reconcile status separately; do not count an unknown closure as success.
4. Internal effect-record handling first reconciles under the same locks. If that read proves the first commit absent and returns `ServiceUnavailable`, code makes at most one additional DB transaction attempt; it does not repeat the external command. A second failure creates `WORK_RECORD_UNCONFIRMED` and retains an unresolved result; effect uncertainty uses `EXTERNAL_EFFECT_UNKNOWN`.
5. Work deadline is 10 minutes; claim settle grace is 2 minutes. The sweeper closes expired orphaned claims as UNKNOWN only after effect calls have time to settle. It never resumes/replays the command.
6. Consent/scope/recovery runtime settings must be active for live use. The fixed evidence states AWS recovery scopes were not configured; do not infer production recovery activation.

## 6. 장애 주입 시험

| ID / source case | 주입 → 관측 | 판정 |
|---|---|---|
| AH-W03-01 `W03-confirmed` | changed HTML removes old input; first attempt proves `not_reached`; W03 candidate; native save; independent readback | PASS; 2 attempts, 1 synthetic write, confirmed |
| AH-W03-02 `W03-lost-reply` | same first failure; native save occurs; native RPC reply lost | PASS; UNKNOWN; same request GET returns stored state; no second write |
| AH-DB-01 `transient_db_record` | after synthetic effect confirm, injected one/two virtual DB commit failure | PASS; internal record completes; one command/one END |
| AH-DB-02 `persistent_db_record` | record commit keeps failing after synthetic effect | PASS as safe handling; 503, END 0, `WORK_RECORD_UNCONFIRMED` incident |
| AH-ORPHAN-01 `orphaned_process_before_grace` | claim then synthetic ProcessDied; fake time 660s | PASS as safe pending; no takeover, 503 |
| AH-ORPHAN-02 `orphaned_process_after_grace` | same, fake time 720s | PASS; terminal UNKNOWN/incident, replay 0 |
| AH-HARNESS-00 `w03-supplement-first-run` | first instrumentation setup omitted fixture DB clock | FAIL 1/4 for expected after-grace closure; preserved as evidence and not hidden by corrected run |

These are isolated fixture runs. No AWS/production recovery scope, real platform session, real account data, actual external CRUD, production DB outage, OS process kill or external alert reception was exercised.

## 7. 결과 및 증빙

- W03 matrix: 12/12 pass (9 provider-called, 3 preblocked), 31 actual successful provider generations across matrix/service/paired groups. These denominators answer different questions.
- Service integration: 2/2 test scenarios pass, with one synthetic confirmed effect and one UNKNOWN/no-replay case. Paired baseline/recovery comparison: `not_reached` vs `confirmed` vs `unknown` under the same fixture. Recovery OFF/ON is not a production availability comparison.
- Fault injection: initial instrumentation 3/4 with recorded harness failure; corrected controlled fault set 4/4. Four latest cases span synthetic DB record failure and orphan ownership expiry; structure change and lost reply are separate service/paired evidence.
- Security test results are safe block 10/10 and expected exact reason/status 9/10; do not merge these counts with recovery pass counts.
- Regression recorded 177/177 + 21/21 = 198/198; no test suite was run for this documentation task.
- Evidence manifest says real external writes 0, production DB writes 0, AWS recovery scopes not configured, invoice not verified. This is a synthetic development test result, not a live-platform recovery or billing statement.

Evidence: [fixed evidence tree at test commit `140464f`](https://github.com/ik-e/chaja-you/tree/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229), particularly the AI [manifest](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/manifest.json), [guide coverage](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/GUIDE-COVERAGE.md), [paired timings](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json), and [supplemental faults](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-supplement-fault-injection.json).
