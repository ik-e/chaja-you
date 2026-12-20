# 외부 업무 최소 계약 — 사용자 검토 후보
기존 W01~W04 단일 대상 계약을 대체할 후보. 승인 전 기존 계약/OpenAPI/DB 변경 없음.
## 공통
Target={lesson_id:UUID,platform_id:positive safe integer}. targets는 비어 있지 않은 중복 없는 배열. 계정은 인증에서 결정. 소유 활성 레슨 확인. 요청 내 동일 operation. URL/record_id/reference.version/latest/materials는 내부 참조. 동일 쌍의 복수 applied는 전부 대상으로 하는 후보 정책이며 개별 선택 요구가 있으면 재검토. UPDATE/DELETE 대상 부재는 대상별 오류, 임의 신규 등록 금지. CREATE/UPDATE 최신본 필요, DELETE/READ 불필요. 최대 배치 크기와 기한은 실측 후 확정.
## W01 POST /preparations
Request {operation:CREATE|UPDATE|DELETE,targets:Target[]}. Response 200 {preparation_id?:integer,targets:[Target & {inputs?:object,required_inputs?:[{field_id:string,label:string,schema:object}],error?:{code:string,message:string},effects?:string[]}]}.
변환 및 필수 사항 검사만 수행, 외부 접근 없음. inputs는 플랫폼 입력 ID별 예상 값, 사용자 표시 명칭/제약은 필요한 경우 함께 제공할 구조 검증 후 확정. DELETE에는 inputs 없음. effects는 실제 예상 제출/공개/삭제 및 마지막 applied 삭제에 따른 내부 논리 삭제 등 승인에 필요한 효과 표시. 내부 효과는 구조화하여 기록. 모든 대상 준비 완료 시에만 preparation_id 반환(일괄 승인 후보); 일부 실패 시 준비 가능한 대상만 명시 새 요청 가능. 입력 부족은 레슨 최신본 보완 후 재준비를 기본 후보로 하되 플랫폼 전용 입력이 원본에 표현 불가능한 경우 별도 보완 계약 필요. 기존 supplement 삭제 확정 아님. 승인 기준은 불변 기록, 변경/만료 시 재준비.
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
