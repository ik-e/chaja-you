# API 명세서 — OpenAPI V17.5

멘토 제공 RESTful API Sample의 Description / Request / Response (Success, Errors) 형식을 적용한 읽기용 명세. [OpenAPI 정본](../api/openapi-v17.5.json)이 우선한다. FILE-01 적용. 내부 시퀀스 및 구현 설계는 별도 문서 대상이다. 예시나 오류 코드를 임의 생성하지 않는다.

## API 목록

| ID | 기능 | Method | URL |
|---|---|---|---|
| A01 | Google 로그인 | POST | `/auth/google` |
| A02 | 계정 조회 | GET | `/account` |
| A03 | 계정 탈퇴 | DELETE | `/account` |
| A04 | 로그아웃 | DELETE | `/auth/session` |
| L01 | 레슨 생성 | POST | `/lessons` |
| L02 | 레슨 목록 조회 | GET | `/lessons` |
| L03 | 레슨 상세 조회 | GET | `/lessons/{lesson_id}` |
| L06 | 레슨 삭제 | DELETE | `/lessons/{lesson_id}` |
| L04 | 초안 저장 | PUT | `/lessons/{lesson_id}/draft` |
| L07 | 초안 삭제 | DELETE | `/lessons/{lesson_id}/draft` |
| L05 | 최신본 저장 | PUT | `/lessons/{lesson_id}/latest` |
| P01 | 플랫폼 조회 | GET | `/platforms` |
| W01 | 외부 작업 준비 | POST | `/preparations` |
| W02 | 외부 대상 관측 | POST | `/external-targets/observe` |
| W03 | 외부 작업 실행 | POST | `/executions` |
| W04 | 작업 조회 | GET | `/works/{work_id}` |
| I01 | 외부 정보 가져오기 | POST | `/imports` |
| A05 | 계정 설정 변경 | PATCH | `/account/settings` |
| F01 | 자료 업로드 준비 | POST | `/materials/uploads` |
| F02 | 자료 조회 | GET | `/materials/{file_id}` |

## 1. Google 로그인 (A01)

- Description: Google 로그인

### 1.1 Request

- URL: `/auth/google`
- Method: `POST`
- Authorization: 서비스 세션 불필요 (별도 요청 검증은 Parameters 참조)
- ContentType: application/x-www-form-urlencoded
- Parameters:
  - `g_csrf_token` (cookie, string, Required):  {"type":"string"}

