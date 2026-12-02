# DB JSONB 상세 사전 03 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-PriceSubfieldPatch

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 최소 키 1; 정의 외 키 금지; 키 `amount`, `sessions`, `minutes_per_session`, `tax`, `notes`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `amount` | 원본 별도 설명 없음 — amount / 아래 활성 구조 참조 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=integer 최소 0; 최대 9007199254740991 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":0}` |
| `sessions` | 원본 별도 설명 없음 — sessions / 아래 활성 구조 참조 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=integer 최소 1; 최대 9007199254740991 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":1}` |
| `minutes_per_session` | 원본 별도 설명 없음 — minutes_per_session / 아래 활성 구조 참조 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=integer 최소 1; 최대 9007199254740991 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":1}` |
| `tax` | 원본 별도 설명 없음 — tax / 아래 활성 구조 참조 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 허용 `INCLUDED`, `EXCLUDED`, `UNKNOWN` / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"INCLUDED"}` |
| `notes` | 원본 별도 설명 없음 — notes / 아래 활성 구조 참조 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"x"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "amount": {
    "presence": "VALUE",
    "value": 0
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "amount": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "integer",
              "minimum": 0,
              "maximum": 9007199254740991
            }
          },
          "required": [
            "presence",
            "value"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "CLEAR"
            }
          },
          "required": [
            "presence"
          ],
          "additionalProperties": false
        }
      ]
    },
    "sessions": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "integer",
              "minimum": 1,
              "maximum": 9007199254740991
            }
          },
          "required": [
            "presence",
            "value"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "CLEAR"
            }
          },
          "required": [
            "presence"
          ],
          "additionalProperties": false
        }
      ]
    },
    "minutes_per_session": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "integer",
              "minimum": 1,
              "maximum": 9007199254740991
            }
          },
          "required": [
            "presence",
            "value"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "CLEAR"
            }
          },
          "required": [
            "presence"
          ],
          "additionalProperties": false
        }
      ]
    },
    "tax": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "string",
              "enum": [
                "INCLUDED",
                "EXCLUDED",
                "UNKNOWN"
              ]
            }
          },
          "required": [
            "presence",
            "value"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "CLEAR"
            }
          },
          "required": [
            "presence"
          ],
          "additionalProperties": false
        }
      ]
    },
    "notes": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "string",
              "minLength": 1
            }
          },
          "required": [
            "presence",
            "value"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "CLEAR"
            }
          },
          "required": [
            "presence"
          ],
          "additionalProperties": false
        }
      ]
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1
}
```

</details>

## SCHEMA-Catalog_package

패키지별 가격·제공 내용

