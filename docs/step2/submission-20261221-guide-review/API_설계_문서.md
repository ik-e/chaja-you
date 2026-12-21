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

## 2. API 목록

### 2.1 계정 및 인증

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| A01 | POST | `/auth/google` | Google 로그인 |
| A02 | GET | `/account` | 계정 조회 |
| A03 | DELETE | `/account` | 계정 폐기 |
| A04 | DELETE | `/auth/session` | 로그아웃 |
| A05 | PATCH | `/account/settings` | 설정 변경 |

### 2.2 레슨 관리

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| L01 | POST | `/lessons` | 레슨 생성 |
| L02 | GET | `/lessons` | 레슨 목록 |
| L03 | GET | `/lessons/{lesson_id}` | 레슨 상세 |
| L06 | DELETE | `/lessons/{lesson_id}` | 레슨 삭제 |
| L04 | PUT | `/lessons/{lesson_id}/draft` | 초안 저장 |
| L07 | DELETE | `/lessons/{lesson_id}/draft` | 초안 삭제 |
| L05 | PUT | `/lessons/{lesson_id}/latest` | 최신본 확정 |

### 2.3 플랫폼 조회

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| P01 | GET | `/platforms` | 플랫폼 목록 |

### 2.4 외부 업무 처리

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| W01 | POST | `/preparations` | 업무 준비 |
| W02 | POST | `/external-targets/observe` | 외부 대상 관측 |
| W03 | POST | `/executions` | 업무 실행 수락 |
| W04 | GET | `/works/{work_id}` | 업무 결과 조회 |
| I01 | POST | `/imports` | 기존 등록 가져오기 |

### 2.5 자료 관리

| ID | 메서드 | 경로 | 목적 |
|---|---|---|---|
| F01 | POST | `/materials/uploads` | 자료 업로드 허가 |
| F02 | GET | `/materials/{file_id}` | 자료 조회 |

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

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 404 — 조회 가능한 대상 없음
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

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

**오류 (Errors)**

- HTTP Status: 400 — 요청 형식 오류
- HTTP Status: 401 — 인증 필요 또는 만료
- HTTP Status: 403 — 권한 또는 요청 출처 검증 실패
- HTTP Status: 409 — 현재 상태 또는 승인 기준 충돌
- HTTP Status: 422 — 입력 의미 또는 제약 위반
- HTTP Status: 500 — 서버 내부 오류
- HTTP Status: 503 — 의존 서비스 사용 불가 또는 처리 결과 불명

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

## 부록. API 입출력 공통 데이터 정의

API 요청·응답에서 직접 또는 간접 참조하는 데이터 구조만 수록한다. 저장 테이블과 내부 Reference 구조는 [DB 설계서](./데이터베이스_스키마_설계서.md)를 참조한다.

### DB_Lesson_Credential

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| type | string | 필수 | minLength: 1; pattern: "\\S" |
| description | string | 필수 | minLength: 1; pattern: "\\S" |
| start_month | string | 선택 | pattern: "^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$" |
| end_month | string | 선택 | pattern: "^(?!0000)[0-9]{4}-(0[1-9]\|1[0-2])$" |
| ongoing | boolean | 선택 | — |

구조: object; additionalProperties: false

### DB_Lesson_Contact

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| type | string | 필수 | enum: ["PHONE","FAX"] |
| value | string | 필수 | minLength: 1; pattern: "\\S" |
| public | boolean | 선택 | — |

구조: object; additionalProperties: false

### DB_Lesson_Profile

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| description | string | 선택 | minLength: 1; pattern: "\\S" |
| summary | string | 선택 | minLength: 1; pattern: "\\S" |
| credentials | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Credential"} |
| contacts | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Contact"}; uniqueItems: true |
| activity_name | string | 선택 | minLength: 1; pattern: "\\S" |
| headline | string | 선택 | minLength: 1; pattern: "\\S" |

구조: object; additionalProperties: false

### DB_Lesson_Item

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| title | string | 선택 | minLength: 1; pattern: "\\S" |
| description | string | 선택 | minLength: 1; pattern: "\\S" |

구조: object; additionalProperties: false; minProperties: 1

