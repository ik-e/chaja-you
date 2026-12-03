# R01 독립 상세 설계 — 서비스 처리 계약 v0.1 (2026-12-01)

상태: **독립 검토 후보 / 상세 검증 진행 중**. 사용자 승인 방향: DB 독립안에 이어 서비스 처리 → 외부 연동/API → UI/아키텍처/운영 평가 → 비교·통합. 기존 TASK·PR·main·공통 기준선·팀원 원본·제품 코드는 변경하지 않는다. 이 문서는 처리 책임·트랜잭션·정합성 경계를 정의하며 신규 API 이름/테이블/제품 실행을 채택하지 않는다. 9개 관계는 독립 후보이며 절대 최소 또는 통합 DB가 아님.

## 1. 입력 및 범위
- 고정 branch head 1e533a9fd9267ee9664f3d0915171bb27fd21c9b; 공통 [COMMON-DESIGN-BASELINE.md](../../../lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-BASELINE.md) C01~C08 및 EP01~12. 원본 참조의 최신 정책 overlay 우선.
- [R02 9개 관계 물리 설계](R02-NINE-FINAL-REVIEW.md), [팀 대조 TC01~16](R02-NINE-TEAM-INTEGRATION-REVIEW.md). 독립 설계는 공통 의미·필요 역할에서 도출; 팀 대조에서 발견한 반례와 기존 wire 보전 요구는 선행 제약으로 반영. 이번 문서가 기존 검증기/DB를 고치는 것은 아님.
- 원본 48 stories, 176 flows, 16 state axes/62 transitions, 34 provider goal templates. 349 action review rows는 후속 전수 행동 추적 입력. 12 처리 책임은 논리 분류이지 서비스/클래스/API 개수 아님.
- 외부 실제 실행, SNS 공유, 조건부 로컬 복구, 자동 재시도(0), 자동 모니터링/알림 및 실제 SV 평가 기존 HOLD 유지.

## 2. 최소 처리 책임과 추적

| ID | 처리 책임 | 일차 스토리 | 저장/경계 후보 | 공통 | 오류 |
|---|---|---|---|---|---|
| SP01 | 자체 계정·인증·설정 | US01, US02, US03, US04, US05, US27 | accounts; history; 자체 인증 제공자/세션 경계 | C02, C04, C06 | EP01, EP03, EP04, EP11 |
| SP02 | 레슨 작성·조회·자료 | US06, US07, US08, US09 | lessons; materials; history | C03, C06 | EP01, EP03, EP04, EP11 |
| SP03 | 임시저장·복원·확정·폐기 | US10, US11, US12, US13, US14 | lessons; command_records; materials; history | C03, C07 | EP04, EP08, EP11 |
| SP04 | 지원 확인·목표 선택 | US15, US16 | works.selection; rule catalog; history | C01, C04, C08 | EP02, EP03, EP10 |
| SP05 | 정보 준비·보완·재준비 | US17, US18, US19, US20, US21, US26 | lessons; materials; works.preparation; rule catalog; history | C03, C04, C08 | EP01, EP02, EP04, EP05 |
| SP06 | 외부 인증·접근·연결·대상 | US22, US23, US24, US25 | external_accounts; external_targets; access_contexts; lessons; history; runtime | C02, C06, C08 | EP03, EP08, EP11 |
| SP07 | 미리보기·정보/효과 승인 | US28, US29 | works.preparation; works.approval; history | C03, C04 | EP01, EP05 |
| SP08 | 명령·목표별 수락 | US30 | works; command_records; history; lessons; materials; external_targets | C04, C07, C08 | EP04, EP05, EP08, EP09 |
| SP09 | 외부 효과·명시 조회 실행 | US31, US32, US33, US34, US35, US36 | works; access_contexts; external_targets; history; runtime | C01, C02, C04, C05, C08 | EP02, EP03, EP07, EP08, EP10, EP11 |
| SP10 | 진행·결과·반영·운영 조회 | US37, US38, US39, US40 | works.current_state; lessons.APPLIED; history; external_targets | C05, C07, C08 | EP07, EP08, EP12 |
| SP11 | 오류·후속 조회·새 업무·직접 안내 | US41, US42, US43, US44 | works; command_records; history; access_contexts | C05, C07, C08 | EP01, EP02, EP03, EP06, EP07, EP08, EP09, EP10, EP12 |
| SP12 | 삭제·연결 종료·접근 폐기 | US45, US46, US47, US48 | accounts; lessons; materials; external_accounts; external_targets; access_contexts; works; history | C02, C06, C07 | EP03, EP08, EP11, EP12 |

