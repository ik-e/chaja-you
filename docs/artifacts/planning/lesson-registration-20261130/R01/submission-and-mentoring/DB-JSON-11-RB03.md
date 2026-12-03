# DB JSONB 상세 사전 11 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_facts_BINDING

Exact per-lesson current binding incarnation and qualified evidence; identity-only row no binding. Account-link history uses account identity/command proof, not invented target token.

**형식:** object · **제약:** 필수 키 `link_state`, `binding_token`; 정의 외 키 금지; 키 `link_state`, `binding_token`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `link_state` | ST14 | 필수 | string | 허용 `LINKED`, `UNLINKED` | `"LINKED"` |
| `binding_token` | 정확 변경 guard | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "link_state": "LINKED",
  "binding_token": "00000000-0000-4000-8000-000000000011"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "link_state": {
      "type": "string",
      "enum": [
        "LINKED",
        "UNLINKED"
      ]
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "link_state",
    "binding_token"
  ],
  "additionalProperties": false,
  "description": "Exact per-lesson current binding incarnation and qualified evidence; identity-only row no binding. Account-link history uses account identity/command proof, not invented target token."
}
```

</details>

## SCHEMA-Store_facts_ACCESS

Action identifies independently observed auth result/actual session issue/isolation/usability/permission/invalidation; ADDITIONAL_AUTH_REQUIRED only exact auth attempt, never own session or success. Nonsecret exact attempt/access scope and proof.

**형식:** object · **제약:** 필수 키 `verdict`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `generation`, `reason_code`, `evidence_id`, `action_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `VERIFIED`, `BLOCKED`, `EXPIRED`, `REJECTED`, `UNKNOWN`, `ADDITIONAL_AUTH_REQUIRED` | `"VERIFIED"` |
| `generation` | 접근 문맥 세대 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `action_code` | 공통 원자 동작 ID; 자체 인증/세션/권한 사건을 구별 | 선택/조건부 | string | 허용 `A-005`, `A-006`, `A-008`, `A-018`, `E-006`, `N06`, `E-007`, `E-101`, `E-010`, `K-030` | `"A-005"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "VERIFIED"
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
        "VERIFIED",
        "BLOCKED",
        "EXPIRED",
        "REJECTED",
        "UNKNOWN",
        "ADDITIONAL_AUTH_REQUIRED"
      ]
    },
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "action_code": {
      "enum": [
        "A-005",
        "A-006",
        "A-008",
        "A-018",
        "E-006",
        "N06",
        "E-007",
        "E-101",
        "E-010",
        "K-030"
      ]
    }
  },
  "required": [
    "verdict"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "action_code": {
            "enum": [
              "E-006",
              "N06",
              "E-007",
              "E-101",
              "E-010",
              "K-030"
            ]
          }
        },
        "required": [
          "action_code"
        ]
      },
      "then": {
        "required": [
          "generation"
        ]
      }
    }
  ],
  "description": "Action identifies independently observed auth result/actual session issue/isolation/usability/permission/invalidation; ADDITIONAL_AUTH_REQUIRED only exact auth attempt, never own session or success. Nonsecret exact attempt/access scope and proof."
}
```

</details>

## SCHEMA-Store_facts_IDENTITY

Verified exact platform/env namespace/native identity, target kind, required parent/account proof per verified rule; PUBLIC identity not managed account or permission; no fake key on uncertainty.

