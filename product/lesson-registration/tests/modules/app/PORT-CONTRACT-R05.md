# R03 ↔ R05 포트 계약 (실행에서 기록한 요청·응답)

R03 서버가 R05의 인증·실행·관측에 **실제로 넘기는 요청과 기대하는 응답**을 한 번의 실제 실행에서 기록해 생성한 문서입니다(`postgres/make_port_contract.py`). 값(id, 시각)은 실행마다 다릅니다. 기준은 R05가 ACK한 IF-05/06/08(`PLAN.md`)이며 R05 코드가 이 형태에 맞춰졌는지는 공동 시험에서 확인합니다.

R05 코드(`r05/product-remote`, `r05/product-kmong`)의 마지막 커밋은 11/25이고 이전 구조의 인터페이스(`RemoteRuntime.authenticate/execute`, 저장소를 받는 `ExecutionGateway`, `KmongAdapter` K1~K7)를 씁니다. 아래 세 포트는 그 위에 얹는 **얇은 겉면(facade)**이면 됩니다. 이름 대응은 시그니처만 보고 적은 추정이며 R05가 확정합니다:

| R03 포트 | R05 쪽에서 맞춰질 후보 |
|---|---|
| `runtime.open` / `runtime.verify` | `RemoteRuntime.authenticate`의 OPEN / FINISH |
| `executor.execute` | `KmongAdapter.run(gateway)`와 K1~K7 단계 실행 |
| `observer.observe` | `KmongAdapter.observe_goal`(읽기 전용 확인) |

## 1. 인증 `runtime`

### `open(request)` — 사람이 로그인할 화면을 연다(자격 증명은 R03이 받지 않음)

요청:
```json
{
  "scope": {
    "purpose": "WORK_GOAL",
    "work_id": "3a001f5d-cff2-4ca4-8356-5d94f57f35e3",
    "goal_id": "33fe00d0-bcd4-45e6-94b7-6a95ccea164f",
    "expected_selection_change_no": 2
  }
}
```
응답: 빈 객체 `{}` 면 됩니다. 예외는 OPEN 실패(R03이 그대로 오류로 돌려줌)입니다.

### `verify(request)` — 사람이 로그인을 마친 뒤 독립 확인

요청:
```json
{
  "access_id": "7052b065-e8ef-4ad8-ad4e-dc31555fdc81",
  "generation": 1,
  "platform_id": "PL01",
  "environment": "MOCK",
  "expected_account_id": "f338c0cb-0f20-4d2e-b601-a020aefa590e",
  "scope": {
    "goal_id": "33fe00d0-bcd4-45e6-94b7-6a95ccea164f",
    "purpose": "WORK_GOAL",
    "work_id": "3a001f5d-cff2-4ca4-8356-5d94f57f35e3",
    "operation": "REGISTER",
    "auth_phase": "HUMAN",
    "permission": "UNVERIFIED",
    "account_check": "UNVERIFIED",
    "grant_expires_at": "2026-12-03T11:29:13.708605+09:00",
    "selection_change_no": 2
  }
}
```
응답:
```json
{
  "outcome": "VERIFIED",
  "native_account_key": "native-1",
  "identity_evidence_id": "cf414697-eb30-47b2-a940-01a278469abd",
  "account_hint": "mo***",
  "session_usage": "USABLE",
  "permission": "GRANTED"
}
```

- `outcome`: `VERIFIED`, `BLOCKED`, `UNKNOWN`. 그 밖의 값은 R03이 거절합니다.
- `native_account_key`: 로그인된 크몽 계정의 안정 식별자. R03은 연결된 외부 계정(`expected_account_id`)의 키와 같을 때만 계정 일치로 인정합니다(다르면 BLOCKED).
- `permission`: `GRANTED`(이 목표를 실행할 권한 확인), `DENIED`, `NOT_APPLICABLE`. 쓰기 목표는 `GRANTED`만 실행됩니다. 계정이 맞아도 권한을 확인하지 못했으면 `GRANTED`를 주지 마세요(실행기 호출 없이 보류됩니다).
- `session_usage`: 실제로 쓸 수 있는 세션이 있으면 `USABLE`. 비밀(쿠키·토큰)은 응답에 넣지 않습니다.

### 세션 정리 보고(R05 → R03)

접근이 차단되거나 종료되면 R05가 정리 결과를 R03에 알립니다: `PgAuth.record_cleanup(owner, access_id, generation, outcome, evidence_id)`. `outcome`은 `PENDING`·`FAILED`·`UNKNOWN`·`DISPOSED`이고 **`DISPOSED`만 근거 ID가 필수이며 최종**입니다. 정리 보고는 차단을 풀지 못합니다. R05의 종료 응답 `{closed, cleanup, evidence_id}`가 이 값에 대응합니다.

## 2. 실행 `executor`

### `execute(request)`