### SP01 자체 계정·인증·설정

정확 주체·자체 접근 검증, 가입 성공만 계정 생성, 조회와 변경 분리, 복구 및 로그아웃은 해당 인증 문맥만 영향. 미리보기 설정은 승인 생략 권한이 아님.

일차 스토리: US01 자체 계정 가입; US02 자체 로그인과 접근; US03 계정 정보 확인 및 변경; US04 접근 복구; US05 로그아웃; US27 미리보기 이용 설정.

### SP02 레슨 작성·조회·자료

정확 소유자, 편집 문맥과 경로, 자료 참조/권리 검증. 입력 미완성 허용; 파일 등록과 참조/삭제 구별. 조회는 부재·불명·거부를 구별하며 쓰기 없음.

일차 스토리: US06 레슨 신규 작성; US07 레슨과 저장본 조회; US08 공통 및 플랫폼별 정보 편집; US09 자료 관리.

### SP03 임시저장·복원·확정·폐기

최초 유효 저장 ID 부여, DRAFT 조건부 저장, 현재 편집 식별/세대 확인, 명시 확정 LATEST만 교체, 정확 DRAFT 폐기 및 보전. 결과 불명 동일 명령 확인. 로컬 복구 HOLD.

일차 스토리: US10 편집본 임시저장; US11 저장된 편집본 복귀; US12 최신본 확정 저장; US13 편집본 삭제; US14 저장 충돌 및 결과 불명 해결.

### SP04 지원 확인·목표 선택

목표·대상·지원/허용/선행 구별. 미수락 목표 선택/제외, 결과·실행 단위 생성 금지. 지원 미확인/가이드 가능 분리.

일차 스토리: US15 플랫폼 지원 업무 확인; US16 개별·일괄 업무 선택.

### SP05 정보 준비·보완·재준비

정확 명시 LATEST, 업무 지정값 > 플랫폼값 > 공통값; 단위·출처·권리·native 경로 보전. 업무 전용과 저장 분리, 가져오기는 선택한 편집 문맥에만. 준비의 변경은 외부 효과 아님.

일차 스토리: US17 플랫폼별 정보 준비; US18 자유형식 정보 구조화·정정; US19 부족 정보와 제약 보완; US20 보완 정보 재사용; US21 정보 준비 다시 요청; US26 외부 정보 가져오기.

### SP06 외부 인증·접근·연결·대상

직접 인증, 정확 외부 계정·대상·업무·공유/상위 범위 확인. 후보 ID는 확인 ID 아님. 연결/조회/인증/관리 권한 분리. SNS 공유 HOLD.

일차 스토리: US22 외부 플랫폼 인증 및 권한 확인; US23 외부 계정 연결 및 조회; US24 기존 외부 등록물 탐색·식별; US25 외부 등록물 관리 연결.

### SP07 미리보기·정보/효과 승인

확인 가능한 예정 표현 및 영향 제공, 설정은 별도 화면 생략만 허용. 정보 필요 변경은 정확 적용값·자료, 모든 외부 변경은 정확 효과/대상/공유 영향 명시 승인. 순수 조회는 명시 요청 범위만.

일차 스토리: US28 적용 예정 정보와 영향 확인; US29 정보·실행 범위 승인.

### SP08 명령·목표별 수락

검증된 명령 replay/충돌/예약. 목표별 유효 준비·권한·승인 또는 조회 요청 및 수락 보호를 검증하고 고정 입력·초기 실행 단위·영수증을 원자 저장. 일부 수락 가능; 기존 wire 보존.

일차 스토리: US30 개별·일괄 업무 실행 요청 및 수락 확인.

### SP09 외부 효과·명시 조회 실행

정확 수락 목표·효과만, 직전 접근 및 동일 효과 보호, one-shot 실행 경계. 변경·조회·직접 절차 구분, 34개 목표 실행 HOLD. 안전 조회는 추가 쓰기 아님.

일차 스토리: US31 신규 외부 레슨 등록 대행; US32 외부 레슨 정보 수정·노출 갱신; US33 외부 레슨 삭제 대행; US34 외부 등록물 정보 조회; US35 등록 관련 추가 외부 업무; US36 필수 사용자 직접 수행.

### SP10 진행·결과·반영·운영 조회

