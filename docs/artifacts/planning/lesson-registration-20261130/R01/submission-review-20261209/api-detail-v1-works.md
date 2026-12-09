# 기존 v1 API 상세 명세 — works

기존 RB03 **설계 계약**의 상세 전개. 신규 v2 정책이나 실제 구현 전체의 확정 명세가 아니다. https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json의 정확한 타입 정의 및 https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json의 경로별 guard·트랜잭션을 따른다. 실제 구현 경로 존재는 별개로 표시하며 일치 시험을 뜻하지 않는다. 요청 헤더/상태·타임아웃은 [공통 규칙 및 구현 경계](./api-detail-index.md) 참조. JSON은 합성 구조 예시이고 실제 권한·정상 업무 성공을 의미하지 않는다. 경로/쿼리 값의 JSON 표시는 파라미터 집합이며 HTTP body가 아니다.

## W01 POST /v1/works

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 업무 요청 및 목표 선택·준비 생성 |
| 요구/사용 화면 | US16, US17, US18, US22, US26, US31, US32, US33, US34, US35, US42, US43, US21, US28 / UI03, UI04, UI05, UI07, UI06 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 201, 200, 202 |
| 트랜잭션 | TX02A |
| 전환 | CHANGE; 준비 요청 및 결과 종료. 기존 WorkCreate request_key 필수 제거 후보, 원래 WorkView compatibility. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`WorkCreate`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.environment | 필수 | 참조 Environment | `{}` |
| $.lesson_id | 선택 | 참조 UUID | `{}` |
| $.goals | 필수 | array | `{"type":"array","minItems":1}` |
| $.goals[] | 요소 | 참조 GoalIntentInput | `{}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "environment": {
      "$ref": "#/$defs/Environment"
    },
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "goals": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/GoalIntentInput"
      },
      "minItems": 1
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "environment",
    "goals",
    "request_key"
  ],
  "additionalProperties": false,
  "description": "One exact lesson context or target-only context, explicit goals only. For multi-lesson selection UI issues independent explicitly grouped requests, each with stable key, no persisted batch or global atomicity. Required LATEST only for information-dependent goal."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "environment": "ACTUAL",
  "goals": [
    {
      "platform_id": "PL07",
      "goal_key": "0",
      "operation": "REGISTER",
      "target": {
        "kind": "EXISTING",
        "target_id": "550e8400-e29b-41d4-a716-446655440000",
        "path": "",
        "parent_target_id": "550e8400-e29b-41d4-a716-446655440000"
      }
    }
  ],
  "request_key": "0"
}
```

### 정상 응답