**Request Body — application/x-www-form-urlencoded (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| credential | string | Required | {} |
| g_csrf_token | string | Required | {} |
| client_id | string | Optional | {} |

- 추가 필드: 허용 (`additionalProperties: true`). Google이 함께 보내는 정의되지 않은 필드는 무시한다.
- 예시: 정본에 명시된 예시 없음.


### 1.2 Response

**Success**

- HTTP Status: 303 — Redirect to / on success or fixed /login?error=allowlisted code on failure; success sets 24h session and CSRF cookies
  - Header `Location`:  (string)
  - Header `Set-Cookie`:  (string)

**Errors**

## 2. 계정 조회 (A02)

- Description: 계정 조회

### 2.1 Request

- URL: `/account`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

### 2.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["settings"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "settings": {
          "$ref": "#/components/schemas/AccountSettings"
        }
      },
      "required": [
        "settings"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 3. 계정 탈퇴 (A03)

- Description: Logical retirement; expire cookies; external posts unchanged.

### 3.1 Request

- URL: `/account`
- Method: `DELETE`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

### 3.2 Response

**Success**

- HTTP Status: 200 — Success
  - Header `Set-Cookie`: Expire session and CSRF cookies (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 4. 로그아웃 (A04)

- Description: Same-origin expired/invalid session cleanup exception; expire cookies. Missing/expired/invalid session exception requires trusted Origin; valid session requires CSRF.

### 4.1 Request

- URL: `/auth/session`
- Method: `DELETE`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token` 또는 
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

### 4.2 Response

**Success**

- HTTP Status: 200 — Success
  - Header `Set-Cookie`: Expire session and CSRF cookies (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 5. 레슨 생성 (L01)

- Description:  FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

### 5.1 Request

- URL: `/lessons`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: [Create](#schema-create)

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| snapshot_type | string | Required | {"enum":["draft","latest"]} |
| content | [Content](#schema-content) | Required | {} |
| materials | [DB_Lesson_Materials](#schema-db_lesson_materials) | Required | {} |

- 예시: 정본에 명시된 예시 없음.


### 5.2 Response

**Success**

- HTTP Status: 201 — Success
  - Header `Location`:  (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["lesson_id"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "lesson_id": {
          "type": "string",
          "format": "uuid"
        }
      },
      "required": [
        "lesson_id"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 6. 레슨 목록 조회 (L02)

- Description: 레슨 목록 조회

### 6.1 Request

- URL: `/lessons`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

### 6.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | array of [LessonSummary](#schema-lessonsummary) | Required | {"minItems":0} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/LessonSummary"
      },
      "minItems": 0
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 7. 레슨 상세 조회 (L03)

- Description: 레슨 상세 조회

### 7.1 Request

- URL: `/lessons/{lesson_id}`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, Required):  {"type":"string","format":"uuid"}

### 7.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | [Lesson](#schema-lesson) | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "$ref": "#/components/schemas/Lesson"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 8. 레슨 삭제 (L06)

- Description: 레슨 삭제

### 8.1 Request

- URL: `/lessons/{lesson_id}`
- Method: `DELETE`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, Required):  {"type":"string","format":"uuid"}

### 8.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 9. 초안 저장 (L04)

- Description:  FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

### 9.1 Request

- URL: `/lessons/{lesson_id}/draft`
- Method: `PUT`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - `lesson_id` (path, string, Required):  {"type":"string","format":"uuid"}

**Request Body — application/json (Required)**

- Schema: [Save](#schema-save)

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| content | [Content](#schema-content) | Required | {} |
| materials | [DB_Lesson_Materials](#schema-db_lesson_materials) | Required | {} |

- 예시: 정본에 명시된 예시 없음.


### 9.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 10. 초안 삭제 (L07)

- Description: Absent draft no-op; last snapshot conflict.

### 10.1 Request

- URL: `/lessons/{lesson_id}/draft`
- Method: `DELETE`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, Required):  {"type":"string","format":"uuid"}

### 10.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 11. 최신본 저장 (L05)

- Description: Nonempty semantic latest; selected snapshot material pointers only. FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

### 11.1 Request

- URL: `/lessons/{lesson_id}/latest`
- Method: `PUT`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - `lesson_id` (path, string, Required):  {"type":"string","format":"uuid"}

**Request Body — application/json (Required)**

- Schema: [LatestSave](#schema-latestsave)

- 예시: 정본에 명시된 예시 없음.


### 11.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 12. 플랫폼 조회 (P01)

- Description: 플랫폼 조회

### 12.1 Request

- URL: `/platforms`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

### 12.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | array of [Platform](#schema-platform) | Required | {"minItems":0} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/Platform"
      },
      "minItems": 0
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 13. 외부 작업 준비 (W01)

- Description: Preparation ID iff any executable; DELETE inputs empty; required missing or blocking error prevents execution. Server validates operation-specific target and DELETE empty inputs; errors array contains blocking errors only. Server validates response against request operation: CREATE no target_url, CREATE/DELETE changes empty, executable UPDATE/DELETE exact target_url required. Bind target and changes to approval; reapprove if changed.

### 13.1 Request

- URL: `/preparations`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| operation | string | Required | {"enum":["CREATE","UPDATE","DELETE"]} |
| targets | array of [Target](#schema-target) | Required | {"minItems":1,"uniqueItems":true} |

- 예시: 정본에 명시된 예시 없음.


### 13.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | [Preparation](#schema-preparation) | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "$ref": "#/components/schemas/Preparation"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 14. 외부 대상 관측 (W02)

- Description: Omitted lesson_id selects platform list; null forbidden. Overlapping scopes retain per-request results.

### 14.1 Request

- URL: `/external-targets/observe`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| targets | array of object | Required | {"minItems":1,"uniqueItems":true} |

- 예시: 정본에 명시된 예시 없음.


### 14.2 Response

**Success**

- HTTP Status: 202 — Success
  - Header `Location`:  (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["work_id"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "work_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "work_id"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 15. 외부 작업 실행 (W03)

- Description: Identical selection returns existing work; changed basis/selection conflict; no automatic external write retry.

### 15.1 Request

- URL: `/executions`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| preparation_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| targets | array of [Target](#schema-target) | Required | {"minItems":1,"uniqueItems":true} |

- 예시: 정본에 명시된 예시 없음.


### 15.2 Response

**Success**

- HTTP Status: 202 — Success
  - Header `Location`:  (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["work_id"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "work_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "work_id"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 16. 작업 조회 (W04)

- Description: Ended requires exact one-to-one match with accepted goal identities; missing, duplicate, extra or mismatched results return 503. GET does not recover or execute.

### 16.1 Request

- URL: `/works/{work_id}`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - `work_id` (path, integer, Required):  {"type":"integer","minimum":1,"maximum":9007199254740991}

### 16.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | [Work](#schema-work) | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "$ref": "#/components/schemas/Work"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 17. 외부 정보 가져오기 (I01)

- Description: Confirmed unlinked READ selection only; duplicate platform/url or destination/platform rejected; null creates applied-only lesson. Same owned source READ work_id and normalized full target/destination set returns original 202 and Location regardless of phase, before current link checks. Serialize acceptance per account; unknown lookup/commit 503 without new work; conflicting active or linked targets 409; composite duplicates 422. Different destination never returns original ID.

### 17.1 Request

- URL: `/imports`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| work_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| targets | array of object | Required | {"minItems":1,"uniqueItems":true} |

- 예시: 정본에 명시된 예시 없음.


### 17.2 Response

**Success**

- HTTP Status: 202 — Success
  - Header `Location`:  (string)

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["work_id"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "work_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "work_id"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 409 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 422 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 18. 계정 설정 변경 (A05)

- Description: Update explicit background access consent; withdrawal fences background access and durably schedules profile purge. Origin required.

### 18.1 Request

- URL: `/account/settings`
- Method: `PATCH`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: [AccountSettings](#schema-accountsettings)

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| background_access | boolean | Required | {} |

- 예시: 정본에 명시된 예시 없음.


### 18.2 Response

**Success**

- HTTP Status: 200 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["settings"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "settings": {
          "$ref": "#/components/schemas/AccountSettings"
        }
      },
      "required": [
        "settings"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 19. 자료 업로드 준비 (F01)

- Description: Issue owner-scoped staging upload grant. Origin required. Does not confirm upload.

### 19.1 Request

- URL: `/materials/uploads`
- Method: `POST`
- Authorization: cookie `session` + cookie `XSRF-TOKEN` + header `X-CSRF-Token`
- ContentType: application/json
- Parameters:
  - 없음

**Request Body — application/json (Required)**

- Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| size_bytes | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| media_type | string | Required | {"minLength":1} |
| sha256 | string | Required | {"pattern":"^[A-Za-z0-9+/]{43}=$"} |

- 예시: 정본에 명시된 예시 없음.


### 19.2 Response

**Success**

- HTTP Status: 201 — Success

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | object | Required | {"required":["file_id","url","upload"],"additionalProperties":false} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "object",
      "properties": {
        "file_id": {
          "type": "string",
          "format": "uuid"
        },
        "url": {
          "type": "string",
          "format": "uri",
          "pattern": "^https://"
        },
        "upload": {
          "type": "object",
          "properties": {
            "url": {
              "type": "string",
              "format": "uri",
              "pattern": "^https://"
            },
            "fields": {
              "type": "object",
              "additionalProperties": {
                "type": "string"
              }
            },
            "expires_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "url",
            "fields",
            "expires_at"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "file_id",
        "url",
        "upload"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 413 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 415 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 429 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 20. 자료 조회 (F02)

- Description: Only verified final object referenced by active owned lesson; no grant logging.

### 20.1 Request

- URL: `/materials/{file_id}`
- Method: `GET`
- Authorization: cookie `session`
- ContentType: 요청 본문 없음
- Parameters:
  - `file_id` (path, string, Required):  {"type":"string","format":"uuid"}

### 20.2 Response

**Success**

- HTTP Status: 303 — Temporary authorized read redirect
  - Header `Location`:  (string)
  - Header `Cache-Control`:  (string)

**Errors**

- HTTP Status: 400 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 401 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 403 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 404 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 500 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

- HTTP Status: 503 — Error

  ContentType: application/json; Schema: object

| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |
| data | null | Required | {} |

- 예시: 정본에 명시된 예시 없음.

<details><summary>응답 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    },
    "data": {
      "type": "null"
    }
  },
  "required": [
    "code",
    "message",
    "data"
  ],
  "additionalProperties": false
}
```

</details>

## 공통 데이터 타입

중첩 필드와 정확한 제약은 아래 스키마 및 정본을 참조한다.

<a id="schema-db_lesson_credential"></a>
### DB_Lesson_Credential


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| type | string | Required | {"minLength":1,"pattern":"\\S"} |
| description | string | Required | {"minLength":1,"pattern":"\\S"} |
| start_month | string | Optional | {"pattern":"^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$"} |
| end_month | string | Optional | {"pattern":"^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$"} |
| ongoing | boolean | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "type": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "start_month": {
      "type": "string",
      "pattern": "^(?!0000)[0-9]{4}-(0[1-9]|1[0-2])$"
    },
    "end_month": {
      "type": "string",
      "pattern": "^(?!0000)[0-9]{4}-(0[1-9]|1[0-2])$"
    },
    "ongoing": {
      "type": "boolean"
    }
  },
  "required": [
    "type",
    "description"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_contact"></a>
### DB_Lesson_Contact


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| type | string | Required | {"enum":["PHONE","FAX"]} |
| value | string | Required | {"minLength":1,"pattern":"\\S"} |
| public | boolean | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "type": {
      "type": "string",
      "enum": [
        "PHONE",
        "FAX"
      ]
    },
    "value": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "public": {
      "type": "boolean"
    }
  },
  "required": [
    "type",
    "value"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_profile"></a>
### DB_Lesson_Profile


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| description | string | Optional | {"minLength":1,"pattern":"\\S"} |
| summary | string | Optional | {"minLength":1,"pattern":"\\S"} |
| credentials | array of [DB_Lesson_Credential](#schema-db_lesson_credential) | Optional | {} |
| contacts | array of [DB_Lesson_Contact](#schema-db_lesson_contact) | Optional | {"uniqueItems":true} |
| activity_name | string | Optional | {"minLength":1,"pattern":"\\S"} |
| headline | string | Optional | {"minLength":1,"pattern":"\\S"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "summary": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "credentials": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Credential"
      }
    },
    "contacts": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Contact"
      },
      "uniqueItems": true
    },
    "activity_name": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "headline": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_item"></a>
### DB_Lesson_Item


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| title | string | Optional | {"minLength":1,"pattern":"\\S"} |
| description | string | Optional | {"minLength":1,"pattern":"\\S"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1
}
```

</details>

<a id="schema-db_lesson_curriculum"></a>
### DB_Lesson_Curriculum


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| items | array of [DB_Lesson_Item](#schema-db_lesson_item) | Optional | {} |
| stages | array of [DB_Lesson_CurriculumGroup](#schema-db_lesson_curriculumgroup) | Optional | {} |
| classes | array of [DB_Lesson_CurriculumGroup](#schema-db_lesson_curriculumgroup) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Item"
      }
    },
    "stages": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_CurriculumGroup"
      }
    },
    "classes": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_CurriculumGroup"
      }
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1
}
```

</details>

<a id="schema-db_lesson_participants"></a>
### DB_Lesson_Participants


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| description | string | Optional | {"minLength":1,"pattern":"\\S"} |
| min | integer | Optional | {"minimum":1,"maximum":9007199254740991} |
| max | anyOf | Optional | {"anyOf":[{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}]} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "min": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "max": {
      "anyOf": [
        {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        {
          "type": "null"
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

<a id="schema-db_lesson_location"></a>
### DB_Lesson_Location


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| mode | string | Optional | {"enum":["ONLINE","IN_PERSON"]} |
| venue_type | string | Optional | {"enum":["INSTRUCTOR_SITE","PARTICIPANT_SITE","OTHER_SITE"]} |
| region | string | Optional | {"minLength":1,"pattern":"\\S"} |
| address | string | Optional | {"minLength":1,"pattern":"\\S"} |
| negotiable | boolean | Optional | {} |
| address_visibility | string | Optional | {"enum":["HIDDEN","REGION_ONLY","FULL_ADDRESS"]} |
| online_meeting_place | string | Optional | Explicit publicly shareable online meeting service or place; never private joining credentials. {"minLength":1,"pattern":"\\S"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "mode": {
      "type": "string",
      "enum": [
        "ONLINE",
        "IN_PERSON"
      ]
    },
    "venue_type": {
      "type": "string",
      "enum": [
        "INSTRUCTOR_SITE",
        "PARTICIPANT_SITE",
        "OTHER_SITE"
      ]
    },
    "region": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "address": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "negotiable": {
      "type": "boolean"
    },
    "address_visibility": {
      "type": "string",
      "enum": [
        "HIDDEN",
        "REGION_ONLY",
        "FULL_ADDRESS"
      ]
    },
    "online_meeting_place": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S",
      "description": "Explicit publicly shareable online meeting service or place; never private joining credentials."
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1,
  "allOf": [
    {
      "if": {
        "required": [
          "venue_type"
        ]
      },
      "then": {
        "required": [
          "mode"
        ],
        "properties": {
          "mode": {
            "const": "IN_PERSON"
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "online_meeting_place"
        ]
      },
      "then": {
        "required": [
          "mode"
        ],
        "properties": {
          "mode": {
            "const": "ONLINE"
          }
        }
      }
    }
  ]
}
```

</details>

<a id="schema-db_lesson_slot"></a>
### DB_Lesson_Slot


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| day | string | Required | {"enum":["MON","TUE","WED","THU","FRI","SAT","SUN"]} |
| start | string | Required | {"pattern":"^([01][0-9]\|2[0-3]):[0-5][0-9]$"} |
| end | string | Required | {"pattern":"^(([01][0-9]\|2[0-3]):[0-5][0-9]\|24:00)$"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "day": {
      "type": "string",
      "enum": [
        "MON",
        "TUE",
        "WED",
        "THU",
        "FRI",
        "SAT",
        "SUN"
      ]
    },
    "start": {
      "type": "string",
      "pattern": "^([01][0-9]|2[0-3]):[0-5][0-9]$"
    },
    "end": {
      "type": "string",
      "pattern": "^(([01][0-9]|2[0-3]):[0-5][0-9]|24:00)$"
    }
  },
  "required": [
    "day",
    "start",
    "end"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_schedule"></a>
### DB_Lesson_Schedule


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| location | [DB_Lesson_Location](#schema-db_lesson_location) | Optional | {} |
| available_times | array of [DB_Lesson_Slot](#schema-db_lesson_slot) | Optional | Recurring weekly teaching windows; not actual dated appointments. {"uniqueItems":true} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "location": {
      "$ref": "#/components/schemas/DB_Lesson_Location"
    },
    "available_times": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Slot"
      },
      "uniqueItems": true,
      "description": "Recurring weekly teaching windows; not actual dated appointments."
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1
}
```

</details>

<a id="schema-db_lesson_pricing"></a>
### DB_Lesson_Pricing


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| minutes_per_class | integer | Optional | {"minimum":1,"maximum":9007199254740991} |
| class_count | anyOf | Optional | Positive total count; null means explicitly undecided; omitted means not yet known. {"anyOf":[{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}]} |
| amount | integer | Optional | Confirmed integer KRW amount paired with price_time_unit. {"minimum":0,"maximum":9007199254740991} |
| tax_included | boolean | Optional | {} |
| price_time_unit | string | Optional | Whole selected offer / one class / 60 minutes. {"enum":["TOTAL","PER_CLASS","PER_HOUR"]} |
| price_group_scope | string | Optional | {"enum":["PER_PERSON","PER_GROUP"]} |
| note | string | Optional | {"minLength":1,"pattern":"\\S"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "minutes_per_class": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "class_count": {
      "anyOf": [
        {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        {
          "type": "null"
        }
      ],
      "description": "Positive total count; null means explicitly undecided; omitted means not yet known."
    },
    "amount": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991,
      "description": "Confirmed integer KRW amount paired with price_time_unit."
    },
    "tax_included": {
      "type": "boolean"
    },
    "price_time_unit": {
      "type": "string",
      "enum": [
        "TOTAL",
        "PER_CLASS",
        "PER_HOUR"
      ],
      "description": "Whole selected offer / one class / 60 minutes."
    },
    "price_group_scope": {
      "type": "string",
      "enum": [
        "PER_PERSON",
        "PER_GROUP"
      ]
    },
    "note": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1,
  "allOf": [
    {
      "if": {
        "required": [
          "amount"
        ]
      },
      "then": {
        "required": [
          "price_time_unit"
        ]
      }
    },
    {
      "if": {
        "required": [
          "price_time_unit"
        ]
      },
      "then": {
        "required": [
          "amount"
        ]
      }
    }
  ]
}
```

</details>

<a id="schema-db_lesson_package"></a>
### DB_Lesson_Package


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| title | string | Optional | {"minLength":1,"pattern":"\\S"} |
| description | string | Optional | {"minLength":1,"pattern":"\\S"} |
| curriculum | [DB_Lesson_Curriculum](#schema-db_lesson_curriculum) | Optional | {} |
| participants | [DB_Lesson_Participants](#schema-db_lesson_participants) | Optional | {} |
| schedule | array of [DB_Lesson_Schedule](#schema-db_lesson_schedule) | Optional | {} |
| preparations | array of string | Optional | {"uniqueItems":true} |
| pricing | [DB_Lesson_Pricing](#schema-db_lesson_pricing) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "curriculum": {
      "$ref": "#/components/schemas/DB_Lesson_Curriculum"
    },
    "participants": {
      "$ref": "#/components/schemas/DB_Lesson_Participants"
    },
    "schedule": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Schedule"
      }
    },
    "preparations": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1,
        "pattern": "\\S"
      },
      "uniqueItems": true
    },
    "pricing": {
      "$ref": "#/components/schemas/DB_Lesson_Pricing"
    }
  },
  "required": [],
  "additionalProperties": false,
  "minProperties": 1
}
```

</details>

<a id="schema-db_lesson_lesson"></a>
### DB_Lesson_Lesson


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| title | string | Optional | {"minLength":1,"pattern":"\\S"} |
| description | string | Optional | {"minLength":1,"pattern":"\\S"} |
| summary | string | Optional | {"minLength":1,"pattern":"\\S"} |
| keywords | array of string | Optional | {"uniqueItems":true} |
| packages | array of [DB_Lesson_Package](#schema-db_lesson_package) | Optional | {} |
| faq | array of object | Optional | {} |
| notice | string | Optional | {"minLength":1,"pattern":"\\S"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "summary": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "keywords": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1,
        "pattern": "\\S"
      },
      "uniqueItems": true
    },
    "packages": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_Package"
      }
    },
    "faq": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "question": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          },
          "answer": {
            "type": "string",
            "minLength": 1,
            "pattern": "\\S"
          }
        },
        "required": [
          "question",
          "answer"
        ],
        "additionalProperties": false
      }
    },
    "notice": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_content"></a>