독립 관측의 정확 목표·대상·범위·시간·환경·귀속 근거를 판정. 종료 목표 집계, 실패/미도달/불명 분리. 관측된 필드만 APPLIED 갱신, 운영은 비민감 근거만. 읽기는 외부 효과 없음.

일차 스토리: US37 업무 진행 확인; US38 업무 결과 및 확인 근거; US39 통합 관리 및 반영 정보 확인; US40 업무 운영 기록 확인.

### SP11 오류·후속 조회·새 업무·직접 안내

정확 영향 차단·기존 성공 보전. ENDED UNKNOWN은 새 허용 조회로만 보완, 동일 불명 쓰기 금지. 계속 및 자동 재시도 비활성 경계. 직접 가이드는 완료 아님.

일차 스토리: US41 업무 오류 및 중복 위험 확인; US42 종료 결과 미확인 해소; US43 후속 업무 요청; US44 대행 불가 직접 절차 안내.

### SP12 삭제·연결 종료·접근 폐기

삭제 요청과 수락·정리·파기 분리. 신규 충돌 수락 제한, 기존 업무 안전 종료·참조 보호 확인, 삭제 수락 뒤 정리 미확인 DELETING. 실제 권한 상실 즉시 차단. 연결 해제와 외부 삭제/반영값 독립.

일차 스토리: US45 레슨 삭제; US46 외부 연결 해제·재연결; US47 자체 계정 삭제; US48 외부 접근 철회 및 세션 폐기.


## 3. 처리 경계 및 일관성 규칙

### TX01 자체·자료·레슨
- 모든 보호 조회/쓰기에서 인증된 actor와 정확 owner를 확인; 클라이언트 전달 owner 단독 신뢰 금지. 비밀번호 검증자/자체 세션 제공자의 상세는 보안 설계에서 확정; 외부 비밀을 accounts/lessons/history에 저장하지 않는다.
- 최초 임시저장과 명시 신규 저장은 정확 명령/편집 문맥·권리 조건과 함께 안정 lesson_id 성립; 기존 lesson row의 DRAFT/LATEST/APPLIED 분리 유지. 없는 본은 키 미생성. DRAFT 폐기 후 빈 copies라도 안정 ID 유지.
- DRAFT는 edit_id(서버 발급 후보, 기존 wire 대응) + 세대/토큰 범위로 조건부 쓰기; 폐기/재생성 시 다른 편집 문맥. 동일 명령인지, 동일 내용 무변경인지, 서로 다른 요청인지 분리. 자동저장 최신 세대만 갱신; 0/false/명시 제거는 값, 누락/불명과 다름.
- 명시 확정은 검증한 DRAFT/선택 저장 입력 기준 및 최신본 변경 조건 확인 → LATEST만 원자 교체(동일 내용 무변경 처리 기존 계약 검토) → 정확 대응 초안만 정리 가능; 늦게 도착한 자동저장/다른 편집 문맥을 삭제하지 않는다. APPLIED와 수락 입력 불변. 저장 응답 유실은 명령/저장 토큰과 현재 세대 확인; 로컬 존재는 성공 증거 아님.
- 자료 원문, 참조, 공개/증빙 용도·권리 분리. 수락한 불변 자료 참조 및 유효 저장본/공유 참조 보호. 정리/실제 파기 비동기 가능하나 확인 전 성공 표시 금지. no cascade.
- 필요한 원자 단위: 소유/생애주기 + 해당 저장본 변경 조건 + 참조 변경 + 필요한 명령 결과/운영 근거. 다른 저장본 쓰기 보호. 동일 행 잠금 실제 비용은 PG 시험 대기.