**형식:** object · **제약:** 필수 키 `key`; 정의 외 키 금지; 키 `key`, `title`, `description`, `price`, `work_days`, `revision_count`, `inclusions`, `options`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `key` | 패키지 식별 | 필수 | string | 최소 길이 1 | `"mock-choice-1"` |
| `title` | 단계명 | 선택/조건부 | string | 최소 길이 1 | `"기본"` |
| `description` | 제공 설명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `price` | 패키지 금액/단위 | 선택/조건부 | [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | 참조 [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` |
| `work_days` | 작업일 수 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `3` |
| `revision_count` | 수정 횟수; 0 가능 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `inclusions` | 포함 항목의 정확 선택 코드 | 선택/조건부 | array | 최소 원소 0; 원소: string 최소 길이 1 | `[]` |
| `options` | 추가 옵션 | 선택/조건부 | array | 최소 원소 0; 원소: [Catalog_add_option](DB-JSON-03-RB03.md#schema-catalog_add_option) 참조 [Catalog_add_option](DB-JSON-03-RB03.md#schema-catalog_add_option) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "key": "mock-choice-1"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "key": {
      "type": "string",
      "minLength": 1
    },
    "title": {
      "type": "string",
      "minLength": 1
    },
    "description": {
      "type": "string",
      "minLength": 1
    },
    "price": {
      "$ref": "#/$defs/Catalog_price"
    },
    "work_days": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "revision_count": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "inclusions": {
      "type": "array",
      "minItems": 0,
      "items": {
        "type": "string",
        "minLength": 1
      }
    },
    "options": {
      "type": "array",
      "minItems": 0,
      "items": {
        "$ref": "#/$defs/Catalog_add_option"
      }
    }
  },
  "required": [
    "key"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_add_option

추가 가격 및 수량의 의미

**형식:** object · **제약:** 필수 키 `kind`; 정의 외 키 금지; 키 `kind`, `title`, `quantity`, `unit`, `price`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 추가 옵션 종류 | 필수 | string | 허용 `FAST_WORK`, `ADDITIONAL_REVISION`, `EXTRA_SESSION_MINUTES`, `EXTRA_SESSION_COUNT`, `MATERIAL_COST`, `ROOM_HOURS`, `CUSTOM` | `"FAST_WORK"` |
| `title` | 맞춤 옵션 설명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `quantity` | 옵션 수량 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `unit` | 옵션 수량 단위 | 선택/조건부 | string | 허용 `MINUTE`, `SESSION`, `DAY`, `HOUR`, `COUNT`, `NONE` | `"MINUTE"` |
| `price` | 추가 금액 | 선택/조건부 | [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | 참조 [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "FAST_WORK"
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
        "FAST_WORK",
        "ADDITIONAL_REVISION",
        "EXTRA_SESSION_MINUTES",
        "EXTRA_SESSION_COUNT",
        "MATERIAL_COST",
        "ROOM_HOURS",
        "CUSTOM"
      ]
    },
    "title": {
      "type": "string",
      "minLength": 1
    },
    "quantity": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "unit": {
      "type": "string",
      "enum": [
        "MINUTE",
        "SESSION",
        "DAY",
        "HOUR",
        "COUNT",
        "NONE"
      ]
    },
    "price": {
      "$ref": "#/$defs/Catalog_price"
    }
  },
  "required": [
    "kind"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_qa

질문과 답변

**형식:** object · **제약:** 정의 외 키 금지; 키 `question_id`, `question`, `answer`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `question_id` | 플랫폼 고정 질문 식별(있을 때) | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `question` | 질문 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `answer` | 답변 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "question_id": {
      "type": "string",
      "minLength": 1
    },
    "question": {
      "type": "string",
      "minLength": 1
    },
    "answer": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_time_range

사용자가 제시한 가능 시간 범위, 실제 일정 등록과 별개

**형식:** object · **제약:** 필수 키 `timezone`; 정의 외 키 금지; 키 `day`, `start`, `end`, `timezone`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `day` | 요일/날짜 구분 | 선택/조건부 | string | 최소 길이 1 | `"MON"` |
| `start` | 시작 로컬 시각 | 선택/조건부 | string | 최소 길이 1 | `"10:00"` |
| `end` | 종료 로컬 시각 | 선택/조건부 | string | 최소 길이 1 | `"12:00"` |
| `timezone` | IANA zone | 필수 | string | 최소 길이 1 | `"Asia/Seoul"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "timezone": "Asia/Seoul"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "day": {
      "type": "string",
      "minLength": 1
    },
    "start": {
      "type": "string",
      "minLength": 1
    },
    "end": {
      "type": "string",
      "minLength": 1
    },
    "timezone": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "timezone"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_tutor_channel

탈잉 채널 등 부속 입력, 실제 지원 HOLD

**형식:** object · **제약:** 정의 외 키 금지; 키 `title`, `search_terms`, `location`, `background`, `visibility`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `title` | 채널명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `search_terms` | 검색어 | 선택/조건부 | array | 최소 원소 0; 원소: string 최소 길이 1 | `[]` |
| `location` | 위치 | 선택/조건부 | [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) | 참조 [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) | `{}` |
| `background` | 배경 자료 | 선택/조건부 | [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) | 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) | `{"material_id":"00000000-0000-4000-8000-000000000003","role":"LISTING_MAIN","position":0}` |
| `visibility` | 공개 여부 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "minLength": 1
    },
    "search_terms": {
      "type": "array",
      "minItems": 0,
      "items": {
        "type": "string",
        "minLength": 1
      }
    },
    "location": {
      "$ref": "#/$defs/Catalog_location"
    },
    "background": {
      "$ref": "#/$defs/Catalog_material_ref"
    },
    "visibility": {
      "type": "boolean"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_curriculum_package

커리큘럼과 개별 가격 연결

**형식:** object · **제약:** 필수 키 `curriculum_position`, `price`; 정의 외 키 금지; 키 `curriculum_position`, `price`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `curriculum_position` | 정확 커리큘럼 순서 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `price` | 해당 가격 및 시간 | 필수 | [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | 참조 [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) | `{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "curriculum_position": 0,
  "price": {
    "amount": 200000,
    "currency": "KRW",
    "basis": "PACKAGE",
    "sessions": 4,
    "minutes_per_session": 60
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "curriculum_position": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "price": {
      "$ref": "#/$defs/Catalog_price"
    }
  },
  "required": [
    "curriculum_position",
    "price"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_portfolio_item

포트폴리오 한 항목

**형식:** object · **제약:** 필수 키 `position`, `materials`; 정의 외 키 금지; 키 `position`, `materials`, `caption`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `position` | 항목 순서 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `materials` | 항목의 사진/영상 및 용도 | 필수 | array | 최소 원소 0; 원소: [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) | `[]` |
| `caption` | 해당 항목 설명 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "position": 0,
  "materials": []
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "position": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "materials": {
      "type": "array",
      "minItems": 0,
      "items": {
        "$ref": "#/$defs/Catalog_material_ref"
      }
    },
    "caption": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "position",
    "materials"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Timestamp

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 형식 `date-time`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"2026-12-02T00:00:00Z"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "format": "date-time"
}
```

</details>

## SCHEMA-Store_latest_copy

최신 확정값

**형식:** object · **제약:** 필수 키 `content`, `confirmed_at`; 정의 외 키 금지; 키 `content`, `confirmed_at`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `content` | 확정 내용 | 필수 | [Store_lesson_content](DB-JSON-01-RB03.md#schema-store_lesson_content) | 참조 [Store_lesson_content](DB-JSON-01-RB03.md#schema-store_lesson_content) | `{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}}` |
| `confirmed_at` | 확정 시각 | 필수 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-02T00:00:00Z"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "content": {
    "schema_version": "v2",
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "보컬 레슨"
      }
    },
    "overrides": {}
  },
  "confirmed_at": "2026-12-02T00:00:00Z"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "content": {
      "$ref": "#/$defs/Store_lesson_content"
    },
    "confirmed_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "content",
    "confirmed_at"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_applied_copy

