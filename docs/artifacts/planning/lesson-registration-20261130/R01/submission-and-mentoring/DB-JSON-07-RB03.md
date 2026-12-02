# DB JSONB 상세 사전 07 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-PreparationIssue

Exact current issue. blocking=true names information readiness, route eligibility, or both. Code and rule scope determine meaning, field/path if applicable and qualified evidence/alternatives; unknown not inferred denial or absence.

**형식:** object · **제약:** 필수 키 `code`, `blocking`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `code`, `field_path`, `field_key`, `blocking`, `evidence_id`, `alternatives`, `gate`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `code` | 원본 별도 설명 없음 — code / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |
| `field_path` | 원본 별도 설명 없음 — field_path / 아래 활성 구조 참조 | 선택/조건부 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |
| `field_key` | 정확 필드 카탈로그 키 (키 의미 요약) | 선택/조건부 | string | 허용 `instructor.display_name`, `instructor.summary`, `instructor.introduction`, `instructor.credentials`, `instructor.location`, `instructor.contacts`, `instructor.service_description`, `lesson.title`, `lesson.summary`, `lesson.description`, `lesson.audience`, `lesson.procedure`, `lesson.client_preparation`, `lesson.content_items`, `lesson.preparations`, `lesson.curriculum`, `lesson.price`, `lesson.delivery`, `lesson.locations`, `lesson.contacts`, `lesson.materials`, `platform.category`, `platform.packages`, `platform.package_options`, `platform.keywords`, `platform.qa`, `platform.pre_work_questions`, `platform.time_ranges`, `platform.operation_mode`, `platform.approval_message`, `platform.notice`, `platform.tutor_channel`, `platform.contact_hours`, `platform.staff_count`, `platform.service_kind`, `platform.question_choices`, `platform.profile_title`, `platform.price_history_visible`, `platform.verified_age_visible`, `platform.field_kind`, `platform.notification`, `platform.search_visible`, `platform.trackback`, `platform.publication`, `platform.curriculum_packages`, `platform.portfolio_items` | `"instructor.display_name"` |
| `blocking` | 원본 별도 설명 없음 — blocking / 아래 활성 구조 참조 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `true` |
| `evidence_id` | 해당 판단의 독립 증거 ID (키 의미 요약) | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `alternatives` | 원본 별도 설명 없음 — alternatives / 아래 활성 구조 참조 | 선택/조건부 | array | 최소 원소 1; 원소: [IssueAlternative](DB-JSON-07-RB03.md#schema-issuealternative) 참조 [IssueAlternative](DB-JSON-07-RB03.md#schema-issuealternative) | `[{"alternative_ref":"x","label":"x","rule_ref":"x"}]` |
| `gate` | 원본 별도 설명 없음 — gate / 아래 활성 구조 참조 | 선택/조건부 | string | 허용 `INFORMATION`, `ELIGIBILITY`, `BOTH` | `"INFORMATION"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "code": "x",
  "blocking": true,
  "gate": "INFORMATION"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "field_key": {
      "type": "string",
      "enum": [
        "instructor.display_name",
        "instructor.summary",
        "instructor.introduction",
        "instructor.credentials",
        "instructor.location",
        "instructor.contacts",
        "instructor.service_description",
        "lesson.title",
        "lesson.summary",
        "lesson.description",
        "lesson.audience",
        "lesson.procedure",
        "lesson.client_preparation",
        "lesson.content_items",
        "lesson.preparations",
        "lesson.curriculum",
        "lesson.price",
        "lesson.delivery",
        "lesson.locations",
        "lesson.contacts",
        "lesson.materials",
        "platform.category",
        "platform.packages",
        "platform.package_options",
        "platform.keywords",
        "platform.qa",
        "platform.pre_work_questions",
        "platform.time_ranges",
        "platform.operation_mode",
        "platform.approval_message",
        "platform.notice",
        "platform.tutor_channel",
        "platform.contact_hours",
        "platform.staff_count",
        "platform.service_kind",
        "platform.question_choices",
        "platform.profile_title",
        "platform.price_history_visible",
        "platform.verified_age_visible",
        "platform.field_kind",
        "platform.notification",
        "platform.search_visible",
        "platform.trackback",
        "platform.publication",
        "platform.curriculum_packages",
        "platform.portfolio_items"
      ]
    },
    "blocking": {
      "type": "boolean"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "alternatives": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/IssueAlternative"
      },
      "minItems": 1
    },
    "gate": {
      "enum": [
        "INFORMATION",
        "ELIGIBILITY",
        "BOTH"
      ]
    }
  },
  "required": [
    "code",
    "blocking"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "blocking": {
            "const": true
          }
        }
      },
      "then": {
        "required": [
          "gate"
        ]
      },
      "else": {
        "not": {
          "anyOf": [
            {
              "required": [
                "gate"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "Exact current issue. blocking=true names information readiness, route eligibility, or both. Code and rule scope determine meaning, field/path if applicable and qualified evidence/alternatives; unknown not inferred denial or absence."
}
```

</details>

## SCHEMA-IssueAlternative

Current exact offered alternative, qualified rule and exact goal/issue/prep token binding. Nonempty answer_patch is a selectable value alternative. Without patch it is guidance only; use explicit intent change if appropriate. User selects alternative_ref, server resolves current patch; no client-provided replacement patch for alternative.

**형식:** object · **제약:** 필수 키 `alternative_ref`, `label`, `rule_ref`; 정의 외 키 금지; 키 `alternative_ref`, `label`, `answer_patch`, `rule_ref`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `alternative_ref` | 원본 별도 설명 없음 — alternative_ref / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |
| `label` | 원본 별도 설명 없음 — label / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |
| `answer_patch` | 원본 별도 설명 없음 — answer_patch / 아래 활성 구조 참조 | 선택/조건부 | [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | 참조 [InputFields](DB-JSON-06-RB03.md#schema-inputfields); 최소 키 1 | 직접 예시 없음(활성 분기/참조 예시로 확인) |
| `rule_ref` | 원본 별도 설명 없음 — rule_ref / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "alternative_ref": "x",
  "label": "x",
  "rule_ref": "x"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "alternative_ref": {
      "type": "string",
      "minLength": 1
    },
    "label": {
      "type": "string",
      "minLength": 1
    },
    "answer_patch": {
      "$ref": "#/$defs/InputFields",
      "minProperties": 1
    },
    "rule_ref": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "alternative_ref",
    "label",
    "rule_ref"
  ],
  "additionalProperties": false,
  "description": "Current exact offered alternative, qualified rule and exact goal/issue/prep token binding. Nonempty answer_patch is a selectable value alternative. Without patch it is guidance only; use explicit intent change if appropriate. User selects alternative_ref, server resolves current patch; no client-provided replacement patch for alternative."
}
```

</details>

## SCHEMA-Store_impact_locator

exact typed impact resource, including binding scope and goal/effect parents; U13 BINDING ref=token+lesson/target/path, ACCESS ref+generation, DRAFT ref=edit_id+lesson/generation, LATEST ref=lesson_id+revision, APPLIED ref=lesson_id, COMMAND ref=command_id. Exact scope and normalization by gateway.

**형식:** [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator) · **제약:** 참조 [ImpactLocator](DB-JSON-07-RB03.md#schema-impactlocator)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "WORK",
  "ref": "00000000-0000-4000-8000-000000000006"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/ImpactLocator"
}
```

</details>

## SCHEMA-ImpactLocator

U13; U13: Exact resource identity; GOAL ref=goal_id plus work_id, EFFECT ref=effect_id plus work/goal, BINDING ref=binding_token plus lesson/target/path, ACCESS ref=access_id plus generation, DRAFT ref=edit_id plus lesson/generation, LATEST ref=lesson_id plus revision, APPLIED ref=lesson_id (whole copy) or exact BINDING scope for partial retirement, COMMAND ref=command_id. No invented identity, foreign disclosure, or duplicate normalized resource; gateway validates each kind's exact fields and cross-row scope. Affected reference does not imply physical purge.; U13 qualified identity and canonical path must remain the same as the selected resource; typed shape alone does not verify ownership or actual dependency.

**형식:** object · **제약:** 필수 키 `kind`, `ref`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 종류 구분자 (키 의미 요약) | 필수 | string | 허용 `ACCOUNT`, `LESSON`, `DRAFT`, `WORK`, `GOAL`, `EXTERNAL_ACCOUNT`, `TARGET`, `BINDING`, `ACCESS`, `MATERIAL`, `EFFECT`, `LATEST`, `APPLIED`, `COMMAND` | `"ACCOUNT"` |
| `ref` | 원본 별도 설명 없음 — ref / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `work_id` | 원본 별도 설명 없음 — work_id / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `goal_id` | 원본 별도 설명 없음 — goal_id / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `lesson_id` | 원본 별도 설명 없음 — lesson_id / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `target_id` | 원본 별도 설명 없음 — target_id / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `generation` | 원본 별도 설명 없음 — generation / 아래 활성 구조 참조 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `revision` | 원본 별도 설명 없음 — revision / 아래 활성 구조 참조 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `scope_path` | 원본 별도 설명 없음 — scope_path / 아래 활성 구조 참조 | 선택/조건부 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "ACCOUNT",
  "ref": "00000000-0000-4000-8000-000000000001"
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
        "ACCOUNT",
        "LESSON",
        "DRAFT",
        "WORK",
        "GOAL",
        "EXTERNAL_ACCOUNT",
        "TARGET",
        "BINDING",
        "ACCESS",
        "MATERIAL",
        "EFFECT",
        "LATEST",
        "APPLIED",
        "COMMAND"
      ]
    },
    "ref": {
      "$ref": "#/$defs/UUID"
    },
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "lesson_id": {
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
    "revision": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "scope_path": {
      "$ref": "#/$defs/Pointer"
    }
  },
  "required": [
    "kind",
    "ref"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "kind": {
            "enum": [
              "GOAL",
              "EFFECT"
            ]
          }
        }
      },
      "then": {
        "required": [
          "work_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "EFFECT"
          }
        }
      },
      "then": {
        "required": [
          "goal_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "BINDING"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id",
          "target_id"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "ACCESS"
          }
        }
      },
      "then": {
        "required": [
          "generation"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "DRAFT"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id",
          "generation"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "LATEST"
          }
        }
      },
      "then": {
        "required": [
          "revision"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "kind": {
            "const": "BINDING"
          }
        }
      },
      "then": {
        "required": [
          "lesson_id",
          "target_id",
          "scope_path"
        ]
      }
    }
  ],
  "description": "U13; U13: Exact resource identity; GOAL ref=goal_id plus work_id, EFFECT ref=effect_id plus work/goal, BINDING ref=binding_token plus lesson/target/path, ACCESS ref=access_id plus generation, DRAFT ref=edit_id plus lesson/generation, LATEST ref=lesson_id plus revision, APPLIED ref=lesson_id (whole copy) or exact BINDING scope for partial retirement, COMMAND ref=command_id. No invented identity, foreign disclosure, or duplicate normalized resource; gateway validates each kind's exact fields and cross-row scope. Affected reference does not imply physical purge.; U13 qualified identity and canonical path must remain the same as the selected resource; typed shape alone does not verify ownership or actual dependency."
}
```

</details>

## SCHEMA-Store_effect_plan

승인·수락 시 고정하는 효과 단위 계획

**형식:** object · **제약:** 필수 키 `kind`, `scope`, `claims`, `logical_effect_key`, `required`, `performer`; 정의 외 키 금지; 키 `kind`, `scope`, `claims`, `binding_token`, `prior_effect_id`, `logical_effect_key`, `required`, `performer`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 외부 효과 V11 | 필수 | string | 허용 `CREATE`, `ADD_RELATION`, `SAVE`, `SUBMIT`, `WITHDRAW`, `PUBLISH`, `BUMP`, `DELETE`, `ACTIVATE`, `SET_PRIMARY`, `UPLOAD` | `"CREATE"` |
| `scope` | 고정 정확 효과 대상 | 필수 | [Store_target_spec](DB-JSON-04-RB03.md#schema-store_target_spec) | 참조 [Store_target_spec](DB-JSON-04-RB03.md#schema-store_target_spec) | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"}` |
| `claims` | 고정 전역 경합 범위 | 필수 | array | 최소 원소 0; 원소: [Store_claim](DB-JSON-07-RB03.md#schema-store_claim) 참조 [Store_claim](DB-JSON-07-RB03.md#schema-store_claim) | `[]` |
| `binding_token` | 승인 대상의 관리 연결 guard | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `prior_effect_id` | 선행 효과 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `logical_effect_key` | canonical effect key independent of request_key | 필수 | string | 최소 길이 1 | `"MOCK&#124;account-a&#124;target-a&#124;SUBMIT&#124;scope-a"` |
| `required` | 목표 완료의 필수 효과 | 필수 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `true` |
| `performer` | 동일 효과에 대한 배타적 수행 주체 | 필수 | string | 허용 `SYSTEM`, `DIRECT` | `"SYSTEM"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "CREATE",
  "scope": {
    "kind": "EXISTING",
    "target_id": "00000000-0000-4000-8000-000000000005",
    "path": "/listing"
  },
  "claims": [],
  "logical_effect_key": "MOCK|account-a|target-a|SUBMIT|scope-a",
  "required": true,
  "performer": "SYSTEM"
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
        "CREATE",
        "ADD_RELATION",
        "SAVE",
        "SUBMIT",
        "WITHDRAW",
        "PUBLISH",
        "BUMP",
        "DELETE",
        "ACTIVATE",
        "SET_PRIMARY",
        "UPLOAD"
      ]
    },
    "scope": {
      "$ref": "#/$defs/Store_target_spec"
    },
    "claims": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Store_claim"
      },
      "minItems": 0
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    },
    "prior_effect_id": {
      "$ref": "#/$defs/UUID"
    },
    "logical_effect_key": {
      "type": "string",
      "minLength": 1
    },
    "required": {
      "type": "boolean"
    },
    "performer": {
      "type": "string",
      "enum": [
        "SYSTEM",
        "DIRECT"
      ]
    }
  },
  "required": [
    "kind",
    "scope",
    "claims",
    "logical_effect_key",
    "required",
    "performer"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_claim

외부 효과의 정확 경합 범위

**형식:** object · **제약:** 필수 키 `kind`, `account`, `rule_ref`; 정의 외 키 금지; 키 `kind`, `account`, `segments`, `quota_bucket`, `units`, `rule_ref`, `alias_evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 효과 경합 종류 | 필수 | string | 허용 `TARGET_SCOPE`, `NEW_SLOT`, `QUOTA` | `"TARGET_SCOPE"` |
| `account` | 정규 계정 | 필수 | [Store_canonical_account](DB-JSON-07-RB03.md#schema-store_canonical_account) | 참조 [Store_canonical_account](DB-JSON-07-RB03.md#schema-store_canonical_account) | `{"environment":"MOCK","platform_id":"PL01","namespace":"mock-account-v1","native_key":"synthetic-account-1"}` |
| `segments` | exact scope segments (not string prefix) | 선택/조건부 | array | 최소 원소 0; 원소: string 최소 길이 1 | `["listing","synthetic-product-1"]` |
| `quota_bucket` | 검증 한도/기간 범위 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `units` | 예약 단위 수 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `rule_ref` | 정확 경합 의미/한도 규칙 | 필수 | string | 최소 길이 1 | `"mock-rule-v1"` |
| `alias_evidence_id` | 신규→정확 실제 target 매핑 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "TARGET_SCOPE",
  "account": {
    "environment": "MOCK",
    "platform_id": "PL01",
    "namespace": "mock-account-v1",
    "native_key": "synthetic-account-1"
  },
  "segments": [
    "listing",
    "synthetic-product-1"
  ],
  "rule_ref": "mock-rule-v1"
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
        "TARGET_SCOPE",
        "NEW_SLOT",
        "QUOTA"
      ]
    },
    "account": {
      "$ref": "#/$defs/Store_canonical_account"
    },
    "segments": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1
      },
      "minItems": 0
    },
    "quota_bucket": {
      "type": "string",
      "minLength": 1
    },
    "units": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "rule_ref": {
      "type": "string",
      "minLength": 1
    },
    "alias_evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "kind",
    "account",
    "rule_ref"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_canonical_account

