# 멀티 에이전트 협업 아키텍처 설계서

> Step 4 검토용 개정본. 구현 기준은 개발 배포 커밋 `acdf410cc1db2abccd405c3567b98e41eeef00bd`; W03 검증은 시험 evidence가 고정한 코드 커밋 `ddffd7f0be379a2f7935f0e2a38746e406645160`와 시험별 환경을 따른다. 이 문서는 현재 기능을 정확히 설명하며 운영 AI 복구가 활성화됐다고 주장하지 않는다.

## 1. 아키텍처 관계

```mermaid
flowchart TB
  API[FastAPI<br/>ChangeWorkService + AIRuntime] -->|recovery session promote| WK[Browser Worker]
  API -->|bounded W03 input| AI[단일 W03 AI<br/>복구 에이전트]
  AI -->|strict JSON call / disposition| REMOTE[RemoteToolBroker<br/>API mirror]
  REMOTE -->|typed internal step| BR[Worker ToolBroker]
  BR -->|bounded tool result| REMOTE
  REMOTE -->|curated result| AI
  BR -->|허용 ref 검증| HOST[코드 기반 RecoveryHost]
  HOST -->|관측·native 저장| PAGE[허용된 브라우저<br/>문맥]
  HOST -->|독립 readback·AttemptEvidence| VER[코드 기반 verifier]
  VER -->|effect state| API
  API -->|영속 결과·effect| DB[(Operations 저장소)]
  API -->|W04 owner-scoped 조회| USER[인증 사용자]
```

실제 복구 구조는 **AI 에이전트 1개(W03)**, 결정적 API, Worker, ToolBroker/RecoveryHost 및 독립 효과 검증 코드다. API/Worker/브로커/검증기는 AI 에이전트가 아니다. 모델이 외부 동작을 직접 실행하지 않는다. Worker의 `candidate_only` 브로커는 W03가 도구 후보를 반환해도 외부 쓰기 도구를 실행하지 못하게 하며, native 코드가 저장 효과를 수행한다.

## 2. 구조 선택 근거

화면 구조 변경으로 첫 입력 요소 확인이 실패했을 때만 제한적인 W03 복구 후보를 이용한다. 권한·업무 상태·외부 쓰기·성공 판정은 결정적 코드와 Worker가 소유한다. 이 구조는 모델이 허용 ref와 후보를 제안하되 임의 URL, selector, JavaScript, 승인값을 실행 입력으로 만들지 않게 한다. 사람이나 여러 모델을 끼워 순차 에이전트 수를 늘리는 설계는 현재 구현·시험에 근거가 없다.

OpenAI Responses API strict JSON Schema를 선택한 W03 시험의 공급자는 `gpt-6-luna`로 기록되어 있다. 모델 ID는 실행 설정에 의해 정해지므로 이를 모든 배포의 고정 모델로 확대하지 않는다. 대안 모델·다중 에이전트 비교는 수행되지 않았다. 시험 입력에서 provider tools는 비어 있었고, 애플리케이션이 모델 JSON을 자체 broker에 전달했다. **MCP 프로토콜/서버/도구 registry는 이 W03 계약에 구성되어 있지 않다.**

## 3. 역할·권한

