# CV12 — 엄격한 입력·관측·평가 선택 모형 보완 v0.1 (2026-12-01)

기준: 6229cd7f43a1dcd0c69dd7c2c20b1e9c9b0eab0e, CV12 replay supplement 및 CV01~13 교차 검토. 기존 원본, 194개 재실행 및 8개 반례 재현, 23개 교차 검증 결과를 그대로 보전한다. 본 문서는 기존 설계의 의미적 불변 조건을 엄격한 합성 입력/증거 fixture에서 재검증하는 제한 보완이다. 실제 wire/DDL/제품/provider/공통 정책 변경 없음.

## 보완 범위

| 발견 | 적용 기준 | 결과 |
|---|---|---|
| M01~03 | AR05/07: 환경 및 업무 종류 명시 열거형; boolean은 실제 boolean; READ와 REGISTER/UPDATE/DELETE 명시 구분. mock 쓰기에는 mutation, 승인·동결·권한, 정확 scope/goal/rule revision 및 별도 검증된 합성 승인 digest 근거 요구. READ는 명시 조회·무변경·독립 조회범위 근거. ACTUAL HOLD 유지. | 반례 차단 |
| M04~06 | STUI04/AR07/08: 적용 가능성·조회 결과·존재 판정·적격·정확 범위/차원/revision·독립 근거 구별. 불명·미정의·오류·부적격·범위 불일치에는 기존 확인값 보존. 검증된 부재와 해당 없음 구별, 0/false/빈 문자열 보존. | 반례 차단 |
| M07~08 | EV05/STV01/02: 사전 독립 기회 분모 유지. 합성 증거의 환경/run/build/contract/instrument/opportunity/goal 및 자격과 상태 일치 검증. 미수락에 실행 결과 생성 금지; 수락 실행 종료와 미수락 기회 종료 독립. 중복·누락·모순은 불완전. | 반례 차단 |

## 검증

| 모형 | 검증 |
|---|---:|
| API | 34/34 |
| UI 관측 | 31/31 |
| SV 기회 집계 | 29/29 |
| 총계 | 94/94 |

M01~08 동일 변형을 유효한 보완 fixture에서 재현·차단 8/8. 과거 V25~27 fixture의 적용 가능성 누락 및 C01의 미수락+ENDED+CONFIRMED를 새 fixture에서 정정했다. 과거 검증을 수정하거나 새 결과와 합산하여 제품 통과로 해석하지 않는다. 합성 증거는 독립 입력 채널의 고정 fixture이며 실제 증거의 생성/권한/독립성/신뢰성을 검증한 것은 아니다. 합성 scope_ref/revision 등은 시험 모델 변수이지 신규 wire/DB 필드가 아니다. null PRESENT 의미는 실제 필드별 계약 확인 전 보수적으로 미확인 처리하는 fixture 한정 조건; NOT_APPLICABLE과 NOT_CHECKED 조합 및 미수락 verdict null은 이 모형 표현이며 실제 enum 조율 대상이다. ACTUAL 외부 접근/실행 및 실제 평가 모두 HOLD. 새 목표/수치/자동 알림 없음.

- [재현 코드](r01-cv12-strict-v01-check.cjs): Node 실행 가능한 독립 선택 모형.
- [실행 결과](r01-cv12-strict-v01-results.json): V8에서 위 함수 실제 실행. Node/공식 CI/제품/HTTP/PG/브라우저 미실행.

## 반영 경계와 다음 작업

CV12의 확인된 반례는 보완 모형에서 차단됨; 전체 타입 계약/실제 evidence join의 CV05~08/11 및 CV13은 여전히 OPEN. 사건의 세부 원문을 다른 설계에 복제하지 않고 AR05/07/08, STUI04, EV05/STV01/02의 불변 조건 및 필요한 테스트에만 연결한다. 다음: H1~H9 기존 wire와 43 후보의 실제 소비/필수 필드/목표별 입력·오류·응답 비교(CV04~08, UG01~08). 기존 immutable SourceView 저장 경계 보존 또는 실제 소비·이관 근거가 있는 최소 변경 비교 전 9개 물리 관계 충분성 확정 금지. CV03/09/11 상세 물리 계약과 실제 PG/경합·부하/이관 검증 후 독립 설계 종합 검수. 팀 직접 ACK/actual support/permission/제품 gate 미완. main 및 팀원 브랜치 변경 없음.