### TX02 준비·승인·수락 (목표별)
1. 명시 선택으로 정확 목표/대상 후보를 만든다. 지원 조사·대행 허용·권한·실행·완료를 독립 판단. 정보 필요 없는 조회/삭제/노출 갱신에 등록 양식 강제 금지.
2. 정보 필요한 업무는 LATEST 기준과 업무 보완/플랫폼 적용/공통 정보에서 정확 값 선택. I2의 profile_ref version/digest/environment/object_kind, source_id, prep_generation, input_digest, native values, provenance, Issue, 단위, asset digest/권리 등의 손실 없는 투영이 필요. 파생 미리보기 영구 저장 강제 없음. 실제 60분 지원 등은 별도 확인.
3. 적용값/정확 대상 및 효과/공유 영향 검증·필요 승인. 실질 변화가 영향을 주면 재준비 및 필요 재승인. H4/H5 기존 lesson_id+lesson_revision pair는 유지하고 변경 채택 HOLD; 영향 범위 비교와 legacy 양립의 후보를 별도 검증한다. 순수 조회는 명시 요청/정확 범위·필요 권한/허용만 고정(GAP-01), 사전 지원 조회는 실행 목표 성립 아님.
4. 명령 키 범위 owner+kind+key 및 canonical digest 확인; committed/rejected 동일 내용 → 기존 결과, reserved → 기존 조회, 다른 내용 → conflict, expired → 기존 계약의 최소 만료 응답(lesson_id 없음). 미발생·지연 커밋 불가 근거 없이 새 키로 우회 금지. 30일은 기존 잠정 영수증 범위이며 일반 보존 정책 미결.
5. 수락 트랜잭션: 정확 목표별 활성 상태/소유/준비/권한/승인(조회는 명시 범위)/지원·삭제 gate와 충돌 보호 검증 → goal별 불변 accepted input, 정확 적용값/자료/규칙/승인/근거 및 실행 단위 NOT_ATTEMPTED·목표 UNDETERMINED 성립(GAP-03) → 수락 근거/영수증 원자 기록. 요청·목표·효과·등록·job·시도를 구별. 일부 목표만 수락할 수 있으며 전체 일괄 원자 수락 강제 금지. 기존 H7/H8/legacy IDs와 no-op/auto-save wire 채택 별도. 수락 뒤 최신본/준비 수정은 기존 업무에 영향을 주지 않는다.
6. 위 조건 불충족은 해당 후보/목표 명확한 이유와 next_action; 미수락 목표 결과 없음. 기존 전체 work accepted_at 단일 가정의 보완 필요(TC06).

### TX03 정확 권한·효과 전 실행 보호 (외부 실제 HOLD)
- 접근 판정: owner, environment, exact external account, target/parent/shared scope, goal/effect/work, generation, permission evidence, expiry, blocked/revoked 여부가 일치하고 해당 세션 usable이어야 한다. 계정 확인과 관리 권한, 업무 승인, 접근 차단 및 실제 폐기는 독립. 후보 ID와 verified identity 분리. SNS 재사용은 정확 사용자/계정/플랫폼/업무/목적/기간 동의 + 공식 허용·격리·보안·지원·직접 합의·별도 활성 전 HOLD.
- 외부 시스템 호출과 DB 트랜잭션은 원자화할 수 없다. 따라서 효과 전 durable fence: 정확 logical effect key/정규 대상 및 공유/NEW/부모/한도 범위, goal별 frozen input, permission scope, one-shot permit, worker lease/generation 확보를 짧은 원자 경계에서 기록. 호출 중 DB 락 유지 금지. pre-effect 경계와 실제 시도 근거 독립. crash/응답 유실/lease 불명 이후 동일 효과 재호출 금지. 예약만으로 시도 또는 성공 추정 금지.
- 시작/각 효과 직전 현재 권한·lease·permit·정확 고정 입력·지원·중복 위험 재검증; 권한 상실 즉시 차단. permit 소비 및 실행 경계 후 불명이면 UNKNOWN 보호. 기존 확정 동일 효과/불명/미발생 입증 및 지연 불가 여부 각각 구별; 새 합법 효과는 새 준비/승인/수락 및 정확 보호 조건 필요. 효과 키·claim 원자성, 전역 충돌 범위와 실효성이 아직 PG/adapter 검증 대상.
- 직접 경로와 대행은 동일 목표의 대체 경로. 직접 인증/직접 효과/관측 구별; 직접 가이드 제공을 외부 완료로 표시하지 않음. 기존 외부 미제출 초안 제출은 정확 기존 대상 SUBMIT, 신규 CREATE/SAVE 강제 금지. SET_PRIMARY/ACTIVATE 등 정확 native 경로 미검증(GAP-02) 유지.
- H6 same-origin, grant owner/generation/expiry/single-use, 메모리 전달 및 URL/로그 금지, 뷰어/업무 세션 독립. H8 진행 계약 유지. 외부 비밀 사용 후 실제 폐기 증거 필요.
- 34개 목표의 실제 실행/대행 허용 검증 없음. 자동 재시도 0회. 독립 안전과 계속 정책 상세 적용 확인 전 다른 목표 계속 활성화하지 않음. 일반 취소/rollback/종료 재개 없음.

