# 찾아you · API 설계 문서

2026-12-21 검토본 · OpenAPI 17.5.0 · 설계 명세, 실제 구현 검증 별도.

[정본](../../design/api/openapi-v17.5.json) · [적용 우선순위](../../design/api/IMPLEMENTATION-BASELINE.json)

## 1. 공통 정보와 인증

HTTPS, Google 인증 후 서비스 JWT 쿠키(24시간, 연장 없음). Secure, HttpOnly, SameSite=Lax. 쓰기 요청은 CSRF 쿠키/헤더 및 Origin 검증. 보호 요청마다 활성 계정 및 소유권 확인. 외부 인증은 원격 브라우저에서 사용자 직접 수행하며 서비스 인증과 분리한다. 운영 URL은 배포 테스트 이후 확정한다. 공통 JSON 응답은 code, message, data이며 로그인 redirect 및 파일 응답은 개별 계약을 따른다. 비밀값은 로그에 기록하지 않는다.

## 2. API 목록 및 요구사항

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| A01 | POST | `/auth/google` | Google 로그인 |
| A02 | GET | `/account` | 계정 조회 |
| A03 | DELETE | `/account` | 계정 폐기 |
| A04 | DELETE | `/auth/session` | 로그아웃 |
| L01 | POST | `/lessons` | 레슨 생성 |
| L02 | GET | `/lessons` | 레슨 목록 |
| L03 | GET | `/lessons/{lesson_id}` | 레슨 상세 |
| L06 | DELETE | `/lessons/{lesson_id}` | 레슨 삭제 |
| L04 | PUT | `/lessons/{lesson_id}/draft` | 초안 저장 |
| L07 | DELETE | `/lessons/{lesson_id}/draft` | 초안 삭제 |
| L05 | PUT | `/lessons/{lesson_id}/latest` | 최신본 확정 |
| P01 | GET | `/platforms` | 플랫폼 목록 |
| W01 | POST | `/preparations` | 업무 준비 |
| W02 | POST | `/external-targets/observe` | 외부 대상 관측 |
| W03 | POST | `/executions` | 업무 실행 수락 |
| W04 | GET | `/works/{work_id}` | 업무 결과 조회 |
| I01 | POST | `/imports` | 기존 등록 가져오기 |
| A05 | PATCH | `/account/settings` | 설정 변경 |
| F01 | POST | `/materials/uploads` | 자료 업로드 허가 |
| F02 | GET | `/materials/{file_id}` | 자료 조회 |

## 3. 엔드포인트별 상세 명세

### A01 · POST /auth/google



- cookie: g_csrf_token (필수), {"type":"string"}

