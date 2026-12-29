# 구현·전이·시험 증거 대응표

기준 구현 분석 커밋 `acdf410cc1db2abccd405c3567b98e41eeef00bd`, 시험 구현 `ddffd7f0be379a2f7935f0e2a38746e406645160`, 증거 `88fef588ccf67f9f712abb7bc4f2c4fd4c59272c`. 증거 커밋은 문서 브랜치 조상이 아니며 별도 worktree에서 읽었다. 요청에 열거된 recovery/runtime/model/browser 파일 비교에서는 `app/services/work_recovery.py`가 달랐다. End-to-end 의존 파일은 그 외 `change_work.py`, `operations/writer.py`, `browser_worker.py`, `worker_client.py`, `browser/writer.py`, config/composition, ports schema까지 추적했다. 이 범위 추적을 제품 backend 전체에 대한 변경 동등성 주장으로 확대하지 않는다.

## 구현 경계

| 영역 | 구현 파일 | 확인 대상 | 상태 |
|---|---|---|---|
| AI 공통 호출/정책 | `backend/app/ai/runtime.py`, `openai_budget.py`, `adapters/openai_model.py` | 프로필·동의·입력 검사·예약/한도·공급자 응답 검증 | 설계서 3절; 실제 구체 분기와 배포값은 제출 전 코드 라인 단위 대조 필요 |
| W03 상태/루프 | `backend/app/ai/work_recovery.py` | 문맥 생성, turns/tools 제한, tool feedback, 최종 disposition | N03~N10 |
| 브라우저 복구 | `backend/app/adapters/browser/recovery_session.py`, `recovery_host.py`, `recovery_proof.py`, `native_recovery.py` | 관측·binding·native 후보 실행·증거 | N08, N12~N15 |
| 업무 효과 | `backend/app/services/operations/recovery_execution.py`, `retry.py`; `services/work_recovery.py`, `work_runtime.py` | 적격성, lease/version, 효과 검증, 최대 시도, API/Worker 경계 | N01~N02, N11~N15 |

## 호출·상태 흐름 (검토한 실제 순서)

1. 공개 API `POST /works/{work_id}/executions` (`api/works.py:w03_execute`)는 work를 수락하고 202를 반환한 뒤 `ChangeWorkService.run/_execute`가 규칙 기반 업무 실행을 한다. `EXTERNAL_EXECUTION_ENABLED` 기본값 false; false면 외부 write 전체가 실행되지 않는다. access/consent/reference/version 조건이 맞지 않아도 write claim/worker/model call 없이 종료한다.
2. API는 attempt 1용 TASK claim과 pinned `WriteCommand`를 만들고 `WorkerClient.execute`를 호출한다. Worker 내부 `ReferenceBrowserWriter.execute`가 평소 write plan을 수행한다. Worker의 `BROWSER_EXTERNAL_WRITES_ENABLED`도 기본 false이며 allowlist host가 필요하다. W03 staging은 worker write enabled, `allow_recovery=true`, reviewed recovery scope, 지원 operation, title_change 없음, no materials/file, service-worker-blocking 및 fresh context/page 조건을 모두 만족할 때만 시도된다. reviewed scope가 없으면 일반 writer 처리만 있고 W03 second path가 열리지 않는다.
3. `NativeRecoveryCandidate.stage`는 fenced fresh pages에서 complete before snapshot, exact original binding absence, replacement semantic save control 존재, complete no-effect after snapshot을 확인한다. `PreEffectWitness` proof는 complete same scope digest, exact command/claim digest, effect gate never opened, dispatches=0을 요구한다. 증명 실패나 worker/access/redirect/fence 예외는 W03 stage 거부다.
4. API `retry_candidate`는 첫 attempt가 same claim의 `NOT_REACHED + structure_changed + INPUT_ELEMENT_CHECK + no effects`일 때만 Worker proof endpoint를 조회한다. API가 proof, live access, current consent, lease, ownership, goal/ref/lesson version을 재검증하고 transaction으로 first END와 attempt_no=2 TASK를 남긴다. 추가 attempt는 최초 포함 최대 2회; proof 없는 조건에서 모델을 호출하지 않는다.
5. API `recovery_execution.second`는 격리 Worker와 W03 profile/transfer policy가 존재할 때 second claim을 다시 대조한 후 internal `/recovery/promote`를 호출한다. Worker session은 original context/thread/claim와 staged proof를 atomically consume하고 API `RemoteToolBroker`는 별도 mirror로 typed `/recovery/step` 요청만 보낸다. Worker는 `ToolBroker`가 page/scope/semantic/approved value/action, call ID, call count, active/consent, deadline을 검사한다.
6. Native continuation에서 W03의 permitted tools는 navigate/observe/binding proposal뿐이다. 모델은 code-owned “native-save” control에 불투명 binding 후보를 만들 수 있다. Worker가 exact binding과 unchanged pre-effect snapshot을 재검사하고 일반 native write plan 전체를 실행한다. 후보 불충분/hold/모델 실패면 Worker는 independent readback을 수행한다. broker/transport/effect uncertainty는 UNKNOWN이며 retry되지 않는다.
7. Worker가 AttemptEvidence를 반환하면 API가 claim-bound URL/effects와 expected effect를 검증하고 END를 영속화한다. `confirmed`만 version/payload 결과 확인 뒤 internal lesson projection을 적용할 수 있다. unknown은 incident를 내고 재실행하지 않는다. API transaction/record 불확실성은 durable Operations chain을 다시 읽어 reconcile하고, 모호한 기록을 덮거나 effect를 replay하지 않는다.