### DB_Lesson_Content


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| profile | [DB_Lesson_Profile](#schema-db_lesson_profile) | Optional | {} |
| lesson | [DB_Lesson_Lesson](#schema-db_lesson_lesson) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "profile": {
      "$ref": "#/components/schemas/DB_Lesson_Profile"
    },
    "lesson": {
      "$ref": "#/components/schemas/DB_Lesson_Lesson"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_applied"></a>
### DB_Lesson_Applied


<details><summary>정확한 스키마</summary>

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "platform_id": {
        "type": "integer",
        "minimum": 1,
        "maximum": 9007199254740991
      },
      "url": {
        "type": "string",
        "pattern": "^https?://[^\\s/?#@%{}\\\\]+([/?][^\\s#{}\\\\]*)?$"
      },
      "record_id": {
        "type": "integer",
        "minimum": 1,
        "maximum": 9007199254740991
      },
      "content": {
        "$ref": "#/components/schemas/DB_Lesson_Content"
      }
    },
    "required": [
      "platform_id",
      "url",
      "record_id",
      "content"
    ],
    "additionalProperties": false
  },
  "minItems": 1,
  "uniqueItems": true,
  "description": "Unique platform_id + exact listing URL; semantic gate. record_id meaning pending API."
}
```

</details>

<a id="schema-db_lesson_materials"></a>
### DB_Lesson_Materials


<details><summary>정확한 스키마</summary>

```json
{
  "type": "array",
  "uniqueItems": true,
  "items": {
    "type": "object",
    "properties": {
      "url": {
        "type": "string",
        "pattern": "^https?://[^\\s/?#@%{}\\\\]+([/?#][^\\s{}\\\\]*)?$"
      },
      "targets": {
        "type": "array",
        "uniqueItems": true,
        "items": {
          "$ref": "#/components/schemas/DB_Lesson_MaterialTarget"
        }
      }
    },
    "required": [
      "url",
      "targets"
    ],
    "additionalProperties": false
  },
  "description": "Owned or external URL, unique by URL; ownership verified independently; never delete external original. Resolve exact object pointers; rebase atomically on array changes."
}
```

</details>

<a id="schema-db_lesson_curriculumgroup"></a>
### DB_Lesson_CurriculumGroup


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| title | string | Optional | {"minLength":1,"pattern":"\\S"} |
| item_indices | array of integer | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "minLength": 1,
      "pattern": "\\S"
    },
    "item_indices": {
      "type": "array",
      "items": {
        "type": "integer",
        "minimum": 0,
        "maximum": 9007199254740991
      }
    }
  },
  "required": [
    "item_indices"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_lesson_materialtarget"></a>
### DB_Lesson_MaterialTarget


<details><summary>정확한 스키마</summary>

```json
{
  "type": "string",
  "pattern": "^/(draft|latest|applied/(0|[1-9][0-9]*)/content)/(profile|lesson)(/([^~/]|~[01])*)*$"
}
```

</details>

<a id="schema-db_content"></a>
### DB_Content


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| profile | [DB_Lesson_Profile](#schema-db_lesson_profile) | Optional | {} |
| lesson | [DB_Lesson_Lesson](#schema-db_lesson_lesson) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```

