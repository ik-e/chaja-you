# DB JSONB 상세 사전 05 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_preparation

U09 exact applied keys and origin keys match; only needed source locators/qualified evidence, not raw values. Information-dependent goal requires current qualified LATEST basis before readiness/admission; no-info no fabricated source/token. Gateway validates exact goal and scope.

**형식:** object · **제약:** 필수 키 `rule_ref`, `apply_values`, `issues`, `ready`, `eligible`, `shared_impact`, `effect_plan`, `consents`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `rule_ref` | 고정 규칙/evidence revision | 필수 | string | 최소 길이 1 | `"mock-rule-v1"` |
| `apply_values` | 업무 실제 적용 입력 | 필수 | [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | 참조 [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | `{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}}` |
| `issues` | 현재 검증 문제 | 필수 | array | 최소 원소 0; 원소: [Store_issue](DB-JSON-06-RB03.md#schema-store_issue) 참조 [Store_issue](DB-JSON-06-RB03.md#schema-store_issue) | `[]` |
| `ready` | 정보 준비 완료 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `true` |
| `eligible` | 실제 실행 허용/검증 별도; actual false while HOLD | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `shared_impact` | 정확 형식의 영향 자원 참조 | 필수 | array | 최소 원소 0; 원소: [Store_impact_locator](DB-JSON-07-RB03.md#schema-store_impact_locator) 참조 [Store_impact_locator](DB-JSON-07-RB03.md#schema-store_impact_locator) | `[]` |
| `prep_token` | 현재 준비 식별 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000016"` |
| `effect_plan` | 효과 ID별 고정 계획; READ empty | 필수 | object | 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_effect_plan](DB-JSON-07-RB03.md#schema-store_effect_plan) 참조 [Store_effect_plan](DB-JSON-07-RB03.md#schema-store_effect_plan) | `{}` |
| `consents` | 특정 약관/공개/공유 영향의 별도 증거 | 필수 | array | 최소 원소 0; 원소: [Store_consent](DB-JSON-07-RB03.md#schema-store_consent) 참조 [Store_consent](DB-JSON-07-RB03.md#schema-store_consent) | `[]` |
| `i2_basis` | 고정 준비 입력 | 선택/조건부 | [Store_i2_basis](DB-JSON-07-RB03.md#schema-store_i2_basis) | 참조 [Store_i2_basis](DB-JSON-07-RB03.md#schema-store_i2_basis) | `{"lesson_id":"00000000-0000-4000-8000-000000000002","lesson_revision":1,"prep_generation":1,"profile_ref":{"platform_id":"PL01","object_kind":"service_listing","version":"mock-v1","digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","environment":"MOCK"},"input_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}` |
| `answers` | 현재 목표의 명시 업무 전용 보완값; LATEST를 변경하지 않음 | 선택/조건부 | [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | 참조 [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | `{}` |
| `provenance` | 적용값별 실제 출처 위치·필요 변환 규칙·근거 | 선택/조건부 | [PreparationOrigins](DB-JSON-07-RB03.md#schema-preparationorigins) | 참조 [PreparationOrigins](DB-JSON-07-RB03.md#schema-preparationorigins) | `{"lesson.title":[{"source":"COMMON","source_path":"/common/lesson.title"}]}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "rule_ref": "mock-rule-v1",
  "apply_values": {
    "lesson.title": {
      "presence": "VALUE",
      "value": "보컬 레슨"
    }
  },
  "issues": [],
  "ready": true,
  "eligible": false,
  "shared_impact": [],
  "prep_token": "00000000-0000-4000-8000-000000000016",
  "effect_plan": {},
  "consents": [],
  "i2_basis": {
    "lesson_id": "00000000-0000-4000-8000-000000000002",
    "lesson_revision": 1,
    "prep_generation": 1,
    "profile_ref": {
      "platform_id": "PL01",
      "object_kind": "service_listing",
      "version": "mock-v1",
      "digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
      "environment": "MOCK"
    },
    "input_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
  },
  "provenance": {
    "lesson.title": [
      {
        "source": "COMMON",
        "source_path": "/common/lesson.title"
      }
    ]
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "rule_ref": {
      "type": "string",
      "minLength": 1
    },
    "apply_values": {
      "$ref": "#/$defs/InputFields"
    },
    "issues": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_issue"
      },
      "minItems": 0
    },
    "ready": {
      "type": "boolean"
    },
    "eligible": {
      "type": "boolean"
    },
    "shared_impact": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_impact_locator"
      },
      "minItems": 0
    },
    "prep_token": {
      "$ref": "#/$defs/UUID"
    },
    "effect_plan": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/UUID"
      },
      "additionalProperties": {
        "$ref": "#/$defs/Store_effect_plan"
      }
    },
    "consents": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_consent"
      },
      "minItems": 0
    },
    "i2_basis": {
      "$ref": "#/$defs/Store_i2_basis"
    },
    "answers": {
      "$ref": "#/$defs/InputFields"
    },
    "provenance": {
      "$ref": "#/$defs/PreparationOrigins"
    }
  },
  "required": [
    "rule_ref",
    "apply_values",
    "issues",
    "ready",
    "eligible",
    "shared_impact",
    "effect_plan",
    "consents"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "apply_values": {
            "type": "object",
            "minProperties": 1
          }
        }
      },
      "then": {
        "required": [
          "provenance",
          "prep_token"
        ],
        "properties": {
          "provenance": {
            "minProperties": 1
          }
        }
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "provenance"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "required": [
          "i2_basis"
        ]
      },
      "then": {
        "required": [
          "prep_token"
        ]
      }
    },
    {
      "if": {
        "required": [
          "answers"
        ],
        "properties": {
          "answers": {
            "type": "object",
            "minProperties": 1
          }
        }
      },
      "then": {
        "required": [
          "prep_token"
        ]
      }
    },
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
  ],
  "description": "U09 exact applied keys and origin keys match; only needed source locators/qualified evidence, not raw values. Information-dependent goal requires current qualified LATEST basis before readiness/admission; no-info no fabricated source/token. Gateway validates exact goal and scope."
}
```

</details>
