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
| 반영된 값 | `GET /v1/lessons/{id}/applied` |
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

`PUT /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/draft` → **200**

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
    "command_id": "dbf1140a-f6dc-4aca-af45-c8da2e96da71",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:03.225074+09:00",
    "evidence_id": "b6e1455f-5930-40be-8864-9eec9e904fce",
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
    "draft_generation": 1,
    "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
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

`PUT /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/draft` → **200**

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 1,
  "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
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
    "command_id": "26a82004-6e8c-4937-9447-f2862a51eb71",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:03.309777+09:00",
    "evidence_id": "9b00cd1a-a3ab-4591-a95c-0b81902a3aa0",
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
    "draft_generation": 2,
    "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
    "base_revision": 0,
    "draft_generation": 2,
    "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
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

`GET /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/draft` → **200**

응답:
```json
{
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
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

`POST /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/latest` → **200**

요청:
```json
{
  "mode": "FROM_DRAFT",
  "request_key": "commit-1",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3"
}
```

응답:
```json
{
  "command_id": "09d7cf86-da55-416a-947e-b50a08fe6d92",
  "kind": "LATEST_COMMIT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:44:03.426410+09:00",
  "evidence_id": "81255933-ff84-4ea1-b845-c81cb837dfa2",
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
  "latest_change_no": 1,
  "draft_generation": 2,
  "changed": true
}
```

### 5. 레슨 상세(최신본 포함)

`GET /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3?include_latest=true` → **200**

응답:
```json
{
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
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
      "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
      "updated_at": "2026-12-03T10:44:03.426410+09:00",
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
        "edit_id": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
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
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
  "goals": [
    {
      "platform_id": "PL01",
      "goal_key": "kmong.product",
      "operation": "REGISTER",
      "external_account_id": "d42c864d-154c-449b-b8db-fa67068735de",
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
    "command_id": "a51bc6b2-9344-4a7b-b416-4feaf58f1274",
    "kind": "WORK_CREATE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:03.612063+09:00",
    "evidence_id": "a44741f4-1ccf-44d0-9bb0-a0083a8f8f56",
    "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
    "selection_change_no": 1
  },
  "current_work": {
    "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
    "environment": "MOCK",
    "selection_change_no": 1,
    "goals": [
      {
        "item": {
          "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
          "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
          "external_account_id": "d42c864d-154c-449b-b8db-fa67068735de"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "c2c41c4f-ec41-4d15-a1e6-d1396d6103ed",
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
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
  }
}
```

### 8. 필요한 값 입력(입력 오류가 있던 목표 수정)

`PATCH /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6` → **200**

요청:
```json
{
  "expected_selection_change_no": 1,
  "request_key": "edit-1",
  "edits": [
    {
      "action": "CHANGE",
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
      "prep_token": "c2c41c4f-ec41-4d15-a1e6-d1396d6103ed",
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
    "command_id": "42bbfaa4-9238-406d-9a5b-cb03a933da4c",
    "kind": "WORK_EDIT",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:03.795950+09:00",
    "evidence_id": "2e567270-65a9-4b1a-98f2-3087ed65b613",
    "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
    "selection_change_no": 2
  },
  "current_work": {
    "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
    "environment": "MOCK",
    "selection_change_no": 2,
    "goals": [
      {
        "item": {
          "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
          "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
          "external_account_id": "d42c864d-154c-449b-b8db-fa67068735de"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "babf52d3-97d6-4bfb-8512-1edb01af3ce0",
        "review": {
          "basis": {
            "prep_token": "babf52d3-97d6-4bfb-8512-1edb01af3ce0",
            "info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
            "scope_digest": "6771a07c320e1fb451b505815f175d93d110de2337a56d490c876ab2eedaa8c0"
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
    "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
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
    "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
    "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
    "expected_selection_change_no": 2
  }
}
```

응답:
```json
{
  "action": "OPEN",
  "receipt": {
    "command_id": "b6551e74-052a-4381-ac3b-bd7a658e1e6a",
    "kind": "AUTH_OPEN",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:03.906528+09:00",
    "evidence_id": "7188002c-9427-4732-aeb0-20224d3c1380",
    "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
    "generation": 1
  },
  "current": {
    "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
    "generation": 1,
    "state": "HUMAN",
    "access": {
      "availability": "UNVERIFIED",
      "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
      "generation": 1,
      "account_check": "UNVERIFIED",
      "permission": "UNVERIFIED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": null
    }
  },
  "grant": {
    "viewer_grant": "4VXdKYaaDDPKUkAJelHorYcaZhLOX1wP5E_95GjsQJI",
    "generation": 1,
    "expires_at": "2026-12-03T10:49:03.906528+09:00"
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
  "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
  "generation": 1
}
```

응답:
```json
{
  "action": "FINISH",
  "receipt": {
    "command_id": "2ec2a076-d976-4046-b588-4bcfa2e38ac1",
    "kind": "AUTH_FINISH",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:04.189279+09:00",
    "evidence_id": "603387ca-2c2c-458b-a900-42aebc37f22a",
    "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
    "generation": 1
  },
  "current": {
    "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "d42c864d-154c-449b-b8db-fa67068735de",
    "identity_evidence_id": "cf88c9da-ce47-4d54-9143-f4c7f64a1a4e",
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
  "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
  "generation": 1
}
```

응답:
```json
{
  "action": "STATUS",
  "current": {
    "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "d42c864d-154c-449b-b8db-fa67068735de",
    "identity_evidence_id": "cf88c9da-ce47-4d54-9143-f4c7f64a1a4e",
    "account_hint": "mo***"
  }
}
```

### 12. 검토 내용 승인·수락

`POST /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6/acceptance` → **200**

요청:
```json
{
  "expected_selection_change_no": 2,
  "request_key": "accept-1",
  "goals": [
    {
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
      "intent": "MUTATION_APPROVAL",
      "approve_scope": true,
      "review_scope_digest": "6771a07c320e1fb451b505815f175d93d110de2337a56d490c876ab2eedaa8c0",
      "approve_information": true,
      "review_info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
      "prep_token": "babf52d3-97d6-4bfb-8512-1edb01af3ce0",
      "consents": []
    }
  ]
}
```

응답:
```json
{
  "command_id": "02358415-dede-4d62-a29d-4d9ae1e979e8",
  "kind": "WORK_ACCEPT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:44:04.316995+09:00",
  "evidence_id": "862785a2-b66a-49a9-ba68-cd879931c36e",
  "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
  "accepted_goal_ids": [
    "94866675-cb89-4451-aaf0-b8caef2cb513"
  ],
  "not_accepted": [],
  "selection_change_no": 3
}
```

### 13. 진행 중 상태 조회(수락 직후)

`GET /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6` → **200**

응답:
```json
{
  "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
        "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
        "external_account_id": "d42c864d-154c-449b-b8db-fa67068735de"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "UNDETERMINED",
          "attempt": "NOT_ATTEMPTED",
          "effect_id": "96b58ef4-4f5a-490e-a082-ccc6fc727307"
        }
      ]
    }
  ],
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
}
```

### 14. 결과 조회(작업자 실행 뒤)

`GET /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6` → **200**

응답:
```json
{
  "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
        "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
        "external_account_id": "d42c864d-154c-449b-b8db-fa67068735de"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "CONFIRMED",
          "attempt": "ATTEMPTED",
          "effect_id": "96b58ef4-4f5a-490e-a082-ccc6fc727307",
          "assessment": {
            "verdict": "CONFIRMED",
            "proof_refs": [
              "b3da1ef0-cbd9-4e09-9c2d-35d5c20f8253"
            ],
            "prior_effect": {
              "kind": "CANONICAL",
              "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
              "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
              "effect_id": "96b58ef4-4f5a-490e-a082-ccc6fc727307"
            }
          }
        }
      ]
    }
  ],
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
}
```

### 15. 레슨별 결과 집계

`GET /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/work-summary` → **200**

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
      "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
      "phase": "ENDED",
      "accepted": true,
      "result": "CONFIRMED"
    }
  ],
  "scope_ref": "008ab3f650b9fa5bb719716a172f1cf94eff59c2b4799b7263dfc111f72acab5",
  "environment": "MOCK"
}
```

### 16. 업무 이력

`GET /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6/history?limit=5` → **200**

응답:
```json
{
  "items": [
    {
      "record_id": "51e2c311-5b9c-44f2-b85f-99cef1b78aca",
      "record_kind": "JUDGMENT",
      "recorded_at": "2026-12-03T10:44:04.676007+09:00",
      "evidence_refs": [
        "b3da1ef0-cbd9-4e09-9c2d-35d5c20f8253"
      ],
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
      "record_id": "10a8d6ac-af4d-4ed5-8234-7d826b0c2b7a",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T10:44:04.603866+09:00",
      "evidence_refs": [],
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
      "record_id": "df5bcfb2-5577-4e0f-8bf0-216e1cf77a09",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T10:44:04.528053+09:00",
      "evidence_refs": [],
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
      "record_id": "2d4384ae-e500-41f9-bd1b-4e42617bbf6e",
      "record_kind": "ACCEPTANCE",
      "recorded_at": "2026-12-03T10:44:04.316995+09:00",
      "evidence_refs": [],
      "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage5",
        "environment": "INTERNAL"
      },
      "acceptance_event": {
        "decisions": [
          {
            "goal_id": "94866675-cb89-4451-aaf0-b8caef2cb513",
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
  "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
  "command_id": "02358415-dede-4d62-a29d-4d9ae1e979e8",
  "evidence_id": "862785a2-b66a-49a9-ba68-cd879931c36e",
  "confirmed_at": "2026-12-03T10:44:04.316995+09:00",
  "not_accepted": [],
  "accepted_goal_ids": [
    "94866675-cb89-4451-aaf0-b8caef2cb513"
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
      "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6",
      "environment": "MOCK",
      "created_at": "2026-12-03T10:44:03.612063+09:00",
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
      "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
    }
  ]
}
```

### 19. 접근 철회(진행 중 작업 중단)

`POST /v1/access-contexts/a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb/revocations` → **200**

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
  "command_id": "ca9c5324-abec-4f16-b455-3b64a4941665",
  "kind": "ACCESS_REVOKE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:44:04.916338+09:00",
  "evidence_id": "e5d30caa-27c7-4178-bcb0-662d6bde7579",
  "access_id": "a3ef9f6d-6552-4ca6-84ac-ec2a08fbf6eb",
  "generation": 1
}
```

### 20. 레슨 관리 종료 영향 조회(철회 뒤의 현재 범위)

`GET /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/deletion-impact` → **200**

응답:
```json
{
  "impact_ref": "20c03d8833655f7f89f2aa54de6c584a55b36107eb1dc6b8edd850890b826453",
  "affected_refs": [
    {
      "kind": "DRAFT",
      "ref": "e1bf1100-703b-4f5c-b8d9-67f868c9b4e3",
      "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
      "generation": 2
    },
    {
      "kind": "GOAL",
      "ref": "94866675-cb89-4451-aaf0-b8caef2cb513",
      "work_id": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6"
    },
    {
      "kind": "LATEST",
      "ref": "306daa65-1aa2-4900-8d7c-d24191da20d3",
      "revision": 1
    },
    {
      "kind": "WORK",
      "ref": "f86b7251-02a2-4a30-84b2-b4d0bf8627e6"
    }
  ],
  "blockers": [],
  "operation": "LESSON_RETIRE",
  "subject": {
    "kind": "LESSON",
    "ref": "306daa65-1aa2-4900-8d7c-d24191da20d3"
  }
}
```

### 21. 레슨 관리 종료

`POST /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/retirement` → **200**

요청:
```json
{
  "request_key": "retire-1",
  "impact_ref": "20c03d8833655f7f89f2aa54de6c584a55b36107eb1dc6b8edd850890b826453",
  "approved": true,
  "base_revision": 1
}
```

응답:
```json
{
  "command_id": "a272f06b-beb1-4eaf-92ba-d99c382b892d",
  "kind": "LESSON_RETIRE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T10:44:05.002831+09:00",
  "evidence_id": "63fac324-1f05-4d4f-94d5-47b247b72cc3",
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3"
}
```

### 22. 종료 뒤 상태 확인

`GET /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/deletion-impact` → **200**

응답:
```json
{
  "lesson_id": "306daa65-1aa2-4900-8d7c-d24191da20d3",
  "lifecycle": "DELETED"
}
```

### E0. (준비) 다른 레슨의 첫 임시저장

`PUT /v1/lessons/9125ed2d-92e7-4b03-b7b6-fbf479fae2fd/draft` → **200**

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
    "command_id": "e7522d52-59a0-4c13-ba33-8ee2074dd8fb",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T10:44:05.090222+09:00",
    "evidence_id": "adc9c4aa-bf8c-4bd8-a448-29c683daf75a",
    "lesson_id": "9125ed2d-92e7-4b03-b7b6-fbf479fae2fd",
    "draft_generation": 1,
    "edit_id": "0882266e-066b-45bb-8926-74112030564a",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "9125ed2d-92e7-4b03-b7b6-fbf479fae2fd",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "0882266e-066b-45bb-8926-74112030564a",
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

`PUT /v1/lessons/9125ed2d-92e7-4b03-b7b6-fbf479fae2fd/draft` → **409**

오래된 `draft_generation`/`edit_id`로 저장하면 서버의 현재 기준을 그대로 알려 줍니다.

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": "9c003101-538c-4139-9543-abcf3403d5af",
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
  "edit_id": "0882266e-066b-45bb-8926-74112030564a"
}
```

### E1b. 없는 레슨

`GET /v1/lessons/08e6170d-1fe1-4cbc-96ae-28fb1f76b9d3/draft` → **404**

응답:
```json
{
  "code": "NOT_FOUND",
  "message": "레슨을 찾을 수 없습니다."
}
```

### E2. 같은 키에 다른 내용

`POST /v1/lessons/306daa65-1aa2-4900-8d7c-d24191da20d3/latest` → **409**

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

`GET /v1/works/f86b7251-02a2-4a30-84b2-b4d0bf8627e6` → **401**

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
