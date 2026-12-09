# 기존 v1 API 상세 명세 — results-retirement

기존 RB03 **설계 계약**의 상세 전개. 신규 v2 정책이나 실제 구현 전체의 확정 명세가 아니다. https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json의 정확한 타입 정의 및 https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json의 경로별 guard·트랜잭션을 따른다. 실제 구현 경로 존재는 별개로 표시하며 일치 시험을 뜻하지 않는다. 요청 헤더/상태·타임아웃은 [공통 규칙 및 구현 경계](./api-detail-index.md) 참조. JSON은 합성 구조 예시이고 실제 권한·정상 업무 성공을 의미하지 않는다. 경로/쿼리 값의 JSON 표시는 파라미터 집합이며 HTTP body가 아니다.

## A25 GET /v1/works/{work_id}/history

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 업무 관련 이력·근거 조회 |
| 요구/사용 화면 | US38, US40, US41, US42, US45 / UI07, UIX04 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 내부 참조 전부 노출 필요 없음; 기존 기록/결과 의미와 권한. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A25Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.work_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "work_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "work_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "work_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`HistoryQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.limit | 선택 | integer | `{"type":"integer","minimum":1,"maximum":100}` |
| $.cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.goal_id | 선택 | 참조 UUID | `{}` |
| $.effect_id | 선택 | 참조 UUID | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"required":["effect_id"]},"then":{"required":["goal_id"]}}` |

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
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "effect_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "required": [
          "effect_id"
        ]
      },
      "then": {
        "required": [
          "goal_id"
        ]
      }
    }
  ],
  "description": "Effect filter requires exact goal; validate immutable work membership, owner and permitted proof relationship before reading. Opaque cursor scoped to exact authorized selection and ordering, cannot reuse cross-scope."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`HistoryView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.items | 필수 | array | `{"type":"array","minItems":0}` |
| $.items[] | 요소 | 참조 HistoryItem | `{}` |
| $.next_cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.coverage | 필수 | string | `{"type":"string","enum":["RETAINED_ONLY","PARTIAL","UNAVAILABLE"]}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"coverage":{"enum":["PARTIAL","UNAVAILABLE"]}},"required":["coverage"]},"then":{"required":["reason_code"]}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"coverage":{"const":"UNAVAILABLE"}},"required":["coverage"]},"then":{"properties":{"items":{"maxItems":0}},"not":{"required":["next_cursor"]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/HistoryItem"
      },
      "minItems": 0
    },
    "next_cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    },
    "coverage": {
      "type": "string",
      "enum": [
        "RETAINED_ONLY",
        "PARTIAL",
        "UNAVAILABLE"
      ]
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "items",
    "coverage"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "coverage": {
            "enum": [
              "PARTIAL",
              "UNAVAILABLE"
            ]
          }
        },
        "required": [
          "coverage"
        ]
      },
      "then": {
        "required": [
          "reason_code"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "coverage": {
            "const": "UNAVAILABLE"
          }
        },
        "required": [
          "coverage"
        ]
      },
      "then": {
        "properties": {
          "items": {
            "maxItems": 0
          }
        },
        "not": {
          "required": [
            "next_cursor"
          ]
        }
      }
    }
  ],
  "description": "RETAINED_ONLY = authorized currently available records for exact scope, including verified empty retained selection; never promises complete historic event population. PARTIAL = known or unverified required evidence gap while some safe items available; UNAVAILABLE = no reliable historic projection for exact authorized scope. Read failure is Problem, not successful empty. Coverage independent of page boundary, not a current state or proof of no effect. Cursor bound to exact owner/work/goal/effect/filter and stable recorded_at DESC, record_id DESC; not external causal order."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "items": [],
  "coverage": "PARTIAL",
  "reason_code": "INVALID_REQUEST"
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

Stored only; exact evidence/proof scope; no raw secret, no complete old lesson archive.; U12: Authorized exact work/goal/effect plus relevant linked proof; immutable typed source/time/query scope/observation/attempt/effect/judgment/qualification only. No raw payload/credentials/unrelated scope. J-017 append prior UNKNOWN and new judgment; preserve ended_at. Missing retained evidence explicit, not current result. No external IO.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; U14: Current verified OWN owner and exact historical work/goal/effect membership and purpose, include only authorized compatible linked proof; typed safe HistoryItem projections; no raw incident, metrics, secrets, key or prior lesson body. Exact scoped cursor (recorded_at DESC, record_id DESC), coverage RETAINED_ONLY/PARTIAL/UNAVAILABLE distinct from page and current result. Read error is Problem, not empty. N14 safe qualified currently allowed locator only, no provider call.; U15: Project safe prior_query_ref for exact correlated QUERY only where retained and authorized.; CP-11/12: active verified OWN owner may access exact retained prior accepted work/result/evidence or original receipt linked to a DELETING/DELETED lesson until applicable retention ends; do not rehydrate active lesson, grant new mutation, or allow post-account-retirement ordinary access. Missing/expired evidence explicit, not no effect.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A26 GET /v1/lessons/{lesson_id}/deletion-impact

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨 관리 종료 영향 조회 |
| 요구/사용 화면 | US45 / UI03, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 정확 레슨 삭제 영향 조회. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A26Path`**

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

