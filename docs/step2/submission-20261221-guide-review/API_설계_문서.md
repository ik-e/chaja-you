# 찾아you · API 설계 문서

2026-12-21 검토본 · OpenAPI 17.5.0 · 설계 명세, 실제 구현 검증 별도.

[정본](../../design/api/openapi-v17.5.json) · [적용 우선순위](../../design/api/IMPLEMENTATION-BASELINE.json)

## 1. API 공통 명세

### 1.1 기본 정보 및 통신 방식

- HTTPS 기반 REST API. 운영 URL은 배포 테스트 이후 확정한다.
- 계약 버전: OpenAPI 17.5.0. 실제 구현 검증은 별도 수행한다.

### 1.2 인증 및 권한

Google 인증 후 서비스 JWT 쿠키(24시간, 연장 없음)를 발급한다. Secure, HttpOnly, SameSite=Lax를 적용한다. 쓰기 요청은 CSRF 쿠키/헤더 및 Origin을 검증한다. 보호 요청마다 활성 계정 및 소유권을 확인하며 입력 ID 자체는 권한 근거가 아니다. 외부 인증은 원격 브라우저에서 사용자가 직접 수행하며 서비스 인증과 분리한다. 개별 예외는 해당 API 명세를 따른다.

### 1.3 공통 요청·응답 규칙

일반 JSON 응답은 code(응답 코드), message(설명), data(결과)를 사용한다. 로그인 및 파일 이동 응답은 개별 계약을 따른다. 형식 오류와 의미 제약 위반, 인증 실패와 권한 실패를 구별한다. 비밀값은 로그에 기록하지 않는다.

### 1.4 공통 실행 및 오류 대응 규칙

업무 접수와 완료를 구별한다. 승인된 대상·값·효과 범위를 벗어나지 않으며 실행 전 승인 기준을 재검증한다. 결과가 불명확한 저장·외부 효과는 조회로 확인하고 자동 재실행하지 않는다. 계정/플랫폼 실행 격리, 세션 폐기 및 운영자 알림을 적용한다. 타임아웃 수치는 확정 계약과 구현 설정을 구별하며 임의로 정하지 않는다. 개별 중복 처리와 상태 조건은 해당 API 명세에 둔다.

### 1.5 AI Tool 채택 여부

AI 모델이 직접 호출하는 Tool은 채택하지 않는다. 코드가 AI 모듈을 호출하고 후보 결과를 검증하며, 외부 실행 및 저장 권한은 코드에 있다. AI 모듈 입출력 및 호출 흐름의 상세 설계는 AI 설계 문서에서 다룬다.


### 1.6 공통 통신 구조

일반 오류 응답은 code, message, data(null)로 구성한다. 아래 예시의 코드는 설명용이며 운영 코드 확정을 의미하지 않는다.

```json
{"code":"EXAMPLE_ERROR","message":"요청한 대상을 조회할 수 없습니다.","data":null}
```


**Error**

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| code | string | 필수 | — |
| message | string | 필수 | — |

구조: object; additionalProperties: false

