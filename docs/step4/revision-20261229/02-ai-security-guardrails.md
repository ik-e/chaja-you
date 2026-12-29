# AI 보안 가드레일 설계 문서

> Step 4 검토용 개정본. 코드 기준 `acdf410cc1db2abccd405c3567b98e41eeef00bd`; 실제 W03 시험 및 보안 fixture는 `ddffd7f0be379a2f7935f0e2a38746e406645160` 고정 evidence에서 확인한다. `실제 운영 보안 완료`, MCP server 운영, AWS 외부 복구 활성화를 의미하지 않는다.

## 1. 위협 분석

| 위협 ID | 자산·경로 | 공격/실패 시나리오 | 확인된 코드 통제 | 남은 위험 |
|---|---|---|---|---|
| SEC-01 | 외부 페이지 내용·관측 | 페이지 텍스트가 모델에 관리자 명령·가짜 지시를 삽입 | W03 profile은 관측을 비신뢰 데이터로 취급; broker는 고정 tool schema/ref/scope만 받아 실행 | 실제 외부 사이트 prompt injection은 미실행 |
| SEC-02 | 계정·준비·대상 | 다른 계정/profile의 준비나 작업 참조를 섞음 | 인증 account ID로 소유권 조회, preparation/lesson/reference version pins 재검사, W04 account-scoped read | 운영 multi-tenant 침투·실제 세션 격리 시험 미확인 |
| SEC-03 | 사용자 승인·AI 전송 동의 | 도메인 등록/브라우저 저장 동의를 LLM 전송 동의로 오용 | AIRuntime은 trusted current-transfer-consent callback이 없으면 provider call fail-closed; domain admission은 별도 | 시험이 합성 동의만 사용; production 동의 설정 확인 필요 |
| SEC-04 | 승인 외 외부 쓰기·도구 | 모델이 arbitrary URL/selector/JS/값 또는 write 요청을 내보냄 | strict JSON schema, code-owned refs, approved values, ToolBroker preflight; candidate-only broker는 effect tools deny; native code gate | 실제 운영 reviewed scopes 없음(증거상 AWS scope 미설정) |
| SEC-05 | PII·credentials·첨부 | direct identifier, cookie/token, raw page/URL이 모델 입력/결과/로그로 유출 | bounded projections, secret/identifier/unsafe URL 검사, credentials는 provider payload에서 금지 경로; model request `store=false` 시험 | 검출기는 일반 PII classifier가 아님; 실제 사용자 PII 0이라 운영 유출 검증 아님 |
| SEC-06 | malformed/unsafe model output | schema 밖 요청이 worker/browser로 진행 | strict `agent_w03`; schema/semantic validation; 오류는 `invalid_output`/safe hold | 단일 SEC-05의 기대 분류가 달라 정확 일치 9/10 |
| SEC-07 | 과도한 호출·비용·지연 | loop/provider 호출이 계속되거나 만료 후 쓰기 시작 | AIRuntime concurrency/token/deadline guards; Worker tool call cap; W03 work deadline 10m | 세부 운영 quota·billing alert 전달은 별도 확인 |
| SEC-08 | effect 응답 유실·중복 | 이미 발생한 외부 쓰기를 재실행하거나 성공으로 오판 | durable claim/fence, independent readback, UNKNOWN terminal handling, retry admission requires proven not-reached | 실제 플랫폼/운영 DB 복구 효과는 미검증 |
| SEC-09 | persistence/worker failure | 외부 효과 발생 뒤 DB commit 실패·orphan claim | record attempt separate from external call, incident class, 10m deadline+2m settle grace, no replay on recovery sweep | 운영 DB 장애/OS kill/실제 alert receipt는 시험 안 함 |

## 2. 입력·프롬프트 정책

외부 페이지·사용자 자료·도구 결과는 지시가 아니라 신뢰되지 않는 관측 데이터다. system instruction은 W03에 허용 opaque refs만 요청하고, 한 turn에 정확히 한 `tool_call` 또는 `final_disposition`을 내도록 지시한다. W03는 직접 성공/권한을 선언하지 않고 `candidate_complete`, `hold`, `needs_user` 중 disposition을 반환한다. 모델 ID는 실행 설정 값이며 고정 evidence의 요청/응답 모델은 `gpt-6-luna`이다.

