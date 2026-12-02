# DB JSONB 상세 사전 04 — RB-03

[물리 DB 설계서](DB-DESIGN-MENTOR-RB03.md) · [JSONB 구조 인덱스](DB-JSON-INDEX-RB03.md) · [필드 카탈로그](DB-FIELD-CATALOG-RB03.md). 기준 `d81081486b7f14b277c367d5b1fdac882022b247`. 활성 exchange-v03의 참조 구조에서 직접 전개. 의미 설명은 기존 데이터 사전·고정 구조 사전·활성 설명을 활용하고, 미정의 설명은 표시한다. 예시는 구조 확인용 합성 값(개별 스키마 subset 검사)이며 실제 DB row 또는 외부 효과 증거 아님. 필수는 해당 객체 내 required, 조건부 필수·금지·동적 key는 활성 원문 조건이 우선. SQL NULL과 JSON null 및 key 부재는 서로 다름.

## SCHEMA-Catalog_observed_credential

관측 강사 이력; 원본 증빙 자료와 구별

**형식:** object · **제약:** 필수 키 `kind`, `label`; 정의 외 키 금지; 키 `kind`, `label`, `organization`, `period`, `proof_display`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 이력 구분 | 필수 | string | 허용 `SECONDARY_EDUCATION`, `EDUCATION`, `TRAINING`, `EXPERIENCE`, `QUALIFICATION`, `OTHER_VERIFIED` | `"SECONDARY_EDUCATION"` |
| `label` | 표시 이력 | 필수 | string | 최소 길이 1 | `"mock-code"` |
| `organization` | 표시 기관 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |
| `period` | 표시 기간 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |
| `proof_display` | 관측 공개 증빙 정보; no auto-import | 선택/조건부 | array | 최소 원소 0; 원소: [Catalog_observed_media](DB-JSON-03-RB03.md#schema-catalog_observed_media) 참조 [Catalog_observed_media](DB-JSON-03-RB03.md#schema-catalog_observed_media) | `[]` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "SECONDARY_EDUCATION",
  "label": "mock-code"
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
    "proof_display": {
      "type": "array",
      "minItems": 0,
      "items": {
        "$ref": "#/$defs/Catalog_observed_media"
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

## SCHEMA-Catalog_prerequisite

실제 확인한 업무 전제 상태. 신분증·정산 계좌·결제 정보는 저장하지 않음

**형식:** object · **제약:** 필수 키 `kind`, `verdict`, `evidence_id`; 정의 외 키 금지; 키 `kind`, `verdict`, `display_code`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 조건 유형 | 필수 | string | 허용 `MEMBER_TYPE`, `EXPERT_PROFILE`, `VERIFICATION`, `SETTLEMENT`, `OTHER_VERIFIED` | `"MEMBER_TYPE"` |
| `verdict` | 확인 여부 | 필수 | string | 허용 `SATISFIED`, `NOT_SATISFIED`, `UNKNOWN` | `"SATISFIED"` |
| `display_code` | 확인된 회원 유형 등 비민감 코드 | 선택/조건부 | string | 최소 길이 1 | `"mock-code"` |
| `evidence_id` | 근거 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "MEMBER_TYPE",
  "verdict": "SATISFIED",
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
        "MEMBER_TYPE",
        "EXPERT_PROFILE",
        "VERIFICATION",
        "SETTLEMENT",
        "OTHER_VERIFIED"
      ]
    },
    "verdict": {
      "type": "string",
      "enum": [
        "SATISFIED",
        "NOT_SATISFIED",
        "UNKNOWN"
      ]
    },
    "display_code": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "kind",
    "verdict",
    "evidence_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_shared_links

일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

**형식:** object · **제약:** 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_shared_link](DB-JSON-04-RB03.md#schema-store_shared_link) 참조 [Store_shared_link](DB-JSON-04-RB03.md#schema-store_shared_link)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | [Store_shared_link](DB-JSON-04-RB03.md#schema-store_shared_link) | 참조 [Store_shared_link](DB-JSON-04-RB03.md#schema-store_shared_link) | `{"link_state":"LINKED","binding_token":"00000000-0000-4000-8000-000000000011","scope":"/lesson/title","evidence_id":"00000000-0000-4000-8000-000000000011"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "propertyNames": {
    "$ref": "#/$defs/UUID"
  },
  "additionalProperties": {
    "$ref": "#/$defs/Store_shared_link"
  },
  "description": "일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변."
}
```

</details>

## SCHEMA-Store_shared_link

정확 공유 외부 프로필 관리 관계

**형식:** object · **제약:** 필수 키 `link_state`, `binding_token`, `scope`, `evidence_id`; 정의 외 키 금지; 키 `link_state`, `binding_token`, `scope`, `evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `link_state` | ST14 | 필수 | string | 허용 `LINKED`, `UNLINKED` | `"LINKED"` |
| `binding_token` | 정확 연결 guard | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `scope` | 관계 범위 | 필수 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |
| `evidence_id` | 검증 연결 근거 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "link_state": "LINKED",
  "binding_token": "00000000-0000-4000-8000-000000000011",
  "scope": "/lesson/title",
  "evidence_id": "00000000-0000-4000-8000-000000000011"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "link_state": {
      "type": "string",
      "enum": [
        "LINKED",
        "UNLINKED"
      ]
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
    },
    "scope": {
      "$ref": "#/$defs/Pointer"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "link_state",
    "binding_token",
    "scope",
    "evidence_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_media_meta

파일 규격·권리·용도

**형식:** object · **제약:** 필수 키 `rights_state`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `width`, `height`, `duration_ms`, `rights_state`, `rights_evidence_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `width` | 픽셀 가로 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `652` |
| `height` | 픽셀 세로 | 선택/조건부 | integer | 최소 1; 최대 9007199254740991 | `488` |
| `duration_ms` | 재생 시간 밀리초 | 선택/조건부 | integer | 최소 0; 최대 9007199254740991 | `1000` |
| `rights_state` | 권리 확인 구분 | 필수 | string | 허용 `NEEDS_CONFIRMATION`, `CONFIRMED`, `DENIED` | `"NEEDS_CONFIRMATION"` |
| `rights_evidence_id` | 권리 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "rights_state": "NEEDS_CONFIRMATION"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "width": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "height": {
      "type": "integer",
      "minimum": 1,
      "maximum": 9007199254740991
    },
    "duration_ms": {
      "type": "integer",
      "minimum": 0,
      "maximum": 9007199254740991
    },
    "rights_state": {
      "type": "string",
      "enum": [
        "NEEDS_CONFIRMATION",
        "CONFIRMED",
        "DENIED"
      ]
    },
    "rights_evidence_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "rights_state"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "rights_state": {
            "const": "CONFIRMED"
          }
        },
        "required": [
          "rights_state"
        ]
      },
      "then": {
        "required": [
          "rights_evidence_id"
        ]
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_cleanup

실제 파기 예약 및 확인 근거

**형식:** object · **제약:** 필수 키 `reservation_id`; 정의 외 키 금지; 키 `reservation_id`, `evidence_id`, `checked_at`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `reservation_id` | 정확 정리 예약 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `evidence_id` | 파기/불명 근거 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `checked_at` | 확인 시각 | 선택/조건부 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-01T09:00:00Z"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "reservation_id": "00000000-0000-4000-8000-000000000011"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "reservation_id": {
      "$ref": "#/$defs/UUID"
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "checked_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "reservation_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_access_restriction

Actual verified external account-level permission/security restriction independent of LINKED/UNLINKED, access generation and deletion command reservations. Exact owner/account/platform/env scope and verified reason/evidence; only account-wide issue may restrict entire account. Clear only independent current proof of restored safety; relink or command rejection alone never clears; no grant or credentials. Session-specific issue belongs in access_contexts.

**형식:** object · **제약:** 필수 키 `gate_id`, `scope`, `reason_code`, `evidence_id`, `created_at`; 정의 외 키 금지; 키 `gate_id`, `scope`, `reason_code`, `evidence_id`, `created_at`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `gate_id` | 제한 사건 ID | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `scope` | 정확 영향 | 필수 | 조건/상위 구조로 결정 | 추가 조건은 하단 활성 원문 | `{"external_account_id":"00000000-0000-4000-8000-000000000011"}` |
| `reason_code` | 검증 제한 사유 | 필수 | string | 최소 길이 1 | `"ACCOUNT_PERMISSION_LOST"` |
| `evidence_id` | 결정 근거 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `created_at` | 제한 시작 | 필수 | [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | 참조 [Timestamp](DB-JSON-03-RB03.md#schema-timestamp) | `"2026-12-02T00:00:00Z"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "gate_id": "00000000-0000-4000-8000-000000000011",
  "scope": {
    "external_account_id": "00000000-0000-4000-8000-000000000011"
  },
  "reason_code": "ACCOUNT_PERMISSION_LOST",
  "evidence_id": "00000000-0000-4000-8000-000000000011",
  "created_at": "2026-12-02T00:00:00Z"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "gate_id": {
      "$ref": "#/$defs/UUID"
    },
    "scope": {
      "allOf": [
        {
          "$ref": "#/$defs/Store_record_scope"
        },
        {
          "required": [
            "external_account_id"
          ]
        }
      ]
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "evidence_id": {
      "$ref": "#/$defs/UUID"
    },
    "created_at": {
      "$ref": "#/$defs/Timestamp"
    }
  },
  "required": [
    "gate_id",
    "scope",
    "reason_code",
    "evidence_id",
    "created_at"
  ],
  "additionalProperties": false,
  "description": "Actual verified external account-level permission/security restriction independent of LINKED/UNLINKED, access generation and deletion command reservations. Exact owner/account/platform/env scope and verified reason/evidence; only account-wide issue may restrict entire account. Clear only independent current proof of restored safety; relink or command rejection alone never clears; no grant or credentials. Session-specific issue belongs in access_contexts."
}
```

</details>

## SCHEMA-Store_record_scope

정확 기록 대상; active FK 아닌 보존 참조

**형식:** object · **제약:** 정의 외 키 금지

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `lesson_id` | 관련 정확 lesson_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `target_id` | 관련 정확 target_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `work_id` | 관련 정확 work_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `goal_id` | 관련 정확 goal_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `effect_id` | 관련 정확 effect_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `access_id` | 관련 정확 access_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `material_id` | 관련 정확 material_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `external_account_id` | 관련 정확 external_account_id | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `path` | 정확 범위 | 선택/조건부 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/lesson/title"` |
| `service_component` | 서비스 영향 범위 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `binding_token` | 관측/반영 사건의 당시 검증된 관리 연결 incarnation; history only; 현재 연결 정본과 대조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000012"` |
| `platform_id` | 외부 조회/인증의 정확 플랫폼 | 선택/조건부 | string | 허용 `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` |
| `own_session_ref` | 정확 OWN 세션의 비밀 아닌 감사용 식별 참조 | 선택/조건부 | string | 최소 길이 1; 최대 길이 256 | `"own-session-audit-1"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "lesson_id": {
      "$ref": "#/$defs/UUID"
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "effect_id": {
      "$ref": "#/$defs/UUID"
    },
    "access_id": {
      "$ref": "#/$defs/UUID"
    },
    "material_id": {
      "$ref": "#/$defs/UUID"
    },
    "external_account_id": {
      "$ref": "#/$defs/UUID"
    },
    "path": {
      "$ref": "#/$defs/Pointer"
    },
    "service_component": {
      "type": "string",
      "minLength": 1
    },
    "binding_token": {
      "$ref": "#/$defs/UUID"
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
    "own_session_ref": {
      "type": "string",
      "minLength": 1,
      "maxLength": 256
    }
  },
  "required": [],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_selection

선택 목표 ID별 정본; 선택 확정 이후 정확 집합 동결

**형식:** object · **제약:** 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_goal_selection](DB-JSON-04-RB03.md#schema-store_goal_selection) 참조 [Store_goal_selection](DB-JSON-04-RB03.md#schema-store_goal_selection)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | [Store_goal_selection](DB-JSON-04-RB03.md#schema-store_goal_selection) | 참조 [Store_goal_selection](DB-JSON-04-RB03.md#schema-store_goal_selection) | `{"platform_id":"PL01","goal_key":"PL01-Q01","operation":"READ","query":{"purpose":"STATUS","route":"MANAGEMENT","paths":["/listing"],"prior_query_ref":"00000000-0000-4000-8000-000000000017"},"disposition":"SELECTED","preaccept_phase":"PREPARING"}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "00000000-0000-4000-8000-000000000007": {
    "platform_id": "PL01",
    "goal_key": "PL01-Q01",
    "operation": "READ",
    "external_account_id": "00000000-0000-4000-8000-000000000004",
    "target": {
      "kind": "EXISTING",
      "target_id": "00000000-0000-4000-8000-000000000005",
      "path": "/listing"
    },
    "query": {
      "purpose": "STATUS",
      "route": "MANAGEMENT",
      "paths": [
        "/listing"
      ]
    },
    "disposition": "ACCEPTED"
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
    "$ref": "#/$defs/Store_goal_selection"
  }
}
```

</details>

## SCHEMA-Store_goal_selection

한 요청 내부의 목표 지정 및 선택 처분

**형식:** object · **제약:** 필수 키 `platform_id`, `goal_key`, `operation`, `disposition`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `platform_id` | 플랫폼 | 필수 | string | 허용 `PL01`, `PL02`, `PL03`, `PL04`, `PL05`, `PL06`, `PL07` | `"PL01"` |
| `goal_key` | 공통 세부 목표/명시 조건부 목표 | 필수 | string | 최소 길이 1 | `"PL01-Q01"` |
| `operation` | 업무 종류 | 필수 | string | 허용 `REGISTER`, `UPDATE`, `DELETE`, `READ` | `"READ"` |
| `external_account_id` | 검증 계정 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `target` | 정확 대상/조회 지정 | 선택/조건부 | [Store_target_spec](DB-JSON-04-RB03.md#schema-store_target_spec) | 참조 [Store_target_spec](DB-JSON-04-RB03.md#schema-store_target_spec) | `{"kind":"EXISTING","target_id":"00000000-0000-4000-8000-000000000005","path":"/listing"}` |
| `disposition` | 선택/보류/제외/수락 | 필수 | string | 허용 `SELECTED`, `HELD`, `EXCLUDED`, `ACCEPTED` | `"SELECTED"` |
| `reason_code` | 보류/제외 이유 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `query` | READ의 정확 조회 경로 및 범위 | 선택/조건부 | [Store_query_spec](DB-JSON-04-RB03.md#schema-store_query_spec) | 참조 [Store_query_spec](DB-JSON-04-RB03.md#schema-store_query_spec) | `{"purpose":"STATUS","route":"MANAGEMENT","paths":["/listing"],"prior_query_ref":"00000000-0000-4000-8000-000000000017"}` |
| `route_basis` | 지원/허용/권한 판정 | 선택/조건부 | [Store_route_basis](DB-JSON-04-RB03.md#schema-store_route_basis) | 참조 [Store_route_basis](DB-JSON-04-RB03.md#schema-store_route_basis) | `{"route":"HELD","support_refs":[],"allowance_refs":[],"permission_refs":[],"reason_code":"WORK_PERMISSION_UNVERIFIED"}` |
| `preaccept_phase` | ST01 수락 전 상태 | 선택/조건부 | string | 허용 `PREPARING`, `ENDED` | `"PREPARING"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "platform_id": "PL01",
  "goal_key": "PL01-Q01",
  "operation": "READ",
  "query": {
    "purpose": "STATUS",
    "route": "MANAGEMENT",
    "paths": [
      "/listing"
    ],
    "prior_query_ref": "00000000-0000-4000-8000-000000000017"
  },
  "disposition": "SELECTED",
  "preaccept_phase": "PREPARING"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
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
    "goal_key": {
      "type": "string",
      "minLength": 1
    },
    "operation": {
      "type": "string",
      "enum": [
        "REGISTER",
        "UPDATE",
        "DELETE",
        "READ"
      ]
    },
    "external_account_id": {
      "$ref": "#/$defs/UUID"
    },
    "target": {
      "$ref": "#/$defs/Store_target_spec"
    },
    "disposition": {
      "type": "string",
      "enum": [
        "SELECTED",
        "HELD",
        "EXCLUDED",
        "ACCEPTED"
      ]
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    },
    "query": {
      "$ref": "#/$defs/Store_query_spec"
    },
    "route_basis": {
      "$ref": "#/$defs/Store_route_basis"
    },
    "preaccept_phase": {
      "type": "string",
      "enum": [
        "PREPARING",
        "ENDED"
      ]
    }
  },
  "required": [
    "platform_id",
    "goal_key",
    "operation",
    "disposition"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "disposition": {
            "const": "ACCEPTED"
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "preaccept_phase"
              ]
            }
          ]
        }
      },
      "else": {
        "required": [
          "preaccept_phase"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "disposition": {
            "enum": [
              "HELD",
              "EXCLUDED"
            ]
          }
        }
      },
      "then": {
        "required": [
          "reason_code"
        ]
      }
    },
    {
      "if": {
        "required": [
          "preaccept_phase"
        ],
        "properties": {
          "preaccept_phase": {
            "const": "ENDED"
          }
        }
      },
      "then": {
        "properties": {
          "disposition": {
            "enum": [
              "HELD",
              "EXCLUDED"
            ]
          }
        },
        "required": [
          "reason_code"
        ]
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "READ"
          }
        }
      },
      "then": {
        "required": [
          "query"
        ],
        "properties": {
          "query": {
            "properties": {
              "purpose": {
                "enum": [
                  "STATUS",
                  "EFFECT"
                ]
              }
            }
          },
          "target": {
            "properties": {
              "kind": {
                "const": "EXISTING"
              }
            }
          }
        },
        "anyOf": [
          {
            "required": [
              "target"
            ]
          },
          {
            "properties": {
              "query": {
                "required": [
                  "locator"
                ]
              }
            }
          },
          {
            "properties": {
              "query": {
                "required": [
                  "collection_key"
                ]
              }
            }
          },
          {
            "properties": {
              "query": {
                "required": [
                  "prior_effect"
                ],
                "properties": {
                  "purpose": {
                    "const": "EFFECT"
                  }
                }
              }
            }
          },
          {
            "properties": {
              "query": {
                "properties": {
                  "purpose": {
                    "const": "STATUS"
                  }
                },
                "required": [
                  "purpose",
                  "prior_query_ref"
                ]
              }
            },
            "required": [
              "query"
            ]
          }
        ]
      },
      "else": {
        "required": [
          "target"
        ],
        "not": {
          "anyOf": [
            {
              "required": [
                "query"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "operation": {
            "const": "DELETE"
          }
        }
      },
      "then": {
        "properties": {
          "target": {
            "properties": {
              "kind": {
                "const": "EXISTING"
              }
            }
          }
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_target_spec

정확 기존/신규/공개 조회 범위

**형식:** object · **제약:** 필수 키 `kind`, `path`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `kind`, `target_id`, `parent_target_id`, `new_slot`, `path`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 공통 V03 대상 지정 종류 | 필수 | string | 허용 `EXISTING`, `NEW` | `"EXISTING"` |
| `target_id` | 검증 기존 대상 ID | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000005"` |
| `parent_target_id` | 정확 신규/기존 상위 대상 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000011"` |
| `new_slot` | 규칙 기반 신규 생성 범위 식별 | 선택/조건부 | string | 최소 길이 1 | `"mock-choice-1"` |
| `path` | 정확 항목/관계 범위 | 필수 | [Pointer](DB-JSON-03-RB03.md#schema-pointer) | 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `"/listing"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "EXISTING",
  "target_id": "00000000-0000-4000-8000-000000000005",
  "path": "/listing"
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
        "EXISTING",
        "NEW"
      ]
    },
    "target_id": {
      "$ref": "#/$defs/UUID"
    },
    "parent_target_id": {
      "$ref": "#/$defs/UUID"
    },
    "new_slot": {
      "type": "string",
      "minLength": 1
    },
    "path": {
      "$ref": "#/$defs/Pointer"
    }
  },
  "required": [
    "kind",
    "path"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "kind": {
            "const": "EXISTING"
          }
        }
      },
      "then": {
        "required": [
          "target_id"
        ],
        "not": {
          "required": [
            "new_slot"
          ]
        }
      },
      "else": {
        "required": [
          "new_slot"
        ],
        "not": {
          "required": [
            "target_id"
          ]
        }
      }
    }
  ]
}
```

</details>

## SCHEMA-Store_query_spec

정확 목적/경로/이전 업무·목표·효과 참조; U12 optional prior_query_ref for explicit follow-up of exact original accepted ENDED UNKNOWN READ, no fictitious effect ID; U15 STATUS targetless resolution via exact prior_query_ref; EFFECT requires exact prior mutation effect.

**형식:** [QuerySpec](DB-JSON-04-RB03.md#schema-queryspec) · **제약:** 참조 [QuerySpec](DB-JSON-04-RB03.md#schema-queryspec)

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "purpose": "STATUS",
  "route": "MANAGEMENT",
  "paths": [
    "/listing"
  ]
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "$ref": "#/$defs/QuerySpec"
}
```

