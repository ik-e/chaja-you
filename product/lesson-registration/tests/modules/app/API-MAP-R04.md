# R03 API 연결표 (R04 화면용)

R03의 PostgreSQL 서버가 실제로 응답한 내용으로 생성한 문서입니다(`postgres/make_api_map.py`). 정보 준비·인증·실행·판정은 MOCK이라 값은 예시이고, id와 시각은 실행마다 다릅니다. 기준 설계는 RB-03(`d81081486b7f14b277c367d5b1fdac882022b247`)이며 R04와의 직접 ACK(IF-01) 전에는 확정 계약이 아니라 **R03의 제안**입니다.

## 1. 연결 방법

- 서버: `LR_DATABASE_URL=... LR_ALLOWED_ORIGINS=<화면 주소> python -m lesson_registration.app.pg_serve` (자세한 설정은 `DEPLOY-PG.md`).
- 사용자 식별: 모든 요청에 합성 헤더 `X-Mock-Owner: <계정 UUID>`. 이 서버는 loopback에서 온 요청만 받습니다. 운영용 인증은 아직 없습니다.
- 브라우저에서 호출하려면 화면의 출처(예: `http://127.0.0.1:5173`)를 `LR_ALLOWED_ORIGINS`에 정확히 적어야 합니다. 허용되지 않은 출처는 403입니다. 허용 메서드는 GET, POST, PATCH, PUT, DELETE입니다.
- 기존 `/v1/registrations`, `/v1/sources` 경로는 이 서버에서 404입니다(기존 SQLite 흐름을 쓰지 않습니다).
- 쓰기 요청의 `request_key`(임시저장은 `save_token`)는 한 번의 사용자 행동마다 새로 만들고, **응답을 못 받았을 때 같은 키로 다시 보내면** 같은 영수증이 돌아옵니다. 다른 내용으로 같은 키를 쓰면 409 `IDEMPOTENCY_CONFLICT`입니다.

## 2. 기존 경로 → 새 경로

| 사용자 행동 | 새 경로 |
|---|---|
| 선택할 수 있는 플랫폼·목표 | `GET /v1/platforms[?platform_id=PL01]` (응답은 목록) |
| 레슨 임시저장(자동·명시) | `PUT /v1/lessons/{id}/draft` |
| 편집본 조회·복원 | `GET /v1/lessons/{id}/draft` |
| 최신본 확정 | `POST /v1/lessons/{id}/latest` |
| 편집본 폐기 | `DELETE /v1/lessons/{id}/draft?draft_generation=&edit_id=&request_key=` |
| 레슨 목록·상세 | `GET /v1/lessons`, `GET /v1/lessons/{id}` |
| 등록 업무 만들기·수정 | `POST /v1/works`, `PATCH /v1/works/{id}` |
| 인증 | `POST /v1/access-contexts/authentication` (OPEN·FINISH·REFRESH·CLOSE·STATUS) |
| 승인·수락 | `POST /v1/works/{id}/acceptance` |
| 진행·결과 | `GET /v1/works/{id}`, `GET /v1/works`, `GET /v1/lessons/{id}/work-summary`, `GET /v1/works/{id}/history` |
| 반영된 값(접수가 독립 확인된 상품과 그 값) | `GET /v1/lessons/{id}/applied` |
| 명령 결과 확인 | `GET /v1/commands/{kind}?request_key=...` |
| 작업 중단 | `POST /v1/access-contexts/{access_id}/revocations` |
| 레슨 관리 종료 | `GET /v1/lessons/{id}/deletion-impact`, `POST /v1/lessons/{id}/retirement` |

## 3. 화면 규칙

1. **입력 오류 표시.** 업무 응답의 `goals[].issues[]`는 `code`, `field_path`(JSON Pointer), `blocking`, 선택적 `field_key`·`gate`를 가집니다. **문구(message)는 응답에 없습니다.** 화면이 `(code, field_path)`로 문구를 정해 `field_path`가 가리키는 입력칸 옆에 보여 주세요. 예: `/packages/0/minutes_per_session` → "회당 수업 시간을 확인해 주세요." 사용자가 입력한 값은 서버가 바꾸지 않으므로 그대로 두면 됩니다.
2. **다시 보여 줄 값.** 업무 수정 응답과 `GET /v1/works/{id}`가 항상 현재 상태를 줍니다. 화면 상태를 믿지 말고 응답으로 갱신하세요.
3. **결과 표시.** `item.phase`(PREPARING·ACCEPTED·EXECUTING·VERIFYING·ENDED)와 `item.result`로 구분합니다.

