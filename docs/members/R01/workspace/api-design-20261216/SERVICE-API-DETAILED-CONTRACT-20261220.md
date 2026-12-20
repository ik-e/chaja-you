# 사용자 API 상세 계약 통합 검토본
기준: SERVICE-API-MINIMAL-REVIEW-20261220.md blob c7fa5f9ed11f94b8f785c425d1420785bab7195c 및 기존 인증/레슨/외부 업무 계약. 사용자 API만 정의. 기존 정본과 OpenAPI 변경 전 검토본. 시퀀스 및 내부 모듈 연결은 기존 통합 산출물 기준으로 후속 수행.
## 공통
HTTPS. A01 제외 세션 쿠키 인증, 변경 요청은 CSRF 헤더 및 신뢰 Origin 검증(기존 A04 예외 유지). JSON 요청 Content-Type application/json, GET/DELETE body 없음. 성공 JSON {code:string,message:string,data:지정 타입}; 오류 {code:string,message:string,data:null}. A01 예외. UUID는 레슨 식별자, ID는 양의 JS-safe 정수, URL은 검증된 HTTPS/HTTP 대상 URL, 시간 RFC3339. ?는 선택, |null은 명시 null 허용, 그 외 필수. 배열은 요청 대상일 경우 비어 있지 않고 중복 금지. 미정의 요청 필드 거부. 소유권/활성 상태 검증. 400 형식,401 인증,403 권한/CSRF,404 소유 대상 없음,409 충돌/기준 변경,422 의미/제약,500 내부,503 사용 불가 또는 MUTATION_UNKNOWN. 예: HTTP 409 {"code":"CONFLICT","message":"현재 기준으로 다시 준비해 주세요.","data":null}. 응답 유실은 성공 단정 금지, 외부 쓰기 자동 재시도 금지.
## 공통 데이터
Content = 기존 DB V11 Lesson_Content 스키마(추가 필드 금지), 최신본은 비어 있지 않은 의미 값 최소 하나. Material={url:string,targets:string[]} 기존 JSON Pointer 제약, URL 중복 금지. Applied={platform_id:ID,url:string,content:Content}; record_id 내부 전용. Target={lesson_id:UUID,platform_id:ID}. Error={code:string,message:string}. Availability=supported|unsupported|unverified.
ObservationField<T>={state:present|absent|not_applicable|unsupported|unknown,value?:T,observed_at?:timestamp}; present만 value 필수, 실제 확인 시각은 확인된 값에 필수. Review value는 플랫폼에서 확인된 상태 문자열; student_requests value는 확인된 비음수 정수(개인정보 없음). Observation={platform_id:ID,url:string,registration_status:ObservationField<string>,exposure_status:ObservationField<string>,review:ObservationField<string>,student_requests:ObservationField<integer>,error?:Error}; 최근 시도 실패는 error로 표시, 이전 확인 값의 시각 유지. 알림은 기존 기록에서 파생, 별도 저장 없음.
## 계정
A01 POST /auth/google — 로그인. form-urlencoded credential:string, g_csrf_token:string 필수, 대응 cookie 필수, client_id? 참고값. 303 Location / 및 기존 24시간 세션/CSRF 쿠키. 실패 303 /login?error=허용코드, 기존 인증 계약 유지. 예 credential=<Google proof>&g_csrf_token=<token>.
A02 GET /account — 계정 조회. 요청 없음. 200 data:null(현재 반환할 계정 정보 없음). 401/403/500/503.
A03 DELETE /account — 탈퇴. 요청 없음. 200 data:null, 쿠키 만료. 401/403/409/500/503. 외부 등록물 삭제하지 않음.
A04 DELETE /auth/session — 로그아웃. 요청 없음. 200 data:null, 쿠키 만료. 403/500/503. 기존 만료/무효 세션 정리 예외 유지.
## 레슨
L01 POST /lessons — 생성. {snapshot_type:draft|latest,content:Content,materials:Material[]} -> 201 data:{lesson_id:UUID}, Location /lessons/{id}. 예 {"snapshot_type":"draft","content":{},"materials":[]}. 422/409 및 공통 오류.
L02 GET /lessons — 목록. 요청 없음. 200 data:[{lesson_id:UUID,title:string|null,snapshots:(draft|latest|applied)[],observations:Observation[]}]. 빈 목록 []. title은 기존 latest/draft/applied 우선 규칙. 관측은 현재 연결 범위만, 외부 재접속 없음.
L03 GET /lessons/{lesson_id} — 상세. path UUID 필수. 200 data:{lesson_id:UUID,draft:Content|null,latest:Content|null,applied:Applied[]|null,materials:Material[],observations:Observation[]}. applied 비어 있으면 null. 404 및 공통 오류.
L04 PUT /lessons/{lesson_id}/draft — 초안 저장. path UUID, {content:Content,materials:Material[]} -> 200 data:null. 예 {"content":{},"materials":[]}. 404/409/422 및 공통 오류.
L05 PUT /lessons/{lesson_id}/latest — 최신본 확정. L04와 동일 구조, 비어 있지 않은 최신본 필수. 200 data:null. 404/409/422 및 공통 오류.
L04/L05 자료 범위 후보: 해당 저장본 포인터만 교체, 다른 저장본 및 기존 미연결 자료 보존. 요청에 다른 저장본 포인터 금지. 신규 미연결 자료 추가 허용, 기존 미연결 삭제 UI 필요성 미확정. 서버 정규화 결과가 필요한 UI는 L03 재조회; 저장 응답 축소 후보.
L06 DELETE /lessons/{lesson_id} — 레슨 삭제. path UUID. 200 data:null. 논리 삭제, 외부 등록물 유지. 404/409 및 공통 오류.
L07 DELETE /lessons/{lesson_id}/draft — 초안 삭제. path UUID. 200 data:null, 이미 없음도 성공. 초안만 존재하면 409(L06 안내). 404 및 공통 오류.
## 플랫폼
P01 GET /platforms — 플랫폼 및 지원 업무 조회. 요청 없음. 200 data:[{platform_id:ID,name:string,operations:{CREATE:Availability,READ:Availability,UPDATE:Availability,DELETE:Availability,IMPORT:Availability}}]. 모든 업무 키 필수. 지원 근거 불충분 unverified. IMPORT 독립 판정. 플랫폼 ID 고정 의미 유지.
## 외부 업무
W01 POST /preparations — 변환/필수 검사 및 승인 준비. {operation:CREATE|UPDATE|DELETE,targets:Target[]} -> 200 data:{preparation_id?:ID,targets:PreparationTarget[]}. PreparationTarget=Target & {executable:boolean,inputs:Input[],missing:Missing[],errors:Error[],effects:string[]}. Input={field_id:string,label:string,value:JSON}; Missing={field_id:string,label:string,required:boolean,lesson_path?:string}. lesson_path는 실제 편집 가능한 경로만. 배열 빈 값 허용. 필수 누락 또는 차단 오류가 있으면 executable=false; true는 승인 가능한 효과 명시 필수. preparation_id는 가능 대상 하나 이상일 때 필수, 아니면 생략. DELETE inputs=[]; 최신본은 CREATE/UPDATE에 필요. 대상별 오류와 전체 요청 오류 분리. 예 {"operation":"CREATE","targets":[{"lesson_id":"550e8400-e29b-41d4-a716-446655440000","platform_id":1}]}. 409/422 및 공통 오류.
W02 POST /external-targets/observe — 외부 조회. {targets:[{platform_id:ID,lesson_id?:UUID}]} -> 202 data:{work_id:ID}, Location /works/{work_id}. lesson_id 생략은 로그인 사용자 플랫폼 등록물 목록, 지정은 연결 등록물 조회. 임의 URL 요청 금지. 예 {"targets":[{"platform_id":1}]}. 409/422 및 공통 오류.
W03 POST /executions — 명시 승인 실행. {preparation_id:ID,targets:Target[]} -> 202 data:{work_id:ID}, Location. 승인 가능 부분집합만, 동일 준비/동일 선택 재전달 기존 업무 반환, 다른 선택 충돌. 승인 효과 달라지면 재준비. 예 {"preparation_id":101,"targets":[{"lesson_id":"550e8400-e29b-41d4-a716-446655440000","platform_id":1}]}. 404/409/422 및 공통 오류.
W04 GET /works/{work_id} — 업무 결과. path ID. 200 data:{operation:CREATE|READ|UPDATE|DELETE|IMPORT,status:accepted|running|interaction_required|ended,interaction?:{platform_id:ID,url:string,expires_at:timestamp},results?:Result[]}. interaction은 대기 상태만 필수, results는 ended만 필수. 로그인 요청은 한 번에 하나 표시 후보. 결과 종류는 operation으로 결정.
READ Result={platform_id:ID,lesson_id?:UUID,items:ReadItem[],error?:Error}. ReadItem={url:string,title:string|null,lesson_id:UUID|null,observation:Observation,error?:Error}; 연결 여부 불명인 항목은 lesson_id 생략 및 error 필수(정상 항목은 필수); 불러오기 금지. 빈 목록 정상과 실패는 error로 구분. 부분 관측은 확인 항목과 오류 동시 반환. 정확 대상 부재는 명시 오류 코드 TARGET_NOT_FOUND, 불명은 OBSERVATION_UNKNOWN.
CREATE/UPDATE/DELETE Result=Target & {url?:string,external_effect:confirmed|failed|not_reached|unknown,applied_update:confirmed|not_required|failed|unknown,error?:Error}. confirmed 효과에만 applied_update confirmed/failed/unknown/not_required 허용; 나머지는 not_required만. 실패/불명/미도달 또는 내부 반영 실패/불명 시 error 필수. URL 확인되면 반환. 접수/공개 등 승인된 효과의 의미는 준비 effects 및 결과 설명으로 명확히 해야 하므로 확인된 효과를 effects:string[]로 반환하는 후보 추가(확정된 효과만).
IMPORT Result={platform_id:ID,url:string,lesson_id:UUID|null,result:confirmed|failed|not_reached|unknown,error?:Error}; 성공 시 lesson_id 필수 UUID, 실패 시 기존 요청 ID 또는 null, 비성공 error 필수. 모든 선택 대상 결과 제공.
W04 예 {"operation":"IMPORT","status":"ended","results":[{"platform_id":1,"url":"https://example.invalid/lesson/123","lesson_id":"550e8400-e29b-41d4-a716-446655440000","result":"confirmed"}]}. 404/500/503. 조회 자체는 외부 동작 없음.
I01 POST /imports — 불러오기. {work_id:ID,targets:[{platform_id:ID,url:string,lesson_id:UUID|null}]} -> 202 data:{work_id:ID}, Location. 소유 W02 종료 기록의 확인된 미연결 등록물만 선택, null 신규 레슨, UUID 기존 레슨 연결. 동일 플랫폼 기존 연결/다른 레슨 중복 연결 충돌, 외부 쓰기 없음. 기존 draft/latest 보존, 신규 latest 자동 확정 금지. 신규 draft 생성 여부는 사용자 검토 항목. 예 {"work_id":301,"targets":[{"platform_id":1,"url":"https://example.invalid/lesson/123","lesson_id":null}]}. 404/409/422 및 공통 오류.
## 검토 상태
17개 method/path 및 요청/응답 타입 정의. 기존 정책 유지. 사용자 검토 필요: 저장 응답 축소, 미연결 자료 편집 범위, 신규 불러오기 draft 생성, W04 확인 효과 표현, 공통 envelope 유지. READ 연결 불명 필드 조건은 상기 예외 우선. 실제 JSON Schema 및 예시 자동검증 미실행. 기존 통합 설계 참조 및 sequence는 상세 계약 검토 후. DB/팀원 설계/OpenAPI 변경 없음.

