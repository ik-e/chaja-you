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
| 409 | `DRAFT_BASIS_CONFLICT` | 임시저장·확정·폐기의 기준이 바뀜(`has_open_draft`, `edit_id`, `draft_generation`, `current_latest_revision` 포함) |
| 409 | `STALE_REVISION` | 업무 선택·준비 기준이 바뀜(`current_revision` 포함) |
| 409 | `IDEMPOTENCY_CONFLICT` | 같은 키에 다른 내용 |
| 409 | `INVALID_PHASE` | 지금 단계에서는 할 수 없음(종료된 레슨, 이미 수락된 업무 등) |
| 409 | `APPROVAL_INVALID` | 승인한 영향 범위가 바뀜 |
| 422 | `UNSUPPORTED_TARGET` 등 | 지원하지 않는 목표 |
| 503 | `RUNTIME_ERROR` | 일시적 오류(결과를 확인한 뒤 다시 요청) |

## 5. 실제 요청·응답 예

아래는 한 번의 실제 실행 결과입니다(응답 상태 포함).

### 1. 임시저장(처음 저장)

`PUT /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/draft` → **200**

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
    "command_id": "3406e29e-6887-4e2e-b3ba-88328d21ba50",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:58.487149+09:00",
    "evidence_id": "353133a9-705f-4363-94d6-413b0b947c70",
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
    "draft_generation": 1,
    "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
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

`PUT /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/draft` → **200**

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 1,
  "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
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
    "command_id": "4a339c53-cb53-4683-a032-110302de8da3",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:58.575219+09:00",
    "evidence_id": "c707980d-3575-4c9c-91e8-7c41f428763e",
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
    "draft_generation": 2,
    "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
    "base_revision": 0,
    "draft_generation": 2,
    "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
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

`GET /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/draft` → **200**