| 서버 값 | 화면에 보일 의미(권장) |
|---|---|
| `result=CONFIRMED` | 접수가 독립 확인됨(승인·공개와 다름) |
| `result=FAILED` | 실패가 확인됨(일부만 반영됐을 수 있음, 확정된 효과 표시) |
| `result=NOT_REACHED` | 보내지 않음 |
| `result=UNKNOWN` | 결과 불명: 자동으로 다시 보내지 않음, 확인 중 |
| `result=UNDETERMINED` + `phase`가 ACCEPTED·EXECUTING·VERIFYING | 진행 중 |
| `effects[].attempt=UNKNOWN` | 보냈는지 아직 확정되지 않음 |
| `next_action=AUTH_REQUIRED` / `PERMISSION_DENIED` | 인증 필요 / 작업 권한 미확인(직접 제출 안내 대상) |

4. **닫기와 철회는 다릅니다.** 화면을 닫아도 수락된 작업은 서버에서 계속 진행됩니다. 인증 `CLOSE`는 시작 전 닫기 전용이며, 수락된 목표에는 거절됩니다. 작업을 멈추려면 철회(`.../revocations`)만 쓰세요. 이미 보낸 요청은 취소되지 않습니다.
5. **응답을 못 받았을 때.** 같은 `request_key`로 다시 보내거나 `GET /v1/commands/{kind}?request_key=...`로 영수증을 확인하세요. 키는 가공하지 말고 원문 그대로 쿼리로 보냅니다(경로에 넣지 않습니다).

## 4. 오류

| 상태 | `code` | 의미 |
|---|---|---|
| 400 | `INVALID_REQUEST` | 요청 형식이 잘못됨 |
| 401 | `UNAUTHENTICATED` | 사용자 헤더 없음 |
| 403 | `PERMISSION_DENIED` | 허용되지 않은 출처 등 |
| 404 | `NOT_FOUND` | 없거나 접근할 수 없음(존재 여부를 알리지 않음) |
| 410 | `COMMAND_RECEIPT_EXPIRED` | 결과 조회 기간(30일)이 끝난 키: 영수증을 다시 주지 않고 같은 키로 다시 쓸 수도 없음(자원 id 미포함) |
| 409 | `DRAFT_BASIS_CONFLICT` | 임시저장·확정·폐기의 기준이 바뀜(`has_open_draft`, `edit_id`, `draft_generation`, `current_latest_revision` 포함) |
| 409 | `STALE_REVISION` | 업무 선택·준비 기준이 바뀜(`current_revision` 포함) |
| 409 | `IDEMPOTENCY_CONFLICT` | 같은 키에 다른 내용 |
| 409 | `INVALID_PHASE` | 지금 단계에서는 할 수 없음(종료된 레슨, 이미 수락된 업무 등) |
| 409 | `APPROVAL_INVALID` | 승인한 영향 범위가 바뀜 |
| 422 | `UNSUPPORTED_TARGET` 등 | 지원하지 않는 목표 |
| 503 | `RUNTIME_ERROR` | 일시적 오류(결과를 확인한 뒤 다시 요청) |

## 5. 실제 요청·응답 예

아래는 한 번의 실제 실행 결과입니다(응답 상태 포함).

### 0. 선택할 수 있는 플랫폼·목표 조회

`GET /v1/platforms?platform_id=PL01` → **200**

응답:
```json
[
  {
    "platform_id": "PL01",
    "goal_key": "kmong.product",
    "support": "SUPPORTED",
    "allowance": "HOLD",
    "permission": "HOLD",
    "operation": "REGISTER",
    "goal_description": "크몽에 새 서비스(상품)를 처음 등록 신청",
    "rule_ref": "mock-rule-kmong.product",
    "function_evidence": "UNVERIFIED",
    "prerequisites": [
      "외부 계정 연결",
      "인증"
    ],
    "unverified_scope": [
      "실제 플랫폼의 동작과 권한"
    ],
    "reason_code": "ACTUAL_EXECUTION_HOLD"
  }
]
```

### 1. 임시저장(처음 저장)

`PUT /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/draft` → **200**

