# 기존 v1 API 상세 명세 — account-lesson

기존 RB03 **설계 계약**의 상세 전개. 신규 v2 정책이나 실제 구현 전체의 확정 명세가 아니다. https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json의 정확한 타입 정의 및 https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json의 경로별 guard·트랜잭션을 따른다. 실제 구현 경로 존재는 별개로 표시하며 일치 시험을 뜻하지 않는다. 요청 헤더/상태·타임아웃은 [공통 규칙 및 구현 경계](./api-detail-index.md) 참조. JSON은 합성 구조 예시이고 실제 권한·정상 업무 성공을 의미하지 않는다. 경로/쿼리 값의 JSON 표시는 파라미터 집합이며 HTTP body가 아니다.

## A01 POST /v1/accounts

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정 생성 |
| 요구/사용 화면 | US01 / UI01 |
| 인증 | 기존 자체 인증/복구 경계; 신규 Google 정책으로 대체 후보 |
| 요청 형식 | json |
| 성공 상태 | 201 |
| 트랜잭션 | TX01A |
| 전환 | REPLACE; Google OIDC 시작/콜백/최초 이용 조건, 기존 ID/PW 가입 대체. 정확 경로 미확정. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`SignupRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.verification_proof | 필수 | 참조 OwnAuthProof | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "verification_proof": {
      "$ref": "#/$defs/OwnAuthProof"
    }
  },
  "required": [
    "verification_proof"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "verification_proof": "example"
}
```

### 정상 응답

**`AccountView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.account_id | 필수 | 참조 UUID | `{}` |
| $.settings | 필수 | 참조 Settings | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "account_id": {
      "$ref": "#/$defs/UUID"
    },
    "settings": {
      "$ref": "#/$defs/Settings"
    }
  },
  "required": [
    "account_id",
    "settings"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "account_id": "550e8400-e29b-41d4-a716-446655440000",
  "settings": {
    "preview_enabled": true
  }
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

public signup only; verified identity, uniqueness, rate limit; credential provider actual schema HOLD; U01-01/U01-04: verified signup binding + unique stable issuer/subject + confirmed account commit only => AccountView; no implicit login or external link. Duplicate/unknown reconciled by verified attempt/identity, no blind replay or fake account.; known success only after confirmed exact account commit + credential binding. Existing identity alone is not proof of same signup; exact verified attempt/commit reconciliation only, public generic denial/unconfirmed result without enumeration.; U13: verified identity and existing lifecycle checked using the existing route-specific unauthenticated entry/auth proof. Existing DELETING/DELETED identity does not regain OWN access or auto-recreate an account; any re-registration/identity minimization policy H04 HOLD, non-disclosing response.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A02 POST /v1/sessions

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 로그인 |
| 요구/사용 화면 | US02, US04 / UI01 |
| 인증 | 기존 자체 인증/복구 경계; 신규 Google 정책으로 대체 후보 |
| 요청 형식 | json |
| 성공 상태 | 200 |
| 트랜잭션 | TX01A |
| 전환 | REPLACE; Google 검증 subject와 서비스 세션, 구체 경로 미확정. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`LoginRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.login_identifier | 필수 | string | `{"type":"string","minLength":1}` |
| $.proof | 필수 | 참조 OwnAuthProof | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "login_identifier": {
      "type": "string",
      "minLength": 1
    },
    "proof": {
      "$ref": "#/$defs/OwnAuthProof"
    }
  },
  "required": [
    "login_identifier",
    "proof"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "login_identifier": "example",
  "proof": "MOCK"
}
```

### 정상 응답

**`OwnSessionView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.account_id | 필수 | 참조 UUID | `{}` |
| $.authenticated | 필수 | 조건/분기 | `{"const":true}` |
| $.expires_at | 선택 | 참조 Timestamp | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "account_id": {
      "$ref": "#/$defs/UUID"
    },
    "authenticated": {
      "const": true
    },
    "expires_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "account_id",
    "authenticated"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "account_id": "550e8400-e29b-41d4-a716-446655440000",
  "authenticated": true
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