</details>

## SCHEMA-QuerySpec

OFFICIAL_PREVIEW only DISCOVERY support read internally on explicit current preparation; zero-mutation verified route, exact prep/scope and permissions, actual HOLD. Never accepted READ/EFFECT or A22 target discovery.; U12: prior_query_ref only explicit STATUS/EFFECT follow-up of original accepted ENDED UNKNOWN READ; exact original query scope/owner/env, new read independent. No fictitious mutation effect or original result rewrite from a new snapshot. U15 STATUS follow-up may use prior_query_ref as sole scope anchor without fake target/locator/collection. Exact original accepted ENDED UNKNOWN READ owner/platform/environment/scope/path verified by gateway; fresh occurrence. EFFECT always exact prior_effect and may additionally reference original effect-specific READ. No DISCOVERY.

**형식:** object · **제약:** 필수 키 `purpose`, `route`, `paths`; 정의 외 키 금지; 추가 조건은 하단 활성 원문

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `purpose` | 원본 별도 설명 없음 — purpose / 아래 활성 구조 참조 | 필수 | [QueryPurpose](DB-JSON-04-RB03.md#schema-querypurpose) | 참조 [QueryPurpose](DB-JSON-04-RB03.md#schema-querypurpose) | `"STATUS"` |
| `route` | 원본 별도 설명 없음 — route / 아래 활성 구조 참조 | 필수 | [QueryRoute](DB-JSON-04-RB03.md#schema-queryroute) | 참조 [QueryRoute](DB-JSON-04-RB03.md#schema-queryroute) | `"MANAGEMENT"` |
| `paths` | 원본 별도 설명 없음 — paths / 아래 활성 구조 참조 | 필수 | array | 최소 원소 1; 원소 중복 금지; 원소: [Pointer](DB-JSON-03-RB03.md#schema-pointer) 참조 [Pointer](DB-JSON-03-RB03.md#schema-pointer) | `["/lesson/title"]` |
| `locator` | 원본 별도 설명 없음 — locator / 아래 활성 구조 참조 | 선택/조건부 | [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | 참조 [PublicLocator](DB-JSON-01-RB03.md#schema-publiclocator) | `"https://example.invalid/lesson"` |
| `collection_key` | 원본 별도 설명 없음 — collection_key / 아래 활성 구조 참조 | 선택/조건부 | string | 최소 길이 1 | `"x"` |
| `filters` | 원본 별도 설명 없음 — filters / 아래 활성 구조 참조 | 선택/조건부 | object | 동적 value: array 최소 원소 0; 원소: string 최소 길이 1 | `{}` |
| `search_text` | 원본 별도 설명 없음 — search_text / 아래 활성 구조 참조 | 선택/조건부 | string | 최소 길이 1 | `"x"` |
| `prior_effect` | 원본 별도 설명 없음 — prior_effect / 아래 활성 구조 참조 | 선택/조건부 | [PriorEffect](DB-JSON-04-RB03.md#schema-prioreffect) | 참조 [PriorEffect](DB-JSON-04-RB03.md#schema-prioreffect) | `{"kind":"CANONICAL","work_id":"00000000-0000-4000-8000-000000000001","goal_id":"00000000-0000-4000-8000-000000000001","effect_id":"00000000-0000-4000-8000-000000000001"}` |
| `prior_query_ref` | 원본 별도 설명 없음 — prior_query_ref / 아래 활성 구조 참조 | 선택/조건부 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "purpose": "STATUS",
  "route": "MANAGEMENT",
  "paths": [
    "/lesson/title"
  ]
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "purpose": {
      "$ref": "#/$defs/QueryPurpose"
    },
    "route": {
      "$ref": "#/$defs/QueryRoute"
    },
    "paths": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/Pointer"
      },
      "minItems": 1,
      "uniqueItems": true
    },
    "locator": {
      "$ref": "#/$defs/PublicLocator"
    },
    "collection_key": {
      "type": "string",
      "minLength": 1
    },
    "filters": {
      "type": "object",
      "additionalProperties": {
        "type": "array",
        "minItems": 0,
        "items": {
          "type": "string",
          "minLength": 1
        }
      }
    },
    "search_text": {
      "type": "string",
      "minLength": 1
    },
    "prior_effect": {
      "$ref": "#/$defs/PriorEffect"
    },
    "prior_query_ref": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "purpose",
    "route",
    "paths"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "purpose": {
            "const": "EFFECT"
          }
        }
      },
      "then": {
        "required": [
          "prior_effect"
        ]
      },
      "else": {
        "not": {
          "required": [
            "prior_effect"
          ]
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
        "properties": {
          "purpose": {
            "const": "DISCOVERY"
          }
        },
        "not": {
          "anyOf": [
            {
              "required": [
                "prior_effect"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "purpose": {
            "const": "DISCOVERY"
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "prior_query_ref"
              ]
            }
          ]
        }
      }
    }
  ],
  "description": "OFFICIAL_PREVIEW only DISCOVERY support read internally on explicit current preparation; zero-mutation verified route, exact prep/scope and permissions, actual HOLD. Never accepted READ/EFFECT or A22 target discovery.; U12: prior_query_ref only explicit STATUS/EFFECT follow-up of original accepted ENDED UNKNOWN READ; exact original query scope/owner/env, new read independent. No fictitious mutation effect or original result rewrite from a new snapshot. U15 STATUS follow-up may use prior_query_ref as sole scope anchor without fake target/locator/collection. Exact original accepted ENDED UNKNOWN READ owner/platform/environment/scope/path verified by gateway; fresh occurrence. EFFECT always exact prior_effect and may additionally reference original effect-specific READ. No DISCOVERY."
}
```

</details>

## SCHEMA-QueryPurpose

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `STATUS`, `EFFECT`, `DISCOVERY`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"STATUS"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "enum": [
    "STATUS",
    "EFFECT",
    "DISCOVERY"
  ]
}
```

</details>

## SCHEMA-QueryRoute

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** string · **제약:** 허용 `MANAGEMENT`, `PUBLIC`, `OFFICIAL_PREVIEW`

이 정의는 직접 명명 키가 없는 원시값/참조형이다. 위 타입 및 제약과 아래 원문을 사용한다.

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
"MANAGEMENT"
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "string",
  "enum": [
    "MANAGEMENT",
    "PUBLIC",
    "OFFICIAL_PREVIEW"
  ]
}
```

</details>

## SCHEMA-PriorEffect

활성 JSON 교환/저장 참조 구조(별도 자연어 설명 미정의)

**형식:** object · **제약:** 필수 키 `kind`, `work_id`, `goal_id`, `effect_id`; 정의 외 키 금지; 키 `kind`, `work_id`, `goal_id`, `effect_id`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `kind` | 종류 구분자 (키 의미 요약) | 필수 | string | 고정 `CANONICAL` | `"CANONICAL"` |
| `work_id` | 원본 별도 설명 없음 — work_id / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `goal_id` | 원본 별도 설명 없음 — goal_id / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `effect_id` | 원본 별도 설명 없음 — effect_id / 아래 활성 구조 참조 | 필수 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "kind": "CANONICAL",
  "work_id": "00000000-0000-4000-8000-000000000001",
  "goal_id": "00000000-0000-4000-8000-000000000001",
  "effect_id": "00000000-0000-4000-8000-000000000001"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "kind": {
      "const": "CANONICAL"
    },
    "work_id": {
      "$ref": "#/$defs/UUID"
    },
    "goal_id": {
      "$ref": "#/$defs/UUID"
    },
    "effect_id": {
      "$ref": "#/$defs/UUID"
    }
  },
  "required": [
    "kind",
    "work_id",
    "goal_id",
    "effect_id"
  ],
  "additionalProperties": false
}
```