없음(본문을 보내지 않음).

### 정상 응답

**`LessonDeletionView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ImpactView | `{}` |
| $ (oneOf 1) (allOf 2).operation | 선택 | 조건/분기 | `{"const":"LESSON_RETIRE"}` |
| $ (oneOf 2) | 분기 | 참조 LessonRetirementStatus | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ImpactView"
        },
        {
          "properties": {
            "operation": {
              "const": "LESSON_RETIRE"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/LessonRetirementStatus"
    }
  ],
  "description": "U13; U13: A26 returns active impact or current deleting/deleted status; no new route and no normal lesson read of inactive content."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "lifecycle": "DELETING",
  "reason_code": "INVALID_REQUEST"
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

owner; internal read; external objects remain unless independently deleted; exact current affected refs/blockers; U13: Owner-authorized stored-only evaluation of exact operation/root, current binding incarnation and scope, relevant accepted/unaccepted work, material and evidence dependencies, active/unknown command/effect and access references. Return ImpactView with verified opaque impact_ref, normalized affected refs and scoped blocker reasons; no durable reservation, no mutation, no new provider read or proof of provider absence. Foreign scope non-disclosing.; U13: ACTIVE exact owned lesson returns LESSON_RETIRE impact; exact own DELETING/DELETED anchor returns minimal LessonRetirementStatus only, no deleted body or new approval. Missing/purged/unavailable is not proof of deletion; ordinary A09 remains ACTIVE-only.; For LESSON_RETIRE, include active accepted and unresolved work in affected_refs; no blocker from active work alone. Distinguish actual unsafe reference loss, stale scope and permission; GET does not start deletion or retention.; LC-02/03: impact distinguishes management restriction from independently necessary relation/ref/data changes; DELETING only actual unfinished required logical work, otherwise DELETED possible directly. Retained children not implied deleted.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A27 POST /v1/lessons/{lesson_id}/retirement

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨 관리 종료 |
| 요구/사용 화면 | US45 / UI03, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX05A |
| 전환 | CHANGE; 레슨 논리 종료와 보호 참조/현재 영향 승인, 키와 일반 base 의무 재검토. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A27Path`**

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

**`LessonRetireRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.impact_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $.approved | 필수 | 조건/분기 | `{"const":true}` |
| $.base_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |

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
    "base_revision": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    }
  },
  "required": [
    "request_key",
    "impact_ref",
    "approved",
    "base_revision"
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
  "base_revision": 0
}
```

### 정상 응답

**`LessonRetireResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"LESSON_RETIRE"}` |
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
              "const": "LESSON_RETIRE"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ],
  "description": "Exact LESSON_RETIRE terminal receipt or unresolved reservation. Same wire fields; no current state or external effect inferred."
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

owner; exact LESSON_RETIRE. LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도. Same key/digest authorized original receipt before stale check; different digest conflict. Exact confirmed RESERVED sole durable preadmission fence under shared canonical/owner/lesson locks; revalidate impact, actual refs/permissions and other reservations; known noncommit REJECTED clears own fence, uncertainty retains it; no auto replay/timeout release. 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원. 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변. COMMITTED receipt proves accepted exact logical change, not delivery/provider deletion/physical purge. A26 exact current minimal lifecycle, A15 original receipt; do not infer DELETING vs DELETED from receipt alone.; RC-01/02: serialize against TX02B using same owner/lesson and applicable canonical lock order. If a new accepted work changed displayed affected scope, reject stale impact and require fresh approval; never cancel accepted work or purge its evidence.