actual credential provider; session isolated from external authentication; rate limit; U01-02/U01-04: auth success != actual session. Require exact ACTIVE account, verified OWN permission and actual usable OWN session for OwnSessionView; no signup or external access implied.; AM06 new distinct OWN session, no UNUSABLE reactivation. Verify account/permission after issuance before returning success; no successful response if race/unknown. OwnSessionView non-secret projection; exact current trusted session transport implementation conditional.; U13: verified identity and existing lifecycle checked using the existing route-specific unauthenticated entry/auth proof. Existing DELETING/DELETED identity does not regain OWN access or auto-recreate an account; any re-registration/identity minimization policy H04 HOLD, non-disclosing response.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A03 POST /v1/account-recovery

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 접근 복구 |
| 요구/사용 화면 | US04 / UI01 |
| 인증 | 기존 자체 인증/복구 경계; 신규 Google 정책으로 대체 후보 |
| 요청 형식 | json |
| 성공 상태 | 200 |
| 트랜잭션 | TX01A |
| 전환 | REPLACE; 자체 복구 대체; Google 재인증/계정 이관 조건, 구체 경로 미확정. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`RecoveryRequest`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).stage | 필수 | 조건/분기 | `{"const":"REQUEST"}` |
| $ (oneOf 1).login_identifier | 필수 | string | `{"type":"string","minLength":1}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).stage | 필수 | string | `{"type":"string","enum":["VERIFY","COMPLETE"]}` |
| $ (oneOf 2).challenge_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $ (oneOf 2).proof | 필수 | 참조 OwnAuthProof | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "stage": {
          "const": "REQUEST"
        },
        "login_identifier": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "stage",
        "login_identifier"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "stage": {
          "type": "string",
          "enum": [
            "VERIFY",
            "COMPLETE"
          ]
        },
        "challenge_ref": {
          "type": "string",
          "minLength": 1
        },
        "proof": {
          "$ref": "#/$defs/OwnAuthProof"
        }
      },
      "required": [
        "stage",
        "challenge_ref",
        "proof"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "stage": "REQUEST",
  "login_identifier": "MOCK"
}
```

### 정상 응답

**`RecoveryView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).stage | 필수 | 조건/분기 | `{"const":"REQUEST"}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).stage | 필수 | 조건/분기 | `{"const":"VERIFY"}` |
| $ (oneOf 2).challenge_ref | 필수 | string | `{"type":"string","minLength":1}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 3).stage | 필수 | 조건/분기 | `{"const":"COMPLETE"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "stage": {
          "const": "REQUEST"
        }
      },
      "required": [
        "stage"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "stage": {
          "const": "VERIFY"
        },
        "challenge_ref": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "stage",
        "challenge_ref"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "stage": {
          "const": "COMPLETE"
        }
      },
      "required": [
        "stage"
      ],
      "additionalProperties": false
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "stage": "REQUEST"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

anti-enumeration; separate one-time challenge; completion does not silently authenticate; provider details HOLD; U02-02: REQUEST non-enumerating acknowledgement only; VERIFY exact proof and scope, not replacement; COMPLETE 200 only after verified exact new credential effect. One-time exact challenge, expiry, rate limit and provider conditional. Rejected/unconfirmed effect safe Problem, no blind replay; no login or revival. Reconcile exact provider outcome before repeating mutation.; U13: verified identity and existing lifecycle checked using the existing route-specific unauthenticated entry/auth proof. Existing DELETING/DELETED identity does not regain OWN access or auto-recreate an account; any re-registration/identity minimization policy H04 HOLD, non-disclosing response.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A04 DELETE /v1/sessions/current

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 현재 자체 세션 로그아웃 |
| 요구/사용 화면 | US05 / UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 204 |
| 트랜잭션 | TX01A |
| 전환 | KEEP; 서비스 세션 종료; 외부 보존 철회/업무 취소와 구분. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

없음(본문을 보내지 않음).

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

exact own session, invalidate access; not external target delete or other sessions; U02-03: 204 only when exact OWN session invalidation confirmed or already known unusable for exact verified session. Clear local transport; unconfirmed fail closed and safe non-success/UNKNOWN. ST16 independent; PENDING only if required, DISPOSED only exact verified cleanup. No implicit external/work/other-session change.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A05 GET /v1/account

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정·이용 설정 조회 |
| 요구/사용 화면 | US03, US27, US28, US29 / UI08, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 설정/서비스 계정 view, 비밀 아닌 위치 범주만 노출. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`AccountView`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.account_id | 필수 | 참조 UUID | `{}` |
| $.settings | 필수 | 참조 Settings | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "account_id": {
      "$ref": "#/$defs/UUID"
    },
    "settings": {
      "$ref": "#/$defs/Settings"
    }
  },
  "required": [
    "account_id",
    "settings"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "account_id": "550e8400-e29b-41d4-a716-446655440000",
  "settings": {
    "preview_enabled": true
  }
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner only; whitelisted profile/preferences, no credentials; U02-01/04: U01-03 exact current OWN permission; effective preview_enabled explicit (absent stored value => true). Local restore default false while held; allowed provider profile projection HOLD; no secret. Current read does not prove previous command committed.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A06 PATCH /v1/account

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자체 계정·이용 설정 변경 |
| 요구/사용 화면 | US03, US27 / UI08 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX01A |
| 전환 | HOLD; Q06 설정 변경 미정; 기존 지원 범위 확대 금지. |
| 구현 코드 경로 | 확인한 HTTP 파일에서 미발견 |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`SettingsPatch`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $.patch | 필수 | object | `{"type":"object","minProperties":1,"additionalProperties":false}` |
| $.patch.preview_enabled | 선택 | boolean | `{"type":"boolean"}` |
| $.patch.local_restore_enabled | 선택 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    },
    "patch": {
      "type": "object",
      "properties": {
        "preview_enabled": {
          "type": "boolean"
        },
        "local_restore_enabled": {
          "type": "boolean"
        }
      },
      "minProperties": 1,
      "additionalProperties": false
    }
  },
  "required": [
    "request_key",
    "patch"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example",
  "patch": {
    "preview_enabled": true
  }
}
```

### 정상 응답

**`SettingsUpdateResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"ACCOUNT_SETTINGS_UPDATE"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "ACCOUNT_SETTINGS_UPDATE"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner; explicit allowed fields; no account identity/credential overwrite; preview not approval; account settings schema only; own profile field whitelist depends on auth-provider/approved policy; cannot claim unspecified editable profile fields.; preview_enabled default true; false may omit separate preview presentation only, exact review values/effects/impact/approval always required.; U02-04: ACCOUNT_SETTINGS_UPDATE uses existing exact owner/kind/request_key/digest receipt before mutation; same key/different digest conflict; atomic whitelisted changed keys plus receipt. No unrelated keys overwritten. Reject schema_version/client identity, local_restore_enabled true while OV07/HOLD. Unknown response => A15 exact receipt, A05 current values separately; no blind replay/new key. US03 profile edit HOLD until provider/field contract verified.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.

