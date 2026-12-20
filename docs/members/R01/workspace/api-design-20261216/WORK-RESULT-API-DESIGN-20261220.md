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

## 공통 계약
EXTERNAL-WORK-COMMON-CONTRACT-20261220.md 적용. W02/W03 모두 202, 상태 투영 및 결과 조합은 공통 규범 3~5항. GET은 읽기 전용. 실제 연결 보안/원자성/시간 제한/동시성 검증 후속.

## 최종 복구 규칙
대표 END 확정 전 가능한 내부 복구 수행. 확정 후 복구는 별도 operations 기록으로 관리하고 원 결과 불변. recovery 응답 필드 없음. 현재 레슨 상태는 L02/L03으로 확인. 외부 재쓰기 금지.