일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**형식:** object · **제약:** 필수 키 `targets`; 정의 외 키 금지; 키 `targets`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `targets` | verified target UUID -> facts | 필수 | object | 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_applied_target](DB-JSON-03-RB03.md#schema-store_applied_target) 참조 [Store_applied_target](DB-JSON-03-RB03.md#schema-store_applied_target) | `{"00000000-0000-4000-8000-000000000005":{"facts":{"/listing/title":{"obs.title":{"verdict":"PRESENT","value":"보컬 레슨","anchor_ref":"00000000-0000-4000-8000-000000000041"}}}}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "targets": {
    "00000000-0000-4000-8000-000000000005": {
      "facts": {
        "/listing/title": {
          "obs.title": {
            "verdict": "PRESENT",
            "value": "보컬 레슨",
            "anchor_ref": "00000000-0000-4000-8000-000000000041"
          }
        }
      }
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "targets": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/UUID"
      },
      "additionalProperties": {
        "$ref": "#/$defs/Store_applied_target"
      }
    }
  },
  "required": [
    "targets"
  ],
  "additionalProperties": false,
  "description": "일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변."
}
```

</details>

## SCHEMA-Store_applied_target

연결된 외부 등록물별 현재 확인 정보; 연결 정본은 기존 external_targets.lesson_id 또는 lessons.shared_target_links

**형식:** object · **제약:** 필수 키 `facts`; 정의 외 키 금지; 키 `facts`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `facts` | field key -> fact; target scope distinguished by exact path/namespace | 필수 | object | 동적 key: [Pointer](DB-JSON-03-RB03.md#schema-pointer) 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer); 동적 value: object 정의 외 키 금지 | `{"/listing/title":{"obs.title":{"verdict":"PRESENT","value":"보컬 레슨","anchor_ref":"00000000-0000-4000-8000-000000000041"}}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "facts": {
    "/listing/title": {
      "obs.title": {
        "verdict": "PRESENT",
        "value": "보컬 레슨",
        "anchor_ref": "00000000-0000-4000-8000-000000000041"
      }
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "facts": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/Pointer"
      },
      "additionalProperties": {
        "type": "object",
        "properties": {
          "obs.title": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.author": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.native_id": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.locator": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/PublicLocator"
                  }
                }
              }
            ]
          },
          "obs.created_at": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/Timestamp"
                  }
                }
              }
            ]
          },
          "obs.modified_at": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/Timestamp"
                  }
                }
              }
            ]
          },
          "obs.draft_at": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/Timestamp"
                  }
                }
              }
            ]
          },
          "obs.expiry_remaining": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.submission": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "enum": [
                      "NOT_SUBMITTED",
                      "SUBMITTED",
                      "WITHDRAWN"
                    ]
                  }
                }
              }
            ]
          },
          "obs.review": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "enum": [
                      "PENDING",
                      "APPROVED",
                      "REJECTED"
                    ]
                  }
                }
              }
            ]
          },
          "obs.rejection_reason": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.visibility": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "enum": [
                      "VISIBLE",
                      "NOT_VISIBLE"
                    ]
                  }
                }
              }
            ]
          },
          "obs.operation": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "enum": [
                      "ACTIVE",
                      "INACTIVE"
                    ]
                  }
                }
              }
            ]
          },
          "obs.price": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/Catalog_observed_price"
                  }
                }
              }
            ]
          },
          "obs.operation_mode": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.profile_summary": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.media": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "$ref": "#/$defs/Catalog_observed_media"
                    }
                  }
                }
              }
            ]
          },
          "obs.region": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.radius_m": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "integer",
                    "minimum": 0,
                    "maximum": 9007199254740991
                  }
                }
              }
            ]
          },
          "obs.service_relations": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "$ref": "#/$defs/UUID"
                    }
                  }
                }
              }
            ]
          },
          "obs.service_display_name": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.service_description": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.credentials": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "$ref": "#/$defs/Catalog_observed_credential"
                    }
                  }
                }
              }
            ]
          },
          "obs.qa": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "$ref": "#/$defs/Catalog_qa"
                    }
                  }
                }
              }
            ]
          },
          "obs.completeness": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.settings_state": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.registration_step": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.category": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "type": "string",
                      "minLength": 1
                    }
                  }
                }
              }
            ]
          },
          "obs.description": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "string",
                    "minLength": 1
                  }
                }
              }
            ]
          },
          "obs.review_request_url": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/PublicLocator"
                  }
                }
              }
            ]
          },
          "obs.statistics": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "object",
                    "additionalProperties": {
                      "type": "integer",
                      "minimum": 0,
                      "maximum": 9007199254740991
                    }
                  }
                }
              }
            ]
          },
          "obs.session_count": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 9007199254740991
                  }
                }
              }
            ]
          },
          "obs.service_names": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "type": "array",
                    "minItems": 0,
                    "items": {
                      "type": "string",
                      "minLength": 1
                    }
                  }
                }
              }
            ]
          },
          "obs.prerequisite": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "value": {
                    "$ref": "#/$defs/Catalog_prerequisite"
                  }
                }
              }
            ]
          },
          "obs.existence": {
            "allOf": [
              {
                "$ref": "#/$defs/Store_applied_fact"
              },
              {
                "properties": {
                  "verdict": {
                    "const": "PRESENT"
                  },
                  "value": {
                    "const": true
                  }
                }
              }
            ]
          }
        },
        "additionalProperties": false
      }
    }
  },
  "required": [
    "facts"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Pointer

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 패턴 `^(?:/(?:[^~/]&#124;~[01])*)*$`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"/lesson/title"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "pattern": "^(?:/(?:[^~/]|~[01])*)*$"
}
```

</details>

## SCHEMA-Store_applied_fact

U12; U12: Exact committed qualification pointer; no duplicated observation timestamp/order/binding. Gateway verifies scope and value.

**형식:** object · **제약:** 필수 키 `verdict`, `anchor_ref`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `verdict`, `value`, `anchor_ref`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `verdict` | 독립 확인 상태 | 필수 | string | 허용 `PRESENT`, `ABSENT` | `"PRESENT"` |
| `value` | 정확 field key로 타입 검증된 확인값 | 선택/조건부 | 조건/상위 구조로 결정 | 직접 제약 없음(상위·업무 조건 별도) | `"보컬 레슨"` |
| `anchor_ref` | 현재 확인값의 정확 QUALIFICATION history record ID | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000041"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "verdict": "PRESENT",
  "value": "보컬 레슨",
  "anchor_ref": "00000000-0000-4000-8000-000000000041"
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
        "PRESENT",
        "ABSENT"
      ]
    },
    "value": {},
    "anchor_ref": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "verdict",
    "anchor_ref"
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
        ]
      },
      "else": {
        "not": {
          "required": [
            "value"
          ]
        }
      }
    }
  ],
  "description": "U12; U12: Exact committed qualification pointer; no duplicated observation timestamp/order/binding. Gateway verifies scope and value."
}
```