**`WorkCommandView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.receipt | 필수 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $.receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $.current_work | 선택 | 참조 WorkView | `{}` |
| $.projection_unavailable | 선택 | 조건/분기 | `{"enum":["CURRENT_WORK_UNAVAILABLE","CURRENT_ACCESS_UNAVAILABLE"]}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]}}},"then":{"oneOf":[{"required":["current_work"],"not":{"anyOf":[{"required":["projection_unavailable"]}]}},{"required":["projection_unavailable"],"not":{"anyOf":[{"required":["current_work"]}]}}]},"else":{"not":{"anyOf":[{"required":["projection_unavailable"]}]}}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"REJECTED"}},"required":["state"]}}},"then":{"not":{"anyOf":[{"required":["current_work"]}]}}}` |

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
                  "type": "string",
                  "enum": [
                    "WORK_CREATE",
                    "WORK_EDIT"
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
    "current_work": {
      "$ref": "#/$defs/WorkView"
    },
    "projection_unavailable": {
      "enum": [
        "CURRENT_WORK_UNAVAILABLE",
        "CURRENT_ACCESS_UNAVAILABLE"
      ]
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
      "then": {
        "oneOf": [
          {
            "required": [
              "current_work"
            ],
            "not": {
              "anyOf": [
                {
                  "required": [
                    "projection_unavailable"
                  ]
                }
              ]
            }
          },
          {
            "required": [
              "projection_unavailable"
            ],
            "not": {
              "anyOf": [
                {
                  "required": [
                    "current_work"
                  ]
                }
              ]
            }
          }
        ]
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "projection_unavailable"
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
              "state": {
                "const": "REJECTED"
              }
            },
            "required": [
              "state"
            ]
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "current_work"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "Immutable prior WORK_CREATE/EDIT receipt is independent of currently authorized projection. Committed result may be returned with explicit projection_unavailable; no re-execution or current assertion. Pending not commit."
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

Server resolves goal key and rule/profile; optional exact owned LATEST only for information-dependent goal; explicit READ STATUS/EFFECT query; no arbitrary provider URL; no external effect/acceptance; no required lesson for target-only work.; reserve/replay WORK_CREATE command before state effects; current_work is separate current projection, not immutable historical receipt.; WORK_CREATE receipt before stale validation; current access/work/link projections separate.; U04: I2 exact applicable field resolution only; explicit work > exact verified target override > platform default > common; CLEAR stops, missing inherits; price PATCH only on exact lower scoped matching currency/basis; mismatch/partial unresolved, never silent fallback/conversion. U09 completes exact preparation.; U07: explicit existing verified managed candidate input normalized to canonical target identity under exact scope guard and TX02A/TX03A; if absent establish only verified unbound identity/required parent anchor using existing account row. No implicit management link or APPLIED. Public allowed read uses locator/collection without fabricated account/target. U08 validates support and selection.; U08: one lesson context or target-only work, explicitly chosen exact goals only; UI groups multi-lesson selection into independent W01 keys/receipts, no persisted batch or cross-work atomicity. Validate registry goal_key/platform/operation/target/query path and scope; missing required LATEST blocks affected readiness, no fake lesson/form for unrelated work. Business held reasons scoped per goal; no O39/O48/result or external effect. Same-key replay returns immutable receipt and authorized current view or explicit projection unavailable.; U09: I1 exact verified goal rules/field applicability and I2 only exact relevant confirmed LATEST when information required; typed source precedence and exact provenance/field requirements, independent ready/eligible. Missing rule/source or unverified meaning/rights blocks affected only; no fake data or save.; U10: derive expected review and precise comparison only from exact qualified corresponding facts, label last confirmed vs current vs none; no preview side-effect, no implicit approval or provider read on GET. Optional verified official preview remains H06 HOLD.; U12: J-015 explicit fresh READ for original ENDED UNKNOWN or an exact unresolved effect in any original terminal accepted mutation goal: exact canonical prior effect triple (may be targetless) or prior_query_ref for original accepted READ; exact scope/owner/environment/new query and verified support/permission. If prior READ has no exact query record, never fabricate it; offer independent safe read without attributing old result. No mutation plan/re-admission/original execution. New status-only inquiry separate.; U13: Check exact confirmed RESERVED retirement/unlink scope and current lifecycle/link/ref gates before creating or changing affected preparation/new references; only affected candidates held/invalidated, no fake results. Read-only impact alone no restriction; preserve unaffected work and approved inputs.; U14: J-019 explicit new exact selected scope only, no automatic repeat or original ENDED reopen; check prior same canonical effect, partial effects and independently qualified no further/delayed effect before new write, fresh current rule/rights/scope and required LATEST; exact new key. Simple read failure alone does not create a write fence. No old approval/permit reuse.; U15: STATUS follow-up may carry only prior_query_ref; derive original exact accepted UNKNOWN READ scope; no fabricated target/effect. EFFECT still exact prior mutation effect.; U15: Exact nonsecret request key 1..256, same key retrievable via A15, no normalization.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; CP-07/11/12 explicit original-result verification exception: for an original accepted ENDED mutation goal, an exact unresolved effect (UNKNOWN/DISPUTED/unknown attempt) may be verified even when the goal is FAILED or CONFIRMED. For original READ, only exact ENDED UNKNOWN prior_query_ref. For retired lesson, omit lesson_id in new target-only READ; verify exact original owner/environment/platform/account/effect/query and current allowed read path; no new lesson link, ordinary management, new mutation, widened scope, old permit, or session extension. H06 remains HOLD. A confirmed unresolved write fence is never released merely by read failure or direct guidance. Prior goal result rejudgment remains UNKNOWN-only.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.; STATUS prior_query_ref sole anchor allowed, exact original ENDED UNKNOWN READ owner/platform/environment/path/current rights; new read only.

기존 `WORK_CREATE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## W02 PATCH /v1/works/{work_id}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 미수락 목표 선택·준비 변경 |
| 요구/사용 화면 | US16, US17, US18, US19, US20, US21, US22, US24, US29, US31, US32, US33, US34, US35, US42, US43, US28 / UI04, UI05, UI06, UI07 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX02A |
| 전환 | CHANGE; 후속 입력/새 준비; exact basis 보호 유지, 단일 persistent PREPARING worker 아님. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`W02Path`**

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

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`WorkEdit`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.expected_selection_change_no | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.edits | 필수 | array | `{"type":"array","minItems":1}` |
| $.edits[] | 요소 | 참조 GoalEdit | `{}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "expected_selection_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "edits": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/GoalEdit"
      },
      "minItems": 1
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "expected_selection_change_no",
    "edits",
    "request_key"
  ],
  "additionalProperties": false,
  "description": "Only exact unaccepted PREPARING scope before first admission; after admission remaining unaccepted may end/cleanup only. Selection exclusion vs final end independent. Exact CAS and affected basis; replay prior receipt before stale check; no accepted or ENDED reopen."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "expected_selection_change_no": 0,
  "edits": [
    {
      "action": "CHANGE",
      "goal_id": "550e8400-e29b-41d4-a716-446655440000",
      "inherit_fields": [
        "instructor.location"
      ],
      "prep_token": "550e8400-e29b-41d4-a716-446655440000"
    }
  ],
  "request_key": "PL01"
}
```

### 정상 응답

