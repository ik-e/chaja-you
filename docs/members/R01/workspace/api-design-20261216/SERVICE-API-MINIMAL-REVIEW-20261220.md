# 17개 API 최소 계약 검토 후보
근거: AUTH blob 8bcd3cc695ff6ee069403b5dedb1da9ffdf101cb, LESSON cd2f8521eca5c04d136a50e7c732e8a6c5ba02af, PLATFORM a0d2114f82dcf53767a3ee2958583bc48e62b20c, EXTERNAL-WORK-MINIMAL e0ad4abf1218f5b7e3d0a8b0da9767c6d2e8b1d8. 기존 정본 변경 전 후보.
## 최소 계약 목록
A01 POST /auth/google 기존 GIS form/cookie 및 303 유지.
A02 GET /account 계정 조회 명칭 유지, 현재 data:null.
A03 DELETE /account body 없음, data:null. 계정 탈퇴 명칭.
A04 DELETE /auth/session body 없음, data:null.
L01 POST /lessons {snapshot_type:draft|latest,content,materials} -> 201 {lesson_id}, Location. 전체 레슨 반환 제거 후보.
L02 GET /lessons -> [{lesson_id,title,snapshots:[draft|latest|applied],observations:[Observation]}]. 존재 여부 3 boolean 대신 배열 후보. 알림에 필요한 연결 대상의 최근 심사/연락 관측 요약만 반환.
L03 GET /lessons/{lesson_id} -> {lesson_id,snapshots:{draft,latest,applied},materials,observations:[Observation]}. 기존 저장본 계약 유지. 최근 관측 정보 상세 제공. 내부 record_id 제외.
L04 PUT /lessons/{lesson_id}/draft {content,materials} -> data:null.
L05 PUT /lessons/{lesson_id}/latest {content,materials} -> data:null.
L06 DELETE /lessons/{lesson_id} -> data:null.
L07 DELETE /lessons/{lesson_id}/draft -> data:null.
P01 GET /platforms -> [{platform_id,name,operations:{CREATE:availability,READ:availability,UPDATE:availability,DELETE:availability,IMPORT:availability}}]. availability supported|unsupported|unverified. IMPORT는 READ만으로 지원 확정 금지, 역변환/연결 검증 필요.
W01 POST /preparations {operation,targets:[{lesson_id,platform_id}]} -> {preparation_id?,targets:[{lesson_id,platform_id,executable,inputs?,missing?,error?,effects?}]}.
W02 POST /external-targets/observe {targets:[{platform_id,lesson_id?}]} -> 202 {work_id}. lesson_id 생략 시 플랫폼 소유 등록물 목록.
W03 POST /executions {preparation_id,targets:[{lesson_id,platform_id}]} -> 202 {work_id}.
W04 GET /works/{work_id} -> {status,interaction?,results?}. 종료 결과는 operation을 결과 종류 구분에 필요한 경우 반환; 조회/변경/불러오기 결과 정확 스키마 후속.
I01 POST /imports {work_id,targets:[{platform_id,url,lesson_id:UUID|null}]} -> 202 {work_id}. 기존 조회 근거에 한정. 신규 draft/applied 후보, 기존 저장본 보존.
## 관측 기록 재사용
Observation={platform_id,url,observed_at,review?,student_requests?}; 상세 L03에는 registration_status/exposure_status도 필요 시 포함. 각 정보는 확인된 값과 absent/not_applicable/unsupported/unknown 구분을 보존. 최신 시도 실패를 최신 성공으로 위장 금지: 마지막 확인 시각과 최근 실패를 구분해 표현할 상세 계약 필요. 정확 현재 applied 연결 및 소유 계정 범위로 operations 참조; 연결 해제/삭제 후 과거 알림 제외. 이전 확인 기록과 비교 가능한 경우에만 변경 표시; 최초 관측 신규 사건 단정 금지. 별도 알림 API/테이블 없음. L02 목록에서 알림 표시 가능한 후보이며 과거 전체 이력 및 미연결 등록물 알림은 범위 아님. 목록 부하 실측 필요.
## 남은 검증
L01/L04/L05 축소 응답은 서버 정규화/자료 병합 결과를 UI가 즉시 필요로 하는지 확인 후 확정. 공통 미연결 materials 전체 교체는 다른 저장본 영향 때문에 보류; 명시 범위 계약 필요. 공통 envelope 유지 후보, code/message 중복은 실제 소비 확인 후 판단. W04 배치 로그인 대상 식별, 조회 범위별 오류, 결과 종류, 불러오기 record_id, 배치 END, 실제 7개 플랫폼 매핑, DB V11 고정 플랫폼 ID 충돌 검증 필요. 기존 보안/승인/불명 처리 유지. 정적 검토만, 실행 테스트 없음.