**형식:** object · **제약:** 필수 키 `identity_kind`, `verdict`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `identity_kind`, `namespace`, `native_key`, `canonical_account_ref`, `verdict`, `target_kind`, `target_identity_scope`, `parent_identity_evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `identity_kind` | 계정 또는 대상 | 필수 | string | 허용 `ACCOUNT`, `TARGET` | `"ACCOUNT"` |
| `namespace` | 검증 정규 namespace | 선택/조건부 | string | 최소 길이 1 | `"mock-account-v1"` |
| `native_key` | 검증 고유 식별값; 목적상 필요한 최소값만 | 선택/조건부 | string | 최소 길이 1 | `"synthetic-account-1"` |
| `canonical_account_ref` | 정확 검증 외부 계정 anchor | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000004"` |
| `verdict` | 검증 판정 | 필수 | string | 허용 `VERIFIED`, `UNKNOWN`, `REJECTED` | `"VERIFIED"` |
| `target_kind` | 외부 대상의 검증된 종류 | 선택/조건부 | string | 허용 `PRODUCT`, `CLASS`, `SERVICE_RELATION`, `FIELD_RELATION`, `PROFILE`, `POST`, `CHILD_ITEM` | `"PRODUCT"` |
| `target_identity_scope` | 대상 식별 근거 범위; 관리 권한과 독립 | 선택/조건부 | string | 허용 `MANAGED_ACCOUNT`, `PUBLIC` | `"MANAGED_ACCOUNT"` |
| `parent_identity_evidence_id` | 필요한 상위 대상의 검증 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "identity_kind": "ACCOUNT",
  "namespace": "mock-account-v1",
  "native_key": "synthetic-account-1",
  "canonical_account_ref": "00000000-0000-4000-8000-000000000004",
  "verdict": "VERIFIED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "identity_kind": {
      "type": "string",
      "enum": [
        "ACCOUNT",
        "TARGET"
      ]
    },
    "namespace": {
      "type": "string",
      "minLength": 1
    },
    "native_key": {
      "type": "string",
      "minLength": 1
    },
    "canonical_account_ref": {
      "$ref": "#/$defs/UUID"
    },
    "verdict": {
      "type": "string",
      "enum": [
        "VERIFIED",
        "UNKNOWN",
        "REJECTED"
      ]
    },
    "target_kind": {
      "enum": [
        "PRODUCT",
        "CLASS",
        "SERVICE_RELATION",
        "FIELD_RELATION",
        "PROFILE",
        "POST",
        "CHILD_ITEM"
      ]
    },
    "target_identity_scope": {
      "enum": [
        "MANAGED_ACCOUNT",
        "PUBLIC"
      ]
    },
    "parent_identity_evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "identity_kind",
    "verdict"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "VERIFIED"
          }
        }
      },
      "then": {
        "required": [
          "namespace",
          "native_key"
        ]
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "native_key"
              ]
            },
            {
              "required": [
                "canonical_account_ref"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "identity_kind": {
            "const": "TARGET"
          },
          "verdict": {
            "const": "VERIFIED"
          }
        }
      },
      "then": {
        "required": [
          "target_kind",
          "target_identity_scope"
        ],
        "allOf": [
          {
            "if": {
              "properties": {
                "target_identity_scope": {
                  "const": "MANAGED_ACCOUNT"
                }
              },
              "required": [
                "target_identity_scope"
              ]
            },
            "then": {
              "required": [
                "canonical_account_ref"
              ]
            },
            "else": {
              "not": {
                "required": [
                  "canonical_account_ref"
                ]
              }
            }
          }
        ]
      }
    },
    {
      "if": {
        "properties": {
          "identity_kind": {
            "const": "ACCOUNT"
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "target_kind"
              ]
            },
            {
              "required": [
                "target_identity_scope"
              ]
            },
            {
              "required": [
                "parent_identity_evidence_id"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "Verified exact platform/env namespace/native identity, target kind, required parent/account proof per verified rule; PUBLIC identity not managed account or permission; no fake key on uncertainty."
}
```

</details>

## SCHEMA-Store_facts_MUTATION

U13; U13: Exact four retirement/unlink command acceptances require immutable approved impact basis, scope and correlation.command_id, proof of safe prerequisite/explicit confirmation. Actual final logical deletion K-006/N16 with exact closure proof; for lesson K-006 may be same atomic acceptance when closure proven; I-023 retirement evidence independent. No effect/cleanup result or full old body.

**형식:** object · **제약:** 필수 키 `action`, `verdict`, `changed_paths`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `action`, `verdict`, `changed_paths`, `draft_generation`, `latest_change_no`, `reason_code`, `impact_basis`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `action` | 정확 동작 식별 | 필수 | string | 최소 길이 1 | `"COMMIT_LESSON"` |
| `verdict` | 효과 판정 | 필수 | string | 허용 `COMMITTED`, `REJECTED`, `UNKNOWN`, `NO_CHANGE` | `"COMMITTED"` |
| `changed_paths` | 실제 변경 경로만 | 필수 | array | 최소 원소 0; 원소: [Pointer](DB-JSON-03-RB03.md#schema-pointer) 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `["/copies/LATEST"]` |
| `draft_generation` | 확인 세대 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `latest_change_no` | 확인 변경 번호 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `reason_code` | 거부 이유 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |
| `impact_basis` | 정확 승인된 삭제/해제 영향 근거 | 선택/조건부 | [Store_impact_basis](DB-JSON-11-RB03.md#schema-store_impact_basis) | 참조 [Store_impact_basis](DB-JSON-11-RB03.md#schema-store_impact_basis) | `{"impact_ref":"mock-impact-a","operation":"LESSON_RETIRE","subject":{"kind":"LESSON","ref":"00000000-0000-4000-8000-000000000011"},"affected_refs":[],"blockers":[],"assessed_at":"2026-12-02T00:00:00Z"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "action": "COMMIT_LESSON",
  "verdict": "COMMITTED",
  "changed_paths": [
    "/copies/LATEST"
  ],
  "latest_change_no": 1
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "action": {
      "type": "string",
      "minLength": 1
    },
    "verdict": {
      "type": "string",
      "enum": [
        "COMMITTED",
        "REJECTED",
        "UNKNOWN",
        "NO_CHANGE"
      ]
    },
    "changed_paths": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Pointer"
      },
      "minItems": 0
    },
    "draft_generation": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "latest_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "impact_basis": {
      "$ref": "#/$defs/Store_impact_basis"
    }
  },
  "required": [
    "action",
    "verdict",
    "changed_paths"
  ],
  "additionalProperties": false,
  "allOf": [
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
          },
          "verdict": {
            "const": "COMMITTED"
          }
        }
      },
      "then": {
        "required": [
          "impact_basis"
        ],
        "properties": {
          "impact_basis": {
            "properties": {
              "blockers": {
                "maxItems": 0
              }
            }
          }
        }
      },
      "else": {
        "not": {
          "required": [
            "impact_basis"
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "LESSON_RETIRE"
          },
          "verdict": {
            "const": "COMMITTED"
          }
        }
      },
      "then": {
        "properties": {
          "impact_basis": {
            "properties": {
              "operation": {
                "const": "LESSON_RETIRE"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_RETIRE"
          },
          "verdict": {
            "const": "COMMITTED"
          }
        }
      },
      "then": {
        "properties": {
          "impact_basis": {
            "properties": {
              "operation": {
                "const": "ACCOUNT_RETIRE"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "ACCOUNT_UNLINK"
          },
          "verdict": {
            "const": "COMMITTED"
          }
        }
      },
      "then": {
        "properties": {
          "impact_basis": {
            "properties": {
              "operation": {
                "const": "ACCOUNT_UNLINK"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "action": {
            "const": "TARGET_UNLINK"
          },
          "verdict": {
            "const": "COMMITTED"
          }
        }
      },
      "then": {
        "properties": {
          "impact_basis": {
            "properties": {
              "operation": {
                "const": "TARGET_UNLINK"
              }
            }
          }
        }
      }
    }
  ],
  "description": "U13; U13: Exact four retirement/unlink command acceptances require immutable approved impact basis, scope and correlation.command_id, proof of safe prerequisite/explicit confirmation. Actual final logical deletion K-006/N16 with exact closure proof; for lesson K-006 may be same atomic acceptance when closure proven; I-023 retirement evidence independent. No effect/cleanup result or full old body."
}
```

</details>

## SCHEMA-Store_impact_basis

U13; U13: Read-only current owned exact operation and root subject; no reservation, restriction, authority, external I/O or deletion. impact_ref verified server token binds owner, operation, exact root/incarnation, normalized affected effects/references, displayed blocker reasons, material/dependency/rule basis; re-evaluate under shared lock before confirmation effect. Internal retirement/unlink leaves external objects, physical purge separate. EXTERNAL_DELETE is separate work approval through W04, not an internal retirement.; U13: Persist the exact approved impact once as needed in immutable accepted MUTATION evidence, not a second live gate; blockers empty at successful safe admission. No old full source values.; LC: exact accepted management restriction and independently needed cleanup scope, never blanket child disposal.

**형식:** object · **제약:** 필수 키 `impact_ref`, `affected_refs`, `blockers`, `operation`, `subject`, `assessed_at`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `impact_ref`, `affected_refs`, `blockers`, `operation`, `subject`, `assessed_at`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `impact_ref` | 검증 가능한 영향 참조 | 필수 | string | 최소 길이 1 | `"mock-impact-a"` |
| `affected_refs` | 실제 영향 record refs | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) 참조 [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) | `[]` |
| `blockers` | 차단 근거 | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [ImpactBlocker](DB-JSON-11-RB03.md#schema-impactblocker) 참조 [ImpactBlocker](DB-JSON-11-RB03.md#schema-impactblocker) | `[]` |
| `operation` | 정확 승인된 삭제/해제 업무 구분 | 필수 | [ImpactOperation](DB-JSON-11-RB03.md#schema-impactoperation) | 참조 [ImpactOperation](DB-JSON-11-RB03.md#schema-impactoperation) | `"LESSON_RETIRE"` |
| `subject` | 정확 승인된 대상/관계 | 필수 | [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) | 참조 [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) | `{"kind":"LESSON","ref":"00000000-0000-4000-8000-000000000011"}` |
| `assessed_at` | 판단 시점 | 필수 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-02T00:00:00Z"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "impact_ref": "mock-impact-a",
  "operation": "LESSON_RETIRE",
  "subject": {
    "kind": "LESSON",
    "ref": "00000000-0000-4000-8000-000000000011"
  },
  "affected_refs": [],
  "blockers": [],
  "assessed_at": "2026-12-02T00:00:00Z"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "impact_ref": {
      "type": "string",
      "minLength": 1
    },
    "affected_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ImpactLocator"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "blockers": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ImpactBlocker"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "operation": {
      "$ref": "#/$defs/ImpactOperation"
    },
    "subject": {
      "$ref": "#/$defs/ImpactLocator"
    },
    "assessed_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "impact_ref",
    "affected_refs",
    "blockers",
    "operation",
    "subject",
    "assessed_at"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "operation": {
            "const": "LESSON_RETIRE"
          }
        }
      },
      "then": {
        "properties": {
          "subject": {
            "properties": {
              "kind": {
                "const": "LESSON"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "ACCOUNT_RETIRE"
          }
        }
      },
      "then": {
        "properties": {
          "subject": {
            "properties": {
              "kind": {
                "const": "ACCOUNT"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "ACCOUNT_UNLINK"
          }
        }
      },
      "then": {
        "properties": {
          "subject": {
            "properties": {
              "kind": {
                "const": "EXTERNAL_ACCOUNT"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "TARGET_UNLINK"
          }
        }
      },
      "then": {
        "properties": {
          "subject": {
            "properties": {
              "kind": {
                "const": "BINDING"
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "EXTERNAL_DELETE"
          }
        }
      },
      "then": {
        "properties": {
          "subject": {
            "properties": {
              "kind": {
                "const": "TARGET"
              }
            }
          }
        }
      }
    }
  ],
  "description": "U13; U13: Read-only current owned exact operation and root subject; no reservation, restriction, authority, external I/O or deletion. impact_ref verified server token binds owner, operation, exact root/incarnation, normalized affected effects/references, displayed blocker reasons, material/dependency/rule basis; re-evaluate under shared lock before confirmation effect. Internal retirement/unlink leaves external objects, physical purge separate. EXTERNAL_DELETE is separate work approval through W04, not an internal retirement.; U13: Persist the exact approved impact once as needed in immutable accepted MUTATION evidence, not a second live gate; blockers empty at successful safe admission. No old full source values.; LC: exact accepted management restriction and independently needed cleanup scope, never blanket child disposal."
}
```

</details>

## SCHEMA-ImpactBlocker

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 필수 키 `resource`, `reason_code`; 정의 외 키 금지; 키 `resource`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `resource` | 원본 별도 설명 없음 — resource / 아래 활성 구조 참조 | 필수 | [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) | 참조 [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) | `{"kind":"ACCOUNT","ref":"00000000-0000-4000-8000-000000000001"}` |
| `reason_code` | 원본 별도 설명 없음 — reason_code / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "resource": {
    "kind": "ACCOUNT",
    "ref": "00000000-0000-4000-8000-000000000001"
  },
  "reason_code": "x"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "resource": {
      "$ref": "#/$defs/ImpactLocator"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "resource",
    "reason_code"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-ImpactOperation

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `LESSON_RETIRE`, `ACCOUNT_RETIRE`, `ACCOUNT_UNLINK`, `TARGET_UNLINK`, `EXTERNAL_DELETE`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"LESSON_RETIRE"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "enum": [
    "LESSON_RETIRE",
    "ACCOUNT_RETIRE",
    "ACCOUNT_UNLINK",
    "TARGET_UNLINK",
    "EXTERNAL_DELETE"
  ]
}
```

</details>

## SCHEMA-Store_facts_RESPONSE

 U14: Exact command or attempt occurrence correlation; delivery event only, never proof of command commit, provider effect or absence; no raw response/body.

**형식:** object · **제약:** 필수 키 `verdict`; 정의 외 키 금지; 키 `verdict`, `duration_ms`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 전달/미전달/불명 구별 | 필수 | string | 허용 `DELIVERED`, `FAILED`, `UNKNOWN` | `"DELIVERED"` |
| `duration_ms` | 측정한 처리/전달 시간 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `5` |
| `reason_code` | 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "DELIVERED"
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
        "DELIVERED",
        "FAILED",
        "UNKNOWN"
      ]
    },
    "duration_ms": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "verdict"
  ],
  "additionalProperties": false,
  "description": " U14: Exact command or attempt occurrence correlation; delivery event only, never proof of command commit, provider effect or absence; no raw response/body."
}
```

</details>

## SCHEMA-Store_facts_EFFECT

외부 효과 경합·예약·판정 변화

**형식:** object · **제약:** 필수 키 `transition`, `verdict`, `plan_digest`; 정의 외 키 금지; 키 `transition`, `verdict`, `plan_digest`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `transition` | 경합/효과 사건 | 필수 | string | 허용 `RESERVED`, `STARTED`, `UNRESOLVED`, `RELEASED`, `REJUDGED` | `"RESERVED"` |
| `verdict` | 효과 판정 | 필수 | string | 허용 `UNDETERMINED`, `CONFIRMED`, `FAILED`, `UNKNOWN`, `NOT_REACHED` | `"UNDETERMINED"` |
| `plan_digest` | 승인된 정확 효과 계획 지문 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |
| `reason_code` | 정확 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "transition": "RESERVED",
  "verdict": "UNDETERMINED",
  "plan_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "transition": {
      "type": "string",
      "enum": [
        "RESERVED",
        "STARTED",
        "UNRESOLVED",
        "RELEASED",
        "REJUDGED"
      ]
    },
    "verdict": {
      "type": "string",
      "enum": [
        "UNDETERMINED",
        "CONFIRMED",
        "FAILED",
        "UNKNOWN",
        "NOT_REACHED"
      ]
    },
    "plan_digest": {
      "$ref": "#/$defs/Digest"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "transition",
    "verdict",
    "plan_digest"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_facts_OPPORTUNITY

승인된 독립 예정/실제 관측 기회

**형식:** object · **제약:** 필수 키 `kind`, `state`, `definition_ref`; 정의 외 키 금지; 키 `kind`, `state`, `definition_ref`, `expected_at`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 요청/평가/예정 probe 등 승인된 기회 종류 | 필수 | string | 허용 `REQUEST`, `APPROVED_MEASUREMENT`, `SCHEDULED_PROBE` | `"APPROVED_MEASUREMENT"` |
| `state` | 독립 기회 적격/미해당/불명 | 필수 | string | 허용 `ELIGIBLE`, `NOT_APPLICABLE`, `UNKNOWN` | `"ELIGIBLE"` |
| `definition_ref` | 승인 기준/manifest revision | 필수 | string | 최소 길이 1 | `"mock-manifest-v1"` |
| `expected_at` | 예정 시각 | 선택/조건부 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |
| `reason_code` | 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "APPROVED_MEASUREMENT",
  "state": "ELIGIBLE",
  "definition_ref": "mock-manifest-v1"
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
        "REQUEST",
        "APPROVED_MEASUREMENT",
        "SCHEDULED_PROBE"
      ]
    },
    "state": {
      "type": "string",
      "enum": [
        "ELIGIBLE",
        "NOT_APPLICABLE",
        "UNKNOWN"
      ]
    },
    "definition_ref": {
      "type": "string",
      "minLength": 1
    },
    "expected_at": {
      "$ref": "#/$defs/Timestamp"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "kind",
    "state",
    "definition_ref"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_facts_CONSENT

별도 동의/철회 사건

**형식:** object · **제약:** 필수 키 `kind`, `verdict`, `policy_ref`, `scope_digest`; 정의 외 키 금지; 키 `kind`, `verdict`, `policy_ref`, `scope_digest`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 동의 종류 | 필수 | string | 허용 `PLATFORM_TERMS`, `PUBLICATION`, `SHARED_EFFECT`, `SNS_REUSE`, `OTHER_VERIFIED` | `"PLATFORM_TERMS"` |
| `verdict` | 명시 동의/철회/거부 | 필수 | string | 허용 `GRANTED`, `WITHDRAWN`, `REJECTED` | `"GRANTED"` |
| `policy_ref` | 동의 정책/약관 버전 | 필수 | string | 최소 길이 1 | `"mock-code"` |
| `scope_digest` | 정확 동의 범위 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "PLATFORM_TERMS",
  "verdict": "GRANTED",
  "policy_ref": "mock-code",
  "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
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
        "PLATFORM_TERMS",
        "PUBLICATION",
        "SHARED_EFFECT",
        "SNS_REUSE",
        "OTHER_VERIFIED"
      ]
    },
    "verdict": {
      "type": "string",
      "enum": [
        "GRANTED",
        "WITHDRAWN",
        "REJECTED"
      ]
    },
    "policy_ref": {
      "type": "string",
      "minLength": 1
    },
    "scope_digest": {
      "$ref": "#/$defs/Digest"
    }
  },
  "required": [
    "kind",
    "verdict",
    "policy_ref",
    "scope_digest"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_facts_QUALIFICATION

별도 적격 판정 사건

**형식:** object · **제약:** 필수 키 `subject_record_id`, `verifier_ref`, `policy_ref`, `checked_at`, `verdict`, `role`; 정의 외 키 금지; 키 `subject_record_id`, `verifier_ref`, `policy_ref`, `checked_at`, `verdict`, `role`, `order_basis`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `subject_record_id` | 판정 대상의 정확 history record | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `verifier_ref` | 인가된 독립 검증 책임 | 필수 | string | 최소 길이 1 | `"mock-verifier"` |
| `policy_ref` | 검증 규칙/버전 | 필수 | string | 최소 길이 1 | `"mock-policy-v1"` |
| `checked_at` | 검증 시점 | 필수 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |
| `verdict` | 적격 판정 | 필수 | string | 허용 `QUALIFIED`, `UNQUALIFIED`, `UNKNOWN` | `"QUALIFIED"` |
| `role` | 판정 근거 역할 | 필수 | string | 허용 `OBSERVATION`, `IDENTITY`, `BINDING`, `EFFECT`, `PERMISSION`, `RETENTION`, `CLEANUP`, `MEASUREMENT`, `ABSENCE` | `"OBSERVATION"` |
| `order_basis` | 관측 적용 순서의 독립 비교 근거 | 선택/조건부 | [Store_verified_order_basis](DB-JSON-11-RB03.md#schema-store_verified_order_basis) | 참조 [Store_verified_order_basis](DB-JSON-11-RB03.md#schema-store_verified_order_basis) | `{"domain_ref":"mock-order-title","rule_ref":"mock-order-v1","sequence_no":1}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "subject_record_id": "00000000-0000-4000-8000-000000000011",
  "verifier_ref": "mock-verifier",
  "policy_ref": "mock-policy-v1",
  "checked_at": "2026-12-01T09:00:00Z",
  "verdict": "QUALIFIED",
  "role": "OBSERVATION"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "subject_record_id": {
      "$ref": "#/$defs/UUID"
    },
    "verifier_ref": {
      "type": "string",
      "minLength": 1
    },
    "policy_ref": {
      "type": "string",
      "minLength": 1
    },
    "checked_at": {
      "$ref": "#/$defs/Timestamp"
    },
    "verdict": {
      "type": "string",
      "enum": [
        "QUALIFIED",
        "UNQUALIFIED",
        "UNKNOWN"
      ]
    },
    "role": {
      "type": "string",
      "enum": [
        "OBSERVATION",
        "IDENTITY",
        "BINDING",
        "EFFECT",
        "PERMISSION",
        "RETENTION",
        "CLEANUP",
        "MEASUREMENT",
        "ABSENCE"
      ]
    },
    "order_basis": {
      "$ref": "#/$defs/Store_verified_order_basis"
    }
  },
  "required": [
    "subject_record_id",
    "verifier_ref",
    "policy_ref",
    "checked_at",
    "verdict",
    "role"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_verified_order_basis

관측 선후를 독립적으로 검증한 비교 영역

**형식:** object · **제약:** 필수 키 `domain_ref`, `rule_ref`, `sequence_no`; 정의 외 키 금지; 키 `domain_ref`, `rule_ref`, `sequence_no`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `domain_ref` | same owner/binding/path/field ordering domain | 필수 | string | 최소 길이 1 | `"mock-order-title"` |
| `rule_ref` | 비교 규칙 revision | 필수 | string | 최소 길이 1 | `"mock-order-v1"` |
| `sequence_no` | 독립 비교 가능한 sequence | 필수 | integer | 최소 0; 최대 9007199254740991 | `1` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "domain_ref": "mock-order-title",
  "rule_ref": "mock-order-v1",
  "sequence_no": 1
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "domain_ref": {
      "type": "string",
      "minLength": 1
    },
    "rule_ref": {
      "type": "string",
      "minLength": 1
    },
    "sequence_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    }
  },
  "required": [
    "domain_ref",
    "rule_ref",
    "sequence_no"
  ],
  "additionalProperties": false
}
```

</details>