요청:
```json
{
  "mode": "CREATE",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": null,
  "save_token": "save-1",
  "trigger": "EXPLICIT",
  "content": {
    "schema_version": "v2",
    "overrides": {},
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "피아노 레슨"
      },
      "lesson.price": {
        "presence": "VALUE",
        "value": 200000
      }
    }
  }
}
```

응답:
```json
{
  "receipt": {
    "command_id": "6e9b4b26-ddac-472e-8604-c3143559d371",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:35.676818+09:00",
    "evidence_id": "77405713-a92f-4c45-9a58-fec88204a1d5",
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
    "draft_generation": 1,
    "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
    "save_token": "save-1",
    "content": {
      "common": {
        "lesson.price": {
          "value": 200000,
          "presence": "VALUE"
        },
        "lesson.title": {
          "value": "피아노 레슨",
          "presence": "VALUE"
        }
      },
      "overrides": {},
      "schema_version": "v2"
    },
    "current_latest_revision": 0
  }
}
```

### 2. 임시저장 이어서 수정

`PUT /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/draft` → **200**

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 1,
  "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
  "save_token": "save-2",
  "trigger": "AUTO",
  "content": {
    "schema_version": "v2",
    "overrides": {},
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "피아노 레슨"
      },
      "lesson.price": {
        "presence": "VALUE",
        "value": 210000
      }
    }
  }
}
```

응답:
```json
{
  "receipt": {
    "command_id": "5844331e-d98f-4d8e-9631-de5c651861f9",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:35.756939+09:00",
    "evidence_id": "5caae69f-2c3e-43ec-8296-41dd57be35ed",
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
    "draft_generation": 2,
    "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
    "base_revision": 0,
    "draft_generation": 2,
    "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
    "save_token": "save-2",
    "content": {
      "common": {
        "lesson.price": {
          "value": 210000,
          "presence": "VALUE"
        },
        "lesson.title": {
          "value": "피아노 레슨",
          "presence": "VALUE"
        }
      },
      "overrides": {},
      "schema_version": "v2"
    },
    "current_latest_revision": 0
  }
}
```

### 3. 편집본 조회

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/draft` → **200**

응답:
```json
{
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
  "save_token": "save-2",
  "content": {
    "common": {
      "lesson.price": {
        "value": 210000,
        "presence": "VALUE"
      },
      "lesson.title": {
        "value": "피아노 레슨",
        "presence": "VALUE"
      }
    },
    "overrides": {},
    "schema_version": "v2"
  },
  "current_latest_revision": 0
}
```

### 4. 최신본으로 확정

`POST /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/latest` → **200**

요청:
```json
{
  "mode": "FROM_DRAFT",
  "request_key": "commit-1",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7"
}
```

응답:
```json
{
  "command_id": "f6f17d65-b12c-442a-9495-1f4693b33c20",
  "kind": "LATEST_COMMIT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:59:35.881732+09:00",
  "evidence_id": "6fb8ee92-cda5-47e3-804f-e56513e0ef92",
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "latest_change_no": 1,
  "draft_generation": 2,
  "changed": true
}
```

