# DB JSONB 상세 사전 08 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_goal_state

Exact accepted goal state; mutation keys equal frozen plan, READ query and attempt pair and empty effects. At acceptance initial NOT_ATTEMPTED/UNDETERMINED and RESERVED claims, no dispatch/attempt; evidence of admission separate. U11 controls actual start and effects, U12 judgment. EX-01: READ pair/goal constraints in this active Store_ schema override pinned descriptive shape; positive exact proof remains mandatory at TX04A, query return alone cannot prove completion.

**형식:** object · **제약:** 필수 키 `phase`, `result`, `effects`, `dispatches`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `phase`, `result`, `effects`, `dispatches`, `ended_at`, `result_evidence_id`, `query_result`, `attempt_verdict`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `phase` | ST01 | 필수 | string | 허용 `ACCEPTED`, `EXECUTING`, `VERIFYING`, `ENDED` | `"ACCEPTED"` |
| `result` | ST03 | 필수 | string | 허용 `UNDETERMINED`, `CONFIRMED`, `FAILED`, `UNKNOWN`, `NOT_REACHED` | `"UNDETERMINED"` |
| `effects` | effect UUID map | 필수 | object | 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_effect_state](DB-JSON-08-RB03.md#schema-store_effect_state) 참조 [Store_effect_state](DB-JSON-08-RB03.md#schema-store_effect_state) | `{}` |
| `dispatches` | active or unresolved attempt UUID map | 필수 | object | 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_dispatch](DB-JSON-08-RB03.md#schema-store_dispatch) 참조 [Store_dispatch](DB-JSON-08-RB03.md#schema-store_dispatch) | `{}` |
| `ended_at` | 목표 종료 | 선택/조건부 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |
| `result_evidence_id` | 판정 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `query_result` | ST04 current query result for read goals, independent of observed facts | 선택/조건부 | string | 허용 `UNDETERMINED`, `RETURNED`, `BLOCKED`, `ERROR`, `UNKNOWN`, `NOT_REACHED` | `"UNDETERMINED"` |
| `attempt_verdict` | ST02 read goal attempt confirmation when no effect plan; independent of query result | 선택/조건부 | string | 허용 `NOT_ATTEMPTED`, `ATTEMPTED`, `UNKNOWN` | `"NOT_ATTEMPTED"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "phase": "ACCEPTED",
  "result": "UNDETERMINED",
  "effects": {},
  "dispatches": {},
  "attempt_verdict": "NOT_ATTEMPTED",
  "query_result": "UNDETERMINED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "phase": {
      "type": "string",
      "enum": [
        "ACCEPTED",
        "EXECUTING",
        "VERIFYING",
        "ENDED"
      ]
    },
    "result": {
      "type": "string",
      "enum": [
        "UNDETERMINED",
        "CONFIRMED",
        "FAILED",
        "UNKNOWN",
        "NOT_REACHED"
      ]
    },
    "effects": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/UUID"
      },
      "additionalProperties": {
        "$ref": "#/$defs/Store_effect_state"
      }
    },
    "dispatches": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/UUID"
      },
      "additionalProperties": {
        "$ref": "#/$defs/Store_dispatch"
      }
    },
    "ended_at": {
      "$ref": "#/$defs/Timestamp"
    },
    "result_evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "query_result": {
      "type": "string",
      "enum": [
        "UNDETERMINED",
        "RETURNED",
        "BLOCKED",
        "ERROR",
        "UNKNOWN",
        "NOT_REACHED"
      ]
    },
    "attempt_verdict": {
      "type": "string",
      "enum": [
        "NOT_ATTEMPTED",
        "ATTEMPTED",
        "UNKNOWN"
      ]
    }
  },
  "required": [
    "phase",
    "result",
    "effects",
    "dispatches"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "phase": {
            "const": "ENDED"
          }
        }
      },
      "then": {
        "required": [
          "ended_at",
          "result_evidence_id"
        ],
        "properties": {
          "result": {
            "enum": [
              "CONFIRMED",
              "FAILED",
              "UNKNOWN",
              "NOT_REACHED"
            ]
          }
        }
      },
      "else": {
        "properties": {
          "result": {
            "const": "UNDETERMINED"
          }
        },
        "not": {
          "required": [
            "ended_at"
          ]
        }
      }
    },
    {
      "if": {
        "anyOf": [
          {
            "required": [
              "query_result"
            ]
          },
          {
            "required": [
              "attempt_verdict"
            ]
          }
        ]
      },
      "then": {
        "required": [
          "query_result",
          "attempt_verdict"
        ],
        "properties": {
          "effects": {
            "type": "object",
            "maxProperties": 0
          },
          "dispatches": {
            "type": "object",
            "additionalProperties": {
              "properties": {
                "kind": {
                  "const": "READ"
                }
              },
              "required": [
                "kind"
              ]
            }
          }
        }
      },
      "else": {
        "properties": {
          "effects": {
            "type": "object",
            "minProperties": 1
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "phase": {
            "const": "ACCEPTED"
          }
        }
      },
      "then": {
        "properties": {
          "dispatches": {
            "type": "object",
            "maxProperties": 0
          },
          "query_result": {
            "const": "UNDETERMINED"
          },
          "attempt_verdict": {
            "const": "NOT_ATTEMPTED"
          },
          "effects": {
            "additionalProperties": {
              "allOf": [
                {
                  "$ref": "#/$defs/Store_effect_state"
                },
                {
                  "properties": {
                    "claim_state": {
                      "const": "RESERVED"
                    },
                    "attempt_verdict": {
                      "const": "NOT_ATTEMPTED"
                    },
                    "verdict": {
                      "const": "UNDETERMINED"
                    },
                    "claim_resolutions": {
                      "type": "array",
                      "maxItems": 0
                    }
                  },
                  "not": {
                    "anyOf": [
                      {
                        "required": [
                          "attempt_id"
                        ]
                      },
                      {
                        "required": [
                          "effect_assessment"
                        ]
                      }
                    ]
                  }
                }
              ]
            }
          }
        },
        "not": {
          "anyOf": [
            {
              "required": [
                "result_evidence_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "phase": {
            "const": "ENDED"
          }
        }
      },
      "then": {
        "properties": {
          "effects": {
            "additionalProperties": {
              "properties": {
                "verdict": {
                  "enum": [
                    "CONFIRMED",
                    "FAILED",
                    "UNKNOWN",
                    "NOT_REACHED"
                  ]
                }
              }
            }
          },
          "query_result": {
            "enum": [
              "RETURNED",
              "BLOCKED",
              "ERROR",
              "UNKNOWN",
              "NOT_REACHED"
            ]
          }
        }
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "result_evidence_id"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "required": [
          "query_result"
        ],
        "properties": {
          "query_result": {
            "const": "RETURNED"
          }
        }
      },
      "then": {
        "required": [
          "attempt_verdict"
        ],
        "properties": {
          "attempt_verdict": {
            "const": "ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "query_result"
        ],
        "properties": {
          "query_result": {
            "const": "NOT_REACHED"
          }
        }
      },
      "then": {
        "required": [
          "attempt_verdict"
        ],
        "properties": {
          "attempt_verdict": {
            "const": "NOT_ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "query_result"
        ],
        "properties": {
          "result": {
            "const": "CONFIRMED"
          }
        }
      },
      "then": {
        "properties": {
          "query_result": {
            "const": "RETURNED"
          },
          "attempt_verdict": {
            "const": "ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "query_result"
        ],
        "properties": {
          "result": {
            "const": "NOT_REACHED"
          }
        }
      },
      "then": {
        "properties": {
          "attempt_verdict": {
            "const": "NOT_ATTEMPTED"
          }
        }
      }
    }
  ],
  "description": "Exact accepted goal state; mutation keys equal frozen plan, READ query and attempt pair and empty effects. At acceptance initial NOT_ATTEMPTED/UNDETERMINED and RESERVED claims, no dispatch/attempt; evidence of admission separate. U11 controls actual start and effects, U12 judgment. EX-01: READ pair/goal constraints in this active Store_ schema override pinned descriptive shape; positive exact proof remains mandatory at TX04A, query return alone cannot prove completion."
}
```

</details>

## SCHEMA-Store_effect_state

현재 효과 및 미확인 fence; 과거 변화 history

**형식:** object · **제약:** 필수 키 `claim_state`, `attempt_verdict`, `verdict`, `claim_resolutions`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `claim_state`, `attempt_id`, `attempt_verdict`, `verdict`, `evidence_id`, `claim_resolutions`, `effect_assessment`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `claim_state` | 경합 유지 상태 | 필수 | string | 허용 `RESERVED`, `ACTIVE`, `UNRESOLVED`, `RELEASED` | `"RESERVED"` |
| `attempt_id` | 정확 실행 시도 연결 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `attempt_verdict` | ST02 | 필수 | string | 허용 `NOT_ATTEMPTED`, `ATTEMPTED`, `UNKNOWN` | `"NOT_ATTEMPTED"` |
| `verdict` | 효과 판정 | 필수 | string | 허용 `UNDETERMINED`, `CONFIRMED`, `FAILED`, `UNKNOWN`, `NOT_REACHED` | `"UNDETERMINED"` |
| `evidence_id` | 판정 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `claim_resolutions` | 정확 NEW slot 해소 근거; original claims in accepted_inputs | 필수 | array | 최소 원소 0; 원소: [Store_claim_resolution](DB-JSON-08-RB03.md#schema-store_claim_resolution) 참조 [Store_claim_resolution](DB-JSON-08-RB03.md#schema-store_claim_resolution) | `[]` |
| `effect_assessment` | exact effect evidence | 선택/조건부 | [Store_effect_assessment](DB-JSON-08-RB03.md#schema-store_effect_assessment) | 참조 [Store_effect_assessment](DB-JSON-08-RB03.md#schema-store_effect_assessment) | `{"verdict":"UNKNOWN","reason":"CALL_BOUNDARY_UNCERTAIN","proof_refs":[]}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "claim_state": "RESERVED",
  "attempt_verdict": "NOT_ATTEMPTED",
  "verdict": "UNDETERMINED",
  "claim_resolutions": []
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "claim_state": {
      "type": "string",
      "enum": [
        "RESERVED",
        "ACTIVE",
        "UNRESOLVED",
        "RELEASED"
      ]
    },
    "attempt_id": {
      "$ref": "#/$defs/UUID"
    },
    "attempt_verdict": {
      "type": "string",
      "enum": [
        "NOT_ATTEMPTED",
        "ATTEMPTED",
        "UNKNOWN"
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
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "claim_resolutions": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_claim_resolution"
      },
      "minItems": 0
    },
    "effect_assessment": {
      "$ref": "#/$defs/Store_effect_assessment"
    }
  },
  "required": [
    "claim_state",
    "attempt_verdict",
    "verdict",
    "claim_resolutions"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "attempt_verdict": {
            "enum": [
              "ATTEMPTED",
              "UNKNOWN"
            ]
          }
        }
      },
      "then": {
        "required": [
          "attempt_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "UNKNOWN"
          }
        }
      },
      "then": {
        "properties": {
          "claim_state": {
            "const": "UNRESOLVED"
          }
        },
        "required": [
          "evidence_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "CONFIRMED"
          }
        }
      },
      "then": {
        "required": [
          "effect_assessment"
        ],
        "properties": {
          "effect_assessment": {
            "properties": {
              "verdict": {
                "enum": [
                  "CONFIRMED"
                ]
              }
            }
          },
          "attempt_verdict": {
            "const": "ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "FAILED"
          }
        }
      },
      "then": {
        "required": [
          "effect_assessment"
        ],
        "properties": {
          "effect_assessment": {
            "properties": {
              "verdict": {
                "enum": [
                  "PROVEN_ABSENT"
                ]
              }
            }
          },
          "attempt_verdict": {
            "const": "ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "NOT_REACHED"
          }
        }
      },
      "then": {
        "required": [
          "effect_assessment"
        ],
        "properties": {
          "effect_assessment": {
            "properties": {
              "verdict": {
                "enum": [
                  "NOT_ATTEMPTED",
                  "PROVEN_ABSENT"
                ]
              }
            }
          },
          "attempt_verdict": {
            "const": "NOT_ATTEMPTED"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "UNKNOWN"
          }
        }
      },
      "then": {
        "required": [
          "effect_assessment"
        ],
        "properties": {
          "effect_assessment": {
            "properties": {
              "verdict": {
                "enum": [
                  "UNKNOWN",
                  "DISPUTED"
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
          "verdict": {
            "enum": [
              "CONFIRMED",
              "FAILED",
              "NOT_REACHED",
              "UNKNOWN"
            ]
          }
        }
      },
      "then": {
        "required": [
          "evidence_id"
        ]
      }
    },
    {
      "if": {
        "required": [
          "effect_assessment"
        ],
        "properties": {
          "effect_assessment": {
            "properties": {
              "verdict": {
                "enum": [
                  "UNKNOWN",
                  "DISPUTED"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "claim_state": {
            "const": "UNRESOLVED"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "claim_state": {
            "const": "RELEASED"
          }
        }
      },
      "then": {
        "required": [
          "evidence_id",
          "effect_assessment"
        ],
        "properties": {
          "attempt_verdict": {
            "enum": [
              "NOT_ATTEMPTED",
              "ATTEMPTED"
            ]
          },
          "verdict": {
            "enum": [
              "CONFIRMED",
              "FAILED",
              "NOT_REACHED"
            ]
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_claim_resolution

신규 대상→실제 대상의 정확 연결; immutable original claim retained

**형식:** object · **제약:** 필수 키 `claim_index`, `resolved_segments`, `evidence_id`; 정의 외 키 금지; 키 `claim_index`, `resolved_segments`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `claim_index` | 원래 계획의 정확 claim 배열 위치 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `resolved_segments` | 검증 정규 대상 경로 | 필수 | array | 최소 원소 0; 원소: string 최소 길이 1 | `[]` |
| `evidence_id` | 정확 독립 매핑 근거 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "claim_index": 0,
  "resolved_segments": [],
  "evidence_id": "00000000-0000-4000-8000-000000000011"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "claim_index": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "resolved_segments": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1
      },
      "minItems": 0
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "claim_index",
    "resolved_segments",
    "evidence_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_effect_assessment

U12; U12: Definitive requires exact independently qualified causal/nonreach proof; PROVEN_ABSENT requires nonoccurrence and no delayed effect. No release/retry by receipt or timeout.

**형식:** object · **제약:** 필수 키 `verdict`, `proof_refs`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `reason`, `proof_refs`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 효과 확인 | 필수 | string | 허용 `NOT_ATTEMPTED`, `CONFIRMED`, `PROVEN_ABSENT`, `UNKNOWN`, `DISPUTED` | `"UNKNOWN"` |
| `reason` | 정확 판단 이유 | 선택/조건부 | string | 최소 길이 1 | `"CALL_BOUNDARY_UNCERTAIN"` |
| `proof_refs` | 적격 근거 | 필수 | array | 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "UNKNOWN",
  "reason": "CALL_BOUNDARY_UNCERTAIN",
  "proof_refs": []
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
        "NOT_ATTEMPTED",
        "CONFIRMED",
        "PROVEN_ABSENT",
        "UNKNOWN",
        "DISPUTED"
      ]
    },
    "reason": {
      "type": "string",
      "minLength": 1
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
    "verdict",
    "proof_refs"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "CONFIRMED",
              "PROVEN_ABSENT",
              "NOT_ATTEMPTED"
            ]
          }
        }
      },
      "then": {
        "properties": {
          "proof_refs": {
            "minItems": 1
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "UNKNOWN",
              "DISPUTED"
            ]
          }
        }
      },
      "then": {
        "required": [
          "reason"
        ]
      }
    }
  ],
  "description": "U12; U12: Definitive requires exact independently qualified causal/nonreach proof; PROVEN_ABSENT requires nonoccurrence and no delayed effect. No release/retry by receipt or timeout."
}
```

</details>

## SCHEMA-Store_dispatch

현재 실행 시작 fence; history retains past attempts

**형식:** object · **제약:** 필수 키 `kind`, `state`, `effect_ids`, `sequence_no`, `evidence_id`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `kind`, `state`, `access_id`, `effect_ids`, `sequence_no`, `started_at`, `evidence_id`, `execution_guard`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 읽기/쓰기 | 필수 | string | 허용 `READ`, `WRITE` | `"WRITE"` |
| `state` | RESERVED allocation; STARTED durable may-send fence, not actual external attempt proof; ENDED dispatch fence retained until safe retirement | 필수 | string | 허용 `RESERVED`, `STARTED`, `ENDED` | `"RESERVED"` |
| `access_id` | 검증 접근 문맥 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000017"` |
| `effect_ids` | 연관 효과 ID set | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000017"]` |
| `sequence_no` | 안정 시도 순번 | 필수 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `started_at` | durable possible external send/handoff boundary time, not actual attempt | 선택/조건부 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |
| `evidence_id` | 예약/시작/종료 증거 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000017"` |
| `execution_guard` | managed write fence | 선택/조건부 | [Store_execution_guard](DB-JSON-08-RB03.md#schema-store_execution_guard) | 참조 [Store_execution_guard](DB-JSON-08-RB03.md#schema-store_execution_guard) | `{"lease_ref":"l","access_generation":1,"permit_ref":"p","consumed":false,"fence_ref":"f","plan_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "WRITE",
  "state": "RESERVED",
  "access_id": "00000000-0000-4000-8000-000000000017",
  "effect_ids": [
    "00000000-0000-4000-8000-000000000017"
  ],
  "sequence_no": 1,
  "evidence_id": "00000000-0000-4000-8000-000000000017",
  "execution_guard": {
    "lease_ref": "l",
    "access_generation": 1,
    "permit_ref": "p",
    "consumed": false,
    "fence_ref": "f",
    "plan_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  }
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
        "READ",
        "WRITE"
      ]
    },
    "state": {
      "type": "string",
      "enum": [
        "RESERVED",
        "STARTED",
        "ENDED"
      ]
    },
    "access_id": {
      "$ref": "#/$defs/UUID"
    },
    "effect_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "sequence_no": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "started_at": {
      "$ref": "#/$defs/Timestamp"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "execution_guard": {
      "$ref": "#/$defs/Store_execution_guard"
    }
  },
  "required": [
    "kind",
    "state",
    "effect_ids",
    "sequence_no",
    "evidence_id"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "kind": {
            "const": "WRITE"
          }
        }
      },
      "then": {
        "required": [
          "access_id",
          "execution_guard"
        ],
        "properties": {
          "effect_ids": {
            "minItems": 1
          }
        }
      },
      "else": {
        "properties": {
          "effect_ids": {
            "maxItems": 0
          }
        },
        "not": {
          "required": [
            "execution_guard"
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "state": {
            "const": "RESERVED"
          }
        }
      },
      "then": {
        "not": {
          "required": [
            "started_at"
          ]
        },
        "properties": {
          "execution_guard": {
            "properties": {
              "consumed": {
                "const": false
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "state": {
            "const": "STARTED"
          }
        }
      },
      "then": {
        "required": [
          "started_at"
        ],
        "properties": {
          "execution_guard": {
            "properties": {
              "consumed": {
                "const": true
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "execution_guard"
        ],
        "properties": {
          "execution_guard": {
            "properties": {
              "consumed": {
                "const": true
              }
            }
          }
        }
      },
      "then": {
        "required": [
          "started_at"
        ],
        "properties": {
          "state": {
            "enum": [
              "STARTED",
              "ENDED"
            ]
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "execution_guard"
        ],
        "properties": {
          "execution_guard": {
            "properties": {
              "consumed": {
                "const": false
              }
            }
          }
        }
      },
      "then": {
        "not": {
          "required": [
            "started_at"
          ]
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_execution_guard

외부 효과 전 durable one-shot fence

**형식:** object · **제약:** 필수 키 `lease_ref`, `access_generation`, `permit_ref`, `consumed`, `fence_ref`, `plan_digest`; 정의 외 키 금지; 키 `lease_ref`, `access_generation`, `permit_ref`, `consumed`, `fence_ref`, `plan_digest`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `lease_ref` | nonsecret worker lease identity | 필수 | string | 최소 길이 1 | `"lease-a"` |
| `access_generation` | 정확 현재 세대 | 필수 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `permit_ref` | nonsecret permit identity, never capability | 필수 | string | 최소 길이 1 | `"permit-a"` |
| `consumed` | durable may-send authorization consumed once; not actual attempt or result | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `fence_ref` | durable fence identity | 필수 | string | 최소 길이 1 | `"fence-a"` |
| `plan_digest` | immutable effect plan digest | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "lease_ref": "lease-a",
  "access_generation": 1,
  "permit_ref": "permit-a",
  "consumed": false,
  "fence_ref": "fence-a",
  "plan_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "lease_ref": {
      "type": "string",
      "minLength": 1
    },
    "access_generation": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "permit_ref": {
      "type": "string",
      "minLength": 1
    },
    "consumed": {
      "type": "boolean"
    },
    "fence_ref": {
      "type": "string",
      "minLength": 1
    },
    "plan_digest": {
      "$ref": "#/$defs/Digest"
    }
  },
  "required": [
    "lease_ref",
    "access_generation",
    "permit_ref",
    "consumed",
    "fence_ref",
    "plan_digest"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_access_scope

Current nonsecret auth/control phase independently of actual session_usage, permission, cleanup. Exact work-goal pairs and selected preparation version, no fake work for auth-only. SNS sharing evidence candidate only; no activation.

**형식:** object · **제약:** 필수 키 `purpose`, `target_ids`, `sharing_consent`, `goals`, `auth_phase`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `purpose`, `target_ids`, `sharing_consent`, `consent_evidence_id`, `goals`, `account_check`, `sns_consent_ref`, `auth_phase`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `purpose` | 정확 인증/관리/공개 조회 목적 | 필수 | string | 최소 길이 1 | `"MANAGEMENT_READ"` |
| `target_ids` | 허용 정확 대상 ID set | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000005"]` |
| `sharing_consent` | 명시 세션 재사용 동의 여부 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `consent_evidence_id` | 별도 동의 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `goals` | 정확 허용 업무/목표 쌍 집합; 독립 연결/인증은 빈 배열 | 필수 | array | 최소 원소 0; 원소: [Store_access_goal](DB-JSON-08-RB03.md#schema-store_access_goal) 참조 [Store_access_goal](DB-JSON-08-RB03.md#schema-store_access_goal) | `[{"work_id":"00000000-0000-4000-8000-000000000006","goal_id":"00000000-0000-4000-8000-000000000007","selection_change_no":0}]` |
| `account_check` | exact account assessment | 선택/조건부 | [Store_account_check](DB-JSON-08-RB03.md#schema-store_account_check) | 참조 [Store_account_check](DB-JSON-08-RB03.md#schema-store_account_check) | `{"verdict":"unverified","generation":1}` |
| `sns_consent_ref` | 정확 승인 범위의 consent ref | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000031"` |
| `auth_phase` | 현재 인증·뷰어 제어 절차의 비밀 없는 상태; 실제 세션/권한/폐기와 독립 | 필수 | string | 허용 `HUMAN`, `VERIFYING`, `VERIFIED`, `BLOCKED`, `UNKNOWN`, `CLOSED` | `"HUMAN"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "purpose": "MANAGEMENT_READ",
  "goals": [
    {
      "work_id": "00000000-0000-4000-8000-000000000006",
      "goal_id": "00000000-0000-4000-8000-000000000007",
      "selection_change_no": 0
    }
  ],
  "target_ids": [
    "00000000-0000-4000-8000-000000000005"
  ],
  "sharing_consent": false,
  "auth_phase": "HUMAN"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "purpose": {
      "type": "string",
      "minLength": 1
    },
    "target_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "sharing_consent": {
      "type": "boolean"
    },
    "consent_evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "goals": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_access_goal"
      },
      "minItems": 0
    },
    "account_check": {
      "$ref": "#/$defs/Store_account_check"
    },
    "sns_consent_ref": {
      "$ref": "#/$defs/UUID"
    },
    "auth_phase": {
      "type": "string",
      "enum": [
        "HUMAN",
        "VERIFYING",
        "VERIFIED",
        "BLOCKED",
        "UNKNOWN",
        "CLOSED"
      ]
    }
  },
  "required": [
    "purpose",
    "target_ids",
    "sharing_consent",
    "goals",
    "auth_phase"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "sharing_consent": {
            "const": true
          }
        },
        "required": [
          "sharing_consent"
        ]
      },
      "then": {
        "required": [
          "consent_evidence_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "purpose": {
            "const": "ACCOUNT_LINK"
          }
        },
        "required": [
          "purpose"
        ]
      },
      "then": {
        "properties": {
          "goals": {
            "maxItems": 0
          }
        }
      }
    }
  ],
  "description": "Current nonsecret auth/control phase independently of actual session_usage, permission, cleanup. Exact work-goal pairs and selected preparation version, no fake work for auth-only. SNS sharing evidence candidate only; no activation."
}
```

</details>

## SCHEMA-Store_access_goal

Exact work+goal pair and prestart selection version (accepted frozen basis thereafter); prep_token where applicable. No cross-product or scope widening.

**형식:** object · **제약:** 필수 키 `work_id`, `goal_id`, `selection_change_no`; 정의 외 키 금지; 키 `work_id`, `goal_id`, `permission`, `selection_change_no`, `prep_token`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `work_id` | 요청 ID | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `goal_id` | 해당 요청의 목표 ID | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `permission` | exact work/goal permission | 선택/조건부 | [Store_goal_permission](DB-JSON-08-RB03.md#schema-store_goal_permission) | 참조 [Store_goal_permission](DB-JSON-08-RB03.md#schema-store_goal_permission) | `{"verdict":"unverified","generation":1,"target_ids":[],"effect_ids":[]}` |
| `selection_change_no` | 정확 선택 변경 기준 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `prep_token` | 해당 준비 기준 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000015"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "work_id": "00000000-0000-4000-8000-000000000011",
  "goal_id": "00000000-0000-4000-8000-000000000011",
  "selection_change_no": 0
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "permission": {
      "$ref": "#/$defs/Store_goal_permission"
    },
    "selection_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "prep_token": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "work_id",
    "goal_id",
    "selection_change_no"
  ],
  "additionalProperties": false,
  "description": "Exact work+goal pair and prestart selection version (accepted frozen basis thereafter); prep_token where applicable. No cross-product or scope widening."
}
```

</details>

## SCHEMA-Store_goal_permission

Exact work-goal/operation/target/effect/rule/identity/generation and validity proof. NOT_APPLICABLE cannot authorize a work-goal effect; auth-only has no goal permission rows.

**형식:** object · **제약:** 필수 키 `verdict`, `generation`, `target_ids`, `effect_ids`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `generation`, `target_ids`, `effect_ids`, `evidence_id`, `expires_at`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 업무 권한 | 필수 | string | 허용 `granted`, `denied`, `unverified`, `not_applicable` | `"unverified"` |
| `generation` | 접근 세대 | 필수 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `target_ids` | 정확 대상 ID set | 필수 | array | 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `effect_ids` | 정확 효과 ID set | 필수 | array | 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `evidence_id` | 검증 권한 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000023"` |
| `expires_at` | 권한 만료 | 선택/조건부 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "unverified",
  "generation": 1,
  "target_ids": [],
  "effect_ids": []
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
        "granted",
        "denied",
        "unverified",
        "not_applicable"
      ]
    },
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "target_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "uniqueItems": true
    },
    "effect_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "uniqueItems": true
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "expires_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "verdict",
    "generation",
    "target_ids",
    "effect_ids"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "granted",
              "denied"
            ]
          }
        },
        "required": [
          "verdict"
        ]
      },
      "then": {
        "required": [
          "evidence_id"
        ]
      }
    }
  ],
  "description": "Exact work-goal/operation/target/effect/rule/identity/generation and validity proof. NOT_APPLICABLE cannot authorize a work-goal effect; auth-only has no goal permission rows."
}
```

</details>

## SCHEMA-Store_account_check

Definitive match/mismatch or verified observed candidate with no expected selection requires exact identity proof; same access generation, owner/platform/environment. NOT_SPECIFIED not work authority.

**형식:** object · **제약:** 필수 키 `verdict`, `generation`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `generation`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 검증 상태 | 필수 | string | 허용 `matched`, `mismatched`, `unverified`, `not_specified` | `"unverified"` |
| `generation` | 검증 당시 세대 | 필수 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `evidence_id` | 검증 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000022"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "unverified",
  "generation": 1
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
        "matched",
        "mismatched",
        "unverified",
        "not_specified"
      ]
    },
    "generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "verdict",
    "generation"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "matched",
              "mismatched",
              "not_specified"
            ]
          }
        },
        "required": [
          "verdict"
        ]
      },
      "then": {
        "required": [
          "evidence_id"
        ]
      }
    }
  ],
  "description": "Definitive match/mismatch or verified observed candidate with no expected selection requires exact identity proof; same access generation, owner/platform/environment. NOT_SPECIFIED not work authority."
}
```

</details>
