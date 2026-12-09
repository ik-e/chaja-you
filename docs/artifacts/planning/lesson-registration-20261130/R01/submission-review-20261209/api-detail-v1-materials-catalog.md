# 기존 v1 API 상세 명세 — materials-catalog

기존 RB03 **설계 계약**의 상세 전개. 신규 v2 정책이나 실제 구현 전체의 확정 명세가 아니다. https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json의 정확한 타입 정의 및 https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json의 경로별 guard·트랜잭션을 따른다. 실제 구현 경로 존재는 별개로 표시하며 일치 시험을 뜻하지 않는다. 요청 헤더/상태·타임아웃은 [공통 규칙 및 구현 경계](./api-detail-index.md) 참조. JSON은 합성 구조 예시이고 실제 권한·정상 업무 성공을 의미하지 않는다. 경로/쿼리 값의 JSON 표시는 파라미터 집합이며 HTTP body가 아니다.

## A14 POST /v1/materials

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨 자료 확보 및 필요한 권리 확인 |
| 요구/사용 화면 | US09, US06 / UI04 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | multipart manifest + exact binary parts for ACQUIRE; metadata-only manifest for CONFIRM_RIGHTS |
| 성공 상태 | 200, 201, 202 |
| 트랜잭션 | TX01B |
| 전환 | CHANGE; 기존 자료 업로드/권리 확인 유지, 임시 업로드 refs와 최초 저장/immutable asset 연결, key 의무 재검토. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`MaterialManifest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).operation | 필수 | 조건/분기 | `{"const":"ACQUIRE"}` |
| $ (oneOf 1).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 1).parts | 필수 | array | `{"type":"array","minItems":1}` |
| $ (oneOf 1).parts[] | 요소 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).operation | 필수 | 조건/분기 | `{"const":"CONFIRM_RIGHTS"}` |
| $ (oneOf 2).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 2).material_id | 필수 | 참조 UUID | `{}` |
| $ (oneOf 2).rights_confirmed | 필수 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "operation": {
          "const": "ACQUIRE"
        },
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        },
        "parts": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "part_name": {
                "type": "string",
                "pattern": "^[A-Za-z0-9_-]{1,64}$"
              },
              "media_type": {
                "type": "string",
                "minLength": 1
              },
              "rights_confirmed": {
                "type": "boolean"
              }
            },
            "required": [
              "part_name",
              "media_type"
            ],
            "additionalProperties": false
          },
          "minItems": 1
        }
      },
      "required": [
        "operation",
        "request_key",
        "parts"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "operation": {
          "const": "CONFIRM_RIGHTS"
        },
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        },
        "material_id": {
          "$ref": "#/$defs/UUID"
        },
        "rights_confirmed": {
          "type": "boolean"
        }
      },
      "required": [
        "operation",
        "request_key",
        "material_id",
        "rights_confirmed"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "operation": "ACQUIRE",
  "request_key": "MOCK",
  "parts": [
    {
      "part_name": "PL01",
      "media_type": "/title"
    }
  ]
}
```

### 정상 응답

**`MaterialCommandResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.receipt | 필수 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $.receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $.current_materials | 선택 | 참조 MaterialList | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]}}},"else":{"not":{"required":["current_materials"]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "receipt": {
      "oneOf": [
        {
          "allOf": [
            {
              "$ref": "#/$defs/ScopedReceipt"
            },
            {
              "properties": {
                "kind": {
                  "enum": [
                    "MATERIAL_ACQUIRE",
                    "MATERIAL_RIGHTS_CHECK"
                  ]
                }
              }
            }
          ]
        },
        {
          "$ref": "#/$defs/Pending"
        }
      ]
    },
    "current_materials": {
      "$ref": "#/$defs/MaterialList"
    }
  },
  "required": [
    "receipt"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "receipt": {
            "properties": {
              "state": {
                "const": "COMMITTED"
              }
            },
            "required": [
              "state"
            ]
          }
        }
      },
      "else": {
        "not": {
          "required": [
            "current_materials"
          ]
        }
      }
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "receipt": {
    "command_id": "550e8400-e29b-41d4-a716-446655440000",
    "state": "RESERVED"
  }
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner; verify bytes/type/rights; immutable reference; no independent raw source copy; removing reference does not imply asset purge; rights_state separately verified, do not infer CONFIRMED from client boolean; media types/limits follow verified target rules, no provider actual support assumed.; reject invalid zero-byte material.; U04: multipart ACQUIRE or metadata-only CONFIRM_RIGHTS (same route, no reupload for rights). Exact owner + operation/request_key, manifest/parts bijection, distinct synthetic part_names, verified positive bytes/MIME/digest/internal custody and safe staged durable bytes before committing AVAILABLE material rows and immutable receipt together. Entire submitted acquisition batch DB-committed or not; per-file separate requests allowed. No cross-storage atomicity assertion. rights_confirmed is optional user assertion for acquire, required explicit answer for rights check; actual verified scoped internal-use evidence needed for CONFIRMED; unknown remains NEEDS_CONFIRMATION, no implicit publication or attachment. CONFIRM_RIGHTS exact owned AVAILABLE material only; no binary parts. Existing command_records MATERIAL_ACQUIRE/MATERIAL_RIGHTS_CHECK and A15 lookup; exact digest replay before writes; current material list separate, prior receipt preserved after later rights changes/disposal; no blind replay or duplicate bytes/refs. No secret/raw content in receipt.; U13: Same owner/exact resource conflict check against confirmed RESERVED retirement/unlink and current lifecycle before any conflicting copy/reference write or acquisition; no new refs to RETIRING/DISPOSED material; no blanket block of unrelated scope, immutable receipt replay remains separately authorized.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A15 GET /v1/commands/{kind}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 내부 명령 결과 확인 |
| 요구/사용 화면 | US10, US12, US14, US20, US30, US45, US27, US09, US13, US22, US23, US24, US25, US26, US16, US21, US17, US19, US29 / UI04, UI05, UI07, UIX02, UIX03, UI08, UIX01, UI03, UI06 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200, 202, 410 |
| 트랜잭션 | read |
| 전환 | CHANGE; 기존 kind/key lookup 호환 유지; 신규 operation ID/선택 기능별 ref 조회 대체 후보. 동일 저장을 재수행하지 않음. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A15Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.kind | 필수 | 참조 CommandKind | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "kind": {
      "$ref": "#/$defs/CommandKind"
    }
  },
  "required": [
    "kind"
  ],
  "additionalProperties": false,
  "description": "A15 HTTP path only: exact supported command kind."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "kind": "LATEST_COMMIT"
}
```

