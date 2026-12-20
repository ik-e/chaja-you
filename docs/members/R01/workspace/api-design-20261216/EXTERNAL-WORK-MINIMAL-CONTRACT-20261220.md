# 외부 업무 최소 계약 — 사용자 검토 후보
기존 W01~W04 단일 대상 계약을 대체할 후보. 승인 전 기존 계약/OpenAPI/DB 변경 없음.
## 공통
Target={lesson_id:UUID,platform_id:positive safe integer}. targets는 비어 있지 않은 중복 없는 배열. 계정은 인증에서 결정. 소유 활성 레슨 확인. 요청 내 동일 operation. URL/record_id/reference.version/latest/materials는 내부 참조. 동일 쌍의 복수 applied는 전부 대상으로 하는 후보 정책이며 개별 선택 요구가 있으면 재검토. UPDATE/DELETE 대상 부재는 대상별 오류, 임의 신규 등록 금지. CREATE/UPDATE 최신본 필요, DELETE/READ 불필요. 최대 배치 크기와 기한은 실측 후 확정.
## W01 POST /preparations
Request {operation:CREATE|UPDATE|DELETE,targets:Target[]}. Response 200 {preparation_id?:integer,targets:[Target & {inputs?:object,required_inputs?:[{field_id:string,label:string,schema:object}],error?:{code:string,message:string},effects?:string[]}]}.
변환 및 필수 사항 검사만 수행, 외부 접근 없음. inputs는 플랫폼 입력 ID별 예상 값, 사용자 표시 명칭/제약은 필요한 경우 함께 제공할 구조 검증 후 확정. DELETE에는 inputs 없음. effects는 실제 예상 제출/공개/삭제 및 마지막 applied 삭제에 따른 내부 논리 삭제 등 승인에 필요한 효과 표시. 내부 효과는 구조화하여 기록. 대상별 실행 가능 여부와 필수/비필수 누락 정보를 반환. 가능한 대상이 하나 이상이면 preparation_id 반환, W03에서 가능한 대상의 부분집합을 명시 승인. 부족한 정보는 저장 레슨 수정 및 최신본 확정 후 재준비. 별도 supplement는 기본 계약에서 제외하되 레슨 스키마 표현 불가 항목은 매핑 검증 대상으로 기록. 승인 기준은 불변 기록, 변경/만료 시 재준비.
## W02 POST /external-targets/observe
Request {targets:Target[]}. Response 202 {work_id:integer}, Location /works/{work_id}. 명시 대상만 조회. 현재 등록/노출/심사/수강생 요청 등 사용자 관리 정보 반환. 자동 변경/과거 END 변경 금지. 추가 조회 필드 제거는 UI 요구 확인 후 확정.
## W03 POST /executions
Request {preparation_id:integer}. Response 202 {work_id:integer}. 동일 준비 수락 재요청은 기존 work_id 반환. 승인된 대상과 값만 실행. 수락 기록 확정 후 202. 대상별 실행 직전 기준 재검증, 변경 시 해당 대상 미도달. 외부 효과 불명 자동 재쓰기 금지. 원격 브라우저 격리, 직접 로그인, 종료 시 반환.
## W04 GET /works/{work_id}
Response 200 {status:accepted|running|interaction_required|ended,interaction?:{url:string,expires_at:date-time},results?:array}. interaction은 대기 시만, results는 종료 시만. 변경 결과 항목 Target & {url?:string,external_effect:confirmed|failed|not_reached|unknown,applied_update:confirmed|not_required|failed|unknown,error?:{code:string,message:string}}. 복수 외부 URL은 각각 결과 표시. 조회 결과 항목 Target & {url?:string,information?:object,error?:{code:string,message:string}}. information은 등록/노출/심사/수강생 요청 등 필드별 present/absent/not_applicable/unsupported/unknown 구분 유지; 정확 부재와 조회 불명 구분. 결과 전체 집계는 UI 소비 근거 없으면 제외. 원 END 불변, 내부 복구 별도 기록, recovery 필드 없음.
## 검증 및 보류
정적 사례: 신규 등록/수정/삭제/조회, 다중 대상, 중복 입력, 소유권, 연결 없음, 복수 연결, 최신본 없음, 필수 입력 누락, 부분 준비, 승인 기준 변경, 로그인 필요, 외부 성공+DB 실패, 외부 효과 불명, 마지막 applied 삭제, 응답 유실. 기존 공통 오류/인증/기록 규칙 유지. 배치 대표 TASK/하위 TASK 및 END 집계, 승인 범위, 동일 쌍 복수 연결 정책, 플랫폼 전용 입력 보완, 사용자 표시 필드, 조회 정보 정확 타입은 후속 확정 필요. 실제 실행 검증 없음.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant S as Service
 participant D as DB
 participant C as Conversion
 participant E as Executor
 participant B as Remote browser
 U->>S: W01 operation and targets
 S->>D: Read owned lessons and references
 S->>C: Convert and validate each target
 C-->>S: Inputs or requirements
 S->>D: Record preparation basis
 S-->>U: Preparation result
 U->>S: W03 preparation_id
 S->>D: Validate and persist acceptance
 S-->>U: 202 work_id
 loop Each approved target
 E->>D: Recheck basis
 E->>B: Execute and verify approved effect
 E->>D: Record effect and applied result
 end
 U->>S: W04 work_id
 S->>D: Read recorded results
 S-->>U: Results
