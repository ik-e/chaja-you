# EX-01~03 외부 플랫폼 실행·관측 통합 검증 — R01
2026-12-02 / 시작 기준 ef95383a198c5647a215ef77fe7a49b7ea62cdba.
## 검토 근거
고정 독립 외부 계약 a478488e:r05-independent-external-integration.json, R05 TASK-063 a090852b:three-platform-detail-design-20261130.json 및 md, 활성 V0.3 contract/exchange/dictionary. 기존 조사·관찰·후보 근거를 대조한 설계 검증이다. 플랫폼 최신 정책 재조사, 실제 제출·조회·권한 검증은 아님. IF-04/05/06/08 직접 ACK 대기.
## 발견 및 보완
- EX-01: ReadExecution, Store_goal_state 및 WorkGoalView가 READ의 RETURNED와 실제 NOT_ATTEMPTED/UNKNOWN, 또는 CONFIRMED와 BLOCKED/ERROR를 함께 수용할 수 있던 계약 결함. RETURNED→ATTEMPTED, NOT_REACHED query→NOT_ATTEMPTED, CONFIRMED READ→ATTEMPTED+RETURNED, NOT_REACHED goal→NOT_ATTEMPTED를 명시. 독립 근거와 전체 요구 사실 조건은 계속 TX04A에서 검증. BLOCKED/ERROR/UNKNOWN 자체로 nonreach 추정 금지. 교환 및 저장 스키마와 dictionary/current_state, I4/I5, W05 일치. 고정 독립 구조의 약한 설명보다 활성 Store_goal_state 조건 우선; 새 필드/상태 없음.
- EX-02: U11-01이 DELETING만 기존 수락 업무의 독립 처리 예외로 표시. DELETED도 레슨 관리 종료일 뿐이며 해당 기존 수락 업무의 고정 범위 및 현재 실제 권한/안전·참조 조건 충족 시 별도 처리 가능. 실제 권한 상실은 차단, 신규 업무/재활성화/활성 APPLIED 복원 금지.
- EX-03: 기존 34+8 목표 원장 및 R05 근거를 contract 외부 검토 인덱스로 연결. 중복 실행 카탈로그 아님. AC04에서 정확 platform+goal_key+operation+target/parent/effect/predicate/rule_ref 조합 검증, W04 동결, I4 실제 허용 경계, I5 전체 필수 증거. 알 수 없는 조합/규칙은 HOLD. A16은 일반 카탈로그이지 실행 승인/개별 권한 아님.
## 7개 플랫폼 주요 검증 기준
| 대상 | 정확 효과 및 관측 | 확인되지 않은 근거/실행 보류 |
|---|---|---|
| PL01 크몽 6 | 신규 CREATE/SAVE/SUBMIT vs 기존 초안 SX02 SUBMIT; 이번 정확 상품·제출 접수; 심사/공개 독립 | 승인 전 필터·임시저장·버튼 불충분. 안정적 상품/제출 식별, 접수 경로, 대행 허용 미확인 |
| PL02 탈잉 6 | 클래스와 일정 자식 분리, 제출/승인/오픈/일정/신청 가능 분리 | 기존 심사 이력 불충분; 정확 클래스/접수 및 권한 미확인 |
| PL03 숨고 4 | 프로필-서비스 관계 추가와 설정 저장, 대표 서비스 별개; 공유 영향 | 추천/동명 행 불충분; 실제 추가·설정 확인 경로 및 권한 미확인 |
| PL04 프람피 4 | 정확 프로필-레슨 분야 및 승인 저장값 | 분야 제거 자체 및 실제 저장 재조회 미확인; 전체 프로필 삭제 대체 금지 |
| PL05 뮬 6 | 신규 게시물과 수정·같은 ID의 BUMP 구별 | 기존 유사 글·목록 순서 불충분; 동일 글 갱신 실제 효과 미확인 |
| PL06 힙합플레이야 4 | 정확 게시판+이번 새 게시물 ID·게시 | 갱신/삭제·실제 게시/관리 권한 미확인 |
| PL07 힙합LE 4 | 확인된 강사 직접 제출 안내/문안 준비와 실제 게시 독립 | 계정 대리 사용 제한; 갱신/삭제/개별 게시 권한 미확인 |
전체 42 목표 HOLD. 검증된 informational guide만 허용; 실제 controlled DIRECT handoff, SYSTEM 쓰기, 자동 조회/모니터링, SNS 공유 등 미활성. 관측 approved/activated는 ST08/ST10 사실이고 승인/활성 명령과 다름. NOT_REACHED/FAILED/UNKNOWN 구분, 개별 미해결 claim 보호, 결과 보완은 원래 UNKNOWN 목표만 재판정, 다른 확정 결과 불변.
## 실행한 검사
원장과 계약 구조 12/12: 플랫폼 7, 기본 목표 34, 추가 8, 전부 보류, native effect enum, predicate refs, READ 별도, route refs, 인덱스 보류, 종료 예외, 새 schema 조건 수, wire/store effect enum 일치.
수정된 실제 Git blob schema를 대상으로 집중 합성 검사 33/33: ReadExecution 18 조합, Store_goal_state 9 사례, WorkGoalView 6 사례. 좁은 JSON Schema 키워드 평가기이며 공식 전체 검증 아님; check-v03-external.cjs 재현 가능. 실제 제품 테스트/외부 플랫폼 시험 아님.
## 남은 수용 시험
- R05/R02 IF-04: 정확 계정·상품/클래스/프로필-관계/게시물 ID, parent 및 field semantic, 권한·출처의 실제 근거.
- R05/R03 IF-05/08: I4/I5 실제 frozen scope/egress/consume-before-send, compound bundle, 재시작/응답 유실/partial/UNKNOWN fence 및 적격 조회 증거.
- R05/R03/R04 IF-06: 사용자 인증, 계정/작업 권한 구별, 동일 origin viewer/generation, 즉시 접근 차단 및 실제 session disposal 증거.
- DR/RC 및 CI/SF 미완료 실제 DB/HTTP/UI/runtime 시험은 유지. H02/H06/H07 및 H04/H05 해당 범위 유지. 제품 코드·main 미변경.