### 5. 레슨 상세(최신본 포함)

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485?include_latest=true` → **200**

응답:
```json
{
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "copies": {
    "latest": true,
    "draft": true,
    "applied": false
  },
  "latest": {
    "revision": 1,
    "content": {
      "common": {
        "lesson.price": {
          "value": 210000,
          "presence": "VALUE"
        },
        "lesson.title": {
          "value": "피아노 레슨",
          "presence": "VALUE"
        }
      },
      "overrides": {},
      "schema_version": "v2"
    }
  }
}
```

### 6. 레슨 목록

`GET /v1/lessons?view=ALL&limit=20` → **200**

응답:
```json
{
  "items": [
    {
      "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
      "updated_at": "2026-12-03T10:59:35.881732+09:00",
      "copies": {
        "latest": true,
        "draft": true,
        "applied": false
      },
      "latest": {
        "revision": 1,
        "title": "피아노 레슨"
      },
      "draft": {
        "draft_generation": 2,
        "edit_id": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
        "title": "피아노 레슨"
      }
    }
  ]
}
```

### 7. 크몽 등록 업무 만들기(정보 준비)

`POST /v1/works` → **201**

요청:
```json
{
  "environment": "MOCK",
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "goals": [
    {
      "platform_id": "PL01",
      "goal_key": "kmong.product",
      "operation": "REGISTER",
      "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0",
      "target": {
        "kind": "NEW",
        "new_slot": "main",
        "path": "/product"
      }
    }
  ],
  "request_key": "work-1"
}
```

응답:
```json
{
  "receipt": {
    "command_id": "0e452fb0-ba81-4c78-b58b-08e4a8965f9a",
    "kind": "WORK_CREATE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:36.066398+09:00",
    "evidence_id": "8d080dd6-ec72-46f6-b658-f9d6ea78a92a",
    "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
    "selection_change_no": 1
  },
  "current_work": {
    "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
    "environment": "MOCK",
    "selection_change_no": 1,
    "goals": [
      {
        "item": {
          "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
          "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
          "phase": "PREPARING",
          "accepted": false
        },
        "intent": {
          "target": {
            "kind": "NEW",
            "path": "/product",
            "new_slot": "main"
          },
          "goal_key": "kmong.product",
          "operation": "REGISTER",
          "platform_id": "PL01",
          "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "d9fa1f2f-d721-437d-8b96-f50e06a51497",
        "review": {
          "ready": false,
          "values": [],
          "effects": [],
          "consents": [],
          "eligible": false,
          "rule_ref": "mock-rule-kmong.product",
          "preview_kind": "EXPECTED",
          "shared_impact": [],
          "information_required": true,
          "scope_approval_required": true
        },
        "issues": [
          {
            "code": "FIELD_REQUIRED",
            "gate": "INFORMATION",
            "blocking": true,
            "field_key": "platform.category",
            "field_path": "/answers/platform.category"
          }
        ]
      }
    ],
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
  }
}
```

### 8. 필요한 값 입력(입력 오류가 있던 목표 수정)

`PATCH /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868` → **200**

요청:
```json
{
  "expected_selection_change_no": 1,
  "request_key": "edit-1",
  "edits": [
    {
      "action": "CHANGE",
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "prep_token": "d9fa1f2f-d721-437d-8b96-f50e06a51497",
      "answers": {
        "platform.category": {
          "presence": "VALUE",
          "value": "music"
        }
      }
    }
  ]
}
```

응답:
```json
{
  "receipt": {
    "command_id": "ed11e776-3826-4adc-bade-0120f3cb6343",
    "kind": "WORK_EDIT",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:36.241596+09:00",
    "evidence_id": "ee32ba37-9e50-4be3-8782-d91bd221ce14",
    "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
    "selection_change_no": 2
  },
  "current_work": {
    "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
    "environment": "MOCK",
    "selection_change_no": 2,
    "goals": [
      {
        "item": {
          "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
          "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
          "phase": "PREPARING",
          "accepted": false
        },
        "intent": {
          "target": {
            "kind": "NEW",
            "path": "/product",
            "new_slot": "main"
          },
          "goal_key": "kmong.product",
          "operation": "REGISTER",
          "platform_id": "PL01",
          "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "475d7203-39bd-4e77-a07a-d57af370ecf9",
        "review": {
          "basis": {
            "prep_token": "475d7203-39bd-4e77-a07a-d57af370ecf9",
            "info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
            "scope_digest": "a0dca1996fa26d679271ab042f42713c48d869335f11e2362066b0368447fee1"
          },
          "ready": true,
          "values": [],
          "effects": [],
          "consents": [],
          "eligible": true,
          "rule_ref": "mock-rule-kmong.product",
          "preview_kind": "EXPECTED",
          "shared_impact": [],
          "information_required": true,
          "scope_approval_required": true
        },
        "issues": []
      }
    ],
    "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
  }
}
```

### 9. 인증 열기

`POST /v1/access-contexts/authentication` → **200**

요청:
```json
{
  "action": "OPEN",
  "request_key": "auth-open-1",
  "scope": {
    "purpose": "WORK_GOAL",
    "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
    "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
    "expected_selection_change_no": 2
  }
}
```

응답:
```json
{
  "action": "OPEN",
  "receipt": {
    "command_id": "dd5dfb12-f683-4763-8265-a2a0113904ae",
    "kind": "AUTH_OPEN",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:36.467845+09:00",
    "evidence_id": "fa5a17cf-d896-4333-8846-02d4c1e31d75",
    "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
    "generation": 1
  },
  "current": {
    "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
    "generation": 1,
    "state": "HUMAN",
    "access": {
      "availability": "UNVERIFIED",
      "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
      "generation": 1,
      "account_check": "UNVERIFIED",
      "permission": "UNVERIFIED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": null
    }
  },
  "grant": {
    "viewer_grant": "WM_AwknJ42c2Vf_Un1_cYLjiDPYmpu3D3Sx1R7R1UG0",
    "generation": 1,
    "expires_at": "2026-12-03T11:04:36.467845+09:00"
  }
}
```

### 10. 인증 마치기

`POST /v1/access-contexts/authentication` → **200**

요청:
```json
{
  "action": "FINISH",
  "request_key": "auth-finish-1",
  "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
  "generation": 1
}
```

응답:
```json
{
  "action": "FINISH",
  "receipt": {
    "command_id": "f031194a-98da-4bbd-9bb6-28b242e3445b",
    "kind": "AUTH_FINISH",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:36.661790+09:00",
    "evidence_id": "45211125-4402-45b2-910b-241f084d9e3b",
    "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
    "generation": 1
  },
  "current": {
    "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0",
    "identity_evidence_id": "d7214bcf-c2b4-4639-911d-4d8cdc11a458",
    "account_hint": "mo***"
  }
}
```

### 11. 인증 상태 조회(저장된 값만)

`POST /v1/access-contexts/authentication` → **200**

요청:
```json
{
  "action": "STATUS",
  "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
  "generation": 1
}
```

응답:
```json
{
  "action": "STATUS",
  "current": {
    "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0",
    "identity_evidence_id": "d7214bcf-c2b4-4639-911d-4d8cdc11a458",
    "account_hint": "mo***"
  }
}
```

### 12. 검토 내용 승인·수락

`POST /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868/acceptance` → **200**

요청:
```json
{
  "expected_selection_change_no": 2,
  "request_key": "accept-1",
  "goals": [
    {
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "intent": "MUTATION_APPROVAL",
      "approve_scope": true,
      "review_scope_digest": "a0dca1996fa26d679271ab042f42713c48d869335f11e2362066b0368447fee1",
      "approve_information": true,
      "review_info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
      "prep_token": "475d7203-39bd-4e77-a07a-d57af370ecf9",
      "consents": []
    }
  ]
}
```

응답:
```json
{
  "command_id": "b4362689-8be9-43d9-9d0d-bb9d5d31082e",
  "kind": "WORK_ACCEPT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:59:36.779190+09:00",
  "evidence_id": "3cd165b9-9566-452a-8841-44ccfc979d8c",
  "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
  "accepted_goal_ids": [
    "ea668715-1248-4be7-a0d1-86005267de05"
  ],
  "not_accepted": [],
  "selection_change_no": 3
}
```

### 13. 진행 중 상태 조회(수락 직후)

`GET /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868` → **200**

응답:
```json
{
  "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
        "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
        "phase": "ACCEPTED",
        "accepted": true,
        "result": "UNDETERMINED"
      },
      "intent": {
        "target": {
          "kind": "NEW",
          "path": "/product",
          "new_slot": "main"
        },
        "goal_key": "kmong.product",
        "operation": "REGISTER",
        "platform_id": "PL01",
        "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "UNDETERMINED",
          "attempt": "NOT_ATTEMPTED",
          "effect_id": "a08da9b1-7349-455d-bbfb-1ac86cb82d92"
        }
      ]
    }
  ],
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
}
```

### 14. 결과 조회(작업자 실행 뒤)

`GET /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868` → **200**

응답:
```json
{
  "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
        "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
        "phase": "ENDED",
        "accepted": true,
        "result": "CONFIRMED"
      },
      "intent": {
        "target": {
          "kind": "NEW",
          "path": "/product",
          "new_slot": "main"
        },
        "goal_key": "kmong.product",
        "operation": "REGISTER",
        "platform_id": "PL01",
        "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "CONFIRMED",
          "attempt": "ATTEMPTED",
          "effect_id": "a08da9b1-7349-455d-bbfb-1ac86cb82d92",
          "assessment": {
            "verdict": "CONFIRMED",
            "proof_refs": [
              "b486603d-a353-42ce-a206-f0f72b4091b2"
            ],
            "prior_effect": {
              "kind": "CANONICAL",
              "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
              "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
              "effect_id": "a08da9b1-7349-455d-bbfb-1ac86cb82d92"
            }
          }
        }
      ]
    }
  ],
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
}
```

### 14b. 반영된 값 조회(접수 확인된 상품과 확인된 값)

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/applied` → **200**