응답:
```json
{
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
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

`POST /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/latest` → **200**

요청:
```json
{
  "mode": "FROM_DRAFT",
  "request_key": "commit-1",
  "base_revision": 0,
  "draft_generation": 2,
  "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59"
}
```

응답:
```json
{
  "command_id": "77e096d4-7a7b-4fb3-818e-375a928296b7",
  "kind": "LATEST_COMMIT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T09:46:58.693950+09:00",
  "evidence_id": "f6914be0-ef36-41a5-9620-01d3c437291e",
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
  "latest_change_no": 1,
  "draft_generation": 2,
  "changed": true
}
```

### 5. 레슨 상세(최신본 포함)

`GET /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131?include_latest=true` → **200**

응답:
```json
{
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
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
      "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
      "updated_at": "2026-12-03T09:46:58.693950+09:00",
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
        "edit_id": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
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
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
  "goals": [
    {
      "platform_id": "PL01",
      "goal_key": "kmong.product",
      "operation": "REGISTER",
      "external_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa",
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
    "command_id": "d270bacd-3831-411c-9645-cbee15b6f466",
    "kind": "WORK_CREATE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:58.895706+09:00",
    "evidence_id": "bae1e457-6296-4f80-a714-b7cd2b9f034b",
    "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
    "selection_change_no": 1
  },
  "current_work": {
    "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
    "environment": "MOCK",
    "selection_change_no": 1,
    "goals": [
      {
        "item": {
          "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
          "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
          "external_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "7d481115-5bcd-4747-bdaf-78c13644c01b",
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
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
  }
}
```

### 8. 필요한 값 입력(입력 오류가 있던 목표 수정)

`PATCH /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c` → **200**

요청:
```json
{
  "expected_selection_change_no": 1,
  "request_key": "edit-1",
  "edits": [
    {
      "action": "CHANGE",
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
      "prep_token": "7d481115-5bcd-4747-bdaf-78c13644c01b",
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
    "command_id": "8486ccdc-4f4e-4f24-991b-30b10c5a1623",
    "kind": "WORK_EDIT",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:59.089810+09:00",
    "evidence_id": "a5b99918-cf7d-4551-9da1-2f2aa43d655b",
    "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
    "selection_change_no": 2
  },
  "current_work": {
    "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
    "environment": "MOCK",
    "selection_change_no": 2,
    "goals": [
      {
        "item": {
          "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
          "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
          "external_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa"
        },
        "disposition": "SELECTED",
        "access": {
          "availability": "UNVERIFIED"
        },
        "prep_token": "e2145454-b43f-484b-9f75-b7dfe7d57bed",
        "review": {
          "basis": {
            "prep_token": "e2145454-b43f-484b-9f75-b7dfe7d57bed",
            "info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
            "scope_digest": "e6255aac875a64adeae9a1063870bca499ed4bad65245d277461b2c8a47c242e"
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
    "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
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
    "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
    "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
    "expected_selection_change_no": 2
  }
}
```

응답:
```json
{
  "action": "OPEN",
  "receipt": {
    "command_id": "7df3c618-3bfe-4cba-9c32-ad7e4f8b3e32",
    "kind": "AUTH_OPEN",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:59.302969+09:00",
    "evidence_id": "bde3ea05-b65f-46f2-ba9c-adeb7bf07b98",
    "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
    "generation": 1
  },
  "current": {
    "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
    "generation": 1,
    "state": "HUMAN",
    "access": {
      "availability": "UNVERIFIED",
      "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
      "generation": 1,
      "account_check": "UNVERIFIED",
      "permission": "UNVERIFIED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": null
    }
  },
  "grant": {
    "viewer_grant": "-ZxfF9C516U6tivhzXM6LW30n7yM8Vfh18GT4fRlHkI",
    "generation": 1,
    "expires_at": "2026-12-03T09:51:59.302969+09:00"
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
  "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
  "generation": 1
}
```

응답:
```json
{
  "action": "FINISH",
  "receipt": {
    "command_id": "841d1ef7-b813-4fcf-87e9-b4a8c0118fe6",
    "kind": "AUTH_FINISH",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:46:59.512866+09:00",
    "evidence_id": "e5e4aecf-e6e1-4f0f-b7ea-073daf3d5e79",
    "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
    "generation": 1
  },
  "current": {
    "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa",
    "identity_evidence_id": "d394e6b3-9d2e-4e38-8b93-7f8080bf04cc",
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
  "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
  "generation": 1
}
```

응답:
```json
{
  "action": "STATUS",
  "current": {
    "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
    "generation": 1,
    "state": "VERIFIED",
    "access": {
      "availability": "USABLE",
      "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
      "generation": 1,
      "account_check": "MATCHED",
      "permission": "GRANTED",
      "access_block": "UNBLOCKED",
      "cleanup": "NOT_STARTED",
      "session_usage": "USABLE"
    },
    "verified_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa",
    "identity_evidence_id": "d394e6b3-9d2e-4e38-8b93-7f8080bf04cc",
    "account_hint": "mo***"
  }
}
```

### 12. 검토 내용 승인·수락

`POST /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c/acceptance` → **200**

요청:
```json
{
  "expected_selection_change_no": 2,
  "request_key": "accept-1",
  "goals": [
    {
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
      "intent": "MUTATION_APPROVAL",
      "approve_scope": true,
      "review_scope_digest": "e6255aac875a64adeae9a1063870bca499ed4bad65245d277461b2c8a47c242e",
      "approve_information": true,
      "review_info_digest": "a208543e3f3b6a0f887d13fb4e820bdba395b60c753432b91e9ea468062e4afd",
      "prep_token": "e2145454-b43f-484b-9f75-b7dfe7d57bed",
      "consents": []
    }
  ]
}
```

응답:
```json
{
  "command_id": "f6851a14-491f-498a-9d75-fedfa8d7f849",
  "kind": "WORK_ACCEPT",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T09:46:59.747654+09:00",
  "evidence_id": "f7bc1986-cf0a-4d69-afaf-011acc806ab0",
  "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
  "accepted_goal_ids": [
    "7440539c-ff0e-40a9-9966-bec0e5e6b695"
  ],
  "not_accepted": [],
  "selection_change_no": 3
}
```

### 13. 진행 중 상태 조회(수락 직후)

`GET /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c` → **200**

응답:
```json
{
  "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
        "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
        "external_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "UNDETERMINED",
          "attempt": "NOT_ATTEMPTED",
          "effect_id": "45fdaf1f-796c-486a-9926-af22f2e49a5d"
        }
      ]
    }
  ],
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
}
```

### 14. 결과 조회(작업자 실행 뒤)

`GET /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c` → **200**

응답:
```json
{
  "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
  "environment": "MOCK",
  "selection_change_no": 3,
  "goals": [
    {
      "item": {
        "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
        "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
        "external_account_id": "d6f98a84-cf6e-4f8f-a883-60797c6730aa"
      },
      "disposition": "ACCEPTED",
      "access": {
        "availability": "UNVERIFIED"
      },
      "effects": [
        {
          "result": "CONFIRMED",
          "attempt": "ATTEMPTED",
          "effect_id": "45fdaf1f-796c-486a-9926-af22f2e49a5d",
          "assessment": {
            "verdict": "CONFIRMED",
            "proof_refs": [
              "e9bda30f-8254-4dc4-9717-d688306518a9"
            ],
            "prior_effect": {
              "kind": "CANONICAL",
              "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
              "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
              "effect_id": "45fdaf1f-796c-486a-9926-af22f2e49a5d"
            }
          }
        }
      ]
    }
  ],
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
}
```

### 15. 레슨별 결과 집계

`GET /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/work-summary` → **200**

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
      "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
      "phase": "ENDED",
      "accepted": true,
      "result": "CONFIRMED"
    }
  ],
  "scope_ref": "e4b03bfe81be2477c54e862cd9189fbafcf43d9adc2c531bb77576160056d323",
  "environment": "MOCK"
}
```

### 16. 업무 이력

`GET /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c/history?limit=5` → **200**

응답:
```json
{
  "items": [
    {
      "record_id": "24f79470-f0f0-4fd0-b32f-d9f4e0e40b9b",
      "record_kind": "JUDGMENT",
      "recorded_at": "2026-12-03T09:47:00.095162+09:00",
      "evidence_refs": [
        "e9bda30f-8254-4dc4-9717-d688306518a9"
      ],
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
      "record_id": "d7dfce7c-c5e5-4523-92e1-74788767194b",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T09:47:00.024958+09:00",
      "evidence_refs": [],
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
      "record_id": "343d7be1-e376-4c0c-b85e-c4a76464347a",
      "record_kind": "ATTEMPT",
      "recorded_at": "2026-12-03T09:46:59.944564+09:00",
      "evidence_refs": [],
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
      "record_id": "1ea8fae3-99f7-4dd5-9de7-e3fbb4d69f43",
      "record_kind": "ACCEPTANCE",
      "recorded_at": "2026-12-03T09:46:59.747654+09:00",
      "evidence_refs": [],
      "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
      "source": {
        "kind": "INTERNAL_RECORD",
        "revision": "r03-stage5",
        "environment": "INTERNAL"
      },
      "acceptance_event": {
        "decisions": [
          {
            "goal_id": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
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
  "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
  "command_id": "f6851a14-491f-498a-9d75-fedfa8d7f849",
  "evidence_id": "f7bc1986-cf0a-4d69-afaf-011acc806ab0",
  "confirmed_at": "2026-12-03T09:46:59.747654+09:00",
  "not_accepted": [],
  "accepted_goal_ids": [
    "7440539c-ff0e-40a9-9966-bec0e5e6b695"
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
      "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c",
      "environment": "MOCK",
      "created_at": "2026-12-03T09:46:58.895706+09:00",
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
      "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
    }
  ]
}
```

### 19. 접근 철회(진행 중 작업 중단)

`POST /v1/access-contexts/9c881c74-efd9-4774-bc0a-7528d748a6ab/revocations` → **200**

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
  "command_id": "307b406b-abe2-4b35-b4cc-c9956555240a",
  "kind": "ACCESS_REVOKE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T09:47:00.347946+09:00",
  "evidence_id": "c48ef382-336b-4b67-9e06-a17130259fc5",
  "access_id": "9c881c74-efd9-4774-bc0a-7528d748a6ab",
  "generation": 1
}
```

### 20. 레슨 관리 종료 영향 조회(철회 뒤의 현재 범위)

`GET /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/deletion-impact` → **200**

응답:
```json
{
  "impact_ref": "dc68d79912b17833cae97f942ae397657a842829ff3cf3fb9fbd60a55e7b0e41",
  "affected_refs": [
    {
      "kind": "DRAFT",
      "ref": "75ef03a2-f1a7-4325-b8fa-1c8337632e59",
      "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
      "generation": 2
    },
    {
      "kind": "GOAL",
      "ref": "7440539c-ff0e-40a9-9966-bec0e5e6b695",
      "work_id": "79f66f62-10ae-40dd-8bf4-80f612ba303c"
    },
    {
      "kind": "LATEST",
      "ref": "21005046-d424-4b62-a216-6c3ade6d0131",
      "revision": 1
    },
    {
      "kind": "WORK",
      "ref": "79f66f62-10ae-40dd-8bf4-80f612ba303c"
    }
  ],
  "blockers": [],
  "operation": "LESSON_RETIRE",
  "subject": {
    "kind": "LESSON",
    "ref": "21005046-d424-4b62-a216-6c3ade6d0131"
  }
}
```

### 21. 레슨 관리 종료

`POST /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/retirement` → **200**

요청:
```json
{
  "request_key": "retire-1",
  "impact_ref": "dc68d79912b17833cae97f942ae397657a842829ff3cf3fb9fbd60a55e7b0e41",
  "approved": true,
  "base_revision": 1
}
```

응답:
```json
{
  "command_id": "d8b28540-f870-447b-b097-f0b8e30c98e9",
  "kind": "LESSON_RETIRE",
  "state": "COMMITTED",
  "confirmed_at": "2026-12-03T09:47:00.456085+09:00",
  "evidence_id": "4cd14772-2654-44e1-b71a-3c06c1c96446",
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131"
}
```

### 22. 종료 뒤 상태 확인

`GET /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/deletion-impact` → **200**

응답:
```json
{
  "lesson_id": "21005046-d424-4b62-a216-6c3ade6d0131",
  "lifecycle": "DELETED"
}
```

### E0. (준비) 다른 레슨의 첫 임시저장

`PUT /v1/lessons/e80ebe19-b4b6-4e34-be18-ee95dc9b287b/draft` → **200**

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
    "command_id": "651f5764-dba0-4f29-95f5-5baf5dce2bc9",
    "kind": "DRAFT_SAVE",
    "state": "COMMITTED",
    "confirmed_at": "2026-12-03T09:47:00.570589+09:00",
    "evidence_id": "13c2eddc-c713-4f19-af24-a8e31cda99dc",
    "lesson_id": "e80ebe19-b4b6-4e34-be18-ee95dc9b287b",
    "draft_generation": 1,
    "edit_id": "53a5ceed-b38a-4a90-95b3-d48e8a9b286b",
    "changed": true
  },
  "current_draft": {
    "lesson_id": "e80ebe19-b4b6-4e34-be18-ee95dc9b287b",
    "base_revision": 0,
    "draft_generation": 1,
    "edit_id": "53a5ceed-b38a-4a90-95b3-d48e8a9b286b",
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

`PUT /v1/lessons/e80ebe19-b4b6-4e34-be18-ee95dc9b287b/draft` → **409**

오래된 `draft_generation`/`edit_id`로 저장하면 서버의 현재 기준을 그대로 알려 줍니다.

요청:
```json
{
  "mode": "UPDATE",
  "base_revision": 0,
  "draft_generation": 0,
  "edit_id": "18e31e80-5709-4816-9fb9-5d5490285ce8",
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
  "edit_id": "53a5ceed-b38a-4a90-95b3-d48e8a9b286b"
}
```

### E1b. 없는 레슨

`GET /v1/lessons/ac98b4cb-3591-472b-9151-fcc66c7bbc03/draft` → **404**

응답:
```json
{
  "code": "NOT_FOUND",
  "message": "레슨을 찾을 수 없습니다."
}
```

### E2. 같은 키에 다른 내용

`POST /v1/lessons/21005046-d424-4b62-a216-6c3ade6d0131/latest` → **409**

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

`GET /v1/works/79f66f62-10ae-40dd-8bf4-80f612ba303c` → **401**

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