**`WorkCommandView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.receipt | 필수 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $.receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $.current_work | 선택 | 참조 WorkView | `{}` |
| $.projection_unavailable | 선택 | 조건/분기 | `{"enum":["CURRENT_WORK_UNAVAILABLE","CURRENT_ACCESS_UNAVAILABLE"]}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]}}},"then":{"oneOf":[{"required":["current_work"],"not":{"anyOf":[{"required":["projection_unavailable"]}]}},{"required":["projection_unavailable"],"not":{"anyOf":[{"required":["current_work"]}]}}]},"else":{"not":{"anyOf":[{"required":["projection_unavailable"]}]}}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"REJECTED"}},"required":["state"]}}},"then":{"not":{"anyOf":[{"required":["current_work"]}]}}}` |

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
                  "type": "string",
                  "enum": [
                    "WORK_CREATE",
                    "WORK_EDIT"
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
    "current_work": {
      "$ref": "#/$defs/WorkView"
    },
    "projection_unavailable": {
      "enum": [
        "CURRENT_WORK_UNAVAILABLE",
        "CURRENT_ACCESS_UNAVAILABLE"
      ]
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
      "then": {
        "oneOf": [
          {
            "required": [
              "current_work"
            ],
            "not": {
              "anyOf": [
                {
                  "required": [
                    "projection_unavailable"
                  ]
                }
              ]
            }
          },
          {
            "required": [
              "projection_unavailable"
            ],
            "not": {
              "anyOf": [
                {
                  "required": [
                    "current_work"
                  ]
                }
              ]
            }
          }
        ]
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "projection_unavailable"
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
              "state": {
                "const": "REJECTED"
              }
            },
            "required": [
              "state"
            ]
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "current_work"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "Immutable prior WORK_CREATE/EDIT receipt is independent of currently authorized projection. Committed result may be returned with explicit projection_unavailable; no re-execution or current assertion. Pending not commit."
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

Exact selection_change_no, goal IDs and current prep context; only unaccepted goals; exact affected revalidation/approval invalidation; accepted scope frozen; never modifies LATEST implicitly.; ADD only before admission; existing unaccepted PREPARING candidate changed independently before admission; no enlargement of admitted set. Explicitly revalidate on source LATEST changes only affected values; no artificial input reentry.; explicit REPREPARE or END_PREPARATION for exact unaccepted PREPARING only. User disposition SELECTED/EXCLUDED; HELD server-only. Inherit_fields removes work-only overrides; disjoint from answers keys. Exact typed verified alternatives, no silent LATEST write. WORK_EDIT receipt before stale CAS.; WORK_EDIT receipt before stale validation; current access/work/link projections separate.; U04: changed candidate/work answer only exact unaccepted scope; revalidate affected requirements/rights/rules, no implicit lesson save or accepted input modification.; U05: explicit latest save/receipt separate from work-only edit; confirmed current A09 LATEST and exact affected values/rules/rights/impact revalidation only for unaccepted scope; no-change/irrelevant revision change not blanket invalidation.; U06: account selection/reconfirmation uses exact verified account and current unaccepted selection; never retarget previous access generation to different account/goal/permission. Revalidate affected access and review; if new auth necessary H02 held.; U07: same verified candidate selection normalization as W01 only exact unaccepted scope; no retarget accepted inputs, auto-link, auto-match or external effect. Check exact canonical duplicate/unresolved effects independently of similar titles.; U08: ADD/CHANGE/DISPOSITION/REPREPARE before first admission only, exact unaccepted PREPARING. EXCLUDED selection separate from final END_PREPARATION; terminal when explicitly ended or confirmed no viable preparation (not mere uncertainty). ENDED immutable, reason retained, no eligible live basis/token. After accepted_at set only exact remaining unaccepted end/cleanup, new execution uses new W01; accepted set never enlarged. Same-key prior receipt before CAS; no result/attempt or implicit save. Current projection independent.; U09: answer/inherit/alternative CHANGE requires exact current prep_token + selection CAS and current goal scope; alternative_ref only with token (no arbitrary patch/intent), resolve verified currently offered patch server-side, guidance-only alternative cannot be applied. Manual answers explicit typed relevant keys; inherit removes override, CLEAR suppresses lower source; changed scope cannot auto-transfer old answers. Decline locally/no auto exclude. Recompute affected fields/dependencies; material changes invalidate affected review only. No automatic save; reuse explicitly A11/A12.; U10: material scope/value/rule/rights/impact changes invalidate only affected live review basis; decline/exclude/reprepare before admission only. Optional G-004 official preview on explicit preparation/repreparation current token, DISCOVERY/OFFICIAL_PREVIEW internal scoped read only, no provider I/O in TX02A, actual HOLD. No separate durable approval map.; U13: Check exact confirmed RESERVED retirement/unlink scope and current lifecycle/link/ref gates before creating or changing affected preparation/new references; only affected candidates held/invalidated, no fake results. Read-only impact alone no restriction; preserve unaffected work and approved inputs.; U14: Follow-up new candidate only; same exact prior command replay separate. Affected work revalidation and current scope; do not reopen ended or change frozen accepted input.; U15: Exact nonsecret request key 1..256, same key retrievable via A15, no normalization.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; CP-07/11/12 explicit original-result verification exception: for an original accepted ENDED mutation goal, an exact unresolved effect (UNKNOWN/DISPUTED/unknown attempt) may be verified even when the goal is FAILED or CONFIRMED. For original READ, only exact ENDED UNKNOWN prior_query_ref. For retired lesson, omit lesson_id in new target-only READ; verify exact original owner/environment/platform/account/effect/query and current allowed read path; no new lesson link, ordinary management, new mutation, widened scope, old permit, or session extension. H06 remains HOLD. A confirmed unresolved write fence is never released merely by read failure or direct guidance. Prior goal result rejudgment remains UNKNOWN-only.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.; After first admission only exact end/cleanup of remaining unaccepted goals.

기존 `WORK_EDIT` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## W03 POST /v1/access-contexts/authentication

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 인증 및 접근 문맥 처리 |
| 요구/사용 화면 | US22, US23, US24, US31, US32, US33, US34, US35, US42, US48 / UI05, UI08, UIX01, UI07 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX03A |
| 전환 | CHANGE; 임시 원격 auth 기존 OPEN/FINISH/REFRESH/CLOSE/STATUS 유지; 보존 동의/복원/철회 타입 추가 검증, 범용 key 의무 대체. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`AuthRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).action | 필수 | 조건/분기 | `{"const":"OPEN"}` |
| $ (oneOf 1).scope | 필수 | 참조 AuthScope | `{}` |
| $ (oneOf 1).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).action | 필수 | string | `{"type":"string","enum":["FINISH","REFRESH","CLOSE"]}` |
| $ (oneOf 2).access_id | 필수 | 참조 UUID | `{}` |
| $ (oneOf 2).generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $ (oneOf 2).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 3).action | 필수 | 조건/분기 | `{"const":"STATUS"}` |
| $ (oneOf 3).access_id | 필수 | 참조 UUID | `{}` |
| $ (oneOf 3).generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "OPEN"
        },
        "scope": {
          "$ref": "#/$defs/AuthScope"
        },
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        }
      },
      "required": [
        "action",
        "scope",
        "request_key"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "type": "string",
          "enum": [
            "FINISH",
            "REFRESH",
            "CLOSE"
          ]
        },
        "access_id": {
          "$ref": "#/$defs/UUID"
        },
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
        "action",
        "access_id",
        "generation",
        "request_key"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "STATUS"
        },
        "access_id": {
          "$ref": "#/$defs/UUID"
        },
        "generation": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "action",
        "access_id",
        "generation"
      ],
      "additionalProperties": false
    }
  ],
  "description": "Existing auth actions; server derives scope/owner and phase; STATUS read-only. H02 SNS/new auth/official delegation not enabled. No credentials or arbitrary external URL."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "action": "OPEN",
  "scope": {
    "purpose": "WORK_GOAL",
    "work_id": "550e8400-e29b-41d4-a716-446655440000",
    "goal_id": "550e8400-e29b-41d4-a716-446655440000",
    "expected_selection_change_no": 0
  },
  "request_key": "PL01"
}
```

### 정상 응답

**`AuthResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).action | 필수 | 조건/분기 | `{"const":"STATUS"}` |
| $ (oneOf 1).current | 필수 | 참조 AuthView | `{}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).action | 필수 | 조건/분기 | `{"const":"OPEN"}` |
| $ (oneOf 2).receipt | 필수 | 조건/분기 | `{}` |
| $ (oneOf 2).receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 2).receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 2).current | 선택 | 참조 AuthView | `{}` |
| $ (oneOf 2).grant | 선택 | 참조 ViewerGrant | `{}` |
| $ (oneOf 2) (allOf 1) | 분기 | 조건/분기 | `{"if":{"required":["grant"]},"then":{"required":["current"],"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]},"current":{"properties":{"state":{"const":"HUMAN"}},"required":["state"]}}}}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 3).action | 필수 | 조건/분기 | `{"const":"FINISH"}` |
| $ (oneOf 3).receipt | 필수 | 조건/분기 | `{}` |
| $ (oneOf 3).receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 3).receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 3).current | 선택 | 참조 AuthView | `{}` |
| $ (oneOf 4) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 4).action | 필수 | 조건/분기 | `{"const":"REFRESH"}` |
| $ (oneOf 4).receipt | 필수 | 조건/분기 | `{}` |
| $ (oneOf 4).receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 4).receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 4).current | 선택 | 참조 AuthView | `{}` |
| $ (oneOf 4).grant | 선택 | 참조 ViewerGrant | `{}` |
| $ (oneOf 4) (allOf 1) | 분기 | 조건/분기 | `{"if":{"required":["grant"]},"then":{"required":["current"],"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]},"current":{"properties":{"state":{"const":"HUMAN"}},"required":["state"]}}}}` |
| $ (oneOf 5) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 5).action | 필수 | 조건/분기 | `{"const":"CLOSE"}` |
| $ (oneOf 5).receipt | 필수 | 조건/분기 | `{}` |
| $ (oneOf 5).receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 5).receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $ (oneOf 5).current | 선택 | 참조 AuthView | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "STATUS"
        },
        "current": {
          "$ref": "#/$defs/AuthView"
        }
      },
      "required": [
        "action",
        "current"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "OPEN"
        },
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
                      "const": "AUTH_OPEN"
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
        "current": {
          "$ref": "#/$defs/AuthView"
        },
        "grant": {
          "$ref": "#/$defs/ViewerGrant"
        }
      },
      "required": [
        "action",
        "receipt"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "required": [
              "grant"
            ]
          },
          "then": {
            "required": [
              "current"
            ],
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
              },
              "current": {
                "properties": {
                  "state": {
                    "const": "HUMAN"
                  }
                },
                "required": [
                  "state"
                ]
              }
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "FINISH"
        },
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
                      "const": "AUTH_FINISH"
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
        "current": {
          "$ref": "#/$defs/AuthView"
        }
      },
      "required": [
        "action",
        "receipt"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "REFRESH"
        },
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
                      "const": "AUTH_REFRESH"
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
        "current": {
          "$ref": "#/$defs/AuthView"
        },
        "grant": {
          "$ref": "#/$defs/ViewerGrant"
        }
      },
      "required": [
        "action",
        "receipt"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "required": [
              "grant"
            ]
          },
          "then": {
            "required": [
              "current"
            ],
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
              },
              "current": {
                "properties": {
                  "state": {
                    "const": "HUMAN"
                  }
                },
                "required": [
                  "state"
                ]
              }
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "CLOSE"
        },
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
                      "const": "AUTH_CLOSE"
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
        "current": {
          "$ref": "#/$defs/AuthView"
        }
      },
      "required": [
        "action",
        "receipt"
      ],
      "additionalProperties": false
    }
  ],
  "description": "Immutable receipt vs authorized current view vs fresh grant; grant only fresh successful OPEN/REFRESH (not replay), exact owner/access generation/origin/expiry. STATUS no command, grant or provider I/O."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "action": "OPEN",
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