기존 `ACCOUNT_SETTINGS_UPDATE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A07 GET /v1/lessons

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 활성 레슨 통합 목록 |
| 요구/사용 화면 | US07, US08, US11 / UI02 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 목록/빈 레슨, 기존 DraftSummary 세대/ID 필드 호환. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

없음(본문을 보내지 않음).

### 쿼리

**`LessonListQueryV10`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.view | 필수 | 조건/분기 | `{"enum":["ALL","LATEST","DRAFT"]}` |
| $.limit | 선택 | integer | `{"type":"integer","minimum":1,"maximum":100}` |
| $.cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "view": {
      "enum": [
        "ALL",
        "LATEST",
        "DRAFT"
      ]
    },
    "limit": {
      "type": "integer",
      "minimum": 1,
      "maximum": 100
    },
    "cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    }
  },
  "required": [
    "view"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "view": "ALL"
}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`LessonListV10`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.items | 필수 | array | `{"type":"array"}` |
| $.items[] | 요소 | 참조 LessonListItemV10 | `{}` |
| $.next_cursor | 선택 | string | `{"type":"string","minLength":1,"maxLength":256}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "items": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/LessonListItemV10"
      }
    },
    "next_cursor": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    }
  },
  "required": [
    "items"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "items": []
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

FC07 ALL/LATEST/DRAFT, active owned row including empty; exact copy existence, filter-scoped cursor, no external access.; U03-02: exact OWN owner and ACTIVE row; ALL includes empty, DRAFT/LATEST predicates actual copy presence. Cursor bound to owner+filter+order, reject invalid/mismatched cursor. Read error never empty list; no storage write.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A09 GET /v1/lessons/{lesson_id}

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 정확 레슨 존재 및 최신본 조회 |
| 요구/사용 화면 | US07, US08, US11, US14, US17, US20 / UI03, UI04, UI05, UIX02 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; 3본과 자료/빈 레슨, 기존 응답 호환. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A09Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`LessonDetailQuery`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.include_latest | 선택 | boolean | `{"type":"boolean"}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "include_latest": {
      "type": "boolean"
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

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`LessonDetail`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |
| $.copies | 필수 | 참조 CopyPresence | `{}` |
| $.latest | 선택 | 참조 LatestContent | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"copies":{"properties":{"latest":{"const":false}}}}},"then":{"not":{"required":["latest"]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "copies": {
      "$ref": "#/$defs/CopyPresence"
    },
    "latest": {
      "$ref": "#/$defs/LatestContent"
    }
  },
  "required": [
    "lesson_id",
    "copies"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "copies": {
            "properties": {
              "latest": {
                "const": false
              }
            }
          }
        }
      },
      "then": {
        "not": {
          "required": [
            "latest"
          ]
        }
      }
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "copies": {
    "latest": true,
    "draft": false,
    "applied": true
  }
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

Owned ACTIVE even if copies empty; latest content only if present and requested; no fabricated value; no DRAFT content or APPLIED facts by default; exact 404 only missing/foreign/inactive.; U03-02: exact authorized read; if include_latest=true and LATEST present return its actual content/revision; absent copy vs omitted content distinct. Store error not 404/absence. No current value inferred from another read.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A10 GET /v1/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 편집본 및 편집 기준 조회 |
| 요구/사용 화면 | US07, US08, US10, US11, US14, US13, US20 / UI03, UI04, UIX02, UI05 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200 |
| 트랜잭션 | read |
| 전환 | PROJECTION; DraftRead token/generation/basis 의존 제거 후보; wire adapter. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A10Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`DraftRead`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |
| $.base_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.draft_generation | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.edit_id | 필수 | 조건/분기 | `{}` |
| $.edit_id (anyOf 1) | 분기 | 참조 UUID | `{}` |
| $.edit_id (anyOf 2) | 분기 | null | `{"type":"null"}` |
| $.save_token | 필수 | 조건/분기 | `{}` |
| $.save_token (anyOf 1) | 분기 | 참조 DraftSaveToken | `{}` |
| $.save_token (anyOf 2) | 분기 | null | `{"type":"null"}` |
| $.content | 선택 | 참조 LessonContent | `{}` |
| $.current_latest_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"edit_id":{"type":"null"}}},"then":{"properties":{"save_token":{"type":"null"}},"not":{"required":["content"]}},"else":{"required":["content"],"properties":{"draft_generation":{"type":"integer","minimum":1,"maximum":9007199254740991}}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "base_revision": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "draft_generation": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "edit_id": {
      "anyOf": [
        {
          "$ref": "#/$defs/UUID"
        },
        {
          "type": "null"
        }
      ]
    },
    "save_token": {
      "anyOf": [
        {
          "$ref": "#/$defs/DraftSaveToken"
        },
        {
          "type": "null"
        }
      ]
    },
    "content": {
      "$ref": "#/$defs/LessonContent"
    },
    "current_latest_revision": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    }
  },
  "required": [
    "lesson_id",
    "base_revision",
    "draft_generation",
    "edit_id",
    "save_token",
    "current_latest_revision"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "edit_id": {
            "type": "null"
          }
        }
      },
      "then": {
        "properties": {
          "save_token": {
            "type": "null"
          }
        },
        "not": {
          "required": [
            "content"
          ]
        }
      },
      "else": {
        "required": [
          "content"
        ],
        "properties": {
          "draft_generation": {
            "type": "integer",
            "minimum": 1,
            "maximum": 9007199254740991
          }
        }
      }
    }
  ],
  "description": "A10 authorized ACTIVE lesson current view only. Open edit_id with save_token=null denotes verified imported legacy DRAFT with unknown past token; positive generation and actual content required. Closed edit_id=null requires null token and no content. Do not synthesize token or mutate on read. Non-null token remains 1..64 characters."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": null,
  "save_token": null,
  "current_latest_revision": 0
}
```

### 오류 응답

**`Problem`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.code | 필수 | string | `{"type":"string","minLength":1}` |
| $.message | 필수 | string | `{"type":"string","minLength":1}` |
| $.reason_code | 선택 | string | `{"type":"string","minLength":1}` |
| $.field_path | 선택 | 참조 Pointer | `{}` |
| $.retry_allowed | 선택 | 조건/분기 | `{"const":false}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "code": {
      "type": "string",
      "minLength": 1
    },
    "message": {
      "type": "string",
      "minLength": 1
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "field_path": {
      "$ref": "#/$defs/Pointer"
    },
    "retry_allowed": {
      "const": false
    }
  },
  "required": [
    "code",
    "message"
  ],
  "additionalProperties": false,
  "description": "Safe exact route/phase and catalog-coded error; message and reason from reviewed mapping, no raw provider/body/secret/stack text. retry_allowed=false never authorizes automatic retry; exact same command lookup/replay and independently allowed new read/request remain distinct."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

owner; when no open draft, basis and edit_id=null distinguished from stored DRAFT; draft-only legal; no-open-edit basis contains no invented content, exact retained generation and base revision; no latest read side effect.; U03-02/03: current_latest_revision separately projected from current row; base_revision is stored DRAFT base if open, current latest revision if absent (0 only never confirmed latest). No-open keeps generation, null edit/token, no content. Existing stale DRAFT readable, not silently rebased; only actual conflict requires explicit choice. No write.; U05: current view not old command proof; after latest commit preserve stored DRAFT basis, show current LATEST independently. No unnecessary choice when exact content is equivalent and no actual conflict.; U13: Current owner and exact active/authorized scope required for ordinary read/write; accepted account retirement denies general OWN use/recovery, no post-loss result lookup. Retained proof not active access. A15 authorized historical receipt for exact command distinct from current state; A26 only minimal exact lesson retirement state where owner remains active. Scope-specific reads not automatically blocked by unrelated pending deletion.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.; DR-01: verified imported open legacy DRAFT has non-null edit_id, positive generation, actual content/basis and save_token=null; no-open retains null edit_id/token and no content. A10 only read; no token backfill, no old receipt inference.

기존 요청별 guard와 읽기/변경 경계를 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A11 PUT /v1/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 자동·명시 임시저장 |
| 요구/사용 화면 | US06, US08, US09, US10, US14, US20, US26, US18 / UI04, UI05, UIX02 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX01B |
| 전환 | CHANGE; DRAFT 내용과 기존 lesson ID 또는 신규 식별 참조; 접수 순서. save_token 필수 제거 후보. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A11Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`DraftSave`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.base_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.draft_generation | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $.content | 필수 | 참조 LessonContent | `{}` |
| $.save_token | 필수 | 참조 DraftSaveToken | `{}` |
| $.edit_id | 필수 | 조건/분기 | `{}` |
| $.edit_id (anyOf 1) | 분기 | 참조 UUID | `{}` |
| $.edit_id (anyOf 2) | 분기 | null | `{"type":"null"}` |
| $.mode | 필수 | 조건/분기 | `{"enum":["CREATE","UPDATE"]}` |
| $.trigger | 필수 | 조건/분기 | `{"enum":["AUTO","EXPLICIT"]}` |
| $.rebase | 선택 | boolean | `{"type":"boolean"}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"mode":{"const":"CREATE"}}},"then":{"properties":{"base_revision":{"const":0},"draft_generation":{"const":0},"edit_id":{"type":"null"},"rebase":{"const":false}}}}` |
| $ (allOf 2) | 분기 | 조건/분기 | `{"if":{"properties":{"rebase":{"const":true}},"required":["rebase"]},"then":{"properties":{"mode":{"const":"UPDATE"},"edit_id":{"$ref":"#/$defs/UUID"}}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "base_revision": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "draft_generation": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "content": {
      "$ref": "#/$defs/LessonContent"
    },
    "save_token": {
      "$ref": "#/$defs/DraftSaveToken"
    },
    "edit_id": {
      "anyOf": [
        {
          "$ref": "#/$defs/UUID"
        },
        {
          "type": "null"
        }
      ]
    },
    "mode": {
      "enum": [
        "CREATE",
        "UPDATE"
      ]
    },
    "trigger": {
      "enum": [
        "AUTO",
        "EXPLICIT"
      ]
    },
    "rebase": {
      "type": "boolean"
    }
  },
  "required": [
    "base_revision",
    "draft_generation",
    "content",
    "edit_id",
    "save_token",
    "mode",
    "trigger"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "mode": {
            "const": "CREATE"
          }
        }
      },
      "then": {
        "properties": {
          "base_revision": {
            "const": 0
          },
          "draft_generation": {
            "const": 0
          },
          "edit_id": {
            "type": "null"
          },
          "rebase": {
            "const": false
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "rebase": {
            "const": true
          }
        },
        "required": [
          "rebase"
        ]
      },
      "then": {
        "properties": {
          "mode": {
            "const": "UPDATE"
          },
          "edit_id": {
            "$ref": "#/$defs/UUID"
          }
        }
      }
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "base_revision": 0,
  "draft_generation": 0,
  "content": {
    "schema_version": "v2",
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "기타 레슨"
      }
    },
    "overrides": {}
  },
  "save_token": "mock-draft-save",
  "edit_id": null,
  "mode": "CREATE",
  "trigger": "EXPLICIT"
}
```

### 정상 응답

**`DraftSaveResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.receipt | 필수 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $.receipt (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $.receipt (oneOf 2) | 분기 | 참조 Pending | `{}` |
| $.current_draft | 선택 | 참조 Draft | `{}` |
| $ (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"receipt":{"properties":{"state":{"const":"COMMITTED"}},"required":["state"]}}},"else":{"not":{"required":["current_draft"]}}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "receipt": {
      "oneOf": [
        {
          "allOf": [
            {
              "$ref": "#/$defs/ScopedReceipt"
            },
            {
              "properties": {
                "kind": {
                  "const": "DRAFT_SAVE"
                }
              }
            }
          ]
        },
        {
          "$ref": "#/$defs/Pending"
        }
      ]
    },
    "current_draft": {
      "$ref": "#/$defs/Draft"
    }
  },
  "required": [
    "receipt"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "receipt": {
            "properties": {
              "state": {
                "const": "COMMITTED"
              }
            },
            "required": [
              "state"
            ]
          }
        }
      },
      "else": {
        "not": {
          "required": [
            "current_draft"
          ]
        }
      }
    }
  ],
  "description": "A11 immutable exact receipt independent of current projection. Optional current_draft must satisfy strict Draft; if unavailable or current legacy draft cannot satisfy strict schema omit and use A10. First valid legacy token establishment is changed=true even if content and basis equal."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "receipt": {
    "command_id": "550e8400-e29b-41d4-a716-446655440000",
    "state": "RESERVED"
  }
}
```

### 오류 응답

**`DraftSaveError`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 Problem | `{}` |
| $ (oneOf 1) (allOf 2).code | 선택 | 조건/분기 | `{"not":{"const":"DRAFT_BASIS_CONFLICT"}}` |
| $ (oneOf 2) | 분기 | 참조 DraftBasisConflict | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/Problem"
        },
        {
          "properties": {
            "code": {
              "not": {
                "const": "DRAFT_BASIS_CONFLICT"
              }
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/DraftBasisConflict"
    }
  ],
  "description": "Scoped storage write error (A11/A12/A13). Typed current basis conflict or safe generic Problem; command key conflict distinct from basis conflict; consult exact A15 result when uncertain."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

U03: explicit CREATE or UPDATE; CREATE exact stable unused candidate UUID with base/generation=0, edit_id=null, first valid save + ACTIVE/owner/DRAFT in same transaction; UPDATE never creates missing/inactive row. Trusted owner/current permission and current row/candidate lock, non-reuse/retirement fence; exact generation/edit and latest basis; if open draft base stale, explicit rebase=true with current verified revision and user selection, no automatic merge. DRAFT_SAVE uses existing command_records with save_token as request_key; exact digest includes all scoped inputs, replay before stale, same key other content conflict, pending/expired unknown not new write. 200 exact immutable receipt, optional separate current_draft only if current owner/ACTIVE; 202 reserved. Same actual value/basis distinct valid save may confirm changed=false without rotating generation/token only after a real last_save_token exists; first valid legacy NULL normalization is an actual metadata change. Store changed=true only actual write; latest/applied untouched. Exact owned active basis conflict typed has_open_draft/current generation/latest revision; no foreign disclosure. Trigger AUTO/EXPLICIT same effect, no external-required completeness on valid draft.; U04: exact catalog key/scope and VALUE/CLEAR/absent semantics; retain unedited fields in current full-copy payload; target override requires exact verified owned lesson/target/platform binding. Validate partial typed data and internal material/use scope, not external form completeness. Lock and protect other copy/work references; reject unqualified refs without mutating valid copy.; U05: exact receipt is authority for old command, not current last_save_token or generation inference. Reserved/unknown fence exact conflicting write; known outcome/current basis separate. No auto replay/new key. Use shared typed basis conflict and resolved noncommit distinction.; U09 explicit reuse D-021/D-022: exact selected copy and application scope, typed user-selected semantic values only; preserve unselected fields, apply existing full-copy and current basis/CAS/rights guard. No automatic copy promotion, reuse of unverified native presentation, APPLIED write or external approval. Receipt independent of work preparation.; U13: Same owner/exact resource conflict check against confirmed RESERVED retirement/unlink and current lifecycle before any conflicting copy/reference write or acquisition; no new refs to RETIRING/DISPOSED material; no blanket block of unrelated scope, immutable receipt replay remains separately authorized.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; R02 TASK-060: DraftSave.save_token required opaque 1..64. Only controlled migration of verified existing data may introduce a NULL open DRAFT; no normal save introduces NULL. A10 DraftRead permits legacy NULL on an open edit. First valid non-replayed A11 on that edit establishes real token even for identical content/basis (changed=true, same edit_id, generation increments once, receipt atomic). Thereafter ordinary equal-content/basis save is no-change. A11 optional current_draft uses strict Draft; omit it if legacy current view cannot satisfy strict schema and read A10 separately. On stale closed draft report actual has_open_draft=false/edit_id=null/current basis; no phantom draft. Exact original receipt before stale; equality of current body not command proof.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.; DR-02: validate CAS/edit/basis/rights before first legacy token establishment. Stale/failed/conflicting/pending/replay does not normalize. No-change after real token only.; Exact shared nonblank Unicode scalar key, no NUL, 64/256 bounds, reversible transport, no normalization; invalid before reservation.

기존 `DRAFT_SAVE` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A12 POST /v1/lessons/{lesson_id}/latest

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 명시 최신본 확정 저장 |
| 요구/사용 화면 | US06, US09, US12, US14, US17, US20, US26 / UI04, UI05, UIX02 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | json |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX01B |
| 전환 | CHANGE; 명시 LATEST 입력/선택 본, 기존 FROM_DRAFT 등 정확 승인된 값 보존, key 제거 후보. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A12Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

없음(본문을 보내지 않음).

### 요청 JSON/manifest

**`LatestCommit`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 1).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 1).base_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $ (oneOf 1).draft_generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $ (oneOf 1).edit_id | 필수 | 참조 UUID | `{}` |
| $ (oneOf 1).mode | 필수 | 조건/분기 | `{"const":"FROM_DRAFT"}` |
| $ (oneOf 2) | 분기 | object | `{"type":"object","additionalProperties":false}` |
| $ (oneOf 2).mode | 필수 | 조건/분기 | `{"const":"CREATE"}` |
| $ (oneOf 2).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 2).content | 필수 | 참조 LessonContent | `{}` |
| $ (oneOf 3) | 분기 | object | `{"type":"object","additionalProperties":false,"dependentRequired":{"draft_generation":["edit_id"],"edit_id":["draft_generation"]}}` |
| $ (oneOf 3).mode | 필수 | 조건/분기 | `{"const":"UPDATE_CONTENT"}` |
| $ (oneOf 3).request_key | 필수 | 참조 CommandRequestKey | `{}` |
| $ (oneOf 3).base_revision | 필수 | integer | `{"type":"integer","minimum":0,"maximum":9007199254740991}` |
| $ (oneOf 3).content | 필수 | 참조 LessonContent | `{}` |
| $ (oneOf 3).draft_generation | 선택 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $ (oneOf 3).edit_id | 선택 | 참조 UUID | `{}` |
| $ (oneOf 3).rebase | 선택 | boolean | `{"type":"boolean"}` |
| $ (oneOf 3) (allOf 1) | 분기 | 조건/분기 | `{"if":{"properties":{"rebase":{"const":true}},"required":["rebase"]},"then":{"required":["draft_generation","edit_id"]}}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "type": "object",
      "properties": {
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        },
        "base_revision": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        },
        "draft_generation": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        "edit_id": {
          "$ref": "#/$defs/UUID"
        },
        "mode": {
          "const": "FROM_DRAFT"
        }
      },
      "required": [
        "request_key",
        "base_revision",
        "draft_generation",
        "edit_id",
        "mode"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "mode": {
          "const": "CREATE"
        },
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        },
        "content": {
          "$ref": "#/$defs/LessonContent"
        }
      },
      "required": [
        "mode",
        "request_key",
        "content"
      ],
      "additionalProperties": false
    },
    {
      "type": "object",
      "properties": {
        "mode": {
          "const": "UPDATE_CONTENT"
        },
        "request_key": {
          "$ref": "#/$defs/CommandRequestKey"
        },
        "base_revision": {
          "type": "integer",
          "minimum": 0,
          "maximum": 9007199254740991
        },
        "content": {
          "$ref": "#/$defs/LessonContent"
        },
        "draft_generation": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9007199254740991
        },
        "edit_id": {
          "$ref": "#/$defs/UUID"
        },
        "rebase": {
          "type": "boolean"
        }
      },
      "required": [
        "mode",
        "request_key",
        "base_revision",
        "content"
      ],
      "additionalProperties": false,
      "dependentRequired": {
        "draft_generation": [
          "edit_id"
        ],
        "edit_id": [
          "draft_generation"
        ]
      },
      "allOf": [
        {
          "if": {
            "properties": {
              "rebase": {
                "const": true
              }
            },
            "required": [
              "rebase"
            ]
          },
          "then": {
            "required": [
              "draft_generation",
              "edit_id"
            ]
          }
        }
      ],
      "description": "No draft pair means selected current LATEST/blank editing basis, independent of DRAFT. Pair means exact selected DRAFT basis; rebase=true only resolved explicit selection of current latest when actual stale draft conflict."
    }
  ],
  "description": "Explicit LATEST only; direct update no mandatory intermediate draft. Exact selected input and verified basis; no automatic draft disposal or external approval."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "request_key": "example",
  "base_revision": 0,
  "draft_generation": 1,
  "edit_id": "550e8400-e29b-41d4-a716-446655440000",
  "mode": "FROM_DRAFT"
}
```

### 정상 응답

**`LatestCommitResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"LATEST_COMMIT"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "LATEST_COMMIT"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`DraftSaveError`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 Problem | `{}` |
| $ (oneOf 1) (allOf 2).code | 선택 | 조건/분기 | `{"not":{"const":"DRAFT_BASIS_CONFLICT"}}` |
| $ (oneOf 2) | 분기 | 참조 DraftBasisConflict | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/Problem"
        },
        {
          "properties": {
            "code": {
              "not": {
                "const": "DRAFT_BASIS_CONFLICT"
              }
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/DraftBasisConflict"
    }
  ],
  "description": "Scoped storage write error (A11/A12/A13). Typed current basis conflict or safe generic Problem; command key conflict distinct from basis conflict; consult exact A15 result when uncertain."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

Explicit commit not version archive; exact receipt and rights validation; no automatic external change; no blanket DRAFT deletion.; LATEST_COMMIT receipt before stale validation; current access/work/link projections separate.; U03-01/B15: CREATE variant accepts exact first valid explicit latest content, no prior DRAFT required, same unused candidate UUID/owner/non-reuse/collision fence and atomic LATEST+ACTIVE+receipt; generation remains 0, no invented DRAFT/APPLIED. FROM_DRAFT preserves existing exact basis/edit guard. U05 completes remaining latest commit and discard paths.; U04: same typed catalog/role/reference validation as A11 on selected exact input; no external completeness or publication approval inferred from internal save; U05 completes explicit save semantics.; U05: CREATE first valid LATEST; FROM_DRAFT exact stored selected basis; UPDATE_CONTENT current explicit typed editing input for existing lesson, no mandatory intermediate DRAFT. Require current LATEST revision and exact DRAFT generation/edit_id only when selected input depends on DRAFT; stale selected DRAFT basis requires explicit resolved selection, no silent merge. FROM_DRAFT stale but exact equality with current LATEST may confirm no-change without extra choice; other stale basis conflict. Under owner/current scope lock actual LATEST change increments revision; equal after validation no-change. DRAFT/base/generation, APPLIED and accepted work untouched. Exact LATEST_COMMIT receipt (changed + committed revision + observed draft generation at commit), current A09 separately. Use typed current basis conflict only on verified owned ACTIVE row. Save intent not approval, dependent work follows only verified current LATEST and applicable review.; U09 explicit reuse D-021/D-022: exact selected copy and application scope, typed user-selected semantic values only; preserve unselected fields, apply existing full-copy and current basis/CAS/rights guard. No automatic copy promotion, reuse of unverified native presentation, APPLIED write or external approval. Receipt independent of work preparation.; U13: Same owner/exact resource conflict check against confirmed RESERVED retirement/unlink and current lifecycle before any conflicting copy/reference write or acquisition; no new refs to RETIRING/DISPOSED material; no blanket block of unrelated scope, immutable receipt replay remains separately authorized.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; R02 TASK-060: exact current draft presence and actual edit_id on conflict. Closed draft => false/null, do not recreate or show stale draft. Exact receipt authority maintained.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 `LATEST_COMMIT` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

## A13 DELETE /v1/lessons/{lesson_id}/draft

| 항목 | 값 |
| --- | --- |
| 호출 목적 | 정확 편집본 폐기 |
| 요구/사용 화면 | US13, US14 / UI03, UI04, UIX03 |
| 인증 | 검증된 서비스 인증 주체; 현행 모의 인증은 별도 |
| 요청 형식 | 본문 없음 |
| 성공 상태 | 200, 202 |
| 트랜잭션 | TX01B |
| 전환 | CHANGE; 정확 편집본 삭제, 빈 레슨 허용; 다른 본 유지. |
| 구현 코드 경로 | 등록 코드 존재(조건부 구성; 계약 전체 일치 미확인) |

### 경로 파라미터

**`A13Path`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.lesson_id | 필수 | 참조 UUID | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "lesson_id"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

### 쿼리

**`DraftDiscard`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | object | `{"type":"object","additionalProperties":false}` |
| $.draft_generation | 필수 | integer | `{"type":"integer","minimum":1,"maximum":9007199254740991}` |
| $.edit_id | 필수 | 참조 UUID | `{}` |
| $.request_key | 필수 | 참조 CommandRequestKey | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "type": "object",
  "properties": {
    "draft_generation": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "edit_id": {
      "$ref": "#/$defs/UUID"
    },
    "request_key": {
      "$ref": "#/$defs/CommandRequestKey"
    }
  },
  "required": [
    "draft_generation",
    "edit_id",
    "request_key"
  ],
  "additionalProperties": false
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "draft_generation": 1,
  "edit_id": "550e8400-e29b-41d4-a716-446655440000",
  "request_key": "PL01"
}
```

### 요청 JSON/manifest

없음(본문을 보내지 않음).

### 정상 응답

**`DraftDiscardResult`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 ScopedReceipt | `{}` |
| $ (oneOf 1) (allOf 2).kind | 선택 | 조건/분기 | `{"const":"DRAFT_DISCARD"}` |
| $ (oneOf 2) | 분기 | 참조 Pending | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/ScopedReceipt"
        },
        {
          "properties": {
            "kind": {
              "const": "DRAFT_DISCARD"
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/Pending"
    }
  ]
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "command_id": "550e8400-e29b-41d4-a716-446655440000",
  "state": "RESERVED"
}
```

