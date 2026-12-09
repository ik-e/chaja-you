# 신규 v2 공개 후보 — 상세 명세

목표 공개 계약은 **미채택 후보**다. 기존 v1 상세 명세/실제 구현과 구별한다. 원본 타입: https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json. 공통 인증·정확 HTTP 상태·오류 envelope·timeout은 아직 미확정이다. 아래 JSON은 구조 예시이며 실제 입력값·승인·실행 성공을 증명하지 않는다. 요청과 응답이 정의되지 않은 경로는 임의의 DTO를 만들지 않는다.

## GET /v2/auth/google/start

| 항목 | 값 |
| --- | --- |
| 호출 목적 | Google 인증 시작·재인증(purpose=REAUTH) |
| 요구 ID | Q01, Q03 |
| 인증 | Google 인증 문맥; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

OIDC authorization start, server state/nonce/PKCE as required, allowed redirect, optional onboarding after callback. No pre-account row. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/auth/google/callback

| 항목 | 값 |
| --- | --- |
| 호출 목적 | Google 인증 결과 확인 및 서비스 세션 처리 |
| 요구 ID | Q01 / Q03 |
| 인증 | Google 인증 문맥; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Validate exact callback code/state/issuer/audience/nonce/expiry; create session only for verified subject and satisfied onboarding; no email merge. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/account

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 계정·설정·외부 연결 조회 |
| 요구 ID | Q05 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Public settings projection, no private ref. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/account/retirement

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 계정 논리 종료·인증 접근 차단 |
| 요구 ID | Q09 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Reauth/current impact, access block vs cleanup independent. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/auth/google/onboarding

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 최초 이용 결정 |
| 요구 ID | Q02 |
| 인증 | Google 인증 문맥; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

정확한 인증 주체·소유권 및 업무의 지원/승인 조건을 검증한다. 구체 공개 경계 계약의 연결이 필요하다. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/lessons

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 활성 레슨 목록 조회 |
| 요구 ID | Q12 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Only active nonempty row; old pagination/filter preserved at adapter; exact new envelope pending. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/lessons/{lesson_id}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 활성 레슨의 3본·자료 조회 |
| 요구 ID | Q13 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Active only; retired never show retained last copy in ordinary editor. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 지정 레슨의 편집본 조회 |
| 요구 ID | Q13 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

DRAFT projection only via adapter; no required save_token/generation. Other copies not overwritten. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## PUT /v2/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 편집본 신규 생성 또는 수정 |
| 요구 ID | Q10, Q14 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | `SaveWireInput` |
| 응답·상태 코드 | `PublicSaveResponse`; 상태 코드 미정 |

### 요청 상세

**`SaveWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.mode | 필수 | 조건/분기 | `{"enum":["CREATE","UPDATE"]}` |
| $.content | 필수 | 참조 Content | `{}` |
| $.upload_refs | 선택 | array | `{"type":"array","minItems":0,"uniqueItems":true}` |
| $.upload_refs[] | 요소 | 참조 OpaqueRef | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "mode": {
      "enum": [
        "CREATE",
        "UPDATE"
      ]
    },
    "content": {
      "$ref": "#/$defs/Content"
    },
    "upload_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/OpaqueRef"
      },
      "minItems": 0,
      "uniqueItems": true
    }
  },
  "required": [
    "mode",
    "content"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "mode": "CREATE",
  "content": {
    "profile": {},
    "lesson": {
      "title": "기타 레슨"
    }
  }
}
```

### 응답 상세

**`PublicSaveResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 LessonId | `{}` |
| $.copy | 필수 | 조건/분기 | `{"enum":["DRAFT","LATEST"]}` |
| $.changed | 필수 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/LessonId"
    },
    "copy": {
      "enum": [
        "DRAFT",
        "LATEST"
      ]
    },
    "changed": {
      "type": "boolean"
    }
  },
  "required": [
    "lesson_id",
    "copy",
    "changed"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "copy": "DRAFT",
  "changed": true
}
```

### 오류·권한·실행 규칙

Explicit CREATE/UPDATE mode, normalized UUID path + input, no generic key; first save and ordered update. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/lessons/{lesson_id}/latest

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 최신본 신규 생성 또는 수정 |
| 요구 ID | Q11, Q15 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | `SaveWireInput` |
| 응답·상태 코드 | `PublicSaveResponse`; 상태 코드 미정 |

### 요청 상세