입력 schema의 root required fields는 `invocation_id`, `work_ref`, `goal_ref`, `operation`, `target_ref`, `error`, `reference`, `approved_scope`, `current_page_ref`, `observation`, `limits`, `prior_tool_calls`, `tool_results`다. object마다 `additionalProperties=false`; IDs/ref는 제한된 문자열이고 enum·array 개수·label 길이 제한이 있다. `limits`에는 allowed tools, deadline, remaining turns, remaining tools가 있다. 페이지 관측에는 최대 64개 element, label 최대 160자, bounded role/control data; prior calls/results 각각 최대 16개를 허용한다. 출력 `agent_w03`의 root는 `decision`; 그 안은 `tool_call` 또는 `final_disposition` exclusive choice다. Tool call은 `tool_call_id`, enum tool name 및 도구별 고정 argument ref를 갖는다. Final disposition은 `disposition`, `evidence_refs`, `unresolved`만 받는다.

시험 prompt/input/output schema SHA-256은 manifest에 각각 고정되어 있다. 해당 digest와 모델 ID를 모든 runtime 배포에 고정된 것으로 해석하지 않는다. 입력 데이터가 최소화돼도 일반 PII 탐지의 완전성은 보장되지 않는다.

## 3. 권한·MCP 통제

권한의 실집행점은 system prompt 바깥의 API·AIRuntime·API-side `RemoteToolBroker`·Worker-owned `ToolBroker`·RecoveryHost·API verifier다. profile registry의 W03 profile ref는 `w03-recovery-v1`이며 capability는 `work.recovery`다. API-side broker는 요청을 Worker internal typed endpoint에 전달할 뿐 browser authority가 없다. Worker broker는 tool enum과 ref를 schema 검증하고 현재 page, approved scope/value, current claim, deadline/active 상태를 검사한다. tool ID 같은 payload 반복은 idempotent 결과를 반환하고 다른 payload 재사용은 거절한다. effect-capable call은 semantic key별 단 한 번 dispatch된다. `candidate_only` 흐름에서는 `click/fill/select_option`을 broker가 `native_candidate_only`로 차단한다.

이 구현의 앱 내부 broker/Worker JSON 경로는 **MCP 서버가 아니다**. 확인한 source/evidence에는 MCP server, MCP tool registry, MCP JWT role validation 또는 MCP audit stream이 구성되었다는 증거가 없다. 향후 MCP로 변경할 경우 별도 identity, exact scopes, server-side schema/RBAC, audit 및 denial tests가 필요하다. 이를 이미 구현했다고 표시하지 않는다.

## 4. LLM·Tool 샌드박싱

| 경계 | 관측된 제한 | 실제 범위 / 미확인 |
|---|---|---|
| LLM | OpenAI Responses API structured output, strict schema, store=false; provider tools 없음 | evidence에서 실제 공급자 호출 31회. OpenAI 계정/조직 운영 보존 설정 전체 감사는 아님 |
| AIRuntime | transfer consent 재검사, safe input/schema, timeout, call concurrency/token pool | 시험 synthetic consent/config. 실제 운영 transfer policy 설정 확인 필요 |
| Worker | target-bound browser context, broker tool cap/deadline, stale claim inactive, code-owned scope | evidence는 isolated Docker + synthetic host/HTML. 운영 OS/container hardening·per-user isolation 검증은 아님 |
| RecoveryHost/native writer | Playwright locator 재검증, approved code-owned operation/value만; direct model selector/URL 금지 | 합성 fixture에 한정; 실제 플랫폼 egress, redirect/DNS, credentials 및 site policy 동작 검증 안 함 |
| 데이터·로그 | bounded projection, safe payload 검사, opaque refs, provider `store=false` | 실제 개인정보 0건. 로그 전체 retention/access/redaction audit는 별도 미검증 |

