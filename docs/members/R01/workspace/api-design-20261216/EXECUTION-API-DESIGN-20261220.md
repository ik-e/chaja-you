# W03 외부 업무 실행 API 초안
W05 제거, W01 준비 결과 승인 및 W04 결과 조회 연계. 서버 원격 브라우저/Playwright, 로컬 실행기 없음.
## Request
POST /executions
HTTPS JSON, 서비스 세션 쿠키, CSRF/Origin. path/query 없음.
{preparation_ref:integer}
필수 JS-safe positive RESPONSE id. 요청 자체가 표시된 정확한 준비 결과에 대한 명시 승인. ready/소유/활성 계정/유효기간/정확 기준/플랫폼 세대 확인. 변경 시 409 새 준비 및 승인. 별도 approval boolean, 사용자 입력 재전송, 외부 인증값 금지. 단일 목표. 일괄은 독립 승인 요청 후보.
## Response
202 {code:"ACCEPTED",message:string,data:{work_ref:integer}}; Location /works/{work_ref}, X-Request-ID, no-store. work_ref는 durable REQUEST id 후보. 수락 기록과 승인 기준 결합이 확정된 뒤만 202. 수락은 외부 성공 아님. 동일 preparation_ref의 동일 승인 재전송은 기존 work_ref 반환(새 효과 금지); 새 업무는 새 준비 및 승인. 이는 범용 멱등키 추가가 아님. DB 제약/원자성 후속 검증. 응답 유실 시 동일 참조의 명시 재요청 또는 기록 조회 경로 필요, 자동 외부 쓰기 재시도 금지.
400/401/403/404/409/422/500/503 공통 오류 data:null. 기록 확정 불명은 503 MUTATION_UNKNOWN, 성공 단정 금지.
## 내부 책임
승인 기준 고정→실행 전 계정/대상/권한/지원 재검증→격리 원격 브라우저→필요 시 사용자 직접 로그인→승인 범위 내 실행→실제 결과 검증→작업기록 및 확인된 applied 반영→자원 반환. 외부 인증값 추출/복사/별도 저장 금지. 인증 개입 및 재개는 공통 계약 2항 적용. 구조 변경 시 승인 효과 유지가 입증된 후보만, 실질 변경은 중단 및 새 승인. 결과 불명은 UNKNOWN, 자동 재쓰기 금지. 등록/수정/삭제 각각 실제 결과 근거 필요, 삭제는 정확 연결만 제거, 실패/불명은 기존 applied 보존. 외부 효과 확인과 DB 반영 실패 구분, 복구 근거 기록. 계정 탈퇴와 실행 시작 공통 관문, 자원 정리 실패 운영자 알림.
## Sequence
```mermaid
sequenceDiagram
 actor U as User
 participant S as Service
 participant D as DB
 participant B as Remote browser
 participant P as Platform
 U->>S: POST executions (preparation_ref)
 S->>D: Validate and atomically accept approval
 alt rejected or acceptance unknown
 S-->>U: HTTP error
 else accepted
 S-->>U: 202 work_ref
 S->>D: Revalidate execution basis
 S->>B: Acquire isolated browser
 B->>P: Verify target and access
 opt authentication needed
 S->>D: Record intervention
 Note over U,B: Direct login via separate connection
 B->>P: Reverify account and access
 end
 alt blocked or expired
 S->>D: Record not_reached END
 else permitted
 B->>P: Execute approved effect
 B->>P: Observe actual result
 B-->>S: Evidence or uncertainty
 S->>D: Record result and confirmed applied change
 end
 S->>B: Release when terminal
 end
```
## 후속
W04 상태/인증 상호작용, 승인 참조 중복 수락 원자성, 기록 유실/조회, DB 반영 복구, 실제 지원 및 효과 검증. 정적 초안, DB/OpenAPI/내부 모듈 미변경.

공통 규범 EXTERNAL-WORK-COMMON-CONTRACT-20261220.md 적용. 수락 원자성/결과 조합/복구/직렬화는 해당 규범 기준.