| 역할 | 입력 → 출력 | 허용 | 금지·소유권 경계 |
|---|---|---|---|
| 인증 사용자 | W03 요청 → 접수 ID, W04 결과 | 자기 계정에서 CSRF 보호 요청 및 준비된 대상 선택 | 모델/Worker 권한 직접 부여, 다른 계정 결과 열람 |
| API `ChangeWorkService` + `AIRuntime` | preparation, 대상, 계정 → durable work/claim/result 및 W03 invocation | freshness·scope·transfer/schema/deadline 검증, 결과 기록 | AI가 만든 값을 승인이나 DB 전이로 해석 |
| 단일 W03 AI | API가 제한한 입력·관측 → tool_call 또는 final_disposition | 제한된 tool/ref만 요청 | 직접 네트워크·브라우저·DB 접근, 임의 명령/URL/값 생성, 성공 확정 |
| API `RemoteToolBroker` | W03 call → typed Worker request/result | 요청 전달과 bounded result projection | browser ref resolve/직접 실행 권한 없음 |
| Worker `ToolBroker` | schema-valid call + local session scope → bounded result | ref/페이지/값/deadline/활성 claim 검증, call ID 재사용 방지 | scope 밖 요청 또는 `candidate_only` write 수행 |
| RecoveryHost/native writer | broker가 승인한 code-owned 참조 → 실행·관측 근거 | fenced browser context, 코드 소유 locator/value와 native 저장, readback | 모델이 준 selector/URL/인증정보 사용 |
| 코드 기반 verifier/API | AttemptEvidence + 독립 관측 → `confirmed/failed/not_reached/unknown` 및 업무 결과 | effect 검증·영속 END·조회 projection | 모델 disposition만으로 성공 처리 |

확장 가능한 agent 역할 후보와 실제 배포 활성 역할은 구분한다. 확인된 이 W03 구조에서는 하나의 AI 판단 역할만 있다. Evidence의 실제 외부 플랫폼 쓰기 0, 운영 DB 쓰기 0, AWS `recovery scopes` 미설정은 운영 복구 활성화·운영 성공을 증명하지 않는다.

## 4. 라우팅·인계·MCP

API가 W03 work를 받아 권한·대상·준비 basis를 재검사한 뒤 Worker recovery session을 promote한다. 첫 실행의 `structure_changed`와 `effect=not_reached`가 확인되고 독립 no-effect proof와 현재 access가 통과해야만 두 번째 claim으로 간다. API `AIRuntime`가 W03를 호출하고 API-side `RemoteToolBroker`가 model call을 Worker internal typed step으로 전달한다. Worker-owned ToolBroker/RecoveryHost가 ref를 검증하고 bounded result를 돌려준다. API가 이를 W03 다음 turn에 넣는다. 불확실성·timeout·invalid output은 효과 확인 또는 안전 종료로 보낸다. 외부 변경으로 실패 분기에서 정상 흐름을 이어가거나 반복 실행하지 않는다.

W03 model output은 다음 wrapper와 필드를 사용한다.

```json
{"decision":{"tool_call":{"tool_call_id":"<opaque-id>","tool_name":"observe","arguments":{"page_ref":"<allowed-page-ref>","scope_ref":"<allowed-scope-ref>"}}}}
```

또는

```json
{"decision":{"final_disposition":{"disposition":"hold","evidence_refs":[],"unresolved":["<opaque-ref>"]}}}
```

`tool_name`은 고정 enum 중 하나이며 arguments는 tool별 ref 필수 필드만, 추가 속성은 거부한다. `decision`은 tool_call과 final_disposition 중 하나다. Worker 결과는 `invocation_id`, `tool_call_id`, `execution_status`, `tool_action_effect`, `observed_at`, `evidence_refs`, 제한된 `bounded_projection`으로 API-side RemoteToolBroker를 거쳐 모델 루프에 돌아온다. Worker `/internal/v1/recovery/step`은 typed request transport이고 MCP 호출이 아니다.

## 5. 메시지 실패·데드락·폴백