</details>

<a id="schema-db_applied"></a>
### DB_Applied


<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Applied"
}
```

</details>

<a id="schema-db_materials"></a>
### DB_Materials


<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Materials"
}
```

</details>

<a id="schema-db_platformreference"></a>
### DB_PlatformReference


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| version | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| pages | [DB_ReferencePages](#schema-db_referencepages) | Required | {} |
| session_policy | [DB_SessionPolicy](#schema-db_sessionpolicy) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "version": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "pages": {
      "$ref": "#/components/schemas/DB_ReferencePages"
    },
    "session_policy": {
      "$ref": "#/components/schemas/DB_SessionPolicy"
    }
  },
  "required": [
    "version",
    "pages"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_reference_locator"></a>
### DB_Reference_locator


<details><summary>정확한 스키마</summary>

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "fixed": {
          "type": "string",
          "pattern": "^(css|xpath|text|label|placeholder|role|dialog)=.+$"
        }
      },
      "required": [
        "fixed"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "pattern": {
          "type": "string",
          "pattern": "^(css|xpath|text|label|placeholder|role|dialog)=.+$"
        }
      },
      "required": [
        "pattern"
      ],
      "additionalProperties": false
    }
  ]
}
```

</details>

<a id="schema-db_reference_target"></a>
### DB_Reference_target


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| page_url | string | Optional | {"pattern":"^https?://[^\\s]+$"} |
| locator | string | Required | {"pattern":"^(css\|xpath\|text\|label\|placeholder\|role\|dialog)=.+$"} |
| property | 복합 | Required | {"enum":["text","value","checked","visible","enabled","exists","count","attribute"]} |
| attribute | string | Optional | {"minLength":1} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "page_url": {
      "type": "string",
      "pattern": "^https?://[^\\s]+$"
    },
    "locator": {
      "type": "string",
      "pattern": "^(css|xpath|text|label|placeholder|role|dialog)=.+$"
    },
    "property": {
      "enum": [
        "text",
        "value",
        "checked",
        "visible",
        "enabled",
        "exists",
        "count",
        "attribute"
      ]
    },
    "attribute": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "locator",
    "property"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "property": {
            "const": "attribute"
          }
        }
      },
      "then": {
        "required": [
          "attribute"
        ]
      },
      "else": {
        "not": {
          "required": [
            "attribute"
          ]
        }
      }
    }
  ]
}
```

</details>

<a id="schema-db_reference_expectation"></a>
### DB_Reference_expectation


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| target | [DB_Reference_target](#schema-db_reference_target) | Required | {} |
| expected | string / number / boolean / null | Required | {} |
| op | 복합 | Optional | {"enum":["lt","gte"]} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "target": {
      "$ref": "#/components/schemas/DB_Reference_target"
    },
    "expected": {
      "type": [
        "string",
        "number",
        "boolean",
        "null"
      ]
    },
    "op": {
      "enum": [
        "lt",
        "gte"
      ]
    }
  },
  "required": [
    "target",
    "expected"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "enum": [
                  "checked",
                  "visible",
                  "enabled",
                  "exists"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "expected": {
            "type": "boolean"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "enum": [
                  "count"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "expected": {
            "type": "integer",
            "minimum": 0
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "enum": [
                  "text"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "expected": {
            "type": "string"
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "enum": [
                  "attribute"
                ]
              }
            }
          }
        }
      },
      "then": {
        "properties": {
          "expected": {
            "type": [
              "string",
              "null"
            ]
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "op"
        ]
      },
      "then": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "const": "count"
              }
            }
          },
          "expected": {
            "type": "integer",
            "minimum": 0
          }
        }
      }
    }
  ]
}
```

</details>

<a id="schema-db_reference_choices"></a>
### DB_Reference_choices


<details><summary>정확한 스키마</summary>

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "values": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "label": {
                "type": "string",
                "minLength": 1
              },
              "value": {
                "type": [
                  "string",
                  "number",
                  "boolean"
                ]
              }
            },
            "required": [],
            "additionalProperties": false,
            "anyOf": [
              {
                "required": [
                  "label"
                ]
              },
              {
                "required": [
                  "value"
                ]
              }
            ]
          },
          "minItems": 1,
          "uniqueItems": true
        }
      },
      "required": [
        "values"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "from": {
          "$ref": "#/components/schemas/DB_Reference_target"
        }
      },
      "required": [
        "from"
      ],
      "additionalProperties": false
    }
  ]
}
```

</details>

<a id="schema-db_reference_constraint"></a>
### DB_Reference_constraint