</details>

## SCHEMA-Store_route_basis

Current exact server-qualified route basis; nonheld requires support and path-allowance evidence; DIRECT means official direct route, not delegation allowance. Protected route also requires exact current permission evidence; verified permission-free public read only exception. Actual gates HOLD. No duplicated authority.

**형식:** object · **제약:** 필수 키 `route`, `support_refs`, `allowance_refs`, `permission_refs`; 정의 외 키 금지; 추가 조건은 하단 활성 원문; 키 `route`, `support_refs`, `allowance_refs`, `permission_refs`, `reason_code`

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `route` | 실행 경로 | 필수 | string | 허용 `SYSTEM`, `DIRECT`, `HELD` | `"HELD"` |
| `support_refs` | 지원 근거 | 필수 | array | 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `allowance_refs` | 허용 근거 | 필수 | array | 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `permission_refs` | 권한 근거 | 필수 | array | 원소: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `[]` |
| `reason_code` | 보류 또는 판단 이유 | 선택/조건부 | string | 최소 길이 1 | `"WORK_PERMISSION_UNVERIFIED"` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{
  "route": "HELD",
  "support_refs": [],
  "allowance_refs": [],
  "permission_refs": [],
  "reason_code": "WORK_PERMISSION_UNVERIFIED"
}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "properties": {
    "route": {
      "type": "string",
      "enum": [
        "SYSTEM",
        "DIRECT",
        "HELD"
      ]
    },
    "support_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      }
    },
    "allowance_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      }
    },
    "permission_refs": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/UUID"
      }
    },
    "reason_code": {
      "type": "string",
      "minLength": 1
    }
  },
  "required": [
    "route",
    "support_refs",
    "allowance_refs",
    "permission_refs"
  ],
  "additionalProperties": false,
  "allOf": [
    {
      "if": {
        "properties": {
          "route": {
            "const": "HELD"
          }
        }
      },
      "then": {
        "required": [
          "reason_code"
        ]
      },
      "else": {
        "properties": {
          "support_refs": {
            "minItems": 1
          },
          "allowance_refs": {
            "minItems": 1
          }
        }
      }
    }
  ],
  "description": "Current exact server-qualified route basis; nonheld requires support and path-allowance evidence; DIRECT means official direct route, not delegation allowance. Protected route also requires exact current permission evidence; verified permission-free public read only exception. Actual gates HOLD. No duplicated authority."
}
```

</details>

## SCHEMA-Store_preparations

목표별 현재 준비; 수락 전 필요한 범위만

**형식:** object · **제약:** 동적 key: [UUID](DB-JSON-01-RB03.md#schema-uuid) 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid); 동적 value: [Store_preparation](DB-JSON-05-RB03.md#schema-store_preparation) 참조 [Store_preparation](DB-JSON-05-RB03.md#schema-store_preparation)

| Key / 항목 | 내용(의미) | 필수 여부 | Value 타입 | 값·범위·제약 | Sample (JSON 값) |
|---|---|---|---|---|---|
| `<동적 key>` | 맵의 키 | 해당 항목이 존재할 때 | [UUID](DB-JSON-01-RB03.md#schema-uuid) | 참조 [UUID](DB-JSON-01-RB03.md#schema-uuid) | `"00000000-0000-4000-8000-000000000001"` |
| `<동적 value>` | 정확 키에 대응하는 값 | 해당 항목이 존재할 때 | [Store_preparation](DB-JSON-05-RB03.md#schema-store_preparation) | 참조 [Store_preparation](DB-JSON-05-RB03.md#schema-store_preparation) | `{"rule_ref":"mock-rule-v1","apply_values":{"lesson.title":{"presence":"VALUE","value":"보컬 레슨"}},"issues":[],"ready":true,"eligible":false,"shared_impact":[],"prep_token":"00000000-0000-4000-8000-000000000016","effect_plan":{},"consents":[],"i2_basis":{"lesson_id":"00000000-0000-4000-8000-000000000002","lesson_revision":1,"prep_generation":1,"profile_ref":{"platform_id":"PL01","object_kind":"service_listing","version":"mock-v1","digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","environment":"MOCK"},"input_digest":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"},"provenance":{"lesson.title":[{"source":"COMMON","source_path":"/common/lesson.title"}]}}` |

**구조 예시 (합성; 해당 정의 subset 통과):**

```json
{}
```

<details><summary>활성 JSON Schema 원문 — 모든 중첩 key·조건·금지·분기</summary>

```json
{
  "type": "object",
  "propertyNames": {
    "$ref": "#/$defs/UUID"
  },
  "additionalProperties": {
    "$ref": "#/$defs/Store_preparation"
  }
}
```

</details>