**`SaveWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.mode | 필수 | 조건/분기 | `{"enum":["CREATE","UPDATE"]}` |
| $.content | 필수 | 참조 Content | `{}` |
| $.upload_refs | 선택 | array | `{"type":"array","minItems":0,"uniqueItems":true}` |
| $.upload_refs[] | 요소 | 참조 OpaqueRef | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "mode": {
      "enum": [
        "CREATE",
        "UPDATE"
      ]
    },
    "content": {
      "$ref": "#/$defs/Content"
    },
    "upload_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/OpaqueRef"
      },
      "minItems": 0,
      "uniqueItems": true
    }
  },
  "required": [
    "mode",
    "content"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "mode": "CREATE",
  "content": {
    "profile": {},
    "lesson": {
      "title": "기타 레슨"
    }
  }
}
```

### 응답 상세

**`PublicSaveResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 LessonId | `{}` |
| $.copy | 필수 | 조건/분기 | `{"enum":["DRAFT","LATEST"]}` |
| $.changed | 필수 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/LessonId"
    },
    "copy": {
      "enum": [
        "DRAFT",
        "LATEST"
      ]
    },
    "changed": {
      "type": "boolean"
    }
  },
  "required": [
    "lesson_id",
    "copy",
    "changed"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "copy": "DRAFT",
  "changed": true
}
```

### 오류·권한·실행 규칙

Explicit CREATE/UPDATE and exact selected full content; legacy FROM_DRAFT resolves selected input before new write. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## DELETE /v2/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 편집본 삭제; 마지막 본이면 논리 만료 |
| 요구 ID | Q19 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | `DeleteWireInput` |
| 응답·상태 코드 | `PublicDeleteResponse`; 상태 코드 미정 |

### 요청 상세

**`DeleteWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.impact_ref | 선택 | 참조 OpaqueRef | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "impact_ref": {
      "$ref": "#/$defs/OpaqueRef"
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 응답 상세

**`PublicDeleteResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 LessonId | `{}` |
| $.draft_removed | 필수 | boolean | `{"type":"boolean"}` |
| $.lesson_retired | 필수 | boolean | `{"type":"boolean"}` |
| $.changed | 필수 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/LessonId"
    },
    "draft_removed": {
      "type": "boolean"
    },
    "lesson_retired": {
      "type": "boolean"
    },
    "changed": {
      "type": "boolean"
    }
  },
  "required": [
    "lesson_id",
    "draft_removed",
    "lesson_retired",
    "changed"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "draft_removed": true,
  "lesson_retired": false,
  "changed": true
}
```

### 오류·권한·실행 규칙

Explicit last-copy retirement result and user indication; optional impact ref when required. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/materials

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자료 업로드 및 권리 확인 |
| 요구 ID | F01/F05 (자료 업로드) |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Reuse typed multipart and rights checks; remove generic key via transport adapter only after stable material upload identity. Pre-save temporary upload refs and UUID preservation still gate. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/lessons/{lesson_id}/retirement

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨 논리 삭제 |
| 요구 ID | Q20 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Explicit current impact/ownership; preserve copies; no external mutation. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/external-auth

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 인증 열기·완료·갱신·닫기·조회·복원 |
| 요구 ID | Q22; Q23 종료 일부, Q24 접근 권한 결정은 별도 미확정 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | `AuthActionWireInput` |
| 응답·상태 코드 | `PublicAuthResponse`; 상태 코드 미정 |

### 요청 상세

**`AuthActionWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).action | 필수 | 조건/분기 | `{"const":"OPEN"}` |
| $ (oneOf 1).platform_id | 필수 | 참조 PlatformId | `{}` |
| $ (oneOf 1).connection_record_id | 선택 | 참조 Id | `{}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).action | 필수 | 조건/분기 | `{"enum":["FINISH","REFRESH","CLOSE","STATUS"]}` |
| $ (oneOf 2).access_ref | 필수 | 참조 OpaqueRef | `{}` |
| $ (oneOf 2).generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 3).action | 필수 | 조건/분기 | `{"const":"RESTORE"}` |
| $ (oneOf 3).platform_id | 필수 | 참조 PlatformId | `{}` |
| $ (oneOf 3).connection_record_id | 필수 | 참조 Id | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "OPEN"
        },
        "platform_id": {
          "$ref": "#/$defs/PlatformId"
        },
        "connection_record_id": {
          "$ref": "#/$defs/Id"
        }
      },
      "required": [
        "action",
        "platform_id"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "enum": [
            "FINISH",
            "REFRESH",
            "CLOSE",
            "STATUS"
          ]
        },
        "access_ref": {
          "$ref": "#/$defs/OpaqueRef"
        },
        "generation": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        }
      },
      "required": [
        "action",
        "access_ref",
        "generation"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "action": {
          "const": "RESTORE"
        },
        "platform_id": {
          "$ref": "#/$defs/PlatformId"
        },
        "connection_record_id": {
          "$ref": "#/$defs/Id"
        }
      },
      "required": [
        "action",
        "platform_id",
        "connection_record_id"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "action": "OPEN",
  "platform_id": "PL01"
}
```

