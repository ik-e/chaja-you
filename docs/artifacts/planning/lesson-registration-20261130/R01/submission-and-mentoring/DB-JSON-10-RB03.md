# DB JSONB 상세 사전 10 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_facts_ATTEMPT

history ATTEMPT 형식

**형식:** object · **제약:** 필수 키 `kind`, `stage`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `kind`, `stage`, `effect_ids`, `duration_ms`, `reason_code`, `attempt_verdict`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 읽기/쓰기 | 필수 | string | 허용 `READ`, `WRITE` | `"READ"` |
| `stage` | 실행 경계 | 필수 | string | 허용 `RESERVED`, `STARTED`, `ENDED`, `UNKNOWN` | `"RESERVED"` |
| `effect_ids` | 정확 효과 | 선택/조건부 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `duration_ms` | 실측 monotonic duration | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `5` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `attempt_verdict` | N12 ST02 qualified actual attempt/nonreach/unknown judgment; independent of dispatch stage | 선택/조건부 | string | 허용 `NOT_ATTEMPTED`, `ATTEMPTED`, `UNKNOWN` | `"UNKNOWN"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "READ",
  "stage": "RESERVED"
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
    "stage": {
      "type": "string",
      "enum": [
        "RESERVED",
        "STARTED",
        "ENDED",
        "UNKNOWN"
      ]
    },
    "effect_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "duration_ms": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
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
    "kind",
    "stage"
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
          "effect_ids"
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
        }
      }
    },
    {
      "if": {
        "properties": {
          "stage": {
            "const": "RESERVED"
          }
        }
      },
      "then": {
        "not": {
          "required": [
            "attempt_verdict"
          ]
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_facts_QUERY

For OFFICIAL_PREVIEW require exact current work/goal, preview_prep_token, command correlation, rule/source and qualified zero-mutation path/returned representation proof in history; no raw preview body, no APPLIED observation or accepted READ.

**형식:** object · **제약:** 필수 키 `query_result`, `route`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `query_result`, `route`, `reason_code`, `query`, `coverage`, `preview_prep_token`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `query_result` | ST04 | 필수 | string | 허용 `UNDETERMINED`, `RETURNED`, `BLOCKED`, `ERROR`, `UNKNOWN`, `NOT_REACHED` | `"RETURNED"` |
| `route` | V12 | 필수 | string | 허용 `MANAGEMENT`, `PUBLIC`, `OFFICIAL_PREVIEW` | `"MANAGEMENT"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `query` | 정확 요청 범위; frozen selection에서 재구성 불가한 support/readback에만 | 선택/조건부 | [Store_query_spec](DB-JSON-04-RB03.md#schema-store_query_spec) | 참조 [Store_query_spec](DB-JSON-04-RB03.md#schema-store_query_spec) | `{"purpose":"DISCOVERY","route":"MANAGEMENT","paths":["/listing"]}` |
| `coverage` | 정확 조회 요청 범위의 확인 범위 | 선택/조건부 | string | 허용 `COMPLETE`, `PARTIAL`, `UNKNOWN` | `"COMPLETE"` |
| `preview_prep_token` | 공식 무변경 미리보기의 정확 준비 문맥 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000016"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "query_result": "RETURNED",
  "route": "MANAGEMENT"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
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
    "route": {
      "type": "string",
      "enum": [
        "MANAGEMENT",
        "PUBLIC",
        "OFFICIAL_PREVIEW"
      ]
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "query": {
      "$ref": "#/$defs/Store_query_spec"
    },
    "coverage": {
      "enum": [
        "COMPLETE",
        "PARTIAL",
        "UNKNOWN"
      ]
    },
    "preview_prep_token": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "query_result",
    "route"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "required": [
          "coverage"
        ],
        "properties": {
          "query_result": {
            "enum": [
              "UNDETERMINED",
              "BLOCKED",
              "ERROR",
              "UNKNOWN",
              "NOT_REACHED"
            ]
          }
        }
      },
      "then": {
        "properties": {
          "coverage": {
            "const": "UNKNOWN"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "route": {
            "const": "OFFICIAL_PREVIEW"
          }
        }
      },
      "then": {
        "required": [
          "preview_prep_token",
          "query"
        ],
        "properties": {
          "query": {
            "properties": {
              "purpose": {
                "const": "DISCOVERY"
              },
              "route": {
                "const": "OFFICIAL_PREVIEW"
              }
            }
          }
        }
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "preview_prep_token"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "For OFFICIAL_PREVIEW require exact current work/goal, preview_prep_token, command correlation, rule/source and qualified zero-mutation path/returned representation proof in history; no raw preview body, no APPLIED observation or accepted READ."
}
```

</details>

## SCHEMA-Store_facts_OBSERVATION

history OBSERVATION 형식

**형식:** object · **제약:** 필수 키 `applicability`, `verdict`, `field_key`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `applicability`, `verdict`, `field_key`, `value`, `order_ref`, `query_result`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `applicability` | ST05 | 필수 | string | 허용 `APPLICABLE`, `NOT_APPLICABLE`, `UNKNOWN` | `"APPLICABLE"` |
| `verdict` | ST06 | 필수 | string | 허용 `NOT_CHECKED`, `PRESENT`, `ABSENT`, `UNKNOWN` | `"PRESENT"` |
| `field_key` | exact catalog field key | 필수 | string | 허용 `obs.title`, `obs.author`, `obs.native_id`, `obs.locator`, `obs.created_at`, `obs.modified_at`, `obs.draft_at`, `obs.expiry_remaining`, `obs.submission`, `obs.review`, `obs.rejection_reason`, `obs.visibility`, `obs.operation`, `obs.price`, `obs.operation_mode`, `obs.profile_summary`, `obs.media`, `obs.region`, `obs.radius_m`, `obs.service_relations`, `obs.service_display_name`, `obs.service_description`, `obs.credentials`, `obs.qa`, `obs.completeness`, `obs.settings_state`, `obs.registration_step`, `obs.category`, `obs.description`, `obs.review_request_url`, `obs.statistics`, `obs.session_count`, `obs.service_names`, `obs.prerequisite`, `obs.existence` | `"obs.title"` |
| `value` | typed by field_key | 선택/조건부 | 조건/상위 구조로 결정 | 직접 제약 없음(상위·업무 조건 별도) | `"보컬 레슨"` |
| `order_ref` | 정확 관측 선후 근거 | 선택/조건부 | string | 최소 길이 1 | `"mock-observation-1"` |
| `query_result` | ST04 | 선택/조건부 | string | 허용 `UNDETERMINED`, `RETURNED`, `BLOCKED`, `ERROR`, `UNKNOWN`, `NOT_REACHED` | `"RETURNED"` |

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
  "type": "object",
  "properties": {
    "applicability": {
      "type": "string",
      "enum": [
        "APPLICABLE",
        "NOT_APPLICABLE",
        "UNKNOWN"
      ]
    },
    "verdict": {
      "type": "string",
      "enum": [
        "NOT_CHECKED",
        "PRESENT",
        "ABSENT",
        "UNKNOWN"
      ]
    },
    "field_key": {
      "enum": [
        "obs.title",
        "obs.author",
        "obs.native_id",
        "obs.locator",
        "obs.created_at",
        "obs.modified_at",
        "obs.draft_at",
        "obs.expiry_remaining",
        "obs.submission",
        "obs.review",
        "obs.rejection_reason",
        "obs.visibility",
        "obs.operation",
        "obs.price",
        "obs.operation_mode",
        "obs.profile_summary",
        "obs.media",
        "obs.region",
        "obs.radius_m",
        "obs.service_relations",
        "obs.service_display_name",
        "obs.service_description",
        "obs.credentials",
        "obs.qa",
        "obs.completeness",
        "obs.settings_state",
        "obs.registration_step",
        "obs.category",
        "obs.description",
        "obs.review_request_url",
        "obs.statistics",
        "obs.session_count",
        "obs.service_names",
        "obs.prerequisite",
        "obs.existence"
      ]
    },
    "value": {},
    "order_ref": {
      "type": "string",
      "minLength": 1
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
    }
  },
  "required": [
    "applicability",
    "verdict",
    "field_key"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "PRESENT"
          }
        }
      },
      "then": {
        "required": [
          "value"
        ],
        "properties": {
          "applicability": {
            "const": "APPLICABLE"
          }
        },
        "oneOf": [
          {
            "properties": {
              "field_key": {
                "const": "obs.title"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.author"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.native_id"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.locator"
              },
              "value": {
                "$ref": "#/$defs/PublicLocator"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.created_at"
              },
              "value": {
                "$ref": "#/$defs/Timestamp"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.modified_at"
              },
              "value": {
                "$ref": "#/$defs/Timestamp"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.draft_at"
              },
              "value": {
                "$ref": "#/$defs/Timestamp"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.expiry_remaining"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.submission"
              },
              "value": {
                "type": "string",
                "enum": [
                  "NOT_SUBMITTED",
                  "SUBMITTED",
                  "WITHDRAWN"
                ]
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.review"
              },
              "value": {
                "type": "string",
                "enum": [
                  "PENDING",
                  "APPROVED",
                  "REJECTED"
                ]
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.rejection_reason"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.visibility"
              },
              "value": {
                "type": "string",
                "enum": [
                  "VISIBLE",
                  "NOT_VISIBLE"
                ]
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.operation"
              },
              "value": {
                "type": "string",
                "enum": [
                  "ACTIVE",
                  "INACTIVE"
                ]
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.price"
              },
              "value": {
                "$ref": "#/$defs/Catalog_observed_price"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.operation_mode"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.profile_summary"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.media"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "$ref": "#/$defs/Catalog_observed_media"
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.region"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.radius_m"
              },
              "value": {
                "type": "integer",
                "minimum": 0,
                "maximum": 9007199254740991
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.service_relations"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "$ref": "#/$defs/UUID"
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.service_display_name"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.service_description"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.credentials"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "$ref": "#/$defs/Catalog_observed_credential"
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.qa"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "$ref": "#/$defs/Catalog_qa"
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.completeness"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.settings_state"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.registration_step"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.category"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "type": "string",
                  "minLength": 1
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.description"
              },
              "value": {
                "type": "string",
                "minLength": 1
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.review_request_url"
              },
              "value": {
                "$ref": "#/$defs/PublicLocator"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.statistics"
              },
              "value": {
                "type": "object",
                "additionalProperties": {
                  "type": "integer",
                  "minimum": 0,
                  "maximum": 9007199254740991
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.session_count"
              },
              "value": {
                "type": "integer",
                "minimum": 1,
                "maximum": 9007199254740991
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.service_names"
              },
              "value": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "type": "string",
                  "minLength": 1
                }
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.prerequisite"
              },
              "value": {
                "$ref": "#/$defs/Catalog_prerequisite"
              }
            }
          },
          {
            "properties": {
              "field_key": {
                "const": "obs.existence"
              },
              "value": {
                "const": true
              }
            },
            "required": [
              "field_key"
            ]
          }
        ]
      },
      "else": {
        "not": {
          "required": [
            "value"
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "ABSENT"
          }
        }
      },
      "then": {
        "properties": {
          "applicability": {
            "const": "APPLICABLE"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "PRESENT",
              "ABSENT"
            ]
          }
        }
      },
      "then": {
        "properties": {
          "query_result": {
            "const": "RETURNED"
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_facts_JUDGMENT

history JUDGMENT 형식

**형식:** object · **제약:** 필수 키 `verdict`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `prior_verdict`, `reason_code`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `UNDETERMINED`, `CONFIRMED`, `FAILED`, `UNKNOWN`, `NOT_REACHED` | `"CONFIRMED"` |
| `prior_verdict` | 이전 판정 | 선택/조건부 | string | 허용 `UNDETERMINED`, `CONFIRMED`, `FAILED`, `UNKNOWN`, `NOT_REACHED` | `"UNDETERMINED"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "CONFIRMED",
  "evidence_id": "00000000-0000-4000-8000-000000000011"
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
        "UNDETERMINED",
        "CONFIRMED",
        "FAILED",
        "UNKNOWN",
        "NOT_REACHED"
      ]
    },
    "prior_verdict": {
      "type": "string",
      "enum": [
        "UNDETERMINED",
        "CONFIRMED",
        "FAILED",
        "UNKNOWN",
        "NOT_REACHED"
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
  "allOf": [
    {
      "if": {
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
          "prior_verdict"
        ],
        "properties": {
          "prior_verdict": {
            "const": "UNKNOWN"
          }
        }
      },
      "then": {
        "properties": {
          "verdict": {
            "enum": [
              "CONFIRMED",
              "FAILED",
              "NOT_REACHED"
            ]
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "prior_verdict"
        ]
      },
      "then": {
        "properties": {
          "prior_verdict": {
            "enum": [
              "UNDETERMINED",
              "UNKNOWN"
            ]
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_facts_ERROR

U14 exact owner/service occurrence and work/goal/effect or affected access/material/command scope; stage and existing EP rules reflect event-time judgment, no arbitrary raw diagnostic payload. Confirmed affected goals and possible goals disjoint; verify exact membership/compatibility and independently qualify confirmed impact and cause. Empty goal sets allowed for exact non-goal scope, not proof of no impact. No error record alone determines attempt, result, permission, release or cleanup. Policy refs point to existing EP01..12; retain exact applied policy revision through source/proof, no new policy. Codes/action/reason from reviewed safe registry; no provider text, secrets, request body, stack trace or arbitrary link.

**형식:** object · **제약:** 필수 키 `error_code`, `cause_certainty`, `affected_goal_ids`, `stage`, `policy_refs`, `possible_goal_ids`; 정의 외 키 금지; 키 `error_code`, `cause_certainty`, `affected_goal_ids`, `action_code`, `reason_code`, `stage`, `policy_refs`, `possible_goal_ids`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `error_code` | EP/구조화 오류 | 필수 | string | 최소 길이 1 | `"MOCK_EFFECT_UNKNOWN"` |
| `cause_certainty` | 원인 확인 수준 | 필수 | string | 허용 `CONFIRMED`, `UNKNOWN` | `"UNKNOWN"` |
| `affected_goal_ids` | 영향이 확인된 정확 목표 집합; 원인 확정 여부와 독립 | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000011"]` |
| `action_code` | 차단/복구 방향 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `stage` | 정확 오류 발생 단계 | 필수 | string | 허용 `INPUT`, `PREPARATION`, `ACCESS`, `ADMISSION`, `EXECUTION`, `VERIFICATION`, `CLEANUP`, `OPERATIONS` | `"EXECUTION"` |
| `policy_refs` | 적용한 기존 오류 정책 식별자 | 필수 | array | 최소 원소 1; 원소 중복 금지; 원소: string 허용 `EP01`, `EP02`, `EP03`, `EP04`, `EP05`, `EP06`, `EP07`, `EP08`, `EP09`, `EP10`, `EP11`, `EP12` | `["EP07","EP08"]` |
| `possible_goal_ids` | 실제 영향이 아직 확인되지 않은 정확 목표 후보 | 필수 | array | 최소 원소 0; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000012"]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "error_code": "MOCK_EFFECT_UNKNOWN",
  "cause_certainty": "UNKNOWN",
  "affected_goal_ids": [
    "00000000-0000-4000-8000-000000000011"
  ],
  "possible_goal_ids": [
    "00000000-0000-4000-8000-000000000012"
  ],
  "stage": "EXECUTION",
  "policy_refs": [
    "EP07",
    "EP08"
  ]
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "error_code": {
      "type": "string",
      "minLength": 1
    },
    "cause_certainty": {
      "type": "string",
      "enum": [
        "CONFIRMED",
        "UNKNOWN"
      ]
    },
    "affected_goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    },
    "action_code": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "stage": {
      "type": "string",
      "enum": [
        "INPUT",
        "PREPARATION",
        "ACCESS",
        "ADMISSION",
        "EXECUTION",
        "VERIFICATION",
        "CLEANUP",
        "OPERATIONS"
      ]
    },
    "policy_refs": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": [
          "EP01",
          "EP02",
          "EP03",
          "EP04",
          "EP05",
          "EP06",
          "EP07",
          "EP08",
          "EP09",
          "EP10",
          "EP11",
          "EP12"
        ]
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "possible_goal_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 0,
      "uniqueItems": true
    }
  },
  "required": [
    "error_code",
    "cause_certainty",
    "affected_goal_ids",
    "stage",
    "policy_refs",
    "possible_goal_ids"
  ],
  "additionalProperties": false,
  "description": "U14 exact owner/service occurrence and work/goal/effect or affected access/material/command scope; stage and existing EP rules reflect event-time judgment, no arbitrary raw diagnostic payload. Confirmed affected goals and possible goals disjoint; verify exact membership/compatibility and independently qualify confirmed impact and cause. Empty goal sets allowed for exact non-goal scope, not proof of no impact. No error record alone determines attempt, result, permission, release or cleanup. Policy refs point to existing EP01..12; retain exact applied policy revision through source/proof, no new policy. Codes/action/reason from reviewed safe registry; no provider text, secrets, request body, stack trace or arbitrary link."
}
```

</details>

## SCHEMA-Store_facts_INCIDENT

 U14: Service/owner exact incident correlation.incident_id plus immutable prior_record_id for later event and proof of affected scope. OPEN/MITIGATED/RESOLVED/UNKNOWN are operational judgments only. MITIGATED or RESOLVED requires qualified exact mitigation/resolution evidence; unresolved effects/claims, permission and goal verdict remain independently governed. No automatic alerts or privileged execution.

**형식:** object · **제약:** 필수 키 `state`, `classification`, `policy_ref`; 정의 외 키 금지; 키 `state`, `classification`, `policy_ref`, `responsibility`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `state` | 운영 사건 현재 판정 | 필수 | string | 허용 `OPEN`, `MITIGATED`, `RESOLVED`, `UNKNOWN` | `"OPEN"` |
| `classification` | 장애/안전/품질 구분 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `policy_ref` | 기준 revision | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `responsibility` | 담당 영역 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "state": "OPEN",
  "classification": "mock-choice-1",
  "policy_ref": "mock-choice-1"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "state": {
      "type": "string",
      "enum": [
        "OPEN",
        "MITIGATED",
        "RESOLVED",
        "UNKNOWN"
      ]
    },
    "classification": {
      "type": "string",
      "minLength": 1
    },
    "policy_ref": {
      "type": "string",
      "minLength": 1
    },
    "responsibility": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "state",
    "classification",
    "policy_ref"
  ],
  "additionalProperties": false,
  "description": " U14: Service/owner exact incident correlation.incident_id plus immutable prior_record_id for later event and proof of affected scope. OPEN/MITIGATED/RESOLVED/UNKNOWN are operational judgments only. MITIGATED or RESOLVED requires qualified exact mitigation/resolution evidence; unresolved effects/claims, permission and goal verdict remain independently governed. No automatic alerts or privileged execution."
}
```

</details>

## SCHEMA-Store_facts_ACTION

 U14: Record exact permitted protection/housekeeping/operational action occurrence and independent committed or qualified evidence for DONE; REQUESTED/FAILED/UNKNOWN cannot prove effect. No external-write bypass or automatic resume; no duplicate action for same occurrence.; 정확 직접 확인 안내 제공 및 허용된 최소 제공 기록. 안내 생성/전달/확인과 외부 결과의 적격 확인은 독립; 보존 시작 시계나 자동 파기/claim 해제 없음.

**형식:** object · **제약:** 필수 키 `action_code`, `verdict`; 정의 외 키 금지; 키 `action_code`, `verdict`, `evidence_id`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `action_code` | 보호/조치/개선/재검증/재개 승인 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `verdict` | 사건 판정 | 필수 | string | 허용 `REQUESTED`, `DONE`, `FAILED`, `UNKNOWN` | `"REQUESTED"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "action_code": "mock-choice-1",
  "verdict": "REQUESTED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "action_code": {
      "type": "string",
      "minLength": 1
    },
    "verdict": {
      "type": "string",
      "enum": [
        "REQUESTED",
        "DONE",
        "FAILED",
        "UNKNOWN"
      ]
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "action_code",
    "verdict"
  ],
  "additionalProperties": false,
  "description": " U14: Record exact permitted protection/housekeeping/operational action occurrence and independent committed or qualified evidence for DONE; REQUESTED/FAILED/UNKNOWN cannot prove effect. No external-write bypass or automatic resume; no duplicate action for same occurrence.; 정확 직접 확인 안내 제공 및 허용된 최소 제공 기록. 안내 생성/전달/확인과 외부 결과의 적격 확인은 독립; 보존 시작 시계나 자동 파기/claim 해제 없음."
}
```

</details>

## SCHEMA-Store_facts_MEASUREMENT

U15 STV03 exact pinned metric ID/revision/unit/type and independent opportunity/manifest/evaluation_basis, source/environment/qualification, instrument/build/window/scope verified by gateway. OBSERVED qualified numeric value only; missing/not applicable/conflict never numeric zero. Raw qualitative/user research separate approved artifact, no actual telemetry/alert activation.

**형식:** object · **제약:** 필수 키 `metric_ref`, `state`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `metric_ref`, `state`, `unit`, `value_decimal`, `duration_kind`, `rate_ref`, `allocation_ref`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `metric_ref` | 승인 계측 정의 revision | 필수 | string | 최소 길이 1; 패턴 `^SV-M-[0-9]{3}@[1-9][0-9]*$` | `"SV-M-055@1"` |
| `state` | 관측/결측/미해당/충돌 | 필수 | string | 허용 `OBSERVED`, `MISSING`, `NOT_APPLICABLE`, `CONFLICT` | `"OBSERVED"` |
| `unit` | 측정 단위 | 선택/조건부 | string | 최소 길이 1 | `"ms"` |
| `value_decimal` | 정확 수치 decimal string; no floating rounding | 선택/조건부 | string | 패턴 `^-?(?:0&#124;[1-9][0-9]*)(?:\.[0-9]+)?$` | `"5"` |
| `duration_kind` | 시간 의미 | 선택/조건부 | string | 허용 `INTERNAL`, `USER_BOUND`, `EXTERNAL_WAIT` | `"INTERNAL"` |
| `rate_ref` | 비용 단가 revision | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `allocation_ref` | 공유 비용 할당 근거 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "metric_ref": "SV-M-055@1",
  "state": "OBSERVED",
  "unit": "ms",
  "value_decimal": "5",
  "duration_kind": "INTERNAL"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "metric_ref": {
      "type": "string",
      "minLength": 1,
      "pattern": "^SV-M-[0-9]{3}@[1-9][0-9]*$"
    },
    "state": {
      "type": "string",
      "enum": [
        "OBSERVED",
        "MISSING",
        "NOT_APPLICABLE",
        "CONFLICT"
      ]
    },
    "unit": {
      "type": "string",
      "minLength": 1
    },
    "value_decimal": {
      "type": "string",
      "pattern": "^-?(?:0|[1-9][0-9]*)(?:\\.[0-9]+)?$"
    },
    "duration_kind": {
      "type": "string",
      "enum": [
        "INTERNAL",
        "USER_BOUND",
        "EXTERNAL_WAIT"
      ]
    },
    "rate_ref": {
      "type": "string",
      "minLength": 1
    },
    "allocation_ref": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "metric_ref",
    "state"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "state": {
            "const": "OBSERVED"
          }
        },
        "required": [
          "state"
        ]
      },
      "then": {
        "required": [
          "unit",
          "value_decimal"
        ]
      },
      "else": {
        "required": [
          "reason_code"
        ],
        "not": {
          "required": [
            "value_decimal"
          ]
        }
      }
    }
  ],
  "description": "U15 STV03 exact pinned metric ID/revision/unit/type and independent opportunity/manifest/evaluation_basis, source/environment/qualification, instrument/build/window/scope verified by gateway. OBSERVED qualified numeric value only; missing/not applicable/conflict never numeric zero. Raw qualitative/user research separate approved artifact, no actual telemetry/alert activation."
}
```

</details>

## SCHEMA-Store_facts_CLEANUP

U13; U13: Exact target scope and access generation/own_session or material reservation from immutable correlated proof; service-side actual disposal only. K-030 access block not disposal; PENDING retained on unknown/error. K-032 provider-side revoke request and K-033 actual effect recorded separately, official allowed path HOLD. No provider effect from local disposal or vice versa. Stale generation proof cannot close another cleanup; DISPOSED immutable for that exact instance.; U13 exact access_id is unique immutable generation anchor; validate generation against scope and immutable ACCESS proof. If retained identity insufficient, keep PENDING, never qualify another instance.

**형식:** object · **제약:** 필수 키 `verdict`, `target_kind`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `target_kind`, `evidence_id`, `reason_code`, `verification_ref`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `PENDING`, `DISPOSED`, `UNKNOWN`, `BLOCKED` | `"DISPOSED"` |
| `target_kind` | 정확 정리 대상 종류 | 필수 | string | 최소 길이 1 | `"SESSION"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000029"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `verification_ref` | 실제 파기를 독립 확인한 최소 검증 근거 locator; 비밀/원문 없음 | 선택/조건부 | string | 최소 길이 1 | `"mock:runtime-disposal-check:positive"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "target_kind": "SESSION",
  "verdict": "DISPOSED",
  "evidence_id": "00000000-0000-4000-8000-000000000029",
  "verification_ref": "mock:runtime-disposal-check:positive"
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
        "PENDING",
        "DISPOSED",
        "UNKNOWN",
        "BLOCKED"
      ]
    },
    "target_kind": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "verification_ref": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "verdict",
    "target_kind"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "const": "DISPOSED"
          }
        },
        "required": [
          "verdict"
        ]
      },
      "then": {
        "required": [
          "evidence_id",
          "verification_ref"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "UNKNOWN",
              "BLOCKED"
            ]
          }
        }
      },
      "then": {
        "required": [
          "reason_code"
        ]
      }
    }
  ],
  "description": "U13; U13: Exact target scope and access generation/own_session or material reservation from immutable correlated proof; service-side actual disposal only. K-030 access block not disposal; PENDING retained on unknown/error. K-032 provider-side revoke request and K-033 actual effect recorded separately, official allowed path HOLD. No provider effect from local disposal or vice versa. Stale generation proof cannot close another cleanup; DISPOSED immutable for that exact instance.; U13 exact access_id is unique immutable generation anchor; validate generation against scope and immutable ACCESS proof. If retained identity insufficient, keep PENDING, never qualify another instance."
}
```

</details>

## SCHEMA-Store_facts_RETENTION

U13; U13: H04 physical retention/minimization/purge policy HOLD; require approved exact data purpose, references/proof/claim and applicable legal/backup conditions, verified independent physical result. HELD/UNKNOWN reason; pseudonym alone not anonymization. No generic expiry/automatic purge from logical deletion. Active and unresolved evidence protection. U14: Protect exact active/required references, unresolved receipts/effects/claims and legal obligations; approved purpose-specific minimization/purge only with exact evidence. No blanket retention duration or automatic purge.; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

**형식:** object · **제약:** 필수 키 `verdict`, `policy_ref`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `policy_ref`, `evidence_id`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 사건 판정 | 필수 | string | 허용 `HELD`, `MINIMIZED`, `PURGED`, `UNKNOWN` | `"HELD"` |
| `policy_ref` | 보존 정책 | 필수 | string | 최소 길이 1 | `"H04-PENDING"` |
| `evidence_id` | 정확 증거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `reason_code` | 구조화 원인 분류 | 선택/조건부 | string | 최소 길이 1 | `"REFERENCED_PROOF"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "HELD",
  "policy_ref": "H04-PENDING",
  "reason_code": "REFERENCED_PROOF"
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
        "HELD",
        "MINIMIZED",
        "PURGED",
        "UNKNOWN"
      ]
    },
    "policy_ref": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "verdict",
    "policy_ref"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "verdict": {
            "enum": [
              "MINIMIZED",
              "PURGED"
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
        "properties": {
          "verdict": {
            "enum": [
              "HELD",
              "UNKNOWN"
            ]
          }
        }
      },
      "then": {
        "required": [
          "reason_code"
        ]
      }
    }
  ],
  "description": "U13; U13: H04 physical retention/minimization/purge policy HOLD; require approved exact data purpose, references/proof/claim and applicable legal/backup conditions, verified independent physical result. HELD/UNKNOWN reason; pseudonym alone not anonymization. No generic expiry/automatic purge from logical deletion. Active and unresolved evidence protection. U14: Protect exact active/required references, unresolved receipts/effects/claims and legal obligations; approved purpose-specific minimization/purge only with exact evidence. No blanket retention duration or automatic purge.; LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도."
}
```

</details>
