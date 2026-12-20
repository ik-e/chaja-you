# 플랫폼 API 상세 설계 — 2026-12-20
TASK-071. 사용자 승인 방향: 플랫폼 식별 및 업무별 지원 정보만 제공. 기존 OpenAPI V16 PlatformList/ReferenceView 및 US15 @cb4760becfba52909744de4bce2a217c1c80dbe7 대조. DB V11 유지. 내부 모듈 및 전체 OpenAPI 통합은 전체 API 설계 후.
## 목록
P01 GET /platforms (기존 Q09 두 조회 통합). P02 GET /platforms/{platform_id}/reference 사용자용 목록에서 제외. Reference 원본 및 버전은 내부 조회. 별도 관리자 API 없음.
## P01 상세
Description: 플랫폼 선택 및 업무별 지원 여부 확인. Authorization: 서비스 session cookie, 활성 계정. Query/path/body 없음. Content-Type 응답 application/json. X-Request-ID 응답 헤더. 개인 응답 캐시 금지.
200 {"code":"SUCCESS","message":"플랫폼 목록을 조회했습니다.","data":[{"platform_id":1,"name":"크몽","actions":[{"purpose":"CREATE","availability":"supported"},{"purpose":"READ","availability":"unverified"},{"purpose":"UPDATE","availability":"unsupported"},{"purpose":"DELETE","availability":"unverified"},{"purpose":"REFRESH","availability":"unverified"}]}]}
예시는 가상 지원 상태 및 ID. data 배열, 빈 목록 []. platform_id integer 필수(현재 선택 물리 행 ID), name nonblank string 필수, actions array 필수. purpose enum CREATE/READ/UPDATE/DELETE/REFRESH (기존 V16 유지, REFRESH 의미/필요성은 결과 API 설계에서 검토); availability enum supported/unsupported/unverified 필수. 각 목적 정확히 한 번, 누락 금지. supported는 실제 지원 및 허용 근거가 확인된 경우만, unsupported는 명시 미지원/금지, unverified는 근거 부족. is_supported=false인 플랫폼은 실행 지원을 표시하지 않는다; 명시 미지원이면 unsupported, 미확인이면 unverified. DB 장애는 미확인으로 은폐하지 않고 오류 반환. is_supported, homepage_url, reference_version, reference 제외. 업무별 선행 조건/입력 제약은 업무 준비 API에서 제공(US15 분할 충족, 후속 검증). 지원은 개인 로그인/권한/승인/현재 실행 가능성 보장 아님.
현재 세대는 기존 V16 homepage_url 그룹별 최대 reference.version 정책 유지 후보; reference 없는 그룹의 대표 행 선택 규칙 및 동률/활성화 검증 필요. 과거 행 중복 노출 금지. 후속 요청에서 선택 ID가 오래되었으면 묵시적 치환 금지, 현재 지원/허용 재검증. 지원 판정 근거는 DB boolean 또는 locator 존재만으로 충분하지 않음. 확인된 업무 경로/허용/결과 근거 필요. 실제 데이터 도출 규칙 및 7개 플랫폼 검증 미완료.
## 오류
401 AUTH_REQUIRED, 403 ACCOUNT_RETIRED, 500 INTERNAL_ERROR, 503 UNAVAILABLE. 모든 오류 {"code":"UNAVAILABLE","message":"플랫폼 정보를 조회할 수 없습니다.","data":null} 형태(예시 503). 정상 빈 목록과 오류 구분.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant B as Backend
 participant D as DB
 U->>B: GET /platforms
 B->>B: Validate service authentication
 alt invalid or expired
 B-->>U: 401 AUTH_REQUIRED
 else valid
 B->>D: Check active account and read current platform generations
 alt retired account
 B-->>U: 403 ACCOUNT_RETIRED
 else dependency failure
 B-->>U: 503 UNAVAILABLE
 else unexpected error
 B-->>U: 500 INTERNAL_ERROR
 else read confirmed
 B->>B: Project platform identity and per-purpose support evidence
 B-->>U: 200 envelope with array including empty
 end
 end
```
## 검증 경계
목록/req/res/SEQ 작성. 3상태 구분으로 US15 미확인 요구 반영, 선행 조건은 후속 준비 API. DB 변경 없음. 실제 지원 판정 데이터/세대 선택/REFRESH 의미/오류 및 필요충분성 독립 검증 남음. 비밀키 및 중요 보안 설정 미확정.