### 응답 상세

**`PublicAuthResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).state | 필수 | 조건/분기 | `{"const":"HUMAN_REQUIRED"}` |
| $ (oneOf 1).access_ref | 필수 | 참조 OpaqueRef | `{}` |
| $ (oneOf 1).generation | 필수 | 참조 Id | `{}` |
| $ (oneOf 1).viewer_grant | 필수 | 참조 OpaqueRef | `{}` |
| $ (oneOf 1).expires_at | 필수 | string | `{"type":"string","format":"date-time"}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).state | 필수 | 조건/분기 | `{"const":"VERIFIED"}` |
| $ (oneOf 2).access_ref | 필수 | 참조 OpaqueRef | `{}` |
| $ (oneOf 2).generation | 필수 | 참조 Id | `{}` |
| $ (oneOf 2).account_hint | 선택 | 참조 Text | `{}` |
| $ (oneOf 2).retention_condition_ref | 선택 | 참조 OpaqueRef | `{}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 3).state | 필수 | 조건/분기 | `{"enum":["REAUTH_REQUIRED","CLOSED","INVALID","UNKNOWN"]}` |
| $ (oneOf 3).reason | 선택 | 참조 Error | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "state": {
          "const": "HUMAN_REQUIRED"
        },
        "access_ref": {
          "$ref": "#/$defs/OpaqueRef"
        },
        "generation": {
          "$ref": "#/$defs/Id"
        },
        "viewer_grant": {
          "$ref": "#/$defs/OpaqueRef"
        },
        "expires_at": {
          "type": "string",
          "format": "date-time"
        }
      },
      "required": [
        "state",
        "access_ref",
        "generation",
        "viewer_grant",
        "expires_at"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "state": {
          "const": "VERIFIED"
        },
        "access_ref": {
          "$ref": "#/$defs/OpaqueRef"
        },
        "generation": {
          "$ref": "#/$defs/Id"
        },
        "account_hint": {
          "$ref": "#/$defs/Text"
        },
        "retention_condition_ref": {
          "$ref": "#/$defs/OpaqueRef"
        }
      },
      "required": [
        "state",
        "access_ref",
        "generation"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "state": {
          "enum": [
            "REAUTH_REQUIRED",
            "CLOSED",
            "INVALID",
            "UNKNOWN"
          ]
        },
        "reason": {
          "$ref": "#/$defs/Error"
        }
      },
      "required": [
        "state"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "state": "HUMAN_REQUIRED",
  "access_ref": "mock-access",
  "generation": 1,
  "viewer_grant": "mock-grant",
  "expires_at": "2026-12-09T10:30:00+09:00"
}
```

### 오류·권한·실행 규칙

Exact OPEN/FINISH/REFRESH/CLOSE/STATUS existing variants preserved; retained preserve/restore/withdraw result contract separate below; public response never private locator. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/external-accounts

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 계정 연결 목록 조회 |
| 요구 ID | Q05 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Public exact permitted connection list and safe hints, private collection metadata not exposed. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/external-accounts

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 검증된 외부 계정 연결 |
| 요구 ID | Q07 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Exact current verified identity ref; not authorization itself. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/external-accounts/{connection_record_id}/disconnection

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 연결 해제·인증 접근 차단 |
| 요구 ID | Q08 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | connection_record_id; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Explicit owned connection/impact, actual block vs cleanup separate. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/target-discovery

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 관리 대상 조회 |
| 요구 ID | Q31 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Read only, qualified scope/coverage; old wire adapter preserves actual query semantics; no mandatory key. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/lessons/{lesson_id}/targets

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 등록물 연결·재연결 |
| 요구 ID | Q16, Q18 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Exact target/verified account and current relation/impact approval; no extra key. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/lessons/{lesson_id}/targets/disconnection

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 등록물 연결 해제 |
| 요구 ID | Q17 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Exact target in body, preserve existing exact relation anchor/impact guard; explicit last internal APPLIED removal retires if last. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/external-auth/revocations

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 외부 인증·접근·보존 철회 |
| 요구 ID | Q23 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Exact access/retention scope; never infer deletion from revocation. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/external-auth/retention-decisions

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 인증 정보 보존 결정 |
| 요구 ID | Q25 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | `Q25Input` |
| 응답·상태 코드 | `PublicRetentionResponse`; 상태 코드 미정 |

