# R01 독립 UI/UX 설계 v0.1 (2026-12-01)
상태: 논리 화면·정보·행동·오류 및 API 소비 설계 후보. 기존 팀 UI 및 제품/공통 기준선 미변경. 기준 a1571e2c2b7670ed6bc0dbf932fca6aa8ea0b79d. [독립 API](R03-INDEPENDENT-API-V01.md) · [v0.6 최소화](R01-INDEPENDENT-SIMPLIFICATION-V06.md) · [외부 연동](R05-INDEPENDENT-EXTERNAL-INTEGRATION.md).

## 1. 정보 구조 및 작업 방향
기존 48개 스토리/349 행동/176 흐름을 강사 업무 단위에서 해석. 주요 메뉴는 내 레슨 / 외부 업무 / 설정. 보호 화면 전 자체 인증. 8개 논리 화면(라우트/컴포넌트 수 아님) + 4개 재사용 영역. 별도 강사 원본 관리·플랫폼별 화면 전체 복제·관리자 화면·자동 모니터링 추가 없음.
- 강사의 업무 단위에서 정보 표시·행동을 구성; API/테이블/원자 동작마다 화면을 만들지 않음
- 중복 입력 최소화: 공통 레슨 내용, 명시 플랫폼별 차이, 보완한 값의 선택적 저장 및 준비 복귀
- 기존 조회만으로 외부 효과/접속 없음; 요청한 정확 목표/영향만 확인
- 상태와 행동을 화면에서 구별하고 사용자 필요 정보 우선; 상세 근거는 펼치기
- 모바일/좁은 화면 기본은 순차 단일 열, desktop은 list/detail two panes where useful; keyboard-accessible, text state not color only, meaningful labels/focus/error association; actual visual implementation separate
- 운영/관리자 전용 화면 및 자동 모니터링 신규 도입 없음

```mermaid
flowchart TD
  UI01[자체 인증] --> UI02[내 레슨 목록]
  UI02 --> UI03[레슨 상세]
  UI02 --> UI04[레슨 작성]
  UI03 <--> UI04
  UI03 --> UI05[외부 업무 준비 공간]
  UI04 -->|명시 확정 및 업무 선택| UI05
  UI05 -->|필요 저장/복귀| UI04
  UI05 --> UI07[업무 진행·결과]
  UI06[외부 업무 목록] --> UI05
  UI06 --> UI07
  UI07 -->|새 허용 조회 또는 새 목표| UI05
  UI07 --> UI03
  UI08[설정·연결 관리] --> UI05
  UI05 -. 필요한 인증 .-> X1[인증 영역]
  UI08 -. 필요한 인증 .-> X1
```

위 선은 실제 상태와 검증을 만족할 때의 화면 이동 후보. 수락 후 재개 또는 자동 실행을 뜻하지 않는다. 실제 외부 업무 목표 34개 HOLD. 공개 무인증 조회 가능성도 실제 허용 경로 검증 전 활성화하지 않는다.

## 2. 화면 상세
### UI01 자체 인증
**진입/목적:** 보호 화면 진입 전 — 자체 계정 생성·로그인·접근 복구

| 영역 | 표시 정보 및 동작 |
|---|---|
| 로그인 | 자체 인증 식별자와 필요한 인증 수단, 가입/복구 링크 |
| 가입·복구 | 정확 단계/안내, 재입력 가능한 정보 보존; 민감 입력은 마스킹, 로그 비노출 |
| 실패 | 본인 검증 실패/불명/만료, 원래 계정 존재 여부 노출 금지 |
- 이동·행동: 성공 시 명시 원래 내부 경로 또는 내 레슨. 복구 완료가 로그인 성공은 아님. 보호 화면 소유자 검증 실패 시 내용 노출 없이 로그인.
- 데이터 계약: own auth result, account/session; provider-specific proof and transport unconfirmed
- 보호 조건: 자체 인증과 외부 인증 분리
- API: A01, A02, A03. 스토리: US01, US02, US04.

### UI02 내 레슨 목록
**진입/목적:** 내 레슨 — 내 레슨을 찾고 신규 작성·저장된 작성 복귀

| 영역 | 표시 정보 및 동작 |
|---|---|
| 상단 | 새 레슨 작성, 검색/필터는 데이터 필요시, 저장된 작성 중 목록 |
| 레슨 행 | 제목, 최신본 유무, 저장된 편집본 존재, 필요한 상태 요약(실제 업무/연결만); 미확인 값 표시 |
| 빈/실패 | 레슨 없음·조회 실패·자체 인증 만료 독립 |
- 이동·행동: 신규 → UI04; 저장된 편집본 → 정확 edit_id 확인 UI04; 레슨 선택 → UI03. draft-only 레슨도 접근 가능. 신규 작성만으로 DB ID 확정/빈 원본 생성 강제 없음.
- 데이터 계약: lesson_id, title, latest existence, draft existence/edit_id/generation, lifecycle, cursor; summary only if cheap derived
- 보호 조건: 목록은 저장된 상태만 조회. 기본 탭 구성을 위해 별도 본/전체 버전 필요 없음
- API: A07, A08. 스토리: US07, US11, US16, US39.