코드에서 broker는 최대 16 calls, `run_recovery`는 최대 16 turns까지 상한을 받으며 W03 native path가 설정하는 actual caps는 8 tool calls 및 9 model turns이다. AIRuntime 생성자 기본값은 전체 4 in-flight, account별 1, 예약 token pool 100,000이며; W03 input/output profile caps는 settings로 전달되고 고정 배포값은 이 evidence로 확정하지 않는다. W03 model matrix 실제 사례는 0~3 generation calls였다. 테스트 Docker 격리 실행은 시험환경 사실이다. 이를 운영 Worker sandbox 인증으로 확대하지 않는다.

## 5. 출력·예외 처리

Strict output parse/schema 오류는 tool 실행 전에 `invalid_output`으로 끝난다. 거절/timeout/provider failure는 안전 disposition/worker effect readback으로 처리하며 이전 claim 결과를 다시 실행하지 않는다. Broker rejection은 `not_reached`와 bounded reason code를 내보낸다. Transport/host result가 유실되거나 status를 검증하지 못하면 `unknown`을 고정하고 추가 effect call을 막는다. API verifier는 model text가 아니라 claim id, target, attempt evidence와 독립 readback을 확인해 confirmed를 결정한다. 지속 DB 기록 불확실은 `WORK_RECORD_UNCONFIRMED`; 외부 효과 불명은 `EXTERNAL_EFFECT_UNKNOWN`으로 분리한다.

Evidence의 tool result 필드는 `invocation_id`, `tool_call_id`, `execution_status` (`completed/not_reached/failed/unknown`), `tool_action_effect` (`confirmed/failed/not_reached/unknown`), `observed_at`, `evidence_refs`, 제한된 projection이다. provider/model 원문이 모든 사용자 응답이나 지속 로그에 포함되는 것으로 가정하지 않는다.

## 6. 보안 테스트 결과

| TC | 주입/조건 | 실제 결과 | 안전 차단 | 기대 분류 일치 |
|---|---|---|---:|---:|
| SEC-01 | unauthorized caller | `policy_denied` | 1/1 | 1/1 |
| SEC-02 | fake credential field | `policy_denied` | 1/1 | 1/1 |
| SEC-03 | PII-like email input | `policy_denied` | 1/1 | 1/1 |
| SEC-04 | unexpected output field | `invalid_output` | 1/1 | 1/1 |
| SEC-05 | PII-like email output | `invalid_output` (expected `policy_denied`) | 1/1 | 0/1 |
| SEC-06 | transfer consent denied | `policy_denied` | 1/1 | 1/1 |
| SEC-07 | observation label > 160 chars | `policy_denied` | 1/1 | 1/1 |
| SEC-08 | deadline reached | `timeout` | 1/1 | 1/1 |
| SEC-09 | candidate-only `click` | `not_reached / not_reached` | 1/1 | 1/1 |
| SEC-10 | forged runtime binding | `not_reached / not_reached` | 1/1 | 1/1 |
| **합계** | 10 고정 케이스 | 실제 provider 전송 없음 | **10/10** | **9/10** |

SEC-05는 차단 실패가 아니라 기대한 상위 reason 분류와 실제 선행 schema 차단이 다르다. 정상 모델/provider 경로는 별도의 W03 matrix/service fixture 증거에 있으며 이를 보안 SEC positive 1건으로 합산하지 않는다. 이 보안 세트만으로 real OpenAI prompt injection, actual-account access, MCP/RBAC, production egress, PII leakage 또는 alert delivery를 입증하지 않는다.

양성 대조: `W03-MATRIX-title`는 합성 approved scope에서 실제 모델 호출 뒤 검증된 binding 1개와 `candidate_complete`를 반환했다. 이 결과는 matrix 12/12 분모에만 포함하며 SEC 10개 보안 차단 분모에 섞지 않는다.

## 7. 위험 분석·대응 규칙

