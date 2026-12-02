# DB JSONB 상세 사전 09 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_command_scope

For AUTH_* exact owner, kind, key, input digest and resolved account-only or work-goal/selection scope or exact access_id/generation. No credential/grant/secret.; U13: Confirmed internal retirement/unlink uses exact target_scope + impact_ref in existing RESERVED command as sole pre-admission conflict fence, owner row from command owner_id. ACCOUNT_RETIRE has no fake child scope. Reserve only after valid explicit authorized confirmation of exact root/current impact, derive dependency conflict under common canonical/owner locks. No fence from read-only impact or rejected invalid request. Known blocked/stale/rejected command closes only own reservation atomically; unresolved processing remains reserved and blocks exact conflicts. Active lifecycle/relation and actual security fence independent; no new gate table/column.; U13 exact target unlink scope_path server-derived from bound approved relation (not client free input), account-wide retirement stores no fabricated child refs. Exact scope checked before durable reservation.

**형식:** object · **제약:** 필수 키 `action`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `action` | 정확 명령 | 필수 | [CommandKind](DB-JSON-09-RB03.md#schema-commandkind) | 참조 [CommandKind](DB-JSON-09-RB03.md#schema-commandkind) | `"WORK_CREATE"` |
| `lesson_id` | 레슨 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `work_id` | 요청 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `target_id` | 외부 대상 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `scope_path` | 세부 범위 | 선택/조건부 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |
| `external_account_id` | 정확 명령 관련 객체/연결 식별자 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `access_id` | 정확 명령 관련 객체/연결 식별자 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `binding_token` | 정확 명령 관련 객체/연결 식별자 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `platform_id` | 대상 미확정 탐색/인증의 정확 플랫폼 | 선택/조건부 | string | 허용 `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` |
| `environment` | 정확 실행 환경 | 선택/조건부 | string | 허용 `MOCK`, `ACTUAL` | `"MOCK"` |
| `generation` | 명령 당시 접근 세대 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `material_id` | 권리 확인 대상 정확 자료 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000003"` |
| `impact_ref` | 명시 승인한 정확 삭제/해제 영향 참조 | 선택/조건부 | string | 최소 길이 1 | `"mock-impact-a"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "action": "WORK_CREATE"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "action": {
      "$ref": "#/$defs/CommandKind"
    },
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "scope_path": {
      "$ref": "#/$defs/Pointer"
    },
    "external_account_id": {
      "$ref": "#/$defs/UUID"
    },
    "access_id": {
      "$ref": "#/$defs/UUID"
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    },
    "platform_id": {
      "type": "string",
      "enum": [
        "PL01",
        "PL02",
        "PL03",
        "PL04",
        "PL05",
        "PL06",
        "PL07"
      ]
    },
    "environment": {
      "type": "string",
      "enum": [
        "MOCK",
        "ACTUAL"
      ]
    },
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "material_id": {
      "$ref": "#/$defs/UUID"
    },
    "impact_ref": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "action"
  ],
  "additionalProperties": false,
  "description": "For AUTH_* exact owner, kind, key, input digest and resolved account-only or work-goal/selection scope or exact access_id/generation. No credential/grant/secret.; U13: Confirmed internal retirement/unlink uses exact target_scope + impact_ref in existing RESERVED command as sole pre-admission conflict fence, owner row from command owner_id. ACCOUNT_RETIRE has no fake child scope. Reserve only after valid explicit authorized confirmation of exact root/current impact, derive dependency conflict under common canonical/owner locks. No fence from read-only impact or rejected invalid request. Known blocked/stale/rejected command closes only own reservation atomically; unresolved processing remains reserved and blocks exact conflicts. Active lifecycle/relation and actual security fence independent; no new gate table/column.; U13 exact target unlink scope_path server-derived from bound approved relation (not client free input), account-wide retirement stores no fabricated child refs. Exact scope checked before durable reservation.",
  "allOf": [
    {
      "if": {
        "properties": {
          "action": {
            "const": "LESSON_RETIRE"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_RETIRE"
          }
        }
      },
      "then": {
        "required": []
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_UNLINK"
          }
        }
      },
      "then": {
        "required": [
          "external_account_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "TARGET_UNLINK"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id",
          "target_id",
          "binding_token"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCESS_REVOKE"
          }
        }
      },
      "then": {
        "required": [
          "access_id",
          "generation"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "enum": [
              "ACCOUNT_UNLINK",
              "TARGET_UNLINK",
              "LESSON_RETIRE",
              "ACCOUNT_RETIRE"
            ]
          }
        }
      },
      "then": {
        "required": [
          "impact_ref"
        ]
      },
      "else": {
        "not": {
          "required": [
            "impact_ref"
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "LESSON_RETIRE"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id"
        ],
        "not": {
          "anyOf": [
            {
              "required": [
                "work_id"
              ]
            },
            {
              "required": [
                "target_id"
              ]
            },
            {
              "required": [
                "scope_path"
              ]
            },
            {
              "required": [
                "external_account_id"
              ]
            },
            {
              "required": [
                "access_id"
              ]
            },
            {
              "required": [
                "binding_token"
              ]
            },
            {
              "required": [
                "platform_id"
              ]
            },
            {
              "required": [
                "environment"
              ]
            },
            {
              "required": [
                "generation"
              ]
            },
            {
              "required": [
                "material_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_RETIRE"
          }
        }
      },
      "then": {
        "required": [],
        "not": {
          "anyOf": [
            {
              "required": [
                "lesson_id"
              ]
            },
            {
              "required": [
                "work_id"
              ]
            },
            {
              "required": [
                "target_id"
              ]
            },
            {
              "required": [
                "scope_path"
              ]
            },
            {
              "required": [
                "external_account_id"
              ]
            },
            {
              "required": [
                "access_id"
              ]
            },
            {
              "required": [
                "binding_token"
              ]
            },
            {
              "required": [
                "platform_id"
              ]
            },
            {
              "required": [
                "environment"
              ]
            },
            {
              "required": [
                "generation"
              ]
            },
            {
              "required": [
                "material_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_UNLINK"
          }
        }
      },
      "then": {
        "required": [
          "external_account_id"
        ],
        "not": {
          "anyOf": [
            {
              "required": [
                "lesson_id"
              ]
            },
            {
              "required": [
                "work_id"
              ]
            },
            {
              "required": [
                "target_id"
              ]
            },
            {
              "required": [
                "scope_path"
              ]
            },
            {
              "required": [
                "access_id"
              ]
            },
            {
              "required": [
                "binding_token"
              ]
            },
            {
              "required": [
                "generation"
              ]
            },
            {
              "required": [
                "material_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "TARGET_UNLINK"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id",
          "target_id",
          "binding_token",
          "scope_path"
        ],
        "not": {
          "anyOf": [
            {
              "required": [
                "work_id"
              ]
            },
            {
              "required": [
                "access_id"
              ]
            },
            {
              "required": [
                "generation"
              ]
            },
            {
              "required": [
                "material_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCESS_REVOKE"
          }
        }
      },
      "then": {
        "required": [
          "access_id",
          "generation"
        ],
        "not": {
          "anyOf": [
            {
              "required": [
                "lesson_id"
              ]
            },
            {
              "required": [
                "work_id"
              ]
            },
            {
              "required": [
                "target_id"
              ]
            },
            {
              "required": [
                "scope_path"
              ]
            },
            {
              "required": [
                "binding_token"
              ]
            },
            {
              "required": [
                "material_id"
              ]
            },
            {
              "required": [
                "impact_ref"
              ]
            }
          ]
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-CommandKind

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `LATEST_COMMIT`, `WORK_CREATE`, `WORK_EDIT`, `WORK_ACCEPT`, `AUTH_OPEN`, `AUTH_FINISH`, `AUTH_REFRESH`, `AUTH_CLOSE`, `ACCOUNT_LINK`, `ACCOUNT_UNLINK`, `TARGET_DISCOVERY`, `TARGET_LINK`, `TARGET_UNLINK`, `LESSON_RETIRE`, `ACCOUNT_RETIRE`, `ACCESS_REVOKE`, `ACCOUNT_SETTINGS_UPDATE`, `DRAFT_SAVE`, `MATERIAL_ACQUIRE`, `MATERIAL_RIGHTS_CHECK`, `DRAFT_DISCARD`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"LATEST_COMMIT"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "enum": [
    "LATEST_COMMIT",
    "WORK_CREATE",
    "WORK_EDIT",
    "WORK_ACCEPT",
    "AUTH_OPEN",
    "AUTH_FINISH",
    "AUTH_REFRESH",
    "AUTH_CLOSE",
    "ACCOUNT_LINK",
    "ACCOUNT_UNLINK",
    "TARGET_DISCOVERY",
    "TARGET_LINK",
    "TARGET_UNLINK",
    "LESSON_RETIRE",
    "ACCOUNT_RETIRE",
    "ACCESS_REVOKE",
    "ACCOUNT_SETTINGS_UPDATE",
    "DRAFT_SAVE",
    "MATERIAL_ACQUIRE",
    "MATERIAL_RIGHTS_CHECK",
    "DRAFT_DISCARD"
  ]
}
```

</details>

## SCHEMA-Store_receipt

Wire projection uses kind from command row; per-kind required fields and resolution conditions enforced by gateway. Old receipt never current copy or response delivery. U10 per-kind WORK_ACCEPT evaluated COMMITTED exact nonempty requested partition, zero accepted allowed; command-level REJECTED no partition, gateway validates kind and unique/disjoint exhaustive IDs.; U13: Per-kind U13 receipt semantics same as ScopedReceipt, exact impact evidence via evidence_id and minimal scope, no duplicate current lifecycle/cleanup/affected-ref snapshot.; SC-03: Stored selection_change_no matches wire nonnegative safe integer; rejected receipt always contains reason_code. Per-kind required references and row/receipt consistency remain gateway checks.

**형식:** object · **제약:** 필수 키 `verdict`, `evidence_id`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 정확 처리 판정 | 필수 | string | 허용 `COMMITTED`, `REJECTED` | `"COMMITTED"` |
| `lesson_id` | 관련 레슨 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000002"` |
| `work_id` | 관련 요청 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `accepted_goal_ids` | 정확 수락 목표 ID set | 선택/조건부 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `latest_change_no` | 확정 저장 변경값 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `draft_generation` | 편집 저장 세대 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `reason_code` | 거절/충돌 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `evidence_id` | 근거 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000024"` |
| `resolution` | 거부 vs no_commit_proven | 선택/조건부 | [Store_receipt_resolution](DB-JSON-09-RB03.md#schema-store_receipt_resolution) | 참조 [Store_receipt_resolution](DB-JSON-09-RB03.md#schema-store_receipt_resolution) | `{"kind":"REJECTED","proof_refs":[]}` |
| `not_accepted` | 정확 수락 명령의 미수락 목표와 당시 이유 | 선택/조건부 | array | 원소 중복 금지; 원소: [NotAcceptedGoal](DB-JSON-09-RB03.md#schema-notacceptedgoal) 참조 [NotAcceptedGoal](DB-JSON-09-RB03.md#schema-notacceptedgoal) | `[]` |
| `selection_change_no` | 업무 생성/변경 명령의 당시 확정 번호 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `query_ref` | 명시 지원 조회의 정확 저장 query record 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000031"` |
| `external_account_id` | 명령 확정 당시 정확 참조; 현재 상태 아님 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `access_id` | 명령 확정 당시 정확 참조; 현재 상태 아님 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `binding_token` | 명령 확정 당시 정확 참조; 현재 상태 아님 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `target_id` | 명령 당시 정확 외부 대상 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000005"` |
| `generation` | 명령 당시 접근 세대 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `edit_id` | 확정된 편집본 문맥 식별; 현재 본과 독립 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000014"` |
| `changed` | 해당 편집 저장 명령이 실제 편집본/기준을 바꿨는지 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `true` |
| `material_ids` | 확정 자료 ID 목록; 획득 요청의 순서에 대응 | 선택/조건부 | array | 최소 원소 1; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000003"]` |
| `rights_state` | 권리 확인 명령 당시 판정 | 선택/조건부 | string | 허용 `NEEDS_CONFIRMATION`, `CONFIRMED`, `DENIED` | `"NEEDS_CONFIRMATION"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "COMMITTED",
  "lesson_id": "00000000-0000-4000-8000-000000000002",
  "latest_change_no": 1,
  "evidence_id": "00000000-0000-4000-8000-000000000024"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "verdict": {
      "type": "string",
      "enum": [
        "COMMITTED",
        "REJECTED"
      ]
    },
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "accepted_goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "latest_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "draft_generation": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "resolution": {
      "$ref": "#/$defs/Store_receipt_resolution"
    },
    "not_accepted": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/NotAcceptedGoal"
      },
      "uniqueItems": true
    },
    "selection_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "query_ref": {
      "$ref": "#/$defs/UUID"
    },
    "external_account_id": {
      "$ref": "#/$defs/UUID"
    },
    "access_id": {
      "$ref": "#/$defs/UUID"
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "edit_id": {
      "$ref": "#/$defs/UUID"
    },
    "changed": {
      "type": "boolean"
    },
    "material_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "rights_state": {
      "type": "string",
      "enum": [
        "NEEDS_CONFIRMATION",
        "CONFIRMED",
        "DENIED"
      ]
    }
  },
  "required": [
    "verdict",
    "evidence_id"
  ],
  "additionalProperties": false,
  "description": "Wire projection uses kind from command row; per-kind required fields and resolution conditions enforced by gateway. Old receipt never current copy or response delivery. U10 per-kind WORK_ACCEPT evaluated COMMITTED exact nonempty requested partition, zero accepted allowed; command-level REJECTED no partition, gateway validates kind and unique/disjoint exhaustive IDs.; U13: Per-kind U13 receipt semantics same as ScopedReceipt, exact impact evidence via evidence_id and minimal scope, no duplicate current lifecycle/cleanup/affected-ref snapshot.; SC-03: Stored selection_change_no matches wire nonnegative safe integer; rejected receipt always contains reason_code. Per-kind required references and row/receipt consistency remain gateway checks.",
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "REJECTED"
          }
        },
        "required": [
          "verdict"
        ]
      },
      "then": {
        "required": [
          "reason_code"
        ]
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_receipt_resolution

거부와 독립 미반영 증명 구별

**형식:** object · **제약:** 필수 키 `kind`, `proof_refs`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `kind`, `proof_refs`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 거부 이유 | 필수 | string | 허용 `REJECTED`, `NO_COMMIT_PROVEN`, `FAILED_NO_COMMIT` | `"REJECTED"` |
| `proof_refs` | 독립 증거 | 필수 | array | 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "REJECTED",
  "proof_refs": []
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "kind": {
      "type": "string",
      "enum": [
        "REJECTED",
        "NO_COMMIT_PROVEN",
        "FAILED_NO_COMMIT"
      ]
    },
    "proof_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "uniqueItems": true
    }
  },
  "required": [
    "kind",
    "proof_refs"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "kind": {
            "enum": [
              "NO_COMMIT_PROVEN",
              "FAILED_NO_COMMIT"
            ]
          }
        },
        "required": [
          "kind"
        ]
      },
      "then": {
        "properties": {
          "proof_refs": {
            "minItems": 1
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-NotAcceptedGoal

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 필수 키 `goal_id`, `reason_code`; 정의 외 키 금지; 키 `goal_id`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `goal_id` | 원본 별도 설명 없음 — goal_id / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `reason_code` | 원본 별도 설명 없음 — reason_code / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "goal_id": "00000000-0000-4000-8000-000000000001",
  "reason_code": "x"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "goal_id",
    "reason_code"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_record_source

기록 출처 및 수집/규칙 버전

**형식:** object · **제약:** 필수 키 `kind`, `component`, `revision`, `environment`; 정의 외 키 금지; 키 `kind`, `component`, `revision`, `environment`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | V08 증거 출처 | 필수 | string | 허용 `OFFICIAL_RULE`, `UI_OBSERVATION`, `USER_REPORT`, `MOCK`, `ACTUAL_EFFECT`, `INTERNAL_RECORD` | `"OFFICIAL_RULE"` |
| `component` | 발생 컴포넌트 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `revision` | 빌드/규칙/계측 revision | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `environment` | 근거 발생 환경 | 필수 | string | 허용 `MOCK`, `ACTUAL`, `INTERNAL` | `"MOCK"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "OFFICIAL_RULE",
  "component": "mock-choice-1",
  "revision": "mock-choice-1",
  "environment": "MOCK"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "kind": {
      "type": "string",
      "enum": [
        "OFFICIAL_RULE",
        "UI_OBSERVATION",
        "USER_REPORT",
        "MOCK",
        "ACTUAL_EFFECT",
        "INTERNAL_RECORD"
      ]
    },
    "component": {
      "type": "string",
      "minLength": 1
    },
    "revision": {
      "type": "string",
      "minLength": 1
    },
    "environment": {
      "type": "string",
      "enum": [
        "MOCK",
        "ACTUAL",
        "INTERNAL"
      ]
    }
  },
  "required": [
    "kind",
    "component",
    "revision",
    "environment"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_correlation

요청 발생/사건/기회/시도/이전 근거의 연결

**형식:** object · **제약:** 정의 외 키 금지

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `occurrence_id` | 독립 occurrence_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `opportunity_id` | 독립 opportunity_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `attempt_id` | 독립 attempt_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `command_id` | 독립 command_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `incident_id` | 독립 incident_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `prior_record_id` | 독립 prior_record_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `manifest_id` | 독립 manifest_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `request_key_ref` | 비민감 명령 key 참조; 원문 비밀 금지 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `evaluation_basis` | exact evaluation artifact reference | 선택/조건부 | [Store_evaluation_basis](DB-JSON-09-RB03.md#schema-store_evaluation_basis) | 참조 [Store_evaluation_basis](DB-JSON-09-RB03.md#schema-store_evaluation_basis) | `{"manifest_revision":"mock-manifest-v1","build_ref":"mock-build","contract_ref":"mock-contract","instrument_ref":"mock-instrument","scenario_ref":"mock-scenario-v1"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "occurrence_id": {
      "$ref": "#/$defs/UUID"
    },
    "opportunity_id": {
      "$ref": "#/$defs/UUID"
    },
    "attempt_id": {
      "$ref": "#/$defs/UUID"
    },
    "command_id": {
      "$ref": "#/$defs/UUID"
    },
    "incident_id": {
      "$ref": "#/$defs/UUID"
    },
    "prior_record_id": {
      "$ref": "#/$defs/UUID"
    },
    "manifest_id": {
      "$ref": "#/$defs/UUID"
    },
    "request_key_ref": {
      "type": "string",
      "minLength": 1
    },
    "evaluation_basis": {
      "$ref": "#/$defs/Store_evaluation_basis"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_evaluation_basis

승인된 외부 평가 저장소/manifest exact reference

**형식:** object · **제약:** 필수 키 `manifest_revision`, `build_ref`, `contract_ref`, `instrument_ref`, `scenario_ref`; 정의 외 키 금지; 키 `manifest_revision`, `build_ref`, `contract_ref`, `instrument_ref`, `scenario_ref`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `manifest_revision` | 고정 manifest version | 필수 | string | 최소 길이 1 | `"mock-manifest-v1"` |
| `build_ref` | 검증 빌드 | 필수 | string | 최소 길이 1 | `"mock-build"` |
| `contract_ref` | 고정 계약 version | 필수 | string | 최소 길이 1 | `"mock-contract"` |
| `instrument_ref` | 계측 version | 필수 | string | 최소 길이 1 | `"mock-instrument"` |
| `scenario_ref` | 정확 scenario/stage reference | 필수 | string | 최소 길이 1 | `"mock-scenario-v1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "manifest_revision": "mock-manifest-v1",
  "build_ref": "mock-build",
  "contract_ref": "mock-contract",
  "instrument_ref": "mock-instrument",
  "scenario_ref": "mock-scenario-v1"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "manifest_revision": {
      "type": "string",
      "minLength": 1
    },
    "build_ref": {
      "type": "string",
      "minLength": 1
    },
    "contract_ref": {
      "type": "string",
      "minLength": 1
    },
    "instrument_ref": {
      "type": "string",
      "minLength": 1
    },
    "scenario_ref": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "manifest_revision",
    "build_ref",
    "contract_ref",
    "instrument_ref",
    "scenario_ref"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_record_facts

record_kind selects exact allowed facts schema; no raw request/response

**형식:** 분기형 ([Store_facts_INTAKE](DB-JSON-09-RB03.md#schema-store_facts_intake) / [Store_facts_COMMAND](DB-JSON-09-RB03.md#schema-store_facts_command) / [Store_facts_PREPARATION](DB-JSON-09-RB03.md#schema-store_facts_preparation) / [Store_facts_APPROVAL](DB-JSON-09-RB03.md#schema-store_facts_approval) / [Store_facts_ACCEPTANCE](DB-JSON-09-RB03.md#schema-store_facts_acceptance) / [Store_facts_ATTEMPT](DB-JSON-10-RB03.md#schema-store_facts_attempt) / [Store_facts_QUERY](DB-JSON-10-RB03.md#schema-store_facts_query) / [Store_facts_OBSERVATION](DB-JSON-10-RB03.md#schema-store_facts_observation) / [Store_facts_JUDGMENT](DB-JSON-10-RB03.md#schema-store_facts_judgment) / [Store_facts_ERROR](DB-JSON-10-RB03.md#schema-store_facts_error) / [Store_facts_INCIDENT](DB-JSON-10-RB03.md#schema-store_facts_incident) / [Store_facts_ACTION](DB-JSON-10-RB03.md#schema-store_facts_action) / [Store_facts_MEASUREMENT](DB-JSON-10-RB03.md#schema-store_facts_measurement) / [Store_facts_CLEANUP](DB-JSON-10-RB03.md#schema-store_facts_cleanup) / [Store_facts_RETENTION](DB-JSON-10-RB03.md#schema-store_facts_retention) / [Store_facts_BINDING](DB-JSON-11-RB03.md#schema-store_facts_binding) / [Store_facts_ACCESS](DB-JSON-11-RB03.md#schema-store_facts_access) / [Store_facts_IDENTITY](DB-JSON-11-RB03.md#schema-store_facts_identity) / [Store_facts_MUTATION](DB-JSON-11-RB03.md#schema-store_facts_mutation) / [Store_facts_RESPONSE](DB-JSON-11-RB03.md#schema-store_facts_response) / [Store_facts_EFFECT](DB-JSON-11-RB03.md#schema-store_facts_effect) / [Store_facts_OPPORTUNITY](DB-JSON-11-RB03.md#schema-store_facts_opportunity) / [Store_facts_CONSENT](DB-JSON-11-RB03.md#schema-store_facts_consent) / [Store_facts_QUALIFICATION](DB-JSON-11-RB03.md#schema-store_facts_qualification)) · **제약:** anyOf 24개 — 하단 원문 분기

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `분기 1` | 하나 이상 충족 | 조건부 | [Store_facts_INTAKE](DB-JSON-09-RB03.md#schema-store_facts_intake) | 참조 [Store_facts_INTAKE](DB-JSON-09-RB03.md#schema-store_facts_intake) | `{"route":"OWN_REQUEST","operation":"mock-choice-1"}` |
| `분기 2` | 하나 이상 충족 | 조건부 | [Store_facts_COMMAND](DB-JSON-09-RB03.md#schema-store_facts_command) | 참조 [Store_facts_COMMAND](DB-JSON-09-RB03.md#schema-store_facts_command) | `{"verdict":"RESERVED"}` |
| `분기 3` | 하나 이상 충족 | 조건부 | [Store_facts_PREPARATION](DB-JSON-09-RB03.md#schema-store_facts_preparation) | 참조 [Store_facts_PREPARATION](DB-JSON-09-RB03.md#schema-store_facts_preparation) | `{"ready":false,"eligible":false,"rule_ref":"mock-choice-1","issues":[]}` |
| `분기 4` | 하나 이상 충족 | 조건부 | [Store_facts_APPROVAL](DB-JSON-09-RB03.md#schema-store_facts_approval) | 참조 [Store_facts_APPROVAL](DB-JSON-09-RB03.md#schema-store_facts_approval) | `{"verdict":"APPROVED","goal_basis":{"00000000-0000-4000-8000-000000000007":{"scope_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}}}` |
| `분기 5` | 하나 이상 충족 | 조건부 | [Store_facts_ACCEPTANCE](DB-JSON-09-RB03.md#schema-store_facts_acceptance) | 참조 [Store_facts_ACCEPTANCE](DB-JSON-09-RB03.md#schema-store_facts_acceptance) | `{"verdict":"ACCEPTED","selected_goal_ids":["00000000-0000-4000-8000-000000000007"],"accepted_goal_ids":["00000000-0000-4000-8000-000000000007"]}` |
| `분기 6` | 하나 이상 충족 | 조건부 | [Store_facts_ATTEMPT](DB-JSON-10-RB03.md#schema-store_facts_attempt) | 참조 [Store_facts_ATTEMPT](DB-JSON-10-RB03.md#schema-store_facts_attempt) | `{"kind":"READ","stage":"RESERVED"}` |
| `분기 7` | 하나 이상 충족 | 조건부 | [Store_facts_QUERY](DB-JSON-10-RB03.md#schema-store_facts_query) | 참조 [Store_facts_QUERY](DB-JSON-10-RB03.md#schema-store_facts_query) | `{"query_result":"RETURNED","route":"MANAGEMENT"}` |
| `분기 8` | 하나 이상 충족 | 조건부 | [Store_facts_OBSERVATION](DB-JSON-10-RB03.md#schema-store_facts_observation) | 참조 [Store_facts_OBSERVATION](DB-JSON-10-RB03.md#schema-store_facts_observation) | `{"applicability":"APPLICABLE","verdict":"PRESENT","field_key":"obs.title","value":"보컬 레슨","order_ref":"mock-observation-1","query_result":"RETURNED"}` |
| `분기 9` | 하나 이상 충족 | 조건부 | [Store_facts_JUDGMENT](DB-JSON-10-RB03.md#schema-store_facts_judgment) | 참조 [Store_facts_JUDGMENT](DB-JSON-10-RB03.md#schema-store_facts_judgment) | `{"verdict":"CONFIRMED","evidence_id":"00000000-0000-4000-8000-000000000011"}` |
| `분기 10` | 하나 이상 충족 | 조건부 | [Store_facts_ERROR](DB-JSON-10-RB03.md#schema-store_facts_error) | 참조 [Store_facts_ERROR](DB-JSON-10-RB03.md#schema-store_facts_error) | `{"error_code":"MOCK_EFFECT_UNKNOWN","cause_certainty":"UNKNOWN","affected_goal_ids":["00000000-0000-4000-8000-000000000011"],"possible_goal_ids":["00000000-0000-4000-8000-000000000012"],"stage":"EXECUTION","policy_refs":["EP07","EP08"]}` |
| `분기 11` | 하나 이상 충족 | 조건부 | [Store_facts_INCIDENT](DB-JSON-10-RB03.md#schema-store_facts_incident) | 참조 [Store_facts_INCIDENT](DB-JSON-10-RB03.md#schema-store_facts_incident) | `{"state":"OPEN","classification":"mock-choice-1","policy_ref":"mock-choice-1"}` |
| `분기 12` | 하나 이상 충족 | 조건부 | [Store_facts_ACTION](DB-JSON-10-RB03.md#schema-store_facts_action) | 참조 [Store_facts_ACTION](DB-JSON-10-RB03.md#schema-store_facts_action) | `{"action_code":"mock-choice-1","verdict":"REQUESTED"}` |
| `분기 13` | 하나 이상 충족 | 조건부 | [Store_facts_MEASUREMENT](DB-JSON-10-RB03.md#schema-store_facts_measurement) | 참조 [Store_facts_MEASUREMENT](DB-JSON-10-RB03.md#schema-store_facts_measurement) | `{"metric_ref":"SV-M-055@1","state":"OBSERVED","unit":"ms","value_decimal":"5","duration_kind":"INTERNAL"}` |
| `분기 14` | 하나 이상 충족 | 조건부 | [Store_facts_CLEANUP](DB-JSON-10-RB03.md#schema-store_facts_cleanup) | 참조 [Store_facts_CLEANUP](DB-JSON-10-RB03.md#schema-store_facts_cleanup) | `{"target_kind":"SESSION","verdict":"DISPOSED","evidence_id":"00000000-0000-4000-8000-000000000029","verification_ref":"mock:runtime-disposal-check:positive"}` |
| `분기 15` | 하나 이상 충족 | 조건부 | [Store_facts_RETENTION](DB-JSON-10-RB03.md#schema-store_facts_retention) | 참조 [Store_facts_RETENTION](DB-JSON-10-RB03.md#schema-store_facts_retention) | `{"verdict":"HELD","policy_ref":"H04-PENDING","reason_code":"REFERENCED_PROOF"}` |
| `분기 16` | 하나 이상 충족 | 조건부 | [Store_facts_BINDING](DB-JSON-11-RB03.md#schema-store_facts_binding) | 참조 [Store_facts_BINDING](DB-JSON-11-RB03.md#schema-store_facts_binding) | `{"link_state":"LINKED","binding_token":"00000000-0000-4000-8000-000000000011"}` |
| `분기 17` | 하나 이상 충족 | 조건부 | [Store_facts_ACCESS](DB-JSON-11-RB03.md#schema-store_facts_access) | 참조 [Store_facts_ACCESS](DB-JSON-11-RB03.md#schema-store_facts_access) | `{"verdict":"VERIFIED"}` |
| `분기 18` | 하나 이상 충족 | 조건부 | [Store_facts_IDENTITY](DB-JSON-11-RB03.md#schema-store_facts_identity) | 참조 [Store_facts_IDENTITY](DB-JSON-11-RB03.md#schema-store_facts_identity) | `{"identity_kind":"ACCOUNT","namespace":"mock-account-v1","native_key":"synthetic-account-1","canonical_account_ref":"00000000-0000-4000-8000-000000000004","verdict":"VERIFIED"}` |
| `분기 19` | 하나 이상 충족 | 조건부 | [Store_facts_MUTATION](DB-JSON-11-RB03.md#schema-store_facts_mutation) | 참조 [Store_facts_MUTATION](DB-JSON-11-RB03.md#schema-store_facts_mutation) | `{"action":"COMMIT_LESSON","verdict":"COMMITTED","changed_paths":["/copies/LATEST"],"latest_change_no":1}` |
| `분기 20` | 하나 이상 충족 | 조건부 | [Store_facts_RESPONSE](DB-JSON-11-RB03.md#schema-store_facts_response) | 참조 [Store_facts_RESPONSE](DB-JSON-11-RB03.md#schema-store_facts_response) | `{"verdict":"DELIVERED"}` |
| `분기 21` | 하나 이상 충족 | 조건부 | [Store_facts_EFFECT](DB-JSON-11-RB03.md#schema-store_facts_effect) | 참조 [Store_facts_EFFECT](DB-JSON-11-RB03.md#schema-store_facts_effect) | `{"transition":"RESERVED","verdict":"UNDETERMINED","plan_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}` |
| `분기 22` | 하나 이상 충족 | 조건부 | [Store_facts_OPPORTUNITY](DB-JSON-11-RB03.md#schema-store_facts_opportunity) | 참조 [Store_facts_OPPORTUNITY](DB-JSON-11-RB03.md#schema-store_facts_opportunity) | `{"kind":"APPROVED_MEASUREMENT","state":"ELIGIBLE","definition_ref":"mock-manifest-v1"}` |
| `분기 23` | 하나 이상 충족 | 조건부 | [Store_facts_CONSENT](DB-JSON-11-RB03.md#schema-store_facts_consent) | 참조 [Store_facts_CONSENT](DB-JSON-11-RB03.md#schema-store_facts_consent) | `{"kind":"PLATFORM_TERMS","verdict":"GRANTED","policy_ref":"mock-code","scope_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}` |
| `분기 24` | 하나 이상 충족 | 조건부 | [Store_facts_QUALIFICATION](DB-JSON-11-RB03.md#schema-store_facts_qualification) | 참조 [Store_facts_QUALIFICATION](DB-JSON-11-RB03.md#schema-store_facts_qualification) | `{"subject_record_id":"00000000-0000-4000-8000-000000000011","verifier_ref":"mock-verifier","policy_ref":"mock-policy-v1","checked_at":"2026-12-01T09:00:00Z","verdict":"QUALIFIED","role":"OBSERVATION"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "applicability": "APPLICABLE",
  "verdict": "PRESENT",
  "field_key": "obs.title",
  "value": "보컬 레슨",
  "order_ref": "mock-observation-1",
  "query_result": "RETURNED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "anyOf": [
    {
      "$ref": "#/$defs/Store_facts_INTAKE"
    },
    {
      "$ref": "#/$defs/Store_facts_COMMAND"
    },
    {
      "$ref": "#/$defs/Store_facts_PREPARATION"
    },
    {
      "$ref": "#/$defs/Store_facts_APPROVAL"
    },
    {
      "$ref": "#/$defs/Store_facts_ACCEPTANCE"
    },
    {
      "$ref": "#/$defs/Store_facts_ATTEMPT"
    },
    {
      "$ref": "#/$defs/Store_facts_QUERY"
    },
    {
      "$ref": "#/$defs/Store_facts_OBSERVATION"
    },
    {
      "$ref": "#/$defs/Store_facts_JUDGMENT"
    },
    {
      "$ref": "#/$defs/Store_facts_ERROR"
    },
    {
      "$ref": "#/$defs/Store_facts_INCIDENT"
    },
    {
      "$ref": "#/$defs/Store_facts_ACTION"
    },
    {
      "$ref": "#/$defs/Store_facts_MEASUREMENT"
    },
    {
      "$ref": "#/$defs/Store_facts_CLEANUP"
    },
    {
      "$ref": "#/$defs/Store_facts_RETENTION"
    },
    {
      "$ref": "#/$defs/Store_facts_BINDING"
    },
    {
      "$ref": "#/$defs/Store_facts_ACCESS"
    },
    {
      "$ref": "#/$defs/Store_facts_IDENTITY"
    },
    {
      "$ref": "#/$defs/Store_facts_MUTATION"
    },
    {
      "$ref": "#/$defs/Store_facts_RESPONSE"
    },
    {
      "$ref": "#/$defs/Store_facts_EFFECT"
    },
    {
      "$ref": "#/$defs/Store_facts_OPPORTUNITY"
    },
    {
      "$ref": "#/$defs/Store_facts_CONSENT"
    },
    {
      "$ref": "#/$defs/Store_facts_QUALIFICATION"
    }
  ]
}
```

</details>

## SCHEMA-Store_facts_INTAKE

history INTAKE 형식

**형식:** object · **제약:** 필수 키 `route`, `operation`; 정의 외 키 금지; 키 `route`, `operation`, `goal_ids`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `route` | V10 요청 경로 | 필수 | string | 허용 `OWN_REQUEST`, `INTERNAL_REQUEST`, `EXTERNAL_REQUEST` | `"OWN_REQUEST"` |
| `operation` | 정확 요청 종류 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `goal_ids` | 관련 정확 목표 집합 | 선택/조건부 | array | 최소 원소 0; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "route": "OWN_REQUEST",
  "operation": "mock-choice-1"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "route": {
      "type": "string",
      "enum": [
        "OWN_REQUEST",
        "INTERNAL_REQUEST",
        "EXTERNAL_REQUEST"
      ]
    },
    "operation": {
      "type": "string",
      "minLength": 1
    },
    "goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0
    }
  },
  "required": [
    "route",
    "operation"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_facts_COMMAND

 U14: Exact command_id correlation; record processing/replay/conflict separately from RESPONSE delivery; missing/expired/read failure never prove no commit. Preserve terminal receipt and unresolved command fence. No raw key in user projection.

**형식:** object · **제약:** 필수 키 `verdict`; 정의 외 키 금지; 키 `verdict`, `reason_code`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `RESERVED`, `COMMITTED`, `REJECTED`, `REPLAY`, `CONFLICT`, `UNKNOWN`, `EXPIRED` | `"RESERVED"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "RESERVED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "verdict": {
      "type": "string",
      "enum": [
        "RESERVED",
        "COMMITTED",
        "REJECTED",
        "REPLAY",
        "CONFLICT",
        "UNKNOWN",
        "EXPIRED"
      ]
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "verdict"
  ],
  "additionalProperties": false,
  "description": " U14: Exact command_id correlation; record processing/replay/conflict separately from RESPONSE delivery; missing/expired/read failure never prove no commit. Preserve terminal receipt and unresolved command fence. No raw key in user projection."
}
```

</details>

## SCHEMA-Store_facts_PREPARATION

history PREPARATION 형식

**형식:** object · **제약:** 필수 키 `ready`, `eligible`, `rule_ref`, `issues`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `ready`, `eligible`, `rule_ref`, `issues`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `ready` | 정보 준비 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `eligible` | 실행 적격 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `rule_ref` | 규칙 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `issues` | 검증 오류 | 필수 | array | 최소 원소 0; 원소: [Store_issue](DB-JSON-06-RB03.md#schema-store_issue) 참조 [Store_issue](DB-JSON-06-RB03.md#schema-store_issue) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "ready": false,
  "eligible": false,
  "rule_ref": "mock-choice-1",
  "issues": []
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "ready": {
      "type": "boolean"
    },
    "eligible": {
      "type": "boolean"
    },
    "rule_ref": {
      "type": "string",
      "minLength": 1
    },
    "issues": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_issue"
      },
      "minItems": 0
    }
  },
  "required": [
    "ready",
    "eligible",
    "rule_ref",
    "issues"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "ready": {
            "const": true
          }
        }
      },
      "then": {
        "properties": {
          "issues": {
            "not": {
              "contains": {
                "type": "object",
                "properties": {
                  "blocking": {
                    "const": true
                  },
                  "gate": {
                    "enum": [
                      "INFORMATION",
                      "BOTH"
                    ]
                  }
                },
                "required": [
                  "blocking",
                  "gate"
                ]
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "eligible": {
            "const": true
          }
        }
      },
      "then": {
        "properties": {
          "issues": {
            "not": {
              "contains": {
                "type": "object",
                "properties": {
                  "blocking": {
                    "const": true
                  },
                  "gate": {
                    "enum": [
                      "ELIGIBILITY",
                      "BOTH"
                    ]
                  }
                },
                "required": [
                  "blocking",
                  "gate"
                ]
              }
            }
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_facts_APPROVAL

불변 목표별 승인 근거/무효화 사건; U10 기본 경로 수락과 동일 TX02B, 승인 대기 포인터 없음

**형식:** [ApprovalRecord](DB-JSON-09-RB03.md#schema-approvalrecord) · **제약:** 참조 [ApprovalRecord](DB-JSON-09-RB03.md#schema-approvalrecord)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "APPROVED",
  "goal_basis": {
    "00000000-0000-4000-8000-000000000007": {
      "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/ApprovalRecord"
}
```

</details>

## SCHEMA-ApprovalRecord

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** 분기형 ([ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) / object) · **제약:** 정확 1분기: [ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) 참조 [ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) / object 필수 키 `verdict`, `goal_ids`, `reason_code`; 정의 외 키 금지

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `분기 1` | 정확 하나 선택 | 조건부 | [ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) | 참조 [ApprovalEvidence](DB-JSON-09-RB03.md#schema-approvalevidence) | `{"verdict":"APPROVED","goal_basis":{"00000000-0000-4000-8000-000000000001":{"scope_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}}}` |
| `분기 2` | 정확 하나 선택 | 조건부 | object | 필수 키 `verdict`, `goal_ids`, `reason_code`; 정의 외 키 금지; 키 `verdict`, `goal_ids`, `reason_code` | `{"verdict":"INVALIDATED","goal_ids":["00000000-0000-4000-8000-000000000001"],"reason_code":"x"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "APPROVED",
  "goal_basis": {
    "00000000-0000-4000-8000-000000000001": {
      "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "oneOf": [
    {
      "$ref": "#/$defs/ApprovalEvidence"
    },
    {
      "type": "object",
      "properties": {
        "verdict": {
          "type": "string",
          "enum": [
            "INVALIDATED",
            "REJECTED"
          ]
        },
        "goal_ids": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/UUID"
          },
          "minItems": 1
        },
        "reason_code": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "verdict",
        "goal_ids",
        "reason_code"
      ],
      "additionalProperties": false
    }
  ]
}
```

</details>

## SCHEMA-ApprovalEvidence

Immutable exact APPROVED history proof for admitted mutation goals only in default same TX02B; goal_basis references exact server verified scope and conditional paired information digest/token. No separate pending approval; consent evidence exact independently linked.

**형식:** object · **제약:** 필수 키 `verdict`, `goal_basis`; 정의 외 키 금지; 키 `verdict`, `goal_basis`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 확인 또는 판정 결과 (키 의미 요약) | 필수 | string | 고정 `APPROVED` | `"APPROVED"` |
| `goal_basis` | 원본 별도 설명 없음 — goal_basis / 아래 활성 구조 참조 | 필수 | object | 최소 키 1; 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [ApprovalGoalBasis](DB-JSON-09-RB03.md#schema-approvalgoalbasis) 참조 [ApprovalGoalBasis](DB-JSON-09-RB03.md#schema-approvalgoalbasis) | `{"00000000-0000-4000-8000-000000000001":{"scope_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "APPROVED",
  "goal_basis": {
    "00000000-0000-4000-8000-000000000001": {
      "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "verdict": {
      "const": "APPROVED"
    },
    "goal_basis": {
      "type": "object",
      "minProperties": 1,
      "propertyNames": {
        "$ref": "#/$defs/UUID"
      },
      "additionalProperties": {
        "$ref": "#/$defs/ApprovalGoalBasis"
      }
    }
  },
  "required": [
    "verdict",
    "goal_basis"
  ],
  "additionalProperties": false,
  "description": "Immutable exact APPROVED history proof for admitted mutation goals only in default same TX02B; goal_basis references exact server verified scope and conditional paired information digest/token. No separate pending approval; consent evidence exact independently linked."
}
```

</details>

## SCHEMA-ApprovalGoalBasis

Exact server-derived scope digest; information digest and prep_token jointly required only for information-dependent mutation, scope-only excludes both. Material approval scope and proof exact; no secrets or irrelevant revision alone.

**형식:** object · **제약:** 필수 키 `scope_digest`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `scope_digest`, `info_digest`, `prep_token`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `scope_digest` | 원본 별도 설명 없음 — scope_digest / 아래 활성 구조 참조 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |
| `info_digest` | 원본 별도 설명 없음 — info_digest / 아래 활성 구조 참조 | 선택/조건부 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |
| `prep_token` | 원본 별도 설명 없음 — prep_token / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "scope_digest": {
      "$ref": "#/$defs/Digest"
    },
    "info_digest": {
      "$ref": "#/$defs/Digest"
    },
    "prep_token": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "scope_digest"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "anyOf": [
          {
            "required": [
              "info_digest"
            ]
          },
          {
            "required": [
              "prep_token"
            ]
          }
        ]
      },
      "then": {
        "required": [
          "info_digest",
          "prep_token"
        ]
      }
    }
  ],
  "description": "Exact server-derived scope digest; information digest and prep_token jointly required only for information-dependent mutation, scope-only excludes both. Material approval scope and proof exact; no secrets or irrelevant revision alone."
}
```

</details>

## SCHEMA-Store_facts_ACCEPTANCE

Exact evaluated requested/accepted sets and command correlation; ACCEPTED nonempty, REJECTED evaluated zero, UNKNOWN no accepted assertion. Per-goal reasons derived from immutable receipt; no external result. Command-level reject may be command evidence only.

**형식:** object · **제약:** 필수 키 `verdict`, `selected_goal_ids`, `accepted_goal_ids`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `selected_goal_ids`, `accepted_goal_ids`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `ACCEPTED`, `REJECTED`, `UNKNOWN` | `"ACCEPTED"` |
| `selected_goal_ids` | 선택 집합 | 필수 | array | 최소 원소 1; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000007"]` |
| `accepted_goal_ids` | 수락 집합 | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000007"]` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "ACCEPTED",
  "selected_goal_ids": [
    "00000000-0000-4000-8000-000000000007"
  ],
  "accepted_goal_ids": [
    "00000000-0000-4000-8000-000000000007"
  ]
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "verdict": {
      "type": "string",
      "enum": [
        "ACCEPTED",
        "REJECTED",
        "UNKNOWN"
      ]
    },
    "selected_goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "accepted_goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "verdict",
    "selected_goal_ids",
    "accepted_goal_ids"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "ACCEPTED"
          }
        }
      },
      "then": {
        "properties": {
          "accepted_goal_ids": {
            "minItems": 1
          }
        }
      },
      "else": {
        "properties": {
          "accepted_goal_ids": {
            "maxItems": 0
          }
        }
      }
    }
  ],
  "description": "Exact evaluated requested/accepted sets and command correlation; ACCEPTED nonempty, REJECTED evaluated zero, UNKNOWN no accepted assertion. Per-goal reasons derived from immutable receipt; no external result. Command-level reject may be command evidence only."
}
```

</details>