### UI03 레슨 상세
**진입/목적:** 내 레슨 — 최신 정보와 연결된 외부 등록물·업무 관리

| 영역 | 표시 정보 및 동작 |
|---|---|
| 헤더 | 레슨 제목, 작성 중 여부, 최신본 편집/작성 계속, 외부 업무 시작 |
| 최신 정보 | 공통 정보 및 명시 플랫폼별 차이; 최신본 없음이면 작성 계속; 최신본 읽기 전용 |
| 외부 관리 | 연결된 대상별 플랫폼·정확 관리 대상/계정 표시·현재 확인값·필요한 확인/업무/연결 해제; 반영본은 이 목록의 내용, 별도 버전 관리 없음 |
| 업무 기록 | 개별 목표와 요청 그룹의 저장 결과 요약·상세 링크 |
| 더보기 | 편집본 폐기/내부 레슨 관리 종료 등 서로 다른 대상 명시 |
- 이동·행동: 편집 → UI04. 등록·수정·외부 삭제·명시 조회 → UI05 정확 목표; 기존 등록물 연결/가져오기도 UI05 discovery 부분 재사용. 결과 → UI07. 삭제/해제는 정확 영향 확인 UIX03. 대상이 없는 경우 반영본 생성 아님.
- 데이터 계약: LATEST/DRAFT presence; v0.6 exact linked target and current facts; history-derived confirmation where authorized; work summary; current binding and impact; no fake unified revision
- 보호 조건: 공유 프로필 영향 명시; 내부 레슨 삭제/연결 해제/외부 대상 삭제 독립; 실제 지원 미확인 버튼 비활성/안내
- API: A09, A10, A13, A17, A18, A19, A23, A24, A26, A27, A31, A32, A34, H4, H9. 스토리: US07, US08, US13, US16, US23, US25, US26, US33, US34, US39, US40, US43, US45, US46.

### UI04 레슨 작성·편집
**진입/목적:** 내 레슨 — 하나의 작성 화면에서 강사·레슨·자료·필요한 플랫폼별 차이 관리

| 영역 | 표시 정보 및 동작 |
|---|---|
| 작성 정보 | 강사 소개/경력·레슨 제목/설명/교육 대상·가격/시간/회차/인원·방식/장소·자료; 공통값 기본, 플랫폼별 실제 차이만 펼치기 |
| 입력·자료 | 직접 입력 및 필요한 자유형식 구조화 후보/출처 확인; 파일 권리/형식/용량; 참조 제거와 원문 삭제 구별 |
| 저장 상태 | 아직 저장되지 않음 / 저장 중 / 서버에 임시저장됨 / 저장 결과 미확인 / 충돌 / 저장 실패; 최신본 존재 및 실제 확정 상태 별개 |
| 행동 | 임시저장, 최신본 저장, 나가기; 편집본 폐기는 별도 정확 확인 |
- 이동·행동: 입력은 local 편집; 자동·명시 DRAFT 저장 동일 계약. 저장 성공 확인 전 외부 정보 기준으로 사용 금지. 최신본 저장은 A12 및 결과 확인; 최신본 저장 뒤 명시 버튼으로 업무 준비 복귀, 강제 이동/자동 외부 수행 금지. 로컬 최신 작성분 유지. 충돌 시 UIX02.
- 데이터 계약: edit_id, draft_generation, base_revision, save_token; local in-memory edit vs server DRAFT; typed content and exact rights/field validation; receipt/status
- 보호 조건: 같은 기기 미저장 로컬 복구는 안전·편의 조건부 HOLD, 미확인 복구 기능 노출 금지; 새 edit generation 보호, 실제 UI 입력 내용 최소한의 손실 방지; no autosave timing policy selected
- API: A09, A10, A11, A12, A13, A14, A15, H1, H4, H5. 스토리: US06, US08, US09, US10, US11, US12, US13, US14, US18, US20, US26.

### UI05 외부 업무 준비 공간
**진입/목적:** 내 레슨 또는 외부 업무에서 시작 — 선택→필요 정보·대상 확인→필요 인증→검토·수락을 한 공간에서 완료

