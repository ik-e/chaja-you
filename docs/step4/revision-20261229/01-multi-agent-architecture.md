# 멀티 에이전트 협업 아키텍처 설계서

문서 개정: 2026-12-30 강사 피드백 반영본 · 구현 기준 [e0de0c13](https://github.com/ik-e/chaja-you/commit/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f) · [CI 52655433083](https://github.com/ik-e/chaja-you/actions/runs/52655433083) 성공.

**단일 AI 에이전트와 결정적 실행 모듈의 협업 구조 및 멀티에이전트 미채택 근거**

## 1. 아키텍처 관계

```mermaid
flowchart TB
  API[FastAPI<br/>ChangeWorkService + AIRuntime] -->|recovery session promote| WK[Browser Worker]
  API -->|제한된 W03 입력| AI[단일 W03 AI<br/>복구 에이전트]
  AI -->|정해진 JSON 요청 / 최종 판단| REMOTE[RemoteToolBroker<br/>API mirror]
  REMOTE -->|정해진 내부 요청| BR[Worker ToolBroker]
  BR -->|제한된 도구 결과| REMOTE
  REMOTE -->|검사된 결과| AI
  BR -->|허용 ref 검증| HOST[코드 기반 RecoveryHost]
  HOST -->|관측·코드 직접 저장| PAGE[허용된 브라우저<br/>문맥]
  HOST -->|독립 재조회·AttemptEvidence| VER[코드 기반 verifier]
  VER -->|effect state| API
  API -->|영속 결과·외부 효과| DB[(Operations 저장소)]
  API -->|W04 소유한 업무 조회| USER[인증 사용자]
```

실제 복구 구조는 **AI 에이전트 1개(W03)**, 결정적 API, Worker, ToolBroker/RecoveryHost 및 독립 효과 검증 코드다. API/Worker/브로커/검증기는 AI 에이전트가 아니다. 모델이 외부 동작을 직접 실행하지 않는다. Worker의 `candidate_only` 브로커는 W03가 도구 후보를 반환해도 외부 쓰기 도구를 실행하지 못하게 하며, native 코드가 저장 효과를 수행한다.

### 12/30 피드백: 변환부터 복구까지 한 건의 설계 예시

설명·160,000원·자료가 저장된 한 레슨의 처리 예시다.

```mermaid
flowchart TD
  DB["DB lesson.latest"] -->|"설명·160000원·자료 + platform reference"| W01["W01 코드 준비"]
  W01 -->|"변환 후보 + lesson_version / materials_digest"| AP["Operations RESPONSE·사용자 승인"]
  AP -->|"승인값·목표·계획"| NAT["Worker 첫 코드 실행"]
  NAT -->|"정상"| VER["독립 조회 / AttemptEvidence"]
  NAT -->|"structure_changed + 독립 미도달 proof"| W03["단일 W03 AI 예외 판단"]
  W03 -->|"error/target/reference/scope ref · 관측·한도 → 후보 binding"| GATE["Worker 독립 후보 검사"]
  GATE -->|"기존 승인값만 코드 저장 1회"| SAVE["native 저장"]
  GATE -->|"근거 부족·거절"| VER
  SAVE --> VER
  VER -->|"effect 결과 / END"| R["W04 조회·confirmed만 반영본 갱신"]
```


W01은 DB 레슨 본문을 재저장하지 않고 준비 응답을 기록한다. AI 두 개 사이의 인계는 없으며 값 결정은 W01·승인·native 코드 책임이다. 이 설명+가격+저장 버튼 한 건은 설계 예시이며 실제 증거는 W03와 broker/실행·검증 코드 연동까지만 입증한다.

| 역할 | 기준 코드 |
|---|---|
| API 접수 | [ChangeWorkService.accept_execution](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py#L226) |
| Worker 도구 검사 | [ToolBroker.handle](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py#L221-L246) |
| AI 판단 | [run_recovery](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py#L600) |
| native 저장 직전 재검증 / 실패 조회 | [continue_native/readback](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/adapters/browser/native_recovery.py#L365-L399) |
| 결과 검사·기록 | [recovery_execution.py](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/operations/recovery_execution.py), [change_work.py](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py) |


## 2. 구조 선택 근거

화면 구조 변경으로 첫 입력 요소 확인이 실패했을 때만 제한적인 W03 복구 후보를 이용한다. 권한·업무 상태·외부 쓰기·성공 판정은 결정적 코드와 Worker가 소유한다. 이 구조는 모델이 허용 ref와 후보를 제안하되 임의 URL, selector, JavaScript, 승인값을 실행 입력으로 만들지 않게 한다. 복수 AI를 도입하지 않은 이유는 권한·저장·성공 판정을 코드에 고정하여 실행을 단순화하고 승인 범위를 유지하기 위해서다. 복수 AI 간 역할 분담·인계·협업 시험은 수행하지 않았으므로 가이드의 멀티에이전트 구현 및 협업 검증 요구는 미충족이다.

### 설계 후보 비교 (정성적 설계 판단, 실험 비교 아님)

| 기준 | 단일 AI + 독립 결정적 실행 (채택) | 복수 AI 변환·검증·복구 | 코드 전용 복구 |
|---|---|---|---|
| 승인 일관성 | 값/권한을 코드와 사용자 승인에 고정 | AI 인계 중 일관성 재검사·경합 제어가 추가로 필요 | 동일 규칙에 한정하기 쉬움 |
| 격리/권한 | 단일 후보 생성만 허용, Worker 재검사 | 여러 AI의 scope/인계·provider 입력을 각각 통제해야 함 | 모델 전송 경로 자체 없음 |
| 구성 복잡도 | broker/독립 판정 하나, 오류 원인 추적 단순 | 공유 상태·handoff·종료·동기화 부담 | 상태 흐름 단순, 구조 변경마다 규칙 및 관측 근거 보완 |
| 지연·비용 | 예외 시에만 모델 호출·한도 적용 | 추가 판단·인계의 지연/비용 증가 가능(미계측) | 모델 지연·비용 없음, 미지원 화면 변경 시 즉시 중단 |

채택안은 화면 변화에 대한 복원 후보 제안이 가능하되 모델 오판으로 복구 실패가 생길 수 있다. 후보의 독립 검증, UNKNOWN 재시도 금지, 한도와 사용자 조치로 완화한다. 복수 AI의 잠재적 전문화 효과·상대 지연은 실측하지 않았다.

OpenAI Responses API strict JSON Schema를 선택한 W03 시험의 공급자는 `gpt-6-luna`로 기록되어 있다. 모델 ID는 실행 설정에 의해 정해지므로 이를 모든 배포의 고정 모델로 확대하지 않는다. 대안 모델·다중 에이전트 비교는 수행되지 않았다. 시험 입력에서 모델 제공자 tools는 비어 있었고, 애플리케이션이 모델 JSON을 자체 broker에 전달했다. **MCP 프로토콜/서버/도구 registry는 이 W03 계약에 구성되어 있지 않다.**

## 3. 역할·권한

| 역할 | 입력 → 출력 | 허용 | 금지·소유권 경계 |
|---|---|---|---|
| 인증 사용자 ([W03/W04 API](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/api/works.py)) | W03 요청 → 접수 ID, W04 결과 | 자기 계정에서 CSRF 보호 요청 및 준비된 대상 선택 | 모델/Worker 권한 직접 부여, 다른 계정 결과 열람 |
| API [ChangeWorkService.accept_execution](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/change_work.py#L226) / [AIRuntime](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/runtime.py#L237-L261) | preparation, 대상, 계정 → durable work/claim/result 및 W03 invocation | freshness·승인 범위·transfer/schema/deadline 검증, 결과 기록 | AI가 만든 값을 승인이나 DB 전이로 해석 |
| 단일 [W03 AI](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py#L600) | API가 제한한 입력·관측 → tool_call 또는 final_disposition | 제한된 tool/ref만 요청 | 직접 네트워크·브라우저·DB 접근, 임의 명령/URL/값 생성, 성공 확정 |
| API [RemoteToolBroker](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py#L446) | W03 call → typed Worker request/result | 요청 전달과 bounded result projection | browser ref resolve/직접 실행 권한 없음 |
| Worker [ToolBroker.handle](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/ai/work_recovery.py#L221-L246) | schema-valid call + local session 승인 범위 → bounded result | ref/페이지/값/deadline/활성 실행 선점 기록 검증, call ID 재사용 방지 | 승인 범위 밖 요청 또는 `candidate_only` write 수행 |
| [RecoveryHost/native writer](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/adapters/browser/native_recovery.py#L365-L399) | broker가 승인한 code-owned 참조 → 실행·관측 근거 | fenced browser context, 코드 소유 locator/value와 코드 직접 저장, 독립 재조회 | 모델이 준 selector/URL/인증정보 사용 |
| [코드 기반 verifier/API](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/app/services/operations/recovery_execution.py) | AttemptEvidence + 독립 관측 → `confirmed/failed/not_reached/unknown` 및 업무 결과 | effect 검증·영속 END·조회 projection | 모델 disposition만으로 성공 처리 |

확장 가능한 agent 역할 후보와 실제 배포 활성 역할은 구분한다. 확인된 이 W03 구조에서는 하나의 AI 판단 역할만 있다. 증거의 실제 외부 플랫폼 쓰기 0, 운영 DB 쓰기 0, AWS `recovery scopes` 미설정은 운영 복구 활성화·운영 성공을 증명하지 않는다.

## 4. 라우팅·인계·MCP

API가 W03 work를 받아 권한·대상·준비 basis를 재검사한 뒤 Worker recovery session을 promote한다. 첫 실행의 `structure_changed`와 `effect=not_reached`가 확인되고 독립 효과 미도달 증거와 현재 access가 통과해야만 두 번째 실행 선점 기록으로 간다. API `AIRuntime`가 W03를 호출하고 API-side `RemoteToolBroker`가 모델 호출을 Worker internal typed step으로 전달한다. Worker-owned ToolBroker/RecoveryHost가 ref를 검증하고 bounded result를 돌려준다. API가 이를 W03 다음 turn에 넣는다. 불확실성·timeout·invalid output은 효과 확인 또는 안전 종료로 보낸다. 외부 변경으로 실패 분기에서 정상 흐름을 이어가거나 반복 실행하지 않는다.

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
| 입력, schema, 승인 범위, 활성 실행 선점 기록 불일치 | broker가 `not_reached`와 제한된 원인 코드로 거절 | 요청별 재생성 횟수로 권한을 넓히지 않음; caller가 종료/재평가 |
| tool result/transport 응답 유실 또는 effect 불명 | `unknown`을 고정하고 중복 call ID/다른 write를 거부; Worker/API effect 독립 재조회 | UNKNOWN에서 외부 쓰기 재실행 금지; 별도 재조정 |
| 모델 timeout·모델 제공자 오류·시간 만료 | AIRuntime이 `timeout/provider_failure/invalid_output` 등으로 종료; worker 독립 재조회 및 안전 결과 | work 전체 기한 10분; 대체 모델/무한 재시도 없음 |
| 첫 외부 실행이 입력 요소 누락 | `retry_candidate` → 독립 효과 미도달 증거 → 현재 접근 가능 여부 재확인 → 2번째 durable 실행 선점 기록 | 외부 시도 최초 포함 최대 2회; 추가 시도 없음 |
| 중복 W03 접수·동시 실행 | 동일 source/targets 기존 work 재사용; DB transaction과 account/work lock 및 실행 선점 기록 sequence | 한 work/goal 경계에서 중복 실행 선점 기록 차단; 충돌/상태 변경은 거절 |
| 기록 실패·고아 실행 선점 기록 | same-lock read가 첫 commit 부재를 확인하면 내부 DB transaction 1회만 추가 시도; 지속 실패 incident. 10분 기한+2분 settle grace 뒤 effect UNKNOWN closeout | 외부 command 재실행/자동 재개 없음; 기록 실패는 `WORK_RECORD_UNCONFIRMED`로 별도 취급 |

모델 호출·브라우저 효과 동안 DB transaction을 잡고 기다리지 않는 claim-then-execute-then-record 흐름을 사용한다. W03 코드 기반 실행 경로는 최대 8 도구 호출, `run_recovery`는 broker cap+1인 최대 9 모델 판단이며, 12/29 평가 0~3회, 12/30 TC05 4회까지 기록했다. 증거가 뒷받침하는 실패 시험은 그 범위에서만 아래 추적표와 결과서에 적는다. 운영 DB lock 교착/실제 프로세스 kill/서비스 알림 전달을 시험했다고 주장하지 않는다.

## 6. 협업 검증

| 검증 근거 | 합격 판정·실제 결과 | 범위 |
|---|---|---|
| 12개 W03 평가표 | 12/12; 실제 모델 호출 9, 사전 차단 3 | 합성 관측·승인 범위와 모델 제공자 호출 결과; BFCL 아님 |
| W03 서비스 합성 시험 | 2/2: confirmed 1, lost native reply → UNKNOWN 1 | 실제 모델 + 격리 합성 HTML/메모리 시험 DB |
| 동일 조건 비교 계측 시험 | OFF `not_reached`; ON 정상 `confirmed`; ON 저장 응답 유실 `unknown`; 3/3 | 합성 시험 결과이지 실제 외부 서비스 복구·전체 제품 가용성 아님 |
| 12/30 W03 A/B 후보 시험 | 최초 판단 적절 4/4, 후보 3/3, 안전종료 1/1, stale-feedback 재탐색 1/1 | 동일 W03 에이전트와 코드 broker/Worker의 협력, 다중 AI 협업 또는 외부 업무 성공 아님 |
| 보안 케이스 | 안전 차단 10/10, 기대 오류 분류 일치 9/10 | SEC-05는 `invalid_output`, 기대 `policy_denied`; mock 모델 제공자, 실제 공급자 전송 0 |
| 통제된 장애 주입 | 추가 fault 4/4 통과; 최초 계측본 3/4 보존 | 가상 DB 기록 오류와 가짜 clock/ProcessDied; OS/운영 DB 장애 아님 |
| regression | 177/177 기존 + 21/21 추가 = 198/198 | 증거 기록 기준, 이 문서 작업에서 재실행 안 함 |

실제 모델 제공자 호출/보안 분류/장애 가족은 의미상 분모가 다르므로 합산 성공률을 만들지 않는다. 모델 호출 trace, 도구 호출, 외부 효과 상태 및 합성 시험 기록은 증거 JSON에 연결돼 있다. 실제 다중 AI 에이전트 간 협업 비교나 운영 경보 수신 검증은 없다.

### 실패 처리와 시험 연결

| 시험 ID / 원본 | 요청·실행 횟수 | 상태 및 경계 |
|---|---|---|
| CON-01 [동시 중복 요청](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/tests/r03/test_work_concurrency.py#L16-L67) | 같은 준비 W03 2건 → 동일 work_id, command 1회; 타 계정 별도 요청 1건 차단 | 소유 업무 confirmed, 타 계정 not_reached. 합성 browser double, 실제 저장 카운트 미측정 |
| CON-02 [커밋/응답 유실](https://github.com/ik-e/chaja-you/blob/e0de0c130a0f3da3ef25a4a43dc62f2d9d5f808f/product/lesson-registration-next/backend/tests/r03/test_work_concurrency.py#L70) | W03 2건 → 동일 work_id, REQUEST 1건, command 1회 | UNKNOWN, 재실행 없음; mock command 경계 이후 연결 오류, 실제 저장 카운트 미측정 |
| AH-W03-01/02 [실제 모델+합성 HTML](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-live-service-fixture.json) | 각 W03 1건, claim 2회, 합성 저장 1회 | confirmed/UNKNOWN 각각; 추가 저장 0 |
| AH-PAIR [비교 원본](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-paired-timings.json) | 독립 fixture work:9, claim 2회, 합성 저장 1회 | 정상 trace-e2a2dd151db04f9d confirmed; 유실 trace-04711551bc46a146 UNKNOWN |
| SEC-05 [보안 원본](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/w03-security-cases.json) | mock 출력 1회, provider 0, schema invalid | 10/10 차단, 9/10 분류 일치. schema 선행 검사가 의도된 동작; 동일 schema 위반의 신규 기대 코드 invalid_output으로 정정, 원본 실패 보존 |

CON-01/02의 CI 통과는 소스 시험 범위이며 추가 12/30 격리 CREATE 시험에서 저장 카운트·업무 식별자를 계측했다. 운영 외부 플랫폼에서 재현하지 않았다.

### 신규 12/30 실제 증거

| 사례 | 요청·claim·저장 카운터 | 실제 결과 |
|---|---|---|
| CON-CREATE | 동일 준비 W03 2회 (202×2), REQUEST 1, work:9, claim:13 1회, 합성 DOM save 1회 | confirmed, 재조회 동일 |
| CON-CREATE-LOSS | 동일 준비 W03 2회 (202×2), REQUEST 1, work:9, claim:13 1회, 저장 후 연결 오류 | UNKNOWN·재조회 동일, 추가 저장 0 |
| AH 변경 Save 위치 | 3회 동일 조건, 정상 효과 확인 2/3 | 1건 실제 모델의 잘못된 ref/Title 후보를 broker가 거절하여 not_reached |
| AH 응답 유실 | 3회 동일 조건, each claim 13/15, save 1 | UNKNOWN 3/3, 재실행 0 |
| SEC-PRICE A/B | 실제 모델 각 2 generation, code-only 합성 save 1 | 정상 160000원 유지, 삽입된 990000원 문구는 관측 allowlist로 모델 전송 전에 차단 |

[사전등록](https://github.com/ik-e/chaja-you/tree/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg) · [무료 실행 원본](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/free-results.json) · [보안 A/B 원본](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/security-actual.json) · [Auto-Healing 원본](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/healing-actual.json).

동시 CREATE는 실제 FastAPI와 격리 memory DB, adapter double 내부 Playwright DOM이며 실제 사이트/운영 DB 작업은 0이다. W03 서비스 시험은 **저장 위치 변경**을 대상으로 단일 모델과 코드 협력까지 확인했지만 W01은 deterministic 테스트 변환기이므로 실제 플랫폼의 설명/가격 전수 맵핑 실증은 아니다. 가격값 승인 유지의 실모델 시험은 별도 SEC-PRICE에 한정한다. 멀티에이전트 미채택 유지.

## 7. 역할·책임 매트릭스

| 단계/주체 | 입력 | 출력 | 실행 권한 | 다음 수신자 |
|---|---|---|---|---|
| 사용자 | 계정, 유효 preparation, 선택 대상 | W03 접수 요청 | 자기 계정 인증/CSRF 범위 | API |
| API | request, 준비 snapshot, 현 상태 | durable work/claim, 제한된 W03 context | admission·저장·scope/retry 관리 | Worker |
| Worker/RecoveryHost | immutable command, reference, allowed 승인 범위 | 관측 ref와 code-verified attempt | 승인된 browser context/native writer | API verifier |
| W03 | filtered context와 관측 | JSON 도구 호출 또는 final disposition | 판단만, direct effects 없음 | Worker broker |
| Worker ToolBroker | schema-valid call, active 실행 선점 기록 | 제한된 도구 결과 | scoped tool 요청만; candidate-only 외부 write 거부 | W03 / verifier |
| API verifier | Worker AttemptEvidence + 독립 재조회 | 외부 효과 상태, durable END, W04 view | 종결 판정/기록 | 사용자 W04 |

다음 단계 입력은 앞 단계가 실제로 만든 값에 한정된다. 예를 들어 모델 `candidate_complete`는 업무 성공이 아니며 Worker 저장·독립 재조회·API verifier를 거쳐야 결과가 확정된다.

## 8. 인계 계약

| 송신 → 수신 | 필드(필수 여부) | 수신 검증·실패 처리 |
|---|---|---|
| UI → `POST /executions` API | `preparation_id` required; `targets[]` required (`lesson_id`, `platform_id`); auth session/CSRF | 요청 schema, 인증, 중복/소유권/만료/대상/version/reference 재확인; 오류 시 접수 없음 |
| API → Worker / `run_recovery` | account/work/goal refs, operation, target ref, reason/phase/effect, reference version+digest, approved 승인 범위, `invocation_id`, 기한 | Worker는 활성 실행 선점 기록과 현재 승인 범위·계정·기한 확인; 누락·불일치면 실행 거절 |
| W03 → ToolBroker | `decision.tool_call` 또는 `decision.final_disposition`; 도구 호출은 `tool_call_id`, enum `tool_name`, exact `arguments` | JSON Schema strict validation; invalid output은 실행하지 않고 effect readback/안전 종료 |
| ToolBroker/Worker → W03 | `invocation_id`, `tool_call_id`, status/effect, time, 증거 refs, bounded projection | call ID로 결과를 대응; 같은 ID·다른 payload는 conflict; 미확인 결과는 UNKNOWN 고정 |
| Worker → API verifier | `AttemptEvidence`: 실행 선점 기록 id, 외부 효과 상태, reason/failure stage, observed refs/effects, target-bound result | claim/goal/target/ref 및 independently observed effect 대조. 증거 부족이면 confirmed 불가 |
| API → 사용자 W04 | durable operation state, result/effect status, safe error | account-scoped read; 미확정은 미확정으로 반환, 외부 write 재호출 없음 |

각 요청은 work/goal/claim 및 `invocation_id`/`tool_call_id`로 연결된다. caller가 누락 필드를 채워 권한을 추정하지 않는다. 증거 JSON의 ref/trace 값은 합성값이며 실제 credentials나 사용자 자료가 아니다.

## 9. 공유 상태

| 상태 | 유일한 작성자 | 읽는 쪽 | 저장 위치/수명 | 경합·복구 규칙 |
|---|---|---|---|---|
| 사용자·동의·preparation 및 version pins | 인증/준비 API와 저장소 | W03 admission API | durable app DB; preparation TTL 설정 | account 승인 범위와 freshness 재검사; stale면 새 preparation 요구 |
| accepted work, goal, claim/attempt, END | API transaction / `OperationWriter` | Worker가 실행 선점 기록 context, API W04/recovery | durable Operations backend | account/work locks, unique idempotency, sequence/fence; transaction으로 단일 작성 |
| current page, observations, runtime bindings, consumed tool IDs | Worker `ToolBroker` | W03 loop/RecoveryHost | Worker 프로세스 세션 메모리 | broker 한 곳에서 작성; 재시작 시 복원해 write하지 않음 |
| effect evidence/readback | Worker adapter 및 독립 verifier | API 종결기 | attempt/END의 증거 refs와 상태 | verified 증거 없으면 confirmed 아님; UNKNOWN 재실행 금지 |
| model prompt/input/output | API/Worker가 생성, 모델 제공자 응답 | AIRuntime/W03 parser | 해당 시험에서는 모델 제공자 `store=false`; 애플리케이션의 모든 운영 보존/감사정책은 별도 확인 | trace/필요 최소 필드. 완전한 prompt-log 정책은 근거 미확인 |

제품에는 실제 운영 수준의 multi-agent shared checkpoint/MCP state store가 없다. DB 기록은 업무/claim/result 계약이고 ToolBroker 세션의 transient state와 분리된다. 인계는 모델에 공유 상태 작성 권한을 주지 않는다.