요청: application/x-www-form-urlencoded (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| credential | 본문 | string | 필수 | {"type":"string"} |
| g_csrf_token | 본문 | string | 필수 | {"type":"string"} |
| client_id | 본문 | string | 선택 | {"type":"string"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 303 | Redirect to / on success or fixed /login?error=allowlisted code on failure; success sets 24h session and CSRF cookies | {"Location":{"required":true,"schema":{"type":"string"}},"Set-Cookie":{"schema":{"type":"string"}}} |

### A02 · GET /account



| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"settings":{"$ref":"#/components/schemas/AccountSettings"}},"required":["settings"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### A03 · DELETE /account

Logical retirement; expire cookies; external posts unchanged.

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### A04 · DELETE /auth/session

Same-origin expired/invalid session cleanup exception; expire cookies. Missing/expired/invalid session exception requires trusted Origin; valid session requires CSRF.

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L01 · POST /lessons

 FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| snapshot_type | 본문 | string | 필수 | {"type":"string","enum":["draft","latest"]} |
| content | 본문 | #/components/schemas/Content | 필수 | {"$ref":"#/components/schemas/Content"} |
| materials | 본문 | #/components/schemas/DB_Lesson_Materials | 필수 | {"$ref":"#/components/schemas/DB_Lesson_Materials"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 201 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"lesson_id":{"type":"string","format":"uuid"}},"required":["lesson_id"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L02 · GET /lessons



| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"array","items":{"$ref":"#/components/schemas/LessonSummary"},"minItems":0}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L03 · GET /lessons/{lesson_id}



- path: lesson_id (필수), {"type":"string","format":"uuid"}
| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"$ref":"#/components/schemas/Lesson"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L06 · DELETE /lessons/{lesson_id}



- path: lesson_id (필수), {"type":"string","format":"uuid"}
| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L04 · PUT /lessons/{lesson_id}/draft

 FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

- path: lesson_id (필수), {"type":"string","format":"uuid"}

요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| content | 본문 | #/components/schemas/Content | 필수 | {"$ref":"#/components/schemas/Content"} |
| materials | 본문 | #/components/schemas/DB_Lesson_Materials | 필수 | {"$ref":"#/components/schemas/DB_Lesson_Materials"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L07 · DELETE /lessons/{lesson_id}/draft

Absent draft no-op; last snapshot conflict.

- path: lesson_id (필수), {"type":"string","format":"uuid"}
| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### L05 · PUT /lessons/{lesson_id}/latest

Nonempty semantic latest; selected snapshot material pointers only. FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

- path: lesson_id (필수), {"type":"string","format":"uuid"}

요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| 전체 | 본문 | 복합 | 계약 참조 | {"$ref":"#/components/schemas/LatestSave"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### P01 · GET /platforms



| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"array","items":{"$ref":"#/components/schemas/Platform"},"minItems":0}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### W01 · POST /preparations

Preparation ID iff any executable; DELETE inputs empty; required missing or blocking error prevents execution. Server validates operation-specific target and DELETE empty inputs; errors array contains blocking errors only. Server validates response against request operation: CREATE no target_url, CREATE/DELETE changes empty, executable UPDATE/DELETE exact target_url required. Bind target and changes to approval; reapprove if changed.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| operation | 본문 | string | 필수 | {"type":"string","enum":["CREATE","UPDATE","DELETE"]} |
| targets | 본문 | array | 필수 | {"type":"array","items":{"$ref":"#/components/schemas/Target"},"minItems":1,"uniqueItems":true} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"$ref":"#/components/schemas/Preparation"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### W02 · POST /external-targets/observe

Omitted lesson_id selects platform list; null forbidden. Overlapping scopes retain per-request results.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| targets | 본문 | array | 필수 | {"type":"array","items":{"type":"object","properties":{"platform_id":{"type":"integer","minimum":1,"maximum":9007199254740991},"lesson_id":{"type":"string","format":"uuid"}},"required":["platform_id"],"additionalProperties":false},"minItems":1,"uniqueItems":true} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 202 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"work_id":{"type":"integer","minimum":1,"maximum":9007199254740991}},"required":["work_id"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### W03 · POST /executions

Identical selection returns existing work; changed basis/selection conflict; no automatic external write retry.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| preparation_id | 본문 | integer | 필수 | {"type":"integer","minimum":1,"maximum":9007199254740991} |
| targets | 본문 | array | 필수 | {"type":"array","items":{"$ref":"#/components/schemas/Target"},"minItems":1,"uniqueItems":true} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 202 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"work_id":{"type":"integer","minimum":1,"maximum":9007199254740991}},"required":["work_id"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### W04 · GET /works/{work_id}

Ended requires exact one-to-one match with accepted goal identities; missing, duplicate, extra or mismatched results return 503. GET does not recover or execute.

- path: work_id (필수), {"type":"integer","minimum":1,"maximum":9007199254740991}
| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"$ref":"#/components/schemas/Work"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### I01 · POST /imports

Confirmed unlinked READ selection only; duplicate platform/url or destination/platform rejected; null creates applied-only lesson. Same owned source READ work_id and normalized full target/destination set returns original 202 and Location regardless of phase, before current link checks. Serialize acceptance per account; unknown lookup/commit 503 without new work; conflicting active or linked targets 409; composite duplicates 422. Different destination never returns original ID.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| work_id | 본문 | integer | 필수 | {"type":"integer","minimum":1,"maximum":9007199254740991} |
| targets | 본문 | array | 필수 | {"type":"array","items":{"type":"object","properties":{"platform_id":{"type":"integer","minimum":1,"maximum":9007199254740991},"url":{"type":"string","format":"uri","pattern":"^https?://"},"lesson_id":{"anyOf":[{"type":"string","format":"uuid"},{"type":"null"}]}},"required":["platform_id","url","lesson_id"],"additionalProperties":false},"minItems":1,"uniqueItems":true} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 202 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"work_id":{"type":"integer","minimum":1,"maximum":9007199254740991}},"required":["work_id"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 409 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 422 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### A05 · PATCH /account/settings

Update explicit background access consent; withdrawal fences background access and durably schedules profile purge. Origin required.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| background_access | 본문 | boolean | 필수 | {"type":"boolean"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 200 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"settings":{"$ref":"#/components/schemas/AccountSettings"}},"required":["settings"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### F01 · POST /materials/uploads

Issue owner-scoped staging upload grant. Origin required. Does not confirm upload.


요청: application/json (필수)

| 필드 | 위치 | 타입 | 필수 | 제약 |
|---|---|---|---|---|
| size_bytes | 본문 | integer | 필수 | {"type":"integer","minimum":1,"maximum":9007199254740991} |
| media_type | 본문 | string | 필수 | {"type":"string","minLength":1} |
| sha256 | 본문 | string | 필수 | {"type":"string","pattern":"^[A-Za-z0-9+/]{43}=$"} |

| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 201 | Success | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"object","properties":{"file_id":{"type":"string","format":"uuid"},"url":{"type":"string","format":"uri","pattern":"^https://"},"upload":{"type":"object","properties":{"url":{"type":"string","format":"uri","pattern":"^https://"},"fields":{"type":"object","additionalProperties":{"type":"string"}},"expires_at":{"type":"string","format":"date-time"}},"required":["url","fields","expires_at"],"additionalProperties":false}},"required":["file_id","url","upload"],"additionalProperties":false}},"required":["code","message","data"],"additionalProperties":false}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 413 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 415 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 429 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