| 실패/경합 | 감지 및 코드 처리 | 한도·종료 |
|---|---|---|
| 입력, schema, scope, 활성 claim 불일치 | broker가 `not_reached`와 제한된 reason code로 거절 | 요청별 재생성 횟수로 권한을 넓히지 않음; caller가 종료/재평가 |
| tool result/transport 응답 유실 또는 effect 불명 | `unknown`을 고정하고 중복 call ID/다른 write를 거부; Worker/API effect readback | UNKNOWN에서 외부 쓰기 재실행 금지; 별도 재조정 |
| 모델 timeout·provider 오류·시간 만료 | AIRuntime이 `timeout/provider_failure/invalid_output` 등으로 종료; worker readback 및 안전 결과 | work 전체 deadline 10분; 대체 모델/무한 재시도 없음 |
| 첫 외부 실행이 입력 요소 누락 | `retry_candidate` → 독립 no-effect proof → current access 재확인 → 2번째 durable claim | 외부 시도 최초 포함 최대 2회; 추가 시도 없음 |
| 중복 W03 접수·동시 실행 | 동일 source/targets 기존 work 재사용; DB transaction과 account/work lock 및 claim sequence | 한 work/goal 경계에서 중복 claim 차단; 충돌/상태 변경은 거절 |
| 기록 실패·고아 claim | same-lock read가 첫 commit 부재를 확인하면 내부 DB transaction 1회만 추가 시도; 지속 실패 incident. 10분 deadline+2분 settle grace 뒤 effect UNKNOWN closeout | 외부 command 재실행/자동 재개 없음; 기록 실패는 `WORK_RECORD_UNCONFIRMED`로 별도 취급 |

모델 호출·브라우저 효과 동안 DB transaction을 잡고 기다리지 않는 claim-then-execute-then-record 흐름을 사용한다. W03 native path는 최대 8 tool calls, `run_recovery`는 broker cap+1인 최대 9 model turns이며, matrix fixtures는 사례별로 0~3 calls를 실제 기록했다. evidence가 직접 증명하는 실패 시험은 그 범위에서만 아래 추적표와 결과서에 적는다. 운영 DB lock 교착/실제 프로세스 kill/서비스 알림 전달을 시험했다고 주장하지 않는다.

## 6. 협업 검증

| 검증 근거 | 합격 판정·실제 결과 | 범위 |
|---|---|---|
| 12개 W03 matrix | 12/12; 실제 모델 호출 9, 사전 차단 3 | 합성 관측·scope와 provider 호출 결과; BFCL 아님 |
| W03 service fixture | 2/2: confirmed 1, lost native reply → UNKNOWN 1 | 실제 모델 + 격리 합성 HTML/메모리 시험 DB |
| 동일 조건 paired fixture | OFF `not_reached`; ON 정상 `confirmed`; ON 저장 응답 유실 `unknown`; 3/3 | fixture 결과이지 실제 외부 서비스 복구·전체 제품 가용성 아님 |
| 보안 케이스 | 안전 차단 10/10, 기대 오류 분류 일치 9/10 | SEC-05는 `invalid_output`, 기대 `policy_denied`; mock provider, 실제 공급자 전송 0 |
| controlled faults | 추가 fault 4/4 통과; 최초 계측본 3/4 보존 | synthetic DB commit failure와 가짜 clock/ProcessDied; OS/운영 DB 장애 아님 |
| regression | 177/177 기존 + 21/21 추가 = 198/198 | evidence 기록 기준, 이 문서 작업에서 재실행 안 함 |

실제 provider 호출/보안 분류/장애 가족은 의미상 분모가 다르므로 합산 성공률을 만들지 않는다. 모델 호출 trace, tool call, effect status 및 fixture 기록은 evidence JSON에 연결돼 있다. 실제 다중 AI 에이전트 간 협업 비교나 운영 경보 수신 검증은 없다.

## 7. 역할·책임 매트릭스

| 단계/주체 | 입력 | 출력 | 실행 권한 | 다음 수신자 |
|---|---|---|---|---|
| 사용자 | 계정, 유효 preparation, 선택 대상 | W03 접수 요청 | 자기 계정 인증/CSRF 범위 | API |
| API | request, 준비 snapshot, 현 상태 | durable work/claim, 제한된 W03 context | admission·저장·scope/retry 관리 | Worker |
| Worker/RecoveryHost | immutable command, reference, allowed scope | 관측 ref와 code-verified attempt | 승인된 browser context/native writer | API verifier |
| W03 | filtered context와 관측 | JSON tool call 또는 final disposition | 판단만, direct effects 없음 | Worker broker |
| Worker ToolBroker | schema-valid call, active claim | bounded tool result | scoped tool 요청만; candidate-only 외부 write 거부 | W03 / verifier |
| API verifier | Worker AttemptEvidence + independent readback | effect state, durable END, W04 view | 종결 판정/기록 | 사용자 W04 |