위 호출 경로에서 핵심 기능 코드가 없는 구간은 확인하지 못했다. 실제 활성화에는 API 외부 실행 gate, Worker writes gate+host allowlist, isolated worker, OpenAI/profile cap, transfer policy/사용자 consent, reviewed recovery scope 및 exact platform/reference preconditions가 모두 필요하다. evidence가 AWS `aws_recovery_scopes_configured=false`, real external writes=0, production DB writes=0으로 기록하므로 해당 배포에서 W03 복구가 활성화되었거나 실제 외부 플랫폼에서 성공했다고 입증하지 않는다.

## 핵심 코드 위치 (시험 commit 기준)

| 파일 | 함수/클래스 | 검토 구간의 책임 |
|---|---|---|
| `app/ai/runtime.py` | `AIRuntime._invoke` (약 L220~293) | G01~G08, 공급자 호출 직전 consent/deadline 재검사, 출력 검증 및 예약 반환 |
| `app/ai/work_recovery.py` | `ToolBroker` L134, `RemoteToolBroker` L402 | Worker local broker와 API remote broker의 실행/검증 경계 |
| 같은 파일 | `run_recovery` L600, `execute_recovery_attempt` L682 | 모델 turn loop, candidate-only disposition, 효과 독립 확인/unknown |
| `app/services/operations/recovery_execution.py` | `compose_recovery_execution` L21, 내부 `second` L123 | 격리 Worker·runtime·정책 준비, lease/동의/claim/proof/version 확인 후 두 번째 시도 |
| `app/services/operations/retry.py` | `retry_candidate` L36, `valid_proof` L43 | 재시도 적격 attempt와 완전 동일 대상 no-effect proof 검사 |
| `app/adapters/browser/native_recovery.py` | `NativeRecoveryCandidate` L193, `try_stage_native_save` L408 | reviewed scope의 native 후보 준비/실행 경계 |
| `app/adapters/browser/recovery_session.py` | `RecoverySessions` L48 | worker 내 staged session 수명 관리 |
| `app/adapters/browser/recovery_host.py` | `PlaywrightRecoveryHost` L41 | 승인 범위로 제한된 browser host |
| `app/adapters/browser/recovery_proof.py` | `ReadOnlyEffectFence` L187, capture 함수 L92/L287/L352 | 사전 효과 범위 및 독립 관측 proof 생성 |
| `app/adapters/browser/writer.py` | `ReferenceBrowserWriter.execute` (L1695 부근) | recovery scopes/session이 있고 일반 title-change 복구가 아니면 first attempt 전에 native staging 시도 |
| `app/services/change_work.py` | `_execute` L536, `_execute_goal` L577; `admit_retry` 내부 L780; first execute/proof/retry L901~924; `_record_effect` L1032 이후 | 1차 claim, proof gate와 2차 claim transaction, 최종 effect 검증·END 및 service state projection |
| `app/services/external.py` | `verify_effect` L80 | claim id, safe/exact URL, expected effect tuple을 검증; 불일치하면 UNKNOWN |
| `app/services/operations/writer.py` | `_check_claim`/`_check_retry` | attempt_no 1/2, owner/operation/ref chain, first END no-effect proof, goal END 없음 강제 |
| `app/adapters/browser/worker_client.py` | `execute` L294, `recovery_proof` L360, `promote_recovery` L372, `native_recovery` L393 | API private IPC payload and response parsing; recovery proof/projection checking |
| `app/browser_worker.py` | `create_browser_worker_app` L202; execute L505; recovery endpoints L704~748 | private auth, `allow_recovery` private gate, Worker-owned session endpoints |
| `app/main.py`, `app/config.py` | `compose_model_provider` L360, `compose_recovery_execution` call L495; settings load | runtime/profile/browser worker wiring; config gates and env/profile limits |
| `app/services/work_runtime.py`, `services/work_recovery.py` | `WORK_DEADLINE`, sweeper/reconcile | API process-local live lease vs durable Operations; separate S04 UNKNOWN closeout |
| `app/api/works.py` | `w03_execute` L124; `ChangeWorkService._execute` L536 | accepted work dispatch and rule-first execution path |

