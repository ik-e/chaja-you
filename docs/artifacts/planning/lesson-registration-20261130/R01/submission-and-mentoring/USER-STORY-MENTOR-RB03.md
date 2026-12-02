# 찾아you — 사용자 스토리 (멘토 검토용 RB-03)

2026-12-02 · 통합 상세 설계 RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247`. **검토용 프로젝션**: 기존 기획·사용자 행동·정상/오류 흐름의 사람용 표현만 재구성. 공식 전체 검증 및 담당 계약 최종 ACK 대기. 실제 외부 대행/조회/로그인 HOLD.

## 읽는 방법

이용 상황 → 번호가 있는 논리 화면 → **강사가 하는 행동**과 **시스템 처리** → Case / Error / 예외처리. 아래 14개 이용 상황은 48개 목적을 사람이 검토하기 좋게 묶은 편집 분류이며 새로운 기능이나 순서 강제가 아니다. 상세 단계는 [세부 흐름 원장](USER-STORY-FLOWS-RB03.md)에서 176개 흐름을 시간 순서로 확인한다. FE=화면/사용자 상호작용, BE=시스템·저장·권한·업무, D/ML=정보 구조화/준비 관련 영역(실제 구현 기술/소유권을 확정하지 않음). 외부 시스템은 별도 주체. 

| 번호 | 화면 | 제공 내용 |
|---|---|---|
| 1 | UI01 | 자체 인증 |
| 2 | UI02 | 내 레슨 목록 |
| 3 | UI03 | 레슨 상세 |
| 4 | UI04 | 레슨 작성·편집 |
| 5 | UI05 | 외부 업무 준비 공간 |
| 6 | UI06 | 외부 업무 목록 |
| 7 | UI07 | 업무 진행·결과 상세 |
| 8 | UI08 | 설정·연결 관리 |

보조 패널은 UIX01 (UI05, UI08) / UIX02 (UI04, UI05) / UIX03 (UI03, UI04, UI05, UI07, UI08) / UIX04 (UI03, UI05, UI07). 화면 이름은 논리 설계 기준이며 확정 픽셀 디자인이 아님.

## 정상적인 상황 및 비정상적인 상황

## 1. 자체 계정 이용

**이용 상황:** 서비스에 처음 접속하거나 본인 계정을 관리하는 경우

### 정상적인 상황 (Golden Path)

강사는 가입 또는 로그인을 요청한다. 필요한 경우 접근을 복구하고 본인 정보/설정을 조회한다. 시스템은 확인된 본인에게만 접근을 허용한다. 로그아웃은 현재 자체 세션을 끝낸다.

### 비정상적인 상황 (Error → 예외처리)

가입·인증·접근 불가 → 거절 또는 불명 표시. 가입 결과 불명에서 새 계정 생성 금지. 프로필 변경 계약 미확인(HOLD), 설정과 구별.

### 세부 사용자 스토리

#### US01 · 자체 계정 가입

나의 레슨과 업무를 안전하게 관리하기 위해 자체 계정을 만들고 싶다.

- **화면:** UI01 자체 인증
- **사용자 행동 [FE]:** 사용자 · 요청 · 가입 정보 (A-001)
- **정상 흐름 [FE/BE]:** [A01](USER-STORY-FLOWS-RB03.md#flow-a01) 자체 계정 가입
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증
- **완료 판단/제약:** 유효 가입 검증 후 정확 계정과 인증 수단이 성립하고, 거부·불명 시 성공 계정을 생성하지 않는다.

#### US02 · 자체 로그인과 접근

내 정보와 업무에 접근하기 위해 인증하고 싶다.

- **화면:** UI01 자체 인증
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 인증 요청 (A-004)
- **정상 흐름 [FE/BE]:** [A02](USER-STORY-FLOWS-RB03.md#flow-a02) 자체 로그인 / [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **관련 흐름 재사용:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **완료 판단/제약:** 정확 계정에 대한 사용 가능한 자체 세션과 접근 범위를 확인하고, 타인 접근은 차단한다.

#### US03 · 계정 정보 확인 및 변경

내 계정 정보를 조회하고 필요한 항목을 수정하고 싶다.

- **화면:** UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 계정 정보 조회 (A-009) / 사용자 · 요청 · 자체 계정 정보 변경 (A-011)
- **정상 흐름 [FE/BE]:** [A05](USER-STORY-FLOWS-RB03.md#flow-a05) 자체 계정 정보 조회 / [A06](USER-STORY-FLOWS-RB03.md#flow-a06) 자체 계정 정보 변경
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **관련 흐름 재사용:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가 / [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증
- **완료 판단/제약:** 허용된 계정 정보만 조회/변경하며 account_id 및 인증 수단을 임의 변경하지 않는다. / A05 stable account ID/allowed settings; provider-approved profile read/change separate from O06; A-011..013 profile field contract HOLD, not falsely covered by settings patch.

#### US04 · 접근 복구

로그인할 수 없을 때 허용된 방법으로 접근 수단을 복구하고 싶다.

- **화면:** UI01 자체 인증
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 접근 복구 (A-014) / 사용자 · 요청 · 자체 인증 요청 (A-004)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** [A07](USER-STORY-FLOWS-RB03.md#flow-a07) 자체 접근 복구
- **Error → 예외처리:** [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **관련 흐름 재사용:** [A02](USER-STORY-FLOWS-RB03.md#flow-a02) 자체 로그인 / [A03](USER-STORY-FLOWS-RB03.md#flow-a03) 가입·로그인·접근 불가
- **완료 판단/제약:** 본인 검증 후 인증 수단을 복구하며 기존 인증 성공이나 세션 재활성화를 단정하지 않는다. / A03 verified recovery effect only; A02 separate login, never same session revival. Provider method HOLD.

#### US05 · 로그아웃

현재 자체 서비스 이용을 종료하고 싶다.

- **화면:** UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 로그아웃 (A-017)
- **정상 흐름 [FE/BE]:** [A08](USER-STORY-FLOWS-RB03.md#flow-a08) 로그아웃 및 자체 세션 무효화
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [K15](USER-STORY-FLOWS-RB03.md#flow-k15) 자체 세션 실제 정리
- **완료 판단/제약:** 정확 자체 세션을 사용 불가로 만들며 외부 등록물 및 다른 세션에 암묵적으로 영향을 주지 않는다. / A04 confirmed exact OWN invalidation, independent conditional N18/K-034/K-035 cleanup; unknown not 204.

## 2. 레슨 작성·자료 제공

**이용 상황:** 처음 레슨을 작성하거나 수정하는 경우

### 정상적인 상황 (Golden Path)

강사는 새 레슨을 선택하고 공통값 및 플랫폼별 값을 입력한다. 필요한 자료를 추가한다. 자유 형식 입력이 있으면 구조화 후보를 확인·정정한다. 시스템은 원문/근거와 불확실성을 구별한다.

### 비정상적인 상황 (Error → 예외처리)

자료 형식·권리 문제, 추출 실패, 값 충돌 → 정상 입력 보존, 문제 항목 보완. 추정값 확정 금지.

### 세부 사용자 스토리

#### US06 · 레슨 신규 작성

여러 플랫폼에 반복 입력하지 않기 위해 레슨 정보를 한 번 작성하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 변경 · 신규 레슨 정보 (B-001) / 사용자 · 첨부 · 레슨 자료 (B-002) / 사용자 · 요청 · 편집본 임시저장 (B-018) / 사용자 · 요청 · 최신본 확정 저장 (B-022)
- **정상 흐름 [FE/BE]:** [B01](USER-STORY-FLOWS-RB03.md#flow-b01) 새 레슨 작성 및 입력 반영
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B06](USER-STORY-FLOWS-RB03.md#flow-b06) 자료 권리 확인 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B05](USER-STORY-FLOWS-RB03.md#flow-b05) 레슨 자료 확보 및 참조 추가 / [B11](USER-STORY-FLOWS-RB03.md#flow-b11) 명시 임시저장 / [B12](USER-STORY-FLOWS-RB03.md#flow-b12) 최초 명시 임시저장 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장 / [B15](USER-STORY-FLOWS-RB03.md#flow-b15) 최초 최신본 확정 저장
- **완료 판단/제약:** 작성 중인 문맥의 정확 필드를 입력하며 명시 저장 전 최신본을 확정하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / Before first save transient edit; A11 CREATE or A12 CREATE direct first explicit latest; no forced draft.

#### US08 · 공통 및 플랫폼별 정보 편집

공통 정보와 특정 플랫폼 적용값을 필요한 범위만 수정하거나 제거하고 싶다.

- **화면:** UI03 레슨 상세 / UI04 레슨 작성·편집 / UI02 내 레슨 목록
- **사용자 행동 [FE]:** 사용자 · 변경 · 편집 중 공통 레슨 정보 (B-012) / 사용자 · 변경 · 플랫폼별 적용 정보 (B-013) / 사용자 · 제거 · 편집 중 정보 항목 (B-014) / 사용자 · 요청 · 자신의 레슨 목록 조회 (B-007) / 사용자 · 선택 · 레슨 및 저장본 종류 (B-009)
- **정상 흐름 [FE/BE]:** [B02](USER-STORY-FLOWS-RB03.md#flow-b02) 기존 공통값 변경 / [B03](USER-STORY-FLOWS-RB03.md#flow-b03) 플랫폼별 적용값 변경 / [B04](USER-STORY-FLOWS-RB03.md#flow-b04) 값 명시 제거
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B09](USER-STORY-FLOWS-RB03.md#flow-b09) 레슨·저장본 조회 / [B13](USER-STORY-FLOWS-RB03.md#flow-b13) 자동 임시저장
- **완료 판단/제약:** 정확 편집 문맥·항목·범위만 변화하며 명시 제거와 미입력을 구별한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / Exact local edits, typed copy save separate; absent/inherit vs CLEAR vs VALUE (incl 0/false); target override verified and price PATCH guarded.

#### US09 · 자료 관리

레슨 사진과 파일을 추가·교체·제거하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 첨부 · 레슨 자료 (B-002) / 사용자 · 확인 · 레슨 자료 사용 권한 (B-005) / 사용자 · 교체 · 편집 중 자료 참조 (B-015) / 사용자 · 제거 · 편집 중 자료 참조 (B-016) / 사용자 · 요청 · 편집본 임시저장 (B-018) / 사용자 · 요청 · 최신본 확정 저장 (B-022)
- **정상 흐름 [FE/BE]:** [B05](USER-STORY-FLOWS-RB03.md#flow-b05) 레슨 자료 확보 및 참조 추가 / [B07](USER-STORY-FLOWS-RB03.md#flow-b07) 자료 교체 / [B08](USER-STORY-FLOWS-RB03.md#flow-b08) 자료 참조 제거 / [B16](USER-STORY-FLOWS-RB03.md#flow-b16) 저장에 포함된 자료 참조 처리
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B06](USER-STORY-FLOWS-RB03.md#flow-b06) 자료 권리 확인 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B11](USER-STORY-FLOWS-RB03.md#flow-b11) 명시 임시저장 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장
- **완료 판단/제약:** 자료와 참조를 구별하고 권리·규격·보호 참조 조건을 검증하며 타 저장본/원문을 임의 삭제하지 않는다. / A14 ACQUIRE or CONFIRM_RIGHTS, immutable result via A15; local exact reference add/replace/remove, qualified rights and publication separate; A11/A12 save only exact copy.

#### US18 · 자유형식 정보 구조화·정정

내가 제공한 설명이나 자료의 내용을 확인하고 잘못 해석된 정보를 고치고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 확인 · 구조화된 레슨 정보와 근거 (N02) / 사용자 · 변경 · 잘못 구조화된 레슨 정보 (N03) / 사용자 · 변경 · 신규 레슨 정보 (B-001)
- **정상 흐름 [FE/BE/D/ML]:** [D02](USER-STORY-FLOWS-RB03.md#flow-d02) 자유형식 정보 구조화
- **Case (조건·반복·별도 경로):** [D03](USER-STORY-FLOWS-RB03.md#flow-d03) 해석 오류 정정
- **Error → 예외처리:** [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [D03](USER-STORY-FLOWS-RB03.md#flow-d03) 해석 오류 정정 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [B01](USER-STORY-FLOWS-RB03.md#flow-b01) 새 레슨 작성 및 입력 반영 / [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비
- **완료 판단/제약:** 추출이 필요한 경우에만 후보와 근거를 제시하고 명시 정정 후 영향 범위를 재검증한다. 근거 없는 사실은 생성하지 않는다. / A35 optional, exact snapshot and grounded origins; user review/correction and explicit typed application, no permanent raw source. W02 only exact work-only change, U09 revalidates.

## 3. 저장본 관리

**이용 상황:** 레슨을 저장·조회·복원하거나 초안을 폐기하는 경우

### 정상적인 상황 (Golden Path)

강사는 내 레슨을 조회하고 편집한다. 시스템은 조건에 따라 임시 저장한다. 강사는 필요할 때 임시 저장 또는 최신본 확정을 명시한다. 저장된 편집본으로 복귀하거나 정확 초안을 폐기한다. 최신본 확정과 초안 폐기는 별개이다.

### 비정상적인 상황 (Error → 예외처리)

저장 충돌·응답 유실 → 정확 명령 결과와 현재 저장본 비교, 입력 유지, 동일값을 성공 증거로 오인 금지. 열린 legacy 초안의 NULL 토큰은 복원하되 새 저장에는 실제 토큰 필수. 로컬 미저장 복구는 조건부 HOLD.

### 세부 사용자 스토리

#### US07 · 레슨과 저장본 조회

내 레슨 목록과 원하는 저장본의 정보를 확인하고 싶다.

- **화면:** UI02 내 레슨 목록 / UI03 레슨 상세 / UI04 레슨 작성·편집
- **사용자 행동 [FE]:** 사용자 · 요청 · 자신의 레슨 목록 조회 (B-007) / 사용자 · 선택 · 레슨 및 저장본 종류 (B-009)
- **정상 흐름 [FE/BE]:** [B09](USER-STORY-FLOWS-RB03.md#flow-b09) 레슨·저장본 조회
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증
- **완료 판단/제약:** 정확 레슨/저장본/범위의 값과 부재·불명·조회 오류를 구별한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / ALL active incl empty; A09 exact flags/optional latest, A10 exact draft, A18 has_applied independent of managed bindings.

#### US10 · 편집본 임시저장

작성 중인 정보를 잃지 않기 위해 임시저장하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간
- **사용자 행동 [FE]:** 사용자 · 요청 · 편집본 임시저장 (B-018) / 사용자 · 요청 · 저장 결과 확인 (B-026)
- **정상 흐름 [FE/BE]:** [B11](USER-STORY-FLOWS-RB03.md#flow-b11) 명시 임시저장 / [B12](USER-STORY-FLOWS-RB03.md#flow-b12) 최초 명시 임시저장 / [B13](USER-STORY-FLOWS-RB03.md#flow-b13) 자동 임시저장
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B16](USER-STORY-FLOWS-RB03.md#flow-b16) 저장에 포함된 자료 참조 처리 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **완료 판단/제약:** 최초 저장은 레슨 식별 성립과 정합하고 DRAFT만 저장한다. 자동저장과 명시저장 결과를 구별하며 LATEST/APPLIED는 불변이다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A11 exact immutable DRAFT_SAVE receipt and optional current_draft; A15 lookup by save_token; A10 current independently; trigger AUTO/EXPLICIT shared effect.

#### US11 · 저장된 편집본 복귀

이전에 저장한 편집 정보를 이어서 작성하고 싶다.

- **화면:** UI02 내 레슨 목록 / UI04 레슨 작성·편집 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 유효 편집본 목록/저장된 편집본 조회 (B-101) / 사용자 · 선택 · 편집 기준 정보 (B-028) / 사용자 · 요청 · 자신의 레슨 목록 조회 (B-007) / 사용자 · 선택 · 레슨 및 저장본 종류 (B-009)
- **정상 흐름 [FE/BE]:** [B10](USER-STORY-FLOWS-RB03.md#flow-b10) 저장된 편집본 복귀
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [B09](USER-STORY-FLOWS-RB03.md#flow-b09) 레슨·저장본 조회 / [B19](USER-STORY-FLOWS-RB03.md#flow-b19) 충돌 해결 후 새 작성 기준 선택
- **완료 판단/제약:** 정확 유효 편집본과 기준을 선택해 복귀하며 이전 전체 이력이나 미저장 로컬 복구를 강제하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A07 DRAFT filter, A10 exact current stored draft and saved base/current latest; no-open basis not invented copy; stale explicit choice only.

#### US12 · 최신본 확정 저장

외부 업무에 사용할 레슨 정보를 명시적으로 확정하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 최신본 확정 저장 (B-022) / 사용자 · 요청 · 저장 결과 확인 (B-026)
- **정상 흐름 [FE/BE]:** [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장 / [B15](USER-STORY-FLOWS-RB03.md#flow-b15) 최초 최신본 확정 저장
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B16](USER-STORY-FLOWS-RB03.md#flow-b16) 저장에 포함된 자료 참조 처리 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **완료 판단/제약:** 선택한 정확 LATEST를 교체하며 승인·외부 실행과는 별개이고 기존 APPLIED 및 수락 입력을 변경하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A12 CREATE/FROM_DRAFT/UPDATE_CONTENT exact explicit latest commit, no forced intermediate draft or auto discard; changed/no-change receipt vs A09 current; external approval separate.

#### US13 · 편집본 삭제

사용하지 않을 작성 중 정보를 제거하고 싶다.

- **화면:** UI03 레슨 상세 / UI04 레슨 작성·편집
- **사용자 행동 [FE]:** 사용자 · 요청 · 편집본 삭제 (B-031)
- **정상 흐름 [FE/BE]:** [B20](USER-STORY-FLOWS-RB03.md#flow-b20) 편집본 삭제
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌
- **완료 판단/제약:** 정확 DRAFT만 논리 삭제하며 LATEST/APPLIED 및 레슨 자체를 보존한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A13 exact DRAFT_DISCARD and A15 prior receipt; A10 current independent; protect new draft and other copies/lesson/material refs.

#### US14 · 저장 충돌 및 결과 불명 해결

저장 오류가 발생하거나 결과가 불명일 때 기존 정보를 잃지 않고 확인하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI02 내 레슨 목록 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 저장 결과 확인 (B-026) / 사용자 · 선택 · 편집 기준 정보 (B-028) / 사용자 · 요청 · 편집본 임시저장 (B-018) / 사용자 · 요청 · 최신본 확정 저장 (B-022)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회 / [B19](USER-STORY-FLOWS-RB03.md#flow-b19) 충돌 해결 후 새 작성 기준 선택
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B11](USER-STORY-FLOWS-RB03.md#flow-b11) 명시 임시저장 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용
- **완료 판단/제약:** 정확 명령과 현재 값/변경 기준을 확인하고 동일 명령의 중복 쓰기를 막는다. 새 저장은 새 명시 요청·검증으로만 수행한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A11/A12/A13 exact receipts, A15 current command result vs A09/A10 current copies; known rejection/failure/no-effect/unknown distinct; explicit new basis after actual conflict, newer unsaved input protected; OV07 HOLD.

## 4. 업무 선택·정보 준비

**이용 상황:** 등록할 플랫폼 및 업무를 고르고 부족한 정보를 보완하는 경우

### 정상적인 상황 (Golden Path)

강사는 지원 업무를 확인하고 대상과 목적을 개별 또는 일괄 선택한다. 시스템은 최신본 또는 정확 목적에 필요한 자료로 플랫폼별 준비를 수행한다. 강사는 부족한 정보/제약을 보완하고, 필요한 경우 원본에 명시 저장하거나 새 준비를 요청한다.

### 비정상적인 상황 (Error → 예외처리)

미지원·조건 불명 → 안내/제외/보류. 가격/시간/필수 정보 오류 → 해당 입력 위치와 근거 표시. 예: 월 4회, 60분, 총 20만원을 유지하고 회당 5만원은 파생값. 자동으로 원본을 덮어쓰지 않음.

### 세부 사용자 스토리

#### US15 · 플랫폼 지원 업무 확인

어떤 플랫폼에서 어떤 레슨 업무가 가능하고 어떤 제약이 있는지 알고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 플랫폼별 제공 업무와 제약 조회 (C-001) / 사용자 · 요청 · 대행 불가 또는 직접 절차의 사용자 가이드 (N23)
- **정상 흐름 [FE/BE/D/ML]:** [C01](USER-STORY-FLOWS-RB03.md#flow-c01) 지원 업무와 제약 확인 / [C06](USER-STORY-FLOWS-RB03.md#flow-c06) 레슨 등록 선행 조건 안내
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C04](USER-STORY-FLOWS-RB03.md#flow-c04) 사용자 제외 후 미수락 후보 준비 종료 / [J18](USER-STORY-FLOWS-RB03.md#flow-j18) 대행 불가 직접 절차 가이드 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **관련 흐름 재사용:** [J18](USER-STORY-FLOWS-RB03.md#flow-j18) 대행 불가 직접 절차 가이드
- **완료 판단/제약:** 관련 목표·지원/허용·선행 조건 및 미확인을 구별 제공하고 불가능한 대행을 성공으로 표시하지 않는다.

#### US16 · 개별·일괄 업무 선택

여러 플랫폼과 외부 대상 중 원하는 업무만 선택해 준비하고 싶다.

- **화면:** UI02 내 레슨 목록 / UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI04 레슨 작성·편집 / UI07 업무 진행·결과 상세 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 제거 · 준비할 업무 후보 (C-012) / 사용자 · 변경 · 실행 전 업무 선택 집합 (C-008) / 사용자 · 요청 · 플랫폼별 제공 업무와 제약 조회 (C-001)
- **정상 흐름 [FE/BE/D/ML]:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택
- **Case (조건·반복·별도 경로):** [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경
- **Error → 예외처리:** [C04](USER-STORY-FLOWS-RB03.md#flow-c04) 사용자 제외 후 미수락 후보 준비 종료 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료 / [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [J18](USER-STORY-FLOWS-RB03.md#flow-j18) 대행 불가 직접 절차 가이드 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경
- **관련 흐름 재사용:** [C01](USER-STORY-FLOWS-RB03.md#flow-c01) 지원 업무와 제약 확인 / [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [F04](USER-STORY-FLOWS-RB03.md#flow-f04) 기존 등록물과 중복 위험 확인
- **완료 판단/제약:** 대상·목표별 준비 단위가 성립하고 미수락 후보 제외·변경·준비 종료를 구별한다. 수락 결과는 생성하지 않는다.

#### US17 · 플랫폼별 정보 준비

동일 레슨을 반복 입력하지 않도록 필요한 정보를 자동 구성·변환·검증하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI08 설정·연결 관리 / UI07 업무 진행·결과 상세 / UI04 레슨 작성·편집
- **사용자 행동 [FE]:** 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 요청 · 최신본 확정 저장 (B-022)
- **정상 흐름 [FE/BE/D/ML]:** [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [D04](USER-STORY-FLOWS-RB03.md#flow-d04) 플랫폼 표현·자료 변환 / [D05](USER-STORY-FLOWS-RB03.md#flow-d05) 검증 규칙 근거 확인 / [D06](USER-STORY-FLOWS-RB03.md#flow-d06) 검증의 정보별 특수화 / [D08](USER-STORY-FLOWS-RB03.md#flow-d08) 의미 보존 자동 보완
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회 / [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장
- **완료 판단/제약:** 정보 필요 업무는 확정 LATEST 기준으로 정확 필드/자료 및 출처를 구성하고 의미 보존 변환과 규칙 검증을 수행한다. 저장본 자체는 불변이다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US19 · 부족 정보와 제약 보완

플랫폼별 요구 사항이 충족되지 않을 때 필요한 정보를 제공하거나 허용된 대안을 선택하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록
- **사용자 행동 [FE]:** 사용자 · 제공 · 필요한 보완 정보 (D-015) / 사용자 · 선택 · 제약 충돌 해결안 (D-018) / 사용자 · 거절 · 보완 또는 대체 조건 (D-019) / 사용자 · 제거 · 준비할 업무 후보 (C-012)
- **정상 흐름 [FE/BE/D/ML]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [D10](USER-STORY-FLOWS-RB03.md#flow-d10) 사용자 대안 거절로 준비 제한 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **관련 흐름 재사용:** [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [C04](USER-STORY-FLOWS-RB03.md#flow-c04) 사용자 제외 후 미수락 후보 준비 종료 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **완료 판단/제약:** 정확 부족 항목·사유·대안을 확인하고 선택값을 재검증한다. 해결 불가/거절은 영향 목표만 준비 차단한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US20 · 보완 정보 재사용

이번 업무에서 보완한 정보를 필요하면 내부 레슨에 저장하고 싶다.

- **화면:** UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 선택 · 보완값의 내부 저장 범위 (D-021) / 사용자 · 요청 · 편집본 임시저장 (B-018) / 사용자 · 요청 · 최신본 확정 저장 (B-022) / 사용자 · 요청 · 저장 결과 확인 (B-026)
- **정상 흐름 [FE/BE/D/ML]:** [D11](USER-STORY-FLOWS-RB03.md#flow-d11) 보완 정보 재사용 선택·저장
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **관련 흐름 재사용:** [B11](USER-STORY-FLOWS-RB03.md#flow-b11) 명시 임시저장 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장 / [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회
- **완료 판단/제약:** 업무에만 사용하거나 명시 선택한 DRAFT/LATEST에 저장하며 타 범위 자동 변경 금지. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US21 · 정보 준비 다시 요청

준비에 실패하거나 조건이 달라졌을 때 새 기준으로 다시 준비하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI08 설정·연결 관리 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 실패한 정보 준비의 재수행 (N04) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** [D12](USER-STORY-FLOWS-RB03.md#flow-d12) 준비 실패 후 새 준비
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비
- **완료 판단/제약:** 정확 새 준비 요청과 검증, 종료된 외부 실행의 재개가 아님. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

## 5. 외부 인증 및 접근

**이용 상황:** 플랫폼 로그인과 계정 연결 및 접근 철회를 하는 경우

### 정상적인 상황 (Golden Path)

강사는 필요한 플랫폼 인증을 직접 수행하고 계정 연결 여부를 확인한다. 시스템은 정확 계정/접근/권한/세대를 확인한다. 강사는 필요하면 외부 접근을 철회한다. 시스템은 접근 차단과 실제 폐기 결과를 별개로 확인한다.

### 비정상적인 상황 (Error → 예외처리)

인증 실패·만료·계정 불일치 → 실행 차단, 직접 재인증 안내. SNS 상태 공유는 명시 동의 및 플랫폼 허용·안전 조건 전 HOLD. 폐기 불명은 접근 차단 유지.

### 세부 사용자 스토리

#### US22 · 외부 플랫폼 인증 및 권한 확인

필요한 플랫폼 업무를 수행할 수 있도록 내 외부 계정으로 안전하게 인증하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI08 설정·연결 관리 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 수행 · 외부 플랫폼 인증 (E-003) / 사용자 · 수행 · 추가 외부 본인인증 (E-005) / 사용자 · 선택 · 외부 계정 (E-012) / 사용자 · 확인 · 인증된 외부 계정 (N07) / 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013)
- **정상 흐름 [FE/BE]:** [E01](USER-STORY-FLOWS-RB03.md#flow-e01) 외부 인증 필요 여부 판정 / [E02](USER-STORY-FLOWS-RB03.md#flow-e02) 사용자 직접 외부 인증 (외부 조건부/HOLD) / [E04](USER-STORY-FLOWS-RB03.md#flow-e04) 업무용 임시 세션과 계정 확인 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** [E03](USER-STORY-FLOWS-RB03.md#flow-e03) 추가 인증 (외부 조건부/HOLD)
- **Error → 예외처리:** [E05](USER-STORY-FLOWS-RB03.md#flow-e05) 잘못된 계정 선택·확인 / [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단 / [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [E03](USER-STORY-FLOWS-RB03.md#flow-e03) 추가 인증 (외부 조건부/HOLD)
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [K10](USER-STORY-FLOWS-RB03.md#flow-k10) 외부 세션 폐기
- **완료 판단/제약:** 공개 무인증 조회와 인증 필요 경로를 구별하고 실제 임시 세션·정확 계정·권한을 확인한다. 불충족/불명은 효과 차단, 비밀 보존 금지. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / W03 exact auth-only or current prestart work-goal; public allowed read no auth row. Direct auth/extra challenge, independent actual session/account/permission; current view vs receipt vs fresh grant; A15 exact lookup; no SNS activation.

#### US23 · 외부 계정 연결 및 조회

내 외부 계정의 연결 정보를 확인하고 필요한 계정을 연결하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 외부 계정 연결 (E-014) / 사용자 · 요청 · 외부 계정 연결 조회 (E-018)
- **정상 흐름 [FE/BE]:** [E09](USER-STORY-FLOWS-RB03.md#flow-e09) 외부 계정 연결 (외부 조건부/HOLD) / [E10](USER-STORY-FLOWS-RB03.md#flow-e10) 내부 외부 계정 연결 목록 조회
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [E05](USER-STORY-FLOWS-RB03.md#flow-e05) 잘못된 계정 선택·확인 / [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단
- **관련 흐름 재사용:** [E04](USER-STORY-FLOWS-RB03.md#flow-e04) 업무용 임시 세션과 계정 확인 (외부 조건부/HOLD) / [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증
- **완료 판단/제약:** 명시적 연결과 인증 세션을 구별하고 정확 계정 관계만 관리한다. 조회만으로 외부 로그인 또는 연결 성립을 강제하지 않는다. / A19 stored link/current scope access independent, A20 explicit verified canonical relation; A15 prior receipt; no login or target relation inferred.

#### US48 · 외부 접근 철회 및 세션 폐기

업무 종료 또는 권한 철회 후 내 외부 인증 자료가 안전하게 정리되기를 원한다.

- **화면:** UI07 업무 진행·결과 상세 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 업무용 외부 접근 권한 철회 (N17)
- **정상 흐름 [FE/BE]:** [K09](USER-STORY-FLOWS-RB03.md#flow-k09) 외부 접근 권한 철회 요청 / [K10](USER-STORY-FLOWS-RB03.md#flow-k10) 외부 세션 폐기 / [K11](USER-STORY-FLOWS-RB03.md#flow-k11) 외부 서버측 권한 철회 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 정확 세션을 사용 불가로 만든 뒤 실제 비밀 폐기를 확인한다. 외부 서버 철회는 공식 허용 경로만, 사용 차단만으로 폐기 성공 처리 금지. U13 revoke receipt fence only, W03 current cleanup and separate official provider revoke HOLD. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) /  W03 STATUS stored-only, no new grant, independent identity proof.

## 6. 외부 등록물 찾기·연결·가져오기

**이용 상황:** 이미 외부에 등록한 상품 또는 글을 관리하려는 경우

### 정상적인 상황 (Golden Path)

강사는 대상 탐색을 요청하고 실제 대상을 선택한다. 시스템은 정확 계정/대상/권한과 후보 여부를 확인한다. 강사는 필요에 따라 레슨과 연결하거나 확인된 외부 정보를 가져와 명시 저장한다. 연결 자체가 가져오기나 외부 쓰기를 뜻하지 않는다.

### 비정상적인 상황 (Error → 예외처리)

후보/조회 불가/관리 권한 불명 → 기존 등록물이 없다고 추정하지 않으며 연결/가져오기를 확정하지 않음. 동일 레슨의 다른 등록 대상과 공유 영향 분리.

### 세부 사용자 스토리

#### US24 · 기존 외부 등록물 탐색·식별

이미 등록한 상품을 중복 생성하지 않고 정확한 등록물을 찾고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI03 레슨 상세 / UI08 설정·연결 관리 / UI04 레슨 작성·편집
- **사용자 행동 [FE]:** 사용자 · 요청 · 외부 등록물 목록 조회 (F-001) / 사용자 · 선택 · 기존 외부 등록물 후보 (F-005) / 사용자 · 제공 · 외부 등록물 식별 단서 (F-006) / 사용자 · 확인 · 관리할 외부 대상 (F-013) / 사용자 · 제공 · 필요한 외부 대상 권한 확인 근거 (N09) / 사용자 · 거절 · 잘못 식별된 외부 대상 (N08)
- **정상 흐름 [FE/BE]:** [F01](USER-STORY-FLOWS-RB03.md#flow-f01) 기존 외부 목록 탐색 (외부 조건부/HOLD) / [F02](USER-STORY-FLOWS-RB03.md#flow-f02) 기존 대상 선택 및 상세 확인 (외부 조건부/HOLD) / [F03](USER-STORY-FLOWS-RB03.md#flow-f03) 직접 대상 단서로 확인 (외부 조건부/HOLD) / [F04](USER-STORY-FLOWS-RB03.md#flow-f04) 기존 등록물과 중복 위험 확인
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [F05](USER-STORY-FLOWS-RB03.md#flow-f05) 대상 식별 불충분 보완 / [F06](USER-STORY-FLOWS-RB03.md#flow-f06) 외부 대상 권한 증거 보완 (외부 조건부/HOLD) / [F07](USER-STORY-FLOWS-RB03.md#flow-f07) 잘못된 후보 제외 / [E05](USER-STORY-FLOWS-RB03.md#flow-e05) 잘못된 계정 선택·확인 / [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내
- **관련 흐름 재사용:** [E01](USER-STORY-FLOWS-RB03.md#flow-e01) 외부 인증 필요 여부 판정 / [E04](USER-STORY-FLOWS-RB03.md#flow-e04) 업무용 임시 세션과 계정 확인 (외부 조건부/HOLD) / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내
- **완료 판단/제약:** 목록/직접 단서를 정확 대상과 권한 근거로 확인한다. 유사 제목 또는 사용자 진술만으로 대상/권한을 확정하지 않는다. / A22 list/detail by collection/locator/known target/scoped candidate_ref; identity/permission/coverage separate; public allowed no fake account/work; explicit candidate selection W02, no mandatory link.

#### US25 · 외부 등록물 관리 연결

찾은 기존 등록물을 내부 레슨과 연결해 관리하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI08 설정·연결 관리 / UI04 레슨 작성·편집
- **사용자 행동 [FE]:** 사용자 · 요청 · 레슨과 외부 등록물 연결 (F-014) / 사용자 · 선택 · 기존 외부 등록물 후보 (F-005) / 사용자 · 제공 · 외부 등록물 식별 단서 (F-006)
- **정상 흐름 [FE/BE]:** [F08](USER-STORY-FLOWS-RB03.md#flow-f08) 레슨과 기존 외부 등록물 연결 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [F09](USER-STORY-FLOWS-RB03.md#flow-f09) 관리 연결 거부 / [F05](USER-STORY-FLOWS-RB03.md#flow-f05) 대상 식별 불충분 보완 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내
- **관련 흐름 재사용:** [F02](USER-STORY-FLOWS-RB03.md#flow-f02) 기존 대상 선택 및 상세 확인 (외부 조건부/HOLD) / [F03](USER-STORY-FLOWS-RB03.md#flow-f03) 직접 대상 단서로 확인 (외부 조건부/HOLD) / [F04](USER-STORY-FLOWS-RB03.md#flow-f04) 기존 등록물과 중복 위험 확인
- **완료 판단/제약:** 명시적 정확 레슨-외부 대상 연결을 검증해 성립시키며 외부 변경 및 반영값 확인과 독립이다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A23 exact verified managed target and explicit scope, exclusive/shared relation and current impact guard; A15 prior receipt/A18 current relation even no APPLIED; no external change.

#### US26 · 외부 정보 가져오기

이미 등록된 레슨 정보를 다시 입력하지 않고 내부 레슨 작성·보완에 활용하고 싶다.

- **화면:** UI03 레슨 상세 / UI04 레슨 작성·편집 / UI05 외부 업무 준비 공간 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 외부 정보 기반 신규 레슨 작성 (F-018) / 사용자 · 확인 · 가져온 레슨 정보 (F-021) / 사용자 · 요청 · 외부 정보 기반 기존 레슨 보완 (F-019) / 사용자 · 선택 · 기존 외부 등록물 후보 (F-005) / 사용자 · 제공 · 외부 등록물 식별 단서 (F-006) / 사용자 · 변경 · 신규 레슨 정보 (B-001) / 사용자 · 요청 · 최신본 확정 저장 (B-022)
- **정상 흐름 [FE/BE]:** [F10](USER-STORY-FLOWS-RB03.md#flow-f10) 외부 정보로 새 레슨 작성 / [F11](USER-STORY-FLOWS-RB03.md#flow-f11) 외부 정보로 기존 레슨 보완
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [B17](USER-STORY-FLOWS-RB03.md#flow-b17) 저장 검증 실패·충돌 / [B18](USER-STORY-FLOWS-RB03.md#flow-b18) 저장 결과 불명·동일 명령 재조회 / [F05](USER-STORY-FLOWS-RB03.md#flow-f05) 대상 식별 불충분 보완 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내
- **관련 흐름 재사용:** [F02](USER-STORY-FLOWS-RB03.md#flow-f02) 기존 대상 선택 및 상세 확인 (외부 조건부/HOLD) / [F03](USER-STORY-FLOWS-RB03.md#flow-f03) 직접 대상 단서로 확인 (외부 조건부/HOLD) / [B01](USER-STORY-FLOWS-RB03.md#flow-b01) 새 레슨 작성 및 입력 반영 / [B14](USER-STORY-FLOWS-RB03.md#flow-b14) 최신본 명시 확정 저장 / [B15](USER-STORY-FLOWS-RB03.md#flow-b15) 최초 최신본 확정 저장
- **완료 판단/제약:** 확인된 출처와 명시 선택 필드만 편집 문맥에 적용한다. 최신본 저장은 별도, 외부 대상 변경 없음. / A22/W05 qualified PRESENT exactly one typed import value and source; explicit selected local editor fields, then A11/A12 separately (no forced DRAFT); no implicit link, APPLIED or external change.

## 7. 검토·승인·업무 수락

**이용 상황:** 준비된 정보 및 영향을 검토하고 등록을 요청하는 경우

### 정상적인 상황 (Golden Path)

강사는 미리보기 설정을 이용하고 정확 적용 예정 값·대상·영향을 검토한다. 강사는 정보 및 실행 범위를 명시 승인하여 개별/일괄 업무를 요청한다. 시스템은 현재 검증 조건을 확인해 수락된 범위만 고정한다.

### 비정상적인 상황 (Error → 예외처리)

승인 거절/조건 변경/수락 불명 → 수락 전 변경 범위 재검토 또는 기존 명령 조회. 수락 0개는 완료 아님. 같은 키와 내용은 기존 결과, 다른 내용은 충돌.

### 세부 사용자 스토리

#### US27 · 미리보기 이용 설정

필요에 따라 별도 미리보기 표시 여부를 정하고 싶다.

- **화면:** UI08 설정·연결 관리 / UI05 외부 업무 준비 공간
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 이용 설정 조회 (N26) / 사용자 · 요청 · 미리보기 표시 설정 변경 (A-019) / 사용자 · 확인 · 적용 예정 정보 및 변경 영향 (G-006)
- **정상 흐름 [FE/BE]:** [A09](USER-STORY-FLOWS-RB03.md#flow-a09) 미리보기 이용 설정 조회 / [A10](USER-STORY-FLOWS-RB03.md#flow-a10) 미리보기 이용 설정 변경
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증 / [G02](USER-STORY-FLOWS-RB03.md#flow-g02) 예상 미리보기 제공
- **완료 판단/제약:** 정확 계정 설정 조회·변경과 저장 결과를 제공하며 필요한 명시 승인은 생략하지 않는다. / A05 current effective value; A06 exact ACCOUNT_SETTINGS_UPDATE receipt; A15 same command result; W05/W04 review and approval still mandatory.

#### US28 · 적용 예정 정보와 영향 확인

외부에 반영될 정보와 기존 정보의 차이 및 영향을 확인하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 확인 · 적용 예정 정보 및 변경 영향 (G-006)
- **정상 흐름 [FE/BE]:** [G01](USER-STORY-FLOWS-RB03.md#flow-g01) 변경 전후 정보 비교 / [G02](USER-STORY-FLOWS-RB03.md#flow-g02) 예상 미리보기 제공 / [G03](USER-STORY-FLOWS-RB03.md#flow-g03) 공식 미리보기 제공 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [I13](USER-STORY-FLOWS-RB03.md#flow-i13) 최신본과 반영본 비교
- **완료 판단/제약:** 예상 표현과 실제 외부 변경 없는 공식 미리보기를 구별한다. 변경·승인·실행은 자동 발생하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US29 · 정보·실행 범위 승인

원하는 정보와 대상·효과·공유 영향만 승인하고 필요하면 수락 전에 수정하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세 / UI03 레슨 상세 / UI02 내 레슨 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010) / 사용자 · 거절 · 최종 정보 또는 실행 범위 (G-011) / 사용자 · 요청 · 승인 전 정보 변경 (G-007) / 사용자 · 승인 · 재준비된 실행 정보와 범위 (G-020) / 사용자 · 요청 · 실패한 정보 준비의 재수행 (N04) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013)
- **정상 흐름 [FE/BE]:** [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G05](USER-STORY-FLOWS-RB03.md#flow-g05) 파괴적 또는 공유 효과 승인 검증
- **Case (조건·반복·별도 경로):** [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인
- **Error → 예외처리:** [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [C04](USER-STORY-FLOWS-RB03.md#flow-c04) 사용자 제외 후 미수락 후보 준비 종료 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [D12](USER-STORY-FLOWS-RB03.md#flow-d12) 준비 실패 후 새 준비 / [G01](USER-STORY-FLOWS-RB03.md#flow-g01) 변경 전후 정보 비교
- **완료 판단/제약:** 정보가 필요한 효과에만 정보 승인, 변경에는 정확 범위 승인. 실질 변경 시 재검증·재승인하고 수락 이후 고정값을 교체하지 않는다.

#### US30 · 개별·일괄 업무 실행 요청 및 수락 확인

준비하고 승인한 업무를 한 번에 요청하고 중복 실행을 피하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 선택 업무의 실행 (G-101) / 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010)
- **정상 흐름 [FE/BE]:** [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작
- **Case (조건·반복·별도 경로):** [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달
- **Error → 예외처리:** [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **관련 흐름 재사용:** [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G05](USER-STORY-FLOWS-RB03.md#flow-g05) 파괴적 또는 공유 효과 승인 검증 / [G06](USER-STORY-FLOWS-RB03.md#flow-g06) 순수 조회 요청 검증 / [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **완료 판단/제약:** 명시 요청의 필요한 검증 후 정확 개별 목표만 수락한다. 동일 명령 결과 재사용/충돌 거부, 고정 근거 및 실행 단위 초기화, 시작 직전 조건 재검증. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / W04/A15 immutable decision, W05 current status independent.

## 8. 신규·추가 등록

**이용 상황:** 처음 또는 저장한 레슨을 다른 플랫폼에 등록하는 경우

### 정상적인 상황 (Golden Path)

강사는 정확 신규 등록 목표를 선택하고 준비·인증·승인 경로를 이용한다. 시스템은 수락된 목표의 허용 효과만 처리하며, 실제 신규 대상 및 해당 제출/게시 결과를 독립 확인한다. 추가 등록은 동일 원본을 재사용한다.

### 비정상적인 상황 (Error → 예외처리)

실제 플랫폼 업무/권한 확인 전 HOLD. 중복 위험, 접수 불명, 부분 성공 → 기존 확인 사실 유지·정확 후속 조회. 접수와 심사 승인·공개 구별. 기존 외부 초안 제출은 신규 생성과 별개.

### 세부 사용자 스토리

#### US31 · 신규 외부 레슨 등록 대행

승인한 레슨을 선택 플랫폼에 새로 등록하도록 요청해 반복 등록을 줄이고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010) / 사용자 · 요청 · 선택 업무의 실행 (G-101) / 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 (H-013) / 사용자 · 확인 · 개별 및 일괄 업무 결과 (J-007)
- **정상 흐름 [FE/BE]:** [H02](USER-STORY-FLOWS-RB03.md#flow-h02) 외부 정보 입력·자료 첨부 (외부 조건부/HOLD) / [H03](USER-STORY-FLOWS-RB03.md#flow-h03) 외부 신규 대상 생성 요청 (외부 조건부/HOLD) / [H04](USER-STORY-FLOWS-RB03.md#flow-h04) 서비스·분야 관계 추가 요청 (외부 조건부/HOLD) / [H05](USER-STORY-FLOWS-RB03.md#flow-h05) 외부 정보 저장 요청 (외부 조건부/HOLD) / [H06](USER-STORY-FLOWS-RB03.md#flow-h06) 외부 심사 제출 요청 (외부 조건부/HOLD) / [H07](USER-STORY-FLOWS-RB03.md#flow-h07) 외부 게시 공개 요청 (외부 조건부/HOLD) / [X01](USER-STORY-FLOWS-RB03.md#flow-x01) 플랫폼 요청 수락 여부 판단 (외부 조건부/HOLD) / [X02](USER-STORY-FLOWS-RB03.md#flow-x02) 플랫폼 실제 신규 생성 (외부 조건부/HOLD) / [X03](USER-STORY-FLOWS-RB03.md#flow-x03) 플랫폼 실제 관계 추가 (외부 조건부/HOLD) / [X04](USER-STORY-FLOWS-RB03.md#flow-x04) 플랫폼 실제 저장 (외부 조건부/HOLD) / [X05](USER-STORY-FLOWS-RB03.md#flow-x05) 플랫폼 실제 제출 및 심사 대기 (외부 조건부/HOLD) / [X08](USER-STORY-FLOWS-RB03.md#flow-x08) 플랫폼 공개 또는 운영 상태 변화 (외부 조건부/HOLD) / [X12](USER-STORY-FLOWS-RB03.md#flow-x12) 플랫폼 처리 응답 (외부 조건부/HOLD) / [X15](USER-STORY-FLOWS-RB03.md#flow-x15) 플랫폼 실제 첨부 (외부 조건부/HOLD) / [I09](USER-STORY-FLOWS-RB03.md#flow-i09) 신규 확인 외부 대상의 관리 연결 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록 / [J07](USER-STORY-FLOWS-RB03.md#flow-j07) 문제 분류 및 사용자 조치 안내 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [H10](USER-STORY-FLOWS-RB03.md#flow-h10) 사용자 필수 직접 수행 (외부 조건부/HOLD) / [H13](USER-STORY-FLOWS-RB03.md#flow-h13) 실행 응답 확보 (외부 조건부/HOLD) / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [H15](USER-STORY-FLOWS-RB03.md#flow-h15) 결과 확인 단계 전환 / [I06](USER-STORY-FLOWS-RB03.md#flow-i06) 승인값과 관측값 비교 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [I08](USER-STORY-FLOWS-RB03.md#flow-i08) 생성·노출 갱신·삭제 인과 변형 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정 / [J04](USER-STORY-FLOWS-RB03.md#flow-j04) 개별·일괄 결과 제공
- **완료 판단/제약:** 정확 승인 효과만 수행한다. 신규 생성과 관계 추가, 저장·제출·공개는 플랫폼 목표별로 구별하며 신규 대상 대응 근거를 포함해 완료 판정한다.

## 9. 기존 등록 수정·갱신

**이용 상황:** 기존 상품·공고의 내용을 수정하거나 갱신하는 경우

### 정상적인 상황 (Golden Path)

강사는 기존 정확 대상을 선택하고 변경 또는 갱신 목적을 준비·검토한다. 시스템은 현재 지원·권한·승인 효과에 따라 동일 대상만 처리한다. 내용 없는 갱신은 필요한 정보만 요구한다.

### 비정상적인 상황 (Error → 예외처리)

실제 지원/전후 노출 효과 미확인 → HOLD. 수정·갱신을 신규 복제·삭제 후 재등록으로 대체하지 않음. 뮬 노출 갱신도 검증 전 독립 효과 확정 금지.

### 세부 사용자 스토리

#### US32 · 외부 레슨 정보 수정·노출 갱신

등록된 레슨의 필요한 정보나 노출만 변경하도록 요청하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010) / 사용자 · 요청 · 선택 업무의 실행 (G-101) / 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 (H-013)
- **정상 흐름 [FE/BE]:** [H08](USER-STORY-FLOWS-RB03.md#flow-h08) 동일 외부 게시물 갱신 요청 (외부 조건부/HOLD) / [X09](USER-STORY-FLOWS-RB03.md#flow-x09) 플랫폼 실제 동일 게시물 갱신 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [H02](USER-STORY-FLOWS-RB03.md#flow-h02) 외부 정보 입력·자료 첨부 (외부 조건부/HOLD) / [H05](USER-STORY-FLOWS-RB03.md#flow-h05) 외부 정보 저장 요청 (외부 조건부/HOLD) / [H06](USER-STORY-FLOWS-RB03.md#flow-h06) 외부 심사 제출 요청 (외부 조건부/HOLD) / [H10](USER-STORY-FLOWS-RB03.md#flow-h10) 사용자 필수 직접 수행 (외부 조건부/HOLD) / [X01](USER-STORY-FLOWS-RB03.md#flow-x01) 플랫폼 요청 수락 여부 판단 (외부 조건부/HOLD) / [X04](USER-STORY-FLOWS-RB03.md#flow-x04) 플랫폼 실제 저장 (외부 조건부/HOLD) / [X05](USER-STORY-FLOWS-RB03.md#flow-x05) 플랫폼 실제 제출 및 심사 대기 (외부 조건부/HOLD) / [X08](USER-STORY-FLOWS-RB03.md#flow-x08) 플랫폼 공개 또는 운영 상태 변화 (외부 조건부/HOLD) / [X12](USER-STORY-FLOWS-RB03.md#flow-x12) 플랫폼 처리 응답 (외부 조건부/HOLD) / [I06](USER-STORY-FLOWS-RB03.md#flow-i06) 승인값과 관측값 비교 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [I08](USER-STORY-FLOWS-RB03.md#flow-i08) 생성·노출 갱신·삭제 인과 변형 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 저장/재제출/공개 반영/동일 게시물 노출 갱신을 정확 목표별로 구별하고 관련 없는 대상 및 신규 생성은 금지한다.

## 10. 외부 등록물 삭제

**이용 상황:** 기존 외부 상품이나 게시물을 삭제하려는 경우

### 정상적인 상황 (Golden Path)

강사는 정확 외부 대상의 삭제 영향과 범위를 확인하고 명시 승인한다. 시스템은 허용된 삭제 효과만 수락·시도하며, 정확 대상의 독립 확인 결과를 제공한다.

### 비정상적인 상황 (Error → 예외처리)

대상/공유 영향/허용 불명 → 삭제 차단. 검색 미노출·필드 누락은 실제 삭제 근거가 아님. 내부 레슨 관리 종료 및 물리 파기와 구별.

### 세부 사용자 스토리

#### US33 · 외부 레슨 삭제 대행

더 이상 제공하지 않을 정확 외부 등록물을 삭제하도록 요청하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI02 내 레슨 목록 / UI06 외부 업무 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010) / 사용자 · 요청 · 선택 업무의 실행 (G-101) / 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 (H-013)
- **정상 흐름 [FE/BE]:** [H09](USER-STORY-FLOWS-RB03.md#flow-h09) 외부 삭제 요청 (외부 조건부/HOLD) / [X10](USER-STORY-FLOWS-RB03.md#flow-x10) 플랫폼 실제 삭제 (외부 조건부/HOLD) / [I11](USER-STORY-FLOWS-RB03.md#flow-i11) 대상별 반영 정보 관리 종료
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G05](USER-STORY-FLOWS-RB03.md#flow-g05) 파괴적 또는 공유 효과 승인 검증 / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [H10](USER-STORY-FLOWS-RB03.md#flow-h10) 사용자 필수 직접 수행 (외부 조건부/HOLD) / [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [I08](USER-STORY-FLOWS-RB03.md#flow-i08) 생성·노출 갱신·삭제 인과 변형 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 삭제 효과 명시 승인 후 정확 대상의 실제 삭제/부재와 업무 인과를 확인한다. 내부 레슨·관리 관계·다른 반영 범위를 자동 삭제하지 않는다.

## 11. 조회·결과·운영 기록

**이용 상황:** 등록 상태 및 업무 결과를 확인하는 경우

### 정상적인 상황 (Golden Path)

강사는 저장된 진행·결과·반영값·이력을 확인한다. 필요한 경우 정확 대상에 대한 명시 조회를 요청한다. 시스템은 읽기 업무를 변경 업무와 분리하고, 실제 확인된 범위와 근거를 제공한다.

### 비정상적인 상황 (Error → 예외처리)

조회 실패·관측 불명·부분 효과 → 미확인 유지, 현재 값과 과거 근거 구별. 저장 조회만으로 외부 조회를 자동 실행하지 않음. 접수/심사/공개/운영 독립.

### 세부 사용자 스토리

#### US34 · 외부 등록물 정보 조회

선택한 외부 상품의 요청 정보와 현재 상태를 확인하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI06 외부 업무 목록
- **사용자 행동 [FE]:** 사용자 · 요청 · 외부 등록물 또는 업무 효과의 요청 정보 조회 (I-001) / 사용자 · 요청 · 선택 업무의 실행 (G-101)
- **정상 흐름 [FE/BE]:** [G06](USER-STORY-FLOWS-RB03.md#flow-g06) 순수 조회 요청 검증 / [I01](USER-STORY-FLOWS-RB03.md#flow-i01) 외부 사실 조회 요청과 범위 구성 / [I02](USER-STORY-FLOWS-RB03.md#flow-i02) 정확 외부 조회 수행 (외부 조건부/HOLD) / [I03](USER-STORY-FLOWS-RB03.md#flow-i03) 공개 범위 조회 (외부 조건부/HOLD) / [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I05](USER-STORY-FLOWS-RB03.md#flow-i05) 존재·제출·심사·공개·운영 관측 변형 / [I14](USER-STORY-FLOWS-RB03.md#flow-i14) 조회 범위 완료 및 사용자 결과 제공
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내 / [E05](USER-STORY-FLOWS-RB03.md#flow-e05) 잘못된 계정 선택·확인 / [E06](USER-STORY-FLOWS-RB03.md#flow-e06) 인증·권한 불가로 효과 차단 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단
- **관련 흐름 재사용:** [E01](USER-STORY-FLOWS-RB03.md#flow-e01) 외부 인증 필요 여부 판정 / [E04](USER-STORY-FLOWS-RB03.md#flow-e04) 업무용 임시 세션과 계정 확인 (외부 조건부/HOLD) / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 명시 조회 목표의 정확 요청/범위 고정 및 수락과 사전 지원 조회를 구별한다. 변경 승인이나 LATEST 없이 허용 조회 가능, 부재/비적용/불명/부분 확인 구분.

#### US37 · 업무 진행 확인

요청한 개별·일괄 업무의 진행과 필요한 조치를 확인하고 싶다.

- **화면:** UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 개별 또는 일괄 업무 진행 정보 조회 (J-001)
- **정상 흐름 [FE/BE]:** [J01](USER-STORY-FLOWS-RB03.md#flow-j01) 업무 진행 조회
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증 / [J02](USER-STORY-FLOWS-RB03.md#flow-j02) 실행·확인·오류 경계 기록
- **완료 판단/제약:** 정확 수락 업무 단계·개별 목표 결과·필요 조치를 구별하며 조회가 외부 실행을 유발하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US38 · 업무 결과 및 확인 근거

실제로 달성된 업무와 그렇지 않은 업무, 확인 근거를 알고 싶다.

- **화면:** UI06 외부 업무 목록 / UI07 업무 진행·결과 상세 / UI05 외부 업무 준비 공간 / UI03 레슨 상세
- **사용자 행동 [FE]:** 사용자 · 확인 · 개별 및 일괄 업무 결과 (J-007) / 사용자 · 확인 · 업무/조회 결과의 증거·확인 시점 (N13) / 사용자 · 접근 · 접근 가능한 외부 결과 참조 (N14)
- **정상 흐름 [FE/BE]:** [H13](USER-STORY-FLOWS-RB03.md#flow-h13) 실행 응답 확보 (외부 조건부/HOLD) / [H15](USER-STORY-FLOWS-RB03.md#flow-h15) 결과 확인 단계 전환 / [X06](USER-STORY-FLOWS-RB03.md#flow-x06) 플랫폼 심사 승인 (외부 조건부/HOLD) / [X07](USER-STORY-FLOWS-RB03.md#flow-x07) 플랫폼 심사 반려 (외부 조건부/HOLD) / [X11](USER-STORY-FLOWS-RB03.md#flow-x11) 플랫폼 거절/오류 (외부 조건부/HOLD) / [I06](USER-STORY-FLOWS-RB03.md#flow-i06) 승인값과 관측값 비교 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [I08](USER-STORY-FLOWS-RB03.md#flow-i08) 생성·노출 갱신·삭제 인과 변형 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정 / [J04](USER-STORY-FLOWS-RB03.md#flow-j04) 개별·일괄 결과 제공 / [J17](USER-STORY-FLOWS-RB03.md#flow-j17) 확인 근거 및 외부 참조 검토
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내 / [J07](USER-STORY-FLOWS-RB03.md#flow-j07) 문제 분류 및 사용자 조치 안내
- **관련 흐름 재사용:** [I02](USER-STORY-FLOWS-RB03.md#flow-i02) 정확 외부 조회 수행 (외부 조건부/HOLD) / [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I05](USER-STORY-FLOWS-RB03.md#flow-i05) 존재·제출·심사·공개·운영 관측 변형 / [J02](USER-STORY-FLOWS-RB03.md#flow-j02) 실행·확인·오류 경계 기록
- **완료 판단/제약:** 응답·시도·실제 효과·완료를 구별하고 정확 목표별 근거에 따라 종료한다. 종료 수락 목표만 집계, 진행·미수락 별도. 심사 등 외부 후속 사건 자동 모니터링 없음. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US39 · 통합 관리 및 반영 정보 확인

플랫폼별 마지막 확인 정보와 최신 레슨의 차이를 한곳에서 확인하고 싶다.

- **화면:** UI02 내 레슨 목록 / UI03 레슨 상세 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 통합 외부 관리 정보 조회 (J-010)
- **정상 흐름 [FE/BE]:** [I10](USER-STORY-FLOWS-RB03.md#flow-i10) 반영본 갱신 / [I13](USER-STORY-FLOWS-RB03.md#flow-i13) 최신본과 반영본 비교 / [J06](USER-STORY-FLOWS-RB03.md#flow-j06) 통합 외부 관리 정보 조회
- **Case (조건·반복·별도 경로):** [I12](USER-STORY-FLOWS-RB03.md#flow-i12) 새 관측과 이전 확인값 비교
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I05](USER-STORY-FLOWS-RB03.md#flow-i05) 존재·제출·심사·공개·운영 관측 변형 / [I11](USER-STORY-FLOWS-RB03.md#flow-i11) 대상별 반영 정보 관리 종료 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내
- **완료 판단/제약:** 독립 확인된 정확 대상별 APPLIED만 갱신하고 오래되거나 상충·불명인 조회는 기존 확인값을 보호한다. 현재 확인 여부/시점 구별. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / A18 managed binding independent of facts; account unlink preserves last confirmation.

#### US40 · 업무 운영 기록 확인

이전 업무의 승인·시도·확인·오류 기록을 조회하고 싶다.

- **화면:** UI03 레슨 상세 / UI07 업무 진행·결과 상세 / UI06 외부 업무 목록
- **사용자 행동 [FE]:** 사용자 · 요청 · 업무 기록 조회 (J-008) / 사용자 · 확인 · 업무/조회 결과의 증거·확인 시점 (N13) / 사용자 · 접근 · 접근 가능한 외부 결과 참조 (N14)
- **정상 흐름 [FE/BE]:** [J02](USER-STORY-FLOWS-RB03.md#flow-j02) 실행·확인·오류 경계 기록 / [J05](USER-STORY-FLOWS-RB03.md#flow-j05) 업무 운영 기록 조회
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [A04](USER-STORY-FLOWS-RB03.md#flow-a04) 자체 접근 범위 검증 / [J17](USER-STORY-FLOWS-RB03.md#flow-j17) 확인 근거 및 외부 참조 검토
- **완료 판단/제약:** 허용된 비민감 업무 근거를 기록·제공하며 과거 전체 레슨 사본 또는 인증 비밀을 요구하지 않는다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

## 12. 추가 업무·직접 수행

**이용 상황:** 기존 외부 초안 제출 등 추가 업무나 직접 안내가 필요한 경우

### 정상적인 상황 (Golden Path)

강사는 지원되는 추가 업무를 선택하고 필요시 직접 수행한다. 시스템은 정확 기존 외부 초안과 상태를 확인하고 필요한 제출만 준비·승인한다. 대행 제한이면 근거 있는 작성안/공식 절차를 안내한다.

### 비정상적인 상황 (Error → 예외처리)

지원·권한·선행 절차 미확인 → HOLD 또는 안내. 신규 생성/불필요 SAVE 자동 추가 금지. 안내 또는 사용자 주장 자체를 실제 완료로 기록하지 않음.

### 세부 사용자 스토리

#### US35 · 등록 관련 추가 외부 업무

등록에 필요한 최초 프로필·대표 지정·공개/활성화·외부 초안·제출 철회 등 관련 절차도 가능한 경우 지원받고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI02 내 레슨 목록 / UI03 레슨 상세 / UI06 외부 업무 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 외부 전문가 프로필 최초 구성 목표 (N22-P) / 사용자 · 선택 · 외부 프로필 대표 서비스 지정 목표 (N22-R) / 사용자 · 선택 · 외부 공개·모집 개시·제공 활성의 별도 목표 (N22-O) / 사용자 · 요청 · 외부 플랫폼 임시저장 (N20-S) / 사용자 · 요청 · 외부 심사 제출 철회 (N21) / 사용자 · 요청 · 외부 플랫폼 초안 조회 (N20-Q) / 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 승인 · 최종 정보 (G-009) / 사용자 · 승인 · 개별 또는 일괄 실행 범위 (G-010) / 사용자 · 요청 · 선택 업무의 실행 (G-101) / 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 (H-013)
- **정상 흐름 [FE/BE]:** [C07](USER-STORY-FLOWS-RB03.md#flow-c07) 최초 프로필 관련 목표 선택 (외부 조건부/HOLD) / [C08](USER-STORY-FLOWS-RB03.md#flow-c08) 대표 서비스 지정 목표 선택 (외부 조건부/HOLD) / [C09](USER-STORY-FLOWS-RB03.md#flow-c09) 공개·모집 개시·제공 활성 선택 (외부 조건부/HOLD) / [C11](USER-STORY-FLOWS-RB03.md#flow-c11) 외부 초안 저장 목표 요청 (외부 조건부/HOLD) / [C12](USER-STORY-FLOWS-RB03.md#flow-c12) 외부 제출 철회 목표 요청 (외부 조건부/HOLD) / [H11](USER-STORY-FLOWS-RB03.md#flow-h11) 수락된 외부 초안 저장 실행 (외부 조건부/HOLD) / [H12](USER-STORY-FLOWS-RB03.md#flow-h12) 수락된 외부 제출 철회 실행 (외부 조건부/HOLD) / [X13](USER-STORY-FLOWS-RB03.md#flow-x13) 플랫폼 실제 제출 철회 (외부 조건부/HOLD) / [X14](USER-STORY-FLOWS-RB03.md#flow-x14) 플랫폼 실제 대표 서비스 지정 (외부 조건부/HOLD) / [X16](USER-STORY-FLOWS-RB03.md#flow-x16) 플랫폼 실제 외부 초안 저장 (외부 조건부/HOLD) / [I17](USER-STORY-FLOWS-RB03.md#flow-i17) 외부 초안 조회 요청 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [D07](USER-STORY-FLOWS-RB03.md#flow-d07) 필수 정보 누락과 확인 요청 / [D09](USER-STORY-FLOWS-RB03.md#flow-d09) 제약 충돌 대안 선택 / [G07](USER-STORY-FLOWS-RB03.md#flow-g07) 승인 거절 또는 변경 요청 / [G08](USER-STORY-FLOWS-RB03.md#flow-g08) 수락 전 승인 기준 변경 및 재승인 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록 / [D13](USER-STORY-FLOWS-RB03.md#flow-d13) 유효 대안 없음의 시스템 차단
- **관련 흐름 재사용:** [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [D01](USER-STORY-FLOWS-RB03.md#flow-d01) 업무 정보 준비 / [G04](USER-STORY-FLOWS-RB03.md#flow-g04) 정보 및 실행 범위 승인 / [G06](USER-STORY-FLOWS-RB03.md#flow-g06) 순수 조회 요청 검증 / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [H03](USER-STORY-FLOWS-RB03.md#flow-h03) 외부 신규 대상 생성 요청 (외부 조건부/HOLD) / [H05](USER-STORY-FLOWS-RB03.md#flow-h05) 외부 정보 저장 요청 (외부 조건부/HOLD) / [H10](USER-STORY-FLOWS-RB03.md#flow-h10) 사용자 필수 직접 수행 (외부 조건부/HOLD) / [X04](USER-STORY-FLOWS-RB03.md#flow-x04) 플랫폼 실제 저장 (외부 조건부/HOLD) / [X08](USER-STORY-FLOWS-RB03.md#flow-x08) 플랫폼 공개 또는 운영 상태 변화 (외부 조건부/HOLD) / [I02](USER-STORY-FLOWS-RB03.md#flow-i02) 정확 외부 조회 수행 (외부 조건부/HOLD) / [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 정확 목적별 효과/조회와 승인·완료 조건을 구별하며 내부 DRAFT/실행 취소와 혼동하지 않는다. 실제 지원 미확인, 임의 수행 금지. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US36 · 필수 사용자 직접 수행

플랫폼이 사용자 직접 조작을 요구할 때 승인한 범위에서 안전하게 직접 수행하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI03 레슨 상세 / UI06 외부 업무 목록
- **사용자 행동 [FE]:** 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 (H-013) / 사용자 · 요청 · 선택 업무의 실행 (G-101)
- **정상 흐름 [FE/BE]:** [H10](USER-STORY-FLOWS-RB03.md#flow-h10) 사용자 필수 직접 수행 (외부 조건부/HOLD)
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록
- **관련 흐름 재사용:** [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락 / [H01](USER-STORY-FLOWS-RB03.md#flow-h01) 수락된 업무 실행 시작 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정
- **완료 판단/제약:** 직접 수행과 자체 시스템 수행은 동일 효과의 대체 경로이며 중복 실행 금지. 인증 입력/업무 효과와 결과 확인은 분리한다. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고) / W04 accepted exact performer, W05 stored committed direct step/guide; external supported route/fence/IF HOLD.

#### US44 · 대행 불가 직접 절차 안내

자동화할 수 없는 업무도 직접 수행할 수 있도록 필요한 안내를 받고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 대행 불가 또는 직접 절차의 사용자 가이드 (N23) / 사용자 · 확인 · 심사 반려 또는 정보 불일치 (J-014)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [J18](USER-STORY-FLOWS-RB03.md#flow-j18) 대행 불가 직접 절차 가이드 / [C04](USER-STORY-FLOWS-RB03.md#flow-c04) 사용자 제외 후 미수락 후보 준비 종료 / [C10](USER-STORY-FLOWS-RB03.md#flow-c10) 준비 불가의 시스템 종료
- **관련 흐름 재사용:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C06](USER-STORY-FLOWS-RB03.md#flow-c06) 레슨 등록 선행 조건 안내 / [J07](USER-STORY-FLOWS-RB03.md#flow-j07) 문제 분류 및 사용자 조치 안내
- **완료 판단/제약:** 정확 불가/보류 이유와 확인된 절차·필요 정보·미확인 범위를 제공한다. 실제 대행 완료나 권한 부여 아님. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

## 13. 오류·후속 업무

**이용 상황:** 실패·결과 불명·부분 성공 또는 종료 후 추가 확인이 필요한 경우

### 정상적인 상황 (Golden Path)

강사는 정확 오류와 미해결 대상을 확인한다. 필요시 기존 결과의 추가 조회나 새로운 후속 업무를 명시 요청한다. 시스템은 원래 목표/효과/근거를 유지하면서 정확한 새 확인 범위를 처리한다.

### 비정상적인 상황 (Error → 예외처리)

자동 외부 재실행 0회. 이미 확정된 목표 결과·종료 시점 변경 금지. 원래 종료 UNKNOWN만 적격 근거로 재판정, 다른 목표의 별도 불명 효과만 관측 개선. 새로운 변경은 별도 요청/승인.

### 세부 사용자 스토리

#### US41 · 업무 오류 및 중복 위험 확인

실행 오류나 반려·불일치가 발생했을 때 영향 범위와 가능한 조치를 알고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 확인 · 심사 반려 또는 정보 불일치 (J-014) / 사용자 · 확인 · 개별 및 일괄 업무 결과 (J-007) / 사용자 · 요청 · 대행 불가 또는 직접 절차의 사용자 가이드 (N23)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** [H14](USER-STORY-FLOWS-RB03.md#flow-h14) 실행 오류 영향 범위 차단 / [J07](USER-STORY-FLOWS-RB03.md#flow-j07) 문제 분류 및 사용자 조치 안내 / [J11](USER-STORY-FLOWS-RB03.md#flow-j11) 효과 불명 중복 변경 차단
- **관련 흐름 재사용:** [J03](USER-STORY-FLOWS-RB03.md#flow-j03) 수락 목표 종료 판정 / [J04](USER-STORY-FLOWS-RB03.md#flow-j04) 개별·일괄 결과 제공 / [J18](USER-STORY-FLOWS-RB03.md#flow-j18) 대행 불가 직접 절차 가이드
- **완료 판단/제약:** 정확 영향 효과를 차단하고 확인된 값과 결과를 보존한다. 불명 효과 중복 변경 금지, 계속/재시도 정책 미결. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US42 · 종료 결과 미확인 해소

결과가 불명인 업무를 재실행하지 않고 추가 근거로 확인하고 싶다.

- **화면:** UI05 외부 업무 준비 공간 / UI07 업무 진행·결과 상세 / UI06 외부 업무 목록
- **사용자 행동 [FE]:** 사용자 · 요청 · 기존 결과 미확인에 대한 후속 조회 (J-015) / 사용자 · 확인 · 개별 및 일괄 업무 결과 (J-007)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** [J08](USER-STORY-FLOWS-RB03.md#flow-j08) 종료 결과 불명 후속 확인 요청 / [J09](USER-STORY-FLOWS-RB03.md#flow-j09) 기존 미확인 효과의 근거 조회 (외부 조건부/HOLD) / [J10](USER-STORY-FLOWS-RB03.md#flow-j10) 종료 UNKNOWN 해소
- **Error → 예외처리:** [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내 / [I16](USER-STORY-FLOWS-RB03.md#flow-i16) 부분 효과 또는 증거 충돌 기록 / [J07](USER-STORY-FLOWS-RB03.md#flow-j07) 문제 분류 및 사용자 조치 안내 / [J10](USER-STORY-FLOWS-RB03.md#flow-j10) 종료 UNKNOWN 해소
- **관련 흐름 재사용:** [I02](USER-STORY-FLOWS-RB03.md#flow-i02) 정확 외부 조회 수행 (외부 조건부/HOLD) / [I04](USER-STORY-FLOWS-RB03.md#flow-i04) 관측 사실 평가 / [I07](USER-STORY-FLOWS-RB03.md#flow-i07) 실행 시도 및 업무 효과 대응 판정 / [I15](USER-STORY-FLOWS-RB03.md#flow-i15) 조회 오류·불명 안내 / [J04](USER-STORY-FLOWS-RB03.md#flow-j04) 개별·일괄 결과 제공
- **완료 판단/제약:** 새 조회 및 근거에 따라 원래 UNKNOWN만 해소하며 ENDED 유지. 근거 부족이면 UNKNOWN 유지, 기존 효과 재실행 없음. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US43 · 후속 업무 요청

종료 결과를 보고 필요한 대상에만 새 업무를 요청하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세 / UI02 내 레슨 목록 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 선택 · 후속 업무 대상 (N15) / 사용자 · 요청 · 후속 개별 또는 일괄 업무 (J-019) / 사용자 · 선택 · 업무에 사용할 레슨 (C-003) / 사용자 · 선택 · 플랫폼과 업무 종류 (C-004) / 사용자 · 선택 · 외부 대상 또는 신규 생성 범위 (C-005) / 사용자 · 선택 · 업무 목표 및 적용 범위 (C-006) / 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 (C-007) / 사용자 · 요청 · 선택 업무의 정보 준비 (C-013) / 사용자 · 요청 · 선택 업무의 실행 (G-101)
- **정상 흐름 [FE/BE]:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Case (조건·반복·별도 경로):** [J12](USER-STORY-FLOWS-RB03.md#flow-j12) 별도 후속 업무 선택 및 요청
- **Error → 예외처리:** [C03](USER-STORY-FLOWS-RB03.md#flow-c03) 지원 불가·선행 조건 안내 / [C05](USER-STORY-FLOWS-RB03.md#flow-c05) 수락 전 선택 변경 / [G10](USER-STORY-FLOWS-RB03.md#flow-g10) 미수락 실행 거부 / [G11](USER-STORY-FLOWS-RB03.md#flow-g11) 같은 명령 키 및 같은 내용 재전달 / [G12](USER-STORY-FLOWS-RB03.md#flow-g12) 같은 명령 키 다른 내용 / [J11](USER-STORY-FLOWS-RB03.md#flow-j11) 효과 불명 중복 변경 차단
- **관련 흐름 재사용:** [J11](USER-STORY-FLOWS-RB03.md#flow-j11) 효과 불명 중복 변경 차단 / [C02](USER-STORY-FLOWS-RB03.md#flow-c02) 대상별 업무 준비 선택 / [G09](USER-STORY-FLOWS-RB03.md#flow-g09) 개별 목표 수락
- **완료 판단/제약:** 새 정확 목표·대상에 대해 준비와 승인·수락을 새로 검증한다. 기존 성공 목표 자동 반복 또는 불명 효과 재쓰기 금지. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

## 14. 내부 관리 종료

**이용 상황:** 레슨 삭제, 연결 해제 또는 자체 계정 삭제를 요청하는 경우

### 정상적인 상황 (Golden Path)

강사는 정확 관리 대상의 종료/해제 영향을 확인하고 요청을 확정한다. 시스템은 권한·경합·보호할 참조를 확인한다. 레슨은 조건 충족 시 논리 관리 종료, 필요한 정리가 남은 경우만 정리 중으로 표시한다.

### 비정상적인 상황 (Error → 예외처리)

실제 충돌/권한·조건 미확인 → 해당 범위 거절/보류. 기존 수락 업무 존재 자체는 차단 이유 아님. 기존 근거 보존, 하위 저장본 일괄 삭제 금지. 실제 물리 파기 H04 별도. 자체 계정 권한 상실 뒤 일반 조회 없음.

### 세부 사용자 스토리

#### US45 · 레슨 삭제

더 이상 관리하지 않을 내부 레슨을 삭제하고 싶다.

- **화면:** UI03 레슨 상세 / UI06 외부 업무 목록 / UI07 업무 진행·결과 상세
- **사용자 행동 [FE]:** 사용자 · 요청 · 레슨 삭제 (K-001) / 사용자 · 확인 · 레슨 삭제 범위 (K-004)
- **정상 흐름 [FE/BE]:** [K01](USER-STORY-FLOWS-RB03.md#flow-k01) 레슨 논리 삭제 요청·수락
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [I11](USER-STORY-FLOWS-RB03.md#flow-i11) 대상별 반영 정보 관리 종료 / [K08](USER-STORY-FLOWS-RB03.md#flow-k08) 삭제 대상과 수락 업무 충돌 / [K02](USER-STORY-FLOWS-RB03.md#flow-k02) 레슨 삭제 하위 정리 및 확정 / [K12](USER-STORY-FLOWS-RB03.md#flow-k12) 자료 참조·보존 조건 확인
- **완료 판단/제약:** LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한 (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US46 · 외부 연결 해제·재연결

필요 없는 외부 계정/등록물 연결을 해제하고 다시 필요할 때 검증 후 연결하고 싶다.

- **화면:** UI03 레슨 상세 / UI05 외부 업무 준비 공간 / UI08 설정·연결 관리
- **사용자 행동 [FE]:** 사용자 · 요청 · 외부 계정 연결 해제 (K-010) / 사용자 · 요청 · 레슨-외부 등록물 연결 해제 (K-013) / 사용자 · 요청 · 종료된 관리 관계의 재연결 (K-017) / 사용자 · 요청 · 외부 계정 연결 (E-014) / 사용자 · 요청 · 레슨과 외부 등록물 연결 (F-014)
- **정상 흐름 [FE/BE]:** [K03](USER-STORY-FLOWS-RB03.md#flow-k03) 외부 계정 연결 해제 / [K04](USER-STORY-FLOWS-RB03.md#flow-k04) 외부 등록물 관리 관계 해제
- **Case (조건·반복·별도 경로):** [K05](USER-STORY-FLOWS-RB03.md#flow-k05) 종료 관계 재연결 (외부 조건부/HOLD)
- **Error → 예외처리:** [F09](USER-STORY-FLOWS-RB03.md#flow-f09) 관리 연결 거부
- **관련 흐름 재사용:** [E09](USER-STORY-FLOWS-RB03.md#flow-e09) 외부 계정 연결 (외부 조건부/HOLD) / [F08](USER-STORY-FLOWS-RB03.md#flow-f08) 레슨과 기존 외부 등록물 연결 (외부 조건부/HOLD) / [I11](USER-STORY-FLOWS-RB03.md#flow-i11) 대상별 반영 정보 관리 종료 / [K10](USER-STORY-FLOWS-RB03.md#flow-k10) 외부 세션 폐기
- **완료 판단/제약:** 정확 연결만 종료하고 관련 범위·세션/반영 정보를 정리한다. 재연결은 새 명시 의사와 현재 증거, 외부 대상 자체 삭제 없음. (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

#### US47 · 자체 계정 삭제

서비스 이용을 종료하면서 내 계정과 소유 객체를 정리하고 싶다.

- **화면:** UI08 설정·연결 관리 / UI03 레슨 상세 / UI05 외부 업무 준비 공간
- **사용자 행동 [FE]:** 사용자 · 요청 · 자체 계정 삭제 (K-019) / 사용자 · 확인 · 계정 삭제 범위 (K-022) / 사용자 · 요청 · 외부 계정 연결 해제 (K-010) / 사용자 · 요청 · 레슨-외부 등록물 연결 해제 (K-013)
- **정상 흐름 [FE/BE]:** [K06](USER-STORY-FLOWS-RB03.md#flow-k06) 자체 계정 논리 삭제 요청·수락 / [K07](USER-STORY-FLOWS-RB03.md#flow-k07) 계정 소유 객체 정리 및 논리 삭제 확정
- **Case (조건·반복·별도 경로):** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **Error → 예외처리:** 해당 목적에 독립 경로 없음; 공통 분기 참조
- **관련 흐름 재사용:** [K02](USER-STORY-FLOWS-RB03.md#flow-k02) 레슨 삭제 하위 정리 및 확정 / [K03](USER-STORY-FLOWS-RB03.md#flow-k03) 외부 계정 연결 해제 / [K04](USER-STORY-FLOWS-RB03.md#flow-k04) 외부 등록물 관리 관계 해제 / [K08](USER-STORY-FLOWS-RB03.md#flow-k08) 삭제 대상과 수락 업무 충돌 / [K10](USER-STORY-FLOWS-RB03.md#flow-k10) 외부 세션 폐기 / [K12](USER-STORY-FLOWS-RB03.md#flow-k12) 자료 참조·보존 조건 확인
- **완료 판단/제약:** 명시 삭제 수락 후 접근을 차단하고 필요한 소유 객체/참조 정리 확인 시 논리 삭제를 확정한다. 보존/파기 정책과 외부 삭제 별도. U13 accepted DELETING blocks OWN, no post-loss generic receipt (RB-03의 정확 적용 조건은 아래 공통 규칙 및 세부 원장 참고)

## 공통 검토 기준 및 실제 지원 제한

- 편집본/최신본/반영값의 독립, 명시 저장/수락, 정확한 명령 영수증과 현재값 구별. 일반 목록/저장 조회는 외부 실시간 조회가 아니다.
- 실제 외부 목표 34개 및 추가 8개는 확인된 지원·권한·독립 근거 및 실행 승인 전 HOLD. 현재 문서의 정상 흐름은 조건이 성립하는 설계 또는 모의 검증의 경로이다.
- 오류 분기가 다른 목적의 공통 흐름을 재사용하는 경우 같은 사용자 행동을 다시 수행하게 하지 않는다. [세부 흐름·분기 및 적용 규칙](USER-STORY-FLOWS-RB03.md)에서 선행/조건/실제 처리 및 제외 범위를 확인한다.

## 근거
- [w05-user-stories.json](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json) · blob `d4e41db3112a3f2e8cd453b7a0684be60e3c8713`
- [w05-flow-dependencies.json](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json) · blob `3d7eb0f12082ffd595de0b8c8d194a1292cb3f56`
- [w05-w06-policy-overlay.json](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-policy-overlay.json) · blob `7bac1bbde1964a8d6ca94a0dcf474592445f2d77`
- [r03-independent-service-process-detail.json](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r03-independent-service-process-detail.json) · blob `a3fd64357b8dd0f025350d4670fbf4cf7a031f77`
- [semantics-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json) · blob `591744f950b3369adb21404e3cb5fbfadbbde6ca`
- [trace-v03.json](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · blob `48595615f71a2741699150e180dca4744f90cd99`
- [RB-03 공식 기준선](https://github.com/ik-e/chaja-you/blob/a1272285c29429baedf79b68e34603fff342dfe8/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TEAM-REVIEW-BASELINE-20261202-03.md)

검토 포인트: 실제 강사 행동이 빠지지 않았는지, 정상 흐름에 불필요한 클릭/확인을 강제하는지, 오류에서 정상 데이터와 사용자 선택을 보호하는지, 등록/수정/삭제/조회 및 관리 종료가 구별되는지. 48개 목적의 편집 분류 및 역할 라벨은 표현상의 선택이고 정책/계약 변경이 아니다.