<details><summary>정확한 스키마</summary>

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "value_required"
        },
        "value": {
          "type": "boolean"
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "string_length"
        },
        "value": {
          "type": "object",
          "properties": {
            "min": {
              "type": "integer",
              "minimum": 0
            },
            "max": {
              "type": "integer",
              "minimum": 0
            },
            "exclude_html_tags": {
              "const": true
            }
          },
          "required": [],
          "additionalProperties": false,
          "anyOf": [
            {
              "required": [
                "min"
              ]
            },
            {
              "required": [
                "max"
              ]
            }
          ]
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "number_limits"
        },
        "value": {
          "type": "object",
          "properties": {
            "min": {
              "type": "number"
            },
            "max": {
              "type": "number"
            },
            "unit": {
              "type": "string",
              "minLength": 1
            },
            "step": {
              "type": "number",
              "exclusiveMinimum": 0
            },
            "base": {
              "type": "number"
            }
          },
          "required": [],
          "additionalProperties": false,
          "anyOf": [
            {
              "required": [
                "min"
              ]
            },
            {
              "required": [
                "max"
              ]
            },
            {
              "required": [
                "step"
              ]
            }
          ],
          "dependentRequired": {
            "base": [
              "step"
            ]
          }
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "array_count"
        },
        "value": {
          "type": "object",
          "properties": {
            "min": {
              "type": "integer",
              "minimum": 0
            },
            "max": {
              "type": "integer",
              "minimum": 0
            }
          },
          "required": [],
          "additionalProperties": false,
          "anyOf": [
            {
              "required": [
                "min"
              ]
            },
            {
              "required": [
                "max"
              ]
            }
          ]
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "value_choices"
        },
        "value": {
          "$ref": "#/components/schemas/DB_Reference_choices"
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "string_format"
        },
        "value": {
          "type": "string",
          "minLength": 1
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "string_allowed"
        },
        "value": {
          "type": "object",
          "properties": {
            "scope": {
              "enum": [
                "all_characters",
                "punctuation"
              ]
            },
            "values": {
              "type": "array",
              "items": {
                "type": "string",
                "minLength": 1,
                "maxLength": 1
              },
              "minItems": 1,
              "uniqueItems": true
            }
          },
          "required": [
            "scope",
            "values"
          ],
          "additionalProperties": false
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "string_forbidden"
        },
        "value": {
          "type": "object",
          "properties": {
            "match": {
              "enum": [
                "contains",
                "prefix"
              ]
            },
            "values": {
              "type": "array",
              "items": {
                "type": "string",
                "minLength": 1
              },
              "minItems": 1,
              "uniqueItems": true
            }
          },
          "required": [
            "match",
            "values"
          ],
          "additionalProperties": false
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "file_formats"
        },
        "value": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1
          },
          "minItems": 1
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "file_size"
        },
        "value": {
          "type": "object",
          "properties": {
            "each_max": {
              "type": "number",
              "exclusiveMinimum": 0
            },
            "total_max": {
              "type": "number",
              "exclusiveMinimum": 0
            },
            "unit": {
              "enum": [
                "B",
                "KB",
                "MB",
                "GB",
                "KiB",
                "MiB",
                "GiB"
              ]
            }
          },
          "required": [
            "unit"
          ],
          "additionalProperties": false,
          "anyOf": [
            {
              "required": [
                "each_max"
              ]
            },
            {
              "required": [
                "total_max"
              ]
            }
          ]
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "kind": {
          "const": "file_dimensions"
        },
        "value": {
          "type": "object",
          "properties": {
            "width": {
              "type": "object",
              "properties": {
                "min": {
                  "type": "integer",
                  "minimum": 0
                },
                "max": {
                  "type": "integer",
                  "minimum": 0
                }
              },
              "required": [],
              "additionalProperties": false,
              "anyOf": [
                {
                  "required": [
                    "min"
                  ]
                },
                {
                  "required": [
                    "max"
                  ]
                }
              ]
            },
            "height": {
              "type": "object",
              "properties": {
                "min": {
                  "type": "integer",
                  "minimum": 0
                },
                "max": {
                  "type": "integer",
                  "minimum": 0
                }
              },
              "required": [],
              "additionalProperties": false,
              "anyOf": [
                {
                  "required": [
                    "min"
                  ]
                },
                {
                  "required": [
                    "max"
                  ]
                }
              ]
            }
          },
          "required": [],
          "additionalProperties": false,
          "anyOf": [
            {
              "required": [
                "width"
              ]
            },
            {
              "required": [
                "height"
              ]
            }
          ]
        },
        "when": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_expectation"
              },
              "minItems": 1
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "kind",
        "value"
      ],
      "additionalProperties": false
    }
  ]
}
```

</details>

<a id="schema-db_reference_action"></a>
### DB_Reference_action


<details><summary>정확한 스키마</summary>

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "type": {
          "const": "INPUT"
        },
        "requires": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_expectation"
          },
          "minItems": 1
        },
        "to": {
          "type": "string",
          "pattern": "^https?://[^\\s]+$"
        },
        "tab": {
          "const": "new"
        },
        "changes": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_change"
          },
          "minItems": 1
        },
        "effect": {
          "type": "object",
          "properties": {
            "operation": {
              "enum": [
                "CREATE",
                "UPDATE",
                "DELETE"
              ]
            },
            "target": {
              "type": "string",
              "minLength": 1
            },
            "scope": {
              "type": "string",
              "minLength": 1
            }
          },
          "required": [
            "operation",
            "target"
          ],
          "additionalProperties": false
        },
        "value_type": {
          "anyOf": [
            {
              "enum": [
                "string",
                "integer",
                "number",
                "boolean",
                "file",
                "object",
                "string[]",
                "integer[]",
                "number[]",
                "boolean[]",
                "file[]",
                "object[]"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "constraints": {
          "anyOf": [
            {
              "type": "array",
              "items": {
                "$ref": "#/components/schemas/DB_Reference_constraint"
              },
              "minItems": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "value": {
          "type": [
            "string",
            "number",
            "boolean",
            "null"
          ]
        }
      },
      "required": [
        "type",
        "value_type",
        "constraints"
      ],
      "additionalProperties": false,
      "dependentRequired": {
        "tab": [
          "to"
        ]
      },
      "allOf": [
        {
          "if": {
            "required": [
              "changes"
            ],
            "properties": {
              "changes": {
                "contains": {
                  "required": [
                    "op"
                  ],
                  "properties": {
                    "op": {
                      "const": "delta"
                    }
                  }
                }
              }
            }
          },
          "then": {
            "not": {
              "anyOf": [
                {
                  "required": [
                    "to"
                  ]
                },
                {
                  "required": [
                    "tab"
                  ]
                }
              ]
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "type": {
          "const": "READ"
        },
        "requires": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_expectation"
          },
          "minItems": 1
        },
        "property": {
          "enum": [
            "text",
            "value",
            "checked",
            "visible",
            "enabled",
            "exists",
            "count",
            "attribute"
          ]
        },
        "attribute": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "type",
        "property"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "property": {
                "const": "attribute"
              }
            }
          },
          "then": {
            "required": [
              "attribute"
            ]
          },
          "else": {
            "not": {
              "required": [
                "attribute"
              ]
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "type": {
          "const": "CLICK"
        },
        "requires": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_expectation"
          },
          "minItems": 1
        },
        "to": {
          "type": "string",
          "pattern": "^https?://[^\\s]+$"
        },
        "tab": {
          "const": "new"
        },
        "changes": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_change"
          },
          "minItems": 1
        },
        "effect": {
          "type": "object",
          "properties": {
            "operation": {
              "enum": [
                "CREATE",
                "UPDATE",
                "DELETE"
              ]
            },
            "target": {
              "type": "string",
              "minLength": 1
            },
            "scope": {
              "type": "string",
              "minLength": 1
            }
          },
          "required": [
            "operation",
            "target"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "type"
      ],
      "additionalProperties": false,
      "dependentRequired": {
        "tab": [
          "to"
        ]
      },
      "allOf": [
        {
          "if": {
            "required": [
              "changes"
            ],
            "properties": {
              "changes": {
                "contains": {
                  "required": [
                    "op"
                  ],
                  "properties": {
                    "op": {
                      "const": "delta"
                    }
                  }
                }
              }
            }
          },
          "then": {
            "not": {
              "anyOf": [
                {
                  "required": [
                    "to"
                  ]
                },
                {
                  "required": [
                    "tab"
                  ]
                }
              ]
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "type": {
          "const": "HOVER"
        },
        "requires": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_expectation"
          },
          "minItems": 1
        },
        "to": {
          "type": "string",
          "pattern": "^https?://[^\\s]+$"
        },
        "tab": {
          "const": "new"
        },
        "changes": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_change"
          },
          "minItems": 1
        },
        "effect": {
          "type": "object",
          "properties": {
            "operation": {
              "enum": [
                "CREATE",
                "UPDATE",
                "DELETE"
              ]
            },
            "target": {
              "type": "string",
              "minLength": 1
            },
            "scope": {
              "type": "string",
              "minLength": 1
            }
          },
          "required": [
            "operation",
            "target"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "type"
      ],
      "additionalProperties": false,
      "dependentRequired": {
        "tab": [
          "to"
        ]
      },
      "allOf": [
        {
          "if": {
            "required": [
              "changes"
            ],
            "properties": {
              "changes": {
                "contains": {
                  "required": [
                    "op"
                  ],
                  "properties": {
                    "op": {
                      "const": "delta"
                    }
                  }
                }
              }
            }
          },
          "then": {
            "not": {
              "anyOf": [
                {
                  "required": [
                    "to"
                  ]
                },
                {
                  "required": [
                    "tab"
                  ]
                }
              ]
            }
          }
        }
      ]
    },
    {
      "type": "object",
      "properties": {
        "type": {
          "const": "PRESS"
        },
        "requires": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_expectation"
          },
          "minItems": 1
        },
        "to": {
          "type": "string",
          "pattern": "^https?://[^\\s]+$"
        },
        "tab": {
          "const": "new"
        },
        "changes": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/DB_Reference_change"
          },
          "minItems": 1
        },
        "effect": {
          "type": "object",
          "properties": {
            "operation": {
              "enum": [
                "CREATE",
                "UPDATE",
                "DELETE"
              ]
            },
            "target": {
              "type": "string",
              "minLength": 1
            },
            "scope": {
              "type": "string",
              "minLength": 1
            }
          },
          "required": [
            "operation",
            "target"
          ],
          "additionalProperties": false
        },
        "key": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "type",
        "key"
      ],
      "additionalProperties": false,
      "dependentRequired": {
        "tab": [
          "to"
        ]
      },
      "allOf": [
        {
          "if": {
            "required": [
              "changes"
            ],
            "properties": {
              "changes": {
                "contains": {
                  "required": [
                    "op"
                  ],
                  "properties": {
                    "op": {
                      "const": "delta"
                    }
                  }
                }
              }
            }
          },
          "then": {
            "not": {
              "anyOf": [
                {
                  "required": [
                    "to"
                  ]
                },
                {
                  "required": [
                    "tab"
                  ]
                }
              ]
            }
          }
        }
      ]
    }
  ]
}
```