## 상세 계약 필요충분성 판정 및 우선 적용 정정
이 절은 앞선 후보와 충돌할 때 우선한다. 정적 반례 검토이며 구현 테스트 아님.
- A01~A04: 기존 인증 계약 유지. A02 data:null은 현재 계정 조회 소비 범위에 한함. A03/A04 요청 body 불필요.
- L01: snapshot_type은 생성 저장본 선택, content/materials는 사용자 입력, lesson_id는 후속 식별에 필요. L04/L05 성공 data:null 유지; 정규화된 상태 필요 시 L03 사용. L06/L07 path만 유지.
- L02: lesson_id/title/snapshots 유지. observations는 목록에서 알림 표시 목적에 한해 review/student_requests만 제공; L03은 전체 Observation. 현재 연결 대상만, 조회 기록 없는 대상은 observations에 넣지 않음. 최초 관측과 변화 구분을 위해 각 review/student_requests에 changed:boolean? 추가 후보: 비교 가능한 이전 확인이 있을 때만 제공. 이전 확인과 비교 불가 시 생략. 알림 저장/읽음 상태 없음.
- L03: draft/latest/applied/materials 유지. Applied record_id 내부. 관측의 platform_id/url은 연결 식별에 필요. L02/L03 관측 field observed_at은 값 확인 시각, 최근 실패 표시가 필요한 경우 error와 attempted_at 함께 반환. 이전 값과 최신 실패 혼동 금지.
- P01: platform_id/name/operations 유지. 지원 불명과 미지원 구분 필요.
- W01: operation/targets 유지. executable은 사용자 선택 가능 여부, inputs는 승인값, missing은 필수/비필수, errors는 차단 사유, effects는 승인 영향. inputs/missing/errors/effects 배열은 항상 제공(빈 배열 허용). Missing.lesson_path는 편집 가능한 경로가 있을 때만. 준비 ID는 실행 가능 대상 존재 시만. 입력 부적합 오류는 해당 field_id 및 lesson_path 선택 필드로 보완; 일반 오류에는 불필요.
- W02: platform_id 필수, lesson_id 선택(생략과 null 구분, null 금지). 요청 범위 겹침 허용하되 결과는 각 요청 범위와 대응. work_id는 비동기 결과 확인에 필요.
- W03: preparation_id와 targets 모두 필요(승인 근거와 부분집합). 빈 선택 거부. 동일 준비 재전달 정책 유지.
- W04: operation은 결과 union 판별, status는 진행/종료 판단, interaction은 사용자 개입, results는 종료 결과. READ ReadItem.lesson_id는 UUID|null 또는 생략(연결 불명 및 error 필수)으로 명시 정정. ReadItem.observation은 platform_id/url 중복 제거한 관측 필드 객체, 목록에서 상세 미조회 정보는 unknown으로 표현. READ 범위 error와 items 동시 허용. 쓰기 결과 effects:string[] 필수, 확인된 효과만 포함; 외부 효과 불명/실패라도 일부 확인된 효과는 표현 가능하며 전체 승인 목표 성공으로 간주하지 않음. IMPORT 결과 lesson_id는 성공 시 UUID, 실패 시 요청 목적지 UUID|null. 오류 필수 조건 유지.
- I01: work_id는 조회 근거, platform_id/url은 선택 등록물, lesson_id는 목적지 지정에 필요. 요청 targets의 중복 기준은 platform_id/url, 목적지가 달라도 동일 외부 등록물 중복 선택 거부. 동일 기존 레슨/플랫폼에 복수 등록물 선택 거부 후보(기존 무결성). 신규는 applied만 저장 권장(외부에서 확인한 사실을 초안/최신본으로 자동 확정하지 않음), 기존 draft/latest 보존.
- 공통 envelope: HTTP 상태만으로 구체적 오류를 식별 못하므로 code/message 유지. 성공 code/message는 중복 가능하나 기존 공통 계약 변경 근거 부족하여 유지. 자료는 선택 저장본 포인터 교체 및 타 저장본/기존 미연결 보존 후보 유지. 미연결 자료 삭제 요구는 미확인.
## 반례 검토
17개 API 전수 정적 필드 판정. 정상 빈 목록/조회 실패, 연결 불명/미연결, 필수 누락/선택 누락, 부분 승인, 로그인 대기/종료, 외부 성공/내부 실패, 일부 효과/전체 목표 불명, 신규/기존 불러오기, 중복 선택, 최초 관측/변화, 과거 확인/최근 실패를 구분할 수 있도록 위 정정 적용. 상세 계약 검토 완료 후보이며 사용자 판단 필요: 신규 applied-only, 자료 편집 범위, 성공 envelope 유지, 알림 변화 표시. 자동 스키마 검증 및 실제 실행 미수행. 다음은 사용자 검토 후 기존 통합 설계 기준 sequence 작성. DB/OpenAPI/개별 팀원 설계 미변경.

## 상세 계약 기준선 — 후속 시퀀스 작성용
사용자 진행 지시에 따른 권장 기본안. 신규 IMPORT는 applied-only, draft/latest SQL NULL; 기존 연결 시 draft/latest 보존. 외부 확인 정보만 저장. L04/L05는 해당 저장본 자료 연결만 교체, 타 저장본 및 기존 미연결 자료 보존; 신규 미연결 추가 허용, 독립 미연결 삭제는 현 범위 미확정. 공통 code/message/data 유지. L02/L03 알림은 관측 기록에서 파생하며 비교 가능한 이전 확인값 존재 시 changed 제공, 최초 관측은 변화 단정 금지. 별도 알림 저장/읽음 관리 없음. 17개 사용자 API 상세 계약의 정적 검토 기준선으로 사용하되 사용자 명시 확정 및 자동 스키마 검증은 아직 없음. 이후 시퀀스는 기존 통합 설계 산출물을 우선 참조하며 개별 팀원 설계 재검토 금지(통합 산출물 누락 시만 예외). DB/OpenAPI 변경 없음.
