# W04 업무 진행 및 결과 조회
GET /works/{work_ref}
HTTPS, 서비스 세션 쿠키, path work_ref JS-safe positive integer 필수, query/body 없음. 활성 계정 및 소유 REQUEST 확인. 타인/없는 참조 404. 외부 호출/브라우저 생성/재실행/결과 변경 없음.
200 {code,message,data:{work_ref,kind:execution|observation,status:accepted|running|interaction_required|ended,interaction?:{url,expires_at},result?:object}}
status는 기록 기반 공개 투영이며 DB 신규 컬럼 아님. accepted 수락 기록, running 실행 근거, interaction_required 유효한 사용자 직접 로그인 연결 대기, ended 종료 기록. interaction은 해당 상태만 필수, owner-bound short-lived 연결 URL, no-store, 비밀 로그 금지. 연결 URL은 통신 계층에서 생성/검증. GET 자체는 재개 명령 아님.
ended result 필수: execution {outcome:SUCCESS|FAILED|UNKNOWN,external_effect:confirmed|failed|not_reached|unknown,applied_update:confirmed|not_required|failed|unknown,issues:[{code,message}],target?:{lesson_id,platform_id,url}}. SUCCESS는 승인 효과와 필요한 DB 반영 모두 확인, 외부 성공/DB 실패 분리. UNKNOWN은 불명 효과 또는 필수 반영 불명, FAILED는 확정 실패 또는 미도달/확정 DB 실패. 기존 applied 보존 또는 확인된 변경만 반영. observation result는 W02 grouped lessons/targets 결과 구조, 업무 종료와 관측 성공 별개. 진행 중 result 금지. 상태 기록 불일치/DB 장애는 500/503, 임의 running 추정 금지. 400/401/403/404/500/503 data:null. X-Request-ID, no-store.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant S as Service
 participant D as DB
 U->>S: GET works/work_ref
 S->>D: Validate owner and read consistent records
 alt unavailable or invalid
 S-->>U: HTTP error
 else valid
 S->>S: Project recorded state and result
 S-->>U: 200 status/result or interaction
 end
```
## 공통 계약 후보
W02 다수 외부 조회는 W03와 같은 202 work_ref 및 W04 결과 조회로 통일 권장. W02 승인 불필요, 읽기만. W03 준비 승인 필수. 인증 필요 시 동일 격리 브라우저에서 사용자 직접 로그인, 서버가 정확 계정/권한 재관측 후 기존 승인 범위 내 계속; 사용자 로그인 자체는 새 승인 아님. 연결 만료/로그아웃/탈퇴/실패 시 안전 종료 및 자원 반환. 외부 효과 불명 자동 재쓰기 금지. W05 없음. 원격 화면 연결 및 로그인 완료 감지는 별도 통신 계약, GET polling으로 재개 금지. 실제 연결 보안/원자성/기록 투영/시간 제한/동시성 검증 후 확정. W02 기존 200 계약과 비동기 후보 충돌은 후속 보완 필요. DB/OpenAPI/내부 모듈 미변경.