### 쿼리

**`A15Query`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "request_key"
  ],
  "additionalProperties": false,
  "description": "A15 required single query parameter; decode UTF-8 percent-encoded form exactly once, without normalization. Validate combined A15Request before lookup."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example"
}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`CommandResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 3) | 분기 | 참조 ExpiredReceipt | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "$ref": "#/$defs/ScopedReceipt"
    },
    {
      "$ref": "#/$defs/Pending"
    },
    {
      "$ref": "#/$defs/ExpiredReceipt"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "kind": "WORK_CREATE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-09T00:00:00Z",
  "evidence_id": "550e8400-e29b-41d4-a716-446655440000",
  "work_id": "550e8400-e29b-41d4-a716-446655440000",
  "selection_change_no": 0
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

404 not proof of no commit; reserved 202; expiry independent of cleanup; 410 no lesson_id; no external query or reexecution; same immutable WORK_ACCEPT decision and WORK_CREATE/EDIT receipt, no current progress snapshot or auth grant persisted.; U02-04: ACCOUNT_SETTINGS_UPDATE receipt only exact current OWN owner; separate A05 current account projection; no reexecution or inferred current setting.; U03-04 DRAFT_SAVE exact owner/kind/save_token receipt; current DRAFT independently A10. Prior result retained while unresolved/needed; lookup/replay never recreates deleted lesson, expired/missing not proof of no effect.; U04: MATERIAL_ACQUIRE/MATERIAL_RIGHTS_CHECK exact OWNER command result; current material/rights state independent; no blob read, upload or reexecution.; U05: DRAFT_DISCARD lookup same immutable receipt. For storage commands confirmed success vs verified rejection vs FAILED_NO_COMMIT vs NO_COMMIT_PROVEN separate; RESERVED only unresolved reservation, 404/410/failed read not no-effect proof. Exact owner/key and kind; no reexecution; current A09/A10 independent. No expired/unresolved record falsely authorizes new write.; U06: AUTH_OPEN/FINISH/REFRESH/CLOSE exact immutable access_id/generation command result; W03 STATUS current view separately. Never grant/provider call/reexecution; replay/expiry not current authority.; U07: ACCOUNT_LINK/TARGET_DISCOVERY/TARGET_LINK immutable result lookup; A19/A18 current relations and A22 original authorized discovery projection separate; no query/effect replay or fake result when proof not available.; U10: WORK_ACCEPT evaluated zero/partial/full immutable decision partition; command-level rejection separate and no partition; 202/404/410/delivery failure not no-effect proof. No current status or new execution on replay.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; U14: Command processing/immutable receipt independent of RESPONSE delivery and operations incident; no unresolved expiry or inferred no commit from 404/410/read error; exact key replay only, no cross-scope key or provider IO.; CP-11/12: active verified OWN owner may access exact retained prior accepted work/result/evidence or original receipt linked to a DELETING/DELETED lesson until applicable retention ends; do not rehydrate active lesson, grant new mutation, or allow post-account-retirement ordinary access. Missing/expired evidence explicit, not no effect.; Exact shared nonblank Unicode scalar key, no NUL, 64/256 bounds, reversible transport, no normalization; invalid before reservation. RB-R03-001: GET /v1/commands/{kind}?request_key=...; client encodes the single query value as UTF-8 (literal plus as %2B; literal percent as %25). Gateway rejects missing, repeated, unexpected or malformed query parameters and invalid UTF-8; decode once, no second decoding, trim, case folding or Unicode normalization. Validate A15Path and A15Query, then the combined A15Request (including DRAFT_SAVE 64 vs other kinds 256) before exact scoped lookup. Invalid requests use existing Problem contract; no reservation, write, external I/O, grant or command execution. A15 confirms internal receipt only, not external effect or current saved value. Actual HTTP/proxy round trip and duplicate execution blocking remain acceptance tests.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A16 GET /v1/platforms

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 플랫폼별 지원 업무 및 제약 조회 |
| 요구/사용 화면 | US15, US16, US44, US41 / UI05, UI06, UI07 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 플랫폼 지원 조회 목적 유지. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

**`CapabilityQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.platform_id | 선택 | 참조 Platform | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "$ref": "#/$defs/Platform"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`CapabilityList`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | array | `{"type":"array","minItems":0}` |
| $[] | 요소 | 참조 CapabilityView | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "array",
  "items": {
    "$ref": "#/$defs/CapabilityView"
  },
  "minItems": 0
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
[]
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