기존 `LESSON_RETIRE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A28 GET /v1/account/deletion-impact

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정 삭제 영향 조회 |
| 요구/사용 화면 | US47 / UI08, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 계정 종료 영향 조회. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`AccountRetireImpactView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (allOf 1) | 분기 | 참조 ImpactView | `{}` |
| $ (allOf 2).operation | 선택 | 조건/분기 | `{"const":"ACCOUNT_RETIRE"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "allOf": [
    {
      "$ref": "#/$defs/ImpactView"
    },
    {
      "properties": {
        "operation": {
          "const": "ACCOUNT_RETIRE"
        }
      }
    }
  ],
  "description": "Exact ACCOUNT_RETIRE stored-only impact for this route. The subject kind follows ImpactView; owner, path and actual affected scope are checked by the gateway."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "impact_ref": "mock-impact-ref",
  "affected_refs": [],
  "blockers": [],
  "operation": "ACCOUNT_RETIRE",
  "subject": {
    "kind": "ACCOUNT",
    "ref": "550e8400-e29b-41d4-a716-446655440000"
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

owner and recent verified own authentication as needed; exact owned objects/access/history scope; U13: Owner-authorized stored-only evaluation of exact operation/root, current binding incarnation and scope, relevant accepted/unaccepted work, material and evidence dependencies, active/unknown command/effect and access references. Return ImpactView with verified opaque impact_ref, normalized affected refs and scoped blocker reasons; no durable reservation, no mutation, no new provider read or proof of provider absence. Foreign scope non-disclosing.; U13: ACCOUNT_RETIRE root exact own account; current verified OWN required. No generic post-retirement status or access recovery. Account deletion delivery/status after OWN loss H04 HOLD; never reopen account or expose via receipt key.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A29 POST /v1/account/retirement

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정 삭제 요청 |
| 요구/사용 화면 | US47 / UI08, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX05A |
| 전환 | CHANGE; 계정 종료, 접근 차단/보존 폐기 분리, 현재 영향 ref. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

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

**`AccountRetireResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"ACCOUNT_RETIRE"}` |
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
              "const": "ACCOUNT_RETIRE"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ],
  "description": "Exact ACCOUNT_RETIRE terminal receipt or unresolved reservation. Same wire fields; no current state or external effect inferred."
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

owner + verified own identity; revalidate impact; disable access on accepted deletion; cleanup separate; after loss of access no unowned lookup; safe recovery/receipt projection H04; exact scope H04 before acceptance; never authorize post-account-loss arbitrary receipt lookup.; ACCOUNT_RETIRE receipt before stale validation; current access/work/link projections separate.; U13: Exact explicit approved=true, command kind/owner/key/digest/operation/root/incarnation and verified current impact_ref. Replay existing authorized receipt before stale current checks; different payload conflict; no new effects. Under canonical then owner locks, reserve exact confirmed command only (RESERVED scope + impact_ref), sole durable preadmission conflict fence; re-evaluate dependencies and current impact before acceptance with same lock order as W04/TX02B. GET or unconfirmed/invalid request no fence. If known blocker, stale basis or failed condition, prove no commit and terminal REJECTED; remove only own reservation restriction by terminal state; unresolved processing remains RESERVED, no auto replay, elapsed-time release or general waiting/cancel feature. Before accepting, safe end of conflicting accepted work and necessary reference protection must be confirmed; mere phase ENDED not proof of reference safety. Unknown effects retain minimum exact claims/proof without forcing global block or physical destruction; unknown/no safe order holds exact action. Only affected unaccepted PREPARING candidates invalidate/end under existing rules after accepted operation; never rewrite accepted input or old result. Receipt effect is atomic with actual internal change, not response delivery, external effect or final cleanup.; U13: ACCOUNT_RETIRE COMMITTED is K-023 ACTIVE→DELETING plus K-024/K-027 normal OWN access invalidation and exact dependent access restriction. Exact upper authorization suffices for owned child logical cleanup, no per-child confirmations; K-026 invokes lesson/link/reference cleanup; K-028 required closure proof before N16 DELETED. Same initiating response only if safely authorized to finish original request; once OWN lost no general A05/A15/A28 access, no token-based public receipt or re-login. Separate post-loss result/recovery path and exact retention/physical policy HOLD H04.

기존 `ACCOUNT_RETIRE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A30 POST /v1/access-contexts/{access_id}/revocations

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 정확 외부 접근 철회 |
| 요구/사용 화면 | US48 / UI07, UI08, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX05A/TX03A |
| 전환 | CHANGE; 접근/보존 철회 종류 및 정확 ref, 폐기 확인 별도. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A30Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.access_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "access_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "access_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "access_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`RevokeRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "generation",
    "request_key"
  ],
  "additionalProperties": false,
  "description": "U13; U13: Exact own access_id/generation safety revocation, no deletion impact confirmation gate and no general cancel. Block affected runtime before further effect; physical disposal separately proven."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "generation": 1,
  "request_key": "MOCK"
}
```

### 정상 응답

**`RevokeResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"ACCESS_REVOKE"}` |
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
              "const": "ACCESS_REVOKE"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ],
  "description": "U13; U13: Receipt confirms fence, not local or provider disposal. Exact current cleanup via authorized W03 STATUS; no grant or reexecution."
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

owner; immediately block further affected access/permits; actual disposal separate; not general cancellation or rollback; W03 prestart close unchanged; external server revoke actual allowed route HOLD; access block immediately when authorized, disposal separate, no implicit work cancellation or grant.; ACCESS_REVOKE receipt before stale validation; current access/work/link projections separate.; return immutable receipt, W03 STATUS current cleanup; no false disposal.; U06: exact generation access safety fence immediately; actual created session UNUSABLE, no-session remains null; cleanup required even pre-session runtime if sensitive material exists; PENDING on failed/unknown proof; no cancellation or unrelated revoke; provider-side logout not inferred.; U13: Exact authorized access_id/generation safety revoke is independent of ordinary deletion conflict and does not wait for deletion impact or accepted work to end. Immediate affected runtime/permit/viewer fencing and block, actual session UNUSABLE or null if never issued, sensitive runtime cleanup PENDING as needed; scope exact, no unrelated session block. COMMITTED proves fence only; W03 STATUS current authorized cleanup proof. No rollback/cancel/reopen; K-032 external server revoke separate official route H06 HOLD.; U13 stop unconsumed/unused permits before egress; already crossed/in-flight effect remains subject to exact N12 and U12 evidence, never force NOT_REACHED or release claim.

기존 `ACCESS_REVOKE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A31 GET /v1/targets/{target_id}/deletion-impact

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 대상 삭제 영향 조회 |
| 요구/사용 화면 | US33 / UI03, UI05, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 외부 정확 삭제 영향 조회, 인증 유효/권리 재확인. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A31Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.target_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "target_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "target_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "target_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`ExternalDeleteImpactView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (allOf 1) | 분기 | 참조 ImpactView | `{}` |
| $ (allOf 2).operation | 선택 | 조건/분기 | `{"const":"EXTERNAL_DELETE"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "allOf": [
    {
      "$ref": "#/$defs/ImpactView"
    },
    {
      "properties": {
        "operation": {
          "const": "EXTERNAL_DELETE"
        }
      }
    }
  ],
  "description": "Exact EXTERNAL_DELETE stored-only impact for this route. The subject kind follows ImpactView; owner, path and actual affected scope are checked by the gateway."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "impact_ref": "mock-impact-ref",
  "affected_refs": [],
  "blockers": [],
  "operation": "EXTERNAL_DELETE",
  "subject": {
    "kind": "TARGET",
    "ref": "550e8400-e29b-41d4-a716-446655440000"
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

owner; internal stored scope only; if fresh external fact needed separate permitted support query A22; no mutation; shared scope; U11 stored impact only, not approval/execution; recheck exact impact/binding before DELETE.; U13: Owner-authorized stored-only evaluation of exact operation/root, current binding incarnation and scope, relevant accepted/unaccepted work, material and evidence dependencies, active/unknown command/effect and access references. Return ImpactView with verified opaque impact_ref, normalized affected refs and scoped blocker reasons; no durable reservation, no mutation, no new provider read or proof of provider absence. Foreign scope non-disclosing.; U13: EXTERNAL_DELETE impact is advisory for exact external target/effects/affected relations and separate W01/W04 explicit external work; no internal unlink, retirement, provider call or delete authorization by GET. If actual current rule/permission/scope unverified, HOLD.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A32 GET /v1/targets/{target_id}/observations/latest

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 정확 대상의 저장 관측 조회 |
| 요구/사용 화면 | US34, US38, US39, US42 / UI03, UI05, UI07, UIX04 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 저장된 관측 조회(현재 외부 확인과 구별). |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A32Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.target_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "target_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "target_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "target_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`StoredObservationQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.purpose | 필수 | string | `{"type":"string","enum":["STATUS","EFFECT"]}` |
| $.paths | 필수 | array | `{"type":"array","minItems":1,"uniqueItems":true}` |
| $.paths[] | 요소 | 참조 Pointer | `{}` |
| $.prior_effect | 선택 | 참조 PriorEffect | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"purpose":{"const":"EFFECT"}}},"then":{"required":["prior_effect"]},"else":{"not":{"required":["prior_effect"]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "purpose": {
      "type": "string",
      "enum": [
        "STATUS",
        "EFFECT"
      ]
    },
    "paths": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Pointer"
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "prior_effect": {
      "$ref": "#/$defs/PriorEffect"
    }
  },
  "required": [
    "purpose",
    "paths"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "purpose": {
            "const": "EFFECT"
          }
        }
      },
      "then": {
        "required": [
          "prior_effect"
        ]
      },
      "else": {
        "not": {
          "required": [
            "prior_effect"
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
  "purpose": "STATUS",
  "paths": [
    "/title"
  ]
}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`ObservationProjection`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.receipt | 필수 | 참조 QueryReceipt | `{}` |
| $.target_id | 선택 | 참조 UUID | `{}` |
| $.prior_effect | 선택 | 참조 PriorEffect | `{}` |
| $.facts | 필수 | array | `{"type":"array","minItems":0}` |
| $.facts[] | 요소 | 참조 ObservationFact | `{}` |
| $.effect | 선택 | 참조 EffectProjection | `{}` |
| $.access | 필수 | 참조 AccessProjection | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"purpose":{"const":"EFFECT"}}}}},"then":{"required":["prior_effect"]},"else":{"not":{"anyOf":[{"required":["prior_effect"]},{"required":["effect"]}]}}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"query_outcome":{"enum":["UNDETERMINED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"]}}}}},"then":{"properties":{"facts":{"items":{"properties":{"verdict":{"enum":["NOT_CHECKED","UNKNOWN"]},"qualified":{"const":false}}}}}}}` |
| $ (allOf 3) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"query_outcome":{"enum":["UNDETERMINED","BLOCKED","ERROR","UNKNOWN","NOT_REACHED"]}}}}},"then":{"not":{"anyOf":[{"required":["effect"]}]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "receipt": {
      "$ref": "#/$defs/QueryReceipt"
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "prior_effect": {
      "$ref": "#/$defs/PriorEffect"
    },
    "facts": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ObservationFact"
      },
      "minItems": 0
    },
    "effect": {
      "$ref": "#/$defs/EffectProjection"
    },
    "access": {
      "$ref": "#/$defs/AccessProjection"
    }
  },
  "required": [
    "receipt",
    "facts",
    "access"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "receipt": {
            "properties": {
              "purpose": {
                "const": "EFFECT"
              }
            }
          }
        }
      },
      "then": {
        "required": [
          "prior_effect"
        ]
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "prior_effect"
              ]
            },
            {
              "required": [
                "effect"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "receipt": {
            "properties": {
              "query_outcome": {
                "enum": [
                  "UNDETERMINED",
                  "BLOCKED",
                  "ERROR",
                  "UNKNOWN",
                  "NOT_REACHED"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "facts": {
            "items": {
              "properties": {
                "verdict": {
                  "enum": [
                    "NOT_CHECKED",
                    "UNKNOWN"
                  ]
                },
                "qualified": {
                  "const": false
                }
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "receipt": {
            "properties": {
              "query_outcome": {
                "enum": [
                  "UNDETERMINED",
                  "BLOCKED",
                  "ERROR",
                  "UNKNOWN",
                  "NOT_REACHED"
                ]
              }
            }
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "effect"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "U12; U12: Optional effect assessment only for this returned query's exact prior effect; no copied current verdict or new assessment from failed query. Exact prior triples equal at gateway. A32 exact target required by route; targetless W05/A25."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "receipt": {
    "query_ref": "550e8400-e29b-41d4-a716-446655440000",
    "purpose": "DISCOVERY",
    "query_outcome": "ERROR",
    "environment": "MOCK",
    "occurred_at": "2026-12-09T00:00:00Z"
  },
  "facts": [],
  "access": {
    "availability": "UNVERIFIED"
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

Stored only; exact target and query context; targetless effect W05/A25; no external read.; exact prior-effect triple can be unbound to target only via W05/A25, not inferred from new target.; U11 stored-only exact query evidence/outcome; no provider call.; U12: Exact authorized target_id + purpose + requested paths + optional canonical prior effect; verify matching scope and binding incarnation, no unrelated fallback. Stored only; no record => 404 Problem code NO_STORED_OBSERVATION (local record absence not external target absence); unauthorized/unavailable distinct. No fake query receipt, targetless prior effect via W05/A25. Query receipt and facts separate from APPLIED/original effect, no new query-derived effect from nonreturned.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A33 GET /v1/external-accounts/{account_id}/disconnection-impact

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 계정 연결 해제 영향 확인 |
| 요구/사용 화면 | US46, US47 / UI08, UIX03, UI03, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 연결 해제 영향 조회. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A33Path`**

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