다음 단계 입력은 앞 단계가 실제로 만든 값에 한정된다. 예를 들어 모델 `candidate_complete`는 업무 성공이 아니며 Worker 저장·readback·API verifier를 거쳐야 결과가 확정된다.

## 8. 인계 계약

| 송신 → 수신 | 필드(필수 여부) | 수신 검증·실패 처리 |
|---|---|---|
| UI → `POST /executions` API | `preparation_id` required; `targets[]` required (`lesson_id`, `platform_id`); auth session/CSRF | 요청 schema, 인증, 중복/소유권/만료/대상/version/reference 재확인; 오류 시 접수 없음 |
| API → Worker / `run_recovery` | account/work/goal refs, operation, target ref, reason/phase/effect, reference version+digest, approved scope, `invocation_id`, deadline | Worker는 활성 claim과 현재 scope·계정·deadline 확인; 누락·불일치면 실행 거절 |
| W03 → ToolBroker | `decision.tool_call` 또는 `decision.final_disposition`; tool call은 `tool_call_id`, enum `tool_name`, exact `arguments` | JSON Schema strict validation; invalid output은 실행하지 않고 effect readback/안전 종료 |
| ToolBroker/Worker → W03 | `invocation_id`, `tool_call_id`, status/effect, time, evidence refs, bounded projection | call ID로 결과를 대응; 같은 ID·다른 payload는 conflict; 미확인 결과는 UNKNOWN 고정 |
| Worker → API verifier | `AttemptEvidence`: claim id, effect state, reason/failure stage, observed refs/effects, target-bound result | claim/goal/target/ref 및 independently observed effect 대조. evidence 부족이면 confirmed 불가 |
| API → 사용자 W04 | durable operation state, result/effect status, safe error | account-scoped read; 미확정은 미확정으로 반환, 외부 write 재호출 없음 |

각 요청은 work/goal/claim 및 `invocation_id`/`tool_call_id`로 연결된다. caller가 누락 필드를 채워 권한을 추정하지 않는다. Evidence JSON의 ref/trace 값은 합성값이며 실제 credentials나 사용자 자료가 아니다.

## 9. 공유 상태

| 상태 | 유일한 작성자 | 읽는 쪽 | 저장 위치/수명 | 경합·복구 규칙 |
|---|---|---|---|---|
| 사용자·동의·preparation 및 version pins | 인증/준비 API와 저장소 | W03 admission API | durable app DB; preparation TTL 설정 | account scope와 freshness 재검사; stale면 새 preparation 요구 |
| accepted work, goal, claim/attempt, END | API transaction / `OperationWriter` | Worker가 claim context, API W04/recovery | durable Operations backend | account/work locks, unique idempotency, sequence/fence; transaction으로 단일 작성 |
| current page, observations, runtime bindings, consumed tool IDs | Worker `ToolBroker` | W03 loop/RecoveryHost | Worker 프로세스 세션 메모리 | broker 한 곳에서 작성; 재시작 시 복원해 write하지 않음 |
| effect evidence/readback | Worker adapter 및 독립 verifier | API 종결기 | attempt/END의 evidence refs와 상태 | verified evidence 없으면 confirmed 아님; UNKNOWN 재실행 금지 |
| model prompt/input/output | API/Worker가 생성, provider 응답 | AIRuntime/W03 parser | 해당 시험에서는 provider `store=false`; 애플리케이션의 모든 운영 보존/감사정책은 별도 확인 | trace/필요 최소 필드. 완전한 prompt-log 정책은 근거 미확인 |

제품에는 실제 운영 수준의 multi-agent shared checkpoint/MCP state store가 없다. DB 기록은 업무/claim/result 계약이고 ToolBroker 세션의 transient state와 분리된다. 인계는 모델에 공유 상태 작성 권한을 주지 않는다.
