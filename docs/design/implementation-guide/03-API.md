# Public API — V17.5

> 파생 문서. [정본](../api/openapi-v17.5.json) 우선. FILE-01 적용.

## POST /auth/google





- Operation ID: A01
- 파라미터: g_csrf_token (cookie, string, 필수 예)

요청 (application/x-www-form-urlencoded): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| credential | string | 예 | {} |
| g_csrf_token | string | 예 | {} |
| client_id | string | 아니오 | {} |


- 응답 303: Redirect to / on success or fixed /login?error=allowlisted code on failure; success sets 24h session and CSRF cookies 

## GET /account





- Operation ID: A02

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["settings"],"additionalProperties":false} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## DELETE /account



Logical retirement; expire cookies; external posts unchanged.

- Operation ID: A03

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## DELETE /auth/session



Same-origin expired/invalid session cleanup exception; expire cookies. Missing/expired/invalid session exception requires trusted Origin; valid session requires CSRF.

- Operation ID: A04

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /lessons



 FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

- Operation ID: L01

요청 (application/json): Create


- 응답 201: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["lesson_id"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## GET /lessons





- Operation ID: L02

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | array<LessonSummary> | 예 | {"minItems":0} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## GET /lessons/{lesson_id}





- Operation ID: L03
- 파라미터: lesson_id (path, string, 필수 예)

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | Lesson | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## DELETE /lessons/{lesson_id}





- Operation ID: L06
- 파라미터: lesson_id (path, string, 필수 예)

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## PUT /lessons/{lesson_id}/draft



 FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

- Operation ID: L04
- 파라미터: lesson_id (path, string, 필수 예)

요청 (application/json): Save


- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## DELETE /lessons/{lesson_id}/draft



Absent draft no-op; last snapshot conflict.

- Operation ID: L07
- 파라미터: lesson_id (path, string, 필수 예)

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## PUT /lessons/{lesson_id}/latest



Nonempty semantic latest; selected snapshot material pointers only. FILE-01: validate and finalize owned staged material before atomic lesson commit; missing/not-ready 409, invalid 422, dependency/unknown 503.

- Operation ID: L05
- 파라미터: lesson_id (path, string, 필수 예)

요청 (application/json): LatestSave


- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## GET /platforms





- Operation ID: P01

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | array<Platform> | 예 | {"minItems":0} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /preparations



Preparation ID iff any executable; DELETE inputs empty; required missing or blocking error prevents execution. Server validates operation-specific target and DELETE empty inputs; errors array contains blocking errors only. Server validates response against request operation: CREATE no target_url, CREATE/DELETE changes empty, executable UPDATE/DELETE exact target_url required. Bind target and changes to approval; reapprove if changed.

- Operation ID: W01

요청 (application/json): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| operation | string | 예 | {"enum":["CREATE","UPDATE","DELETE"]} |
| targets | array<Target> | 예 | {"minItems":1,"uniqueItems":true} |


- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | Preparation | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /external-targets/observe



Omitted lesson_id selects platform list; null forbidden. Overlapping scopes retain per-request results.

- Operation ID: W02

요청 (application/json): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| targets | array<object> | 예 | {"minItems":1,"uniqueItems":true} |


- 응답 202: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["work_id"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /executions



Identical selection returns existing work; changed basis/selection conflict; no automatic external write retry.

- Operation ID: W03

요청 (application/json): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| preparation_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| targets | array<Target> | 예 | {"minItems":1,"uniqueItems":true} |


- 응답 202: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["work_id"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## GET /works/{work_id}



Ended requires exact one-to-one match with accepted goal identities; missing, duplicate, extra or mismatched results return 503. GET does not recover or execute.

- Operation ID: W04
- 파라미터: work_id (path, integer, 필수 예)

- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | Work | 예 | {} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /imports



Confirmed unlinked READ selection only; duplicate platform/url or destination/platform rejected; null creates applied-only lesson. Same owned source READ work_id and normalized full target/destination set returns original 202 and Location regardless of phase, before current link checks. Serialize acceptance per account; unknown lookup/commit 503 without new work; conflicting active or linked targets 409; composite duplicates 422. Different destination never returns original ID.

- Operation ID: I01

요청 (application/json): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| work_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| targets | array<object> | 예 | {"minItems":1,"uniqueItems":true} |


- 응답 202: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["work_id"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 409: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 422: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## PATCH /account/settings



Update explicit background access consent; withdrawal fences background access and durably schedules profile purge. Origin required.

- Operation ID: A05

요청 (application/json): AccountSettings


- 응답 200: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["settings"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## POST /materials/uploads



Issue owner-scoped staging upload grant. Origin required. Does not confirm upload.

- Operation ID: F01

요청 (application/json): object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| size_bytes | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| media_type | string | 예 | {"minLength":1} |
| sha256 | string | 예 | {"pattern":"^[A-Za-z0-9+/]{43}=$"} |


- 응답 201: Success object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | object | 예 | {"required":["file_id","url","upload"],"additionalProperties":false} |

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 413: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 415: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 429: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

## GET /materials/{file_id}



Only verified final object referenced by active owned lesson; no grant logging.

- Operation ID: F02
- 파라미터: file_id (path, string, 필수 예)

- 응답 303: Temporary authorized read redirect 

- 응답 400: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 401: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 403: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 404: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 500: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

- 응답 503: Error object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |
| data | null | 예 | {} |

# 공통 스키마

## DB_Lesson_Credential

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| type | string | 예 | {"minLength":1,"pattern":"\\S"} |
| description | string | 예 | {"minLength":1,"pattern":"\\S"} |
| start_month | string | 아니오 | {"pattern":"^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$"} |
| end_month | string | 아니오 | {"pattern":"^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$"} |
| ongoing | boolean | 아니오 | {} |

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

## DB_Lesson_Contact

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| type | string | 예 | {"enum":["PHONE","FAX"]} |
| value | string | 예 | {"minLength":1,"pattern":"\\S"} |
| public | boolean | 아니오 | {} |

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

## DB_Lesson_Profile

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| description | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| summary | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| credentials | array<DB_Lesson_Credential> | 아니오 | {} |
| contacts | array<DB_Lesson_Contact> | 아니오 | {"uniqueItems":true} |
| activity_name | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| headline | string | 아니오 | {"minLength":1,"pattern":"\\S"} |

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

## DB_Lesson_Item

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| title | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| description | string | 아니오 | {"minLength":1,"pattern":"\\S"} |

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

## DB_Lesson_Curriculum

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| items | array<DB_Lesson_Item> | 아니오 | {} |
| stages | array<DB_Lesson_CurriculumGroup> | 아니오 | {} |
| classes | array<DB_Lesson_CurriculumGroup> | 아니오 | {} |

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

## DB_Lesson_Participants

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| description | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| min | integer | 아니오 | {"minimum":1,"maximum":9007199254740991} |
| max | anyOf | 아니오 | {"anyOf":[{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}]} |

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

## DB_Lesson_Location

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| mode | string | 아니오 | {"enum":["ONLINE","IN_PERSON"]} |
| venue_type | string | 아니오 | {"enum":["INSTRUCTOR_SITE","PARTICIPANT_SITE","OTHER_SITE"]} |
| region | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| address | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| negotiable | boolean | 아니오 | {} |
| address_visibility | string | 아니오 | {"enum":["HIDDEN","REGION_ONLY","FULL_ADDRESS"]} |
| online_meeting_place | string | 아니오 | {"minLength":1,"pattern":"\\S","description":"Explicit publicly shareable online meeting service or place; never private joining credentials."} |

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

## DB_Lesson_Slot

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| day | string | 예 | {"enum":["MON","TUE","WED","THU","FRI","SAT","SUN"]} |
| start | string | 예 | {"pattern":"^([01][0-9]\|2[0-3]):[0-5][0-9]$"} |
| end | string | 예 | {"pattern":"^(([01][0-9]\|2[0-3]):[0-5][0-9]\|24:00)$"} |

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

## DB_Lesson_Schedule

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| location | DB_Lesson_Location | 아니오 | {} |
| available_times | array<DB_Lesson_Slot> | 아니오 | {"uniqueItems":true,"description":"Recurring weekly teaching windows; not actual dated appointments."} |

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

## DB_Lesson_Pricing

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| minutes_per_class | integer | 아니오 | {"minimum":1,"maximum":9007199254740991} |
| class_count | anyOf | 아니오 | {"anyOf":[{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}],"description":"Positive total count; null means explicitly undecided; omitted means not yet known."} |
| amount | integer | 아니오 | {"minimum":0,"maximum":9007199254740991,"description":"Confirmed integer KRW amount paired with price_time_unit."} |
| tax_included | boolean | 아니오 | {} |
| price_time_unit | string | 아니오 | {"enum":["TOTAL","PER_CLASS","PER_HOUR"],"description":"Whole selected offer / one class / 60 minutes."} |
| price_group_scope | string | 아니오 | {"enum":["PER_PERSON","PER_GROUP"]} |
| note | string | 아니오 | {"minLength":1,"pattern":"\\S"} |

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

## DB_Lesson_Package

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| title | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| description | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| curriculum | DB_Lesson_Curriculum | 아니오 | {} |
| participants | DB_Lesson_Participants | 아니오 | {} |
| schedule | array<DB_Lesson_Schedule> | 아니오 | {} |
| preparations | array<string> | 아니오 | {"uniqueItems":true} |
| pricing | DB_Lesson_Pricing | 아니오 | {} |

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

## DB_Lesson_Lesson

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| title | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| description | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| summary | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| keywords | array<string> | 아니오 | {"uniqueItems":true} |
| packages | array<DB_Lesson_Package> | 아니오 | {} |
| faq | array<object> | 아니오 | {} |
| notice | string | 아니오 | {"minLength":1,"pattern":"\\S"} |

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

## DB_Lesson_Content

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| profile | DB_Lesson_Profile | 아니오 | {} |
| lesson | DB_Lesson_Lesson | 아니오 | {} |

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

## DB_Lesson_Applied

array<object>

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

## DB_Lesson_Materials

array<object>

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

## DB_Lesson_CurriculumGroup

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| title | string | 아니오 | {"minLength":1,"pattern":"\\S"} |
| item_indices | array<integer> | 예 | {} |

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

## DB_Lesson_MaterialTarget

string

<details><summary>정확한 스키마</summary>

```json
{
  "type": "string",
  "pattern": "^/(draft|latest|applied/(0|[1-9][0-9]*)/content)/(profile|lesson)(/([^~/]|~[01])*)*$"
}
```
</details>

## DB_Content

DB_Lesson_Content

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```
</details>

## DB_Applied

DB_Lesson_Applied

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Applied"
}
```
</details>

## DB_Materials

DB_Lesson_Materials

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Materials"
}
```
</details>

## DB_PlatformReference

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| version | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| pages | DB_ReferencePages | 예 | {} |
| session_policy | DB_SessionPolicy | 아니오 | {} |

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

## DB_Reference_locator

oneOf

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

## DB_Reference_target

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| page_url | string | 아니오 | {"pattern":"^https?://[^\\s]+$"} |
| locator | string | 예 | {"pattern":"^(css\|xpath\|text\|label\|placeholder\|role\|dialog)=.+$"} |
| property | 복합 | 예 | {"enum":["text","value","checked","visible","enabled","exists","count","attribute"]} |
| attribute | string | 아니오 | {"minLength":1} |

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

## DB_Reference_expectation

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| target | DB_Reference_target | 예 | {} |
| expected | string,number,boolean,null | 예 | {} |
| op | 복합 | 아니오 | {"enum":["lt","gte"]} |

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

## DB_Reference_choices

oneOf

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

## DB_Reference_constraint

oneOf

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

## DB_Reference_action

oneOf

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

## DB_Reference_item

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| locator | DB_Reference_locator | 예 | {} |
| requires | array<DB_Reference_expectation> | 아니오 | {"minItems":1} |
| actions | array<DB_Reference_action> | 아니오 | {"minItems":1} |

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

## DB_Reference_page

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| page_url | string | 예 | {"pattern":"^https?://[^\\s]+$"} |
| access | array<string> | 아니오 | {"minItems":1,"uniqueItems":true} |
| items | array<DB_Reference_item> | 예 | {} |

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

## DB_Reference_change

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| target | DB_Reference_target | 예 | {} |
| expected | string,number,boolean,null | 예 | {} |
| op | 복합 | 아니오 | {"const":"delta"} |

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

## DB_ReferencePages

array<DB_Reference_page>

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

## ID

integer

<details><summary>정확한 스키마</summary>

```json
{
  "type": "integer",
  "minimum": 1,
  "maximum": 9007199254740991
}
```
</details>

## UUID

string

<details><summary>정확한 스키마</summary>

```json
{
  "type": "string",
  "format": "uuid"
}
```
</details>

## Content

DB_Lesson_Content

<details><summary>정확한 스키마</summary>

```json
{
  "$ref": "#/components/schemas/DB_Lesson_Content"
}
```
</details>

## Material

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| url | string | 예 | {"pattern":"^https?://[^\\s/?#@%{}\\\\]+([/?#][^\\s{}\\\\]*)?$"} |
| targets | array<DB_Lesson_MaterialTarget> | 예 | {"uniqueItems":true} |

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

## Applied

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| url | string | 예 | {"format":"uri","pattern":"^https?://"} |
| content | Content | 예 | {} |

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

## Target

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| lesson_id | string | 예 | {"format":"uuid"} |
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |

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

## Error

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| code | string | 예 | {} |
| message | string | 예 | {} |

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

## Availability

string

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

## ObservationBody

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| registration_status | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| exposure_status | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| review | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | Error | 아니오 | {} |
| attempted_at | string | 아니오 | {"format":"date-time"} |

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

## Observation

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| url | string | 예 | {"format":"uri","pattern":"^https?://"} |
| registration_status | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| exposure_status | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| review | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | Error | 아니오 | {} |
| attempted_at | string | 아니오 | {"format":"date-time"} |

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

## ObservationSummary

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| url | string | 예 | {"format":"uri","pattern":"^https?://"} |
| review | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| student_requests | oneOf | 예 | {"oneOf":[{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}]} |
| error | Error | 아니오 | {} |
| attempted_at | string | 아니오 | {"format":"date-time"} |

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

## Lesson

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| lesson_id | string | 예 | {"format":"uuid"} |
| draft | anyOf | 예 | {"anyOf":[{"$ref":"#/components/schemas/Content"},{"type":"null"}]} |
| latest | anyOf | 예 | {"anyOf":[{"$ref":"#/components/schemas/Content"},{"type":"null"}]} |
| applied | anyOf | 예 | {"anyOf":[{"type":"array","items":{"$ref":"#/components/schemas/Applied"},"minItems":1},{"type":"null"}]} |
| materials | DB_Lesson_Materials | 예 | {} |
| observations | array<Observation> | 예 | {"minItems":0} |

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

## LessonSummary

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| lesson_id | string | 예 | {"format":"uuid"} |
| title | anyOf | 예 | {"anyOf":[{"type":"string"},{"type":"null"}]} |
| snapshots | array<string> | 예 | {"minItems":1,"uniqueItems":true} |
| observations | array<ObservationSummary> | 예 | {"minItems":0} |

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

## Platform

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| name | string | 예 | {} |
| operations | object | 예 | {"required":["CREATE","READ","UPDATE","DELETE","IMPORT"],"additionalProperties":false} |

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

## Save

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| content | Content | 예 | {} |
| materials | DB_Lesson_Materials | 예 | {} |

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

## Create

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| snapshot_type | string | 예 | {"enum":["draft","latest"]} |
| content | Content | 예 | {} |
| materials | DB_Lesson_Materials | 예 | {} |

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

## PreparationTarget

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| lesson_id | string | 예 | {"format":"uuid"} |
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| executable | boolean | 예 | {} |
| inputs | array<object> | 예 | {"minItems":0} |
| missing | array<object> | 예 | {"minItems":0} |
| errors | array<object> | 예 | {"minItems":0} |
| effects | array<string> | 예 | {"minItems":0} |
| target_url | string | 아니오 | {"format":"uri","pattern":"^https?://","description":"Exact applied target for UPDATE/DELETE; forbidden for CREATE."} |
| changes | array<object> | 예 | {"description":"Expected UPDATE differences; before omitted when unknown. Empty for CREATE/DELETE."} |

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

## Preparation

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| preparation_id | integer | 아니오 | {"minimum":1,"maximum":9007199254740991} |
| targets | array<PreparationTarget> | 예 | {"minItems":1} |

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

## ReadItem

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| url | string | 예 | {"format":"uri","pattern":"^https?://"} |
| title | anyOf | 예 | {"anyOf":[{"type":"string"},{"type":"null"}]} |
| lesson_id | anyOf | 아니오 | {"anyOf":[{"type":"string","format":"uuid"},{"type":"null"}]} |
| observation | ObservationBody | 예 | {} |
| error | Error | 아니오 | {} |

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

## ReadResult

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| lesson_id | string | 아니오 | {"format":"uuid"} |
| items | array<ReadItem> | 예 | {"minItems":0} |
| error | Error | 아니오 | {} |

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

## WriteResult

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| lesson_id | string | 예 | {"format":"uuid"} |
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| url | string | 아니오 | {"format":"uri","pattern":"^https?://"} |
| external_effect | string | 예 | {"enum":["confirmed","failed","not_reached","unknown"]} |
| applied_update | string | 예 | {"enum":["confirmed","not_required","failed","unknown"]} |
| effects | array<string> | 예 | {"minItems":0} |
| error | Error | 아니오 | {} |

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

## ImportResult

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| platform_id | integer | 예 | {"minimum":1,"maximum":9007199254740991} |
| url | string | 예 | {"format":"uri","pattern":"^https?://"} |
| lesson_id | anyOf | 예 | {"anyOf":[{"type":"string","format":"uuid"},{"type":"null"}]} |
| result | string | 예 | {"enum":["confirmed","failed","not_reached","unknown"]} |
| error | Error | 아니오 | {} |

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

## Work

oneOf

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

## LatestValue

anyOf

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

## LatestSave

복합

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

## AccountSettings

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| background_access | boolean | 예 | {} |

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

## DB_SessionPolicy

object

| 필드 | 타입 | 필수 | 제약/설명 |
|---|---|---|---|
| idle_timeout_seconds | integer,null | 예 | {"minimum":1,"maximum":9007199254740991} |
| absolute_timeout_seconds | integer,null | 예 | {"minimum":1,"maximum":9007199254740991} |
| maintenance_interval_seconds | integer,null | 예 | {"minimum":1,"maximum":9007199254740991} |
| maintenance_action | string,null | 예 | {"pattern":"\\S"} |
| auth_check | string,null | 예 | {"pattern":"\\S"} |
| evidence | array<string> | 예 | {} |
| automation_permission | 복합 | 예 | {"enum":["allowed","denied","unknown"]} |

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