</details>

## SCHEMA-Catalog_observed_price

외부 표시 금액·단위; 원하는 가격과 분리

**형식:** object · **제약:** 필수 키 `display`; 정의 외 키 금지; 키 `display`, `amount`, `currency`, `basis`, `sessions`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `display` | 관측 원문 표시 | 필수 | string | 최소 길이 1 | `"200,000원"` |
| `amount` | 검증 금액 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `200000` |
| `currency` | 확인 통화 | 선택/조건부 | string | 허용 `KRW` | `"KRW"` |
| `basis` | 관측 단위 | 선택/조건부 | string | 허용 `PACKAGE`, `PER_SESSION`, `PER_HOUR`, `OTHER_VERIFIED`, `UNSPECIFIED` | `"PACKAGE"` |
| `sessions` | 관측 회차 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `4` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "display": "200,000원"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "display": {
      "type": "string",
      "minLength": 1
    },
    "amount": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "currency": {
      "type": "string",
      "enum": [
        "KRW"
      ]
    },
    "basis": {
      "type": "string",
      "enum": [
        "PACKAGE",
        "PER_SESSION",
        "PER_HOUR",
        "OTHER_VERIFIED",
        "UNSPECIFIED"
      ]
    },
    "sessions": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    }
  },
  "required": [
    "display"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_observed_media

관측 자료 표시. 사용자의 원본 파일이나 업로드 권한을 추론하지 않음

**형식:** object · **제약:** 필수 키 `role`; 정의 외 키 금지; 키 `role`, `position`, `public_url`, `display_ref`, `caption`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `role` | 정확 관측 용도 | 필수 | string | 허용 `PROFILE`, `LISTING_MAIN`, `LISTING_DETAIL`, `THUMBNAIL`, `BODY_IMAGE`, `VIDEO`, `PORTFOLIO`, `CREDENTIAL_PROOF`, `CURRICULUM`, `BACKGROUND`, `OTHER_VERIFIED` | `"THUMBNAIL"` |
| `position` | 관측 순서 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `public_url` | 공개로 확인한 URL만 | 선택/조건부 | [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | 참조 [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | `"https://example.invalid/lesson"` |
| `display_ref` | 민감정보 없는 관측 식별 | 선택/조건부 | string | 최소 길이 1 | `"mock-thumbnail"` |
| `caption` | 관측된 설명, 목적상 필요한 경우 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "role": "THUMBNAIL",
  "display_ref": "mock-thumbnail"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "role": {
      "type": "string",
      "enum": [
        "PROFILE",
        "LISTING_MAIN",
        "LISTING_DETAIL",
        "THUMBNAIL",
        "BODY_IMAGE",
        "VIDEO",
        "PORTFOLIO",
        "CREDENTIAL_PROOF",
        "CURRICULUM",
        "BACKGROUND",
        "OTHER_VERIFIED"
      ]
    },
    "position": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "public_url": {
      "$ref": "#/$defs/PublicLocator"
    },
    "display_ref": {
      "type": "string",
      "minLength": 1
    },
    "caption": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "role"
  ],
  "additionalProperties": false
}
```

</details>
