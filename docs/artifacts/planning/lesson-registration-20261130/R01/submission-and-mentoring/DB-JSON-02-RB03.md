# DB JSONB 상세 사전 02 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-OverrideFields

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
| `lesson.price` | 가격 및 단위 | 선택/조건부 | [PriceOverride](DB-JSON-02-RB03.md#schema-priceoverride) | 참조 [PriceOverride](DB-JSON-02-RB03.md#schema-priceoverride) | `{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}}` |
| `lesson.delivery` | 모집/인원/방식 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=[Catalog_delivery](DB-JSON-01-RB03.md#schema-catalog_delivery) 참조 [Catalog_delivery](DB-JSON-01-RB03.md#schema-catalog_delivery) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{}}` |
| `lesson.locations` | 레슨 위치 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) 참조 [Catalog_location](DB-JSON-01-RB03.md#schema-catalog_location) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.contacts` | 레슨 링크/연락 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) 참조 [Catalog_contact](DB-JSON-01-RB03.md#schema-catalog_contact) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `lesson.materials` | 용도별 자료 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) 참조 [Catalog_material_ref](DB-JSON-01-RB03.md#schema-catalog_material_ref) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.category` | 플랫폼 검증 분류 경로 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.packages` | 플랫폼 패키지 단계 및 옵션 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_package](DB-JSON-03-RB03.md#schema-catalog_package) 참조 [Catalog_package](DB-JSON-03-RB03.md#schema-catalog_package) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.package_options` | 패키지 외 추가 옵션 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_add_option](DB-JSON-03-RB03.md#schema-catalog_add_option) 참조 [Catalog_add_option](DB-JSON-03-RB03.md#schema-catalog_add_option) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.keywords` | 검색 키워드·태그 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.qa` | 고정/일반 FAQ | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_qa](DB-JSON-03-RB03.md#schema-catalog_qa) 참조 [Catalog_qa](DB-JSON-03-RB03.md#schema-catalog_qa) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.pre_work_questions` | 작업 전 질문 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_qa](DB-JSON-03-RB03.md#schema-catalog_qa) 참조 [Catalog_qa](DB-JSON-03-RB03.md#schema-catalog_qa) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.time_ranges` | 가능 시간 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_time_range](DB-JSON-03-RB03.md#schema-catalog_time_range) 참조 [Catalog_time_range](DB-JSON-03-RB03.md#schema-catalog_time_range) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.operation_mode` | 운영 방식 코드 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"mock-choice-1"}` |
| `platform.approval_message` | 승인 메시지 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `platform.notice` | 공지사항 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `platform.tutor_channel` | 튜터 채널 입력 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=[Catalog_tutor_channel](DB-JSON-03-RB03.md#schema-catalog_tutor_channel) 참조 [Catalog_tutor_channel](DB-JSON-03-RB03.md#schema-catalog_tutor_channel) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{}}` |
| `platform.contact_hours` | 연락 가능 시간 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_time_range](DB-JSON-03-RB03.md#schema-catalog_time_range) 참조 [Catalog_time_range](DB-JSON-03-RB03.md#schema-catalog_time_range) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.staff_count` | 직원 수 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=integer 최소 0; 최대 9007199254740991 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":1}` |
| `platform.service_kind` | 제공 서비스 종류 코드 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"mock-choice-1"}` |
| `platform.question_choices` | 검증 질문 ID별 복수 선택값 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=object 동적 value: array 최소 원소 0 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":{}}` |
| `platform.profile_title` | 프로필 제목 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"예시"}` |
| `platform.price_history_visible` | 제안 가격 이력 공개 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.verified_age_visible` | 검증 연령대 공개 여부 (생년월일 아님) | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.field_kind` | 제공 분야 코드 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=string 최소 길이 1 / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":"mock-choice-1"}` |
| `platform.notification` | 알림 옵션 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.search_visible` | 검색 노출 옵션 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.trackback` | 엮인글 허용 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.publication` | 공개 옵션 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=boolean 직접 제약 없음(상위·업무 조건 별도) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":false}` |
| `platform.curriculum_packages` | 커리큘럼별 가격/시간 묶음 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_curriculum_package](DB-JSON-03-RB03.md#schema-catalog_curriculum_package) 참조 [Catalog_curriculum_package](DB-JSON-03-RB03.md#schema-catalog_curriculum_package) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |
| `platform.portfolio_items` | 포트폴리오 항목별 자료와 설명 | 선택/조건부 | 분기형 (object) | 정확 1분기: presence=`VALUE`, value=array 최소 원소 0; 원소: [Catalog_portfolio_item](DB-JSON-03-RB03.md#schema-catalog_portfolio_item) 참조 [Catalog_portfolio_item](DB-JSON-03-RB03.md#schema-catalog_portfolio_item) / presence=`CLEAR`, value 없음 | `{"presence":"VALUE","value":[]}` |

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
      "$ref": "#/$defs/PriceOverride"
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
    },
    "platform.category": {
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
    "platform.packages": {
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
                "$ref": "#/$defs/Catalog_package"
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
    "platform.package_options": {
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
                "$ref": "#/$defs/Catalog_add_option"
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
    "platform.keywords": {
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
    "platform.qa": {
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
                "$ref": "#/$defs/Catalog_qa"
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
    "platform.pre_work_questions": {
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
                "$ref": "#/$defs/Catalog_qa"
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
    "platform.time_ranges": {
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
                "$ref": "#/$defs/Catalog_time_range"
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
    "platform.operation_mode": {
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
    "platform.approval_message": {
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
    "platform.notice": {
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
    "platform.tutor_channel": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "$ref": "#/$defs/Catalog_tutor_channel"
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
    "platform.contact_hours": {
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
                "$ref": "#/$defs/Catalog_time_range"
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
    "platform.staff_count": {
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
    "platform.service_kind": {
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
    "platform.question_choices": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "object",
              "additionalProperties": {
                "type": "array",
                "minItems": 0,
                "items": {
                  "type": "string",
                  "minLength": 1
                }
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
    "platform.profile_title": {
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
    "platform.price_history_visible": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.verified_age_visible": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.field_kind": {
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
    "platform.notification": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.search_visible": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.trackback": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.publication": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "presence": {
              "const": "VALUE"
            },
            "value": {
              "type": "boolean"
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
    "platform.curriculum_packages": {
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
                "$ref": "#/$defs/Catalog_curriculum_package"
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
    "platform.portfolio_items": {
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
                "$ref": "#/$defs/Catalog_portfolio_item"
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

## SCHEMA-PriceOverride

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** 분기형 ([PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) / [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch)) · **제약:** 정확 1분기: [PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) 참조 [PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) / [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch) 참조 [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `분기 1` | 정확 하나 선택 | 조건부 | [PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) | 참조 [PriceEdit](DB-JSON-02-RB03.md#schema-priceedit) | `{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}}` |
| `분기 2` | 정확 하나 선택 | 조건부 | [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch) | 참조 [PricePatch](DB-JSON-02-RB03.md#schema-pricepatch) | `{"presence":"PATCH","basis_guard":{"currency":"KRW","basis":"PACKAGE"},"fields":{"amount":{"presence":"VALUE","value":0}}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "presence": "VALUE",
  "value": {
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
  "oneOf": [
    {
      "$ref": "#/$defs/PriceEdit"
    },
    {
      "$ref": "#/$defs/PricePatch"
    }
  ]
}
```

</details>

## SCHEMA-PriceEdit

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** 분기형 (object) · **제약:** 정확 1분기: presence=`VALUE`, value=[Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) 참조 [Catalog_price](DB-JSON-01-RB03.md#schema-catalog_price) / presence=`CLEAR`, value 없음

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `분기 1` | 정확 하나 선택 | 조건부 | object | 필수 키 `presence`, `value`; 정의 외 키 금지; 키 `presence`, `value` | `{"presence":"VALUE","value":{"amount":200000,"currency":"KRW","basis":"PACKAGE","sessions":4,"minutes_per_session":60}}` |
| `분기 2` | 정확 하나 선택 | 조건부 | object | 필수 키 `presence`; 정의 외 키 금지; 키 `presence` | `{"presence":"CLEAR"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "presence": "VALUE",
  "value": {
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
}
```

</details>

## SCHEMA-PricePatch

Stored override only; apply to exact next-lower resolved price with matching currency and basis; mismatch/unresolved is an issue, never fallback or infer units. U09 evaluate exact immediately lower resolved VALUE, match both explicit currency and supported basis, never silently inherit lower scope on mismatch; only listed subfields change; partial input may be stored but unresolved applicable price cannot be treated as complete or converted.

**형식:** object · **제약:** 필수 키 `presence`, `basis_guard`, `fields`; 정의 외 키 금지; 키 `presence`, `basis_guard`, `fields`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `presence` | 값의 존재 여부(VALUE/CLEAR 구별) (키 의미 요약) | 필수 | string | 고정 `PATCH` | `"PATCH"` |
| `basis_guard` | 원본 별도 설명 없음 — basis_guard / 아래 활성 구조 참조 | 필수 | object | 필수 키 `currency`, `basis`; 정의 외 키 금지; 키 `currency`, `basis` | `{"currency":"KRW","basis":"PACKAGE"}` |
| `fields` | 원본 별도 설명 없음 — fields / 아래 활성 구조 참조 | 필수 | [PriceSubfieldPatch](DB-JSON-03-RB03.md#schema-pricesubfieldpatch) | 참조 [PriceSubfieldPatch](DB-JSON-03-RB03.md#schema-pricesubfieldpatch) | `{"amount":{"presence":"VALUE","value":0}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "presence": "PATCH",
  "basis_guard": {
    "currency": "KRW",
    "basis": "PACKAGE"
  },
  "fields": {
    "amount": {
      "presence": "VALUE",
      "value": 0
    }
  }
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "presence": {
      "const": "PATCH"
    },
    "basis_guard": {
      "type": "object",
      "properties": {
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
            "PER_HOUR"
          ]
        }
      },
      "required": [
        "currency",
        "basis"
      ],
      "additionalProperties": false
    },
    "fields": {
      "$ref": "#/$defs/PriceSubfieldPatch"
    }
  },
  "required": [
    "presence",
    "basis_guard",
    "fields"
  ],
  "additionalProperties": false,
  "description": "Stored override only; apply to exact next-lower resolved price with matching currency and basis; mismatch/unresolved is an issue, never fallback or infer units. U09 evaluate exact immediately lower resolved VALUE, match both explicit currency and supported basis, never silently inherit lower scope on mismatch; only listed subfields change; partial input may be stored but unresolved applicable price cannot be treated as complete or converted."
}
```

</details>