### DB_Lesson_Curriculum

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| items | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Item"} |
| stages | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_CurriculumGroup"} |
| classes | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_CurriculumGroup"} |

구조: object; additionalProperties: false; minProperties: 1

### DB_Lesson_Participants

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| description | string | 선택 | minLength: 1; pattern: "\\S" |
| min | integer | 선택 | minimum: 1; maximum: 9007199254740991 |
| max | 복합 | 선택 | anyOf: [{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}] |

구조: object; additionalProperties: false; minProperties: 1

### DB_Lesson_Location

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| mode | string | 선택 | enum: ["ONLINE","IN_PERSON"] |
| venue_type | string | 선택 | enum: ["INSTRUCTOR_SITE","PARTICIPANT_SITE","OTHER_SITE"] |
| region | string | 선택 | minLength: 1; pattern: "\\S" |
| address | string | 선택 | minLength: 1; pattern: "\\S" |
| negotiable | boolean | 선택 | — |
| address_visibility | string | 선택 | enum: ["HIDDEN","REGION_ONLY","FULL_ADDRESS"] |
| online_meeting_place | string | 선택 | minLength: 1; pattern: "\\S" |

구조: object; additionalProperties: false; minProperties: 1; allOf: [{"if":{"required":["venue_type"]},"then":{"required":["mode"],"properties":{"mode":{"const":"IN_PERSON"}}}},{"if":{"required":["online_meeting_place"]},"then":{"required":["mode"],"properties":{"mode":{"const":"ONLINE"}}}}]

### DB_Lesson_Slot

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| day | string | 필수 | enum: ["MON","TUE","WED","THU","FRI","SAT","SUN"] |
| start | string | 필수 | pattern: "^([01][0-9]\|2[0-3]):[0-5][0-9]$" |
| end | string | 필수 | pattern: "^(([01][0-9]\|2[0-3]):[0-5][0-9]\|24:00)$" |

구조: object; additionalProperties: false

### DB_Lesson_Schedule

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| location | DB_Lesson_Location | 선택 | — |
| available_times | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Slot"}; uniqueItems: true |

구조: object; additionalProperties: false; minProperties: 1

### DB_Lesson_Pricing

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| minutes_per_class | integer | 선택 | minimum: 1; maximum: 9007199254740991 |
| class_count | 복합 | 선택 | anyOf: [{"type":"integer","minimum":1,"maximum":9007199254740991},{"type":"null"}] |
| amount | integer | 선택 | minimum: 0; maximum: 9007199254740991 |
| tax_included | boolean | 선택 | — |
| price_time_unit | string | 선택 | enum: ["TOTAL","PER_CLASS","PER_HOUR"] |
| price_group_scope | string | 선택 | enum: ["PER_PERSON","PER_GROUP"] |
| note | string | 선택 | minLength: 1; pattern: "\\S" |

구조: object; additionalProperties: false; minProperties: 1; allOf: [{"if":{"required":["amount"]},"then":{"required":["price_time_unit"]}},{"if":{"required":["price_time_unit"]},"then":{"required":["amount"]}}]

### DB_Lesson_Package

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| title | string | 선택 | minLength: 1; pattern: "\\S" |
| description | string | 선택 | minLength: 1; pattern: "\\S" |
| curriculum | DB_Lesson_Curriculum | 선택 | — |
| participants | DB_Lesson_Participants | 선택 | — |
| schedule | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Schedule"} |
| preparations | array | 선택 | items: {"type":"string","minLength":1,"pattern":"\\S"}; uniqueItems: true |
| pricing | DB_Lesson_Pricing | 선택 | — |

구조: object; additionalProperties: false; minProperties: 1

### DB_Lesson_Lesson

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| title | string | 선택 | minLength: 1; pattern: "\\S" |
| description | string | 선택 | minLength: 1; pattern: "\\S" |
| summary | string | 선택 | minLength: 1; pattern: "\\S" |
| keywords | array | 선택 | items: {"type":"string","minLength":1,"pattern":"\\S"}; uniqueItems: true |
| packages | array | 선택 | items: {"$ref":"#/components/schemas/DB_Lesson_Package"} |
| faq | array | 선택 | items: {"type":"object","properties":{"question":{"type":"string","minLength":1,"pattern":"\\S"},"answer":{"type":"string","minLength":1,"pattern":"\\S"}},"required":["question","answer"],"additionalProperties":false} |
| notice | string | 선택 | minLength: 1; pattern: "\\S" |