| 영역 | 표시 정보 및 동작 |
|---|---|
| 업무 선택 | 레슨(정보가 필요한 경우만), 플랫폼, 정확 목적(등록/수정/삭제/조회), 기존 대상 또는 신규 범위, 여러 목표 선택; 실제 제공 상태/보류 이유/선행 조건 |
| 목표별 준비 | 최신본 기준; 정확 필요한 필드와 적용값, 단위/자료/검증 Issue, 변환 근거 필요시 펼치기; 업무에서만 보완 또는 선택한 내부 저장본 저장; 대상 discovery/정확 부모/공유 영향 |
| 접근 확인 | 필요한 플랫폼만 직접 인증 UIX01, 계정 선택/확인과 업무 권한 및 대상 확인; 공개 허용 조회는 불필요 로그인 없음; 계정 연결/관리 연결은 별도 명시 선택 |
| 검토 및 수락 | 목표별 실제 적용 정보, 효과/대상/공유 영향, 예상 표현/공식 읽기 전용 미리보기 구별, 최종 확인; 외부 쓰기는 명시 승인·실행 요청, READ는 조회 범위 요청만; 선택 집합 수락 결과 |
| 안내/보류 | 미지원/허용 미확인/권한 부족/입력 보완 구분, 검증된 직접 안내/제외/준비 종료; 다른 독립 목표 보호 |
- 이동·행동: 인증·준비 선후 유연, 모든 필요 조건 충족 후 수락. 준비 재요청은 수락 전 새 검증. 수락된 목표 변경/일반 취소 불가, 미수락 선택만 조정. 정보 필요 없는 삭제/조회에 LATEST/작성 양식 강제 안 함. 수락 요청 유실은 동일 키 결과 확인. 직접 경로는 허용된 경우만, 사용자의 별도 외부 행동 및 독립 확인 필요. 가이드가 성공 아님.
- 데이터 계약: goal_id/registration_id, goal template and exact scope, support/allowance/permission, preparation basis and issues, exact current account/target, required review or read-request, request key, admission status
- 보호 조건: 34개 actual 외부 목표 전부 HOLD. 모의 화면은 명시 MOCK 라벨; 지원 미확인을 실행 가능 버튼으로 표시 금지. 새 인증/재인증/SNS/위임/무변경 자동 완료 조건부 HOLD
- API: A09, A11, A12, A15, A16, A19, A20, A22, A23, A31, A32, H1, H4, H5, H6, H7, H8. 스토리: US15, US16, US17, US18, US19, US20, US21, US22, US23, US24, US25, US26, US28, US29, US30, US31, US32, US33, US34, US35, US36, US41, US42, US43, US44, US46.

### UI06 외부 업무 목록
**진입/목적:** 외부 업무 — 준비 중, 수락된 진행 중, 종료된 업무 및 후속 조치 탐색

| 영역 | 표시 정보 및 동작 |
|---|---|
| 상단 | 새 업무 시작, 레슨/플랫폼/상태 필터 필요 범위 |
| 준비/진행 | 미수락 후보와 수락 진행 분리; 부분 수락은 목표별 상태 |
| 종료 | 확인됨/미달성/미확인/미도달을 분리; 필요한 다음 조치; 원래 목표의 ID/정확 대상 표시 |
- 이동·행동: 미수락 → UI05 정확 준비 복귀; 수락 진행/종료 → UI07; 새 업무 → UI05. 목록 조회가 실행/외부 조회/세션 유지 유발 금지.
- 데이터 계약: work grouping/registration_id, lesson (optional for reads), operation, target, phase, verdict, next_action, revision, cursor; grouping counts and pagination scope explicit
- 보호 조건: 전체가 종료되지 않았다고 전체 실패/성공 표시 금지. 자동 알림 및 외부 모니터링 없음
- API: H9, H8, A17, A16. 스토리: US16, US21, US30, US37, US38, US41, US43, US44.

### UI07 업무 진행·결과 상세
**진입/목적:** 외부 업무 또는 레슨 상세 — 정확 목표별 진행, 결과, 근거 및 가능한 후속 조치 확인

| 영역 | 표시 정보 및 동작 |
|---|---|
| 헤더 | 해당 레슨(해당 시), 플랫폼/정확 외부 대상, 선택한 업무 목표, 수락 여부 |
| 진행 | 수락된 목표의 H8 진행 단계/완료 단계 수/총 단계 수; 알 수 없는 진행률을 숫자로 추정하지 않음; 연결 종료와 작업 종료 구별 |
| 결과 | 종료된 목표 판정, 실제 확인된 효과/정보, 미확인 부분과 이유; 제출/심사/공개/활성 서로 다른 사실; 관련 근거·확인 시점 펼치기 |
| 후속 | 기록 보기, 허용되는 새 조회(기존 불명 효과 확인), 필요한 새 업무 준비, 직접 절차 안내; 접근 철회는 보안 조치로 별도 표시 |
- 이동·행동: 수락 이후 상태 변경 요청/자동 재실행/일반 취소 버튼 없음. H8은 저장된 뷰 polling(서버 외부 read 아님), revision 역행 응답 무시. 종료 UNKNOWN에 새 명시 조회가 허용될 때만, ENDED 유지. 불명 쓰기 동일 효과 재요청 차단. 사용자 직접 완료 보고는 독립 확인 전 성공 아님. 정리 미확인은 별도 표시.
- 데이터 계약: RegistrationView/goal phase/result, H8 progress, effect/query/observed axes, evidence projection, last_observed_at/next_action, access/cleanup independent, command receipt if applicable
- 보호 조건: 결과 판정과 인증/외부 상태 독립; mixed scope/legacy enum 손실 HOLD; 실제 경로 미확인 시 조회/실행 비활성
- API: H8, H9, A15, A17, A18, A25, A30, A32, A16, H4, H7. 스토리: US30, US31, US32, US33, US34, US35, US36, US37, US38, US39, US40, US41, US42, US43, US44, US48.

### UI08 설정·연결 관리
**진입/목적:** 설정 — 자체 계정·이용 설정, 외부 계정과 접근 관계 관리