## 2차 필드 필요충분성 검토 — 우선 적용 후보
판정 기준: 요청에서 대상/의도/사용자 입력을 식별, 응답에서 다음 사용자 행동 및 결과 판단 가능, 내부 파생/근거는 제외. 기존 인증/오류/승인 정책 유지.
| API | 필드 판정 및 근거 | 잔여 조건 |
|---|---|---|
| A01 | GIS credential/g_csrf_token 및 cookie 유지, client_id는 권한 근거 아님, 303/cookie 유지 | 실제 GIS 검증 |
| A02 | 요청 없음, data:null 유지, 계정 조회 책임 유지 | 향후 계정 정보 필요 시 추가 |
| A03 | 요청 없음, data:null, 쿠키 제거 | 폐기 관문 |
| A04 | 요청 없음, data:null, 쿠키 제거 | 화면 종료 |
| L01 | snapshot_type/content/materials 유지, lesson_id만 반환 | 서버 정규화 UI 확인 |
| L02 | lesson_id/title/snapshots/observations 유지 후보, snapshots 배열은 존재 여부만 | 목록 UI/부하 |
| L03 | lesson_id/draft/latest/applied/materials/observations 유지; snapshots 중첩 제거 후보, record_id 내부화 | UI |
| L04 | path ID/content/materials 유지, data:null 후보 | 저장 결과 정규화 |
| L05 | L04 동일, 최신본 확정 의도는 URL로 표현 | 저장 결과 정규화 |
| L06 | path ID만, data:null | 외부 게시물 잔존 고지 |
| L07 | path ID만, data:null | 마지막 저장본 보호 |
| P01 | platform_id/name/operations map 유지, IMPORT 독립 지원 판정 | 실제 근거 |
| W01 | operation/targets 유지, executable/inputs/missing/error/effects 유지, preparation_id는 가능 대상 존재 시만 | 플랫폼 입력 라벨 및 원본 누락 경로 |
| W02 | platform_id 필수, lesson_id 선택, work_id 반환 | 목록과 연결 조회 범위 오류 |
| W03 | preparation_id/targets 유지, work_id 반환 | 승인 부분집합 및 효과 재검증 |
| W04 | status/interaction/results 유지, operation 필수 후보로 결과 형태 구분, interaction에 platform_id 추가 | 동시 로그인은 한 번에 한 요청으로 직렬화 후보 |
| I01 | 조회 근거 work_id 및 platform_id/url/lesson_id(null 신규) 유지, work_id 반환 | 정확 외부 대상/중복 연결 |
## 관계 및 경계
W01 missing은 실제 적용 가능한 조건에서 누락된 필수/비필수만, 조건 미충족 필드는 제외. 값 존재하지만 부적합하면 error로 구분하고 사용자 보완 위치 제공. executable=false면 필수 누락 또는 차단 사유 존재; true면 필수 누락/차단 없음. inputs는 예상 적용값 및 사용자 이해 가능한 명칭 제공 필요. effects는 실제 저장/제출/공개/삭제 및 내부 삭제 영향을 승인 전에 표시. W03 승인 부분집합의 결합 효과(마지막 applied 제거 등)가 준비 표시와 달라지면 409 재준비, 승인되지 않은 효과 금지.
W02 범위별 결과는 요청 범위 {platform_id,lesson_id?}와 items 배열 또는 error로 표현. 정상 빈 목록과 실패 구분. items는 url,title,lesson_id(nullable), 관측 정보; 연결 불명은 오류 및 불러오기 불가. W04 operation=READ|CREATE|UPDATE|DELETE|IMPORT 후보, status=accepted|running|interaction_required|ended, interaction은 대기 시만 {platform_id,url,expires_at}, results는 종료 시만. 변경 결과 외부 효과와 DB 반영 결과는 기존 허용 조합 유지. IMPORT는 외부 쓰기 없음, 결과 {platform_id,url,lesson_id?,result:confirmed|failed|not_reached|unknown,error?}; 신규 ID는 확정 시만. 모든 요청 범위/승인 대상에 결과 또는 명시 오류 존재. 원 END 불변.
관측 필드는 {state:present|absent|not_applicable|unsupported|unknown,value?}; present만 value, 문의 0은 확인된 0. 최근 확인 시각은 해당 값의 관측 시각, 최근 시도 실패는 별도 오류/시각으로 표현 필요 시 제공. 정확 연결/계정 범위, 이전 확인과 비교 가능한 경우만 변경 강조. 알림 저장 없음.
자료 정책 후보: L04/L05는 해당 저장본 연결만 전체 교체, 다른 저장본 및 기존 미연결 자료 보존. 공통 미연결 자료 추가/삭제 UI 요구 확인 전 별도 API 추가 금지; L01 최초 자료 허용. 기존 전체 교체 정책과 충돌하므로 사용자/UI 검토 필요.
## 정적 사례 판정
대상 식별/인증/CRUD/부분 준비/선택 승인/불러오기/알림 재접속은 계약 후보로 표현 가능. 미확인: 플랫폼 실제 입력 매핑, 자료 편집 범위, UI 소비, DB record_id/플랫폼 ID, 배치 대표 END/하위 결과, 승인 효과 결합, 실제 로그인/동시성/장애 복구. 17개 API 정적 필드 검토 완료, 전체 필요충분성 확정 아님. 기존 정본/DB/OpenAPI 미변경. 실제 실행 테스트 없음.