구조: object; additionalProperties: false

### DB_Lesson_Content

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| profile | DB_Lesson_Profile | 선택 | — |
| lesson | DB_Lesson_Lesson | 선택 | — |

구조: object; additionalProperties: false

### DB_Lesson_Materials

구조: array; uniqueItems: true; items: {"type":"object","properties":{"url":{"type":"string","pattern":"^https?://[^\\s/?#@%{}\\\\]+([/?#][^\\s{}\\\\]*)?$"},"targets":{"type":"array","uniqueItems":true,"items":{"$ref":"#/components/schemas/DB_Lesson_MaterialTarget"}}},"required":["url","targets"],"additionalProperties":false}

### DB_Lesson_CurriculumGroup

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| title | string | 선택 | minLength: 1; pattern: "\\S" |
| item_indices | array | 필수 | items: {"type":"integer","minimum":0,"maximum":9007199254740991} |

구조: object; additionalProperties: false

### DB_Lesson_MaterialTarget

구조: string; pattern: "^/(draft\|latest\|applied/(0\|[1-9][0-9]*)/content)/(profile\|lesson)(/([^~/]\|~[01])*)*$"

### Content

구조: DB_Lesson_Content; 정본 참조

### Applied

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| content | Content | 필수 | — |

구조: object; additionalProperties: false

### Target

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |

구조: object; additionalProperties: false

### Error

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| code | string | 필수 | — |
| message | string | 필수 | — |

구조: object; additionalProperties: false

### Availability

구조: string; enum: ["supported","unsupported","unverified"]

### ObservationBody

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| registration_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| exposure_status | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| review | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| student_requests | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| error | Error | 선택 | — |
| attempted_at | string | 선택 | format: "date-time" |

구조: object; additionalProperties: false; dependentRequired: {"error":["attempted_at"],"attempted_at":["error"]}

### Observation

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

### ObservationSummary

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| review | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"string"},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| student_requests | 복합 | 필수 | oneOf: [{"type":"object","properties":{"state":{"const":"present"},"value":{"type":"integer","minimum":0},"observed_at":{"type":"string","format":"date-time"},"changed":{"type":"boolean"}},"required":["state","value","observed_at"],"additionalProperties":false},{"type":"object","properties":{"state":{"type":"string","enum":["absent","not_applicable","unsupported","unknown"]},"observed_at":{"type":"string","format":"date-time"}},"required":["state"],"additionalProperties":false}] |
| error | Error | 선택 | — |
| attempted_at | string | 선택 | format: "date-time" |

구조: object; additionalProperties: false; dependentRequired: {"error":["attempted_at"],"attempted_at":["error"]}

### Lesson

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| draft | 복합 | 필수 | anyOf: [{"$ref":"#/components/schemas/Content"},{"type":"null"}] |
| latest | 복합 | 필수 | anyOf: [{"$ref":"#/components/schemas/Content"},{"type":"null"}] |
| applied | 복합 | 필수 | anyOf: [{"type":"array","items":{"$ref":"#/components/schemas/Applied"},"minItems":1},{"type":"null"}] |
| materials | DB_Lesson_Materials | 필수 | — |
| observations | array | 필수 | items: {"$ref":"#/components/schemas/Observation"}; minItems: 0 |

구조: object; additionalProperties: false

### LessonSummary

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| lesson_id | string | 필수 | format: "uuid" |
| title | 복합 | 필수 | anyOf: [{"type":"string"},{"type":"null"}] |
| snapshots | array | 필수 | items: {"type":"string","enum":["draft","latest","applied"]}; minItems: 1; uniqueItems: true |
| observations | array | 필수 | items: {"$ref":"#/components/schemas/ObservationSummary"}; minItems: 0 |

구조: object; additionalProperties: false

### Platform

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| name | string | 필수 | — |
| operations | object | 필수 | additionalProperties: false |

구조: object; additionalProperties: false