</details>

<a id="schema-db_reference_item"></a>
### DB_Reference_item


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| locator | [DB_Reference_locator](#schema-db_reference_locator) | Required | {} |
| requires | array of [DB_Reference_expectation](#schema-db_reference_expectation) | Optional | {"minItems":1} |
| actions | array of [DB_Reference_action](#schema-db_reference_action) | Optional | {"minItems":1} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "locator": {
      "$ref": "#/components/schemas/DB_Reference_locator"
    },
    "requires": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Reference_expectation"
      },
      "minItems": 1
    },
    "actions": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Reference_action"
      },
      "minItems": 1
    }
  },
  "required": [
    "locator"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_reference_page"></a>
### DB_Reference_page


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| page_url | string | Required | {"pattern":"^https?://[^\\s]+$"} |
| access | array of string | Optional | {"minItems":1,"uniqueItems":true} |
| items | array of [DB_Reference_item](#schema-db_reference_item) | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "page_url": {
      "type": "string",
      "pattern": "^https?://[^\\s]+$"
    },
    "access": {
      "type": "array",
      "items": {
        "type": "string",
        "minLength": 1
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/DB_Reference_item"
      }
    }
  },
  "required": [
    "page_url",
    "items"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_reference_change"></a>
### DB_Reference_change


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| target | [DB_Reference_target](#schema-db_reference_target) | Required | {} |
| expected | string / number / boolean / null | Required | {} |
| op | 복합 | Optional | {"const":"delta"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "target": {
      "$ref": "#/components/schemas/DB_Reference_target"
    },
    "expected": {
      "type": [
        "string",
        "number",
        "boolean",
        "null"
      ]
    },
    "op": {
      "const": "delta"
    }
  },
  "required": [
    "target",
    "expected"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "required": [
          "op"
        ]
      },
      "then": {
        "properties": {
          "target": {
            "properties": {
              "property": {
                "const": "count"
              }
            }
          },
          "expected": {
            "type": "integer",
            "not": {
              "const": 0
            }
          }
        }
      },
      "else": {
        "allOf": [
          {
            "if": {
              "properties": {
                "target": {
                  "properties": {
                    "property": {
                      "enum": [
                        "checked",
                        "visible",
                        "enabled",
                        "exists"
                      ]
                    }
                  }
                }
              }
            },
            "then": {
              "properties": {
                "expected": {
                  "type": "boolean"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "target": {
                  "properties": {
                    "property": {
                      "enum": [
                        "count"
                      ]
                    }
                  }
                }
              }
            },
            "then": {
              "properties": {
                "expected": {
                  "type": "integer",
                  "minimum": 0
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "target": {
                  "properties": {
                    "property": {
                      "enum": [
                        "text"
                      ]
                    }
                  }
                }
              }
            },
            "then": {
              "properties": {
                "expected": {
                  "type": "string"
                }
              }
            }
          },
          {
            "if": {
              "properties": {
                "target": {
                  "properties": {
                    "property": {
                      "enum": [
                        "attribute"
                      ]
                    }
                  }
                }
              }
            },
            "then": {
              "properties": {
                "expected": {
                  "type": [
                    "string",
                    "null"
                  ]
                }
              }
            }
          }
        ]
      }
    }
  ]
}
```

</details>

<a id="schema-db_referencepages"></a>
### DB_ReferencePages


<details><summary>정확한 스키마</summary>

```json
{
  "type": "array",
  "minItems": 1,
  "items": {
    "$ref": "#/components/schemas/DB_Reference_page"
  }
}
```

</details>

<a id="schema-id"></a>
### ID


<details><summary>정확한 스키마</summary>

```json
{
  "type": "integer",
  "minimum": 1,
  "maximum": 9007199254740991
}
```

</details>

<a id="schema-uuid"></a>
### UUID


<details><summary>정확한 스키마</summary>

```json
{
  "type": "string",
  "format": "uuid"
}
```

</details>

<a id="schema-content"></a>
### Content


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| profile | [DB_Lesson_Profile](#schema-db_lesson_profile) | Optional | {} |
| lesson | [DB_Lesson_Lesson](#schema-db_lesson_lesson) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```

</details>

<a id="schema-material"></a>
### Material


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| url | string | Required | {"pattern":"^https?://[^\\s/?#@%{}\\\\]+([/?#][^\\s{}\\\\]*)?$"} |
| targets | array of [DB_Lesson_MaterialTarget](#schema-db_lesson_materialtarget) | Required | {"uniqueItems":true} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "url": {
      "type": "string",
      "pattern": "^https?://[^\\s/?#@%{}\\\\]+([/?#][^\\s{}\\\\]*)?$"
    },
    "targets": {
      "type": "array",
      "uniqueItems": true,
      "items": {
        "$ref": "#/components/schemas/DB_Lesson_MaterialTarget"
      }
    }
  },
  "required": [
    "url",
    "targets"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-applied"></a>
### Applied


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| url | string | Required | {"format":"uri","pattern":"^https?://"} |
| content | [Content](#schema-content) | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "content": {
      "$ref": "#/components/schemas/Content"
    }
  },
  "required": [
    "platform_id",
    "url",
    "content"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-target"></a>
### Target


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| lesson_id | string | Required | {"format":"uuid"} |
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    }
  },
  "required": [
    "lesson_id",
    "platform_id"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-error"></a>
### Error


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| code | string | Required | {} |
| message | string | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string"
    },
    "message": {
      "type": "string"
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-availability"></a>
### Availability


<details><summary>정확한 스키마</summary>

```json
{
  "type": "string",
  "enum": [
    "supported",
    "unsupported",
    "unverified"
  ]
}
```

</details>

<a id="schema-observationbody"></a>
### ObservationBody


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| registration_status | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| exposure_status | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| review | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | [Error](#schema-error) | Optional | {} |
| attempted_at | string | Optional | {"format":"date-time"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "registration_status": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "exposure_status": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "review": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "student_requests": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "integer",
              "minimum": 0
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    },
    "attempted_at": {
      "type": "string",
      "format": "date-time"
    }
  },
  "required": [
    "registration_status",
    "exposure_status",
    "review",
    "student_requests"
  ],
  "additionalProperties": false,
  "dependentRequired": {
    "error": [
      "attempted_at"
    ],
    "attempted_at": [
      "error"
    ]
  }
}
```

</details>

<a id="schema-observation"></a>
### Observation


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| url | string | Required | {"format":"uri","pattern":"^https?://"} |
| registration_status | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| exposure_status | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| review | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | [Error](#schema-error) | Optional | {} |
| attempted_at | string | Optional | {"format":"date-time"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "registration_status": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "exposure_status": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "review": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "student_requests": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "integer",
              "minimum": 0
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    },
    "attempted_at": {
      "type": "string",
      "format": "date-time"
    }
  },
  "required": [
    "platform_id",
    "url",
    "registration_status",
    "exposure_status",
    "review",
    "student_requests"
  ],
  "additionalProperties": false,
  "dependentRequired": {
    "error": [
      "attempted_at"
    ],
    "attempted_at": [
      "error"
    ]
  }
}
```

</details>