pinned rule registry; capability/support/allowance/permission separate; all actual goals HOLD; guide may be included if verified; verified guide only, source rule/procedure and unverified scope explicit; guide not completed effect or permission.; U08: generic catalog projection exact registry goal/operation/scope, rule_ref, separate feature evidence/support/system delegation and permission, verified prerequisite labels and explicit unverified scope/reason. Permission HOLD unless verified permission-free public READ; no individual GRANTED/DENIED. Known guide only, no unverified steps; no provider poll or authority, actual gates HOLD.; EX-03: exact candidate registry index in external_contract_integration, 34+8 all HOLD, no per-goal runtime permission inferred from function existence or guide.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A17 GET /v1/lessons/{lesson_id}/work-summary

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨별 업무 결과 요약 |
| 요구/사용 화면 | US37, US38, US39, US41, US43, US30, US45 / UI03, UI06, UI07 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 작업/반영 summary는 필요한 기록/현재 상태에서 도출. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A17Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`LessonGoalSummaryQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.limit | 선택 | integer | `{"type":"integer","minimum":1,"maximum":100}` |
| $.cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.environment | 선택 | 참조 Environment | `{"default":"ACTUAL"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "limit": {
      "type": "integer",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    },
    "environment": {
      "$ref": "#/$defs/Environment",
      "default": "ACTUAL"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`GoalSummary`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.accepted_count | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.running_count | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.terminal_count | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.not_accepted_count | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.all_accepted_terminal | 필수 | boolean | `{"type":"boolean"}` |
| $.verdict_counts | 필수 | object | `{"type":"object","additionalProperties":false}` |
| $.verdict_counts.confirmed | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.verdict_counts.failed | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.verdict_counts.unknown | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.verdict_counts.not_reached | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.items | 필수 | array | `{"type":"array","minItems":0}` |
| $.items[] | 요소 | 참조 GoalItem | `{}` |
| $.next_cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.scope_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $.environment | 필수 | 참조 Environment | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"accepted_count":{"const":0}}},"then":{"properties":{"running_count":{"const":0},"terminal_count":{"const":0},"all_accepted_terminal":{"const":false},"verdict_counts":{"properties":{"confirmed":{"const":0},"failed":{"const":0},"unknown":{"const":0},"not_reached":{"const":0}}}}}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"accepted_count":{"minimum":1},"running_count":{"const":0}},"required":["accepted_count","running_count"]},"then":{"properties":{"all_accepted_terminal":{"const":true},"terminal_count":{"minimum":1}}},"else":{"properties":{"all_accepted_terminal":{"const":false}}}}` |
| $ (allOf 3) | 분기 | 조건/분기 | `{"if":{"properties":{"terminal_count":{"const":0}},"required":["terminal_count"]},"then":{"properties":{"verdict_counts":{"properties":{"confirmed":{"const":0},"failed":{"const":0},"unknown":{"const":0},"not_reached":{"const":0}}}}},"else":{"properties":{"verdict_counts":{"anyOf":[{"properties":{"confirmed":{"minimum":1}},"required":["confirmed"]},{"properties":{"failed":{"minimum":1}},"required":["failed"]},{"properties":{"unknown":{"minimum":1}},"required":["unknown"]},{"properties":{"not_reached":{"minimum":1}},"required":["not_reached"]}]}}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "accepted_count": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "running_count": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "terminal_count": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "not_accepted_count": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "all_accepted_terminal": {
      "type": "boolean"
    },
    "verdict_counts": {
      "type": "object",
      "properties": {
        "confirmed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        },
        "failed": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        },
        "unknown": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        },
        "not_reached": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "confirmed",
        "failed",
        "unknown",
        "not_reached"
      ],
      "additionalProperties": false
    },
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/GoalItem"
      },
      "minItems": 0
    },
    "next_cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    },
    "scope_ref": {
      "type": "string",
      "minLength": 1
    },
    "environment": {
      "$ref": "#/$defs/Environment"
    }
  },
  "required": [
    "accepted_count",
    "running_count",
    "terminal_count",
    "not_accepted_count",
    "all_accepted_terminal",
    "verdict_counts",
    "items",
    "scope_ref",
    "environment"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "accepted_count": {
            "const": 0
          }
        }
      },
      "then": {
        "properties": {
          "running_count": {
            "const": 0
          },
          "terminal_count": {
            "const": 0
          },
          "all_accepted_terminal": {
            "const": false
          },
          "verdict_counts": {
            "properties": {
              "confirmed": {
                "const": 0
              },
              "failed": {
                "const": 0
              },
              "unknown": {
                "const": 0
              },
              "not_reached": {
                "const": 0
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "accepted_count": {
            "minimum": 1
          },
          "running_count": {
            "const": 0
          }
        },
        "required": [
          "accepted_count",
          "running_count"
        ]
      },
      "then": {
        "properties": {
          "all_accepted_terminal": {
            "const": true
          },
          "terminal_count": {
            "minimum": 1
          }
        }
      },
      "else": {
        "properties": {
          "all_accepted_terminal": {
            "const": false
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "terminal_count": {
            "const": 0
          }
        },
        "required": [
          "terminal_count"
        ]
      },
      "then": {
        "properties": {
          "verdict_counts": {
            "properties": {
              "confirmed": {
                "const": 0
              },
              "failed": {
                "const": 0
              },
              "unknown": {
                "const": 0
              },
              "not_reached": {
                "const": 0
              }
            }
          }
        }
      },
      "else": {
        "properties": {
          "verdict_counts": {
            "anyOf": [
              {
                "properties": {
                  "confirmed": {
                    "minimum": 1
                  }
                },
                "required": [
                  "confirmed"
                ]
              },
              {
                "properties": {
                  "failed": {
                    "minimum": 1
                  }
                },
                "required": [
                  "failed"
                ]
              },
              {
                "properties": {
                  "unknown": {
                    "minimum": 1
                  }
                },
                "required": [
                  "unknown"
                ]
              },
              {
                "properties": {
                  "not_reached": {
                    "minimum": 1
                  }
                },
                "required": [
                  "not_reached"
                ]
              }
            ]
          }
        }
      }
    }
  ],
  "description": "U12; U12: Full exact authorized population before page; accepted=running+terminal, terminal=sum verdicts; not accepted separate; all_accepted_terminal iff accepted>0 && running=0; exact unique work/goal.; SC-02: Enforce expressible zero/nonzero and all_accepted_terminal conditions; exact accepted=running+terminal, terminal=sum verdicts and complete population are gateway checks, not schema arithmetic."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "accepted_count": 0,
  "running_count": 0,
  "terminal_count": 0,
  "not_accepted_count": 0,
  "all_accepted_terminal": false,
  "verdict_counts": {
    "confirmed": 0,
    "failed": 0,
    "unknown": 0,
    "not_reached": 0
  },
  "items": [],
  "scope_ref": "/title",
  "environment": "MOCK",
  "next_cursor": "2026-12-09T00:00:00Z"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

FC03 complete declared scope, ended accepted counts only; failed/unknown/not_reached separate; no aggregate table.; summary scope_ref binds full declared population, page items next_cursor separate; no full work list per row.; U10: aggregate accepted/terminal goal counts only, unaccepted not outcome; evaluated acceptance receipt partition is requested subset, not aggregate current status. Cross-work grouping UI only.; U12: Unique accepted (work_id,goal_id) full declared owned scope before page; terminal=confirmed+failed+unknown+not_reached, accepted=terminal+running, not_accepted separate, all_accepted_terminal iff accepted>0 and running=0. Partial effects not extra goals; independent user-opportunity metrics.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; CP-11/12: active verified OWN owner may access exact retained prior accepted work/result/evidence or original receipt linked to a DELETING/DELETED lesson until applicable retention ends; do not rehydrate active lesson, grant new mutation, or allow post-account-retirement ordinary access. Missing/expired evidence explicit, not no effect.; Retired lesson summary only if exact declared accepted population can be verified from retained records; if incomplete/unavailable, return safe typed Problem and history partial/unavailable, never fabricated zero or full counts.; RC-03: derive complete unique accepted work/goal population from persisted exact owner+lesson linkage, including retained prior accepted work after logical DELETED if authorized. Missing/unwired source or incomplete population is typed unavailable/Problem, never injected empty success. No separate aggregate table; current revision need not be available to read retained results.; RB009 exact owner/lesson/environment before paging; omitted ACTUAL, explicit MOCK; response and scope_ref/cursor bind effective environment; no mixed counts.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A18 GET /v1/lessons/{lesson_id}/applied

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨별 마지막 독립 확인값 |
| 요구/사용 화면 | US07, US39, US40, US25, US28 / UI03, UI07, UIX04, UI05, UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 확인 시점 사실/대상, 현재 확인과 과거 사실 구별. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A18Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`AppliedQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.include_evidence | 선택 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "include_evidence": {
      "type": "boolean"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`AppliedProjectionV09`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |
| $.latest_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.targets | 필수 | array | `{"type":"array","minItems":0}` |
| $.targets[] | 요소 | 참조 AppliedTargetViewV09 | `{}` |
| $.has_applied | 필수 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "latest_revision": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "targets": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/AppliedTargetViewV09"
      },
      "minItems": 0
    },
    "has_applied": {
      "type": "boolean"
    }
  },
  "required": [
    "lesson_id",
    "latest_revision",
    "targets",
    "has_applied"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "latest_revision": 0,
  "targets": [],
  "has_applied": true
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

FC03/05 exact binding/field/time and advisory only; no automatic fanout or provider read.; preserve historical last-confirmed values on unavailable account; do not imply fresh access or current provider state.; current bindings independently listed even without facts, exact account link state and binding token, no external read.; U03-02: has_applied from actual APPLIED logical presence in same read; targets may contain linked bindings with zero qualified facts; not external query outcome. U12 verifies exact facts.; U07: exact owned ACTIVE lesson binding scope/class derived from current relation even no APPLIED; exclusive from exact lesson_id, shared from its LINKED shared_target_links entry/token/scope. Current account link separate; no external existence or permission inference. No unrelated target disclosure.; U12: Read exact current per-lesson binding and APPLIED fact anchor_ref -> immutable QUALIFICATION -> OBSERVATION -> QUERY. confirmed_at verified observation time; source from exact evidence. If anchor missing/unqualified do not fabricate confirmation; explicit evidence-integrity issue. Last status query attempt metadata never per-field freshness; show last-confirmed vs current unverified unless exact scoped proof, use A32. No shared fanout/provider read; account unlink alone preserves existing last confirmation.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; CP-11/12: current APPLIED view is ACTIVE only; after retirement show needed historical independently confirmed values via retained W05/A25 evidence for exact work/target, never recreate an active binding or APPLIED.; R02 TASK-060: same lesson/platform/kind can have multiple exact target IDs. Owner+account+target+binding+field independent; qualified observation only for that target, price and original field-level anchor protected on submission-only observation.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A19 GET /v1/external-accounts

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정의 외부 연결 목록 |
| 요구/사용 화면 | US23, US46 / UI03, UI05, UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 외부 연결 목록/정확 계정과 비밀 없는 접근 view; 단일 위치 ref와 관계 구별. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

**`ExternalAccountQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.limit | 선택 | integer | `{"type":"integer","minimum":1,"maximum":100}` |
| $.cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.platform_id | 선택 | 참조 Platform | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "limit": {
      "type": "integer",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    },
    "platform_id": {
      "$ref": "#/$defs/Platform"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`ExternalAccountList`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.items | 필수 | array | `{"type":"array","minItems":0}` |
| $.items[] | 요소 | 참조 ExternalAccountView | `{}` |
| $.next_cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ExternalAccountView"
      },
      "minItems": 0
    },
    "next_cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    }
  },
  "required": [
    "items"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "items": []
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

internal stored verified identity/link state only, no new login; U07: exact current OWN owner, stored link state and qualified safe account hint only; owner/filter/order-bound cursor, failed read != empty. Optional current access exact scope only, absent projection unknown, not proof of no session; no external login, aggregate work permission or provider I/O.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A20 POST /v1/external-accounts

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 검증된 외부 계정 연결 |
| 요구/사용 화면 | US23, US46 / UI05, UI08, UIX01 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 201, 202 |
| 트랜잭션 | TX03A |
| 전환 | CHANGE; 실제 검증 계정/동의/현재 관계, key 의무 재검토. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`LinkAccountRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.identity_scope | 필수 | 참조 IdentityScope | `{}` |
| $.approved | 필수 | 조건/분기 | `{"const":true}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    },
    "identity_scope": {
      "$ref": "#/$defs/IdentityScope"
    },
    "approved": {
      "const": true
    }
  },
  "required": [
    "request_key",
    "identity_scope",
    "approved"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example",
  "identity_scope": {
    "access_id": "550e8400-e29b-41d4-a716-446655440000",
    "generation": 1,
    "identity_evidence_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  "approved": true
}
```

### 정상 응답

**`LinkAccountResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"ACCOUNT_LINK"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "ACCOUNT_LINK"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner, exact verified identity and current permission to link; session != relation; duplicate account binding protection; actual external prerequisites HOLD; ACCOUNT_LINK receipt before stale validation; current access/work/link projections separate.; U06: exact identity_evidence_id may precede linked account; N07 confirmation is user intent, A20 explicit approved exact proof and current permitted scope; no management permission from link itself.; U07: exact independently qualified account identity proof from current allowed access scope, canonical platform/env/namespace/native key; lock canonical identity across owners and protect unresolved old claim/effect; existing row reused, no duplicate relationship/transfer. Existing single active owner constraint remains candidate pending direct agreement; foreign conflicts non-disclosing. Receipt current A19 separate, no session/target/approval.; U13: Reconnection is new explicit current verified identity/permission and fresh link scope; confirmed conflicting retirement/unlink reservation or inactive owner/lesson blocks new binding, global unresolved prior canonical claims preserved. Same active relation no rotation; actual new binding incarnation gets new token. Actual account access_restriction cleared only on independent current safety evidence, not link. Never restore old APPLIED or old session.

기존 `ACCOUNT_LINK` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A21 POST /v1/external-accounts/{account_id}/disconnection

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 계정 연결 해제 |
| 요구/사용 화면 | US46, US47 / UI08, UIX03, UI03, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX05A |
| 전환 | CHANGE; 정확 연결 해제와 실제 인증 차단/정리, 현재 영향 승인 및 기존 ref. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A21Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.account_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "account_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "account_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "account_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`ImpactApproval`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.impact_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $.approved | 필수 | 조건/분기 | `{"const":true}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    },
    "impact_ref": {
      "type": "string",
      "minLength": 1
    },
    "approved": {
      "const": true
    }
  },
  "required": [
    "request_key",
    "impact_ref",
    "approved"
  ],
  "additionalProperties": false,
  "description": "U13; U13: Exact verified owner/operation/root/incarnation and current impact_ref + explicit approved=true; same-key/digest prior receipt before stale checks. No auto-reaccept if impact/dependencies changed; no external delete. A31 impact_ref cannot authorize internal retirement/unlink."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example",
  "impact_ref": "MOCK",
  "approved": true
}
```

### 정상 응답

**`AccountUnlinkResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"ACCOUNT_UNLINK"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "ACCOUNT_UNLINK"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ],
  "description": "Exact ACCOUNT_UNLINK terminal receipt or unresolved reservation. Same wire fields; no current state or external effect inferred."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner; recheck affected links/works; no external object delete; immediate actual rights loss handled independently; H04; C06 account disconnect alone must preserve other management bindings and last-confirmed APPLIED; exact access blocking separate, not external delete.; ACCOUNT_UNLINK receipt before stale validation; current access/work/link projections separate.; U13: Exact explicit approved=true, command kind/owner/key/digest/operation/root/incarnation and verified current impact_ref. Replay existing authorized receipt before stale current checks; different payload conflict; no new effects. Under canonical then owner locks, reserve exact confirmed command only (RESERVED scope + impact_ref), sole durable preadmission conflict fence; re-evaluate dependencies and current impact before acceptance with same lock order as W04/TX02B. GET or unconfirmed/invalid request no fence. If known blocker, stale basis or failed condition, prove no commit and terminal REJECTED; remove only own reservation restriction by terminal state; unresolved processing remains RESERVED, no auto replay, elapsed-time release or general waiting/cancel feature. Before accepting, safe end of conflicting accepted work and necessary reference protection must be confirmed; mere phase ENDED not proof of reference safety. Unknown effects retain minimum exact claims/proof without forcing global block or physical destruction; unknown/no safe order holds exact action. Only affected unaccepted PREPARING candidates invalidate/end under existing rules after accepted operation; never rewrite accepted input or old result. Receipt effect is atomic with actual internal change, not response delivery, external effect or final cleanup.; U13: ACCOUNT_UNLINK commits exact LINKED→UNLINKED, closes/fences dependent accesses and permits only as scoped; no target binding or APPLIED removal, no external account deletion; preserve canonical identity and unresolved claims. Physical disposal separate. Re-link fresh A20 proof; actual account-wide safety restriction independent and not cleared by unlink/relink.