| 영역 | 표시 정보 및 동작 |
|---|---|
| 내 계정 | 허용 계정 정보와 미리보기 설정; 비밀 표시 없음, 로그아웃 |
| 연결된 외부 계정 | 플랫폼/검증된 계정 식별(필요한 최소 마스킹), 연결 상태, 인증 세션/업무 권한 별개; 연결·해제·재연결 안내 |
| 접근 보호 | 정확 접근 문맥·차단 및 폐기 결과, 권한 철회; 세션이나 credential 원문 비노출 |
| 계정 관리 종료 | 삭제 영향 확인, 실제 접근 차단과 정리 상태; 외부 등록물 삭제 아님 |
- 이동·행동: 인증 연결은 UIX01/정확 연결 문맥(현재 H6 registration-only 경계 부족, API 보완 필요); 연결 해제·자체 계정 삭제 UIX03. 외부 계정 지속 로그인/자동 공유 기본 없음. 사용자 접근 종료 이후 계정 정보 강제 재노출 금지.
- 데이터 계약: AccountView, preferences, external account links, exact nonsecret access_id/generation/scope and cleanup view, Impact/Receipt
- 보호 조건: 자체 계정 정보 변경과 인증 수단 복구 분리; 사용자 동의 없는 SNS 공유 비활성; H02/H04
- API: A04, A05, A06, A19, A20, A21, A23, A24, A28, A29, A30, A33, A34, H6. 스토리: US03, US05, US22, US23, US25, US27, US46, US47, US48.

## 3. 핵심 화면의 와이어프레임(정보 배치 예시, 시각 스타일 미확정)

```text
[내 레슨]              [외부 업무]            [설정]
내 레슨                          [+ 새 레슨 작성]
작성 중: 보컬 레슨             [작성 계속]
레슨 목록
  보컬 레슨       최신본 있음 / 작성 중     [상세]
  기타 레슨       최신본 없음               [작성 계속]
※ 저장된 목록 조회. 실제 외부 상태를 자동 확인하지 않음.

레슨 상세 / 보컬 레슨
[최신 정보]  [연결된 외부 등록물]  [업무 기록]
제목·설명·가격·시간·자료      [편집] [외부 업무 시작]
크몽 상품 A  정확 대상/계정, 확인 정보  [상세] [수정/조회]
숨고 서비스 B  확인 정보          [상세] [연결 해제]
※ 연결된 반영본은 현재 확인 정보. 실제 제공/허용 HOLD 시
   외부 효과 버튼 대신 보류 이유/확인된 안내.

레슨 작성
[공통 정보] [필요한 플랫폼별 차이] [자료]
제목/소개/강사 정보/가격·단위/시간·회차 ...
[자료 권리 확인 및 규격 안내]
상태: 저장 중 / 임시저장됨 / 결과 미확인 / 충돌
[임시저장] [최신본 저장] [나가기]
※ 서버 확정 전 저장됨 표시 금지. 외부 수행은 별도 요청.

외부 업무 준비
1. 업무 및 범위  2. 필요한 정보·대상·인증  3. 검토 및 수락
크몽  신규 상품 심사 제출   [제공/허용 확인 필요]
숨고  서비스 추가           [보완 항목 확인]
선택한 목표별 실제 적용값/출처/단위/자료/공유 영향
[업무에만 보완] [레슨 저장본에도 저장(명시 선택)]
필요한 계정·권한 및 정확 대상 확인  [직접 인증(허용 시)]
[검토] [승인 및 요청(모든 조건 충족 시)] [후보 제외]
※ 단계 명칭은 한 공간의 정보 영역, 강제 고정 마법사 아님.
   READ는 변경 승인 대신 정확 조회 요청. 실제 업무 전부 HOLD.

업무 진행·결과
크몽 / 상품 / 심사 제출 / 목표 ID
수락 여부 | 진행 단계(H8) | 개별 목표 결과
이번 제출 접수: 확인됨(근거가 있는 경우의 모의 예시)
공개 여부: 확인 안 됨  /  심사 승인: 확인 안 됨
[근거 보기] [저장된 반영 정보]
결과 미확인: 가능한 새 조회(허용 검증 시) / 확인 필요
※ 일반 취소·실행 재개·전체 재시도 버튼 없음.
```

화면 예시는 합성 정보. 실제 성공/지원 여부 표시 아님. 좁은 화면 단일 열/상태 텍스트/명확한 버튼·키보드 포커스와 오류 안내 기준만 설정하며 디자인 시안/사용성 실증은 별도.

## 4. 재사용 영역
### UIX01 외부 인증 및 정확 계정 확인
사용자 직접 플랫폼 인증, 추가 본인인증, 정확 계정/대상 확인; 자체 UI가 외부 비밀을 받지 않음. 사용: UI05, UI08.
- open/refresh only grant; memory-only, same-origin, current owner/generation/expiry/single-use; 화면 분리 후 URL/log 금지
- finish 후 human 제어권 차단 및 검증 상태 확인, 단순 viewer 닫기는 H6 close/업무 종료 아님
- 외부 로그인/권한/연결/업무 승인 분리; 검증 불명/거부는 영향 목표만 보류
- 새 인증/SNS 재사용/위임은 실제 허용·명시 범위 승인·격리 검증 전 비활성; auth-only context API gap 별도