<a id="schema-observationsummary"></a>
### ObservationSummary


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| url | string | Required | {"format":"uri","pattern":"^https?://"} |
| review | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | Required | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | [Error](#schema-error) | Optional | {} |
| attempted_at | string | Optional | {"format":"date-time"} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "review": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "string"
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "student_requests": {
      "oneOf": [
        {
          "type": "object",
          "properties": {
            "state": {
              "const": "present"
            },
            "value": {
              "type": "integer",
              "minimum": 0
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            },
            "changed": {
              "type": "boolean"
            }
          },
          "required": [
            "state",
            "value",
            "observed_at"
          ],
          "additionalProperties": false
        },
        {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": [
                "absent",
                "not_applicable",
                "unsupported",
                "unknown"
              ]
            },
            "observed_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "state"
          ],
          "additionalProperties": false
        }
      ]
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    },
    "attempted_at": {
      "type": "string",
      "format": "date-time"
    }
  },
  "required": [
    "platform_id",
    "url",
    "review",
    "student_requests"
  ],
  "additionalProperties": false,
  "dependentRequired": {
    "error": [
      "attempted_at"
    ],
    "attempted_at": [
      "error"
    ]
  }
}
```

</details>

<a id="schema-lesson"></a>
### Lesson


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| lesson_id | string | Required | {"format":"uuid"} |
| draft | anyOf | Required | {"anyOf":[{"$ref":"#/components/schemas/Content"},{"type":"null"}]} |
| latest | anyOf | Required | {"anyOf":[{"$ref":"#/components/schemas/Content"},{"type":"null"}]} |
| applied | anyOf | Required | {"anyOf":[{"type":"array","items":{"$ref":"#/components/schemas/Applied"},"minItems":1},{"type":"null"}]} |
| materials | [DB_Lesson_Materials](#schema-db_lesson_materials) | Required | {} |
| observations | array of [Observation](#schema-observation) | Required | {"minItems":0} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "draft": {
      "anyOf": [
        {
          "$ref": "#/components/schemas/Content"
        },
        {
          "type": "null"
        }
      ]
    },
    "latest": {
      "anyOf": [
        {
          "$ref": "#/components/schemas/Content"
        },
        {
          "type": "null"
        }
      ]
    },
    "applied": {
      "anyOf": [
        {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/Applied"
          },
          "minItems": 1
        },
        {
          "type": "null"
        }
      ]
    },
    "materials": {
      "$ref": "#/components/schemas/DB_Lesson_Materials"
    },
    "observations": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/Observation"
      },
      "minItems": 0
    }
  },
  "required": [
    "lesson_id",
    "draft",
    "latest",
    "applied",
    "materials",
    "observations"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-lessonsummary"></a>
### LessonSummary


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| lesson_id | string | Required | {"format":"uuid"} |
| title | anyOf | Required | {"anyOf":[{"type":"string"},{"type":"null"}]} |
| snapshots | array of string | Required | {"minItems":1,"uniqueItems":true} |
| observations | array of [ObservationSummary](#schema-observationsummary) | Required | {"minItems":0} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "title": {
      "anyOf": [
        {
          "type": "string"
        },
        {
          "type": "null"
        }
      ]
    },
    "snapshots": {
      "type": "array",
      "items": {
        "type": "string",
        "enum": [
          "draft",
          "latest",
          "applied"
        ]
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "observations": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/ObservationSummary"
      },
      "minItems": 0
    }
  },
  "required": [
    "lesson_id",
    "title",
    "snapshots",
    "observations"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-platform"></a>
### Platform


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| name | string | Required | {} |
| operations | object | Required | {"required":["CREATE","READ","UPDATE","DELETE","IMPORT"],"additionalProperties":false} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "name": {
      "type": "string"
    },
    "operations": {
      "type": "object",
      "properties": {
        "CREATE": {
          "$ref": "#/components/schemas/Availability"
        },
        "READ": {
          "$ref": "#/components/schemas/Availability"
        },
        "UPDATE": {
          "$ref": "#/components/schemas/Availability"
        },
        "DELETE": {
          "$ref": "#/components/schemas/Availability"
        },
        "IMPORT": {
          "$ref": "#/components/schemas/Availability"
        }
      },
      "required": [
        "CREATE",
        "READ",
        "UPDATE",
        "DELETE",
        "IMPORT"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "platform_id",
    "name",
    "operations"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-save"></a>
### Save


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| content | [Content](#schema-content) | Required | {} |
| materials | [DB_Lesson_Materials](#schema-db_lesson_materials) | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "content": {
      "$ref": "#/components/schemas/Content"
    },
    "materials": {
      "$ref": "#/components/schemas/DB_Lesson_Materials"
    }
  },
  "required": [
    "content",
    "materials"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-create"></a>
### Create


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| snapshot_type | string | Required | {"enum":["draft","latest"]} |
| content | [Content](#schema-content) | Required | {} |
| materials | [DB_Lesson_Materials](#schema-db_lesson_materials) | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "snapshot_type": {
      "type": "string",
      "enum": [
        "draft",
        "latest"
      ]
    },
    "content": {
      "$ref": "#/components/schemas/Content"
    },
    "materials": {
      "$ref": "#/components/schemas/DB_Lesson_Materials"
    }
  },
  "required": [
    "snapshot_type",
    "content",
    "materials"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "snapshot_type": {
            "const": "latest"
          }
        }
      },
      "then": {
        "properties": {
          "content": {
            "$ref": "#/components/schemas/LatestValue"
          }
        }
      }
    }
  ]
}
```

</details>

<a id="schema-preparationtarget"></a>
### PreparationTarget


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| lesson_id | string | Required | {"format":"uuid"} |
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| executable | boolean | Required | {} |
| inputs | array of object | Required | {"minItems":0} |
| missing | array of object | Required | {"minItems":0} |
| errors | array of object | Required | {"minItems":0} |
| effects | array of string | Required | {"minItems":0} |
| target_url | string | Optional | Exact applied target for UPDATE/DELETE; forbidden for CREATE. {"format":"uri","pattern":"^https?://"} |
| changes | array of object | Required | Expected UPDATE differences; before omitted when unknown. Empty for CREATE/DELETE. {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "executable": {
      "type": "boolean"
    },
    "inputs": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "field_id": {
            "type": "string"
          },
          "label": {
            "type": "string"
          },
          "value": {}
        },
        "required": [
          "field_id",
          "label",
          "value"
        ],
        "additionalProperties": false
      },
      "minItems": 0
    },
    "missing": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "field_id": {
            "type": "string"
          },
          "label": {
            "type": "string"
          },
          "required": {
            "type": "boolean"
          },
          "lesson_path": {
            "type": "string"
          }
        },
        "required": [
          "field_id",
          "label",
          "required"
        ],
        "additionalProperties": false
      },
      "minItems": 0
    },
    "errors": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "code": {
            "type": "string"
          },
          "message": {
            "type": "string"
          },
          "field_id": {
            "type": "string"
          },
          "lesson_path": {
            "type": "string"
          }
        },
        "required": [
          "code",
          "message"
        ],
        "additionalProperties": false
      },
      "minItems": 0
    },
    "effects": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "minItems": 0
    },
    "target_url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://",
      "description": "Exact applied target for UPDATE/DELETE; forbidden for CREATE."
    },
    "changes": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "field_id": {
            "type": "string"
          },
          "label": {
            "type": "string"
          },
          "before": {},
          "after": {}
        },
        "required": [
          "field_id",
          "label",
          "after"
        ],
        "additionalProperties": false
      },
      "description": "Expected UPDATE differences; before omitted when unknown. Empty for CREATE/DELETE."
    }
  },
  "required": [
    "lesson_id",
    "platform_id",
    "executable",
    "inputs",
    "missing",
    "errors",
    "effects",
    "changes"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "executable": {
            "const": true
          }
        }
      },
      "then": {
        "properties": {
          "effects": {
            "minItems": 1
          },
          "missing": {
            "not": {
              "contains": {
                "properties": {
                  "required": {
                    "const": true
                  }
                },
                "required": [
                  "required"
                ]
              }
            }
          },
          "errors": {
            "maxItems": 0
          }
        }
      }
    }
  ]
}
```

</details>

<a id="schema-preparation"></a>
### Preparation


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| preparation_id | integer | Optional | {"minimum":1,"maximum":9007199254740991} |
| targets | array of [PreparationTarget](#schema-preparationtarget) | Required | {"minItems":1} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "preparation_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "targets": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/PreparationTarget"
      },
      "minItems": 1
    }
  },
  "required": [
    "targets"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "targets": {
            "contains": {
              "properties": {
                "executable": {
                  "const": true
                }
              },
              "required": [
                "executable"
              ]
            }
          }
        }
      },
      "then": {
        "required": [
          "preparation_id"
        ]
      },
      "else": {
        "not": {
          "required": [
            "preparation_id"
          ]
        }
      }
    }
  ]
}
```

</details>

