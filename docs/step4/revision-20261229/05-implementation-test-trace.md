# Step 4 구현·시험 추적표

## Revision / environment pins

| 적용 | 고정 값 | 의미 |
|---|---|---|
| 문서 기반 | Step 3 review `0762e4b0843b0e2b4c758082d9ecb8c088edbe81` | Step 4 별도 worktree 시작점 |
| 개발 배포 source basis | `acdf410cc1db2abccd405c3567b98e41eeef00bd` | source path/contract review basis; document does not assert a live deployment rollout |
| W03 evidence revision | `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11` | fixed evidence JSON/CSV/manifest files |
| W03 test code | `ddffd7f0be379a2f7935f0e2a38746e406645160` | manifest's source/test revision; distinct from `acdf410` |
| model run | `gpt-6-luna`, OpenAI Responses API; `agent_w03`, strict, `store=false`, reasoning `medium` | this fixed evidence only |
| deployed API image in evidence | `sha256:d7ca82cb7663669cb8cd4f35347d900f415ba984396366da7c166fc20fd43bfc` | test manifest image; not a claim that every production component used it |
| execution environments | isolated Docker model/fixture campaign; synthetic host/HTML; live FastAPI + Playwright Worker + in-memory test DB; limited AWS SSM bridge for actual model requests | test evidence description; real external CRUD and production DB writes are 0 |

## 12/30 최종 후보 및 추가 시험