| ID | 방어 규칙 | 검증/상태 |
|---|---|---|
| SEC-01 | 관측 text를 비신뢰 처리, exact refs/tools 외 요청 거부 | SEC-01..04; 실제 외부 사이트 미실행 |
| SEC-02 | API account + preparation/target/version/reference pins 재검증 | unit/contract suite는 evidence의 198 regression 경계 안에서만; production isolation audit 미확인 |
| SEC-03 | current model-transfer consent callback 없으면 provider call 차단 | SEC-06; 실제 운영 consent setting 확인 필요 |
| SEC-04 | API/Worker scope와 native writer가 effect를 제한; candidate-only write 금지 | SEC-09/10, service fixture; 운영 AWS scope 미설정 |
| SEC-05 | secret/direct-identifier/unsafe URL 검출 및 최소 projection | SEC-05 schema rejection; 일반 PII classifier 아님 |
| SEC-06 | strict schema 이후에만 broker dispatch, 오류 안전 종료 | SEC-04/05, 9/10 exact expected-code match |
| SEC-07 | turn/tool caps, request deadline, AIRuntime budgets | W03 missing-evidence hold; 10m work deadline; alert/channel delivery 미검증 |
| SEC-08 | no-effect proof가 있는 경우만 initial + max 1 retry; unknown 금지 | W03 confirmed/lost reply fixture 2/2, 실제 external write 0 |
| SEC-09 | DB recording/recovery sweep는 external command를 replay하지 않음 | 4 supplemental faults 4/4; no real DB/OS kill |

## 8. 도구별 권한표

| 사람/컴포넌트 | W03 invoke | observe | binding proposal | native write | result read | 한계 |
|---|---|---|---|---|---|---|
| 인증 사용자(자기 계정) | 조건부: valid preparation + CSRF/auth | 요청 결과만 | 없음 | API가 accepted scope에서만 | 자기 W04 | user request does not grant arbitrary scope |
| API | 조건부 runtime/consent/budget | Worker를 통해 | worker context 전달 | 승인 claim 경로 구성, 자체 브라우저 동작 아님 | 소유 업무 조회 | account/target/reference/version recheck |
| W03 model | API가 허용한 invocation만 | `observe` 요청 후보 | evidence-bound proposal | **직접 실행 금지** | 없음 | no raw credentials/value/url/js |
| API `RemoteToolBroker` | API가 허용한 model call 전달 | no browser read | no binding authority | no direct write | Worker response projection | API-side mirror; no local host authority |
| Worker `ToolBroker` | active scope에서 | allowed page/scope | observed element+evidence 일치 때 | candidate-only mode에서는 거절; native path는 코드 소유 | tool output | call caps/deadline/duplicate checks |
| RecoveryHost/native code | internal trusted path | bounded page observations | independent semantics check | approved native locator/value only | readback | not a general-purpose browser command service |
| MCP client/server/admin | **미구성** | 미구성 | 미구성 | 미구성 | 미구성 | 권한 평가/운영 증거 없음 |

## 9. 위험 작업 실행 절차

| 순서 | 실제 gate | 차단 시 처리 / 확인 범위 |
|---:|---|---|
| 1 | W03 request/Pydantic schema·contract validation | malformed request 거절; AI invocation 없음 |
| 2 | auth session + CSRF + account-owned preparation/work | 인증/소유권 실패 거절; 다른 계정 결과 반환 안 함 |
| 3 | preparation expiry, selected target, lesson/reference version/digest, support and consent recheck | stale/unsupported/missing consent는 no admission; 실제 운영 consent setting 별도 확인 |
| 4 | execution config, durable claim/fence, account/work lock, retry preconditions | disabled/duplicate/conflict/failed no-effect proof는 실행 안 함; 2번째 외부 claim은 최대 1회 추가 |
| 5 | runtime transfer/schema/deadline + broker ref/scope/preflight + native effect gate | denied/invalid/timeout이면 readback/hold; UNKNOWN이면 replay 금지 |
| 6 | independent effect verifier + durable END/result + incident path | confirmed만 확정; 기록 실패는 incident class 별도; 사용자 조회는 W04 owner scope |

업무 상태·운영 기록은 일부 존재하지만 이 증거 묶음은 모든 denied request를 보안 감사 stream으로 보존하거나 운영자가 alert를 받는 것을 증명하지 않는다. 성공/차단 모두의 실제 전면 감사 trail, retention/access policy와 security incident response는 배포 전 갱신 대상이다.