<a id="schema-readitem"></a>
### ReadItem


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| url | string | Required | {"format":"uri","pattern":"^https?://"} |
| title | anyOf | Required | {"anyOf":[{"type":"string"},{"type":"null"}]} |
| lesson_id | anyOf | Optional | {"anyOf":[{"type":"string","format":"uuid"},{"type":"null"}]} |
| observation | [ObservationBody](#schema-observationbody) | Required | {} |
| error | [Error](#schema-error) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "title": {
      "anyOf": [
        {
          "type": "string"
        },
        {
          "type": "null"
        }
      ]
    },
    "lesson_id": {
      "anyOf": [
        {
          "type": "string",
          "format": "uuid"
        },
        {
          "type": "null"
        }
      ]
    },
    "observation": {
      "$ref": "#/components/schemas/ObservationBody"
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    }
  },
  "required": [
    "url",
    "title",
    "observation"
  ],
  "additionalProperties": false,
  "anyOf": [
    {
      "required": [
        "lesson_id"
      ]
    },
    {
      "required": [
        "error"
      ]
    }
  ]
}
```

</details>

<a id="schema-readresult"></a>
### ReadResult


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| lesson_id | string | Optional | {"format":"uuid"} |
| items | array of [ReadItem](#schema-readitem) | Required | {"minItems":0} |
| error | [Error](#schema-error) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/components/schemas/ReadItem"
      },
      "minItems": 0
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    }
  },
  "required": [
    "platform_id",
    "items"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-writeresult"></a>
### WriteResult


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| lesson_id | string | Required | {"format":"uuid"} |
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| url | string | Optional | {"format":"uri","pattern":"^https?://"} |
| external_effect | string | Required | {"enum":["confirmed","failed","not_reached","unknown"]} |
| applied_update | string | Required | {"enum":["confirmed","not_required","failed","unknown"]} |
| effects | array of string | Required | {"minItems":0} |
| error | [Error](#schema-error) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "type": "string",
      "format": "uuid"
    },
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "external_effect": {
      "type": "string",
      "enum": [
        "confirmed",
        "failed",
        "not_reached",
        "unknown"
      ]
    },
    "applied_update": {
      "type": "string",
      "enum": [
        "confirmed",
        "not_required",
        "failed",
        "unknown"
      ]
    },
    "effects": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "minItems": 0
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    }
  },
  "required": [
    "lesson_id",
    "platform_id",
    "external_effect",
    "applied_update",
    "effects"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "external_effect": {
            "const": "confirmed"
          }
        }
      },
      "else": {
        "properties": {
          "applied_update": {
            "const": "not_required"
          }
        }
      }
    },
    {
      "if": {
        "anyOf": [
          {
            "properties": {
              "external_effect": {
                "type": "string",
                "enum": [
                  "failed",
                  "not_reached",
                  "unknown"
                ]
              }
            }
          },
          {
            "properties": {
              "applied_update": {
                "type": "string",
                "enum": [
                  "failed",
                  "unknown"
                ]
              }
            }
          }
        ]
      },
      "then": {
        "required": [
          "error"
        ]
      }
    }
  ]
}
```

</details>

<a id="schema-importresult"></a>
### ImportResult


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| platform_id | integer | Required | {"minimum":1,"maximum":9007199254740991} |
| url | string | Required | {"format":"uri","pattern":"^https?://"} |
| lesson_id | anyOf | Required | {"anyOf":[{"type":"string","format":"uuid"},{"type":"null"}]} |
| result | string | Required | {"enum":["confirmed","failed","not_reached","unknown"]} |
| error | [Error](#schema-error) | Optional | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "platform_id": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "url": {
      "type": "string",
      "format": "uri",
      "pattern": "^https?://"
    },
    "lesson_id": {
      "anyOf": [
        {
          "type": "string",
          "format": "uuid"
        },
        {
          "type": "null"
        }
      ]
    },
    "result": {
      "type": "string",
      "enum": [
        "confirmed",
        "failed",
        "not_reached",
        "unknown"
      ]
    },
    "error": {
      "$ref": "#/components/schemas/Error"
    }
  },
  "required": [
    "platform_id",
    "url",
    "lesson_id",
    "result"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "result": {
            "const": "confirmed"
          }
        }
      },
      "then": {
        "properties": {
          "lesson_id": {
            "type": "string",
            "format": "uuid"
          }
        }
      },
      "else": {
        "required": [
          "error"
        ]
      }
    }
  ]
}
```

</details>

<a id="schema-work"></a>
### Work


<details><summary>정확한 스키마</summary>

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "CREATE",
            "READ",
            "UPDATE",
            "DELETE",
            "IMPORT"
          ]
        },
        "status": {
          "type": "string",
          "enum": [
            "accepted",
            "running"
          ]
        }
      },
      "required": [
        "operation",
        "status"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "CREATE",
            "READ",
            "UPDATE",
            "DELETE",
            "IMPORT"
          ]
        },
        "status": {
          "const": "interaction_required"
        },
        "interaction": {
          "type": "object",
          "properties": {
            "platform_id": {
              "type": "integer",
              "minimum": 1,
              "maximum": 9007199254740991
            },
            "url": {
              "type": "string",
              "format": "uri",
              "pattern": "^https?://"
            },
            "expires_at": {
              "type": "string",
              "format": "date-time"
            }
          },
          "required": [
            "platform_id",
            "url",
            "expires_at"
          ],
          "additionalProperties": false
        }
      },
      "required": [
        "operation",
        "status",
        "interaction"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "operation": {
          "type": "string",
          "enum": [
            "CREATE",
            "UPDATE",
            "DELETE"
          ]
        },
        "status": {
          "const": "ended"
        },
        "results": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/WriteResult"
          },
          "minItems": 1
        }
      },
      "required": [
        "operation",
        "status",
        "results"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "operation": {
          "const": "READ"
        },
        "status": {
          "const": "ended"
        },
        "results": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/ReadResult"
          },
          "minItems": 1
        }
      },
      "required": [
        "operation",
        "status",
        "results"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "operation": {
          "const": "IMPORT"
        },
        "status": {
          "const": "ended"
        },
        "results": {
          "type": "array",
          "items": {
            "$ref": "#/components/schemas/ImportResult"
          },
          "minItems": 1
        }
      },
      "required": [
        "operation",
        "status",
        "results"
      ],
      "additionalProperties": false
    }
  ]
}
```

</details>

<a id="schema-latestvalue"></a>
### LatestValue


<details><summary>정확한 스키마</summary>

```json
{
  "anyOf": [
    {
      "type": "string",
      "pattern": "\\S"
    },
    {
      "type": "number"
    },
    {
      "type": "boolean"
    },
    {
      "type": "array",
      "contains": {
        "$ref": "#/components/schemas/LatestValue"
      }
    },
    {
      "type": "object",
      "not": {
        "additionalProperties": {
          "not": {
            "$ref": "#/components/schemas/LatestValue"
          }
        }
      }
    }
  ]
}
```

</details>

<a id="schema-latestsave"></a>
### LatestSave


<details><summary>정확한 스키마</summary>

```json
{
  "allOf": [
    {
      "$ref": "#/components/schemas/Save"
    },
    {
      "properties": {
        "content": {
          "$ref": "#/components/schemas/LatestValue"
        }
      }
    }
  ]
}
```

</details>

<a id="schema-accountsettings"></a>
### AccountSettings


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| background_access | boolean | Required | {} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "background_access": {
      "type": "boolean"
    }
  },
  "required": [
    "background_access"
  ],
  "additionalProperties": false
}
```

</details>

<a id="schema-db_sessionpolicy"></a>
### DB_SessionPolicy


| 필드 | 타입 | 필수 | 설명 및 제약 |
|---|---|---|---|
| idle_timeout_seconds | integer / null | Required | {"minimum":1,"maximum":9007199254740991} |
| absolute_timeout_seconds | integer / null | Required | {"minimum":1,"maximum":9007199254740991} |
| maintenance_interval_seconds | integer / null | Required | {"minimum":1,"maximum":9007199254740991} |
| maintenance_action | string / null | Required | {"pattern":"\\S"} |
| auth_check | string / null | Required | {"pattern":"\\S"} |
| evidence | array of string | Required | {} |
| automation_permission | 복합 | Required | {"enum":["allowed","denied","unknown"]} |

<details><summary>정확한 스키마</summary>

```json
{
  "type": "object",
  "properties": {
    "idle_timeout_seconds": {
      "type": [
        "integer",
        "null"
      ],
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "absolute_timeout_seconds": {
      "type": [
        "integer",
        "null"
      ],
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "maintenance_interval_seconds": {
      "type": [
        "integer",
        "null"
      ],
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "maintenance_action": {
      "type": [
        "string",
        "null"
      ],
      "pattern": "\\S"
    },
    "auth_check": {
      "type": [
        "string",
        "null"
      ],
      "pattern": "\\S"
    },
    "evidence": {
      "type": "array",
      "items": {
        "type": "string",
        "pattern": "\\S"
      }
    },
    "automation_permission": {
      "enum": [
        "allowed",
        "denied",
        "unknown"
      ]
    }
  },
  "required": [
    "idle_timeout_seconds",
    "absolute_timeout_seconds",
    "maintenance_interval_seconds",
    "maintenance_action",
    "auth_check",
    "evidence",
    "automation_permission"
  ],
  "additionalProperties": false
}
```

</details>