검증 정규 외부 계정 전역 식별; owner는 키에 포함하지 않음

**형식:** object · **제약:** 필수 키 `environment`, `platform_id`, `namespace`, `native_key`; 정의 외 키 금지; 키 `environment`, `platform_id`, `namespace`, `native_key`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `environment` | 환경 | 필수 | string | 허용 `MOCK`, `ACTUAL` | `"MOCK"` |
| `platform_id` | 플랫폼 | 필수 | string | 허용 `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` |
| `namespace` | 정규 ID namespace | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `native_key` | 검증 native account key | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "environment": "MOCK",
  "platform_id": "PL01",
  "namespace": "mock-choice-1",
  "native_key": "mock-choice-1"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "environment": {
      "type": "string",
      "enum": [
        "MOCK",
        "ACTUAL"
      ]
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
    "namespace": {
      "type": "string",
      "minLength": 1
    },
    "native_key": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "environment",
    "platform_id",
    "namespace",
    "native_key"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_consent

별도 명시 동의 근거

**형식:** object · **제약:** 필수 키 `kind`, `scope_digest`, `policy_ref`, `evidence_id`; 정의 외 키 금지; 키 `kind`, `scope_digest`, `policy_ref`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 동의 대상 유형 | 필수 | string | 허용 `PLATFORM_TERMS`, `PUBLICATION`, `SHARED_EFFECT`, `OTHER_VERIFIED` | `"PLATFORM_TERMS"` |
| `scope_digest` | 정확 대상/효과/공유 영향 승인 근거 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |
| `policy_ref` | 실제 약관/공개/공유 영향 정책 버전 | 필수 | string | 최소 길이 1 | `"mock-code"` |
| `evidence_id` | 승인/동의 사건 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "PLATFORM_TERMS",
  "scope_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "policy_ref": "mock-code",
  "evidence_id": "00000000-0000-4000-8000-000000000011"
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
        "OTHER_VERIFIED"
      ]
    },
    "scope_digest": {
      "$ref": "#/$defs/Digest"
    },
    "policy_ref": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "kind",
    "scope_digest",
    "policy_ref",
    "evidence_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Digest

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 패턴 `^[0-9a-f]{64}$`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "pattern": "^[0-9a-f]{64}$"
}
```

</details>

## SCHEMA-Store_i2_basis

정보 의존 목표의 명시 최신본 준비 기준; U09 정확 준비 출처와 관련 입력 근거, 무관 최신본 번호 변경만으로 승인 무효화하지 않음

**형식:** [LatestBasis](DB-JSON-07-RB03.md#schema-latestbasis) · **제약:** 참조 [LatestBasis](DB-JSON-07-RB03.md#schema-latestbasis)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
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
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/LatestBasis"
}
```