[e0de0c13 CI](https://github.com/ik-e/chaja-you/actions/runs/52655433083) 성공, 12/30 actual A/B 기록 b33e936c/f85083e, 공급자 이미지 e89bab84의 W03 runtime/adapter/host 등 4개 파일 LF SHA 동등성 확인. 12/29 ddffd7f0의 31회와 12/30 9회를 분리. TC05는 독립 stale binding 거절 후 실제 model+synthetic browser 재관측 및 새 후보, 최종 candidate_complete. 실제 external effect 복구 성공/운영 alert 발생으로 집계하지 않음. [TC05 원본](https://github.com/ik-e/chaja-you/tree/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/).

## Implementation and existing test evidence

The source basis is browsable at [`acdf410` backend application tree](https://github.com/ik-e/chaja-you/tree/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/backend/app). The evidence manifest pins test code `ddffd7f`; test files are browsable at [`ddffd7f` backend tests tree](https://github.com/ik-e/chaja-you/tree/ddffd7f0be379a2f7935f0e2a38746e406645160/product/lesson-registration-next/backend/tests).

| 설계/통제 | Code at `acdf410` | Existing evidence / case | 확인 결과 및 경계 |
|---|---|---|---|
| W03 schema & single agent loop | `backend/app/ai/work_recovery.py`: `TURN_SCHEMA`, `ToolBroker`, `RemoteToolBroker`, `run_recovery` | `w03-aws-matrix-actual.json`, case IDs in `scores.csv` | 12 cases 12/12; actual model 9, call-preblocked 3; not BFCL |
| provider transfer, schema, budgets | `backend/app/ai/runtime.py`, `openai_budget.py`, `adapters/openai_model.py`; `services/identity/ai_consent.py` | SEC-01..08; manifest | safe blocks include consent revoke/invalid/timeout; fixed run 31 generation calls; operation consent config still deployment-dependent |
| broker tool scope/idempotency | `backend/app/ai/work_recovery.py`: schema, call ID signature, scope resolve, active/deadline, candidate-only gate | SEC-09/10; matrix `missing-evidence`; `w03-aws-matrix-actual.json` | rejected or bounded; missing-evidence has preflight rejects then hold; no general MCP |
| worker browser/native effect gate | `backend/app/adapters/browser/recovery_host.py`, `native_recovery.py`, `recovery_proof.py`, `recovery_session.py` | `W03-confirmed`, `W03-lost-reply`, paired native baseline/confirmed/lost reply | synthetic HTML; confirmed vs UNKNOWN. No live platform write |
| API target/admission/freshness | `backend/app/api/works.py`; `services/change_work.py` `accept_execution`, `_recheck_basis` | service fixture + paired `w03-live-service-fixture.json`, `w03-paired-timings.json` | target/preparation/revision/scope rechecks; test input uses synthetic consent and records |
| External no-effect proof and one extra write | `backend/app/services/change_work.py`: `retry_candidate`, `valid_proof`, `admit_retry`, `retry_executor` | `W03-confirmed`, `W03-lost-reply`, native paired records | retry only after independent proof + current access; max total 2; not every proof branch independently asserted by every case |
| Independent effect classification | `backend/app/services/operations/recovery_execution.py`; `services/change_work.py`; `adapters/browser/native_recovery.py` readback | confirmed and lost-reply service cases; paired effects | `confirmed` vs `unknown`; effect `failed` is schema/contract state but absent from this particular measured paired result set |
| Duplicate/fence/record | `backend/app/services/operations/writer.py`, `operations/safety.py`, `services/transaction.py`, `services/change_work.py` | code-owned fixture tests listed in source commit; fixed evidence's service cases | idempotent request/claim sequencing. Full production contention/deadlock not injected |
| DB record fault | `backend/app/services/change_work.py`, `services/incident.py` | `transient_db_record`, `persistent_db_record` in `w03-supplement-fault-injection.json` | 1/1 transient 200/confirmed; 1/1 persistent 503/END 0 + `WORK_RECORD_UNCONFIRMED`; virtual DB only |
| Interrupted work closeout | `backend/app/services/work_recovery.py`, `services/work_runtime.py` (`WORK_DEADLINE=10m`, `CLAIM_SETTLE_GRACE=2m`) | `orphaned_process_before_grace`, `orphaned_process_after_grace` | fake ProcessDied and clock 660/720s; pending before, UNKNOWN after; no OS kill or replay |
| Security assertions | W03 source above and `ai/runtime.py`/API/Worker checks | `w03-security-cases.json` SEC-01..10 | safe block 10/10; exact expected reason/status 9/10; SEC-05 actual schema `invalid_output`, expected policy denial |
| Regression record | no code changed in this docs branch | manifest, `free-regressions-summary.json`, `fault-regressions-summary.json` | 177+21=198 pass as pre-existing evidence; no test suite run here |

## Evidence file map

### Source/evidence revision difference

The evidence test commit `ddffd7f` is not a descendant of source-basis commit `acdf410`. A source diff of W03-related paths shows changes in `services/change_work.py` and `services/work_recovery.py`, including an independent-UPDATE retry condition and UPDATE-specific result projection. The fixed W03 evidence uses `operation=CREATE` and does not set `independent_update_basis`; those particular UPDATE-specific branches are not exercised. This does not certify the entire execution path is identical between commits: every reported pass belongs to the `ddffd7f` test source. The `acdf410` source still blocks a retry when an independent UPDATE basis is present, and UPDATE recovery is not demonstrated. A current-source rerun would be needed before transferring the measured pass result to the `acdf410` code revision.

All of these are immutable at [evidence commit `140464f`](https://github.com/ik-e/chaja-you/tree/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229):

- `ai/manifest.json`: test source SHA, image digest, model, prompt/schema hashes, calls/tokens/cost estimates, denominators and no-write / scope status.
- `ai/scores.csv` and `ai/w03-aws-matrix-actual.json`: 12 matrix cases, actual requests/responses, traces and independent checks.
- `ai/w03-live-service-fixture.json`: W03-confirmed and W03-lost-reply integration cases.
- `ai/w03-paired-timings.json`: recovery OFF/ON and timing milestones.
- `ai/w03-security-cases.json`: SEC-01..10 actual/expected/status/provider calls.
- `ai/w03-supplement-first-run.json`: initial instrumentation result 3/4.
- `ai/w03-supplement-fault-injection.json`: corrected controlled-fault result 4/4.
- `ai/GUIDE-COVERAGE.md`: evidence author's Step 3 / Step 4 coverage and limitations.

## Test status vocabulary used here

“확인” means the fixed record directly contains the outcome. “경로 포함” means an integrated fixture traversed the path but does not independently assert every internal guard. “부분 확인” means a related gate ran but the exact expected reason/outcome did not match. “미검증” means the evidence set does not demonstrate that behavior. No new experiment, external write, app test, or deployment was run for these documents.

## 12/30 강사 피드백 추가 실제 증거

신규 캠페인: [원본 manifest](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/actual-manifest.json), [요약](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json), [free 7/7](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/free-results.json), [actual security 2/2](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/security-actual.json), [actual healing 5/6](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json). 정상 복구 2/3, 응답 유실 안전종료 3/3, 정상 감지→재조회 19.969/18.422초(평균 19.196초 n=2). 12/30 추가 모델 22 생성/22 계수 별도 집계, 추정 $0.0147225, 실제 external/production DB 0. AWS provider image f4845299, 4개 LF code SHA 일치. 원본 실패 binding_scope_mismatch→hold→not_reached 보존. [security ledger](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/security-ledger-summary.json), [healing ledger](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-ledger-summary.json). 운영 UI/실제 alert/다중 AI 협업 미검증.