## DB 정합성 독립 대조
근거 V11 schema.sql blob 644b6676b8fd8c0959771df5975d4643fd6c8c83, integrity-rules blob 551493a2db0a9363323303c61eaa6dcabb51d60c.
1. 기존 무결성은 레슨당 동일 플랫폼 최대 하나의 applied를 명시한다. 복수 applied 동일 플랫폼 처리 후보를 폐기 권장. W01/W02/W03 lesson_id+platform_id로 단일 연결 대상 식별. I01 기존 레슨에 같은 플랫폼 연결 존재 시 충돌, 자동 덮어쓰기 금지. 동일 외부 등록물의 다른 레슨 중복 연결도 계정 범위 관문에서 검사. SQL 자체는 행 내부 platform_id+url 중복만 제한하므로 trusted writer 필요.
2. 고정 API platform_id와 DB 세대 행 id는 의미 충돌. 기존 homepage_url 그룹 및 최대 reference.version 정책 유지 후보: 최초 보존된 비null reference 세대 행 ID를 고정 API ID로 사용, 신규 세대 ID는 내부 전용. 과거 applied 세대 ID를 그룹으로 해석하여 고정 API ID로 투영. 최초 reference 없는 플랫폼의 안정 ID 발급, 기존 데이터 정규화/이전 및 그룹 불변성은 별도 검증 필요. DB 변경 확정 아님.
3. applied.record_id는 확정 대상별 TASK의 END id 권장. CREATE/UPDATE/IMPORT 대상별 END와 applied/materials를 동일 트랜잭션으로 저장, END 결과에 정확 대상 및 확인된 content 근거 포함. 외부 효과 성공+DB 실패는 별도 실패 결과 기록, 기존 applied 보존. READ는 applied 변경 없음. END immutable. JSON nested FK 및 의미는 writer 검사.
4. 배치 기록: REQUEST(work_id), RESPONSE(첫 ref REQUEST), 대표 TASK(첫 ref REQUEST, 실행 claim 없음), 개별 TASK(첫 ref REQUEST, 승인 목표 index, 필요한 외부 쓰기 claim), 각 END(첫 ref 해당 TASK), 대표 END(첫 ref 대표 TASK, result 객체 안 results 배열). 모든 대상 종료 후 대표 END 생성. 부분 실패는 결과별 보존, 대표 outcome은 unknown 존재 UNKNOWN, 그 외 실패/미도달 존재 FAILED, 모두 성공 SUCCESS 후보. 비성공 errors 필수. 대표 TASK 유일성 및 승인 재수락은 SQL 보장 아님, writer 관문 필요.
5. materials: 선택 저장본 포인터만 교체하고 다른 저장본/기존 미연결 보존 후보. applied 삭제/배열 재배치 시 포인터 재계산 원자 처리. SQL은 포인터가 객체로 해석되어야 함. 마지막 applied 제거 SQL NULL, 다른 저장본 없으면 논리 폐기 동일 트랜잭션.
6. 계정 PK bigint JS-safe, Google sub UNIQUE, 레슨 UUID, operations ID bigint JS-safe는 API 타입과 일치. 알림은 계정/정확 연결 대상 관측 END 조회로 파생, 별도 테이블 불필요. 관측 검색 인덱스 및 성능 실측 필요.
판정: DB 구조상 4테이블 유지 가능 후보. 플랫폼 고정 ID 매핑, record_id 의미, writer 동시성, 자료 편집 범위, 내부 R03/R04/R05 최신 계약 원문 대조 및 실제 테스트 미완료. 이번은 DDL/무결성 규칙 정적 대조이며 DB/정본/OpenAPI 미변경.