### UIX02 편집 저장 충돌·결과 미확인
서버 확인값과 현재 기기 작성분을 잃지 않고 정확 기준 선택. 사용: UI04, UI05.
- 같은 edit incarnation/세대 확인; 동일 내용 재전송은 기존 응답 계약에 한함, 새로운 입력은 자동 덮어쓰기 금지
- 저장 확인 전 저장됨 표시 금지; 현재 작성분 in-memory 유지, 화면 이탈 시 필요한 안내
- 명시 최신본 저장은 명령 receipt; reserved 202, 404는 미반영 증명 아님, 410은 만료만; 같은 키/동일 의미 재조회/재전달과 새 저장 구별
- 정확 새 기준/새 쓰기 명시 선택 후에만 다시 저장. 별도 과거 전체 레슨 버전 없음

### UIX03 삭제·연결 해제·접근 보호 확인
효과가 다른 삭제/해제/철회에 대해 정확 대상·영향·확인 범위를 표시. 사용: UI03, UI04, UI05, UI07, UI08.
- 편집본 폐기는 DRAFT만; 레슨 관리 종료, 외부 삭제, 계정 연결 해제, 레슨-대상 연결 해제, 자체 계정 삭제, 접근 철회 구별
- 정확 영향·blockers·외부 등록물 잔존·후속 정리 상태, 영향 변경 시 재확인
- 실제 권한 상실 즉시 차단; 삭제 완료와 물리 파기 및 세션 폐기 구별
- H04/actual external deletion HOLD; 위험한 효과 일반 '삭제' 버튼으로 혼합 금지

### UIX04 업무 근거·확인값 상세
필요한 증거·확인 시점·범위 및 오류 원인만 펼쳐 확인. 사용: UI03, UI05, UI07.
- v0.6 APPLIED 현재값과 최근 조회 실패/과거 기록 구별; 필드별 DB version 관리 기능 없음
- 외부 효과/심사/공개/활성 상태와 확인 시점 별도; 이전 결과 링크 안전하게 제공
- 사용자에게 필요한 비민감 정보만, 증거가 부족한 경우 명시; 비밀/원본 전체 운영 로그/타인 식별자 미노출
- 확인 화면 조회가 새 외부 요청을 만들지 않음

## 5. 사용자 이용 흐름
| ID | 이용 상황 | 경로 | 핵심 조건 |
|---|---|---|---|
| JY01 | 신규 레슨 작성 및 첫 확정 | UI02 → UI04 → UI03 | 첫 유효 저장 ID; DRAFT 저장과 LATEST 확정 별개; 기존 저장 성공 결과 확인; 레슨 작성 시 외부 인증 없음 |
| JY02 | 저장된 작성 복귀·충돌 | UI02 → UI04 → UIX02 → UI04 | exact edit/generation; 저장 불명 receipt/서버 조회; 새 로컬 작성 보존; 다른 저장본 보호 |
| JY03 | 개별·일괄 신규 등록 | UI03 → UI05 → UIX01 → UI05 → UI07 | LATEST 필요, 선택된 목표별 준비/정확 계정/대상/승인·수락, 실제 HOLD; synthetic allowed fixture only; 접수와 공개 구별 |
| JY04 | 업무 전용 보완 또는 재사용 저장 | UI05 → UI04 → UI05 | 업무 내 보완 기본; 사용자가 저장본 선택 시 동일 저장 계약; 저장 확인 후 해당 목표 재검증, 복귀 시 재선택 강제 안 함; 최신본 변경이 다른 목표 무조건 무효화 아님 |
| JY05 | 기존 대상 확인·연결·정보 가져오기 | UI03 → UI05 → UIX01 → UI05 → UI03 → UI04 | 정확 계정/대상/관계 확인 및 명시 연결; 정보 가져오기는 편집본, 명시 최신본 저장 별도; 실제 경로 HOLD |
| JY06 | 기존 대상 수정/외부 삭제 | UI03 → UI05 → UIX03 → UI05 → UI07 | exact existing target and scope, required approval; delete not internal retirement; no new creation; shared impact explicit; actual HOLD |
| JY07 | 외부 등록물 조회 | UI03 → UI05 → UI07 → UIX04 | explicit READ request, no LATEST or change approval when not needed; public allowed route skips auth; no stored GET side effect; actual HOLD |
| JY08 | 부분 결과·불명 확인 | UI06 → UI07 → UIX04 → UI05 → UI07 | accepted ended goal verdict distinct; permitted new READ for original unknown, original ENDED; existing confirmed fields retained; no repeat write |
| JY09 | 지원 불가/사용자 직접 수행 | UI05 → UI07 | unaccepted guide vs accepted permitted direct effect; guide/read-only evidence not submission; no duplicated system effect; actual HOLD |
| JY10 | 레슨 내부 삭제·연결 해제 | UI03 → UIX03 → UI03 → UI02 | exact scope impact, active work blockers, pending cleanup; external object remains unless distinct confirmed delete |
| JY11 | 계정 및 권한 관리 종료 | UI08 → UIX03 → UI08 → UI01 | own access loss immediate per accepted/security condition, external access cleanup separately verified, no fake completed state or receipt bypass |
| JY12 | 조건부 추가 등록 관련 업무 | UI03 → UI05 → UI07 | verified existing draft SUBMIT only, initial profile/withdraw/primary/activation exact goal; no scope expansion, actual HOLD |