Account-link-only or exact work/goal scope; no fake work for auth-only; exact current access_id/generation for finish/refresh/close; same-origin memory-only viewer grant only open/refresh; current owner/platform/env and verified permissions; viewer close vs actual revoke separate; no business acceptance.; grant only OPEN/REFRESH while HUMAN, expiry+generation+owner+single-use verified; FINISH/CLOSE never grant; verified account independent from work permission and disposal; no auth-only work row.; verification may produce authorized identity evidence without external account link; A20 explicit link separately. Replay never reissues consumed grant: return safe current state, explicit REFRESH with exact current generation only under approved conditions; no secret in command receipt/history.; STATUS stored-only exact authorized access/generation including auth-only blocked/PENDING cleanup; no grant or external I/O; verification may precede link.; U06: E-001 verified public read needs no access row; explicit ACCOUNT_LINK auth-only or exact current unaccepted WORK_GOAL. Persist exact nonsecret auth_phase in current scope; derive current view, no client phase. OPEN new valid prestart context generation, HUMAN only confirmed exclusive viewer control. REFRESH exact current HUMAN rotates one-use grant, invalidates prior without extending session. FINISH exact HUMAN fences human input/grants BEFORE VERIFYING independent identity/session/target/permission; CLOSE prestart only exact fence/block; viewer detach/grant expiry != CLOSE; actual auth timeout closes/fences or UNKNOWN if unconfirmed. STATUS exact stored current state only, no provider I/O/grant/keepalive. Account NOT_SPECIFIED only independently identified candidate without expected comparison; auth-only restricted USABLE NOT_APPLICABLE never effect permission. Wrong/unknown account or goal permission blocks affected effect; no fake linked ID; user selection A20/W02 separately. Use existing AUTH_* exact command receipt before stale; 200 terminal receipt + optional current view, 202 reserved; fresh transient grant only on successful new OPEN/REFRESH HUMAN; replay never grant or repeat runtime effects. All protected use current OWN owner and exact access generation/expiry/scope; grant same-origin memory only, never URL/log/DB. H02/SNS/re-auth/official delegation/actual runtime remain HOLD.; U13: No new OPEN/REFRESH/FINISH/protected use for conflicting confirmed retire/unlink reservation as applicable or accepted inactive scope; existing accepted work may only follow frozen safe scope until actual authorization lost or scoped stop, not new effects through revoked access. Actual rights loss fences immediately independent of pending deletion. STATUS stored only under current OWN; blocked/expired old generation never reused; new auth new generation only with current valid scope, H02/H06.; CP-07/11/12 explicit original-result verification exception: for an original accepted ENDED mutation goal, an exact unresolved effect (UNKNOWN/DISPUTED/unknown attempt) may be verified even when the goal is FAILED or CONFIRMED. For original READ, only exact ENDED UNKNOWN prior_query_ref. For retired lesson, omit lesson_id in new target-only READ; verify exact original owner/environment/platform/account/effect/query and current allowed read path; no new lesson link, ordinary management, new mutation, widened scope, old permit, or session extension. H06 remains HOLD. A confirmed unresolved write fence is never released merely by read failure or direct guidance. Prior goal result rejudgment remains UNKNOWN-only.; CLOSED/BLOCKED exact generation access BLOCKED/UNUSABLE, session UNUSABLE or null; cleanup separate, no old grant.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## W04 POST /v1/works/{work_id}/acceptance

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 명시 업무 수락 |
| 요구/사용 화면 | US29, US30, US31, US32, US33, US34, US35, US36, US42, US43 / UI05, UI07, UIX03, UI06 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX02B |
| 전환 | CHANGE; 정확 준비/승인+goal, 원자 수락/단일 수행권; no mandatory generic key, exact partition. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`W04Path`**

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

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`AcceptRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.expected_selection_change_no | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.goals | 필수 | array | `{"type":"array","minItems":1,"uniqueItems":true}` |
| $.goals[] | 요소 | 참조 AcceptGoal | `{}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "expected_selection_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "goals": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/AcceptGoal"
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "expected_selection_change_no",
    "goals",
    "request_key"
  ],
  "additionalProperties": false,
  "description": "Exact explicit requested subset; unique goal_id by gateway even if JSON objects differ; one work, current selection CAS; no implicit SELECTED all. Exact request digest includes scope and complete selected intents/approval and consent, stable per explicit user request; same-key receipt before stale."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "expected_selection_change_no": 0,
  "goals": [
    {
      "goal_id": "550e8400-e29b-41d4-a716-446655440000",
      "intent": "MUTATION_APPROVAL",
      "approve_scope": true,
      "review_scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "consents": []
    }
  ],
  "request_key": "PL01"
}
```

### 정상 응답

**`AcceptanceResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"WORK_ACCEPT"}` |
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
              "const": "WORK_ACCEPT"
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

Exact goals and reviewed per-goal basis; server-side current permission, approval+effect scope for mutation; explicit query only for READ; idempotency before stale check; atomically freeze selection, move prepared values, record evidence/state/receipt; partial goal acceptance with exact per-goal outcome; no repeated effects; actual HOLD.; READ_REQUEST cannot include mutation approval; mutation scope true and exact review digest required, information approval true and exact info digest/token only if applicable, all required consents exact; review values/effects rendered before click. Default no separate durable approval wait; same TX02B records explicit approval and acceptance. Separate approval stage/withdrawal H03 remains HOLD.; immutable WORK_ACCEPT receipt includes accepted_goal_ids + not_accepted reason per goal, exact requested partition. Same receipt returned by A15 after response loss, current progress only W05. Server derives effect performer and required consent; DIRECT handoff and effect fence only after accepted scope and exact permission.; WORK_ACCEPT receipt before stale validation; current access/work/link projections separate.; U02-05: preference or absent separate screen never substitutes for review or explicit applicable approval; no accepted scope change.; U05: if admission depends on preceding LATEST save, require confirmed current basis and affected review/approval; save success itself not admission, no accepted-input rewrite.; U06: authenticated/linked/account candidate or auth-only NOT_APPLICABLE not management permission; exact current goal/target/operation/expiry permission and matching scope required independently of applicable approval. Public allowed read only verified NOT_REQUIRED; no effect until exact gates.; U08 handoff: first actual admission atomically sets accepted_at and freezes exact accepted set; no later enlargement/re-admission in same work. Remaining unaccepted not results; new intended execution uses new W01. U10 verifies per-work explicit selection/approval and partial outcomes across UI-grouped work requests.; U09 handoff: verify exact current confirmed LATEST when required and compare material relevant values/rule/rights/impact/approval scope under current source fence; unrelated revision not automatic reapproval; stale unresolved basis blocks affected admission. Freeze final typed inputs, relevant origin/evidence and source basis only, not mutable answers/full source. U10 final admission review.; U10: exact unique requested goal IDs, current selected unaccepted PREPARING and explicit applicable approval/read. Scope digest exact actor/work/goal/environment/target/effects/performer/impact/rule/consent requirements; info digest exact relevant final typed values/paths/media/rights/provenance, separate. No-info mutation scope approval only; READ_REQUEST exact selected query/version no mutation approval. Exact current source/access/rights/deletion/claim and shared dependencies checked under deterministic lock. Well-formed evaluated zero/partial/full admission COMMITTED receipt exact disjoint exhaustive requested partition; zero leaves accepted_at null, no accepted input/result. Command-level REJECTED no partition; same-key replay before stale. Nonempty first admission freezes accepted set once, per-goal evidence and exact initial RESERVED/NOT_ATTEMPTED/UNDETERMINED effects or READ query/attempt; no dispatch/attempt or provider I/O. No pending approval column/duplicate accepted timestamp. UI one explicit grouped click per captured work/goal bases and stable keys; per-work decision not cross-work atomicity. No actual external effect activation; H-001 rechecks frozen input safety without rebasing.; U11 effect plan/performer immutable, verified compound action allowed; no dispatch or new approval on already accepted scope.; U12: Admit explicit follow-up READ as independent work with frozen exact query, no mutation approval or old claim reopening; repeat exact prior-scope validation and current allowed read, H06 HOLD. Unknown write fence does not forbid independently safe reads.; U13: K-025/G-016/G-017/G-021 shared conflict gate: lock canonical accounts before owner/affected rows; resolve exact full dependency overlap with confirmed RESERVED retirement/unlink commands including account, lesson, external account, binding incarnation, material and effect scopes; block conflicting new admission only, evaluate independent candidates; no rejection based on unrelated pending command. After accepted retirement lifecycle/link authority prevents conflicting use. Same transaction checks actual security restriction/access permission and unresolved write claims separately.; U13 Conflict is actual incompatibility, not any shared reference: resolve the exact resource/path/incarnation whose use or mutation would be invalidated, ended, denied or destructively changed by the confirmed operation, and the accepted/new goal's required resources/effects (including approved shared impact). Merely referencing the same material, identity or target while removing only a different lesson's link/reference does not conflict if its continued validity/access and proof are protected. Material retirement is separate and requires all protected references absent; unknown actual overlap blocks only the possible affected scope. Do not reserve or lock other owner/lesson work merely because a common material or canonical identity is present.; U14: J-020 recheck exact newly selected goals, prior unresolved/partial and actual affected scope, current permission/rights/support, applicable new approval or exact READ intent; no auto acceptance from prior result or incident resolution.; U15: Exact nonsecret request key 1..256, same key retrievable via A15, no normalization.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; CP-07/11/12 explicit original-result verification exception: for an original accepted ENDED mutation goal, an exact unresolved effect (UNKNOWN/DISPUTED/unknown attempt) may be verified even when the goal is FAILED or CONFIRMED. For original READ, only exact ENDED UNKNOWN prior_query_ref. For retired lesson, omit lesson_id in new target-only READ; verify exact original owner/environment/platform/account/effect/query and current allowed read path; no new lesson link, ordinary management, new mutation, widened scope, old permit, or session extension. H06 remains HOLD. A confirmed unresolved write fence is never released merely by read failure or direct guidance. Prior goal result rejudgment remains UNKNOWN-only.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.; RC-01/02: admission and retirement serialize on identical exact owner/lesson plus applicable canonical locks; after locks re-evaluate current lifecycle/reservation and approval basis. If retirement wins, no new admission; if admission wins, preserve its frozen input/receipt/claim and re-evaluate retirement impact; material impact change requires fresh explicit approval.; No subsequent admission to same work.

기존 `WORK_ACCEPT` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## W05 GET /v1/works/{work_id}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 저장된 업무 상세·진행·결과 조회 |
| 요구/사용 화면 | US15, US19, US21, US26, US27, US28, US29, US30, US31, US32, US33, US34, US35, US36, US37, US38, US40, US41, US42, US43, US44, US18, US16, US17, US20, US45 / UI05, UI06, UI07, UIX04 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; work/record ref 기존 경로 유지 후보, 실제 실행 대기와 사용자 행동 필요 결과 구별. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`W05Path`**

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

**`WorkDetailQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.goal_id | 선택 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "goal_id": {
      "$ref": "#/$defs/UUID"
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

**`WorkView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.work_id | 필수 | 참조 UUID | `{}` |
| $.environment | 필수 | 참조 Environment | `{}` |
| $.lesson_id | 선택 | 참조 UUID | `{}` |
| $.selection_change_no | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.goals | 필수 | array | `{"type":"array","minItems":0}` |
| $.goals[] | 요소 | 참조 WorkGoalView | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"goals":{"contains":{"properties":{"item":{"properties":{"accepted":{"const":true}},"required":["accepted"]}},"required":["item"]}}},"required":["goals"]},"then":{"properties":{"goals":{"items":{"if":{"properties":{"item":{"properties":{"accepted":{"const":false}},"required":["accepted"]}},"required":["item"]},"then":{"required":["next_action"],"properties":{"review":{"properties":{"eligible":{"const":false}},"not":{"required":["basis"]}},"next_action":{"enum":["NEW_WORK_REQUIRED","HOLD","NO_ACTION"]}}}}}}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "environment": {
      "$ref": "#/$defs/Environment"
    },
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "selection_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "goals": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/WorkGoalView"
      },
      "minItems": 0
    }
  },
  "required": [
    "work_id",
    "environment",
    "selection_change_no",
    "goals"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "goals": {
            "contains": {
              "properties": {
                "item": {
                  "properties": {
                    "accepted": {
                      "const": true
                    }
                  },
                  "required": [
                    "accepted"
                  ]
                }
              },
              "required": [
                "item"
              ]
            }
          }
        },
        "required": [
          "goals"
        ]
      },
      "then": {
        "properties": {
          "goals": {
            "items": {
              "if": {
                "properties": {
                  "item": {
                    "properties": {
                      "accepted": {
                        "const": false
                      }
                    },
                    "required": [
                      "accepted"
                    ]
                  }
                },
                "required": [
                  "item"
                ]
              },
              "then": {
                "required": [
                  "next_action"
                ],
                "properties": {
                  "review": {
                    "properties": {
                      "eligible": {
                        "const": false
                      }
                    },
                    "not": {
                      "required": [
                        "basis"
                      ]
                    }
                  },
                  "next_action": {
                    "enum": [
                      "NEW_WORK_REQUIRED",
                      "HOLD",
                      "NO_ACTION"
                    ]
                  }
                }
              }
            }
          }
        }
      }
    }
  ],
  "description": "Exact persisted accepted_at governs unaccepted remainder even with filtered goals; no live approval basis, next_action NEW_WORK_REQUIRED/HOLD/NO_ACTION; old work end/cleanup only."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "work_id": "550e8400-e29b-41d4-a716-446655440000",
  "environment": "ACTUAL",
  "selection_change_no": 0,
  "goals": []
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

No external calls; unaccepted vs accepted phase/result, effect/access/query distinct. Return exact progress only when known for applicable goal; no fake target or result. FC02 target-less prior effect resolved by work/goal/effect.; for accepted READ expose independent attempt and query outcome; exact guide/direct step and import candidates derived only from qualified allowed evidence; stored GET never issues permit or initiates provider call. AVAILABLE direct step reflects previously committed exclusive permit/fence, no duplicate system execution.; U02-05: preference presentation only, use current A05 setting; required review values/effects/scope/impact remain; no inferred approval.; U07: stored-only authorized import candidates derived from exact qualified PRESENT source facts/identity/query and mapping rule; no external read, implicit edit/save/link or APPLIED from import.; U08: preaccept HELD/EXCLUDED/ENDED reason and verified guide only; readiness independent of route eligibility. No result, execution progress, effect or live approval/token after preaccept ENDED. Stored view never dispatches provider or direct step from guide.; U09: derive current authorized review field_requirements, selected typed values and compact origin/qualified proof from exact preparation; mark unknown applicability/blocked issue explicitly. Stored-only GET cannot claim stale ready/approval basis after current source/rules/rights change unless verified equivalence; suppress stale live basis and indicate scoped reprepare; no writes or provider query.; U10: comparison baseline LAST_CONFIRMED/CURRENT_QUALIFIED/NONE per field, exact qualified path/unit/proof, NEW no prior, UNKNOWN reason; expected vs verified official read-only preview token/proof distinct, stale or unqualified official fallback EXPECTED; preview preference not review bypass. Accepted frozen review historical only, eligible=false/no live basis; no provider call, approval or mutation.; U11 direct_step.effect_ids exact unique nonempty already committed dispatch bundle, same frozen DIRECT performer. AVAILABLE only existing valid controlled single-use gate + permit_evidence_id, no new permit or external call on GET; WAITING/OBSERVATION_REQUIRED/BLOCKED from exact evidence. No uncontrolled one-shot assertion. Show scoped safety stop/unknown and qualified progress, no completion inferred.; U12: Stored-only goal/effect/query/access and result evidence: accepted mutation shows every exact planned effect including partial/UNKNOWN, READ independent attempt/outcome. ENDED no live progress/direct step; historical terminal proof and current observation separate. Scoped next action, exact accessible references only; query-derived effect optional, original outcome unchanged until J-017. No auto polling external provider (internal status polling only).; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; U14: Derive current relevant scoped problem_records from existing ERROR evidence, current safe next_action from actual guards/EP, not from old error alone. Keep preparation issue, response, admitted result, later observation, access and cleanup separate; unknown/partial preserved. No new action/permit, external query or retry on GET.; CP-11/12: active verified OWN owner may access exact retained prior accepted work/result/evidence or original receipt linked to a DELETING/DELETED lesson until applicable retention ends; do not rehydrate active lesson, grant new mutation, or allow post-account-retirement ordinary access. Missing/expired evidence explicit, not no effect.; Retained prior work exact scoped view and unresolved individual effect remain available for permitted read, including terminal FAILED/CONFIRMED; original terminal goal remains immutable except UNKNOWN with sufficient original proof. No active lesson body after retire.; EX-01: accepted READ projection obeys ReadExecution and WorkGoalView pair conditions; no success from query receipt alone.; RB006 exact stored accepted_at governs even filtered single goal: unaccepted remainder no live eligibility/basis; next_action NEW_WORK_REQUIRED/HOLD/NO_ACTION; no old admission/edit CTA. Explicit new W01/W02 revalidate selected qualified values, no old approval/permit/token transfer. RB010 initial ACCEPTED no attempted result or assessment.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## W06 GET /v1/works

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 저장된 업무 목록 |
| 요구/사용 화면 | US16, US37, US30, US45 / UI03, UI06, UI07 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 목록/필터 기존 목적 유지, PREPARING 등 표현 검토. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

**`WorkPageQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.limit | 선택 | integer | `{"type":"integer","minimum":1,"maximum":100}` |
| $.cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |
| $.lesson_id | 선택 | 참조 UUID | `{}` |
| $.phase | 선택 | string | `{"type":"string","enum":["PREPARING","ACCEPTED","EXECUTING","VERIFYING","ENDED"]}` |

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
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "phase": {
      "type": "string",
      "enum": [
        "PREPARING",
        "ACCEPTED",
        "EXECUTING",
        "VERIFYING",
        "ENDED"
      ]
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

**`WorkPage`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.items | 필수 | array | `{"type":"array","minItems":0}` |
| $.items[] | 요소 | 참조 WorkListItem | `{}` |
| $.next_cursor | 선택 | string | `{"type":"string","minLength":1}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/WorkListItem"
      },
      "minItems": 0
    },
    "next_cursor": {
      "type": "string",
      "minLength": 1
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

Exact scope, stable created_at DESC/work_id DESC ordering; no external call; A17 complete-scope counts independent of page.; U12: Full exact per-work counts, stored only; zero admitted is not all complete; page order is not external observation order. List never triggers confirmation query.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; CP-11/12: active verified OWN owner may access exact retained prior accepted work/result/evidence or original receipt linked to a DELETING/DELETED lesson until applicable retention ends; do not rehydrate active lesson, grant new mutation, or allow post-account-retirement ordinary access. Missing/expired evidence explicit, not no effect.; RB005/009 same completion constraints, exact arithmetic and per-work environment.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