라인은 `ddffd7f0be379a2f7935f0e2a38746e406645160` checkout에서 확인한 값이다. 일부는 함수 시작 line이지 완전한 블록 범위가 아니다.

실제 코드에서 G01 caller/profile, G02 prerequisite+transfer consent, G03 safe/schema/token-size, G04 concurrency/token reservation/duplicate, G05 dispatch 직전 consent/deadline, G06 late/status/schema/sensitive output, G07 candidate output, G08 release/unknown usage retained reservation로 확인했다. Provider timeout/connection/exception은 timeout/provider_failure/unknown으로 종료하며 provider 자동 재시도는 없다. `run_recovery`의 코드 turn 입력 상한은 1~16이고, second 호출은 `min(16, broker.max_calls + 1)`을 전달한다. native candidate가 만드는 Broker는 8 tool calls max와 90초 deadline을 갖고, 따라서 경로상 상한은 9 model turns다. 별도 matrix campaign은 3 turns/2 tools다. 실제 profile input/output caps는 env로 설정되므로 test / code native max / deployment 값을 한 값으로 뭉치지 않는다.

`compose_recovery_execution`는 isolated browser worker, runtime, transfer policy version 및 W03 profile이 모두 있을 때만 연결한다. API는 first browser attempt 후 `retry_candidate`와 Worker-staged `NoEffectProof`를 모두 요구하고 `valid_proof`로 command digest, same before/after digest, complete scope, effect gate closed, dispatches=0, claim id를 확인한다. 그 다음 DB transaction에서 first claim END(FAILED/NOT_REACHED+proof)와 second TASK(attempt_no=2)를 기록한다. API가 access/consent와 current reference/lesson version을 다시 확인한 뒤 `WorkerClient.promote_recovery`로 exact staged context를 승격한다. 누락/불일치면 second attempt는 실행하지 않는다. 실행 중 예외/transport ambiguity는 UNKNOWN이며 재전송하지 않는다.

Worker session은 account/platform/work/claim/invocation에 묶이고 원 browser context와 owner thread를 요구한다. staged native candidate는 `BROWSER_RECOVERY_SCOPES_JSON` reviewed entry의 exact reference digest, read URL 집합, save label/type가 맞아야 하고 file/material 입력은 이 candidate 경로에서 거부된다. Service worker blocking이 켜져야 하며 exact URL read fence는 GET/HEAD only, redirect/websocket/other request 차단 시 proof 불완전 처리다. native effect support 코드 목록과 실제 enabled environment는 구별한다. matrix/fixture의 synthetic proof는 production platform activation을 입증하지 않으며 evidence manifest는 AWS recovery scopes 미설정이라고 기록한다.

business result path: Worker returns `AttemptEvidence(effect, claim_record_id, url, effects, observed, reason_code, failure_stage)`; API `verify_effect` checks claim/url/expected effects; known `confirmed` can update internal applied lesson state only after approved version/value checks, `not_reached`/`failed` stay unsuccessful and `unknown` logs an incident without replay. API persists per-goal END and work aggregate END. A lost DB commit is reconciled from durable operation records; a possibly superseded claim is never ended or executed again. S04 sweep only closes expired unresolved accepted work and does not resume W03 state.

함수/행 단위 전수 호출 그래프, API와 Worker의 모든 예외 반환, 전체 State 필드와 DB 스키마 대조는 현재 자료에서 완료되지 않았다. 최종본은 이를 완료한 것으로 표시하지 않는다.

## 전이 및 테스트 추적

