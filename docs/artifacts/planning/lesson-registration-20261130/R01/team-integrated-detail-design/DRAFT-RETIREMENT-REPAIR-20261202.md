# DR / RC 집중 보완 — R01
2026-12-02 / v0.3 / 부모 4437cc7 / Cody 3bedade 지적 및 R03 d36ef02 검토.
기존 승인 정책 LC-01~05, R02 TASK-060 유지. 통합 후보만 변경.

## DR-01/02 편집본
A10 DraftRead: non-null edit_id, positive generation, actual content, save_token=null은 검증된 이관 열린 초안. null edit_id와 null token, content 없음은 닫힌 초안. 읽기는 쓰기나 과거 명령 완료 증명이 아니다. A11 DraftSave는 1~64자 필수, current_draft는 strict Draft. 첫 유효 저장은 동일 내용이어도 실제 token 확립이라는 메타데이터 변경으로 changed=true, edit_id 유지, generation 1회 증가, token 및 영수증 원자 확정. 재생/실패/불명은 신규 변경 근거 아님. 이후 동일 내용/기준은 no-change.
통합 DDL CHECK 한 개만 변경하여 통제된 이관 NULL 허용. 제한된 gateway와 권한으로 정상 쓰기에서 NULL 생성·회귀 금지. 검증된 이관 이력/권한/데이터 변환 검증 필요. 이관 종료 및 NULL 0건 검증 후 strict CHECK 복원 가능. 9관계/97컬럼 유지.

## RC-01/02 관리 종료와 수락 경합
TX02B/TX05A 동일 정확 owner/lesson 및 해당 canonical 잠금. 종료 먼저면 신규 수락 차단; 수락 먼저면 고정 승인 입력/영수증/claim/근거 유지, 종료 영향 변경 시 stale impact 거절 및 새 명시 승인. 동일 키 재요청은 정확 영수증 재사용, 미해결 fence 유지. 다른 레슨/공유 자료 보호. 권한 상실은 추가 영향 차단, 발생한 결과·근거 보존. 실제 DB 동시성·fault·HTTP·UI-17/18/23/26~28 NOT_RUN.

## RC-03 집계
R03 d36ef02 및 확인한 작업 브랜치는 registration_items 주입, 기본 빈 목록, 실제 레슨-등록 연결/RegistrationView 변환 없음. DELETED 이후 404 및 일괄 파기 정책은 LC와 불일치. A17은 실제 정확 owner+lesson+work/goal 연결과 완전한 모집단 기준; 미연결/불완전은 typed Problem, 빈 성공 아님. DELETED 이후에도 현재 권한 및 보존 근거에 따른 기존 수락 업무 조회 유지. 일반 레슨 복원/외부 재실행/집계 테이블 추가 없음. R02/R03 IF ACK 및 D05 제품 계약 변경 승인 별도; R04 UI-18 검증 대기.

## 검증
Git 객체에서 실제 수정된 contract/exchange/DDL 재조회 후 집중 합성 검사 22/22 통과. check-v03-draft.cjs에 재현 가능. 공식 JSON Schema 전체 validator 및 PostgreSQL/제품 HTTP/browser/provider 실행 아님. H04/H06 유지. 제품 소스 및 main 변경 없음.