요청(`permit_check`는 호출 가능한 함수):
```json
{
  "kind": "EFFECT",
  "environment": "MOCK",
  "platform_id": "PL01",
  "goal_key": "kmong.product",
  "operation": "REGISTER",
  "attempt_id": "c969638d-ff05-4211-94ff-bd345e20a95f",
  "access": {
    "access_id": "7052b065-e8ef-4ad8-ad4e-dc31555fdc81",
    "generation": 1
  },
  "frozen": {
    "intent": {
      "target": {
        "kind": "NEW",
        "path": "/p",
        "new_slot": "m"
      },
      "goal_key": "kmong.product",
      "operation": "REGISTER",
      "platform_id": "PL01",
      "external_account_id": "f338c0cb-0f20-4d2e-b601-a020aefa590e"
    },
    "scope_digest": "1b0bf4c3c6316843bbe58c89781c5e63804cc31294972fbf810ff90228b8a63d",
    "values": [],
    "effects": [],
    "prepared_values": null,
    "answers": {
      "platform.category": {
        "value": "music",
        "presence": "VALUE"
      }
    }
  },
  "permit_check": "<callable>"
}
```
응답(실행 보고):
```json
{
  "attempted": true,
  "outcome": "RETURNED",
  "evidence_ref": "mock-c969638d-ff05-4211-94ff-bd345e20a95f"
}
```

- **전송 직전에 `request['permit_check']()`를 호출하세요.** 예외(`AUTH_REQUIRED`, `PERMISSION_DENIED`)가 나면 **보내지 말고** `{"attempted": false, "outcome": "NOT_REACHED"}`를 반환합니다. 그러면 R03이 시도 없음(`NOT_ATTEMPTED`)으로 기록해 "미도달" 판정이 가능합니다. 통과한 뒤의 철회는 이미 나간 효과로 보고 불명으로 둡니다.
- 보냈다면 `attempted: true`와 `outcome`(`RETURNED`·`ERROR`·`UNKNOWN`), 선택적으로 `evidence_ref`.
- 응답이 없거나 예외·시간 초과면 R03은 **시도 불명(UNKNOWN)** 으로 처리하고 **자동으로 다시 실행하지 않습니다.**
- `attempt_id`는 한 목표의 한 번의 시도입니다. 같은 `attempt_id`로 두 번 보내지 마세요(R03도 같은 목표를 두 번 선점하지 않습니다).
- `frozen`은 강사가 승인한 값으로 고정된 입력입니다. 여기에 없는 값을 만들어 넣지 마세요. `kind=READ`면 조회만 하고 변경 요청을 보내지 않습니다.

## 3. 관측 `observer` (접수의 독립 확인, 읽기 전용)

### `observe(request)`

요청:
```json
{
  "environment": "MOCK",
  "platform_id": "PL01",
  "goal_key": "kmong.product",
  "operation": "REGISTER",
  "attempt_id": "c969638d-ff05-4211-94ff-bd345e20a95f",
  "access": {
    "access_id": "7052b065-e8ef-4ad8-ad4e-dc31555fdc81",
    "generation": 1
  },
  "expected": {
    "prepared_values": null
  }
}
```
응답:
```json
{
  "query_outcome": "RETURNED",
  "native_target": {
    "kind": "PRODUCT",
    "native_object_key": "mock-c969638d"
  },
  "facts": [
    {
      "field_key": "obs.submission",
      "path": "/submission",
      "verdict": "PRESENT",
      "value": "SUBMITTED",
      "anchor_ref": "7bff8afd-a26f-4be9-950b-38309012e5a5",
      "source": {
        "kind": "MOCK",
        "environment": "MOCK",
        "revision": "mock-observer-1"
      }
    },
    {
      "field_key": "obs.title",
      "path": "/title",
      "verdict": "PRESENT",
      "value": "모의 상품",
      "anchor_ref": "6828ec30-f9c3-4b33-ab41-2e9ae56fb9bd",
      "source": {
        "kind": "MOCK",
        "environment": "MOCK",
        "revision": "mock-observer-1"
      }
    },
    {
      "field_key": "obs.native_id",
      "path": "/native_id",
      "verdict": "PRESENT",
      "value": "mock-c969638d",
      "anchor_ref": "b9038983-a603-4f8c-bb99-592ddeb77e4a",
      "source": {
        "kind": "MOCK",
        "environment": "MOCK",
        "revision": "mock-observer-1"
      }
    }
  ],
  "evidence_refs": [
    "9bda0cd8-840e-4dd2-a0b7-4a12e1bc2f35"
  ]
}
```

- **읽기 전용**입니다. 어떤 값도 바꾸거나 다시 제출하지 않고, 비밀을 응답에 넣지 않습니다.
- `native_target`: 관측한 상품을 가리키는 정확한 식별 정보. 없으면 R03은 이 관측으로 확정하지 않습니다(`TARGET_NOT_IDENTIFIED`).
- `facts`: `obs.*` 사실 목록. 크몽 접수는 `obs.submission = SUBMITTED`(PRESENT)입니다. 각 사실에 UUID `anchor_ref`가 있어야 합니다. 접수는 승인·심사·공개와 다릅니다(`obs.review`·`obs.visibility`는 별개 사실).
- `evidence_refs`: 근거 UUID 목록. 비어 있으면 확정하지 않습니다(`EVIDENCE_INSUFFICIENT`).
- 접수가 안 보이거나(`NOT_SUBMITTED`·누락) 조회가 실패(`BLOCKED`·`ERROR`)하면 R03은 **불명**으로 두고 실패로 단정하지 않으며 자동 재제출하지 않습니다. 한 번 안 보인다고 일어나지 않았다는 증거는 아니기 때문입니다.
- 승인한 제목과 관측한 제목이 다르면 불명(`DISPUTED`)입니다.

## 4. 시험

R03 쪽은 이 형태를 가짜 포트로 모두 시험했습니다(`test_exec`, `test_agreements`, `test_rule_evaluator`). 실제 R05 코드로 같은 시험을 통과시키는 것이 공동 검증입니다. 필요한 입력·출력이 바뀌면 이 문서를 다시 생성합니다.