### TX04 관측·판정·APPLIED 및 종료
- 독립 구별: 수락/시도(ST02)/목표 판정(ST03)/조회 결과(ST04)/적용 가능(ST05)/존재(ST06)/접수(ST07)/심사(ST08)/노출(ST09)/활성(ST10). effect verdict는 목표 판정과 별도: 미시도, 미발생 증명, 확인, 불명, 분쟁 등 정확 증거 의미를 투영하며 기존 enum 변경 채택 아님.
- 증거 자격: exact identity+goal/effect+target/parent/field scope+source/environment+observed ordering+독립 검증+해당 레슨의 검증된 현재/역사 연결. 이번 행위 목표는 실제 시도/효과 인과(P02) 필요. 공식 응답/허용 조회의 충분성은 플랫폼별 확인. 검증 가능한 사용자 제공 자료는 허용 후보, 사용자 진술만으로 확정 불가. MOCK 증거 ACTUAL 사용 금지.
- 목표 CONFIRMED는 필요한 모든 증거 충족; FAILED는 시도 및 미달성 충분 근거, NOT_REACHED는 미도달 및 부분 효과 없음 충분 근거, 부족 시 UNKNOWN. 부분 효과는 별도 보전. 접수 성공과 승인/공개/삭제 독립. 이후 반려로 과거 접수 성공 덮어쓰기 금지. 종료된 수락 목표만 집계하고 미수락·진행 별도. FAILED를 NOT_REACHED로 강제 투영하지 않음.
- APPLIED는 확인된 정확 필드/path의 값·명시 제거와 출처, 관측 시점/순서, 승인/준비 및 작업/효과/증거 참조를 원자 반영한다. 늦거나 범위 밖/상충/불명 관측으로 기존 확인값 덮지 않음. 역사적으로 연결된 대상 근거 보전과 현재 연결 성립 구별. 필드별 revision/time을 전부 단일 등록값이라고 오표시 금지. 사용자 보고/접수만으로 전 필드 갱신 금지.
- 실제 관측·판정·APPLIED 변경 및 관련 증거는 동일 짧은 원자 경계 또는 검증 가능한 재생 가능한 기록으로 보장해야 한다(실제 구현 미결). ENDED UNKNOWN은 새 허용 조회로만 보완하고 기존 업무 ENDED 유지. 조회 실패/부재 구별, 단순 조회 오류는 기존 쓰기 불명 아님.
- 진행/결과/직접 다음 행동/last observed/오류 영향 정보는 원천 상태·기록에서 파생. no automatic monitoring; 관측 후보나 운영 알림 후보를 기록하되 자동 알림/SV 실측 비활성.

### TX05 삭제·정리·보존
- 명시 삭제 의사 확인 → 정확 영향/충돌 신규 수락 제한 → 기존 수락 업무 안전 종료·정확 참조 보호 및 삭제 가능 검증(K-025) → 삭제 수락 및 DELETING → 필수 논리 정리 확인 뒤 DELETED. 수락 거부/불명 결과는 기존 명령 결과 계약으로 제공(GAP-04). 거부/종료 시 신규 제한 재평가. 실제 권한 상실은 별개로 즉시 접근·추가 효과 차단.
- 편집본 폐기, 레슨 삭제, 계정 삭제, 관리 연결 해제, 외부 삭제, 자료 참조 제거/실제 파기, 인증 사용 차단/실제 폐기 독립. 외부 계정 해제만으로 등록물 관리 관계 또는 APPLIED 자동 삭제 금지. 안전한 외부 효과 종료 전 경쟁 파기 금지. 필요한 anchor와 운영 근거 보호; 일반 과거 본문 누적 금지.
- history는 발생, 확인, 판단, 조치·관련 근거를 보전하는 기록. 사건 세부 전체를 상태/규칙에 복제하지 않는다. 정확 owner/scope/환경/상관 ID·단계·코드·증거·시점·영향·조치 중심, 민감값/인증 비밀/불필요 본문 제외. 서비스 측정은 별도 SV 증거 규격 및 동의·목적 기준. 보존 기간·법적 근거·백업/실제 파기 미결.

## 4. 독립 상태 축 책임

| 처리 | 상태 축 |
|---|---|
| SP08 | ST01, ST02, ST03 |
| SP09 | ST01, ST02, ST04 |
| SP10 | ST01, ST02, ST03, ST04, ST05, ST06, ST07, ST08, ST09, ST10 |
| SP03 | ST13 |
| SP06 | ST14, ST15, ST16 |
| SP12 | ST11, ST12, ST13, ST14, ST15, ST16 |