## 6. 상태 및 오류 표현
별도 DB 상태를 도입하는 것이 아니라 기존 독립 의미를 화면에 투영한다. 로컬 화면 상태와 서버/외부 상태의 경계 유지.
### STUI01 편집 저장 상태(표시 상태, 별도 DB enum 아님)
| 의미 키 | 사용자 표현 후보 | 조건 |
|---|---|---|
| UNSAVED_LOCAL | 아직 저장되지 않은 변경 | 서버 확인값과 local 작성분 별개 |
| SAVING | 임시저장 중 | 같은 화면 입력 유지 |
| DRAFT_CONFIRMED | 임시저장됨 | 서버 정확 세대/토큰 확인 후 |
| SAVE_UNKNOWN | 저장 결과 확인 필요 | 조회/receipt; 완료 표시 금지 |
| CONFLICT | 다른 변경이 있음 | UIX02 |
| SAVE_ERROR | 저장하지 못함 | 작성분 유지 |
| LATEST_CONFIRMED | 최신본 저장 완료 | 명시 저장 성공 근거; DRAFT 폐기 가정 금지 |

### STUI02 선택·준비·수락 상태
| 의미 키 | 사용자 표현 후보 | 조건 |
|---|---|---|
| NOT_SELECTED | 선택 전 | 업무 결과 없음 |
| PREPARING | 정보 준비 중 | 현재 목표별 |
| NEEDS_INPUT | 보완 필요 | 정확 항목만 |
| HELD | 제공/허용/권한 확인 필요 | 실제 34개 HOLD |
| REVIEW_READY | 검토 가능 | 정보 준비 완료가 승인/실행 가능은 아님 |
| ACCEPTANCE_UNKNOWN | 수락 결과 확인 필요 | same command / stored view, no new write |
| ACCEPTED | 수락됨 | 입력 고정 |

### STUI03 수락 업무 진행과 종료 판정
| 의미 키 | 사용자 표현 후보 | 조건 |
|---|---|---|
| ACCEPTED | 수락됨 | not attempted initial |
| EXECUTING | 수행 중 | H8 advisory |
| VERIFYING | 결과 확인 중 | not success |
| ENDED/CONFIRMED | 요청한 목표 확인 완료 | 목표별 exact proof |
| ENDED/FAILED | 요청 목표 미달성 확인 | 실제 시도 및 충분한 미달성 근거 |
| ENDED/UNKNOWN | 결과 미확인 | 불충분·분쟁/불명, 새 허용 조회 |
| ENDED/NOT_REACHED | 업무 미도달 확인 | 충분한 미도달·부분 효과 없음 증거 |

### STUI04 외부 관측 및 반영 정보
| 의미 키 | 사용자 표현 후보 | 조건 |
|---|---|---|
| PRESENT | 확인된 값 | 0/false/빈 문자열 의미 보전 |
| ABSENT | 부재 확인 | 미입력/오류 아님 |
| NOT_CHECKED | 아직 확인 안 됨 | 확정 추정 금지 |
| UNKNOWN | 확인하지 못함 | 이전 확인값 보호 |
| NOT_APPLICABLE | 해당 없음 | 근거 있을 때만 |
| BLOCKED/ERROR | 조회 제한/오류 | 최근 조회 상태, 반영값 유지 |

### STUI05 외부 접근 및 정리
| 의미 키 | 사용자 표현 후보 | 조건 |
|---|---|---|
| matched | 계정 확인 | 권한 부여 아님 |
| unverified/mismatched | 계정 확인 필요/불일치 | 효과 차단 |
| granted/denied/unverified | 업무 권한 확인됨/거부/미확인 | exact goal scope |
| blocked | 접근 차단 | 폐기 완료 아님 |
| PENDING | 정리 확인 대기 | 비밀 사용 불가 |
| DISPOSED | 정리 확인 완료 | 실제 폐기 근거 |