### F02 · GET /materials/{file_id}

Only verified final object referenced by active owned lesson; no grant logging.

- path: file_id (필수), {"type":"string","format":"uuid"}
| HTTP | 의미 | 응답 스키마 |
|---|---|---|
| 303 | Temporary authorized read redirect | {"Location":{"required":true,"schema":{"type":"string","format":"uri","pattern":"^https://"}},"Cache-Control":{"required":true,"schema":{"type":"string","const":"no-store"}}} |
| 400 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 401 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 403 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 404 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 500 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |
| 503 | Error | {"application/json":{"schema":{"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"data":{"type":"null"}},"required":["code","message","data"],"additionalProperties":false}}} |

## 4. 입력 검증 및 권한 규칙

사용자 입력 ID는 권한 근거가 아니다. 서버가 인증 주체와 소유권을 검증한다. 승인된 대상·값·효과 범위를 벗어나지 않는다. 불명 효과는 재쓰기 금지. 파일 업로드 허가는 저장 완료가 아니며 소유권과 최종 객체 검증 후 참조한다.

## 5. Tool 정의 및 호출 흐름

| 모듈 | 호출자 | 입력 | 출력 | 실행 조건 |
|---|---|---|---|---|
| MA | P3 | 관측·기준·근거·범위 | 변경 후보·불확실성 | 코드로 의미 매핑 불가 |
| A2 | D2 | meta, untrusted_sources, tasks | task_id별 결과 | 최신본 확정 후 코드 우선 변환, 미해결만 |
| 예외 후보 S04 | R05 관문 | 승인 범위·실패 근거·관측 | PlanProposal 또는 HOLD | 기존 기준 모두 실패, 쓰기 미전송 입증 |

모델 직접 도구 호출 및 직접 DB 쓰기는 없다. 코드가 후보를 검증한다. S01 Reference 관측, S06 등록 정보 관측, S07 허용 세션 유지 중 S06/S07은 코드만 사용한다.

## 6. 실행 규칙 및 오류 대응

수락과 완료를 구별한다. 동일 수락 선택 재요청은 기존 업무 반환, 변경 선택 충돌. 불명 저장·효과는 조회로 확인하고 자동 재실행하지 않는다. 계정/플랫폼 실행 격리, 승인 범위 재검증, 세션 폐기 및 운영자 알림을 적용한다. 타임아웃 수치는 확정 계약과 구현 설정을 구별하며 임의로 정하지 않는다.

## 부록. 공통 스키마 사전

### DB_Lesson_Credential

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

### DB_Lesson_Contact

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

### DB_Lesson_Profile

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

### DB_Lesson_Item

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

### DB_Lesson_Curriculum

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

### DB_Lesson_Participants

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

### DB_Lesson_Location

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

### DB_Lesson_Slot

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

### DB_Lesson_Schedule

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

### DB_Lesson_Pricing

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

### DB_Lesson_Package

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

### DB_Lesson_Lesson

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

### DB_Lesson_Content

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

### DB_Lesson_Applied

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

### DB_Lesson_Materials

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

### DB_Lesson_CurriculumGroup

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

### DB_Lesson_MaterialTarget

```json
{
  "type": "string",
  "pattern": "^/(draft|latest|applied/(0|[1-9][0-9]*)/content)/(profile|lesson)(/([^~/]|~[01])*)*$"
}
```

### DB_Content

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```

### DB_Applied

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Applied"
}
```

### DB_Materials

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Materials"
}
```

### DB_PlatformReference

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

### DB_Reference_locator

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

### DB_Reference_target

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

### DB_Reference_expectation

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

### DB_Reference_choices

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

### DB_Reference_constraint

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

### DB_Reference_action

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

### DB_Reference_item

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

### DB_Reference_page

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

### DB_Reference_change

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

### DB_ReferencePages

```json
{
  "type": "array",
  "minItems": 1,
  "items": {
    "$ref": "#/components/schemas/DB_Reference_page"
  }
}
```

### ID

```json
{
  "type": "integer",
  "minimum": 1,
  "maximum": 9007199254740991
}
```

### UUID

```json
{
  "type": "string",
  "format": "uuid"
}
```

### Content

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```

### Material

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

### Applied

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

### Target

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

### Error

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

### Availability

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

### ObservationBody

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

### Observation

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

### ObservationSummary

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

### Lesson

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

### LessonSummary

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

### Platform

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

### Save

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

### Create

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

### PreparationTarget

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

### Preparation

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

### ReadItem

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

### ReadResult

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

### WriteResult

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

### ImportResult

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

### Work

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

### LatestValue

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

### LatestSave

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

### AccountSettings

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

### DB_SessionPolicy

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