- AccountSettings: [DB AccountSettings](./데이터베이스_스키마_설계서.md#accountsettings)와 동일한 구조.

## 2. API 목록

관련 요구사항은 STEP1 기획서의 F01–F29를 의미하며 API ID와 별개다. 아래 연결은 API가 지원하는 요구사항이며 구현 완료나 단독 충족을 의미하지 않는다. F21 갱신은 별도 공개 API가 아니며 지원되는 업무의 승인 범위에서만 가능하다.

- A01: 서비스 인증 (공통)
- A02: 서비스 계정 조회 (공통)
- A03: 계정 폐기 (공통)
- A04: 서비스 로그아웃 (공통)
- A05: 백그라운드 접근 동의 (추가 정책)
- L01: F01, F03, F05
- L02: F02, F25
- L03: F02, F25
- L04: F01, F04, F05
- L05: F03, F05
- L06: 레슨 폐기 (지원)
- L07: F04, F05
- P01: F06
- W01: F06–F11, F14–F16
- W02: F12–F14, F22, F26–F28
- W03: F12–F13, F16–F24 (F21은 지원 조건 충족 시)
- W04: F12, F22–F25, F28–F29
- I01: F14, F25 (기존 게시물 가져오기 추가 범위)
- F01: F01, F05
- F02: F02


### 2.1 계정 및 인증

| ID | 메서드 | 경로 | 목적 | 관련 요구사항 |
|---|---|---|---|---|
| A01 | POST | `/auth/google` | Google 로그인 | 서비스 인증 (공통) |
| A02 | GET | `/account` | 계정 조회 | 서비스 계정 조회 (공통) |
| A03 | DELETE | `/account` | 계정 폐기 | 계정 폐기 (공통) |
| A04 | DELETE | `/auth/session` | 로그아웃 | 서비스 로그아웃 (공통) |
| A05 | PATCH | `/account/settings` | 설정 변경 | 백그라운드 접근 동의 (추가 정책) |

### 2.2 레슨 관리

| ID | 메서드 | 경로 | 목적 | 관련 요구사항 |
|---|---|---|---|---|
| L01 | POST | `/lessons` | 레슨 생성 | F01, F03, F05 |
| L02 | GET | `/lessons` | 레슨 목록 | F02, F25 |
| L03 | GET | `/lessons/{lesson_id}` | 레슨 상세 | F02, F25 |
| L06 | DELETE | `/lessons/{lesson_id}` | 레슨 삭제 | 레슨 폐기 (지원) |
| L04 | PUT | `/lessons/{lesson_id}/draft` | 초안 저장 | F01, F04, F05 |
| L07 | DELETE | `/lessons/{lesson_id}/draft` | 초안 삭제 | F04, F05 |
| L05 | PUT | `/lessons/{lesson_id}/latest` | 최신본 확정 | F03, F05 |

### 2.3 플랫폼 조회

| ID | 메서드 | 경로 | 목적 | 관련 요구사항 |
|---|---|---|---|---|
| P01 | GET | `/platforms` | 플랫폼 목록 | F06 |

### 2.4 외부 업무 처리

| ID | 메서드 | 경로 | 목적 | 관련 요구사항 |
|---|---|---|---|---|
| W01 | POST | `/preparations` | 업무 준비 | F06–F11, F14–F16 |
| W02 | POST | `/external-targets/observe` | 외부 대상 관측 | F12–F14, F22, F26–F28 |
| W03 | POST | `/executions` | 업무 실행 수락 | F12–F13, F16–F24 (F21은 지원 조건 충족 시) |
| W04 | GET | `/works/{work_id}` | 업무 결과 조회 | F12, F22–F25, F28–F29 |
| I01 | POST | `/imports` | 기존 등록 가져오기 | F14, F25 (기존 게시물 가져오기 추가 범위) |

### 2.5 자료 관리

| ID | 메서드 | 경로 | 목적 | 관련 요구사항 |
|---|---|---|---|---|
| F01 | POST | `/materials/uploads` | 자료 업로드 허가 | F01, F05 |
| F02 | GET | `/materials/{file_id}` | 자료 조회 | F02 |

## 3. API 상세 명세

작성 형식: [멘토 RESTful API Sample](https://app.notion.com/p/4389f0bdbadc8159ae1dcc5b964815ae). 실제 필드와 응답은 OpenAPI V17.5 기준이다.

### A01 · POST /auth/google

**Google 로그인** — Google 증명과 CSRF 토큰을 검증하고 활성 계정을 조회 또는 생성한다. 성공 시 /, 실패 시 허용된 오류 코드의 로그인 경로로 이동한다.

#### 요청 (Request)

- URL: `/auth/google`
- Method: `POST`
- Authorization: 서비스 세션 불필요, Google 증명 및 CSRF 검증
- ContentType: application/x-www-form-urlencoded
- Parameters:
  - `g_csrf_token` (cookie, string, 필수)

**요청 본문** (application/x-www-form-urlencoded)

- `credential` (string, 필수)
- `g_csrf_token` (string, 필수)
- `client_id` (string, 선택)

**요청 예시** (폼 인코딩, 가상 값)

```text
credential=EXAMPLE&g_csrf_token=EXAMPLE
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 303 — 지정 경로로 이동
  - 응답 본문 및 헤더는 원본 계약 참조

**응답 헤더 예시**

```http
HTTP/1.1 303 See Other
Location: /
```

**오류 (Errors)**

- 별도 오류 응답 대신 지정 경로 이동

#### 데이터 구조 및 참조


**응답 헤더**

- 303 Location: 필수; 이동 또는 생성된 자원 주소
- 303 Set-Cookie: 계약 조건에 따름; 쿠키 설정 또는 만료


### A02 · GET /account

**계정 조회** — 현재 활성 계정의 설정을 반환한다.

#### 요청 (Request)

- URL: `/account`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `settings` (AccountSettings, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "settings": {
      "background_access": false
    }
  }
}
```

**오류 (Errors)**

- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조

- AccountSettings: [공통 통신 구조](#16-공통-통신-구조) 참조.


### A03 · DELETE /account

**계정 폐기** — 계정과 소유 레슨을 논리 폐기하고 프로필 폐기 의무를 기록한다. 외부 게시물은 유지한다.

#### 요청 (Request)

- URL: `/account`
- Method: `DELETE`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


**응답 헤더**

- 200 Set-Cookie: 계약 조건에 따름; Expire session and CSRF cookies


### A04 · DELETE /auth/session

**로그아웃** — 쿠키와 뷰어 권한을 정리한다. 만료·무효 세션은 신뢰 Origin에서 정리 가능하다. 이미 수락된 업무를 취소하지 않는다.

#### 요청 (Request)

- URL: `/auth/session`
- Method: `DELETE`
- Authorization: 세션 쿠키 (만료·무효 정리 예외)
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


**응답 헤더**

- 200 Set-Cookie: 계약 조건에 따름; Expire session and CSRF cookies


### L01 · POST /lessons

**레슨 생성** — 초안 또는 최신본을 생성한다. 최신본은 의미 있는 값이 필요하다.

#### 요청 (Request)

- URL: `/lessons`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `snapshot_type` (string, 필수) — 허용값: draft, latest
- `content` (Content, 필수)
- `materials` (DB_Lesson_Materials, 필수)

**요청 예시** (설명용 값)

```json
{
  "snapshot_type": "draft",
  "content": {},
  "materials": []
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 201 — 생성 완료
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `lesson_id` (string, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "lesson_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Create

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| snapshot_type | string | 필수 | enum: ["draft","latest"] |
| content | Content | 필수 | — |
| materials | DB_Lesson_Materials | 필수 | — |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"snapshot_type":{"const":"latest"}}},"then":{"properties":{"content":{"$ref":"#/components/schemas/LatestValue"}}}}]


##### Content

구조: DB_Lesson_Content; 정본 참조

- DB_Lesson_Content: [DB Lesson_Content](./데이터베이스_스키마_설계서.md#lesson_content) 참조.
- DB_Lesson_Profile: [DB Lesson_Profile](./데이터베이스_스키마_설계서.md#lesson_profile) 참조.
- DB_Lesson_Credential: [DB Lesson_Credential](./데이터베이스_스키마_설계서.md#lesson_credential) 참조.
- DB_Lesson_Contact: [DB Lesson_Contact](./데이터베이스_스키마_설계서.md#lesson_contact) 참조.
- DB_Lesson_Lesson: [DB Lesson_Lesson](./데이터베이스_스키마_설계서.md#lesson_lesson) 참조.
- DB_Lesson_Package: [DB Lesson_Package](./데이터베이스_스키마_설계서.md#lesson_package) 참조.
- DB_Lesson_Curriculum: [DB Lesson_Curriculum](./데이터베이스_스키마_설계서.md#lesson_curriculum) 참조.
- DB_Lesson_Item: [DB Lesson_Item](./데이터베이스_스키마_설계서.md#lesson_item) 참조.
- DB_Lesson_CurriculumGroup: [DB Lesson_CurriculumGroup](./데이터베이스_스키마_설계서.md#lesson_curriculumgroup) 참조.
- DB_Lesson_Participants: [DB Lesson_Participants](./데이터베이스_스키마_설계서.md#lesson_participants) 참조.
- DB_Lesson_Schedule: [DB Lesson_Schedule](./데이터베이스_스키마_설계서.md#lesson_schedule) 참조.
- DB_Lesson_Location: [DB Lesson_Location](./데이터베이스_스키마_설계서.md#lesson_location) 참조.
- DB_Lesson_Slot: [DB Lesson_Slot](./데이터베이스_스키마_설계서.md#lesson_slot) 참조.
- DB_Lesson_Pricing: [DB Lesson_Pricing](./데이터베이스_스키마_설계서.md#lesson_pricing) 참조.
- DB_Lesson_Materials: [DB Lesson_Materials](./데이터베이스_스키마_설계서.md#lesson_materials) 참조.
- DB_Lesson_MaterialTarget: [DB Lesson_MaterialTarget](./데이터베이스_스키마_설계서.md#lesson_materialtarget) 참조.

##### LatestValue

구조: 복합; anyOf: [{"type":"string","pattern":"\\S"},{"type":"number"},{"type":"boolean"},{"type":"array","contains":{"$ref":"#/components/schemas/LatestValue"}},{"type":"object","not":{"additionalProperties":{"not":{"$ref":"#/components/schemas/LatestValue"}}}}]


**응답 헤더**

- 201 Location: 필수; 이동 또는 생성된 자원 주소


### L02 · GET /lessons

**레슨 목록** — 소유 활성 레슨과 기존 관측 요약을 조회한다. 외부 재접속 없음.

#### 요청 (Request)

- URL: `/lessons`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (array, 필수)
  - data 상세: array


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": []
}
```

**오류 (Errors)**

- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### LessonSummary

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| title | 복합 | 필수 | anyOf: [{"type":"string"},{"type":"null"}] |
| snapshots | array | 필수 | items: {"type":"string","enum":["draft","latest","applied"]}; minItems: 1; uniqueItems: true |
| observations | array | 필수 | items: {"$ref":"#/components/schemas/ObservationSummary"}; minItems: 0 |

구조: object; additionalProperties: false


##### ObservationSummary

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| review | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| student_requests | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| error | Error | 선택 | — |
| attempted_at | string | 선택 | format: "date-time" |

구조: object; additionalProperties: false; dependentRequired: {"error":["attempted_at"],"attempted_at":["error"]}

- Error: [공통 통신 구조](#16-공통-통신-구조) 참조.


### L03 · GET /lessons/{lesson_id}

**레슨 상세** — 소유 레슨의 세 저장본, 자료, 관측 정보를 반환한다.

#### 요청 (Request)

- URL: `/lessons/{lesson_id}`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, 필수)

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (Lesson, 필수)
  - data 상세: Lesson
- `lesson_id` (string, 필수)
- `draft` (복합, 필수)
- `latest` (복합, 필수)
- `applied` (복합, 필수)
- `materials` (DB_Lesson_Materials, 필수)
- `observations` (array, 필수)

**성공 응답 예시** (가상 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
    "draft": {},
    "latest": null,
    "applied": null,
    "materials": [],
    "observations": []
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Lesson

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| draft | 복합 | 필수 | anyOf: [{"$ref":"#/components/schemas/Content"},{"type":"null"}] |
| latest | 복합 | 필수 | anyOf: [{"$ref":"#/components/schemas/Content"},{"type":"null"}] |
| applied | 복합 | 필수 | anyOf: [{"type":"array","items":{"$ref":"#/components/schemas/Applied"},"minItems":1},{"type":"null"}] |
| materials | DB_Lesson_Materials | 필수 | — |
| observations | array | 필수 | items: {"$ref":"#/components/schemas/Observation"}; minItems: 0 |

구조: object; additionalProperties: false

- Content: [공통 또는 최초 정의](#content) 참조.
- DB_Lesson_Content: [DB Lesson_Content](./데이터베이스_스키마_설계서.md#lesson_content) 참조.
- DB_Lesson_Profile: [DB Lesson_Profile](./데이터베이스_스키마_설계서.md#lesson_profile) 참조.
- DB_Lesson_Credential: [DB Lesson_Credential](./데이터베이스_스키마_설계서.md#lesson_credential) 참조.
- DB_Lesson_Contact: [DB Lesson_Contact](./데이터베이스_스키마_설계서.md#lesson_contact) 참조.
- DB_Lesson_Lesson: [DB Lesson_Lesson](./데이터베이스_스키마_설계서.md#lesson_lesson) 참조.
- DB_Lesson_Package: [DB Lesson_Package](./데이터베이스_스키마_설계서.md#lesson_package) 참조.
- DB_Lesson_Curriculum: [DB Lesson_Curriculum](./데이터베이스_스키마_설계서.md#lesson_curriculum) 참조.
- DB_Lesson_Item: [DB Lesson_Item](./데이터베이스_스키마_설계서.md#lesson_item) 참조.
- DB_Lesson_CurriculumGroup: [DB Lesson_CurriculumGroup](./데이터베이스_스키마_설계서.md#lesson_curriculumgroup) 참조.
- DB_Lesson_Participants: [DB Lesson_Participants](./데이터베이스_스키마_설계서.md#lesson_participants) 참조.
- DB_Lesson_Schedule: [DB Lesson_Schedule](./데이터베이스_스키마_설계서.md#lesson_schedule) 참조.
- DB_Lesson_Location: [DB Lesson_Location](./데이터베이스_스키마_설계서.md#lesson_location) 참조.
- DB_Lesson_Slot: [DB Lesson_Slot](./데이터베이스_스키마_설계서.md#lesson_slot) 참조.
- DB_Lesson_Pricing: [DB Lesson_Pricing](./데이터베이스_스키마_설계서.md#lesson_pricing) 참조.

##### Applied

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| content | Content | 필수 | — |

구조: object; additionalProperties: false

- DB_Lesson_Materials: [DB Lesson_Materials](./데이터베이스_스키마_설계서.md#lesson_materials) 참조.
- DB_Lesson_MaterialTarget: [DB Lesson_MaterialTarget](./데이터베이스_스키마_설계서.md#lesson_materialtarget) 참조.

##### Observation

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| registration_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| exposure_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| review | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| student_requests | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| error | Error | 선택 | — |
| attempted_at | string | 선택 | format: "date-time" |

구조: object; additionalProperties: false; dependentRequired: {"error":["attempted_at"],"attempted_at":["error"]}

- Error: [공통 통신 구조](#16-공통-통신-구조) 참조.


### L06 · DELETE /lessons/{lesson_id}

**레슨 삭제** — 레슨을 논리 삭제한다. 외부 게시물 유지.

#### 요청 (Request)

- URL: `/lessons/{lesson_id}`
- Method: `DELETE`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, 필수)

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

### L04 · PUT /lessons/{lesson_id}/draft

**초안 저장** — 초안과 해당 자료 연결만 교체한다.

#### 요청 (Request)

- URL: `/lessons/{lesson_id}/draft`
- Method: `PUT`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - `lesson_id` (path, string, 필수)

**요청 본문** (application/json)

- `content` (Content, 필수)
- `materials` (DB_Lesson_Materials, 필수)

**요청 예시** (설명용 값)

```json
{
  "content": {},
  "materials": []
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Save

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| content | Content | 필수 | — |
| materials | DB_Lesson_Materials | 필수 | — |

구조: object; additionalProperties: false

- Content: [공통 또는 최초 정의](#content) 참조.
- DB_Lesson_Content: [DB Lesson_Content](./데이터베이스_스키마_설계서.md#lesson_content) 참조.
- DB_Lesson_Profile: [DB Lesson_Profile](./데이터베이스_스키마_설계서.md#lesson_profile) 참조.
- DB_Lesson_Credential: [DB Lesson_Credential](./데이터베이스_스키마_설계서.md#lesson_credential) 참조.
- DB_Lesson_Contact: [DB Lesson_Contact](./데이터베이스_스키마_설계서.md#lesson_contact) 참조.
- DB_Lesson_Lesson: [DB Lesson_Lesson](./데이터베이스_스키마_설계서.md#lesson_lesson) 참조.
- DB_Lesson_Package: [DB Lesson_Package](./데이터베이스_스키마_설계서.md#lesson_package) 참조.
- DB_Lesson_Curriculum: [DB Lesson_Curriculum](./데이터베이스_스키마_설계서.md#lesson_curriculum) 참조.
- DB_Lesson_Item: [DB Lesson_Item](./데이터베이스_스키마_설계서.md#lesson_item) 참조.
- DB_Lesson_CurriculumGroup: [DB Lesson_CurriculumGroup](./데이터베이스_스키마_설계서.md#lesson_curriculumgroup) 참조.
- DB_Lesson_Participants: [DB Lesson_Participants](./데이터베이스_스키마_설계서.md#lesson_participants) 참조.
- DB_Lesson_Schedule: [DB Lesson_Schedule](./데이터베이스_스키마_설계서.md#lesson_schedule) 참조.
- DB_Lesson_Location: [DB Lesson_Location](./데이터베이스_스키마_설계서.md#lesson_location) 참조.
- DB_Lesson_Slot: [DB Lesson_Slot](./데이터베이스_스키마_설계서.md#lesson_slot) 참조.
- DB_Lesson_Pricing: [DB Lesson_Pricing](./데이터베이스_스키마_설계서.md#lesson_pricing) 참조.
- DB_Lesson_Materials: [DB Lesson_Materials](./데이터베이스_스키마_설계서.md#lesson_materials) 참조.
- DB_Lesson_MaterialTarget: [DB Lesson_MaterialTarget](./데이터베이스_스키마_설계서.md#lesson_materialtarget) 참조.


### L07 · DELETE /lessons/{lesson_id}/draft

**초안 삭제** — 초안이 없으면 정상 처리, 초안만 존재하면 409.

#### 요청 (Request)

- URL: `/lessons/{lesson_id}/draft`
- Method: `DELETE`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - `lesson_id` (path, string, 필수)

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

### L05 · PUT /lessons/{lesson_id}/latest

**최신본 확정** — 의미 있는 최신본을 확정하고 해당 자료 연결만 교체한다.

#### 요청 (Request)

- URL: `/lessons/{lesson_id}/latest`
- Method: `PUT`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - `lesson_id` (path, string, 필수)

**요청 본문** (application/json)

- `content` (LatestValue, 필수) — 의미 있는 최신본
- `materials` (DB_Lesson_Materials, 필수)

구조: LatestSave

**요청 예시** (설명용 값)

```json
{
  "content": {
    "lesson": {
      "title": "기타 레슨"
    }
  },
  "materials": []
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (null, 필수)
  - data 상세: null


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": null
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### LatestSave

구조: 복합; allOf: [{"$ref":"#/components/schemas/Save"},{"properties":{"content":{"$ref":"#/components/schemas/LatestValue"}}}]

- Save: [공통 또는 최초 정의](#save) 참조.
- Content: [공통 또는 최초 정의](#content) 참조.
- DB_Lesson_Content: [DB Lesson_Content](./데이터베이스_스키마_설계서.md#lesson_content) 참조.
- DB_Lesson_Profile: [DB Lesson_Profile](./데이터베이스_스키마_설계서.md#lesson_profile) 참조.
- DB_Lesson_Credential: [DB Lesson_Credential](./데이터베이스_스키마_설계서.md#lesson_credential) 참조.
- DB_Lesson_Contact: [DB Lesson_Contact](./데이터베이스_스키마_설계서.md#lesson_contact) 참조.
- DB_Lesson_Lesson: [DB Lesson_Lesson](./데이터베이스_스키마_설계서.md#lesson_lesson) 참조.
- DB_Lesson_Package: [DB Lesson_Package](./데이터베이스_스키마_설계서.md#lesson_package) 참조.
- DB_Lesson_Curriculum: [DB Lesson_Curriculum](./데이터베이스_스키마_설계서.md#lesson_curriculum) 참조.
- DB_Lesson_Item: [DB Lesson_Item](./데이터베이스_스키마_설계서.md#lesson_item) 참조.
- DB_Lesson_CurriculumGroup: [DB Lesson_CurriculumGroup](./데이터베이스_스키마_설계서.md#lesson_curriculumgroup) 참조.
- DB_Lesson_Participants: [DB Lesson_Participants](./데이터베이스_스키마_설계서.md#lesson_participants) 참조.
- DB_Lesson_Schedule: [DB Lesson_Schedule](./데이터베이스_스키마_설계서.md#lesson_schedule) 참조.
- DB_Lesson_Location: [DB Lesson_Location](./데이터베이스_스키마_설계서.md#lesson_location) 참조.
- DB_Lesson_Slot: [DB Lesson_Slot](./데이터베이스_스키마_설계서.md#lesson_slot) 참조.
- DB_Lesson_Pricing: [DB Lesson_Pricing](./데이터베이스_스키마_설계서.md#lesson_pricing) 참조.
- DB_Lesson_Materials: [DB Lesson_Materials](./데이터베이스_스키마_설계서.md#lesson_materials) 참조.
- DB_Lesson_MaterialTarget: [DB Lesson_MaterialTarget](./데이터베이스_스키마_설계서.md#lesson_materialtarget) 참조.
- LatestValue: [공통 또는 최초 정의](#latestvalue) 참조.


### P01 · GET /platforms

**플랫폼 목록** — 업무별 지원 여부를 반환한다. 근거 부족은 unverified.

#### 요청 (Request)

- URL: `/platforms`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - 없음

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (array, 필수)
  - data 상세: array


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": []
}
```

**오류 (Errors)**

- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Platform

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| name | string | 필수 | — |
| operations | object | 필수 | additionalProperties: false |

구조: object; additionalProperties: false


##### Availability

구조: string; enum: ["supported","unsupported","unverified"]



### W01 · POST /preparations

**업무 준비** — 변환·필수 검사 후 승인 가능한 대상이 있을 때 준비 식별자를 발급한다.

#### 요청 (Request)

- URL: `/preparations`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `operation` (string, 필수) — 허용값: CREATE, UPDATE, DELETE
- `targets` (array, 필수)

**요청 예시** (설명용 값)

```json
{
  "operation": "CREATE",
  "targets": [
    {
      "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
      "platform_id": 1
    }
  ]
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (Preparation, 필수)
  - data 상세: Preparation
- `preparation_id` (integer, 선택)
- `targets` (array, 필수)

**성공 응답 예시** (가상 값; W01의 경우 실행 불가 대상 포함)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "targets": [
      {
        "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
        "platform_id": 1,
        "executable": false,
        "inputs": [],
        "missing": [
          {
            "field_id": "title",
            "label": "제목",
            "required": true
          }
        ],
        "errors": [],
        "effects": [],
        "changes": []
      }
    ]
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Preparation

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| preparation_id | integer | 선택 | minimum: 1; maximum: 9007199254740991 |
| targets | array | 필수 | items: {"$ref":"#/components/schemas/PreparationTarget"}; minItems: 1 |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"targets":{"contains":{"properties":{"executable":{"const":true}},"required":["executable"]}}}},"then":{"required":["preparation_id"]},"else":{"not":{"required":["preparation_id"]}}}]


##### PreparationTarget

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| executable | boolean | 필수 | — |
| inputs | array | 필수 | items: {"type":"object","properties":{"field_id":{"type":"string"},"label":{"type":"string"},"value":{}},"required":["field_id","label","value"],"additionalProperties":false}; minItems: 0 |
| missing | array | 필수 | items: {"type":"object","properties":{"field_id":{"type":"string"},"label":{"type":"string"},"required":{"type":"boolean"},"lesson_path":{"type":"string"}},"required":["field_id","label","required"],"additionalProperties":false}; minItems: 0 |
| errors | array | 필수 | items: {"type":"object","properties":{"code":{"type":"string"},"message":{"type":"string"},"field_id":{"type":"string"},"lesson_path":{"type":"string"}},"required":["code","message"],"additionalProperties":false}; minItems: 0 |
| effects | array | 필수 | items: {"type":"string"}; minItems: 0 |
| target_url | string | 선택 | format: "uri"; pattern: "^https?://" |
| changes | array | 필수 | items: {"type":"object","properties":{"field_id":{"type":"string"},"label":{"type":"string"},"before":{},"after":{}},"required":["field_id","label","after"],"additionalProperties":false} |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"executable":{"const":true}}},"then":{"properties":{"effects":{"minItems":1},"missing":{"not":{"contains":{"properties":{"required":{"const":true}},"required":["required"]}}},"errors":{"maxItems":0}}}}]


##### Target

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |

구조: object; additionalProperties: false



### W02 · POST /external-targets/observe

**외부 대상 관측** — 사용자 플랫폼 목록 또는 연결 대상의 최신 관측을 요청한다. 임의 URL 입력 금지.

#### 요청 (Request)

- URL: `/external-targets/observe`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `targets` (array, 필수)

**요청 예시** (설명용 값)

```json
{
  "targets": [
    {
      "platform_id": 1
    }
  ]
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 202 — 업무 접수 (완료 아님)
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `work_id` (integer, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "work_id": 102
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


**응답 헤더**

- 202 Location: 필수; 이동 또는 생성된 자원 주소


### W03 · POST /executions

**업무 실행 수락** — 승인 대상과 최신본·자료·연결·Reference 기준을 재검증한다. 동일 선택은 기존 업무 반환, 변경 선택은 충돌.

#### 요청 (Request)

- URL: `/executions`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `preparation_id` (integer, 필수)
- `targets` (array, 필수)

**요청 예시** (설명용 값)

```json
{
  "preparation_id": 101,
  "targets": [
    {
      "lesson_id": "550e8400-e29b-41d4-a716-446655440000",
      "platform_id": 1
    }
  ]
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 202 — 업무 접수 (완료 아님)
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `work_id` (integer, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "work_id": 103
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조

- Target: [공통 또는 최초 정의](#target) 참조.

**응답 헤더**

- 202 Location: 필수; 이동 또는 생성된 자원 주소


### W04 · GET /works/{work_id}

**업무 결과 조회** — 수락 목표와 종료 결과 일대일 검증. 외부 효과와 내부 반영을 구분한다. 조회 자체는 실행 또는 복구하지 않는다.

#### 요청 (Request)

- URL: `/works/{work_id}`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - `work_id` (path, integer, 필수)

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (Work, 필수)
  - data 상세: Work


**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "operation": "CREATE",
    "status": "accepted"
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


##### Work

구조: 복합; oneOf: [{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","READ","UPDATE","DELETE","IMPORT"]},"status":{"type":"string","enum":["accepted","running"]}},"required":["operation","status"],"additionalProperties":false},{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","READ","UPDATE","DELETE","IMPORT"]},"status":{"const":"interaction_required"},"interaction":{"type":"object","properties":{"platform_id":{"type":"integer","minimum":1,"maximum":9007199254740991},"url":{"type":"string","format":"uri","pattern":"^https?://"},"expires_at":{"type":"string","format":"date-time"}},"required":["platform_id","url","expires_at"],"additionalProperties":false}},"required":["operation","status","interaction"],"additionalProperties":false},{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","UPDATE","DELETE"]},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/WriteResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false},{"type":"object","properties":{"operation":{"const":"READ"},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/ReadResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false},{"type":"object","properties":{"operation":{"const":"IMPORT"},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/ImportResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false}]


##### WriteResult

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 선택 | format: "uri"; pattern: "^https?://" |
| external_effect | string | 필수 | enum: ["confirmed","failed","not_reached","unknown"] |
| applied_update | string | 필수 | enum: ["confirmed","not_required","failed","unknown"] |
| effects | array | 필수 | items: {"type":"string"}; minItems: 0 |
| error | Error | 선택 | — |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"external_effect":{"const":"confirmed"}}},"else":{"properties":{"applied_update":{"const":"not_required"}}}},{"if":{"anyOf":[{"properties":{"external_effect":{"type":"string","enum":["failed","not_reached","unknown"]}}},{"properties":{"applied_update":{"type":"string","enum":["failed","unknown"]}}}]},"then":{"required":["error"]}}]

- Error: [공통 통신 구조](#16-공통-통신-구조) 참조.

##### ReadResult

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| lesson_id | string | 선택 | format: "uuid" |
| items | array | 필수 | items: {"$ref":"#/components/schemas/ReadItem"}; minItems: 0 |
| error | Error | 선택 | — |

구조: object; additionalProperties: false


##### ReadItem

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| title | 복합 | 필수 | anyOf: [{"type":"string"},{"type":"null"}] |
| lesson_id | 복합 | 선택 | anyOf: [{"type":"string","format":"uuid"},{"type":"null"}] |
| observation | ObservationBody | 필수 | — |
| error | Error | 선택 | — |

구조: object; additionalProperties: false; anyOf: [{"required":["lesson_id"]},{"required":["error"]}]


##### ObservationBody

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| registration_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| exposure_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| review | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| student_requests | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| error | Error | 선택 | — |
| attempted_at | string | 선택 | format: "date-time" |

구조: object; additionalProperties: false; dependentRequired: {"error":["attempted_at"],"attempted_at":["error"]}


##### ImportResult

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| lesson_id | 복합 | 필수 | anyOf: [{"type":"string","format":"uuid"},{"type":"null"}] |
| result | string | 필수 | enum: ["confirmed","failed","not_reached","unknown"] |
| error | Error | 선택 | — |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"result":{"const":"confirmed"}}},"then":{"properties":{"lesson_id":{"type":"string","format":"uuid"}}},"else":{"required":["error"]}}]



### I01 · POST /imports

**기존 등록 가져오기** — 확인된 미연결 등록물만 가져온다. 동일 정규화 선택은 기존 업무 반환. 신규 레슨은 applied-only.

#### 요청 (Request)

- URL: `/imports`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `work_id` (integer, 필수)
- `targets` (array, 필수)

**요청 예시** (설명용 값)

```json
{
  "work_id": 102,
  "targets": [
    {
      "platform_id": 1,
      "url": "https://example.com/listing/1",
      "lesson_id": null
    }
  ]
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 202 — 업무 접수 (완료 아님)
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `work_id` (integer, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "work_id": 104
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


**응답 헤더**

- 202 Location: 필수; 이동 또는 생성된 자원 주소


### A05 · PATCH /account/settings

**설정 변경** — 동의와 근거를 원자적으로 저장한다. 철회 시 신규 자동 접근을 차단하고 폐기 의무를 기록한다.

#### 요청 (Request)

- URL: `/account/settings`
- Method: `PATCH`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `background_access` (boolean, 필수)

**요청 예시** (설명용 값)

```json
{
  "background_access": false
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 200 — 정상 처리
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `settings` (AccountSettings, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "settings": {
      "background_access": false
    }
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조

- AccountSettings: [공통 통신 구조](#16-공통-통신-구조) 참조.


### F01 · POST /materials/uploads

**자료 업로드 허가** — 소유자 범위의 자료 업로드 허가를 발급한다. 실제 저장 완료는 아니다.

#### 요청 (Request)

- URL: `/materials/uploads`
- Method: `POST`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: application/json
- Parameters:
  - 없음

**요청 본문** (application/json)

- `size_bytes` (integer, 필수)
- `media_type` (string, 필수)
- `sha256` (string, 필수)

**요청 예시** (설명용 값)

```json
{
  "size_bytes": 1024,
  "media_type": "image/png",
  "sha256": "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
}
```

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 201 — 생성 완료
- `code` (string, 필수)
- `message` (string, 필수)
- `data` (object, 필수)
  - data 상세: object
- `file_id` (string, 필수)
- `url` (string, 필수)
- `upload` (object, 필수)

**성공 응답 예시** (설명용 코드 및 값)

```json
{
  "code": "EXAMPLE_SUCCESS",
  "message": "정상 처리",
  "data": {
    "file_id": "550e8400-e29b-41d4-a716-446655440000",
    "url": "https://example.com/materials/550e8400-e29b-41d4-a716-446655440000",
    "upload": {
      "url": "https://example.com/upload",
      "fields": {
        "key": "example"
      },
      "expires_at": "2026-12-21T12:00:00Z"
    }
  }
}
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 413 — 허용 크기 초과
- HTTP Status: 415 — 지원하지 않는 자료 형식
- HTTP Status: 429 — 개별 계약 참조
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

### F02 · GET /materials/{file_id}

**자료 조회** — 활성 소유 레슨에 연결된 검증된 최종 자료만 조회한다.

#### 요청 (Request)

- URL: `/materials/{file_id}`
- Method: `GET`
- Authorization: 서비스 세션 쿠키 필수
- ContentType: 요청 본문 없음
- Parameters:
  - `file_id` (path, string, 필수)

#### 응답 (Response)

**성공 (Success)**

- HTTP Status: 303 — 지정 경로로 이동
  - 응답 본문 및 헤더는 원본 계약 참조

**응답 헤더 예시**

```http
HTTP/1.1 303 See Other
Location: https://example.com/temporary-download
Cache-Control: no-store
```

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

#### 데이터 구조 및 참조


**응답 헤더**

- 303 Location: 필수; 이동 또는 생성된 자원 주소
- 303 Cache-Control: 필수; no-store