### 오류 응답

**`DraftSaveError`**

| 필드 경로 | 필수/선택 | 타입 | 제약/분기 |
| --- | --- | --- | --- |
| $ | 루트 | 조건/분기 | `{}` |
| $ (oneOf 1) | 분기 | 조건/분기 | `{}` |
| $ (oneOf 1) (allOf 1) | 분기 | 참조 Problem | `{}` |
| $ (oneOf 1) (allOf 2).code | 선택 | 조건/분기 | `{"not":{"const":"DRAFT_BASIS_CONFLICT"}}` |
| $ (oneOf 2) | 분기 | 참조 DraftBasisConflict | `{}` |

정확한 루트 JSON Schema(중첩 `$ref`는 공용 타입 명세 참조):

```json
{
  "oneOf": [
    {
      "allOf": [
        {
          "$ref": "#/$defs/Problem"
        },
        {
          "properties": {
            "code": {
              "not": {
                "const": "DRAFT_BASIS_CONFLICT"
              }
            }
          }
        }
      ]
    },
    {
      "$ref": "#/$defs/DraftBasisConflict"
    }
  ],
  "description": "Scoped storage write error (A11/A12/A13). Typed current basis conflict or safe generic Problem; command key conflict distinct from basis conflict; consult exact A15 result when uncertain."
}
```