| 설계 전이/영역 | 구현 근거 | 증거 또는 TC | 판정 |
|---|---|---|---|
| T01~T03 적격/차단 | operations/recovery_execution.py, services/work_recovery.py | W03-MATRIX-consent-revoked, inactive, unknown-effect | 부분 충족 |
| T04~T09 런타임 진입/실패 | ai/work_recovery.py, ai/runtime.py | matrix cases 0~11; SEC-01~08 | 부분 충족 |
| T10~T14 도구·피드백·최종 근거 | recovery_session.py, recovery_host.py, recovery_proof.py | 모든 W03-MATRIX TC | 부분 충족 |
| T15~T25 효과 실행/독립 확인/Worker 반환 | native_recovery.py, recovery_execution.py, retry.py, work_recovery.py | W03-confirmed, W03-lost-reply, W03-PAIR-native_* | 부분 충족 |
| T26 API 효과 검증과 goal END | services/change_work.py `_execute_goal`/`_record_effect`; services/external.py `verify_effect`; operations/writer.py | W03-confirmed, W03-lost-reply, regression evidence | 부분 충족; per-goal durable record 및 confirmed-only projection 경계 확인 |
| T27~T28 work aggregate/terminal result | services/change_work.py `_execute`; services/work_status.py `finish_goals`/`terminal`; api/works.py | W04 result contract, regression evidence | 부분 충족; 대표/aggregate END와 API 조회 결과 경계 확인. 실행 POST는 accepted 202이며 최종 결과를 동기 반환하지 않음 |
| T29 durable record 불확실 | services/change_work.py `_KnownEffectRecordUnavailable`; services/work_recovery.py reconcile/sweeper | `test_work_restart_recovery.py` | 부분 충족; WORK_RECORD_UNCONFIRMED은 record/reconciliation incident이며 외부 effect UNKNOWN과 별도 |
| 공통 가드레일 | runtime.py, openai_budget.py, openai_model.py | SEC-01~10, fault/regression summary | 부분 충족. SEC 기대 코드 정확 일치 9/10, 안전 차단 10/10 |
| 회귀 | backend tests (증거 집계만 사용) | free-regressions-summary + fault-regressions-summary | 198/198 통과로 증거에 기록; 이번에 테스트 재실행 안 함 |

matrix JSON의 `cases[0..11]`은 설계서/결과서의 `W03-MATRIX-*` 이름과 순서대로 대응한다. 나머지 TC는 증거 `scores.csv` 및 fixture 원본의 ID로 추적한다. 전이표의 T16은 효과 처리 진입 요약이며 서비스 내부 모든 전이를 뜻하지 않는다.

## 수치 독립 재계산

`scores.csv`의 실제 모델 matrix 9행만 분모로 사용했다. 전체 생성 31회에는 matrix 19회 + 서비스 fixture 6회 + paired fixture 6회가 포함된다. 보안 및 fault 검증은 생성 호출 0회이며 matrix 호출은 전체 31회에 이미 포함되어 중복해 더하지 않는다.

| 지표 | 재계산/원본 | 값 |
|---|---|---:|
| 자체 matrix | 12행, pass 12 | 12/12 |
| 실제 모델 matrix | actual model 9행 | 9건, 생성 호출 19 |
| 무호출 차단 | actual runtime blocked 3행 | 3건, 생성 호출 0 |
| 9건 평균 호출 | 19 / 9 | 2.111회 |
| 9건 평균 입력 | 18,333 / 9 | 2,037.000 토큰 |
| 9건 평균 출력 | 1,924 / 9 | 213.778 토큰 |
| 9건 평균 경과 | 28.091 / 9 | 3.121초 |
| 전체 생성 | manifest | 31회; 입력 33,168, 출력 3,062 |
| 비용 | manifest | 추정 $0.018115 + 미정산 예약 $0.01075 = $0.028865; 청구서 확인 없음 |
| service fixture | manifest | 2/2 |
| paired fixture | manifest | 3/3 |
| 회귀 | manifest | 198/198 (177 + 21) |
| 보안 | w03-security-cases.json | 안전 차단 10/10, 기대 코드 정확 일치 9/10 |
| controlled fault | supplement | 4/4; 첫 계측 실행은 3/4, 후속 고정 계측으로 4/4 |

`w03-aws-matrix-actual.json`의 matrix 입력에는 12 사례가 있고 서비스/paired 자료의 모델 호출은 별도다. 보안 10건은 mock/provider 차단 검증으로 실제 공급자 0회이며 전체 생성 31회에 더하지 않는다. `token_count_calls_success=31`은 생성 호출과 같은 분모의 토큰 계산 호출이며 별도 생성 횟수가 아니다. local revoked key 401 호출은 별도 0 generation이다.

## 소스 위치

코드의 이동/변경 여부는 증거를 둔 시험 commit에서 직접 확인한다. 재검토자는 위 표의 파일을 해당 고정 commit으로 열고 함수 경계를 확인한다. 이 패키지는 줄 번호를 고정 인용하지 않으며 함수/행 단위 전수 검증은 남은 작업이다.