응답:
```json
{
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "latest_revision": 1,
  "targets": [
    {
      "target_id": "f5f7455c-818a-49cb-b6ac-71c466d686df",
      "platform_id": "PL01",
      "environment": "MOCK",
      "kind": "PRODUCT",
      "facts": [
        {
          "path": "/title",
          "value": "모의 상품",
          "source": {
            "kind": "MOCK",
            "revision": "mock-observer-1",
            "environment": "MOCK"
          },
          "verdict": "PRESENT",
          "field_key": "obs.title",
          "anchor_ref": "b8034375-231e-4b5c-9cf6-b3e9328926e5",
          "confirmed_at": "2026-12-03T10:59:37.372086+09:00"
        },
        {
          "path": "/native_id",
          "value": "mock-475d90d3",
          "source": {
            "kind": "MOCK",
            "revision": "mock-observer-1",
            "environment": "MOCK"
          },
          "verdict": "PRESENT",
          "field_key": "obs.native_id",
          "anchor_ref": "f55beaa6-e3e8-4517-bf7f-a914d7131d16",
          "confirmed_at": "2026-12-03T10:59:37.372086+09:00"
        },
        {
          "path": "/submission",
          "value": "SUBMITTED",
          "source": {
            "kind": "MOCK",
            "revision": "mock-observer-1",
            "environment": "MOCK"
          },
          "verdict": "PRESENT",
          "field_key": "obs.submission",
          "anchor_ref": "b97af61b-1c3b-46f9-937e-80ceafd24b3c",
          "confirmed_at": "2026-12-03T10:59:37.372086+09:00"
        }
      ],
      "binding_token": "b0805923-ac06-43ab-a30c-d0e24684b340",
      "external_account_id": "3d43f02d-4568-4fb9-89ef-1bb56ce5fac0",
      "account_link_state": "LINKED",
      "management_scope": "LESSON_EXCLUSIVE",
      "scope_path": "/product"
    }
  ],
  "has_applied": true
}
```