### Save

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| content | Content | 필수 | — |
| materials | DB_Lesson_Materials | 필수 | — |

구조: object; additionalProperties: false

### Create

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| snapshot_type | string | 필수 | enum: ["draft","latest"] |
| content | Content | 필수 | — |
| materials | DB_Lesson_Materials | 필수 | — |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"snapshot_type":{"const":"latest"}}},"then":{"properties":{"content":{"$ref":"#/components/schemas/LatestValue"}}}}]

### PreparationTarget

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

### Preparation

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| preparation_id | integer | 선택 | minimum: 1; maximum: 9007199254740991 |
| targets | array | 필수 | items: {"$ref":"#/components/schemas/PreparationTarget"}; minItems: 1 |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"targets":{"contains":{"properties":{"executable":{"const":true}},"required":["executable"]}}}},"then":{"required":["preparation_id"]},"else":{"not":{"required":["preparation_id"]}}}]

### ReadItem

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| title | 복합 | 필수 | anyOf: [{"type":"string"},{"type":"null"}] |
| lesson_id | 복합 | 선택 | anyOf: [{"type":"string","format":"uuid"},{"type":"null"}] |
| observation | ObservationBody | 필수 | — |
| error | Error | 선택 | — |

구조: object; additionalProperties: false; anyOf: [{"required":["lesson_id"]},{"required":["error"]}]

### ReadResult

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| lesson_id | string | 선택 | format: "uuid" |
| items | array | 필수 | items: {"$ref":"#/components/schemas/ReadItem"}; minItems: 0 |
| error | Error | 선택 | — |

구조: object; additionalProperties: false

### WriteResult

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

### ImportResult

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| platform_id | integer | 필수 | minimum: 1; maximum: 9007199254740991 |
| url | string | 필수 | format: "uri"; pattern: "^https?://" |
| lesson_id | 복합 | 필수 | anyOf: [{"type":"string","format":"uuid"},{"type":"null"}] |
| result | string | 필수 | enum: ["confirmed","failed","not_reached","unknown"] |
| error | Error | 선택 | — |

구조: object; additionalProperties: false; allOf: [{"if":{"properties":{"result":{"const":"confirmed"}}},"then":{"properties":{"lesson_id":{"type":"string","format":"uuid"}}},"else":{"required":["error"]}}]

### Work

구조: 복합; oneOf: [{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","READ","UPDATE","DELETE","IMPORT"]},"status":{"type":"string","enum":["accepted","running"]}},"required":["operation","status"],"additionalProperties":false},{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","READ","UPDATE","DELETE","IMPORT"]},"status":{"const":"interaction_required"},"interaction":{"type":"object","properties":{"platform_id":{"type":"integer","minimum":1,"maximum":9007199254740991},"url":{"type":"string","format":"uri","pattern":"^https?://"},"expires_at":{"type":"string","format":"date-time"}},"required":["platform_id","url","expires_at"],"additionalProperties":false}},"required":["operation","status","interaction"],"additionalProperties":false},{"type":"object","properties":{"operation":{"type":"string","enum":["CREATE","UPDATE","DELETE"]},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/WriteResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false},{"type":"object","properties":{"operation":{"const":"READ"},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/ReadResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false},{"type":"object","properties":{"operation":{"const":"IMPORT"},"status":{"const":"ended"},"results":{"type":"array","items":{"$ref":"#/components/schemas/ImportResult"},"minItems":1}},"required":["operation","status","results"],"additionalProperties":false}]

### LatestValue

구조: 복합; anyOf: [{"type":"string","pattern":"\\S"},{"type":"number"},{"type":"boolean"},{"type":"array","contains":{"$ref":"#/components/schemas/LatestValue"}},{"type":"object","not":{"additionalProperties":{"not":{"$ref":"#/components/schemas/LatestValue"}}}}]

### LatestSave

구조: 복합; allOf: [{"$ref":"#/components/schemas/Save"},{"properties":{"content":{"$ref":"#/components/schemas/LatestValue"}}}]

### AccountSettings

| 필드 | 타입 | 필수 | 제약 |
|---|---|---|---|
| background_access | boolean | 필수 | — |

구조: object; additionalProperties: false