원본 상태 값과 전이는 공통 J05 + 최신 overlay를 따른다. 이 표는 책임 매핑이지 전이 변경이 아님. 62개 전이의 모든 guard/reachability는 후속 상세 검증.

## 5. 9개 관계 보완 요구 및 API 설계 전 게이트

| 기존 발견 | 처리 계약으로 요구한 보완 | 적용/검증 |
|---|---|---|
| TC02/03 | 편집 문맥 ID·세대/마지막 저장 토큰·정확 사본 정리 | DRAFT 모델/기존 응답 연결; 실제 API/브라우저 대기 |
| TC04/05 | 준비 기준과 기존 I2 손실 없는 투영, 영향 기반 재검증 | works.preparation/accepted_inputs 후보; H4/H5 채택 보류 |
| TC06/07 | 목표별 수락, legacy source/registration/revision/job/progress, 명령 결과/불명/만료 | 기존 wire 유지, 9개 구조 수정/이관 검증 필요 |
| TC08/09 | 필드별 APPLIED 출처·시각·역사 연결, 목표 실패/미도달 분리 | 정확 조회 모델 및 API 투영 검증 필요 |
| TC10 | impact/affected refs/blockers/정리·anchor 근거 | 삭제 gate & history 보완, 물리 제약·보존 HOLD |
| TC11/12 | 안정 effect key·전역 claim·불명/미발생/확정, 실행 fence/lease/permit·독립 근거 | 실제 DB 원자 보호/adapter 및 기존 X01~06 fixture 재검증 필요 |
| TC13/14 | 정확 접근·동의/권한/폐기 상태 및 대행/직접 안내/next_action | access_contexts/runtime 후보, 실제 지원·IF HOLD |
| TC15/16 | 환경·목적·증거·결측/운영 SV, 제품과 mock 검증 구별 | history 보완/실제 SV 비활성, PG·HTTP/UI·팀 ACK 대기 |

새 테이블/필드/기존 계약 변경을 승인하지 않는다. 기존 9개 관계에 필요한 의미를 표현할 수 있는지 검증하고 부족한 것만 별도 결정. 기존 691/691 검사의 반례 6개는 수정 검증 완료로 간주하지 않는다.

## 6. 선택 검증 결과
- 구조 연결 6/6; 48 스토리 일차 책임 1회, 원본 흐름 primary/HOLD 연결, 상태 축·C/EP·목표 참조 검사.
- 선택 처리 guard 모형 38/38 (X01~X06 의미 변형 6건과 추가 32건). 독립 모형은 정제된 boolean 증거 입력의 결과만 확인. 원래 mutated DB fixture의 재실행·실제 증거 자격 계산·실제 DB/제품 검증은 아님.
- COV01 PASS 48개 스토리 정확 1회 분류; COV02 PASS 176개 원본 흐름 primary 또는 HOLD 정확 1회; COV03 PASS 스토리 흐름 참조 유효; COV04 PASS 16개 독립 상태 축 처리 책임 연결; COV05 PASS 공통 C01~08 및 EP01~12 모두 연결; COV06 PASS 34개 외부 목표 실행 금지 원본 유지.
- [정형 추적·결과](r03-independent-service-process.json) · [실행 가능한 JS 모형](r03-independent-service-process-check.cjs). 실행: node r03-independent-service-process-check.cjs. 실제 외부 호출 없음.
- 미수행: 349개 행동/176개 흐름 guard 전수 및 상태 62행 상세 전이 검증, 34개 외부 목표의 실제 입출력, DB schema/원본 6 반례/transaction/concurrency/load/migration, H4/H5·wire 및 IF direct ACK. 기존 공식 docs validator 미실행.

## 7. 다음 순서
1. 서비스 처리 상세: 공통 action/flow/state별 읽기·쓰기 및 guard 전수 연결, TX 원자성 및 9개 후보의 실제 표현/원본 6 반례 보완·정상 대응 케이스. 내부 안전 요구를 먼저 확정하고 DB 변경이 필요한 부분만 제안.
2. R05 외부 연동 독립 계약(정확 목표/효과/권한/증거/지원)과 API 독립 설계(기존 WIRE 및 목표/명령/조회/오류 투영) 병행. 외부 실제 실행 HOLD.
3. 독립 UI, 시스템 상세 아키텍처, 운영 및 SV 설계. 각 독립 검증 후 담당 팀 설계와 비교, IF 구간별 직접 합의와 최종 통합 검증. 실제 구현/제품 범위/실행은 별도 승인.