### 15. 레슨별 결과 집계

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/work-summary` → **200**

응답:
```json
{
  "accepted_count": 1,
  "running_count": 0,
  "terminal_count": 1,
  "not_accepted_count": 0,
  "all_accepted_terminal": true,
  "verdict_counts": {
    "confirmed": 1,
    "failed": 0,
    "unknown": 0,
    "not_reached": 0
  },
  "items": [
    {
      "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "phase": "ENDED",
      "accepted": true,
      "result": "CONFIRMED"
    }
  ],
  "scope_ref": "b08203fe5de5e76f1b321b94cf837c404fd9c026ab381c72bf23642bdd59832d",
  "environment": "MOCK"
}
```

### 16. 업무 이력

`GET /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868/history?limit=5` → **200**

응답:
```json
{
  "items": [
    {
      "record_id": "8586582a-36ab-43bf-8ff2-40a09b1afb8c",
      "record_kind": "JUDGMENT",
      "recorded_at": "2026-12-03T10:59:37.372086+09:00",
      "evidence_refs": [
        "b486603d-a353-42ce-a206-f0f72b4091b2"
      ],
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage7",
        "environment": "INTERNAL"
      },
      "judgment": {
        "verdict": "CONFIRMED"
      }
    },
    {
      "record_id": "0881cce3-ae70-4598-90a7-bbe940275d6a",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T10:59:37.274905+09:00",
      "evidence_refs": [],
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage6",
        "environment": "INTERNAL"
      },
      "attempt_event": {
        "kind": "WRITE",
        "stage": "ENDED",
        "attempt_verdict": "ATTEMPTED"
      }
    },
    {
      "record_id": "382e936b-1557-46f8-9e98-66da508def48",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T10:59:37.205905+09:00",
      "evidence_refs": [],
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage6",
        "environment": "INTERNAL"
      },
      "attempt_event": {
        "kind": "WRITE",
        "stage": "STARTED",
        "attempt_verdict": "UNKNOWN"
      }
    },
    {
      "record_id": "8c75d7d5-1851-4fbe-9494-bcebd011aa29",
      "record_kind": "ACCEPTANCE",
      "recorded_at": "2026-12-03T10:59:36.779190+09:00",
      "evidence_refs": [],
      "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage5",
        "environment": "INTERNAL"
      },
      "acceptance_event": {
        "decisions": [
          {
            "goal_id": "ea668715-1248-4be7-a0d1-86005267de05",
            "decision": "ACCEPTED"
          }
        ]
      }
    }
  ],
  "coverage": "RETAINED_ONLY"
}
```

### 17. 명령 영수증 조회(정확한 키)

`GET /v1/commands/WORK_ACCEPT?request_key=accept-1` → **200**

응답:
```json
{
  "kind": "WORK_ACCEPT",
  "state": "COMMITTED",
  "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
  "command_id": "b4362689-8be9-43d9-9d0d-bb9d5d31082e",
  "evidence_id": "3cd165b9-9566-452a-8841-44ccfc979d8c",
  "confirmed_at": "2026-12-03T10:59:36.779190+09:00",
  "not_accepted": [],
  "accepted_goal_ids": [
    "ea668715-1248-4be7-a0d1-86005267de05"
  ],
  "selection_change_no": 3
}
```

### 18. 업무 목록

`GET /v1/works?limit=10` → **200**

응답:
```json
{
  "items": [
    {
      "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868",
      "environment": "MOCK",
      "created_at": "2026-12-03T10:59:36.066398+09:00",
      "summary": {
        "accepted_count": 0,
        "running_count": 0,
        "terminal_count": 0,
        "not_accepted_count": 1,
        "all_accepted_terminal": false,
        "verdict_counts": {
          "confirmed": 0,
          "failed": 0,
          "unknown": 0,
          "not_reached": 0
        }
      },
      "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
    }
  ]
}
```

### 19. 접근 철회(진행 중 작업 중단)

`POST /v1/access-contexts/53898aa1-80a6-4694-bcd5-7687913f830b/revocations` → **200**

요청:
```json
{
  "generation": 1,
  "request_key": "revoke-1"
}
```

응답:
```json
{
  "command_id": "a8d93343-34aa-4e90-b55b-5b9c00aba177",
  "kind": "ACCESS_REVOKE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:59:37.647191+09:00",
  "evidence_id": "7f641436-a15b-44e6-ba7c-cca09d75631e",
  "access_id": "53898aa1-80a6-4694-bcd5-7687913f830b",
  "generation": 1
}
```

### 20. 레슨 관리 종료 영향 조회(철회 뒤의 현재 범위)

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/deletion-impact` → **200**