| EP | 발생 화면 | 표시 | 사용자 조치 | 종료 조건 |
|---|---|---|---|---|
| EP01 필수값·형식·의미·자료 보완 | UI01, UI04, UI05 | 정확 부족 항목·형식·의미·권리와 영향 목표, 원래 입력 유지 | 필요 항목 보완/검증, 업무 전용 vs 내부 저장 명시 선택; 제외/안내 | 관련 정상 조건 충족 후 준비/저장. 외부 완료 아님. |
| EP02 지원·규칙·제약 불충족 | UI05 | 지원 불가·허용 미확인·제약 불충족을 구별 | 확인된 대안/직접 안내, 후보 제외 | 정확 지원·허용 조건 확인 시 새 준비; 자동 수행 없음 |
| EP03 인증·계정·권한·대상 불충족 | UI05, UI08, UI07 | 계정 불일치·권한 미확인/거부·대상 모호·세대 만료 | 정확 계정/대상 및 허용 직접 인증, 근거 확인; 미확인 효과는 읽기 우선 | 권한 재검증; 수락 종료 업무 재개 없음 |
| EP04 내부 저장·명령 충돌 | UI04, UI05 | 저장 충돌/결과 미확인, 정확 서버 기준과 기기 작성분 | UIX02; 결과 확인/동일 요청 조건부 재전달/새 기준 명시 선택 | 정확 충돌 해소 후 새 저장; 기존 작성분 보호 |
| EP05 승인·수락 전 변경 또는 실패 | UI05 | 승인 이후 실질 영향값/대상/규칙 변경·수락 실패 | 해당 목표만 재준비·필요 재승인 또는 제외 | 유효 승인/조회 요청과 수락 근거; 수락 후 변경 금지 |
| EP06 안전한 내부 자동 복구 | UI05, UI07 | 내부 실패·외부 효과 미발생 여부 구별 | 원인 확인 및 필요 새 준비; 자동 복구 버튼 기본 없음 | 기본 자동 재시도 0; 실제 내부 허용목록/조건 검증 전 HOLD |
| EP07 수락 후 실행 오류·부분 효과 | UI07 | 부분 효과/실행 오류 및 미확인 범위 | 확인된 결과 유지, 허용 새 조회 또는 정확 후속 업무 | 기존 종료 유지; 새 쓰기 조건 별도; 일괄 무조건 재시도 금지 |
| EP08 명령·수락·외부 결과 불명 | UI04, UI05, UI07 | 저장 명령/수락/외부 결과 불명 각각 표현 | 명령 receipt/동일 의미 재전달 또는 허용 새 READ; 외부 중복 쓰기 차단 | 정확 근거로만 판정 갱신, 불충분 UNKNOWN |
| EP09 일괄 오류 영향 범위 | UI05, UI06, UI07 | 일괄 목표별 오류/수락/종료·정확 영향 | 무관한 성공 확인, 필요 목표만 새 요청 | 독립 계속 실제 정책 검증 전 자동 계속 HOLD; 종료 수락만 집계 |
| EP10 대행 불가·공식 직접 절차 | UI05, UI07 | 대행 불가/보류와 검증된 직접 절차 | 확인된 정보/공식 안내, 직접 행동 및 별도 결과 관측 | 가이드 자체는 완료 아님, 정확 조건 확인 시만 준비/수락 |
| EP11 보안·세션·삭제 정리 | UI03, UI07, UI08 | 보안 차단, 정리 진행/실패, 삭제 영향/충돌 독립 | UIX03; 정확 접근 보호 조치·확인된 지원 경로 | 접근 불가 유지, 실제 폐기/정리 확인 전 완료 표시 금지 |
| EP12 운영 확인·알림 | UI07, UI08 | 가능한 사용자 조치·미해결 상태 | 확인된 공식 지원 경로; 운영 원장 참조 | 자동 운영 알림/관리자 전용 기능 비활성, 별도 서비스 확대 없음 |

