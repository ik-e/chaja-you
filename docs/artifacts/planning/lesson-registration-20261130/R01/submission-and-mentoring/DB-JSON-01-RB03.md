# DB JSONB 상세 사전 01 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Store_settings

자체 이용 설정; 미지정 값 기본 동작

**형식:** object · **제약:** 정의 외 키 금지; 키 `schema_version`, `local_restore_enabled`, `preview_enabled`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `schema_version` | 설정 schema | 선택/조건부 | string | 허용 `v1` | `"v1"` |
| `local_restore_enabled` | 안전하고 편의성 손실 없는 경우만 조건부 로컬 복원 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `preview_enabled` | 별도 미리보기 표시 설정, 기본 true; 승인 검토 불변 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `true` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "schema_version": {
      "type": "string",
      "enum": [
        "v1"
      ]
    },
    "local_restore_enabled": {
      "type": "boolean"
    },
    "preview_enabled": {
      "type": "boolean"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_lesson_copies

일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**형식:** object · **제약:** 정의 외 키 금지; 키 `DRAFT`, `LATEST`, `APPLIED`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `DRAFT` | 편집본 | 선택/조건부 | [Store_draft_copy](DB-JSON-01-RB03.md#schema-store_draft_copy) | 참조 [Store_draft_copy](DB-JSON-01-RB03.md#schema-store_draft_copy) | `{"content":{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}},"base_latest_change_no":1,"saved_at":"2026-12-02T00:00:00Z","edit_id":"00000000-0000-4000-8000-000000000014"}` |
| `LATEST` | 명시 확정 최신본 | 선택/조건부 | [Store_latest_copy](DB-JSON-03-RB03.md#schema-store_latest_copy) | 참조 [Store_latest_copy](DB-JSON-03-RB03.md#schema-store_latest_copy) | `{"content":{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}},"confirmed_at":"2026-12-02T00:00:00Z"}` |
| `APPLIED` | 외부 반영본 | 선택/조건부 | [Store_applied_copy](DB-JSON-03-RB03.md#schema-store_applied_copy) | 참조 [Store_applied_copy](DB-JSON-03-RB03.md#schema-store_applied_copy) | `{"targets":{"00000000-0000-4000-8000-000000000005":{"facts":{"/listing/title":{"obs.title":{"verdict":"PRESENT","value":"보컬 레슨","anchor_ref":"00000000-0000-4000-8000-000000000041"}}}}}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "DRAFT": {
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
    "base_latest_change_no": 1,
    "saved_at": "2026-12-02T00:00:00Z",
    "edit_id": "00000000-0000-4000-8000-000000000014"
  },
  "LATEST": {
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
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "DRAFT": {
      "$ref": "#/$defs/Store_draft_copy"
    },
    "LATEST": {
      "$ref": "#/$defs/Store_latest_copy"
    },
    "APPLIED": {
      "$ref": "#/$defs/Store_applied_copy"
    }
  },
  "required": [],
  "additionalProperties": false,
  "description": "일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변."
}
```

</details>

## SCHEMA-Store_draft_copy

편집값 및 기준

**형식:** object · **제약:** 필수 키 `content`, `base_latest_change_no`, `saved_at`, `edit_id`; 정의 외 키 금지; 키 `content`, `base_latest_change_no`, `saved_at`, `edit_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `content` | 현재 편집 내용 | 필수 | [Store_lesson_content](DB-JSON-01-RB03.md#schema-store_lesson_content) | 참조 [Store_lesson_content](DB-JSON-01-RB03.md#schema-store_lesson_content) | `{"schema_version":"v2","common":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"overrides":{}}` |
| `base_latest_change_no` | 편집 시작 기준 최신 변경값 | 필수 | integer | 최소 0; 최대 9007199254740991 | `1` |
| `saved_at` | 최근 정확 저장 시각 | 필수 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-02T00:00:00Z"` |
| `edit_id` | 정확 현재 편집 incarnation | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000014"` |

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
  "base_latest_change_no": 1,
  "saved_at": "2026-12-02T00:00:00Z",
  "edit_id": "00000000-0000-4000-8000-000000000014"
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
    "base_latest_change_no": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "saved_at": {
      "$ref": "#/$defs/Timestamp"
    },
    "edit_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "content",
    "base_latest_change_no",
    "saved_at",
    "edit_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_lesson_content

공통 및 정확 범위별 차이, FC04 명시 PATCH

**형식:** [LessonContent](DB-JSON-01-RB03.md#schema-lessoncontent) · **제약:** 참조 [LessonContent](DB-JSON-01-RB03.md#schema-lessoncontent)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "schema_version": "v2",
  "common": {
    "lesson.title": {
      "presence": "VALUE",
      "value": "보컬 레슨"
    }
  },
  "overrides": {}
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/LessonContent"
}
```

</details>

## SCHEMA-LessonContent

Full selected copy, absent key/inherit distinct from CLEAR and VALUE. Common and platform/target overrides resolved only on exact verified scope. Gateway validates target binding, nested catalog semantics and owned material refs.

**형식:** object · **제약:** 필수 키 `schema_version`, `common`, `overrides`; 정의 외 키 금지; 키 `schema_version`, `common`, `overrides`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `schema_version` | 저장/교환 구조 버전 (키 의미 요약) | 필수 | string | 고정 `v2` | `"v2"` |
| `common` | 원본 별도 설명 없음 — common / 아래 활성 구조 참조 | 필수 | [CommonFields](DB-JSON-01-RB03.md#schema-commonfields) | 참조 [CommonFields](DB-JSON-01-RB03.md#schema-commonfields) | `{}` |
| `overrides` | 원본 별도 설명 없음 — overrides / 아래 활성 구조 참조 | 필수 | object | 동적 key: [Platform](DB-JSON-01-RB03.md#schema-platform) 참조 [Platform](DB-JSON-01-RB03.md#schema-platform); 동적 value: object 동적 key: 분기형 (string / [UUID](DB-JSON-01-RB03.md#schema-uuid)) 직접 제약 없음(상위·업무 조건 별도); 동적 value: [OverrideFields](DB-JSON-02-RB03.md#schema-overridefields) 참조 [OverrideFields](DB-JSON-02-RB03.md#schema-overridefields) | `{}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "schema_version": "v2",
  "common": {},
  "overrides": {}
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "schema_version": {
      "const": "v2"
    },
    "common": {
      "$ref": "#/$defs/CommonFields"
    },
    "overrides": {
      "type": "object",
      "propertyNames": {
        "$ref": "#/$defs/Platform"
      },
      "additionalProperties": {
        "type": "object",
        "propertyNames": {
          "anyOf": [
            {
              "const": "PLATFORM"
            },
            {
              "$ref": "#/$defs/UUID"
            }
          ]
        },
        "additionalProperties": {
          "$ref": "#/$defs/OverrideFields"
        }
      }
    }
  },
  "required": [
    "schema_version",
    "common",
    "overrides"
  ],
  "additionalProperties": false,
  "description": "Full selected copy, absent key/inherit distinct from CLEAR and VALUE. Common and platform/target overrides resolved only on exact verified scope. Gateway validates target binding, nested catalog semantics and owned material refs."
}
```

</details>

## SCHEMA-CommonFields

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 정의 외 키 금지

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `instructor.display_name` | 활동명 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시 강사"}` |
| `instructor.summary` | 한 줄 소개 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `instructor.introduction` | 강사 소개 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `instructor.credentials` | 공개 이력 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_credential](DB-JSON-01-RB03.md#schema-catalog_credential) 참조 [Catalog_credential](DB-JSON-01-RB03.md#schema-catalog_credential) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `instructor.location` | 강사 활동 위치 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=[Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) 참조 [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{}}` |
| `instructor.contacts` | 강사 링크/연락 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) 참조 [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `instructor.service_description` | 강사/공유 프로필 제공 설명 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `lesson.title` | 레슨 제목 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"보컬 레슨"}` |
| `lesson.summary` | 레슨 요약 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `lesson.description` | 레슨 설명/본문 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `lesson.audience` | 레슨 대상 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `lesson.procedure` | 제공 절차 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.client_preparation` | 의뢰인 준비사항 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.content_items` | 제공 내용 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.preparations` | 준비물 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.curriculum` | 순서 있는 커리큘럼 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_curriculum_item](DB-JSON-01-RB03.md#schema-catalog_curriculum_item) 참조 [Catalog_curriculum_item](DB-JSON-01-RB03.md#schema-catalog_curriculum_item) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.price` | 가격 및 단위 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=[Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) 참조 [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}}` |
| `lesson.delivery` | 모집/인원/방식 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=[Catalog_delivery](DB-JSON-01-RB03.md#schema-catalog_delivery) 참조 [Catalog_delivery](DB-JSON-01-RB03.md#schema-catalog_delivery) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{}}` |
| `lesson.locations` | 레슨 위치 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) 참조 [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.contacts` | 레슨 링크/연락 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) 참조 [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.materials` | 용도별 자료 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "instructor.display_name": {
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
    },
    "instructor.summary": {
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
    },
    "instructor.introduction": {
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
    },
    "instructor.credentials": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_credential"
              }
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
    "instructor.location": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "$ref": "#/$defs/Catalog_location"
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
    "instructor.contacts": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_contact"
              }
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
    "instructor.service_description": {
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
    },
    "lesson.title": {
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
    },
    "lesson.summary": {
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
    },
    "lesson.description": {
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
    },
    "lesson.audience": {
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
    },
    "lesson.procedure": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "type": "string",
                "minLength": 1
              }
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
    "lesson.client_preparation": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "type": "string",
                "minLength": 1
              }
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
    "lesson.content_items": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "type": "string",
                "minLength": 1
              }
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
    "lesson.preparations": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "type": "string",
                "minLength": 1
              }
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
    "lesson.curriculum": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_curriculum_item"
              }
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
    "lesson.price": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "$ref": "#/$defs/Catalog_price"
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
    "lesson.delivery": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "$ref": "#/$defs/Catalog_delivery"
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
    "lesson.locations": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_location"
              }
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
    "lesson.contacts": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_contact"
              }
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
    "lesson.materials": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "array",
              "minItems": 0,
              "items": {
                "$ref": "#/$defs/Catalog_material_ref"
              }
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
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_credential