기존 `ACCOUNT_UNLINK` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A22 POST /v1/target-discovery

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 준비 중 명시적 대상 탐색 |
| 요구/사용 화면 | US24, US25, US26, US16 / UI05, UI03, UI04, UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX03A/TX04A |
| 전환 | CHANGE; 발견/read exact scope, 불필요 key 의무 제거 후보. 조회는 외부 변경 아님. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`DiscoveryRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.scope | 필수 | 참조 DiscoveryScope | `{}` |
| $.request | 필수 | object | `{"type":"object","additionalProperties":false}` |
| $.request.query | 필수 | 조건/분기 | `{}` |
| $.request.query (allOf 1) | 분기 | 참조 QuerySpec | `{}` |
| $.request.target_id | 선택 | 참조 UUID | `{}` |
| $.request.candidate_ref | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.request (anyOf 1) | 분기 | 조건/분기 | `{}` |
| $.request (anyOf 2).query | 선택 | 조건/분기 | `{}` |
| $.request (anyOf 3).query | 선택 | 조건/분기 | `{}` |
| $.request (anyOf 5) | 분기 | 조건/분기 | `{}` |
| $.request (allOf 1) | 분기 | 조건/분기 | `{"if":{"required":["candidate_ref"]},"then":{"not":{"required":["target_id"]},"properties":{"query":{"not":{"anyOf":[{"required":["locator"]},{"required":["collection_key"]}]}}}}}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "scope": {
      "$ref": "#/$defs/DiscoveryScope"
    },
    "request": {
      "type": "object",
      "properties": {
        "query": {
          "allOf": [
            {
              "$ref": "#/$defs/QuerySpec"
            },
            {
              "properties": {
                "purpose": {
                  "const": "DISCOVERY"
                }
              }
            },
            {
              "properties": {
                "route": {
                  "enum": [
                    "MANAGEMENT",
                    "PUBLIC"
                  ]
                }
              }
            }
          ]
        },
        "target_id": {
          "$ref": "#/$defs/UUID"
        },
        "candidate_ref": {
          "type": "string",
          "minLength": 1,
          "maxLength": 256
        }
      },
      "required": [
        "query"
      ],
      "additionalProperties": false,
      "anyOf": [
        {
          "required": [
            "target_id"
          ]
        },
        {
          "properties": {
            "query": {
              "required": [
                "locator"
              ]
            }
          }
        },
        {
          "properties": {
            "query": {
              "required": [
                "collection_key"
              ]
            }
          }
        },
        {
          "properties": {
            "query": {
              "properties": {
                "purpose": {
                  "const": "EFFECT"
                }
              },
              "required": [
                "purpose",
                "prior_effect"
              ]
            }
          }
        },
        {
          "required": [
            "candidate_ref"
          ]
        }
      ],
      "allOf": [
        {
          "if": {
            "required": [
              "candidate_ref"
            ]
          },
          "then": {
            "not": {
              "required": [
                "target_id"
              ]
            },
            "properties": {
              "query": {
                "not": {
                  "anyOf": [
                    {
                      "required": [
                        "locator"
                      ]
                    },
                    {
                      "required": [
                        "collection_key"
                      ]
                    }
                  ]
                }
              }
            }
          }
        }
      ]
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "scope",
    "request",
    "request_key"
  ],
  "additionalProperties": false,
  "description": "Explicit scoped discovery. Candidate_ref is exact prior authorized candidate for detail read; never authority or arbitrary URL. Verified path/filter/coverage rules enforced by gateway."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "scope": {
    "kind": "STANDALONE",
    "platform_id": "PL01",
    "environment": "MOCK"
  },
  "request": {
    "query": {
      "purpose": "DISCOVERY",
      "route": "PUBLIC",
      "paths": [
        "/title"
      ],
      "collection_key": "mock-collection"
    }
  },
  "request_key": "mock-discovery"
}
```

### 정상 응답

**`DiscoveryResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 참조 DiscoveryView | `{}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 3) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 3) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 3) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"TARGET_DISCOVERY"}` |
| $ (oneOf 3) (allOf 2).state | 선택 | 조건/분기 | `{"const":"REJECTED"}` |
| $ (oneOf 4) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 4).command_receipt | 필수 | 조건/분기 | `{}` |
| $ (oneOf 4).command_receipt (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 4).projection_unavailable | 필수 | 조건/분기 | `{"enum":["EVIDENCE_UNAVAILABLE","CURRENT_ACCESS_UNAVAILABLE"]}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "$ref": "#/$defs/DiscoveryView"
    },
    {
      "$ref": "#/$defs/Pending"
    },
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "TARGET_DISCOVERY"
            },
            "state": {
              "const": "REJECTED"
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "command_receipt": {
          "allOf": [
            {
              "$ref": "#/$defs/ScopedReceipt"
            },
            {
              "properties": {
                "kind": {
                  "const": "TARGET_DISCOVERY"
                },
                "state": {
                  "const": "COMMITTED"
                }
              }
            }
          ]
        },
        "projection_unavailable": {
          "enum": [
            "EVIDENCE_UNAVAILABLE",
            "CURRENT_ACCESS_UNAVAILABLE"
          ]
        }
      },
      "required": [
        "command_receipt",
        "projection_unavailable"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

Explicit scoped support read only; WORK_GOAL exact unaccepted goal/selection version or STANDALONE verified account/public scope without work creation. Owner/platform/env/access/generation/rights exact; no external writes; no accepted goal, no inferred target. Verified candidate/identity proof or scoped import candidates from qualified facts only. request_key dedupes exact explicit discovery; actual HOLD.; exact TARGET_DISCOVERY receipt/query_ref, replay authorized projection from qualified history, no provider call on replay.; TARGET_DISCOVERY receipt before stale validation; current access/work/link projections separate.; U06: public verified allowed scoped READ can have NOT_REQUIRED, no auth context; otherwise exact current own/access/goal or standalone account/target permission, no auth-only permission bypass.; U07: explicit permitted DISCOVERY list/detail by exact target/collection/public locator or prior scoped candidate_ref; no fake target/account/work for public read, verify parsed allowlisted path and no credentials. Candidate display hints not identity, verified identity vs expected comparison vs management permission separate; exact kind/required parent/account namespace proof. N09 permitted minimum clue/evidence only, no raw secret or user assertion as permission. Returned coverage COMPLETE/PARTIAL/UNKNOWN independent of outcome; failed/unknown no candidates, not empty complete. Exact existing receipt/query_ref, authorized reconstruction from retained minimal evidence, projection unavailable explicit with receipt; never rerun provider on same key. Import typed one selected VALUE from qualified PRESENT source only, exact source query/platform/env/rule/use rights. No link/copy/effect write.; U08: discovery before admission or standalone support read is distinct from explicit READ goal (AM01); exact unsupported/unknown path is held, no discovery-based approval, no fabricated accepted goal.; U10: A22 remains target discovery only, OFFICIAL_PREVIEW route excluded; optional G-004 is internal explicit preparation support read, not accepted READ or A22; actual HOLD.; U11 independent DISCOVERY, no mutation/accepted effect/permit; read failure not itself mutation unknown.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 `TARGET_DISCOVERY` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A23 POST /v1/lessons/{lesson_id}/targets

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 정확 외부 등록물과 레슨 연결 |
| 요구/사용 화면 | US25, US46 / UI03, UI05, UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 201, 202 |
| 트랜잭션 | TX03A |
| 전환 | CHANGE; 대상·정확 관계 식별/승인, 키 의무 제거 후보. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A23Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`TargetLinkRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.target_id | 선택 | 참조 UUID | `{}` |
| $.verified_candidate_ref | 선택 | string | `{"type":"string","minLength":1}` |
| $.identity_scope | 필수 | 참조 IdentityScope | `{}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.approved | 필수 | 조건/분기 | `{"const":true}` |
| $.scope_path | 필수 | 참조 Pointer | `{}` |
| $.impact_ref | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{"not":{"required":["verified_candidate_ref"]}}` |
| $ (oneOf 2) | 분기 | 조건/분기 | `{"not":{"required":["target_id"]}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "verified_candidate_ref": {
      "type": "string",
      "minLength": 1
    },
    "identity_scope": {
      "$ref": "#/$defs/IdentityScope"
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    },
    "approved": {
      "const": true
    },
    "scope_path": {
      "$ref": "#/$defs/Pointer"
    },
    "impact_ref": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    }
  },
  "required": [
    "identity_scope",
    "request_key",
    "approved",
    "scope_path"
  ],
  "additionalProperties": false,
  "oneOf": [
    {
      "required": [
        "target_id"
      ],
      "not": {
        "required": [
          "verified_candidate_ref"
        ]
      }
    },
    {
      "required": [
        "verified_candidate_ref"
      ],
      "not": {
        "required": [
          "target_id"
        ]
      }
    }
  ],
  "description": "Explicit exact owned lesson/target/scope. Server derives shared/exclusive classification; impact_ref required when verified actual affected shared relationship scope needs review; no client authority."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "identity_scope": {
    "access_id": "550e8400-e29b-41d4-a716-446655440000",
    "generation": 1,
    "identity_evidence_id": "550e8400-e29b-41d4-a716-446655440000"
  },
  "request_key": "MOCK",
  "approved": true,
  "scope_path": "/title",
  "target_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 정상 응답

**`LinkResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"TARGET_LINK"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "TARGET_LINK"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner + verified target/account + shared scope; exclusive vs shared exact binding; not external change, not APPLIED update; reattach new binding incarnation; existing verified target_id OR exact authorized verified_candidate_ref + current identity evidence; resolve native identity from proof and atomically create target/link if needed under canonical locks, no invented target on discovery, no external effect.; TARGET_LINK receipt before stale validation; current access/work/link projections separate.; U07: current exact verified managed candidate or target and independent current management permission; explicit scope_path, server rule classifies exclusive/shared, exact current shared impact_ref where applicable; owner/account/parent/canonical lock and unresolved claims. Exclusive cannot steal other lesson; shared per-lesson map authority, no broad multi-link rule. Reattach rotates only exact binding token; existing same relation no new incarnation. No APPLIED or external change. Exact receipt before stale, A18 current separately.; U13: Reconnection is new explicit current verified identity/permission and fresh link scope; confirmed conflicting retirement/unlink reservation or inactive owner/lesson blocks new binding, global unresolved prior canonical claims preserved. Same active relation no rotation; actual new binding incarnation gets new token. Actual account access_restriction cleared only on independent current safety evidence, not link. Never restore old APPLIED or old session.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 `TARGET_LINK` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A24 POST /v1/lessons/{lesson_id}/targets/{target_id}/disconnection

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨과 외부 대상 연결 해제 |
| 요구/사용 화면 | US46, US47 / UI03, UI08, UIX03, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX05A |
| 전환 | CHANGE; 정확 연결 해제 및 현재 영향, 키 의무 제거 후보. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A24Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |
| $.target_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id",
    "target_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "target_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`TargetUnlinkRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.impact_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $.approved | 필수 | 조건/분기 | `{"const":true}` |
| $.binding_token | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    },
    "impact_ref": {
      "type": "string",
      "minLength": 1
    },
    "approved": {
      "const": true
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "request_key",
    "impact_ref",
    "approved",
    "binding_token"
  ],
  "additionalProperties": false,
  "description": "U13; U13: Exact verified owner/operation/root/incarnation and current impact_ref + explicit approved=true; same-key/digest prior receipt before stale checks. No auto-reaccept if impact/dependencies changed; no external delete. A31 impact_ref cannot authorize internal retirement/unlink."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example",
  "impact_ref": "MOCK",
  "approved": true,
  "binding_token": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 정상 응답

**`TargetUnlinkResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"TARGET_UNLINK"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "TARGET_UNLINK"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ],
  "description": "Exact TARGET_UNLINK terminal receipt or unresolved reservation. Same wire fields; no current state or external effect inferred."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner; affected active work and protection; remove current APPLIED only for exact binding; preserve history; no external deletion; TARGET_UNLINK receipt before stale validation; current access/work/link projections separate.; U13: Exact explicit approved=true, command kind/owner/key/digest/operation/root/incarnation and verified current impact_ref. Replay existing authorized receipt before stale current checks; different payload conflict; no new effects. Under canonical then owner locks, reserve exact confirmed command only (RESERVED scope + impact_ref), sole durable preadmission conflict fence; re-evaluate dependencies and current impact before acceptance with same lock order as W04/TX02B. GET or unconfirmed/invalid request no fence. If known blocker, stale basis or failed condition, prove no commit and terminal REJECTED; remove only own reservation restriction by terminal state; unresolved processing remains RESERVED, no auto replay, elapsed-time release or general waiting/cancel feature. Before accepting, safe end of conflicting accepted work and necessary reference protection must be confirmed; mere phase ENDED not proof of reference safety. Unknown effects retain minimum exact claims/proof without forcing global block or physical destruction; unknown/no safe order holds exact action. Only affected unaccepted PREPARING candidates invalidate/end under existing rules after accepted operation; never rewrite accepted input or old result. Receipt effect is atomic with actual internal change, not response delivery, external effect or final cleanup.; U13: TARGET_UNLINK requires exact current token and scope; exclusive clear only this lesson_id; shared end only selected lesson map entry. Same transaction retire exact APPLIED scope by I-023 (logical removal with old token proof), other copies and bindings unchanged, external object unchanged. Fresh reattach A23 rotates token and cannot resurrect old APPLIED.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 `TARGET_UNLINK` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