```

## 사용자 방향 반영 — 우선 적용
W01 대상별 결과는 Target & {executable:boolean,inputs?:object,missing?:[{field_id:string,label:string,required:boolean}],error?:{code:string,message:string},effects?:string[]} 후보로 간소화. missing은 저장 레슨에서 누락된 정보이며 레슨에서 보완할 위치를 매핑할 수 있어야 한다. 필수 누락 또는 다른 차단 사유는 executable=false, 비필수 누락만으로 차단하지 않는다. W03 요청 후보 {preparation_id:integer,targets:Target[]}이며 준비된 실행 가능 대상의 비어 있지 않은 부분집합만 승인. 승인 대상과 준비 기준 불변 기록, 동일 준비 재수락 시 동일 선택은 기존 업무 ID, 다른 선택은 충돌 및 새 준비. 기존 연결 등록물은 applied 참조로 처리. 미연결 등록물은 별도 불러오기/연결 기능 지원 방향으로 범위 복원; 탐색, 사용자 선택, 기존/신규 레슨 연결 및 외부 내용 저장 계약은 별도 설계 후 API 수 확정. 임의 연결 및 외부 쓰기 금지. 기존 상충 후보 문구보다 본 절 우선. 실제 플랫폼 매핑 및 실행 검증 미완료.

## 웹페이지 알림 정책 — 사용자 승인 (2026-12-20)
알림은 사용자 요청에 따른 외부 조회 결과의 표현이며 독립 저장 엔티티가 아니다. operations의 확인된 관측 결과에서 심사 결과 및 수강생 연락(문의/신청 등 실제 확인된 정보)을 추출하여 웹페이지에 표시한다. 별도 notifications 테이블, 알림 생성/저장/삭제/읽음 처리 API, 영속 읽음 상태, 자동 외부 조회/모니터링은 제외한다. 기존 4개 테이블 유지. 현재 조회 결과는 W04에서 활용하고, 재접속 시에는 소유 계정의 기존 관측 기록을 참조한다. 재접속 조회는 기존 내부 조회 API 재사용 우선이며 충분하지 않으면 최소 기록 조회 계약을 별도 검토한다. W04의 업무 ID 필수 계약만으로 과거 기록 발견이 가능하다고 가정하지 않는다. 관측 시각과 실제 확인 상태를 표시하고 이전 확인 기록과 비교 가능한 경우에만 변경을 강조한다. 최초 관측을 신규 발생으로 단정하지 않으며 조회 실패/불명/미지원은 새로운 사건으로 표시하지 않는다. 원 END 불변. 수강생 이름/연락처/메시지 원문은 기본 저장 및 알림 표시 대상에서 제외한다. 실제 플랫폼별 관측 가능성, 기록 보존 및 재접속 조회 계약은 후속 검증. 기존 API 정본 및 DB 물리 구조 변경 없음.

## 불러오기 계약 간소화 — 사용자 방향
별도 등록물 탐색 API 제외. W02 요청 targets 항목 {platform_id,lesson_id?}: lesson_id 지정 시 소유 레슨의 연결 등록물 조회, 생략 시 해당 플랫폼의 로그인 사용자 등록물 목록 조회 및 연결 여부 확인. 중복/겹치는 범위는 내부 정규화, 임의 외부 URL 조회 금지. W04 결과에서 정확 확인된 연결은 lesson_id, 미연결은 null, 연결 불명은 오류로 구분. I01 POST /imports만 추가: {work_id,targets:[{platform_id,url,lesson_id:UUID|null}]}. 소유 W02 종료 기록의 정확 미연결 대상만 선택, null 신규 레슨, UUID 기존 활성 소유 레슨 연결. 202 {work_id}, W04 결과 재사용. 외부 상세 재확인 및 역변환, 외부 쓰기 없음, 기존 draft/latest 보존, 신규 최신본 자동 확정 금지, 중복 연결 방지, 대상별 저장 및 결과 기록. 신규 draft 생성 여부 및 applied record_id 의미 후속 검증. W02 조회 범위 확대는 앞선 연결 대상 전용 문구를 대체한다. 총 17개 API 후보, 별도 알림 API 미포함. 기존 정본/DB/OpenAPI 미변경. 실제 지원 및 실행 검증 미완료.