응답:
```json
{
  "impact_ref": "d9393dcde189427d67447b90fa57886fd195c6434d3bcc2fde805a3cf99a405a",
  "affected_refs": [
    {
      "kind": "DRAFT",
      "ref": "6ce3e6ae-de20-4953-bc6a-66a8d02441b7",
      "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
      "generation": 2
    },
    {
      "kind": "APPLIED",
      "ref": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
    },
    {
      "kind": "BINDING",
      "ref": "b0805923-ac06-43ab-a30c-d0e24684b340",
      "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
      "target_id": "f5f7455c-818a-49cb-b6ac-71c466d686df",
      "scope_path": "/product"
    },
    {
      "kind": "GOAL",
      "ref": "ea668715-1248-4be7-a0d1-86005267de05",
      "work_id": "d6a58e99-b625-42e7-9982-0dd3e5f4c868"
    },
    {
      "kind": "LATEST",
      "ref": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
      "revision": 1
    },
    {
      "kind": "WORK",
      "ref": "d6a58e99-b625-42e7-9982-0dd3e5f4c868"
    }
  ],
  "blockers": [],
  "operation": "LESSON_RETIRE",
  "subject": {
    "kind": "LESSON",
    "ref": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
  }
}
```

### 21. 레슨 관리 종료

`POST /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/retirement` → **200**

요청:
```json
{
  "request_key": "retire-1",
  "impact_ref": "d9393dcde189427d67447b90fa57886fd195c6434d3bcc2fde805a3cf99a405a",
  "approved": true,
  "base_revision": 1
}
```

응답:
```json
{
  "command_id": "bef2410c-1cd9-418d-bf09-acba021236c5",
  "kind": "LESSON_RETIRE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:59:37.733332+09:00",
  "evidence_id": "750b4aed-1251-4f03-b2f2-d79f6d47adf4",
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485"
}
```