### 요청 상세

**`Q25Input`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 참조 DecisionInput | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "$ref": "#/$defs/DecisionInput"
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "condition_ref": "example",
  "decision": "DENY"
}
```

### 응답 상세

**`PublicRetentionResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.decision | 필수 | 참조 Decision | `{}` |
| $.decision_accepted | 필수 | 조건/분기 | `{}` |
| $.decision_accepted (anyOf 1) | 분기 | boolean | `{"type":"boolean"}` |
| $.decision_accepted (anyOf 2) | 분기 | null | `{"type":"null"}` |
| $.preserved | 필수 | 조건/분기 | `{}` |
| $.preserved (anyOf 1) | 분기 | boolean | `{"type":"boolean"}` |
| $.preserved (anyOf 2) | 분기 | null | `{"type":"null"}` |
| $.cleanup | 필수 | 조건/분기 | `{"enum":["NOT_REQUIRED","CONFIRMED","PENDING","UNKNOWN"]}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "decision": {
      "$ref": "#/$defs/Decision"
    },
    "decision_accepted": {
      "anyOf": [
        {
          "type": "boolean"
        },
        {
          "type": "null"
        }
      ]
    },
    "preserved": {
      "anyOf": [
        {
          "type": "boolean"
        },
        {
          "type": "null"
        }
      ]
    },
    "cleanup": {
      "enum": [
        "NOT_REQUIRED",
        "CONFIRMED",
        "PENDING",
        "UNKNOWN"
      ]
    }
  },
  "required": [
    "decision",
    "decision_accepted",
    "preserved",
    "cleanup"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "decision": "APPROVE",
  "decision_accepted": null,
  "preserved": false,
  "cleanup": "UNKNOWN"
}
```

### 오류·권한·실행 규칙

정확한 인증 주체·소유권 및 업무의 지원/승인 조건을 검증한다. 구체 공개 경계 계약의 연결이 필요하다. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/preparations

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 등록·변경 정보 준비 |
| 요구 ID | Q28 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입력 초안·응답 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | `PrepareWireInput` |
| 응답·상태 코드 | 미확정 |

### 요청 상세

**`PrepareWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 참조 Q28Input | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "$ref": "#/$defs/Q28Input"
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "goals": [
    {
      "action": "CREATE",
      "platform_id": "PL01",
      "object_kind": "lesson",
      "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
    }
  ]
}
```

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Prepare selected goals, return independent terminal prep. Existing W01 read/selection variants remain v1 adapter until exact Q31/Q32/Q38 mapping; no unsupported goal activation. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/preparations/{preparation_end_id}/reprepare

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 사용자 보완값을 반영한 정보 재준비 |
| 요구 ID | Q29 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입력 초안·응답 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | preparation_end_id; Id 정수 후보 |
| 쿼리·본문 | `ReprepareWireInput` |
| 응답·상태 코드 | 미확정 |

### 요청 상세

**`ReprepareWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.corrections | 선택 | array | `{"type":"array","minItems":1,"uniqueItems":true}` |
| $.corrections[] | 요소 | 참조 GoalCorrection | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "corrections": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/GoalCorrection"
      },
      "minItems": 1,
      "uniqueItems": true
    }
  },
  "required": [],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{}
```

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Path and body ID agree; typed corrections; no in-place waiting work edit. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## POST /v2/preparations/{preparation_end_id}/acceptance

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 준비 항목에 대한 사용자 결정·승인 검증·업무 수락(실제 수행권은 후속 실행 경계) |
| 요구 ID | Q27, Q33, Q34, Q35 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입출력 초안; 수정(Q34)·삭제(Q35) 실행 보류 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | preparation_end_id; Id 정수 후보 |
| 쿼리·본문 | `AcceptWireInput` |
| 응답·상태 코드 | `PublicAcceptanceResponse`; 상태 코드 미정 |

### 요청 상세