없음(본문을 보내지 않음).

### 정상 응답

**`AccountUnlinkImpactView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (allOf 1) | 분기 | 참조 ImpactView | `{}` |
| $ (allOf 2).operation | 선택 | 조건/분기 | `{"const":"ACCOUNT_UNLINK"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "allOf": [
    {
      "$ref": "#/$defs/ImpactView"
    },
    {
      "properties": {
        "operation": {
          "const": "ACCOUNT_UNLINK"
        }
      }
    }
  ],
  "description": "Exact ACCOUNT_UNLINK stored-only impact for this route. The subject kind follows ImpactView; owner, path and actual affected scope are checked by the gateway."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "impact_ref": "mock-impact-ref",
  "affected_refs": [],
  "blockers": [],
  "operation": "ACCOUNT_UNLINK",
  "subject": {
    "kind": "EXTERNAL_ACCOUNT",
    "ref": "550e8400-e29b-41d4-a716-446655440000"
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

owner; read stored exact affected scope; no external login; U13: Owner-authorized stored-only evaluation of exact operation/root, current binding incarnation and scope, relevant accepted/unaccepted work, material and evidence dependencies, active/unknown command/effect and access references. Return ImpactView with verified opaque impact_ref, normalized affected refs and scoped blocker reasons; no durable reservation, no mutation, no new provider read or proof of provider absence. Foreign scope non-disclosing.; U13: ACCOUNT_UNLINK root exact external account; list dependent accesses and work, preserve lesson-target management and APPLIED; do not imply external account deletion.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A34 GET /v1/lessons/{lesson_id}/targets/{target_id}/disconnection-impact

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨과 외부 대상 연결 해제 영향 확인 |
| 요구/사용 화면 | US46, US47 / UI03, UI08, UIX03, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | KEEP; 대상 해제 영향 조회. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

**`A34Path`**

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

없음(본문을 보내지 않음).

### 정상 응답

**`TargetUnlinkImpactView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (allOf 1) | 분기 | 참조 ImpactView | `{}` |
| $ (allOf 2).operation | 선택 | 조건/분기 | `{"const":"TARGET_UNLINK"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "allOf": [
    {
      "$ref": "#/$defs/ImpactView"
    },
    {
      "properties": {
        "operation": {
          "const": "TARGET_UNLINK"
        }
      }
    }
  ],
  "description": "Exact TARGET_UNLINK stored-only impact for this route. The subject kind follows ImpactView; owner, path and actual affected scope are checked by the gateway."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "impact_ref": "mock-impact-ref",
  "affected_refs": [],
  "blockers": [],
  "operation": "TARGET_UNLINK",
  "subject": {
    "kind": "BINDING",
    "ref": "550e8400-e29b-41d4-a716-446655440000",
    "lesson_id": "550e8400-e29b-41d4-a716-446655440001",
    "target_id": "550e8400-e29b-41d4-a716-446655440002",
    "scope_path": "/lesson"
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

owner; exact binding and related active work; no external change; U13: Owner-authorized stored-only evaluation of exact operation/root, current binding incarnation and scope, relevant accepted/unaccepted work, material and evidence dependencies, active/unknown command/effect and access references. Return ImpactView with verified opaque impact_ref, normalized affected refs and scoped blocker reasons; no durable reservation, no mutation, no new provider read or proof of provider absence. Foreign scope non-disclosing.; U13: TARGET_UNLINK root exact lesson/target/binding_token/scope_path, not other shared lesson or target identity; preserve external object and unrelated scopes.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A35 POST /v1/lesson-structure

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 플랫폼 선택 전 정보 후보 구조화 |
| 요구/사용 화면 | US18 / UI04, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200 |
| 트랜잭션 | no durable write |
| 전환 | KEEP; 정보 구조화 결과 반환; 일시 작업, 반복 허용 및 부하 제한. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`StructureRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.input_token | 필수 | string | `{"type":"string","minLength":1,"maxLength":64}` |
| $.raw_text | 필수 | string | `{"type":"string"}` |
| $.material_ids | 필수 | array | `{"type":"array","minItems":0,"uniqueItems":true}` |
| $.material_ids[] | 요소 | 참조 UUID | `{}` |
| $ (anyOf 1).raw_text | 선택 | 조건/분기 | `{"minLength":1}` |
| $ (anyOf 2).material_ids | 선택 | 조건/분기 | `{"minItems":1}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "input_token": {
      "type": "string",
      "minLength": 1,
      "maxLength": 64
    },
    "raw_text": {
      "type": "string"
    },
    "material_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    }
  },
  "required": [
    "input_token",
    "raw_text",
    "material_ids"
  ],
  "additionalProperties": false,
  "anyOf": [
    {
      "properties": {
        "raw_text": {
          "minLength": 1
        }
      }
    },
    {
      "properties": {
        "material_ids": {
          "minItems": 1
        }
      }
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "input_token": "example",
  "raw_text": "기타 레슨",
  "material_ids": []
}
```

### 정상 응답

**`StructureResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.input_token | 필수 | string | `{"type":"string","minLength":1,"maxLength":64}` |
| $.input_digest | 필수 | 참조 Digest | `{}` |
| $.candidates | 필수 | array | `{"type":"array","minItems":0}` |
| $.candidates[] | 요소 | 참조 StructuredCandidate | `{}` |
| $.issues | 필수 | array | `{"type":"array","minItems":0}` |
| $.issues[] | 요소 | 참조 StructureIssue | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "input_token": {
      "type": "string",
      "minLength": 1,
      "maxLength": 64
    },
    "input_digest": {
      "$ref": "#/$defs/Digest"
    },
    "candidates": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/StructuredCandidate"
      },
      "minItems": 0
    },
    "issues": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/StructureIssue"
      },
      "minItems": 0
    }
  },
  "required": [
    "input_token",
    "input_digest",
    "candidates",
    "issues"
  ],
  "additionalProperties": false,
  "description": "Response belongs only to exact request input_token and server-calculated input_digest over exact original text and submitted immutable material identities/digests; current editor snapshot must match. Issues and alternative candidates are non-authoritative."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "input_token": "example",
  "input_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "candidates": [],
  "issues": []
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

Optional stateless computation; A14 material refs when needed; no source ID, no lesson/work create, no automatic save; explicit selection by user.; response candidates remain local until explicit selection/edit; N02 local view, N03 local correction; no W05 or W02 roundtrip required for pre-platform use.; U04: exact current input token/digest and snapshot; Unicode scalar TEXT offsets [start,end) bounded by exact original text and grounded value, MATERIAL origin exact supplied authorized readable immutable material/region. Validate rights for model processing separately; no external processing without approved policy. Duplicate/conflicting candidates remain unresolved choices, no auto select/apply. No structure for already typed values; unavailable/manual path independent. No raw input/archive or durable write.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