공개 가능한 강사 이력

**형식:** object · **제약:** 필수 키 `kind`, `label`; 정의 외 키 금지; 키 `kind`, `label`, `organization`, `period`, `proof_refs`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 이력 구분 | 필수 | string | 허용 `SECONDARY_EDUCATION`, `EDUCATION`, `TRAINING`, `EXPERIENCE`, `QUALIFICATION`, `OTHER_VERIFIED` | `"SECONDARY_EDUCATION"` |
| `label` | 이력 내용 | 필수 | string | 최소 길이 1 | `"예시"` |
| `organization` | 기관 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `period` | 사용자 제공 기간 표시 | 선택/조건부 | string | 최소 길이 1 | `"2025"` |
| `proof_refs` | 공개/증빙 용도 자료 | 선택/조건부 | array | 최소 원소 0; 원소: [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "SECONDARY_EDUCATION",
  "label": "예시"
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
        "SECONDARY_EDUCATION",
        "EDUCATION",
        "TRAINING",
        "EXPERIENCE",
        "QUALIFICATION",
        "OTHER_VERIFIED"
      ]
    },
    "label": {
      "type": "string",
      "minLength": 1
    },
    "organization": {
      "type": "string",
      "minLength": 1
    },
    "period": {
      "type": "string",
      "minLength": 1
    },
    "proof_refs": {
      "type": "array",
      "minItems": 0,
      "items": {
        "$ref": "#/$defs/Catalog_material_ref"
      }
    }
  },
  "required": [
    "kind",
    "label"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_material_ref

불변 내부 자료 또는 검증 공개 URL의 용도별 참조

**형식:** object · **제약:** 필수 키 `role`, `position`; 정의 외 키 금지; 정확 1분기: object 필수 키 `material_id`; 추가 조건은 하단 활성 원문 / object 필수 키 `public_url`; 추가 조건은 하단 활성 원문; 키 `material_id`, `public_url`, `role`, `position`, `caption`, `publication_evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `material_id` | 내부 자료 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000003"` |
| `public_url` | 공개 외부 자료 URL | 선택/조건부 | [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | 참조 [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | `"https://example.invalid/lesson"` |
| `role` | 자료 용도 | 필수 | string | 허용 `PROFILE`, `LISTING_MAIN`, `LISTING_DETAIL`, `THUMBNAIL`, `BODY_IMAGE`, `VIDEO`, `PORTFOLIO`, `CREDENTIAL_PROOF`, `CURRICULUM`, `BACKGROUND`, `OTHER_VERIFIED` | `"LISTING_MAIN"` |
| `position` | 순서 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `caption` | 사용자가 지정한 설명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `publication_evidence_id` | 공개/사용 권리 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `분기 1` | 정확 하나 선택 | 조건부 | object | 필수 키 `material_id`; 추가 조건은 하단 활성 원문 | `{"material_id":{}}` |
| `분기 2` | 정확 하나 선택 | 조건부 | object | 필수 키 `public_url`; 추가 조건은 하단 활성 원문 | `{"public_url":{}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "material_id": "00000000-0000-4000-8000-000000000003",
  "role": "LISTING_MAIN",
  "position": 0
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "material_id": {
      "$ref": "#/$defs/UUID"
    },
    "public_url": {
      "$ref": "#/$defs/PublicLocator"
    },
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
    "caption": {
      "type": "string",
      "minLength": 1
    },
    "publication_evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "role",
    "position"
  ],
  "additionalProperties": false,
  "oneOf": [
    {
      "required": [
        "material_id"
      ],
      "not": {
        "required": [
          "public_url"
        ]
      }
    },
    {
      "required": [
        "public_url"
      ],
      "not": {
        "required": [
          "material_id"
        ]
      }
    }
  ]
}
```

</details>

## SCHEMA-UUID

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 패턴 `^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`; 추가 조건은 하단 활성 원문

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"00000000-0000-4000-8000-000000000001"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "pattern": "^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$",
  "not": {
    "const": "00000000-0000-0000-0000-000000000000"
  }
}
```

</details>

## SCHEMA-PublicLocator

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 패턴 `^https?://[^\s/@]+(?:/[^\s?#]*)?$`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"https://example.invalid/lesson"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "pattern": "^https?://[^\\s/@]+(?:/[^\\s?#]*)?$"
}
```

</details>

## SCHEMA-Catalog_location

실제 레슨 또는 강사 활동 위치

**형식:** object · **제약:** 정의 외 키 금지; 키 `mode`, `region`, `detail`, `address`, `radius_m`, `publish_address`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `mode` | 진행 방식 | 선택/조건부 | string | 허용 `ONLINE`, `OFFLINE`, `BOTH`, `OTHER_VERIFIED` | `"ONLINE"` |
| `region` | 지역명/검증 코드 | 선택/조건부 | string | 최소 길이 1 | `"예시 지역"` |
| `detail` | 상세 지역 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `address` | 정확 주소; 사용자 입력/공개 동의 필요 | 선택/조건부 | string | 최소 길이 1 | `"예시 주소"` |
| `radius_m` | 이동 범위 미터 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1000` |
| `publish_address` | 주소 공개 의사 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "mode": {
      "type": "string",
      "enum": [
        "ONLINE",
        "OFFLINE",
        "BOTH",
        "OTHER_VERIFIED"
      ]
    },
    "region": {
      "type": "string",
      "minLength": 1
    },
    "detail": {
      "type": "string",
      "minLength": 1
    },
    "address": {
      "type": "string",
      "minLength": 1
    },
    "radius_m": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "publish_address": {
      "type": "boolean"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_contact

사용자 입력 연락/웹 링크

**형식:** object · **제약:** 필수 키 `kind`, `value`; 정의 외 키 금지; 키 `kind`, `value`, `publish`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 연락 유형 | 필수 | string | 허용 `WEBSITE`, `PHONE`, `FAX`, `SOCIAL`, `OTHER_VERIFIED` | `"WEBSITE"` |
| `value` | 명시 사용자 값; no credential or account secret | 필수 | string | 최소 길이 1 | `"synthetic-contact"` |
| `publish` | 명시 공개 여부 | 선택/조건부 | boolean | 직접 제약 없음(상위·업무 조건 별도) | `false` |
| `evidence_id` | 공개 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "WEBSITE",
  "value": "synthetic-contact"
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
        "WEBSITE",
        "PHONE",
        "FAX",
        "SOCIAL",
        "OTHER_VERIFIED"
      ]
    },
    "value": {
      "type": "string",
      "minLength": 1
    },
    "publish": {
      "type": "boolean"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "kind",
    "value"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_curriculum_item

순서 있는 회차/단계

**형식:** object · **제약:** 필수 키 `position`, `title`; 정의 외 키 금지; 키 `position`, `title`, `description`, `minutes`, `materials`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `position` | 순서 | 필수 | integer | 최소 0; 최대 9007199254740991 | `0` |
| `title` | 회차/단계 제목 | 필수 | string | 최소 길이 1 | `"예시"` |
| `description` | 설명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |
| `minutes` | 회차 분 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `60` |
| `materials` | 해당 회차 자료 | 선택/조건부 | array | 최소 원소 0; 원소: [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "position": 0,
  "title": "예시"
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
    "title": {
      "type": "string",
      "minLength": 1
    },
    "description": {
      "type": "string",
      "minLength": 1
    },
    "minutes": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "materials": {
      "type": "array",
      "minItems": 0,
      "items": {
        "$ref": "#/$defs/Catalog_material_ref"
      }
    }
  },
  "required": [
    "position",
    "title"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_price

사용자 작성 가격 의미; 표시 총액과 구별

**형식:** object · **제약:** 정의 외 키 금지; 키 `amount`, `currency`, `basis`, `sessions`, `minutes_per_session`, `tax`, `notes`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `amount` | 명시 금액 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `200000` |
| `currency` | ISO currency code; KRW integer won, other currencies minor-unit rule separately verified | 선택/조건부 | string | 허용 `KRW` | `"KRW"` |
| `basis` | 금액 적용 단위 | 선택/조건부 | string | 허용 `PACKAGE`, `PER_SESSION`, `PER_HOUR`, `OTHER_VERIFIED`, `UNSPECIFIED` | `"PACKAGE"` |
| `sessions` | 회차 수 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `4` |
| `minutes_per_session` | 회당 분 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `60` |
| `tax` | 세금 조건 | 선택/조건부 | string | 허용 `INCLUDED`, `EXCLUDED`, `UNKNOWN` | `"INCLUDED"` |
| `notes` | 가격 조건 | 선택/조건부 | string | 최소 길이 1 | `"예시 조건"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "amount": 200000,
  "currency": "KRW",
  "basis": "PACKAGE",
  "sessions": 4,
  "minutes_per_session": 60
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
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
    },
    "minutes_per_session": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "tax": {
      "type": "string",
      "enum": [
        "INCLUDED",
        "EXCLUDED",
        "UNKNOWN"
      ]
    },
    "notes": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Catalog_delivery

모집 및 참여 조건

**형식:** object · **제약:** 정의 외 키 금지; 키 `mode`, `recruitment`, `participants_min`, `participants_max`, `audience`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `mode` | 진행 형태 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `recruitment` | 모집 형태 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `participants_min` | 최소 인원 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `1` |
| `participants_max` | 최대 인원 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `4` |
| `audience` | 대상 설명 | 선택/조건부 | string | 최소 길이 1 | `"예시"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "mode": {
      "type": "string",
      "minLength": 1
    },
    "recruitment": {
      "type": "string",
      "minLength": 1
    },
    "participants_min": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "participants_max": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "audience": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Platform

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"PL01"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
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
}
```

</details>