**`AcceptWireInput`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.item_indices | 필수 | array | `{"type":"array","minItems":1,"uniqueItems":true}` |
| $.item_indices[] | 요소 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.decision | 필수 | 참조 Decision | `{}` |
| $.consent_refs | 선택 | array | `{"type":"array","minItems":0,"uniqueItems":true}` |
| $.consent_refs[] | 요소 | 참조 OpaqueRef | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "item_indices": {
      "type": "array",
      "items": {
        "type": "integer",
        "minimum": 0,
        "maximum": 9007199254740991
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "decision": {
      "$ref": "#/$defs/Decision"
    },
    "consent_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/OpaqueRef"
      },
      "minItems": 0,
      "uniqueItems": true
    }
  },
  "required": [
    "item_indices",
    "decision"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "item_indices": [
    0
  ],
  "decision": "APPROVE"
}
```

### 응답 상세

**`PublicAcceptanceResponse`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).decision_record_id | 필수 | 참조 Id | `{}` |
| $ (oneOf 1).decision | 필수 | 조건/분기 | `{"const":"DENY"}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).decision_record_id | 필수 | 참조 Id | `{}` |
| $ (oneOf 2).decision | 필수 | 조건/분기 | `{"const":"APPROVE"}` |
| $ (oneOf 2).acceptance_record_id | 필수 | 참조 Id | `{}` |
| $ (oneOf 2).admissions | 필수 | array | `{"type":"array","minItems":1,"uniqueItems":true}` |
| $ (oneOf 2).admissions[] | 요소 | 참조 PublicAdmission | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "decision_record_id": {
          "$ref": "#/$defs/Id"
        },
        "decision": {
          "const": "DENY"
        }
      },
      "required": [
        "decision_record_id",
        "decision"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "decision_record_id": {
          "$ref": "#/$defs/Id"
        },
        "decision": {
          "const": "APPROVE"
        },
        "acceptance_record_id": {
          "$ref": "#/$defs/Id"
        },
        "admissions": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/PublicAdmission"
          },
          "minItems": 1,
          "uniqueItems": true
        }
      },
      "required": [
        "decision_record_id",
        "decision",
        "acceptance_record_id",
        "admissions"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "decision_record_id": 101,
  "decision": "APPROVE",
  "acceptance_record_id": 102,
  "admissions": [
    {
      "goal_index": 0,
      "status": "ACCEPTED"
    }
  ]
}
```

### 오류·권한·실행 규칙

One explicit user approval may compose Q27 then goal acceptance; server resolves approval refs, exact partition. Q34/Q35 HOLD in new path; path id must match immutable prep. See approval acceptance composite below. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/operations/{record_id}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 지정 업무 진행·결과 조회 |
| 요구 ID | Q36 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 입력 초안·응답 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | record_id; Id 정수 후보 |
| 쿼리·본문 | `PublicOperationQuery` |
| 응답·상태 코드 | 미확정 |

### 요청 상세

**`PublicOperationQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.record_id | 필수 | 참조 Id | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "record_id": {
      "$ref": "#/$defs/Id"
    }
  },
  "required": [
    "record_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "record_id": 102
}
```

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Derive current progress and exact original result; no raw causal graph; old WorkView adapter only while v1 retained. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/operations

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 업무 기록 목록 조회 |
| 요구 ID | Q36의 목록 조회 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | 없음; 구체 wire 미확정 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Owner-scoped list; actual execution pending vs ended with user condition distinct; new list projection still gate. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/lessons/{lesson_id}/work-summary

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 레슨별 업무·반영 요약 조회 |
| 요구 ID | Q13 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Summary of needed facts/current runtime; derive, no separate state. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/lessons/{lesson_id}/applied

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 마지막 확인된 외부 반영 사실 조회 |
| 요구 ID | Q13 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | lesson_id; LessonId UUID 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Confirmed historical observation; no live identity guarantee; absence/null projection still define. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

## GET /v2/operations/{record_id}/history

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 업무 이력 조회 |
| 요구 ID | Q36 |
| 인증 | 서비스 세션; 구체 헤더/세션 계약 미확정 |
| 상태 | 미정 |
| 실제 HTTP | 검토한 구현 파일에 동일 경로 없음 |
| 경로 | record_id; Id 정수 후보 |
| 쿼리·본문 | 미확정; 요청 형식 확정 전 활성화 금지 |
| 응답·상태 코드 | 미확정 |

### 요청 상세

공개 DTO 미확정. 내부 의미 요청의 정확 타입 및 후보 반환은 [별첨](./midterm-api-contract-reference.md)과 원본 스키마에서 추적한다.

### 응답 상세

공개 projection 미확정. 내부 결과 타입을 임의로 공개 응답으로 간주하지 않는다.

### 오류·권한·실행 규칙

Only necessary authorized history, no mandatory internal reference graph. 의미 오류 타입은 Error이나 HTTP 오류 envelope와 상태 매핑은 확정 전이다. 자동 재실행 금지 및 해당 업무의 정확 기록 조회 원칙을 유지한다. 구체 타임아웃 및 실제 HTTP 수용 시험 미완료.