</details>

## SCHEMA-LatestBasis

Exact prepared confirmed LATEST source locator and verified profile/rule identity. input_digest binds relevant typed inputs, effective scope and required proof basis, not incidental whole-copy revision alone; prep_generation changes on material basis change. Preserve original source identity until actual recompute. Current source equivalence and actual fence rechecked at admission, not claimed by digest alone.

**형식:** object · **제약:** 필수 키 `lesson_id`, `lesson_revision`, `prep_generation`, `profile_ref`, `input_digest`; 정의 외 키 금지; 키 `lesson_id`, `lesson_revision`, `prep_generation`, `profile_ref`, `input_digest`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `lesson_id` | 원본 별도 설명 없음 — lesson_id / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `lesson_revision` | 원본 별도 설명 없음 — lesson_revision / 아래 활성 구조 참조 | 필수 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `prep_generation` | 원본 별도 설명 없음 — prep_generation / 아래 활성 구조 참조 | 필수 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `profile_ref` | 원본 별도 설명 없음 — profile_ref / 아래 활성 구조 참조 | 필수 | [ProfileIdentity](DB-JSON-07-RB03.md#schema-profileidentity) | 참조 [ProfileIdentity](DB-JSON-07-RB03.md#schema-profileidentity) | `{"platform_id":"PL01","object_kind":"x","version":"x","digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","environment":"MOCK"}` |
| `input_digest` | 원본 별도 설명 없음 — input_digest / 아래 활성 구조 참조 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "lesson_id": "00000000-0000-4000-8000-000000000001",
  "lesson_revision": 1,
  "prep_generation": 1,
  "profile_ref": {
    "platform_id": "PL01",
    "object_kind": "x",
    "version": "x",
    "digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "environment": "MOCK"
  },
  "input_digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "lesson_revision": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "prep_generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "profile_ref": {
      "$ref": "#/$defs/ProfileIdentity"
    },
    "input_digest": {
      "$ref": "#/$defs/Digest"
    }
  },
  "required": [
    "lesson_id",
    "lesson_revision",
    "prep_generation",
    "profile_ref",
    "input_digest"
  ],
  "additionalProperties": false,
  "description": "Exact prepared confirmed LATEST source locator and verified profile/rule identity. input_digest binds relevant typed inputs, effective scope and required proof basis, not incidental whole-copy revision alone; prep_generation changes on material basis change. Preserve original source identity until actual recompute. Current source equivalence and actual fence rechecked at admission, not claimed by digest alone."
}
```

</details>

## SCHEMA-ProfileIdentity

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 필수 키 `platform_id`, `object_kind`, `version`, `digest`, `environment`; 정의 외 키 금지; 키 `platform_id`, `object_kind`, `version`, `digest`, `environment`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `platform_id` | 원본 별도 설명 없음 — platform_id / 아래 활성 구조 참조 | 필수 | [Platform](DB-JSON-01-RB03.md#schema-platform) | 참조 [Platform](DB-JSON-01-RB03.md#schema-platform) | `"PL01"` |
| `object_kind` | 원본 별도 설명 없음 — object_kind / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |
| `version` | 원본 별도 설명 없음 — version / 아래 활성 구조 참조 | 필수 | string | 최소 길이 1 | `"x"` |
| `digest` | 원본 별도 설명 없음 — digest / 아래 활성 구조 참조 | 필수 | [Digest](DB-JSON-07-RB03.md#schema-digest) | 참조 [Digest](DB-JSON-07-RB03.md#schema-digest) | `"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"` |
| `environment` | MOCK / ACTUAL 등 실행 환경 구분 (키 의미 요약) | 필수 | [Environment](DB-JSON-07-RB03.md#schema-environment) | 참조 [Environment](DB-JSON-07-RB03.md#schema-environment) | `"MOCK"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "platform_id": "PL01",
  "object_kind": "x",
  "version": "x",
  "digest": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "environment": "MOCK"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "$ref": "#/$defs/Platform"
    },
    "object_kind": {
      "type": "string",
      "minLength": 1
    },
    "version": {
      "type": "string",
      "minLength": 1
    },
    "digest": {
      "$ref": "#/$defs/Digest"
    },
    "environment": {
      "$ref": "#/$defs/Environment"
    }
  },
  "required": [
    "platform_id",
    "object_kind",
    "version",
    "digest",
    "environment"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Environment

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `MOCK`, `ACTUAL`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"MOCK"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "enum": [
    "MOCK",
    "ACTUAL"
  ]
}
```

</details>

## SCHEMA-PreparationOrigins

Exact applied semantic field key -> actual contributing source locators; keys must equal resolved apply_values keys (not missing fields), exact scope and contributor order checked by gateway. Current preparation canonical; freeze only relevant source/evidence with accepted inputs. No raw source archive.

**형식:** object · **제약:** 동적 key: string 허용 `instructor.display_name`, `instructor.summary`, `instructor.introduction`, `instructor.credentials`, `instructor.location`, `instructor.contacts`, `instructor.service_description`, `lesson.title`, `lesson.summary`, `lesson.description`, `lesson.audience`, `lesson.procedure`, `lesson.client_preparation`, `lesson.content_items`, `lesson.preparations`, `lesson.curriculum`, `lesson.price`, `lesson.delivery`, `lesson.locations`, `lesson.contacts`, `lesson.materials`, `platform.category`, `platform.packages`, `platform.package_options`, `platform.keywords`, `platform.qa`, `platform.pre_work_questions`, `platform.time_ranges`, `platform.operation_mode`, `platform.approval_message`, `platform.notice`, `platform.tutor_channel`, `platform.contact_hours`, `platform.staff_count`, `platform.service_kind`, `platform.question_choices`, `platform.profile_title`, `platform.price_history_visible`, `platform.verified_age_visible`, `platform.field_kind`, `platform.notification`, `platform.search_visible`, `platform.trackback`, `platform.publication`, `platform.curriculum_packages`, `platform.portfolio_items`; 동적 value: array 최소 원소 1; 원소 중복 금지; 원소: [PreparationOrigin](DB-JSON-07-RB03.md#schema-preparationorigin) 참조 [PreparationOrigin](DB-JSON-07-RB03.md#schema-preparationorigin)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | string | 허용 `instructor.display_name`, `instructor.summary`, `instructor.introduction`, `instructor.credentials`, `instructor.location`, `instructor.contacts`, `instructor.service_description`, `lesson.title`, `lesson.summary`, `lesson.description`, `lesson.audience`, `lesson.procedure`, `lesson.client_preparation`, `lesson.content_items`, `lesson.preparations`, `lesson.curriculum`, `lesson.price`, `lesson.delivery`, `lesson.locations`, `lesson.contacts`, `lesson.materials`, `platform.category`, `platform.packages`, `platform.package_options`, `platform.keywords`, `platform.qa`, `platform.pre_work_questions`, `platform.time_ranges`, `platform.operation_mode`, `platform.approval_message`, `platform.notice`, `platform.tutor_channel`, `platform.contact_hours`, `platform.staff_count`, `platform.service_kind`, `platform.question_choices`, `platform.profile_title`, `platform.price_history_visible`, `platform.verified_age_visible`, `platform.field_kind`, `platform.notification`, `platform.search_visible`, `platform.trackback`, `platform.publication`, `platform.curriculum_packages`, `platform.portfolio_items` | `"instructor.display_name"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | array | 최소 원소 1; 원소 중복 금지; 원소: [PreparationOrigin](DB-JSON-07-RB03.md#schema-preparationorigin) 참조 [PreparationOrigin](DB-JSON-07-RB03.md#schema-preparationorigin) | `[{"source":"COMMON","source_path":"/lesson/title"}]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "propertyNames": {
    "type": "string",
    "enum": [
      "instructor.display_name",
      "instructor.summary",
      "instructor.introduction",
      "instructor.credentials",
      "instructor.location",
      "instructor.contacts",
      "instructor.service_description",
      "lesson.title",
      "lesson.summary",
      "lesson.description",
      "lesson.audience",
      "lesson.procedure",
      "lesson.client_preparation",
      "lesson.content_items",
      "lesson.preparations",
      "lesson.curriculum",
      "lesson.price",
      "lesson.delivery",
      "lesson.locations",
      "lesson.contacts",
      "lesson.materials",
      "platform.category",
      "platform.packages",
      "platform.package_options",
      "platform.keywords",
      "platform.qa",
      "platform.pre_work_questions",
      "platform.time_ranges",
      "platform.operation_mode",
      "platform.approval_message",
      "platform.notice",
      "platform.tutor_channel",
      "platform.contact_hours",
      "platform.staff_count",
      "platform.service_kind",
      "platform.question_choices",
      "platform.profile_title",
      "platform.price_history_visible",
      "platform.verified_age_visible",
      "platform.field_kind",
      "platform.notification",
      "platform.search_visible",
      "platform.trackback",
      "platform.publication",
      "platform.curriculum_packages",
      "platform.portfolio_items"
    ]
  },
  "additionalProperties": {
    "type": "array",
    "items": {
      "$ref": "#/$defs/PreparationOrigin"
    },
    "minItems": 1,
    "uniqueItems": true
  },
  "description": "Exact applied semantic field key -> actual contributing source locators; keys must equal resolved apply_values keys (not missing fields), exact scope and contributor order checked by gateway. Current preparation canonical; freeze only relevant source/evidence with accepted inputs. No raw source archive."
}
```

</details>

## SCHEMA-PreparationOrigin

Relative locator in exact source copy/selected scope or explicit work answer; i2_basis and goal identify context. Ordered contributors for guarded price PATCH; include only necessary qualified proof and transform rule. No duplicated input value, raw text, secret or previous body.

**형식:** object · **제약:** 필수 키 `source`, `source_path`; 정의 외 키 금지; 키 `source`, `source_path`, `transform_rule_ref`, `evidence_ids`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `source` | 원본 별도 설명 없음 — source / 아래 활성 구조 참조 | 필수 | string | 허용 `COMMON`, `PLATFORM`, `TARGET`, `WORK` | `"COMMON"` |
| `source_path` | 원본 별도 설명 없음 — source_path / 아래 활성 구조 참조 | 필수 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |
| `transform_rule_ref` | 원본 별도 설명 없음 — transform_rule_ref / 아래 활성 구조 참조 | 선택/조건부 | string | 최소 길이 1 | `"x"` |
| `evidence_ids` | 원본 별도 설명 없음 — evidence_ids / 아래 활성 구조 참조 | 선택/조건부 | array | 최소 원소 1; 원소 중복 금지; 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `["00000000-0000-4000-8000-000000000001"]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "source": "COMMON",
  "source_path": "/lesson/title"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "source": {
      "enum": [
        "COMMON",
        "PLATFORM",
        "TARGET",
        "WORK"
      ]
    },
    "source_path": {
      "$ref": "#/$defs/Pointer"
    },
    "transform_rule_ref": {
      "type": "string",
      "minLength": 1
    },
    "evidence_ids": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      },
      "minItems": 1,
      "uniqueItems": true
    }
  },
  "required": [
    "source",
    "source_path"
  ],
  "additionalProperties": false,
  "description": "Relative locator in exact source copy/selected scope or explicit work answer; i2_basis and goal identify context. Ordered contributors for guarded price PATCH; include only necessary qualified proof and transform rule. No duplicated input value, raw text, secret or previous body."
}
```

</details>

## SCHEMA-Store_accepted_inputs

키 집합 자체가 수락 목표 집합 정본; 별도 accepted_set 저장 금지

**형식:** object · **제약:** 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_accepted_input](DB-JSON-07-RB03.md#schema-store_accepted_input) 참조 [Store_accepted_input](DB-JSON-07-RB03.md#schema-store_accepted_input)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | [Store_accepted_input](DB-JSON-07-RB03.md#schema-store_accepted_input) | 참조 [Store_accepted_input](DB-JSON-07-RB03.md#schema-store_accepted_input) | `{"rule_ref":"mock-rule-v1","apply_values":{},"shared_impact":[],"effect_plan":{},"consents":[],"admission":{"evidence_id":"00000000-0000-4000-8000-000000000021"}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "00000000-0000-4000-8000-000000000007": {
    "rule_ref": "mock-rule-v1",
    "apply_values": {},
    "shared_impact": [],
    "effect_plan": {},
    "consents": [],
    "admission": {
      "evidence_id": "00000000-0000-4000-8000-000000000021"
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "propertyNames": {
    "$ref": "#/$defs/UUID"
  },
  "additionalProperties": {
    "$ref": "#/$defs/Store_accepted_input"
  }
}
```

</details>

## SCHEMA-Store_accepted_input

U09 exact applied keys and origin keys match; only needed source locators/qualified evidence, not raw values. Information-dependent goal requires current qualified LATEST basis before readiness/admission; no-info no fabricated source/token. Gateway validates exact goal and scope. U10 mutation nonempty required effect plan and exact approval evidence, read no mutation plan/values/consents/source; gateway requires at least one required effect, exact scope/rule/consent and immutable accepted key sets. Admission evidence ref only, common work timestamp.

**형식:** object · **제약:** 필수 키 `rule_ref`, `apply_values`, `shared_impact`, `effect_plan`, `consents`, `admission`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `rule_ref` | 검증 규칙 | 필수 | string | 최소 길이 1 | `"mock-rule-v1"` |
| `apply_values` | 동결 입력값 | 필수 | [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | 참조 [InputFields](DB-JSON-06-RB03.md#schema-inputfields) | `{}` |
| `shared_impact` | 정확 영향 target IDs | 필수 | array | 최소 원소 0; 원소: [Store_impact_locator](DB-JSON-07-RB03.md#schema-store_impact_locator) 참조 [Store_impact_locator](DB-JSON-07-RB03.md#schema-store_impact_locator) | `[]` |
| `prep_token` | 수락 준비 식별 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `approved_scope_ref` | 정확 승인 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `effect_plan` | 효과 ID별 고정 계획; READ empty | 필수 | object | 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_effect_plan](DB-JSON-07-RB03.md#schema-store_effect_plan) 참조 [Store_effect_plan](DB-JSON-07-RB03.md#schema-store_effect_plan) | `{}` |
| `consents` | 특정 약관/공개/공유 영향의 별도 증거 | 필수 | array | 최소 원소 0; 원소: [Store_consent](DB-JSON-07-RB03.md#schema-store_consent) 참조 [Store_consent](DB-JSON-07-RB03.md#schema-store_consent) | `[]` |
| `i2_basis` | 고정 준비 입력 | 선택/조건부 | [Store_i2_basis](DB-JSON-07-RB03.md#schema-store_i2_basis) | 참조 [Store_i2_basis](DB-JSON-07-RB03.md#schema-store_i2_basis) | `{"lesson_id":"00000000-0000-4000-8000-000000000002","lesson_revision":1,"prep_generation":1,"profile_ref":{"platform_id":"PL01","object_kind":"service_listing","version":"mock-v1","digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","environment":"MOCK"},"input_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}` |
| `admission` | per-goal durable acceptance | 필수 | [Store_admission](DB-JSON-07-RB03.md#schema-store_admission) | 참조 [Store_admission](DB-JSON-07-RB03.md#schema-store_admission) | `{"evidence_id":"00000000-0000-4000-8000-000000000021"}` |
| `provenance` | 적용값별 실제 출처 위치·필요 변환 규칙·근거 | 선택/조건부 | [PreparationOrigins](DB-JSON-07-RB03.md#schema-preparationorigins) | 참조 [PreparationOrigins](DB-JSON-07-RB03.md#schema-preparationorigins) | `{"lesson.title":[{"source":"COMMON","source_path":"/common/lesson.title"}]}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "rule_ref": "mock-rule-v1",
  "apply_values": {},
  "shared_impact": [],
  "effect_plan": {},
  "consents": [],
  "admission": {
    "evidence_id": "00000000-0000-4000-8000-000000000021"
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
    "approved_scope_ref": {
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
    "admission": {
      "$ref": "#/$defs/Store_admission"
    },
    "provenance": {
      "$ref": "#/$defs/PreparationOrigins"
    }
  },
  "required": [
    "rule_ref",
    "apply_values",
    "shared_impact",
    "effect_plan",
    "consents",
    "admission"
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
        "properties": {
          "effect_plan": {
            "type": "object",
            "minProperties": 1
          }
        }
      },
      "then": {
        "required": [
          "approved_scope_ref"
        ],
        "properties": {
          "effect_plan": {
            "additionalProperties": {
              "$ref": "#/$defs/Store_effect_plan"
            }
          }
        }
      },
      "else": {
        "properties": {
          "apply_values": {
            "type": "object",
            "maxProperties": 0
          },
          "consents": {
            "type": "array",
            "maxItems": 0
          }
        },
        "not": {
          "anyOf": [
            {
              "required": [
                "approved_scope_ref"
              ]
            },
            {
              "required": [
                "i2_basis"
              ]
            },
            {
              "required": [
                "prep_token"
              ]
            },
            {
              "required": [
                "provenance"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "U09 exact applied keys and origin keys match; only needed source locators/qualified evidence, not raw values. Information-dependent goal requires current qualified LATEST basis before readiness/admission; no-info no fabricated source/token. Gateway validates exact goal and scope. U10 mutation nonempty required effect plan and exact approval evidence, read no mutation plan/values/consents/source; gateway requires at least one required effect, exact scope/rule/consent and immutable accepted key sets. Admission evidence ref only, common work timestamp."
}
```

</details>

## SCHEMA-Store_admission

목표별 정확 원자 수락 근거 참조; 수락 시각은 works.accepted_at 한 곳

**형식:** [AdmissionV09](DB-JSON-07-RB03.md#schema-admissionv09) · **제약:** 참조 [AdmissionV09](DB-JSON-07-RB03.md#schema-admissionv09)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "evidence_id": "00000000-0000-4000-8000-000000000021"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/AdmissionV09"
}
```

</details>

## SCHEMA-AdmissionV09

Exact immutable acceptance evidence for goal; one transaction time in works.accepted_at, no duplicate per-goal timestamp.

**형식:** object · **제약:** 필수 키 `evidence_id`; 정의 외 키 금지; 키 `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `evidence_id` | 해당 판단의 독립 증거 ID (키 의미 요약) | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "evidence_id": "00000000-0000-4000-8000-000000000001"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "evidence_id"
  ],
  "additionalProperties": false,
  "description": "Exact immutable acceptance evidence for goal; one transaction time in works.accepted_at, no duplicate per-goal timestamp."
}
```

</details>

## SCHEMA-Store_current_state

수락 목표의 현재 상태; keys exactly accepted_inputs keys

**형식:** object · **제약:** 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_goal_state](DB-JSON-08-RB03.md#schema-store_goal_state) 참조 [Store_goal_state](DB-JSON-08-RB03.md#schema-store_goal_state)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | [Store_goal_state](DB-JSON-08-RB03.md#schema-store_goal_state) | 참조 [Store_goal_state](DB-JSON-08-RB03.md#schema-store_goal_state) | `{"phase":"ACCEPTED","result":"UNDETERMINED","effects":{},"dispatches":{},"attempt_verdict":"NOT_ATTEMPTED","query_result":"UNDETERMINED"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "00000000-0000-4000-8000-000000000007": {
    "phase": "ENDED",
    "result": "CONFIRMED",
    "effects": {},
    "dispatches": {},
    "ended_at": "2026-12-01T09:04:00Z",
    "result_evidence_id": "00000000-0000-4000-8000-000000000025",
    "query_result": "RETURNED",
    "attempt_verdict": "ATTEMPTED"
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "propertyNames": {
    "$ref": "#/$defs/UUID"
  },
  "additionalProperties": {
    "$ref": "#/$defs/Store_goal_state"
  }
}
```

</details>