구조 예시(합성, 실제 업무 성공 아님):

```json
{
  "code": "INVALID_REQUEST",
  "message": "요청 형식을 확인해 주세요."
}
```

### 검증·권한 및 실행 규칙

U05: explicit exact owned ACTIVE DRAFT discard; exact generation/edit_id and applicable reference protection; DRAFT_DISCARD command key/digest reserve/replay before stale check, same key different input conflict. Actual discard removes only DRAFT key/ref, clears last_save_token, increments retained generation once. Exact immutable receipt identifies discarded edit and resulting generation; A10 separately current draft. Replay after new edit returns prior receipt and never deletes new edit; new command with absent/stale target rejects, not inferred success. No LATEST/APPLIED/lesson/work/physical deletion. Unknown blocks only exact conflicting writes until resolution. DELETE query, no request body.; U13: Same owner/exact resource conflict check against confirmed RESERVED retirement/unlink and current lifecycle before any conflicting copy/reference write or acquisition; no new refs to RETIRING/DISPOSED material; no blanket block of unrelated scope, immutable receipt replay remains separately authorized.; Team integration CP-11: accepted LESSON_RETIRE fences new ordinary lesson-scoped create/edit/save/reprepare/admission and new refs. Existing receipt replay/authorized read and exact original-result verification are separate. No unrelated scope block.; R02 TASK-060: actual closed/open basis conflict; same retirement and exact receipt guards. No automatic restore.; LC-02/03: 일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

기존 `DRAFT_DISCARD` 명령 기록·정확 재조회 규칙을 적용한다. 경로별 HTTP 오류 상태와 타임아웃의 정확 대응 중 원 계약에 없는 값은 미확정. 신규 v2에 기존 명령 키를 일괄 요구하지 않는다.