## 내부 모듈 계약 대조
근거 R03 main TASK-072_R03-module-contract-summary-20261218.md blob 27bf4aa533cdf18e7d7187422e618da5c6cafee4; R04 main 2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.8.md; R05 과거 고정 commit 63c8e08b52f61561ab17660838803771657c7b6e TASK-074_execution-design-draft-20261216.md blob 9b83fbb5a3301afff68062c1e782abae72155130. main R05 workspace에는 README만 확인, 최신 R05 계약 확인 미완료.
- R03 내부 입력: 플랫폼 그룹/업무 범위, 실패 피드백(세대/locator/기대/관측/전송 상태/근거), 실행 context. 출력: 활성 Reference/열린 incident/변경 통지/대체 계획/저장 결과. 사용자 API에 노출하지 않음. 사용자 등록물 자동 모니터링만 제외. R03 Reference 정기 read-only 관측 설계는 유지하며 스케줄러 활성화 보류(매일 00:00 후보), 사용 시 실패 기반 즉시 관측도 유지. 내부 통지는 참고 신호, 실행 전 직접 최신성 확인. incident 조회 실패는 쓰기 보류.
- R04 내부 입력: latest/materials/대상 applied/세대 행/Reference/rules/incident/업무 지정값. 출력 items/준비 상태/미확정/pins/보완 신호. W01은 이를 사용자 표시용 inputs/missing/error/effects/executable로 투영. PREVIEW_ONLY/NOT_READY는 실행 불가. READY_FOR_APPROVAL도 전체 승인 효과 및 필수 조건 검사 후만 실행 가능. 199 규칙 중 USER 54, EXPLICIT_PLATFORM_INPUT 24: 필수 여부 및 DB 표현 가능성 별도 대조 필요. 업무 지정값을 묵시적으로 생성하지 않으며 저장 레슨으로 표현 불가한 필수값은 차단. 별도 supplement API 추가하지 않음.
- R05 과거 계약: 승인 PlanItem/pins/목표/대상/효과/소유권을 내부 준비 기록에서 전달, ABSENT는 기존 외부 값 보존, 불명/미전송 구분, 외부 효과와 DB 갱신 분리. W03/W04와 개념상 일치. V10 applied_refs는 V11 applied로 적응 필요. STALE는 동일 승인 의미 입증 시에만 유지, 실질 변경/불명은 재준비; 예외 경로는 미전송 근거와 운영 허용 필요. 최신 R05 원문 검증 전 확정 금지.
- I01 역변환은 R04 A2의 정방향 범위 밖이다. 외부 관측 -> Lesson_Content 역매핑/검증 내부 함수 책임을 별도 정의해야 함. 확인된 사실만 저장, 역변환 불가 필수 식별/내용은 오류, 외부 쓰기 없음. 사용자 API 추가 근거 없음.
- 내부 모듈 인터페이스와 사용자 HTTP API 분리, pins/근거/incident/locator는 내부 기록만. 현재 17개 유지 후보. 실제 모듈 호출, 최신 R05, 역변환 및 플랫폼 고유 필수 입력 매핑 검증 미완료. 정본/DB/OpenAPI 미변경.

### 모니터링 범위 정정
R03 통합 설계 v0.8 blob b36fe49b58a0ca6237f428c822b409b3c16e5648 직접 확인: 7개 플랫폼 CRUD 화면 규격 read-only 관측, 정기 run 매일 00:00 후보(활성화 보류, 시간대 R01 통합), 즉시 관측 및 운영자 재개. 사용자 등록물 심사/문의 자동 모니터링 제외와 별개다. 이전 자동 모니터링 일괄 제외 판정 철회. 사용자 API 추가 없음. 실제 인증 필요 범위와 스케줄러 활성화는 미확정.
