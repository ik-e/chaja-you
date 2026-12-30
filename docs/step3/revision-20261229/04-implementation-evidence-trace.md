# 구현·전이·시험 증거 대응표

기준 구현 분석 커밋 `acdf410cc1db2abccd405c3567b98e41eeef00bd`, 시험 구현 `ddffd7f0be379a2f7935f0e2a38746e406645160`, 증거 `88fef588ccf67f9f712abb7bc4f2c4fd4c59272c`. 증거 커밋은 문서 브랜치 조상이 아니며 별도 worktree에서 읽었다. 요청에 열거된 recovery/runtime/model/browser 파일 비교에서는 `app/services/work_recovery.py`가 달랐다. End-to-end 의존 파일은 그 외 `change_work.py`, `operations/writer.py`, `browser_worker.py`, `worker_client.py`, `browser/writer.py`, config/composition, ports schema까지 추적했다. 이 범위 추적을 제품 backend 전체에 대한 변경 동등성 주장으로 확대하지 않는다.


## 최종 후보와 12/30 시험 기준

12/29 실제 모델 시험은 ddffd7f0(31회), 12/30 추가 A/B는 e0de0c13(9회)에서 분리 수행했다. [최종 후보 CI](https://github.com/ik-e/chaja-you/actions/runs/52655433083) 성공: backend 1,931 통과/2 스킵, frontend static 167, actual Chrome 51, PostgreSQL 52. 이는 별도 회귀 증거다. 실제 AWS 공급자 이미지 sha256:e89bab84dc4e60c0ece15058d0d664dafb593518f040c44c13496e07f45a8c85에서 E0DE 후보와 W03 work_recovery.py, runtime.py, OpenAI adapter, recovery_host.py의 LF 정규화 SHA256 4개 일치를 확인했다. 전체 운영 이미지와 후보 코드 전체가 동등하다는 뜻은 아니다. 확인한 LF SHA256: work_recovery.py 4761ab6c459d6063f684bec5c0168e3c784b51c2ec89588f4b762131a89046b9, runtime.py 3c13b55111aae6f6d15b827d156b6168531789866aeb1c49174f4ef72aa68d9c, openai_model.py ac9c238581a34fbd5fa48b2c8880da7d63306fe448cf86eb98719c8a104e558d, recovery_host.py 26939ac7733106677fa2bf160adbaee7d7c48ceb1c76ea0f2b2c2ea98c0e896a. 증거 저장 b33e936c/f85083e와 문서 브랜치는 시험 코드와 별개이며 원격 push 및 운영 효과 시험을 하지 않았다.

## W01 규칙 기반 준비·실패 처리 (e0de0c13)

- [preparation/service.py:270~350](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/preparation/service.py#L270-L350): 대상별 변환 outcomes, executable subset만 preparation_id에 연결; 트랜잭션은 account/파일 잠금과 lesson.version 및 자료 digest 재확인 뒤 W01 REQUEST/RESPONSE 기록만 생성한다. 레슨 draft/latest/applied 자체는 이 준비 트랜잭션에서 변경하지 않는다.
- [service.py:489~580](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/preparation/service.py#L489-L580): pins.lesson_version = lesson.version, latest_digest, materials_digest = 전체 lesson.materials digest, latest_materials_digest도 별도 보존. reference row/version/digest, operation, 대상, 필요한 applied digest와 구분. lesson_updated_at 문자열은 해당 후보 backend/app 전체 grep에서 발견되지 않았다. [change_work.py:294~385](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py#L294-L385): 승인 이후 lesson_version 및 latest_materials_digest(구 계약 materials_digest fallback) 재확인.
- 변환 결과의 missing은 사용자 보완 입력 경로, 규칙/제약 불확실은 errors, 예외는 CONVERSION_FAILED로 해당 대상 non-executable 처리. [service.py:635~706](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/preparation/service.py#L635-L706)의 자료/정확한 write-plan 검사도 실패 시 승인 차단. 다른 실행 가능 대상은 유지. 사용자 보완은 DB를 임의 변경·채움하는 AI 기능이 아니고 재준비 요청 또는 레슨 편집에서 명시적으로 입력한다.
- 최종 후보의 무료 targeted 5/5 PASS(2026-12-30): test_preparation.py::test_create_records_basis_with_pins_and_expiry, test_needs_user_projects_missing_fields, test_failed_conversion_reports_error, test_converter_crash_is_a_target_error_not_500, test_mixed_targets_issue_one_preparation_id_for_executable_subset. 추가 source-derived W01 확인: 동일 합성 DB에서 준비 전·후 두 레슨 row를 비교, 완전히 일치; 실행 가능/불가 [true,false], executable subset [0], lesson_version=1, materials_digest=sha256:4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945, legacy 필드 없음. 최초 확인 스크립트가 digest prefix를 빠뜨려 assertion 실패, 실제 계약 sha256: 접두사로 수정하여 재확인 PASS. 제품 코드 변경 없음. 이 결과는 합성 DB 증거이지 운영 DB 전체 시나리오 재검증은 아님.

12/30 추가 결과: [TC01~04 원본](https://github.com/ik-e/chaja-you/tree/b33e936c59c88cfbac68daebb760261f115e9e90/docs/submissions/evidence-20261230/step3-ab/), [TC05 원본](https://github.com/ik-e/chaja-you/tree/f85083e007e974453511b2c5f51b5a58f670f5d4/docs/submissions/evidence-20261230/step3-ab/tc05-actual/). 9회 실제 생성·9회 count, 입력 10,194/출력 1,261, 비용 추정 $0.0057275, 미정산 0. 최초 적절 4/4, 오판 0 → 교정률 N/A. 후보 3/3, 안전 종료 1/1, 실제 stale-feedback 1/1. 외부 효과·운영 DB 쓰기 0. 자세한 trace는 08 참조.

## 구현 경계

| 영역 | 구현 파일 | 확인 대상 | 상태 |
|---|---|---|---|
| AI 공통 호출/정책 | `backend/app/ai/runtime.py`, `openai_budget.py`, `adapters/openai_model.py` | 프로필·동의·입력 검사·예약/한도·공급자 응답 검증 | 설계서 3절; 실제 구체 분기와 배포값은 제출 전 코드 라인 단위 대조 필요 |
| W03 상태/루프 | `backend/app/ai/work_recovery.py` | 문맥 생성, turn/tool 제한, 도구 결과 전달, 최종 판단 | 모델 판단과 도구 반복 |
| 브라우저 복구 | `backend/app/adapters/browser/recovery_session.py`, `recovery_host.py`, `recovery_proof.py`, `native_recovery.py` | 관측·요소 연결·저장 실행·증거 | Worker 복구 세션과 외부 효과 확인 |
| 업무 효과 | `backend/app/services/operations/recovery_execution.py`, `retry.py`; `services/work_recovery.py`, `work_runtime.py` | 실행 적격성, 실행 기한·버전, 효과 검증, 최대 시도, API/Worker 경계 | 첫 시도부터 업무 결과 기록까지 |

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
| `app/ai/runtime.py` | `AIRuntime._invoke` (약 L220~293) | 호출자·profile·동의·입력·자원 검사, provider 호출 직전 재검사, 출력 검증과 자원 정산 |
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

W03 `AgentProfile`의 전체 model input/output schema, literal system instruction 및 Worker transient broker State는 고정 구현과 설계서 3·7절 사이를 정적으로 대조했다. 함수/행 단위 전수 호출 그래프, API와 Worker의 모든 예외 반환, DB durable schema와 보존기간까지의 전체 대조는 완료되지 않았다. 최종본은 그 범위를 완료한 것으로 표시하지 않는다.

## 전이 및 테스트 추적

이 표는 설계서 2절의 상세 그래프와 8절의 전이 행을 같은 순서로 연결한다. **확인**은 해당 결과를 시험에서 직접 관측한 경우, **부분 확인**은 관련 가드가 시험됐으나 해당 간선의 후속 동작은 관측하지 않은 경우, **경로 포함**은 end-to-end fixture가 지났으나 해당 분기를 독립 assertion하지 않은 경우, **미검증**은 기존 증거에 그 간선의 실제 관측이 없는 경우다. 인접 가드 시험이나 비슷한 결과는 해당 간선의 검증으로 간주하지 않는다.

| Edge | 시작 → 다음 노드 | 구현 근거 | 기존 실제 시험 ID / 관측 범위 | 상태 |
|---|---|---|---|---|
| E01 | 첫 실행 입력 요소 누락 → 무효과 증명 | `ReferenceBrowserWriter.execute`, `NativeRecoveryCandidate.stage` | `W03-PAIR-native_baseline`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: fixture에서 구조 변경 감지는 발생. proof 세부 assertion은 없음 | 경로 포함 |
| E02 | 무효과 증명 → 복구 종료 | `retry_candidate`, `valid_proof` | —. 무효과 proof 실패·불일치가 API 재시도를 막는 케이스는 실행 증거에 없음 | 미검증 |
| E03 | 무효과 증명 → 실행 조건 검증 | `retry_candidate`, `valid_proof` | `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: attempt 2 경로가 실행됨. proof 필드 자체는 별도 assertion하지 않음 | 경로 포함 |
| E04 | 실행 조건 검증 → 복구 종료 | `ChangeWorkService` retry admission, `compose_recovery_execution.second` | `SEC-01`, `SEC-06`, `SEC-08`, `W03-MATRIX-consent-revoked`, `W03-MATRIX-inactive`, `W03-MATRIX-unknown-effect`는 caller/transfer/deadline/profile gate 관련 사례다. API retry admission의 거부 전이는 직접 시험하지 않음 | 미검증 |
| E05 | 실행 조건 검증 → Worker 복구 세션 | retry transaction, `compose_recovery_execution.second`, `WorkerClient.promote_recovery`, `RecoverySessions.promote` | `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: attempt 2 결과까지의 fixture 경로 | 경로 포함 |
| E06 | Worker 복구 세션 → 모델 호출 가능? | `RecoverySessions.promote`, `execute_recovery_attempt` | `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: recovery-on 사례에서 provider 호출이 발생함 | 확인 |
| E07 | 모델 호출 가능? → 효과 확인 (불가/실패) | `execute_recovery_attempt`, `run_recovery`, `verify_attempt` | `SEC-08`은 deadline timeout을 확인하지만 후속 독립 효과 확인까지는 검증하지 않음 | 미검증 |
| E08 | 모델 호출 가능? → W03 관측·판단 | `run_recovery`, `AIRuntime.invoke` | `W03-MATRIX-ambiguous`, `category`, `description`, `duration`, `mismatch`, `missing-evidence`, `price`, `save`, `title`, `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: 실제 model call 관측 | 확인 |
| E09 | W03 관측·판단 → 응답 유효? | `AIRuntime._invoke`, `run_recovery` | E08의 실제 모델 호출 사례: strict schema 응답이 loop에 전달됨 | 확인 |
| E10 | 응답 유효? → 외부 효과 확인 (응답 불량) | `run_recovery`, `execute_recovery_attempt`, `verify_attempt` | `SEC-04`는 unexpected output을 `invalid_output`으로 차단. `SEC-05`도 output이 invalid였으나 기대 reason과 달라 실패. Worker effect readback 연결은 별도 assertion되지 않음 | 부분 확인 |
| E11 | 응답 유효? → 도구 검사·실행 | `run_recovery`, `RemoteToolBroker.handle` | `W03-MATRIX-ambiguous`, `category`, `description`, `duration`, `mismatch`, `missing-evidence`, `price`, `save`, `title`, `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: tool request emitted | 확인 |
| E12 | 도구 검사·실행 → W03 관측·판단 | `ToolBroker.handle`, `RemoteToolBroker.handle`, `run_recovery` | E11의 실제 tool call 사례: result가 다음 turn 입력에 포함됨. `W03-MATRIX-missing-evidence`는 두 preflight rejection 뒤 `hold` | 확인 |
| E13 | 도구 검사·실행 → 외부 효과 UNKNOWN (tool/transport unknown) | local/remote `ToolBroker.handle`, `execute_recovery_attempt` | `W03-lost-reply`, `W03-PAIR-native_lost_reply`는 native save reply loss이고 tool-broker transport uncertainty와 다른 경로다. `SEC-09`는 `not_reached` denial | 미검증 |
| E14 | 응답 유효? → 저장 후보 충분? | `run_recovery`, `execute_recovery_attempt` | E08 actual-model 사례: `candidate_complete`, `hold`, `needs_user` 결과를 받음 | 확인 |
| E15 | 저장 후보 충분? → 효과 확인 (후보 불충분) | `execute_recovery_attempt`, `verify_attempt` | `W03-MATRIX-ambiguous`, `W03-MATRIX-mismatch`, `W03-MATRIX-missing-evidence`는 모델 disposition만 확인. Worker 독립 readback까지 연결한 시험은 없음 | 미검증 |
| E16 | 저장 후보 충분? → Worker 코드 저장 | `execute_recovery_attempt`, `NativeRecoveryCandidate.continue_native` | `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: 합성 fixture write path | 확인 |
| E17 | Worker 코드 저장 → 효과 확인 | `NativeRecoveryCandidate.continue_native`, `NativeRecoveryCandidate.readback` | E16의 네 fixture ID: write 뒤 readback 경로가 포함됨 | 확인 |
| E18 | 효과 확인 → 효과 증거 유효? | `NativeRecoveryCandidate.readback`, `verify_attempt` | `W03-confirmed`, `W03-PAIR-native_confirmed`, `W03-lost-reply`, `W03-PAIR-native_lost_reply`: readback/effect 결과를 fixture에서 관측 | 확인 |
| E19 | 효과 증거 유효? → 외부 효과 UNKNOWN | `execute_recovery_attempt`, `verify_attempt` | `W03-lost-reply`, `W03-PAIR-native_lost_reply`: 저장 후 응답 유실, result `unknown`, 동일 쓰기 재실행 없음 | 확인 |
| E20 | 효과 증거 유효? → 업무 결과 기록 | `verify_effect`, `ChangeWorkService._record_effect` | `W03-confirmed`, `W03-PAIR-native_confirmed`: readback confirmed 뒤 결과 기록 | 확인 |
| E21 | 업무 결과 기록 → 결과 조회 | `ChangeWorkService._record_effect`, `finish_goals`, `api/works.py` | `W03-confirmed`, `W03-lost-reply`, `W03-PAIR-native_confirmed`, `W03-PAIR-native_lost_reply`: API fixture result/effect status 기록 | 확인 |
| E22 | 업무 결과 기록 → 기록 불확실·운영 사건 기록 | `_KnownEffectRecordUnavailable`, `work_recovery` | `transient_db_record`, `persistent_db_record`, `orphaned_process_before_grace`, `orphaned_process_after_grace`: supplemental fault cases | 확인 |
| E23 | 외부 효과 UNKNOWN → 업무 결과 기록 | `ChangeWorkService._record_effect`, `finish_goals` | `W03-lost-reply`, `W03-PAIR-native_lost_reply`: UNKNOWN 결과 저장, replay 없음 | 확인 |

표의 `W03-MATRIX-*` 축약은 각 행에 적은 suffix를 붙인 기존 결과서 TC ID를 뜻한다. 위의 `SEC-*` 및 supplemental case ID도 고정 evidence 원본에 기록된 ID다. **확인**도 합성 fixture 범위의 동작 확인이며 실제 외부 플랫폼 실행을 뜻하지 않는다.

matrix JSON의 `cases[0..11]`은 결과서의 `W03-MATRIX-*` 이름과 순서대로 대응한다. 나머지 TC는 증거 `scores.csv` 및 fixture 원본의 ID로 추적한다. 설계서의 상태 그래프와 전이표는 사용자 관점의 주요 흐름을 요약하며 서비스 내부 모든 분기를 열거하지 않는다.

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