### 22. 종료 뒤 상태 확인

`GET /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/deletion-impact` → **200**

응답:
```json
{
  "lesson_id": "e1e38067-50e1-44fd-8e96-95f3f0d7d485",
  "lifecycle": "DELETED"
}
```

### E0. (준비) 다른 레슨의 첫 임시저장

`PUT /v1/lessons/5eaa5f79-fe19-4828-958b-6e3973b333ee/draft` → **200**

요청:
```json
{
  "mode": "CREATE",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": null,
  "save_token": "other-1",
  "trigger": "EXPLICIT",
  "content": {
    "schema_version": "v2",
    "overrides": {},
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "피아노 레슨"
      },
      "lesson.price": {
        "presence": "VALUE",
        "value": 200000
      }
    }
  }
}
```

응답:
```json
{
  "receipt": {
    "command_id": "f6dcbfb8-d3b1-4120-a05d-9c26aa602434",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:59:37.816117+09:00",
    "evidence_id": "4f6126af-3888-49dc-b80f-22514b4a1c5a",
    "lesson_id": "5eaa5f79-fe19-4828-958b-6e3973b333ee",
    "draft_generation": 1,
    "edit_id": "f3a46f06-60fb-47f8-9843-769b6043b57e",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "5eaa5f79-fe19-4828-958b-6e3973b333ee",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "f3a46f06-60fb-47f8-9843-769b6043b57e",
    "save_token": "other-1",
    "content": {
      "common": {
        "lesson.price": {
          "value": 200000,
          "presence": "VALUE"
        },
        "lesson.title": {
          "value": "피아노 레슨",
          "presence": "VALUE"
        }
      },
      "overrides": {},
      "schema_version": "v2"
    },
    "current_latest_revision": 0
  }
}
```

### E1. 저장 기준이 바뀐 경우(다른 창에서 이미 저장함)

`PUT /v1/lessons/5eaa5f79-fe19-4828-958b-6e3973b333ee/draft` → **409**

오래된 `draft_generation`/`edit_id`로 저장하면 서버의 현재 기준을 그대로 알려 줍니다.

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": "d3c3ddcd-f09c-4a50-898e-fcc535150e1d",
  "save_token": "x",
  "trigger": "EXPLICIT",
  "content": {
    "schema_version": "v2",
    "overrides": {},
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "피아노 레슨"
      },
      "lesson.price": {
        "presence": "VALUE",
        "value": 200000
      }
    }
  }
}
```

응답:
```json
{
  "code": "DRAFT_BASIS_CONFLICT",
  "message": "저장 기준이 바뀌었습니다. 다시 확인해 주세요.",
  "has_open_draft": true,
  "draft_generation": 1,
  "current_latest_revision": 0,
  "edit_id": "f3a46f06-60fb-47f8-9843-769b6043b57e"
}
```

### E1b. 없는 레슨

`GET /v1/lessons/4bb46fcb-3902-4a76-8c7b-fcaf2e709b21/draft` → **404**

응답:
```json
{
  "code": "NOT_FOUND",
  "message": "레슨을 찾을 수 없습니다."
}
```

### E2. 같은 키에 다른 내용

`POST /v1/lessons/e1e38067-50e1-44fd-8e96-95f3f0d7d485/latest` → **409**

요청:
```json
{
  "mode": "CREATE",
  "request_key": "commit-1",
  "content": {
    "schema_version": "v2",
    "overrides": {},
    "common": {
      "lesson.title": {
        "presence": "VALUE",
        "value": "피아노 레슨"
      },
      "lesson.price": {
        "presence": "VALUE",
        "value": 200000
      }
    }
  }
}
```

응답:
```json
{
  "code": "IDEMPOTENCY_CONFLICT",
  "message": "같은 키에 다른 입력이 사용됐습니다."
}
```

### E3. 사용자 헤더가 없는 경우

`GET /v1/works/d6a58e99-b625-42e7-9982-0dd3e5f4c868` → **401**

응답:
```json
{
  "code": "UNAUTHENTICATED",
  "message": "인증이 필요합니다."
}
```

### E4. 잘못된 요청

`GET /v1/commands/WORK_ACCEPT` → **400**

응답:
```json
{
  "code": "INVALID_REQUEST",
  "message": "명령 키를 확인해 주세요."
}
```