## 7. API 소비 대조 및 보완
43개 API 후보 전수 소비 역할 분류. H2/H3는 신규 UI 원본 관리 화면을 만들지 않지만 기존 wire 유지. 다른 후보는 화면/패널에 연결했거나 필요한 상세 계약 차이를 등록; 경로 삭제 또는 채택은 아직 없음.
| ID | 판단 | 문제 및 보완 방향 |
|---|---|---|
| UG01 (H6, A20, A22, A23, A30) | BLOCKS_AFFECTED_DETAIL | 외부 계정 연결/기존 대상 탐색은 레슨 등록 준비 없이도 가능해야 하는데 기존 H6는 registration_id와 ready 조건을 전제. A20 검증 scope/접근 철회 access_id의 UI 획득 경로 부족. I3의 auth/access context 공통 책임 재사용 후보; 등록 목표 없는 정확 연결/지원 조회 문맥을 표현하되 기존 H6 유지. access context list/projection 필요성 검증. 가짜 등록 생성/불필요 레슨 정보 강제 금지. (상세 API/IF; actual HOLD) |
| UG02 (H4, H5, H7, A17, H9) | BLOCKS_AFFECTED_DETAIL | 미수락 개별 후보 제외·준비 종료/일괄 그룹 재개는 기존 단일 신규 등록 H4/H5에서 명확하지 않음. H9 리스트와 레슨별 집계만으로 그룹 귀속/복귀 보장 불충분. local selection before persistence; persisted unaccepted exact goal disposition and group ID/revision read projection, independent per-goal admission. 별도 batch service/일괄 원자성 강제 없음. 기존 wire 변경 전 direct IF. (상세 API/IF) |
| UG03 (A22, H8, A11) | BLOCKS_AFFECTED_DETAIL | 외부 정보 가져오기에는 정확 조회된 필드/출처/권리/적용 대상 선택과 편집 기준 필요; discovery 후보 ID만으로 정보 가져오기 완료 불가. 기존 허용 read/observation projection에서 정확 facts/provenance를 제공하고 사용자가 선택한 범위만 local DRAFT에 적용; 저장 A11 재사용. 필요 시 별도 명시 READ 목표, 실제 지원 HOLD. 신규 가져오기 전용 객체 기본 없음. (상세 API/IF) |
| UG04 (A11, A12, A15, H5) | CONTRACT_REVIEW | 업무 보완을 최신본/편집본에 저장한 후 준비 화면 복귀하려면 저장 성공·정확 레슨/편집/목표 문맥 및 실질 영향의 연결 필요. 저장 충돌/불명 시 목표를 준비 완료로 표시 금지. 기존 A11/A12/receipt 및 H5, local return context 재사용; 화면 전환 강제 없음, 승인 실제 영향 범위만 재검증. 성공 이후 DRAFT 정리는 기존 exact 계약 조율. (상세 API/IF) |
| UG05 (A18, A32, A25, H8, A17) | BLOCKS_LOSSLESS_VIEW | 반영본 단일 등록 version/time, FAILED 빠진 legacy enum, 관측 결과의 정확 목적·효과/권한 분리가 부족하면 UI가 잘못된 성공/최신 상태를 표시할 위험. v0.6 current facts 및 정확 history-derived evidence, accepted/ended/result/observed axes의 무손실 versioned projection. 필요 없는 개별 field 메타데이터 저장 금지. 정보 불명 표현으로 안전하게 차단. (상세 API/IF) |
| UG06 (H1, H2, H3, A14) | MINIMIZATION_REVIEW | 별도 raw source 관리 화면 필요성 없음, 자료 업로드가 H1과 A14로 중복될 수 있음. H2/H3는 기존 consumer compatibility. H1~3 기존 유지, 내부 asset ingestion 공유 및 기존 immutable source_id 보존·이관 검증. 사용자 자료 업로드 한 흐름. 신규 독립 경로 제거/통합은 실제 소비·권리 검증 후. (상세 API/물리 설계) |
| UG07 (H7, H8, A25) | CONDITIONAL | 사용자 직접 외부 효과의 요청·확인/결과 증거와 가이드 완료 구별을 위한 정확 route assignment/next_action view 부족. 수락된 직접 효과와 준비 전 안내 분리, evidence projection·허용된 새 조회 재사용. 실제 native support/authorization 전 활성 금지. (상세 API/외부 연동 HOLD) |
| UG08 (A29, A30, A21, A24, A33, A34) | BLOCKS_AFFECTED_DETAIL | 접근 철회/계정 삭제 시 현재 세션 차단 이후 정리 상태/영수증 확인 권한과 방법 미확정. 접근권한이 없는 사람이 다시 기존 데이터에 접근하면 안 됨. 기존 H04 안전·보존 기준; 최소화된 안전한 결과 제공 및 권한 제한 방법 검증, 확인 전 삭제 완료 표시 금지. 자체 인증 provider/법적 조건·실제 cleanup 확인 후 결정. (아키텍처/보존/IF HOLD) |

현재 auth-only context 및 access projection, 미수락 후보 종료/그룹 복귀, 가져오기 출처 및 저장 복귀, 무손실 결과/반영본, 자료 업로드 중복, 직접 수행/접근 종료가 주요 세부 보완점. API 계약을 화면에 맞추어 정확히 구별하며 신규 route 수를 먼저 정하지 않는다. H2/H3 제거 및 새 정책 채택 없음.

## 8. 정형 추적·검증 및 한계
- [정형 화면/API/스토리/행동/흐름·오류 원장](r04-independent-ui-ux-v01.json): 48 stories, 349 action rows, 176 logical flows, 43 API, 12 EP, 12 representative journeys. 내부/외부 fact에 새 사용자 버튼 강제 금지; conditional/inactive는 활성 제어 없음. 미저장 로컬 복구 B21은 조건부 상세 활성 HOLD. 제외 B-105 유지.
- 원본 정합 구조 5/5, 선택 구조·논리 UI 표시 검사 49/49. 저장 상태, 정확 수락 gate, read without unnecessary latest/approval, actual HOLD, 결과 상태 구별, 불명 후속, current fact 유지, 접근 차단과 폐기, 늦은 응답, 삭제 구별. [결과](r04-independent-ui-ux-v01-results.json) · [재현 코드](r04-independent-ui-ux-v01-check.cjs).
- V8에서 실행한 pure model, 실제 화면/브라우저/사용성/접근성/HTTP/DB/외부 실행·native 입력/약관·권한/IF 직접 ACK 아님. 모든 흐름 참조의 존재는 경로 실행·완전성 증명 아님. 표시 문구/영역은 R01 독립 후보, 사용자 승인 없이 주요 새 정책 결정하지 않음. 신규 UI 파일/실제 화면 이미지 생성 없음. 기존 제품/팀 원본/main/TASK/PR 변경 없음.
- 다음: 독립 시스템 아키텍처 설계. UG01~08의 책임 경계·API 상세/보안·저장 및 평가 연결 확인, 이후 독립 통합 검증에서 정확 response schema/물리 설계 및 소비자 계약을 보완. 실제 MVP 범위 결정 및 팀 비교는 후속.
