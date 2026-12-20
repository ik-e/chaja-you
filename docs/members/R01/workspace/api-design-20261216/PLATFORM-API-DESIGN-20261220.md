# 플랫폼 API 상세 설계 — 2026-12-20
TASK-071. 사용자 승인 방향: 플랫폼 식별 및 업무별 지원 정보만 제공. 기존 OpenAPI V16 PlatformList/ReferenceView 및 US15 @cb4760becfba52909744de4bce2a217c1c80dbe7 대조. DB V11 유지. 내부 모듈 및 전체 OpenAPI 통합은 전체 API 설계 후.
## 목록
P01 GET /platforms (기존 Q09 두 조회 통합). P02 GET /platforms/{platform_id}/reference 사용자용 목록에서 제외. Reference 원본 및 버전은 내부 조회. 별도 관리자 API 없음.
## P01 상세
Description: 플랫폼 선택 및 업무별 지원 여부 확인. Authorization: 서비스 session cookie, 활성 계정. Query/path/body 없음. Content-Type 응답 application/json. X-Request-ID 응답 헤더. 개인 응답 캐시 금지.
200 {"code":"SUCCESS","message":"플랫폼 목록을 조회했습니다.","data":[{"platform_id":1,"name":"크몽","actions":[{"purpose":"CREATE","availability":"supported"},{"purpose":"READ","availability":"unverified"},{"purpose":"UPDATE","availability":"unsupported"},{"purpose":"DELETE","availability":"unverified"},{"purpose":"REFRESH","availability":"unverified"}]}]}
예시는 가상 지원 상태 및 ID. data 배열, 빈 목록 []. platform_id integer 필수(현재 선택 물리 행 ID), name nonblank string 필수, actions array 필수. purpose enum CREATE/READ/UPDATE/DELETE/REFRESH (기존 V16 유지, REFRESH는 기존 결과 재확인, READ는 외부 대상 정보 조회로 잠정 구분; 독립 사용자 선택 필요성은 결과 API 설계에서 검토); availability enum supported/unsupported/unverified 필수. 각 목적 정확히 한 번, 누락 금지. supported는 실제 지원 및 허용 근거가 확인된 경우만, unsupported는 명시 미지원/금지, unverified는 근거 부족. is_supported=false는 실행 차단이며 그 자체로 명시 미지원 근거는 아니다. 명시 미지원/금지 근거가 있으면 unsupported, 없으면 unverified. is_supported=true라도 아래 검증 근거 없이는 supported 금지. DB 장애는 미확인으로 은폐하지 않고 오류 반환. is_supported, homepage_url, reference_version, reference 제외. 업무별 선행 조건/입력 제약은 업무 준비 API에서 제공(US15 분할 충족, 후속 검증). 지원은 개인 로그인/권한/승인/현재 실행 가능성 보장 아님.
현재 세대는 정확한 homepage_url 그룹별 최대 non-null reference.version 행을 선택한다. SQL unique index로 non-null 동률 불가. 모두 null이면 최대 id 행을 대표로 선택하되 supported 금지. null 행은 non-null 세대를 가리지 않는다. 이는 대표 선택 후보 정책이며 URL 별칭 통합은 범위 밖. 과거 행 중복 노출 금지. 후속 요청에서 선택 ID가 오래되었으면 묵시적 치환 금지, 현재 지원/허용 재검증. 지원 판정 근거는 DB boolean 또는 locator 존재만으로 충분하지 않음. 확인된 업무 경로/허용/결과 근거 필요. 내부 명시 매핑은 정확한 platform_id 및 reference.version과 purpose에 연결한다. 근거에는 검증 기록 참조, 전체 업무 경로, 허용 여부, 결과 확인을 포함한다. 명시 금지/미지원 또는 운영 차단 결정은 unsupported; 근거 누락/충돌/세대 불일치 또는 is_supported=false 기본값만 존재하면 unverified; 활성 행 is_supported=true 및 모든 긍정 근거 충족 시 supported. 명시 금지는 긍정 근거보다 우선. null reference는 supported 금지. 매핑은 내부 배포 설정 후보이며 신규 DB 구조 없음. 실제 7개 플랫폼 매핑 미완료.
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

## 1차 검증 보완
지원 판정은 순서대로 명시 금지/미지원 → unsupported; 긍정 근거 충족 및 플랫폼 활성 → supported; 나머지 → unverified. 운영 차단은 명시 결정인 경우만 unsupported. DB/설정 조회 실패는 503 또는 500, 정상적으로 근거가 없는 경우와 구별. 목록은 현재 지원 안내일 뿐 실행 허가가 아니다. 후속 업무에서 정확한 세대 및 현재 허용 재검증. 실제 지원 매핑 및 선행 조건은 후속 설계에서 확인.
