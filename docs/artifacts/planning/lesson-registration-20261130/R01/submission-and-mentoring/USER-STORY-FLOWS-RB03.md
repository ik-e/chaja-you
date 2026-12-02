# 사용자 스토리 — 단계별 정상·오류·조건부 흐름 (RB-03 상세)

[멘토용 본문](USER-STORY-MENTOR-RB03.md) · RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`. 176개 원본 세부 흐름, 349개 action 원장(사용자/자체 시스템/외부 시스템 및 조건부·제외 포함). 순서표는 선택된 경로의 논리 선후 관계이며 모든 경로를 연속 실행한다는 뜻이 아니다. `same_boundary_or_independent_members`는 동일 단계의 경계 또는 독립 구성원, `same_atomic_boundary`는 동일 원자 경계. 동일 화면 클릭 강제 아님. 실제 외부 실행/조건부 기능 HOLD. R01이 정본에서 새로 유도한 표현만 추가; 실제 시험 미실행.

## 분류

- normal: 76
- error: 28
- support: 17
- repeat: 19
- lifecycle: 16
- external_context: 16
- conditional: 4

## 정상적인 상황

### FLOW-A01

**자체 계정 가입** · normal / base · US01

**Case / 진입 조건:** 사용자 가입 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI01 자체 인증 | A-001 사용자 [FE]: 사용자 · 요청 · 가입 정보 | single |
| 2 | 처리/이전 화면 | A-002 자체 시스템 [BE]: 자체 시스템 · 검증 · 가입 정보 | single |
| 3 | 처리/이전 화면 | A-003 자체 시스템 [BE]: 자체 시스템 · 생성 · 자체 계정 | single |
| 4 | 처리/이전 화면 | A-101 자체 시스템 [BE]: 자체 시스템 · 제공 · 자체 계정 생성·변경·복구 처리 결과 | single |

**결과:** 유효 가입 검증 성공 시 자체 계정 성립, 로그인은 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 검증 불충족/불명 | [A03](USER-STORY-FLOWS-RB03.md#flow-a03) | branch |

### FLOW-A02

**자체 로그인** · normal / base · US02

**Case / 진입 조건:** 기존 계정 접근 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI01 자체 인증 | A-004 사용자 [FE]: 사용자 · 요청 · 자체 인증 요청 | single |
| 2 | 처리/이전 화면 | A-005 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 인증 증거 | single |
| 3 | 처리/이전 화면 | A-006 자체 시스템 [BE]: 자체 시스템 · 발급 · 자체 이용 세션 | single |

**결과:** 인증 및 이용 조건 충족한 자체 세션 성립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 인증/이용 조건 불충족/불명 | [A03](USER-STORY-FLOWS-RB03.md#flow-a03) | branch |

### FLOW-A05

**자체 계정 정보 조회** · normal / base · US03

**Case / 진입 조건:** 본인 계정 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | A-009 사용자 [FE]: 사용자 · 요청 · 자체 계정 정보 조회 | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | A-010 자체 시스템 [BE]: 자체 시스템 · 제공 · 자체 계정 정보 | single |

**결과:** 허용된 프로필 제공

### FLOW-A06

**자체 계정 정보 변경** · normal / base · US03

**Case / 진입 조건:** 본인 정보 변경 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | A-011 사용자 [FE]: 사용자 · 요청 · 자체 계정 정보 변경 — A06 settings-only current schema cannot express profile fields; route intended, not active support. HOLD profile change. | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | A-012 자체 시스템 [BE]: 자체 시스템 · 검증 · 계정 정보 변경 요청 | single |
| 4 | 처리/이전 화면 | A-013 자체 시스템 [BE]: 자체 시스템 · 변경 · 자체 계정 정보 — Provider-approved mutable fields, verification/commit proof and explicit schema HOLD. | single |
| 5 | 처리/이전 화면 | A-101 자체 시스템 [BE]: 자체 시스템 · 제공 · 자체 계정 생성·변경·복구 처리 결과 | single |

**결과:** 검증 충족한 정확 프로필 항목 변경, account_id 유지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 변경 소유·검증 불충족 | [A03](USER-STORY-FLOWS-RB03.md#flow-a03) | branch |

### FLOW-A09

**미리보기 이용 설정 조회** · normal / base · US27

**Case / 진입 조건:** 설정 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | N26 사용자 [FE]: 사용자 · 요청 · 자체 이용 설정 조회 | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | A-021 자체 시스템 [BE]: 자체 시스템 · 제공 · 미리보기 표시 설정 | single |

**결과:** 현재 설정값 제공

### FLOW-A10

**미리보기 이용 설정 변경** · normal / base · US27

**Case / 진입 조건:** 설정 변경 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | A-019 사용자 [FE]: 사용자 · 요청 · 미리보기 표시 설정 변경 | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | A-020 자체 시스템 [BE]: 자체 시스템 · 저장 · 미리보기 표시 설정 | single |
| 4 | 처리/이전 화면 | A-102 자체 시스템 [BE]: 자체 시스템 · 제공 · 미리보기 설정 저장 결과 — Exact receipt outcome + separate A05 current effective value; A15 result lookup if lost. | single |

**결과:** 설정 변경 결과 제공, 승인 의무 불변

### FLOW-B01

**새 레슨 작성 및 입력 반영** · normal / base · US06

**Case / 진입 조건:** 새 작성 문맥, 사용자 입력 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간, UI03 레슨 상세 | B-001 사용자 [FE]: 사용자 · 변경 · 신규 레슨 정보 | single |
| 2 | 처리/이전 화면 | B-003 자체 시스템 [BE]: 자체 시스템 · 변경 · 레슨 입력 정보 | single |

**결과:** 작성 문맥의 정확 필드 변경, 아직 저장본 확정 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 기존 레슨 식별이 성립한 뒤 명시 임시저장 | [B11](USER-STORY-FLOWS-RB03.md#flow-b11) | new_request |
| 신규 레슨 최초 명시 임시저장 | [B12](USER-STORY-FLOWS-RB03.md#flow-b12) | new_request |
| 자동저장 조건 충족 | [B13](USER-STORY-FLOWS-RB03.md#flow-b13) | event |
| 신규 레슨 최초 명시 확정 저장 | [B15](USER-STORY-FLOWS-RB03.md#flow-b15) | new_request |

### FLOW-B02

**기존 공통값 변경** · normal / base · US08

**Case / 진입 조건:** 유효 편집 문맥 선택, 공통값 변경 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집 | B-012 사용자 [FE]: 사용자 · 변경 · 편집 중 공통 레슨 정보 — Local exact common field; missing/unset, CLEAR and VALUE distinct. | single |
| 2 | 처리/이전 화면 | B-017 자체 시스템 [BE]: 자체 시스템 · 변경 · 저장 전 작성·편집 문맥의 레슨 정보 | single |

**결과:** 공통 범위 정확 필드 변경

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자동저장 조건 충족 | [B13](USER-STORY-FLOWS-RB03.md#flow-b13) | event |

### FLOW-B03

**플랫폼별 적용값 변경** · normal / base · US08

**Case / 진입 조건:** 편집 문맥과 적용 범위 지정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집 | B-013 사용자 [FE]: 사용자 · 변경 · 플랫폼별 적용 정보 — Local exact platform default or verified target scope; no inferred target. | single |
| 2 | 처리/이전 화면 | B-017 자체 시스템 [BE]: 자체 시스템 · 변경 · 저장 전 작성·편집 문맥의 레슨 정보 | single |

**결과:** 지정 플랫폼 범위의 정확 필드 변경

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자동저장 조건 충족 | [B13](USER-STORY-FLOWS-RB03.md#flow-b13) | event |

### FLOW-B04

**값 명시 제거** · normal / base · US08

**Case / 진입 조건:** 선택 편집 문맥·항목 제거 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집 | B-014 사용자 [FE]: 사용자 · 제거 · 편집 중 정보 항목 — Explicit CLEAR vs removal of override key to inherit; no change to persisted copy until save. | single |
| 2 | 처리/이전 화면 | B-017 자체 시스템 [BE]: 자체 시스템 · 변경 · 저장 전 작성·편집 문맥의 레슨 정보 | single |

**결과:** CLEAR 의도 반영, 미입력과 구별

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자동저장 조건 충족 | [B13](USER-STORY-FLOWS-RB03.md#flow-b13) | event |

### FLOW-B05

**레슨 자료 확보 및 참조 추가** · normal / base · US09

**Case / 진입 조건:** 사진/파일 제공, 허용 접근

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집 | B-002 사용자 [FE]: 사용자 · 첨부 · 레슨 자료 | single |
| 2 | 처리/이전 화면 | N01 자체 시스템 [BE]: 자체 시스템 · 확보 · 사용자가 제공한 레슨 자료 — A14 ACQUIRE confirmed durable bytes + owner row/receipt; not attachment or lesson creation. | single |
| 3 | 처리/이전 화면 | B-004 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 자료 — Verified bytes/MIME/type/rights and exact internal scope; bare user assertion not proof. | single |
| 4 | 처리/이전 화면 | B-006 자체 시스템 [BE]: 자체 시스템 · 연결 · 저장 전 작성·편집 문맥의 자료 참조 — Exact local editing reference, active attachment only after qualified use; save separate. | single |

**결과:** 검증 충족한 자료의 편집 문맥 참조만 변경

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자료 검증에서 사용자 확인 필요, 참조 적용 전 | [B06](USER-STORY-FLOWS-RB03.md#flow-b06) | branch |

### FLOW-B07

**자료 교체** · normal / base · US09

**Case / 진입 조건:** 정확 기존 참조·새 자료 지정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집 | B-015 사용자 [FE]: 사용자 · 교체 · 편집 중 자료 참조 — Replace exact selected reference, no mutation of immutable file or other refs. | single |
| 2 | 처리/이전 화면 | N01 자체 시스템 [BE]: 자체 시스템 · 확보 · 사용자가 제공한 레슨 자료 — A14 ACQUIRE confirmed durable bytes + owner row/receipt; not attachment or lesson creation. | single |
| 3 | 처리/이전 화면 | B-004 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 자료 — Verified bytes/MIME/type/rights and exact internal scope; bare user assertion not proof. | single |
| 4 | 처리/이전 화면 | B-006 자체 시스템 [BE]: 자체 시스템 · 연결 · 저장 전 작성·편집 문맥의 자료 참조 — Exact local editing reference, active attachment only after qualified use; save separate. | single |

**결과:** 해당 편집 문맥 자료 참조 교체

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 교체 자료 권리 확인 필요 | [B06](USER-STORY-FLOWS-RB03.md#flow-b06) | branch |

### FLOW-B08

**자료 참조 제거** · normal / base · US09

**Case / 진입 조건:** 정확 참조 제거 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집 | B-016 사용자 [FE]: 사용자 · 제거 · 편집 중 자료 참조 — Remove exact reference only; no physical purge. | single |
| 2 | 처리/이전 화면 | B-006 자체 시스템 [BE]: 자체 시스템 · 연결 · 저장 전 작성·편집 문맥의 자료 참조 — Exact local editing reference, active attachment only after qualified use; save separate. | single |

**결과:** 참조만 제거, 원문 파기 아님

### FLOW-B09

**레슨·저장본 조회** · normal / base · US07

**Case / 진입 조건:** 본인 레슨 목록 및 저장본 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI03 레슨 상세, UI04 레슨 작성·편집 | B-007 사용자 [FE]: 사용자 · 요청 · 자신의 레슨 목록 조회 | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | B-008 자체 시스템 [BE]: 자체 시스템 · 제공 · 유효 레슨 목록 | single |
| 4 | UI02 내 레슨 목록, UI03 레슨 상세, UI04 레슨 작성·편집 | B-009 사용자 [FE]: 사용자 · 선택 · 레슨 및 저장본 종류 | single |
| 5 | 처리/이전 화면 | B-010 자체 시스템 [BE]: 자체 시스템 · 조회 · 소유한 레슨의 선택 유효 저장본과 지정 정보 범위 | single |
| 6 | 처리/이전 화면 | B-011 자체 시스템 [BE]: 자체 시스템 · 제공 · 저장본 조회 결과 — A07/A09/A10/A18 distinguish absent logical copy, omitted content and failed read. | single |

**결과:** 지정 종류/범위의 값·부재·불명 제공

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 저장 편집본 복귀 의사 | [B10](USER-STORY-FLOWS-RB03.md#flow-b10) | new_request |

### FLOW-B10

**저장된 편집본 복귀** · normal / base · US11

**Case / 진입 조건:** 저장 DRAFT 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI04 레슨 작성·편집 | B-101 사용자 [FE]: 사용자 · 요청 · 유효 편집본 목록/저장된 편집본 조회 | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | B-102 자체 시스템 [BE]: 자체 시스템 · 제공 · 유효 편집본 조회 결과 — A10 정확 현재 본인 ACTIVE 레슨. 열린 DRAFT는 edit_id·세대·내용과 실제 token 또는 검증된 이관 NULL을 제공. 닫힌 DRAFT는 null edit/token과 현재 기준·내용 없음. 오류/권한 불명을 부재로 만들지 않음; 읽기는 쓰기 아님. | single |
| 4 | UI02 내 레슨 목록, UI04 레슨 작성·편집 | B-028 사용자 [FE]: 사용자 · 선택 · 편집 기준 정보 — 정상 복귀는 선택한 기존 저장본 기준을 복원, 새 충돌·기준 변경·로컬/서버 차이가 실제 있는 경우에만 사용자 명시 재선택. 최신 기준/정확 edit와 세대 다시 확인. 조회/선택은 자동 저장·병합 아님. / A10 saved base vs current latest; explicit reselection/rebase only on conflict; no normal extra choice or auto-merge. | single |

**결과:** A10 열린 DRAFT 실제 내용/기준 복원, legacy NULL 허용; 닫힘/조회 오류 구별, 명시 기준 변경 필요 시만 B-028. 조회로 저장 없음.

### FLOW-B11

**명시 임시저장** · normal / base · US10

**Case / 진입 조건:** 작성 정보 임시저장 의사, 기존 lesson_id

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | B-018 사용자 [FE]: 사용자 · 요청 · 편집본 임시저장 | single |
| 2 | 처리/이전 화면 | B-019 자체 시스템 [BE]: 자체 시스템 · 검증 · 저장 요청 | single |
| 3 | 처리/이전 화면 | B-021 자체 시스템 [BE]: 자체 시스템 · 저장 · 편집본 — 정확 ACTIVE 본인 레슨/최초 미사용 후보, 저장 검증·edit/CAS·자료 참조·현재 기준 확인 후 선택 DRAFT만 TX01B에서 저장. 최초 B-020과 원자 커밋. A11 토큰 필수, 기존 NULL 첫 유효 저장은 동일 내용이어도 실제 token 확립+세대 1회 증가+영수증, 이후 정상 동일값 no-change. 재생/충돌/불명은 쓰기 없음; LATEST/APPLIED 불변. / A11 CREATE/UPDATE exact scoped CAS and DRAFT_SAVE receipt; preserve LATEST/APPLIED. | single |
| 4 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**결과:** DRAFT만 생성/교체, 검증 성공

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자료 참조 변경 포함, B-021 논리 저장 전에 검증 | [B16](USER-STORY-FLOWS-RB03.md#flow-b16) | dependency |
| B-019 검증 위반/충돌, 저장 전에 분기 | [B17](USER-STORY-FLOWS-RB03.md#flow-b17) | branch |
| 저장 응답 불명 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | branch |

### FLOW-B12

**최초 명시 임시저장** · normal / base · US10

**Case / 진입 조건:** 신규 작성 문맥, 레슨 미생성

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | B-018 사용자 [FE]: 사용자 · 요청 · 편집본 임시저장 | single |
| 2 | 처리/이전 화면 | B-019 자체 시스템 [BE]: 자체 시스템 · 검증 · 저장 요청 | single |
| 3 | 처리/이전 화면 | B-020 자체 시스템 [BE]: 자체 시스템 · 생성 · 최초 저장의 레슨 식별 및 소유 관계 — A11 CREATE DRAFT or A12 CREATE direct LATEST, candidate identity not persisted before validated atomic first copy; owner from verified session, no resurrection.； B-021 자체 시스템 [BE]: 자체 시스템 · 저장 · 편집본 — 정확 ACTIVE 본인 레슨/최초 미사용 후보, 저장 검증·edit/CAS·자료 참조·현재 기준 확인 후 선택 DRAFT만 TX01B에서 저장. 최초 B-020과 원자 커밋. A11 토큰 필수, 기존 NULL 첫 유효 저장은 동일 내용이어도 실제 token 확립+세대 1회 증가+영수증, 이후 정상 동일값 no-change. 재생/충돌/불명은 쓰기 없음; LATEST/APPLIED 불변. / A11 CREATE/UPDATE exact scoped CAS and DRAFT_SAVE receipt; preserve LATEST/APPLIED. | same_atomic_boundary: TX01B 최초 정확 레슨 식별/소유 및 선택 저장본·영수증 동일 커밋; 단독 생성/저장 금지. |
| 4 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**결과:** 레슨 식별/소유와 DRAFT 첫 저장 논리 정합

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자료 참조 변경 포함, 최초 저장 논리 커밋 | [B16](USER-STORY-FLOWS-RB03.md#flow-b16) | dependency |
| 최초 저장 검증 위반/충돌, 객체 생성 전에 분기 | [B17](USER-STORY-FLOWS-RB03.md#flow-b17) | branch |
| 최초 저장 응답 불명 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | branch |

### FLOW-B13

**자동 임시저장** · normal / base · US10

**Case / 진입 조건:** 작성 문맥 변경, 승인된 자동저장 조건 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | B-019 자체 시스템 [BE]: 자체 시스템 · 검증 · 저장 요청 | single |
| 2 | 처리/이전 화면 | B-103 자체 시스템 [BE]: 자체 시스템 · 저장 · 자동 임시저장의 편집본 — 작성 문맥 변경과 자동저장 조건 충족 시 B-021과 동일한 A11 검증·token·CAS·receipt 경계를 재사용. 최초 저장이면 B-020과 원자 정합. 별도 변경/저장본/외부 승인 없음. / Reuse same A11 contract with AUTO trigger; no extra route or separate storage copy. | single |

**결과:** B-021/A11과 동일 token/CAS/영수증·첫 저장 원자 경계 재사용; legacy 첫 실제 token 확립, LATEST/APPLIED 불변.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자동 저장에 자료 변경 포함 | [B16](USER-STORY-FLOWS-RB03.md#flow-b16) | dependency |
| 자동저장 검증 위반/충돌 | [B17](USER-STORY-FLOWS-RB03.md#flow-b17) | branch |
| 자동저장 결과 불명 및 확인 필요 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | branch |

### FLOW-B14

**최신본 명시 확정 저장** · normal / base · US12

**Case / 진입 조건:** 정확 확정 의사 및 기존 lesson_id

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간, UI03 레슨 상세 | B-022 사용자 [FE]: 사용자 · 요청 · 최신본 확정 저장 — Explicit A12 selected exact latest save, CREATE/FROM_DRAFT/UPDATE_CONTENT; no mandatory A11 or implied approval. | single |
| 2 | 처리/이전 화면 | B-019 자체 시스템 [BE]: 자체 시스템 · 검증 · 저장 요청 | single |
| 3 | 처리/이전 화면 | B-023 자체 시스템 [BE]: 자체 시스템 · 저장 · 최신본 — 사용자의 명시 LATEST 확정 의사, 정확 소유·생애주기·선택 입력·최신 기준 및 적용되는 DRAFT 기준/참조 검증. 최초 B-020과 TX01B 동일 커밋. 선택 LATEST만 저장, 실제 변경 시 revision 증가와 영수증 원자 확정; 검증된 동일 내용은 no-change. DRAFT·APPLIED·기존 수락 입력 불변, 외부 업무 승인 아님. 일반 신규 저장은 종료 레슨에서 금지. / Only LATEST actual change/no-change, refs and immutable receipt; keep DRAFT/APPLIED/accepted input. | single |
| 4 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**결과:** LATEST만 확정/교체, 실행 승인 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자료 참조 변경 포함, B-023 논리 저장 전에 검증 | [B16](USER-STORY-FLOWS-RB03.md#flow-b16) | dependency |
| 확정 저장 검증 위반/충돌 | [B17](USER-STORY-FLOWS-RB03.md#flow-b17) | branch |
| 확정 저장 응답 불명 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | branch |
| 확정 최신본 성공 확인 후 정보 기반 업무 준비 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-B15

**최초 최신본 확정 저장** · normal / base · US12

**Case / 진입 조건:** 정확 확정 의사, 레슨 미생성

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간, UI03 레슨 상세 | B-022 사용자 [FE]: 사용자 · 요청 · 최신본 확정 저장 — Explicit A12 selected exact latest save, CREATE/FROM_DRAFT/UPDATE_CONTENT; no mandatory A11 or implied approval. | single |
| 2 | 처리/이전 화면 | B-019 자체 시스템 [BE]: 자체 시스템 · 검증 · 저장 요청 | single |
| 3 | 처리/이전 화면 | B-020 자체 시스템 [BE]: 자체 시스템 · 생성 · 최초 저장의 레슨 식별 및 소유 관계 — A11 CREATE DRAFT or A12 CREATE direct LATEST, candidate identity not persisted before validated atomic first copy; owner from verified session, no resurrection.； B-023 자체 시스템 [BE]: 자체 시스템 · 저장 · 최신본 — 사용자의 명시 LATEST 확정 의사, 정확 소유·생애주기·선택 입력·최신 기준 및 적용되는 DRAFT 기준/참조 검증. 최초 B-020과 TX01B 동일 커밋. 선택 LATEST만 저장, 실제 변경 시 revision 증가와 영수증 원자 확정; 검증된 동일 내용은 no-change. DRAFT·APPLIED·기존 수락 입력 불변, 외부 업무 승인 아님. 일반 신규 저장은 종료 레슨에서 금지. / Only LATEST actual change/no-change, refs and immutable receipt; keep DRAFT/APPLIED/accepted input. | same_atomic_boundary: TX01B 최초 정확 레슨 식별/소유 및 선택 저장본·영수증 동일 커밋; 단독 생성/저장 금지. |
| 4 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**결과:** 레슨 식별/소유와 LATEST 첫 저장 논리 정합

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자료 참조 변경 포함, 최초 확정 저장 논리 커밋 | [B16](USER-STORY-FLOWS-RB03.md#flow-b16) | dependency |
| 최초 확정 저장 검증 위반/충돌 | [B17](USER-STORY-FLOWS-RB03.md#flow-b17) | branch |
| 최초 확정 저장 응답 불명 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | branch |
| 최초 확정 최신본 성공 확인 후 정보 기반 업무 준비 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-C01

**지원 업무와 제약 확인** · normal / base · US15

**Case / 진입 조건:** 업무 계획 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI02 내 레슨 목록, UI03 레슨 상세, UI06 외부 업무 목록 | C-001 사용자 [FE]: 사용자 · 요청 · 플랫폼별 제공 업무와 제약 조회 | single |
| 2 | 처리/이전 화면 | C-002 자체 시스템 [BE]: 자체 시스템 · 제공 · 플랫폼별 제공 업무와 제약 | single |

**결과:** 지원·허용 근거 및 미확인 범위 표시

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용자가 정확 목표·대상 선택 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | new_request |

### FLOW-C02

**대상별 업무 준비 선택** · normal / base · US16

**Case / 진입 조건:** 정확 플랫폼/목표/대상 선택 의사, 해당 업무에 레슨 정보가 필요하면 레슨 선택

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI08 설정·연결 관리, UI07 업무 진행·결과 상세 | C-003 사용자 [FE]: 사용자 · 선택 · 업무에 사용할 레슨； C-004 사용자 [FE]: 사용자 · 선택 · 플랫폼과 업무 종류； C-005 사용자 [FE]: 사용자 · 선택 · 외부 대상 또는 신규 생성 범위； C-006 사용자 [FE]: 사용자 · 선택 · 업무 목표 및 적용 범위 | same_boundary_or_independent_members |
| 2 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI08 설정·연결 관리, UI07 업무 진행·결과 상세 | C-007 사용자 [FE]: 사용자 · 구성 · 개별 또는 일괄 업무 선택 집합 | single |
| 3 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI08 설정·연결 관리, UI07 업무 진행·결과 상세 | C-013 사용자 [FE]: 사용자 · 요청 · 선택 업무의 정보 준비 | single |
| 4 | 처리/이전 화면 | C-009 자체 시스템 [BE]: 자체 시스템 · 구성 · 업무별 준비 단위 | single |
| 5 | 처리/이전 화면 | C-010 자체 시스템 [BE]: 자체 시스템 · 판정 · 선택 업무의 지원 조건 | single |

**결과:** 선택 후보별 준비 업무 PREPARING 및 지원 판단; 정보 필요 업무는 LATEST 기준

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 지원/필수 조건 불충족 또는 미확인 | [C03](USER-STORY-FLOWS-RB03.md#flow-c03) | branch |
| 미수락 선택 변경 | [C05](USER-STORY-FLOWS-RB03.md#flow-c05) | branch |
| 등록/정보 변경에 필요한 정보 준비, 유효 기준 확인 | [D01](USER-STORY-FLOWS-RB03.md#flow-d01) | branch |
| 정확 외부 목적·경로의 접근 조건 평가 | [E01](USER-STORY-FLOWS-RB03.md#flow-e01) | dependency |
| 신규 생성/기존 연결 후보 중복 위험 검사 | [F04](USER-STORY-FLOWS-RB03.md#flow-f04) | dependency |
| 순수 읽기 목표, 정확 조회 범위 구성 완료 | [G06](USER-STORY-FLOWS-RB03.md#flow-g06) | branch |

### FLOW-C07

**최초 프로필 관련 목표 선택** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 레슨 등록 관련·정확 범위·지원/권한 근거 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N22-P 사용자 [FE]: 사용자 · 선택 · 외부 전문가 프로필 최초 구성 목표 | single |

**결과:** 정확 CREATE/SAVE 후보 선택, 별도 준비·승인

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 목표 선택 집합 구성 및 준비 요청 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-C08

**대표 서비스 지정 목표 선택** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 레슨 등록/갱신 관련·지원/권한·공유 범위 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N22-R 사용자 [FE]: 사용자 · 선택 · 외부 프로필 대표 서비스 지정 목표 | single |

**결과:** 정확 SET_PRIMARY 후보 선택, 시스템 실행 프로필 보완 필요

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 목표 선택 집합 구성 및 준비 요청 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-C09

**공개·모집 개시·제공 활성 선택** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 관련성·지원/권한·완료 조건 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N22-O 사용자 [FE]: 사용자 · 선택 · 외부 공개·모집 개시·제공 활성의 별도 목표 | single |

**결과:** PUBLISH/ACTIVATE 중 정확 목표 선택, 별도 승인·수락

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 목표 선택 집합 구성 및 준비 요청 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-D01

**업무 정보 준비** · normal / base · US17

**Case / 진입 조건:** PREPARING, 정보 필요 업무, 확정 LATEST 기준

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-001 자체 시스템 [BE/D·ML]: 자체 시스템 · 선택 · 업무에 필요한 정보 항목 | single |
| 2 | 처리/이전 화면 | D-002 자체 시스템 [BE/D·ML]: 자체 시스템 · 조회 · 선택된 레슨 기준 정보 | single |
| 3 | 처리/이전 화면 | D-004 자체 시스템 [BE/D·ML]: 자체 시스템 · 구성 · 업무별 적용 예정 정보 | single |
| 4 | 처리/이전 화면 | D-007 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 업무 정보·자료·제약·공유 영향의 검증 대상 | single |
| 5 | 처리/이전 화면 | D-024 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 업무 정보 검증 결과 | single |

**결과:** 업무별 필요한 정보와 검증 결과, 저장본 불변

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 형식/자료 표현 변환 필요한 경우 D-007 전 | [D04](USER-STORY-FLOWS-RB03.md#flow-d04) | dependency |
| 플랫폼 규칙 근거 검증 D-007 전 또는 함께 | [D05](USER-STORY-FLOWS-RB03.md#flow-d05) | dependency |
| D-007의 적용 가능한 정확 규칙 특수화 | [D06](USER-STORY-FLOWS-RB03.md#flow-d06) | dependency |
| 필수 정보 불충족, 사용자 사실 확인 필요 | [D07](USER-STORY-FLOWS-RB03.md#flow-d07) | branch |
| 근거 있는 의미 보존 자동 보완 가능 | [D08](USER-STORY-FLOWS-RB03.md#flow-d08) | branch |
| 제약 충돌의 유효 대안 존재 | [D09](USER-STORY-FLOWS-RB03.md#flow-d09) | branch |
| 기존 확인값과 적용 예정값 비교 필요 | [G01](USER-STORY-FLOWS-RB03.md#flow-g01) | dependency |
| 예상 미리보기 제공 필요 | [G02](USER-STORY-FLOWS-RB03.md#flow-g02) | dependency |
| 허용된 순수 조회 공식 미리보기 필요 | [G03](USER-STORY-FLOWS-RB03.md#flow-g03) | dependency |
| 필수 검증 충족한 적용 예정값 및 영향 확인 | [G04](USER-STORY-FLOWS-RB03.md#flow-g04) | dependency |
| 필수 제약 불해소 및 유효 대안 없음 확인 | [D13](USER-STORY-FLOWS-RB03.md#flow-d13) | branch |

### FLOW-D08

**의미 보존 자동 보완** · normal / base · US17

**Case / 진입 조건:** 근거 및 권한 있고 의미 보존

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-016 자체 시스템 [BE/D·ML]: 자체 시스템 · 변경 · 의미 보존 가능한 업무 정보 | single |
| 2 | 처리/이전 화면 | D-020 자체 시스템 [BE/D·ML]: 자체 시스템 · 변경 · 업무용 보완값 | single |
| 3 | 처리/이전 화면 | D-023 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 변경된 업무 정보 — Exact affected input/source/rule/rights/impact revalidation; no whole-lesson rewrite or blanket invalidation; stale projection not current approval basis. | single |
| 4 | 처리/이전 화면 | D-024 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 업무 정보 검증 결과 | single |

**결과:** 해당 업무 보완값과 재검증, 사실 임의 변경 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 보완값 반영 및 필요한 규칙 재검증 | [D01](USER-STORY-FLOWS-RB03.md#flow-d01) | resume_stage |

### FLOW-D11

**보완 정보 재사용 선택·저장** · normal / base · US20

**Case / 진입 조건:** 보완 값 재사용 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | D-021 사용자 [FE]: 사용자 · 선택 · 보완값의 내부 저장 범위 — Default work-only; explicit selected semantic field/copy/application scope reuses existing A11/A12 save and receipt, no forced second confirmation. | single |
| 2 | 처리/이전 화면 | D-022 자체 시스템 [BE/D·ML]: 자체 시스템 · 저장 · 명시 선택한 편집본 또는 최신본의 보완 정보 | single |

**결과:** 선택 저장 계약 B-021/B-023 재사용, 업무만 사용이면 저장하지 않음

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| LATEST 선택 저장, B-023 계약 재사용으로 해석 | [B14](USER-STORY-FLOWS-RB03.md#flow-b14) | reuse |
| DRAFT 선택 저장, B-021 계약 재사용으로 해석 | [B11](USER-STORY-FLOWS-RB03.md#flow-b11) | reuse |

### FLOW-E02

**사용자 직접 외부 인증** · normal / external — 실제 활성 아님/HOLD · US22

**Case / 진입 조건:** 필요 외부 권한·세션 없음, 허용 직접 인증 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-002 자체 시스템 [BE]: 자체 시스템 · 요청 · 사용자 직접 외부 인증 — Direct user auth only exact current prestart or auth-only scope, no business acceptance. | single |
| 2 | UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | E-003 사용자 [FE]: 사용자 · 수행 · 외부 플랫폼 인증 — H6 HUMAN same-origin isolated viewer, user direct provider credentials, no application secret. | single |
| 3 | 처리/이전 화면 | E-004 외부 시스템: 외부 시스템 · 판정 · 외부 인증 시도 | single |
| 4 | 처리/이전 화면 | E-006 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 인증 결과 — Independent auth attempt outcome, FINISH fences human first; auth success not actual session/permission. | single |

**결과:** 정확 인증 결과, 추가 인증/실패/불명 분기

적용 조건: 재사용 후보 경로에만 W05-Q08/Q09 적용; 미승인/불명/허용 미확인 시 공유 금지, 기존 직접 인증 가능 경로만 안내/적용. 각 플랫폼 권한 및 변경 업무 승인 별도. 실제 재사용 구현·활성 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 추가 인증 요구 | [E03](USER-STORY-FLOWS-RB03.md#flow-e03) | branch |
| 인증 성공 및 실제 세션 확보 조건 | [E04](USER-STORY-FLOWS-RB03.md#flow-e04) | branch |
| 인증 거절/불명 또는 해소 불가 | [E06](USER-STORY-FLOWS-RB03.md#flow-e06) | branch |

### FLOW-E04

**업무용 임시 세션과 계정 확인** · normal / external — 실제 활성 아님/HOLD · US22

**Case / 진입 조건:** 성공한 인증 및 실제 세션 확보 가능

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-009 자체 시스템 [BE]: 자체 시스템 · 식별 · 인증된 외부 계정 — Independent stable identity proof before explicit link; verified safe hint not authority. | single |
| 2 | 처리/이전 화면 | N06 자체 시스템 [BE]: 자체 시스템 · 확보 · 허용된 업무용 외부 인증 세션 — Actual acquired isolated session proof only; not inferred from auth outcome. | single |
| 3 | 처리/이전 화면 | E-007 자체 시스템 [BE]: 자체 시스템 · 변경 · 업무용 외부 세션의 격리 및 접근 범위 — Exact current owner/platform/env/work/account scope; no SNS sharing activation or silent widening. | single |
| 4 | 처리/이전 화면 | E-101 자체 시스템 [BE]: 자체 시스템 · 판정 · 업무용 외부 세션 사용 가능 여부 — Actual session usage independent of no-session null, control/auth phase, permission and cleanup. | single |
| 5 | 처리/이전 화면 | E-010 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 계정의 업무 권한 — Exact goal/target/effect/operation/generation/expiry qualified permission; auth-only not management. | single |
| 6 | 처리/이전 화면 | E-011 자체 시스템 [BE]: 자체 시스템 · 제공 · 인증 및 계정 확인 결과 | single |

**결과:** 정확 계정·업무 범위 사용 가능 여부·권한 검증 결과

적용 조건: 재사용 후보 경로에만 W05-Q08/Q09 적용; 미승인/불명/허용 미확인 시 공유 금지, 기존 직접 인증 가능 경로만 안내/적용. 각 플랫폼 권한 및 변경 업무 승인 별도. 실제 재사용 구현·활성 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 계정 불일치 또는 복수 후보 | [E05](USER-STORY-FLOWS-RB03.md#flow-e05) | branch |
| 세션 사용 불가/권한 부족 | [E06](USER-STORY-FLOWS-RB03.md#flow-e06) | branch |
| 검증된 계정의 연결 명시 선택 | [E09](USER-STORY-FLOWS-RB03.md#flow-e09) | new_request |
| 관리 목록 탐색에 필요한 인증·권한 충족 | [F01](USER-STORY-FLOWS-RB03.md#flow-f01) | dependency |

### FLOW-E08

**공식 위임 인증 후보** · normal / external — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** 공식 허용·보안·범위·폐기 정책 별도 승인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-022 자체 시스템 [BE]: 자체 시스템 · 접근 · 공식 위임 인증 수단 | single |
| 2 | 처리/이전 화면 | N06 자체 시스템 [BE]: 자체 시스템 · 확보 · 허용된 업무용 외부 인증 세션 — Actual acquired isolated session proof only; not inferred from auth outcome. | single |
| 3 | 처리/이전 화면 | E-007 자체 시스템 [BE]: 자체 시스템 · 변경 · 업무용 외부 세션의 격리 및 접근 범위 — Exact current owner/platform/env/work/account scope; no SNS sharing activation or silent widening. | single |
| 4 | 처리/이전 화면 | E-101 자체 시스템 [BE]: 자체 시스템 · 판정 · 업무용 외부 세션 사용 가능 여부 — Actual session usage independent of no-session null, control/auth phase, permission and cleanup. | single |

**결과:** 정확 제한 위임 접근, 기본 직접 인증 대체 확정 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 필요한 계정/권한 판정만 연결, 세션 확보 중복 금지 | [E04](USER-STORY-FLOWS-RB03.md#flow-e04) | resume_stage |

### FLOW-E09

**외부 계정 연결** · normal / external — 실제 활성 아님/HOLD · US23

**Case / 진입 조건:** 검증된 외부 계정의 명시 연결 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | E-014 사용자 [FE]: 사용자 · 요청 · 외부 계정 연결 — Explicit A20 exact account proof/approval, separate from W03 authentication. | single |
| 2 | 처리/이전 화면 | E-015 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 계정 연결 요청 — Canonical owner/identity/current allowed scope, previous unresolved claim protected. | single |
| 3 | 처리/이전 화면 | E-016 자체 시스템 [BE]: 자체 시스템 · 연결 · 자체 계정과 외부 계정 관계 — ST14 exact relation only, no target/session creation. | single |
| 4 | 처리/이전 화면 | E-017 자체 시스템 [BE]: 자체 시스템 · 제공 · 외부 계정 연결 결과 — A20/A15 exact result, A19 current link separate. | single |

**결과:** 정확 자체-외부 계정 관계 LINKED, 세션과 독립

### FLOW-E10

**내부 외부 계정 연결 목록 조회** · normal / base · US23

**Case / 진입 조건:** 자체 연결 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | E-018 사용자 [FE]: 사용자 · 요청 · 외부 계정 연결 조회 — Stored-only A19, no provider login. | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | E-019 자체 시스템 [BE]: 자체 시스템 · 제공 · 외부 계정 연결 정보 — Stored link state separate from exact current access projection. | single |

**결과:** 논리 연결 및 현재 인증 여부 구별

### FLOW-F01

**기존 외부 목록 탐색** · normal / external — 실제 활성 아님/HOLD · US24

**Case / 진입 조건:** 사용자가 목록 조회 의사, 허용 경로·권한

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | F-001 사용자 [FE]: 사용자 · 요청 · 외부 등록물 목록 조회 — A22 explicit allowed list/collection, no mandatory account/work for public read. | single |
| 2 | 처리/이전 화면 | I-002 자체 시스템 [BE]: 자체 시스템 · 구성 · 요청된 외부 조회 범위 | single |
| 3 | 처리/이전 화면 | F-002 자체 시스템 [BE]: 자체 시스템 · 조회 · 외부 등록물 목록； F-003 외부 시스템: 외부 시스템 · 제공 · 등록물 목록 응답 | same_boundary_or_independent_members |
| 4 | 처리/이전 화면 | F-004 자체 시스템 [BE]: 자체 시스템 · 제공 · 외부 등록물 후보 목록 — Query outcome and coverage independent; display hints not identity. | single |

**결과:** 관리 후보 목록 제공, 실제 외부 응답은 플랫폼 맥락

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 목록 후보 선택 | [F02](USER-STORY-FLOWS-RB03.md#flow-f02) | new_request |
| 목록 응답 차단/오류/불명, F-004 정상 목록 제공 전 분기 | [I15](USER-STORY-FLOWS-RB03.md#flow-i15) | branch |

### FLOW-F02

**기존 대상 선택 및 상세 확인** · normal / external — 실제 활성 아님/HOLD · US24

**Case / 진입 조건:** 목록 후보 또는 직접 참조, 조회 허용

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI03 레슨 상세, UI08 설정·연결 관리, UI04 레슨 작성·편집 | F-005 사용자 [FE]: 사용자 · 선택 · 기존 외부 등록물 후보 — A22 candidate detail then exact explicit selection, no auto-link. | single |
| 2 | 처리/이전 화면 | F-007 자체 시스템 [BE]: 자체 시스템 · 조회 · 외부 등록물 상세 — A22 exact known target/locator/scoped candidate detail; allowed read only.； F-008 외부 시스템: 외부 시스템 · 제공 · 등록물 상세 응답 | same_boundary_or_independent_members |
| 3 | 처리/이전 화면 | F-009 자체 시스템 [BE]: 자체 시스템 · 식별 · 외부 등록물 및 상위 관계 — Qualified kind/namespace/native key and required parent/account scope; public identity separate. | single |
| 4 | 처리/이전 화면 | F-010 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 등록물 관리 권한 — Current exact management permission independent of identity and user report. | single |

**결과:** 정확 외부 대상 식별 및 관리 권한 검증

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 대상/권한 식별 근거 부족 | [F05](USER-STORY-FLOWS-RB03.md#flow-f05) | branch |
| 정확 식별/권한 및 명시 연결 의사 | [F08](USER-STORY-FLOWS-RB03.md#flow-f08) | new_request |
| 확인된 값/범위의 신규 내부 작성 의사 | [F10](USER-STORY-FLOWS-RB03.md#flow-f10) | new_request |
| 확인된 값/범위의 기존 편집 적용 의사 | [F11](USER-STORY-FLOWS-RB03.md#flow-f11) | new_request |
| 상세 조회 차단/오류/불명, 대상 확정 금지 | [I15](USER-STORY-FLOWS-RB03.md#flow-i15) | branch |

### FLOW-F03

**직접 대상 단서로 확인** · normal / external — 실제 활성 아님/HOLD · US24

**Case / 진입 조건:** 사용자가 기존 대상 링크/관리 참조 제공

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI03 레슨 상세, UI08 설정·연결 관리, UI04 레슨 작성·편집 | F-006 사용자 [FE]: 사용자 · 제공 · 외부 등록물 식별 단서 — Minimum safe provider locator/clue, no arbitrary fetch. | single |
| 2 | 처리/이전 화면 | I-002 자체 시스템 [BE]: 자체 시스템 · 구성 · 요청된 외부 조회 범위 | single |
| 3 | 처리/이전 화면 | F-007 자체 시스템 [BE]: 자체 시스템 · 조회 · 외부 등록물 상세 — A22 exact known target/locator/scoped candidate detail; allowed read only.； F-008 외부 시스템: 외부 시스템 · 제공 · 등록물 상세 응답 | same_boundary_or_independent_members |
| 4 | 처리/이전 화면 | F-009 자체 시스템 [BE]: 자체 시스템 · 식별 · 외부 등록물 및 상위 관계 — Qualified kind/namespace/native key and required parent/account scope; public identity separate. | single |
| 5 | 처리/이전 화면 | F-010 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 등록물 관리 권한 — Current exact management permission independent of identity and user report. | single |

**결과:** 직접 단서에 대응하는 실제 대상/권한 확인

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 대상/권한 식별 근거 부족 | [F05](USER-STORY-FLOWS-RB03.md#flow-f05) | branch |
| 정확 식별/권한 및 명시 연결 의사 | [F08](USER-STORY-FLOWS-RB03.md#flow-f08) | new_request |
| 상세 조회 차단/오류/불명, 대상 확정 금지 | [I15](USER-STORY-FLOWS-RB03.md#flow-i15) | branch |

### FLOW-F08

**레슨과 기존 외부 등록물 연결** · normal / external — 실제 활성 아님/HOLD · US25

**Case / 진입 조건:** 정확 레슨/대상/권한 확인 및 명시 연결

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | F-014 사용자 [FE]: 사용자 · 요청 · 레슨과 외부 등록물 연결 — A23 explicit exact lesson/target/scope, applicable shared impact. | single |
| 2 | 처리/이전 화면 | F-015 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨과 외부 등록물 연결 요청 — Exact owner/current scope/claim/permission, verified exclusive/shared rule. | single |
| 3 | 처리/이전 화면 | F-016 자체 시스템 [BE]: 자체 시스템 · 연결 · 레슨과 외부 등록물 관리 관계 — Exact relation only, no APPLIED; identity-only row distinct; reattach new token. | single |
| 4 | 처리/이전 화면 | F-017 자체 시스템 [BE]: 자체 시스템 · 제공 · 외부 등록물 연결 결과 — A23/A15 immutable result, A18 current binding independent. | single |

**결과:** 정확 관리 관계 LINKED, 반영본 확인 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 연결 조건 불충족/불명, F-016 전 분기 | [F09](USER-STORY-FLOWS-RB03.md#flow-f09) | branch |

### FLOW-F10

**외부 정보로 새 레슨 작성** · normal / base · US26

**Case / 진입 조건:** 확인된 외부 값 선택, 신규 작성 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | F-018 사용자 [FE]: 사용자 · 요청 · 외부 정보 기반 신규 레슨 작성 — New transient editor from selected qualified candidate, first valid save separate. | single |
| 2 | 처리/이전 화면 | F-020 자체 시스템 [BE]: 자체 시스템 · 구성 · 내부 작성용 외부 정보 — One typed VALUE per qualified PRESENT source field and exact mapping rule. | single |
| 3 | UI03 레슨 상세, UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | F-021 사용자 [FE]: 사용자 · 확인 · 가져온 레슨 정보 — Explicit field and destination choice, no implicit save or approval. | single |
| 4 | 처리/이전 화면 | F-022 자체 시스템 [BE]: 자체 시스템 · 변경 · 선택한 외부 정보의 내부 편집값 — Local editor change only; A11/A12 normal save separately. | single |

**결과:** 편집 문맥에 명시 선택한 값 적용, 저장 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 최초 LATEST 명시 확정 의사, 저장 검증 별도 | [B15](USER-STORY-FLOWS-RB03.md#flow-b15) | new_request |

### FLOW-F11

**외부 정보로 기존 레슨 보완** · normal / base · US26

**Case / 진입 조건:** 확인된 외부 값 및 기존 편집 문맥 선택

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | F-019 사용자 [FE]: 사용자 · 요청 · 외부 정보 기반 기존 레슨 보완 — Existing editor exact selected fields, preserve other/newer edits. | single |
| 2 | 처리/이전 화면 | F-020 자체 시스템 [BE]: 자체 시스템 · 구성 · 내부 작성용 외부 정보 — One typed VALUE per qualified PRESENT source field and exact mapping rule. | single |
| 3 | UI03 레슨 상세, UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | F-021 사용자 [FE]: 사용자 · 확인 · 가져온 레슨 정보 — Explicit field and destination choice, no implicit save or approval. | single |
| 4 | 처리/이전 화면 | F-022 자체 시스템 [BE]: 자체 시스템 · 변경 · 선택한 외부 정보의 내부 편집값 — Local editor change only; A11/A12 normal save separately. | single |

**결과:** 선택 편집 정보만 반영, 최신본/외부 대상 불변

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| LATEST 명시 확정 의사, 저장 검증 별도 | [B14](USER-STORY-FLOWS-RB03.md#flow-b14) | new_request |

### FLOW-G01

**변경 전후 정보 비교** · normal / base · US28

**Case / 진입 조건:** 정확 기존값/예정값 확보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-001 자체 시스템 [BE]: 자체 시스템 · 비교 · 외부 기존 정보와 변경 예정 정보 | single |
| 2 | 처리/이전 화면 | G-002 자체 시스템 [BE]: 자체 시스템 · 제공 · 변경 비교 및 영향 범위 | single |

**결과:** 차이·미확인·공유 영향 제공

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 비교 결과 제공, 승인 요청 조건 충족 | [G04](USER-STORY-FLOWS-RB03.md#flow-g04) | dependency |

### FLOW-G02

**예상 미리보기 제공** · normal / base · US28

**Case / 진입 조건:** 등록/정보 갱신 준비, 미리보기 설정 및 필요성 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-013 자체 시스템 [BE]: 자체 시스템 · 판정 · 별도 미리보기 생략 가능 여부 | single |
| 2 | 처리/이전 화면 | G-003 자체 시스템 [BE]: 자체 시스템 · 구성 · 적용 예정 미리보기 | single |
| 3 | 처리/이전 화면 | G-005 자체 시스템 [BE]: 자체 시스템 · 제공 · 적용 예정 미리보기 | single |
| 4 | UI08 설정·연결 관리, UI05 외부 업무 준비 공간 | G-006 사용자 [FE]: 사용자 · 확인 · 적용 예정 정보 및 변경 영향 — Exact expected or qualified official preview, current/last-confirmed comparison and impact; view not approval. | single |

**결과:** 예상 표현 확인, 승인과 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 미리보기 검토 후 승인 요청 조건 충족 | [G04](USER-STORY-FLOWS-RB03.md#flow-g04) | dependency |

### FLOW-G03

**공식 미리보기 제공** · normal / external — 실제 활성 아님/HOLD · US28

**Case / 진입 조건:** 실제 외부 변경 없는 허용 경로 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-004 자체 시스템 [BE]: 자체 시스템 · 조회 · 플랫폼 공식 미리보기 — Optional internal explicit prep support DISCOVERY/OFFICIAL_PREVIEW zero-mutation path; token/qualified proof, actual HOLD; W05 stored-only; no A22 or new endpoint. | single |
| 2 | 처리/이전 화면 | G-005 자체 시스템 [BE]: 자체 시스템 · 제공 · 적용 예정 미리보기 | single |
| 3 | UI08 설정·연결 관리, UI05 외부 업무 준비 공간 | G-006 사용자 [FE]: 사용자 · 확인 · 적용 예정 정보 및 변경 영향 — Exact expected or qualified official preview, current/last-confirmed comparison and impact; view not approval. | single |

**결과:** 공식 조회 표현 확인, 쓰기 가능/불명 경로 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 공식 미리보기 검토 후 승인 요청 조건 충족 | [G04](USER-STORY-FLOWS-RB03.md#flow-g04) | dependency |

### FLOW-G04

**정보 및 실행 범위 승인** · normal / base · US29

**Case / 진입 조건:** 정확 외부 변경 준비, 필요한 정보 및 영향 제공

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-008 자체 시스템 [BE]: 자체 시스템 · 요청 · 최종 정보 및 실행 범위 승인 | single |
| 2 | UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세, UI03 레슨 상세 | G-009 사용자 [FE]: 사용자 · 승인 · 최종 정보 — Explicit info approval only for information-dependent mutation; W04 exact reviewed basis, no separate mandatory action.； G-010 사용자 [FE]: 사용자 · 승인 · 개별 또는 일괄 실행 범위 — Explicit exact scope and required consent, independent info approval. W04 same transaction. | same_boundary_or_independent_members |
| 3 | 처리/이전 화면 | G-012 자체 시스템 [BE]: 자체 시스템 · 고정 · 승인된 업무 정보 및 범위 | single |

**결과:** 적용값 필요한 경우 정보 승인, 모든 외부 변경은 범위 승인; 고정 후보 성립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 파괴/공유 영향 승인 검증, 수락 전 필수 | [G05](USER-STORY-FLOWS-RB03.md#flow-g05) | dependency |
| 승인 거절/변경 의사 | [G07](USER-STORY-FLOWS-RB03.md#flow-g07) | branch |
| 미수락 상태 실질 승인 내용 변경 | [G08](USER-STORY-FLOWS-RB03.md#flow-g08) | branch |
| 명시 실행 요청 및 모든 승인/검증 근거 충족 | [G09](USER-STORY-FLOWS-RB03.md#flow-g09) | new_request |

### FLOW-G05

**파괴적 또는 공유 효과 승인 검증** · normal / base · US29

**Case / 진입 조건:** 정확 삭제/공유 영향과 범위 승인 근거

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-014 자체 시스템 [BE]: 자체 시스템 · 검증 · 삭제 및 공유 대상의 승인 효과 | single |

**결과:** 필요한 명시 승인 충족 여부

### FLOW-G06

**순수 조회 요청 검증** · normal / base · US34

**Case / 진입 조건:** 사용자 명시 읽기 요청과 정확 범위

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-015 자체 시스템 [BE]: 자체 시스템 · 검증 · 조회 요청의 범위와 접근 조건 | single |

**결과:** 변경 승인 불필요, 조회 허용 및 범위 판정

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 순수 조회는 정확 요청 근거를 고정 후보로 확보, 변경 승인 없음; GAP-01 적용 | [G09](USER-STORY-FLOWS-RB03.md#flow-g09) | dependency |

### FLOW-G09

**개별 목표 수락** · normal / base · US30

**Case / 진입 조건:** 명시 실행 요청, 필요한 고정 후보 및 준비 완료

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세, UI03 레슨 상세 | G-101 사용자 [FE]: 사용자 · 요청 · 선택 업무의 실행 — Explicit exact per-work selected subset, stable key/receipt; grouped click independent work decisions, no auto repeat. | single |
| 2 | 처리/이전 화면 | G-017 자체 시스템 [BE]: 자체 시스템 · 검증 · 중복 실행 및 상충 업무 위험 — 수락/시작 전 정확 owner+kind+key/digest 및 현재 canonical 효과/claim/경합 확인. 같은 명령 동일 digest는 정확 이전 영수증, 다른 내용은 충돌. 미해결 효과 또는 늦은 실행 가능성이 남으면 해당 범위의 새 변경 금지; 다른 범위는 독립. 검증만으로 claim 해제·실행·결과 확정 금지. | single |
| 3 | 처리/이전 화면 | G-016 자체 시스템 [BE]: 자체 시스템 · 검증 · 실행 직전 업무 조건 — 정확 요청·대상·효과의 수락 전/수락 후 실제 시작 전/필요 경계 재검증. 현재 지원·권한·자료/근거·적용 기준 및 필요한 승인·세대·범위·permit 안전 조건 확인. 수락 전 종료 gate/현재 정보 기준 적용; 수락 후 고정 승인 범위 유지, 레슨 종료 자체로 권한 확대/취소 금지. 실제 권한 상실은 즉시 차단. 검증은 실행 또는 수락 자체 아님. | single |
| 4 | 처리/이전 화면 | G-021 자체 시스템 [BE]: 자체 시스템 · 수락 · 조건을 충족한 개별 목표 — 정확 미수락 PREPARING 목표, 현재 명시 적용 승인 또는 READ 의사와 G-016/G-017 통과, 관련 고정 입력/효과/근거 확보. TX02B에서 수락 집합과 accepted_at 최초 확정, ST01 ACCEPTED 및 ST03 UNDETERMINED 등 필요한 초기 상태·수락 근거·영수증 원자 기록. 미수락 목표 결과 없음; 기존 수락 집합 확장/재실행 금지. / TX02B exact nonempty admitted set; zero evaluated decision no result/attempt; initialize ST01/02/03 and frozen plan/claim without dispatch.； G-022 자체 시스템 [BE]: 자체 시스템 · 기록 · 수락된 업무 목표 및 승인 근거 — 정확 G-021 수락 시 고정 승인 입력/범위·근거·영수증을 TX02B 동일 원자 경계에 기록. 시작 전 추가 안전 근거는 별도 실제 사실로 기록하되 수락 입력/집합은 변경하지 않음. 동일 명령 재생 시 중복 기록/수락 없음. / Immutable approval/consent/admission evidence plus receipt, one row acceptance timestamp, no pending approval map. | same_atomic_boundary: TX02B 정확 수락 집합·고정 입력·근거·초기 상태·영수증 동일 커밋; 0수락은 평가 영수증만, 실행 권한 없음. |

**결과:** 검증 통과한 정확 목표만 ACCEPTED, 수락 근거와 정합

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 필수 검증 불충족/불명, G-021 수락 전 | [G10](USER-STORY-FLOWS-RB03.md#flow-g10) | branch |
| G-017 동일 명령/동일 내용 확인, 새 수락 전 | [G11](USER-STORY-FLOWS-RB03.md#flow-g11) | branch |
| G-017 동일 키/상이 내용, 새 수락 전 | [G12](USER-STORY-FLOWS-RB03.md#flow-g12) | branch |
| 정확 수락 목표 및 현재 시작 조건 충족 | [H01](USER-STORY-FLOWS-RB03.md#flow-h01) | dependency |

### FLOW-H01

**수락된 업무 실행 시작** · normal / base · US30

**Case / 진입 조건:** ACCEPTED, 수락 당시 고정 기준 유지, 시작 조건 검증 통과

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-017 자체 시스템 [BE]: 자체 시스템 · 검증 · 중복 실행 및 상충 업무 위험 — 수락/시작 전 정확 owner+kind+key/digest 및 현재 canonical 효과/claim/경합 확인. 같은 명령 동일 digest는 정확 이전 영수증, 다른 내용은 충돌. 미해결 효과 또는 늦은 실행 가능성이 남으면 해당 범위의 새 변경 금지; 다른 범위는 독립. 검증만으로 claim 해제·실행·결과 확정 금지.； G-016 자체 시스템 [BE]: 자체 시스템 · 검증 · 실행 직전 업무 조건 — 정확 요청·대상·효과의 수락 전/수락 후 실제 시작 전/필요 경계 재검증. 현재 지원·권한·자료/근거·적용 기준 및 필요한 승인·세대·범위·permit 안전 조건 확인. 수락 전 종료 gate/현재 정보 기준 적용; 수락 후 고정 승인 범위 유지, 레슨 종료 자체로 권한 확대/취소 금지. 실제 권한 상실은 즉시 차단. 검증은 실행 또는 수락 자체 아님. | same_boundary_or_independent_members |
| 2 | 처리/이전 화면 | H-001 자체 시스템 [BE]: 자체 시스템 · 시작 · 수락된 개별 업무 — 정확 ACCEPTED 목표 및 현재 G-016/G-017 통과, 고정 수락 범위 유지. TX03A 시작 경계 및 해당 실행 권한/claim/permit 확인, ST01 EXECUTING. 외부 실제 시도·결과와 구분; 실제 egress 전 consume-before-send. 레슨 종료 자체는 정확 기존 수락 권한을 철회하지 않으나 실제 권한 상실은 추가 효과 차단. / Only accepted frozen scope after fresh execution safety/claim/permission; no LATEST rebase or automatic reapproval. | single |

**결과:** EXECUTING, 실제 효과 발생과 독립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실행 직전 필수 조건 상실, 실제 외부 효과 시작 전 차단 | [H14](USER-STORY-FLOWS-RB03.md#flow-h14) | branch |
| 승인 범위 내 필요한 입력/첨부 효과만 | [H02](USER-STORY-FLOWS-RB03.md#flow-h02) | branch |
| CREATE 효과 필요, 정확 지원·권한·승인 게이트 | [H03](USER-STORY-FLOWS-RB03.md#flow-h03) | branch |
| ADD_RELATION 효과 필요, 정확 지원·권한·승인 게이트 | [H04](USER-STORY-FLOWS-RB03.md#flow-h04) | branch |
| SAVE 효과 필요, 정확 지원·권한·승인 게이트 | [H05](USER-STORY-FLOWS-RB03.md#flow-h05) | branch |
| SUBMIT 효과 필요, 정확 지원·권한·승인 게이트 | [H06](USER-STORY-FLOWS-RB03.md#flow-h06) | branch |
| PUBLISH 신규 게시 효과 필요, 정확 지원·권한·승인 게이트 | [H07](USER-STORY-FLOWS-RB03.md#flow-h07) | branch |
| BUMP 효과 필요, 정확 지원·권한·승인 게이트 | [H08](USER-STORY-FLOWS-RB03.md#flow-h08) | branch |
| DELETE 효과 필요, 정확 지원·권한·승인 게이트 | [H09](USER-STORY-FLOWS-RB03.md#flow-h09) | branch |
| 플랫폼 요구 사용자 직접 수행, 시스템 대신 정확 효과 시도 | [H10](USER-STORY-FLOWS-RB03.md#flow-h10) | branch |
| 수락된 외부 초안 저장 효과, C11 명시 요청·준비·승인 선행 | [H11](USER-STORY-FLOWS-RB03.md#flow-h11) | branch |
| 수락된 제출 철회 효과, C12 명시 요청·준비·승인 선행 | [H12](USER-STORY-FLOWS-RB03.md#flow-h12) | branch |
| 수락된 READ 목표의 허용 조회, 시도 경계 H-002 기록 | [I02](USER-STORY-FLOWS-RB03.md#flow-i02) | branch |

### FLOW-H03

**외부 신규 대상 생성 요청** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** CREATE 목표 수락, 실제 효과 전 검증 통과

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-005 자체 시스템 [BE]: 자체 시스템 · 요청 · 신규 외부 대상 생성 | same_boundary_or_independent_members |

**결과:** 정확 생성 요청 시도, 실제 생성은 X

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 생성 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H04

**서비스·분야 관계 추가 요청** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** ADD_RELATION 목표 수락, 정확 상위 범위 검증

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-006 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 서비스 또는 분야 관계 추가 | same_boundary_or_independent_members |

**결과:** 정확 관계 추가 요청 시도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 관계 추가 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H05

**외부 정보 저장 요청** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** SAVE 목표 수락, 실제 승인값 일치

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-007 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 대상의 승인 정보 저장 | same_boundary_or_independent_members |

**결과:** 정확 저장 요청 시도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 저장 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H06

**외부 심사 제출 요청** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** SUBMIT 목표 수락, 정확 제출안과 승인 일치

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-008 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 심사 제출 또는 재제출 | same_boundary_or_independent_members |

**결과:** 정확 제출 요청 시도, 승인/공개와 별개

적용 조건: 기존 외부 미제출 초안의 심사 제출 후보는 US35의 관련 업무 목표 특수화로 연결. 정확 기존 외부 대상/초안·현재 제출 상태·권한 확인, 정확 제출만 선택/승인·수락 및 H06 재사용. 신규 생성·외부 SAVE는 별도 요청/필요 근거 없이는 수행하지 않음. 접수 증거 확인과 심사 승인/공개 독립; H06 실제 플랫폼 지원 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 제출 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H07

**외부 게시 공개 요청** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** PUBLISH 신규 게시 목표 수락, 정확 공개 범위 승인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-009 자체 시스템 [BE]: 자체 시스템 · 요청 · 게시물 공개 등록 | same_boundary_or_independent_members |

**결과:** 정확 게시 요청 시도, 실제 공개는 X

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 게시 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H08

**동일 외부 게시물 갱신 요청** · normal / external — 실제 활성 아님/HOLD · US32

**Case / 진입 조건:** BUMP 목표 수락, 정확 기존 대상

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-010 자체 시스템 [BE]: 자체 시스템 · 요청 · 동일 외부 게시물의 노출 갱신 | same_boundary_or_independent_members |

**결과:** 동일 대상 갱신 요청, 신규 글 생성 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 갱신 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H09

**외부 삭제 요청** · normal / external — 실제 활성 아님/HOLD · US33

**Case / 진입 조건:** DELETE 목표 수락, 정확 대상/관계 및 파괴 효과 승인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-011 자체 시스템 [BE]: 자체 시스템 · 요청 · 정확 외부 등록물 삭제 | same_boundary_or_independent_members |

**결과:** 정확 삭제 요청 시도, 내부 삭제와 독립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 삭제 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H10

**사용자 필수 직접 수행** · normal / external — 실제 활성 아님/HOLD · US36

**Case / 진입 조건:** 수락된 동일 승인 효과, 플랫폼 직접 요구 및 허용 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-012 자체 시스템 [BE]: 자체 시스템 · 요청 · 플랫폼 필수 사용자 직접 수행 단계 | single |
| 2 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세, UI03 레슨 상세 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-013 사용자 [FE]: 사용자 · 수행 · 승인된 외부 효과의 필수 직접 수행 단계 | same_boundary_or_independent_members |

**결과:** 사용자 정확 효과 시도, 시스템 동일 효과 중복 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용자의 정확 승인 효과 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H11

**수락된 외부 초안 저장 실행** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** N20-S 명시 요청을 선행하여 별도 목표 준비·승인·수락·시작, SAVE 외부 초안 효과의 실행 조건 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | M-002 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 초안 저장 효과； H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거 | same_boundary_or_independent_members |

**결과:** 정확 외부 초안 저장 시도, 외부 실제 저장과 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 초안 저장 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H12

**수락된 외부 제출 철회 실행** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** N21 명시 요청을 선행하여 별도 목표 준비·승인·수락·시작, WITHDRAW 효과의 실행 조건 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | M-001 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 심사 제출 철회 효과； H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거 | same_boundary_or_independent_members |

**결과:** 정확 철회 효과 시도, 내부 실행 취소 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 제출 철회 요청 플랫폼 도달 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-H13

**실행 응답 확보** · normal / external — 실제 활성 아님/HOLD · US38

**Case / 진입 조건:** 외부 요청 수행 후 실제 응답/오류/미수신 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-027 자체 시스템 [BE]: 자체 시스템 · 수신 · 외부 업무 응답 | single |

**결과:** 수신 응답 또는 미수신/오류 근거, 실제 성공 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 안전 조건 상실/불명 효과 또는 오류 영향 | [H14](USER-STORY-FLOWS-RB03.md#flow-h14) | branch |
| 효과 시도 단계 종료 및 추가 확인 가능 | [H15](USER-STORY-FLOWS-RB03.md#flow-h15) | branch |
| 충분한 근거 또는 추가 확인 불가, 시도 단계 종료 | [J03](USER-STORY-FLOWS-RB03.md#flow-j03) | branch |

### FLOW-H15

**결과 확인 단계 전환** · normal / base · US38

**Case / 진입 조건:** EXECUTING, 효과 시도 단계 종료/중단, 추가 확인 가능

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-029 자체 시스템 [BE]: 자체 시스템 · 전환 · 개별 업무의 결과 확인 단계 | single |

**결과:** VERIFYING, 추가 실행 재개 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 필요 독립 조회 범위·경로·권한 확보 | [I02](USER-STORY-FLOWS-RB03.md#flow-i02) | dependency |

### FLOW-I01

**외부 사실 조회 요청과 범위 구성** · normal / base · US34

**Case / 진입 조건:** 사용자 정확 조회 목적/범위 지정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | I-001 사용자 [FE]: 사용자 · 요청 · 외부 등록물 또는 업무 효과의 요청 정보 조회 | single |
| 2 | 처리/이전 화면 | I-002 자체 시스템 [BE]: 자체 시스템 · 구성 · 요청된 외부 조회 범위 | single |

**결과:** 정확 요청 사실 및 허용 경로 평가 대상

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 조회 접근 조건 필요 | [E01](USER-STORY-FLOWS-RB03.md#flow-e01) | dependency |
| 사용자 요청 조회를 수락 업무로 처리하는 범위, GAP-01 | [G06](USER-STORY-FLOWS-RB03.md#flow-g06) | dependency |

### FLOW-I04

**관측 사실 평가** · normal / base · US34

**Case / 진입 조건:** 정확 조회/관측 근거 및 항목 범위

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-006 자체 시스템 [BE]: 자체 시스템 · 판정 · 관측 항목의 적용 여부 | single |
| 2 | 처리/이전 화면 | I-007 자체 시스템 [BE]: 자체 시스템 · 판정 · 정확 외부 대상·범위의 개별 관측 사실 | single |
| 3 | 처리/이전 화면 | I-018 자체 시스템 [BE]: 자체 시스템 · 기록 · 외부 관측 사실 및 근거 | single |

**결과:** 적용 여부·관측 여부·값·근거 기록, 오류로 부재 판정 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 적용되는 정확 사실 축의 관측 특수화 | [I05](USER-STORY-FLOWS-RB03.md#flow-i05) | dependency |
| 승인 값 비교가 필요한 정보 변경 목표 | [I06](USER-STORY-FLOWS-RB03.md#flow-i06) | dependency |
| 수락 업무의 인과 판정에 필요한 관측 근거 | [I07](USER-STORY-FLOWS-RB03.md#flow-i07) | dependency |
| 기존 유효 관리 관계 및 실제 확인값 충분 | [I10](USER-STORY-FLOWS-RB03.md#flow-i10) | dependency |
| 정확 외부 대상/관계 부재 확인 | [I11](USER-STORY-FLOWS-RB03.md#flow-i11) | branch |
| 같은 범위 새 관측 또는 불명, 이전 확인값 비교 | [I12](USER-STORY-FLOWS-RB03.md#flow-i12) | dependency |
| 요청 조회 전체 확인 범위 평가 | [I14](USER-STORY-FLOWS-RB03.md#flow-i14) | dependency |

### FLOW-I06

**승인값과 관측값 비교** · normal / base · US38

**Case / 진입 조건:** 확인값/부재와 승인된 같은 범위 확보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-014 자체 시스템 [BE]: 자체 시스템 · 비교 · 승인된 적용값과 실제 확인값 | single |

**결과:** 항목별 일치/차이/비교 불가

### FLOW-I07

**실행 시도 및 업무 효과 대응 판정** · normal / base · US38

**Case / 진입 조건:** 정확 수락 목표 및 시도/응답/관측 근거 평가

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N12 자체 시스템 [BE]: 자체 시스템 · 판정 · 목표별 실행 시도 여부； I-102 자체 시스템 [BE]: 자체 시스템 · 검증 · 목표별 정확 대상·범위의 결과 근거 | same_boundary_or_independent_members |
| 2 | 처리/이전 화면 | I-017 자체 시스템 [BE]: 자체 시스템 · 검증 · 승인 목표와 외부 효과의 대응 근거 | single |

**결과:** 시도 판정과 실제 효과·업무 인과 대응 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 생성/갱신/삭제 효과의 정확 인과 특수화 | [I08](USER-STORY-FLOWS-RB03.md#flow-i08) | dependency |
| 정확 신규 대상 대응 및 명시 관리 연결 승인 | [I09](USER-STORY-FLOWS-RB03.md#flow-i09) | branch |
| 일부 효과 확인 또는 상충 근거 | [I16](USER-STORY-FLOWS-RB03.md#flow-i16) | branch |
| 수락 목표의 완료 조건 평가 및 종료 시점 충족 | [J03](USER-STORY-FLOWS-RB03.md#flow-j03) | dependency |

### FLOW-I09

**신규 확인 외부 대상의 관리 연결** · normal / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 신규 외부 대상 대응 확인 및 명시 관리 연결 승인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-020 자체 시스템 [BE]: 자체 시스템 · 연결 · 신규 확인 대상의 레슨 관리 관계 | single |

**결과:** 관리 관계 LINKED, 목표 결과나 반영값 자체와 독립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 관리 관계 성립 및 실제 확인값 충분 | [I10](USER-STORY-FLOWS-RB03.md#flow-i10) | dependency |

### FLOW-I10

**반영본 갱신** · normal / base · US39

**Case / 진입 조건:** 정확 유효 관리 대상/범위, 충분한 실제 반영 근거

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-021 자체 시스템 [BE]: 자체 시스템 · 변경 · 대상별 반영본의 확인된 정보 — ACTIVE lesson+exact current binding and qualified ordered fact only. 삭제 이후 기존 관측 근거 보완은 J-003/I-019 및 TX04A의 역사 기록; 활성 APPLIED 재생성 아님. / ACTIVE lesson+exact current binding and qualified ordered fact only. 삭제 이후 기존 관측 근거 보완은 J-003/I-019 및 TX04A의 역사 기록; 활성 APPLIED 재생성 아님. | single |

**결과:** 해당 APPLIED 값/근거만 갱신, 접수/불명/낡은 증거는 보호

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 같은 범위의 최신본 및 반영본 비교 필요 | [I13](USER-STORY-FLOWS-RB03.md#flow-i13) | dependency |

### FLOW-I13

**최신본과 반영본 비교** · normal / base · US39

**Case / 진입 조건:** LATEST 및 APPLIED 같은 대상/항목 범위

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-025 자체 시스템 [BE]: 자체 시스템 · 비교 · 최신본의 적용 예정값과 반영본 — 정확 LATEST 적용 예정값과 대응 APPLIED의 확인값/범위·단위·존재 근거 비교. LAST_CONFIRMED/CURRENT_QUALIFIED/NONE 구분, 미확인·비교 불가는 표시. 값 일치만으로 실제 외부 반영/업무 완료 증명 금지. / Exact corresponding semantic value/path/target and qualified prior fact; LAST_CONFIRMED/CURRENT_QUALIFIED/NONE; SAME not no-change success. | single |

**결과:** 정확 의미/단위/범위의 차이 제공용 비교

### FLOW-I14

**조회 범위 완료 및 사용자 결과 제공** · normal / base · US34

**Case / 진입 조건:** 조회 처리 및 요청 항목 평가 확보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-101 자체 시스템 [BE]: 자체 시스템 · 검증 · 요청된 조회 사실 전체의 확인 범위 | single |
| 2 | 처리/이전 화면 | I-026 자체 시스템 [BE]: 자체 시스템 · 제공 · 요청 조회 결과와 확인 범위 | single |

**결과:** 확인값/부재/비적용/미확인 및 부분 확인 표시

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 수락된 조회 목표의 종료 평가, 사전 조회에는 적용 금지 | [J03](USER-STORY-FLOWS-RB03.md#flow-j03) | branch |

### FLOW-I17

**외부 초안 조회 요청** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 등록/갱신 관련 정확 외부 초안, 허용 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N20-Q 사용자 [FE]: 사용자 · 요청 · 외부 플랫폼 초안 조회 | single |
| 2 | 처리/이전 화면 | I-002 자체 시스템 [BE]: 자체 시스템 · 구성 · 요청된 외부 조회 범위 | single |

**결과:** 정확 외부 초안 조회 범위; 사용자 요청 조회는 별도 수락 경로

적용 조건: 기존 외부 미제출 초안의 심사 제출 후보는 US35의 관련 업무 목표 특수화로 연결. 정확 기존 외부 대상/초안·현재 제출 상태·권한 확인, 정확 제출만 선택/승인·수락 및 H06 재사용. 신규 생성·외부 SAVE는 별도 요청/필요 근거 없이는 수행하지 않음. 접수 증거 확인과 심사 승인/공개 독립; H06 실제 플랫폼 지원 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 명시 사용자 조회 목표 검증·수락 필요 | [G06](USER-STORY-FLOWS-RB03.md#flow-g06) | dependency |

### FLOW-J01

**업무 진행 조회** · normal / base · US37

**Case / 진입 조건:** 진행 확인 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI06 외부 업무 목록, UI07 업무 진행·결과 상세 | J-001 사용자 [FE]: 사용자 · 요청 · 개별 또는 일괄 업무 진행 정보 조회 — 정확 본인 업무의 현재 저장된 단계/결과 조회 의사. 활성 OWN 권한과 범위 검증 후 W05/W06; 기존 수락 업무는 레슨 종료 후에도 보존 근거에 따라 조회. 외부 새 조회/실행/재수락 없음. | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | J-002 자체 시스템 [BE]: 자체 시스템 · 제공 · 업무 진행 및 필요한 후속 동작 | single |

**결과:** 정확 업무 단계/결과/필요 조치 제공

### FLOW-J03

**수락 목표 종료 판정** · normal / base · US38

**Case / 진입 조건:** 수락 업무의 효과 시도 종료/미도달, 필요한 근거 평가 가능

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N12 자체 시스템 [BE]: 자체 시스템 · 판정 · 목표별 실행 시도 여부 | single |
| 2 | 처리/이전 화면 | I-019 자체 시스템 [BE]: 자체 시스템 · 판정 · 수락 목표의 완료 조건과 종료 판정 근거 — 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지. / ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용. | single |
| 3 | 처리/이전 화면 | J-004 자체 시스템 [BE]: 자체 시스템 · 종료 · 수락된 개별 업무와 목표 종료 결과 — 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지. | single |

**결과:** 수락 업무 ENDED 및 목표별 CONFIRMED/FAILED/UNKNOWN/NOT_REACHED

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 개별 결과 또는 일괄 현재 집계 제공 | [J04](USER-STORY-FLOWS-RB03.md#flow-j04) | dependency |
| 해당 외부 업무용 세션 종료/폐기 필요 | [K10](USER-STORY-FLOWS-RB03.md#flow-k10) | dependency |

### FLOW-J04

**개별·일괄 결과 제공** · normal / base · US38

**Case / 진입 조건:** 개별 목표 판정 또는 현재 단계 확보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-005 자체 시스템 [BE]: 자체 시스템 · 집계 · 수락된 개별 목표 결과 — 정확 허용된 완전 모집단의 유일 work_id/goal_id 수락 목표를 기준으로 A17/W05 집계: accepted=running+terminal, terminal=4개 판정 합, 미수락 별도, accepted>0 및 running=0일 때만 all_accepted_terminal. 저장된 실재 연결이 불완전하면 Problem, 빈 성공 금지. 집계는 파생값; 외부 I/O·상태 변경 없음. | single |
| 2 | 처리/이전 화면 | J-006 자체 시스템 [BE]: 자체 시스템 · 제공 · 개별 및 일괄 업무 결과 — 정확 개별 업무 현재 단계/결과 또는 검증된 집계를 제공. 수락/미수락·미종료/종료·개별 효과·근거의 가용성 독립 표시. 미수락/수락 0개/불명/접수만을 전체 완료로 표시하지 않음. 역사/현재 상태 구분. | single |
| 3 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세, UI06 외부 업무 목록 | J-007 사용자 [FE]: 사용자 · 확인 · 개별 및 일괄 업무 결과 | single |

**결과:** 수락 목표만 집계, 미수락/미종료 별도, 사용자 확인

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실패·불명·반려·불일치 등 문제 확인 | [J07](USER-STORY-FLOWS-RB03.md#flow-j07) | branch |
| 사용자 근거·확인 참조 조회 | [J17](USER-STORY-FLOWS-RB03.md#flow-j17) | new_request |
| 원래 종료 UNKNOWN 또는 정확 미해결 개별 효과의 사용자 후속 확인 의사 | [J08](USER-STORY-FLOWS-RB03.md#flow-j08) | new_request |

### FLOW-J05

**업무 운영 기록 조회** · normal / base · US40

**Case / 진입 조건:** 자신의 허용 운영 기록 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI07 업무 진행·결과 상세 | J-008 사용자 [FE]: 사용자 · 요청 · 업무 기록 조회 — 사용자가 본인 업무 기록 조회 의사 및 정확 허용 범위를 지정. A25 등 저장된 기록 요청만, 조회는 실행/관측 재개 아님. 레슨 종료 후 기존 수락 업무 기록도 현재 OWN 권한 및 보존 근거로 조회. / ; U14: UI03 history link opens UI07, A25 exact owner/work/goal/effect and cursor. | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | J-009 자체 시스템 [BE]: 자체 시스템 · 제공 · 업무 기록 — 정확 요청의 현재 OWN 소유·접근·보존 조건과 관련 proof scope 확인 후 A25의 typed 기록/근거를 제공. PARTIAL/UNAVAILABLE 및 실제 읽기 오류 구별, 외부 관측/업무 상태 변경·재실행 없음. / ; U14: A25 typed safe history, explicit retained coverage; no current result inferred or extra provider IO. | single |

**결과:** 허용 비민감 운영 기록 제공

### FLOW-J06

**통합 외부 관리 정보 조회** · normal / base · US39

**Case / 진입 조건:** 레슨별/플랫폼별 관리 조회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI03 레슨 상세, UI07 업무 진행·결과 상세 | J-010 사용자 [FE]: 사용자 · 요청 · 통합 외부 관리 정보 조회 — Stored management; U12 last-confirmed anchors and current query separate | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | J-011 자체 시스템 [BE]: 자체 시스템 · 제공 · 통합 외부 관리 정보 | single |

**결과:** 연결·반영 정보·최근 관측·현재 확인 여부 제공

### FLOW-J17

**확인 근거 및 외부 참조 검토** · normal / base · US38

**Case / 진입 조건:** 사용자에게 확인된 결과 근거 제공

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI06 외부 업무 목록, UI07 업무 진행·결과 상세, UI03 레슨 상세 | N13 사용자 [FE]: 사용자 · 확인 · 업무/조회 결과의 증거·확인 시점 — ; U14: Exact historical evidence/observed time vs current W05 result; missing proof explicit.； N14 사용자 [FE]: 사용자 · 접근 · 접근 가능한 외부 결과 참조 — ; U14: Only qualified safe currently allowed locator, never credential-bearing URL. | same_boundary_or_independent_members |

**결과:** 허용된 정확 근거/참조 확인, 성공·소유권 단정 금지

### FLOW-C11

**외부 초안 저장 목표 요청** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 정확 외부 초안 저장의 레슨 관련성·지원·허용·권한·완료 조건 검토 및 사용자 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N20-S 사용자 [FE]: 사용자 · 요청 · 외부 플랫폼 임시저장 | single |

**결과:** 외부 초안 SAVE 목표 선택/준비 요청, 실행 효과 없음

적용 조건: 기존 외부 미제출 초안의 심사 제출 후보는 US35의 관련 업무 목표 특수화로 연결. 정확 기존 외부 대상/초안·현재 제출 상태·권한 확인, 정확 제출만 선택/승인·수락 및 H06 재사용. 신규 생성·외부 SAVE는 별도 요청/필요 근거 없이는 수행하지 않음. 접수 증거 확인과 심사 승인/공개 독립; H06 실제 플랫폼 지원 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 외부 초안 SAVE 목표를 선택·준비·승인 경로에 연결 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

### FLOW-C12

**외부 제출 철회 목표 요청** · normal / external — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 정확 외부 제출안 철회의 레슨 관련성·지원·허용·권한·완료 조건 검토 및 사용자 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | N21 사용자 [FE]: 사용자 · 요청 · 외부 심사 제출 철회 | single |

**결과:** WITHDRAW 목표 선택/준비 요청, 실행 효과 없음

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 WITHDRAW 목표를 선택·준비·승인 경로에 연결 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | dependency |

## 공통 지원 흐름

### FLOW-A04

**자체 접근 범위 검증** · support / base · US02

**Case / 진입 조건:** 자체 계정 권한이 필요한 요청 수신

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |

**결과:** 정확 주체·객체·동작 권한 판정; 각 보호 동작의 선행 조건

### FLOW-B16

**저장에 포함된 자료 참조 처리** · support / base · US09

**Case / 진입 조건:** 선택 DRAFT/LATEST 저장 요청에 자료 변경 포함

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | B-029 자체 시스템 [BE]: 자체 시스템 · 검증 · 자료 참조 변경 범위 | single |
| 2 | 처리/이전 화면 | B-030 자체 시스템 [BE]: 자체 시스템 · 변경 · 명시 저장하는 편집본 또는 최신본의 자료 참조 | single |

**결과:** 해당 저장 논리 커밋에 포함, 다른 참조 보호

### FLOW-C06

**레슨 등록 선행 조건 안내** · support / base · US15

**Case / 진입 조건:** 최초 프로필/등록 관련 미충족 조건 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | C-101 자체 시스템 [BE]: 자체 시스템 · 제공 · 외부 업무의 미충족 선행 조건 및 사용자 직접 수행 안내 | single |

**결과:** 필요 선행 정보·직접 절차 안내, 자동 실행 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 관련 최초 프로필 목표 선택 및 조건 확인 | [C07](USER-STORY-FLOWS-RB03.md#flow-c07) | new_request |
| 정확 관련 대표 서비스 목표 선택 및 조건 확인 | [C08](USER-STORY-FLOWS-RB03.md#flow-c08) | new_request |
| 정확 관련 공개/운영 목표 선택 및 조건 확인 | [C09](USER-STORY-FLOWS-RB03.md#flow-c09) | new_request |

### FLOW-D02

**자유형식 정보 구조화** · support / base · US18

**Case / 진입 조건:** 자유 입력 해석 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-003 자체 시스템 [BE/D·ML]: 자체 시스템 · 식별 · 자유형식 정보의 항목 및 근거 — Optional A35 exact current input and grounded origin, no durable write or mandatory extraction. | single |
| 2 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | N02 사용자 [FE]: 사용자 · 확인 · 구조화된 레슨 정보와 근거 — Local response match by input token/digest, exact origin and alternatives; no unverified facts. | single |

**결과:** 구조화된 후보·근거 확인, 임의 사실 확정 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용자가 해석 오류 확인 | [D03](USER-STORY-FLOWS-RB03.md#flow-d03) | branch |

### FLOW-D04

**플랫폼 표현·자료 변환** · support / base · US17

**Case / 진입 조건:** 업무 입력/자료 및 해당 변환 규칙 확보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-005 자체 시스템 [BE/D·ML]: 자체 시스템 · 변환 · 플랫폼별 정보 표현； D-006 자체 시스템 [BE/D·ML]: 자체 시스템 · 변환 · 플랫폼별 자료 표현 | same_boundary_or_independent_members |
| 2 | 처리/이전 화면 | D-007 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 업무 정보·자료·제약·공유 영향의 검증 대상 | single |

**결과:** 필요한 표현만 변환, 의미 및 권리 유지

### FLOW-D05

**검증 규칙 근거 확인** · support / base · US17

**Case / 진입 조건:** 정확 플랫폼·대상·효과 규칙 검토

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-101 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 플랫폼 규칙의 근거 및 적용 범위 | single |
| 2 | 처리/이전 화면 | D-007 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 업무 정보·자료·제약·공유 영향의 검증 대상 | single |

**결과:** 공식/관측/사용자/모의 출처 및 신뢰 분리

### FLOW-D06

**검증의 정보별 특수화** · support / base · US17

**Case / 진입 조건:** 해당 규칙·정확 항목/영향 범위 적용

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-008 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 정보 형식 및 범위； D-009 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 정보 의미와 상호 정합성； D-010 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 정보 근거 및 신뢰성； D-011 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 공유 정보의 영향 범위； D-012 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 플랫폼별 제약 | same_boundary_or_independent_members |

**결과:** 적용되는 검증만 선택, D-007 반복 호출 강제 아님

### FLOW-E01

**외부 인증 필요 여부 판정** · support / base · US22

**Case / 진입 조건:** 정확 플랫폼·효과·조회 경로 식별

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-001 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 인증 필요 여부 — Verified public allowed read NOT_REQUIRED; exact protected path need; no fake session. | single |

**결과:** 공개 무인증 경로와 인증 필요 경로 구별

적용 조건: 재사용 후보 경로에만 W05-Q08/Q09 적용; 미승인/불명/허용 미확인 시 공유 금지, 기존 직접 인증 가능 경로만 안내/적용. 각 플랫폼 권한 및 변경 업무 승인 별도. 실제 재사용 구현·활성 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용자 직접 인증 필요, 허용 경로 확인 | [E02](USER-STORY-FLOWS-RB03.md#flow-e02) | branch |
| 별도 공식 위임 승인 조건 충족 | [E08](USER-STORY-FLOWS-RB03.md#flow-e08) | policy |
| 공개 무인증 조회 허용 확인 또는 기존 유효 세션 검증 | [I02](USER-STORY-FLOWS-RB03.md#flow-i02) | branch |

### FLOW-F04

**기존 등록물과 중복 위험 확인** · support / base · US24

**Case / 진입 조건:** 신규 등록 또는 연결 준비

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | F-011 자체 시스템 [BE]: 자체 시스템 · 검증 · 기존 등록물과 중복 생성 위험 — Canonical match vs similarity vs prior unknown effect, no blind duplicate write. | single |

**결과:** 확인된 기존 대상·유사 후보·불명 효과 구별

### FLOW-H02

**외부 정보 입력·자료 첨부** · support / external — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 승인 효과에 입력/첨부 필요, 추가 외부 효과 직전 검증 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-002 자체 시스템 [BE]: 자체 시스템 · 기록 · 목표별 실행 시도 근거； H-003 자체 시스템 [BE]: 자체 시스템 · 수행 · 승인된 외부 정보； H-004 자체 시스템 [BE]: 자체 시스템 · 첨부 · 승인된 외부 자료 | same_boundary_or_independent_members |

**결과:** 필요한 승인 입력/첨부의 실제 시도 경계 기록, 저장 여부 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실제 외부 저장/첨부 요청 도달한 경우만 | [X01](USER-STORY-FLOWS-RB03.md#flow-x01) | context |

### FLOW-I02

**정확 외부 조회 수행** · support / external — 실제 활성 아님/HOLD · US34

**Case / 진입 조건:** 정확 조회 범위, 필요한 권한 및 허용 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-003 자체 시스템 [BE]: 자체 시스템 · 조회 · 정확 외부 목록/대상 및 요청 사실의 조회 범위 | single |
| 2 | 처리/이전 화면 | I-005 자체 시스템 [BE]: 자체 시스템 · 판정 · 조회 처리 결과 | single |

**결과:** 조회 응답/오류/차단/불명/미도달 판정, 자체 준비 조회 또는 업무 조회 문맥 구별

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 응답/관측 근거와 요청 사실 범위 확보, 항목별 평가 | [I04](USER-STORY-FLOWS-RB03.md#flow-i04) | dependency |
| BLOCKED/ERROR/UNKNOWN | [I15](USER-STORY-FLOWS-RB03.md#flow-i15) | branch |

### FLOW-I03

**공개 범위 조회** · support / external — 실제 활성 아님/HOLD · US34

**Case / 진입 조건:** 정확 공개 범위, 허용 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-004 자체 시스템 [BE]: 자체 시스템 · 조회 · 정확 외부 대상의 공개 정보 | single |
| 2 | 처리/이전 화면 | I-005 자체 시스템 [BE]: 자체 시스템 · 판정 · 조회 처리 결과 | single |

**결과:** 공개 사실 조회 결과, 관리 권한 추정 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 공개 조회 응답 및 정확 항목 평가 | [I04](USER-STORY-FLOWS-RB03.md#flow-i04) | dependency |

### FLOW-I05

**존재·제출·심사·공개·운영 관측 변형** · support / base · US34

**Case / 진입 조건:** 정확 요청에 포함된 각 사실, 적용 여부 평가

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-008 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 대상의 존재 또는 부재； I-010 자체 시스템 [BE]: 자체 시스템 · 판정 · 정확 외부 제출안의 접수 여부； I-011 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 심사 결과； I-012 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 대상의 공개 범위； I-013 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 대상의 운영 범위 | same_boundary_or_independent_members |

**결과:** 해당하는 사실만 관측, 상위 I-007과 별도 호출 강제 아님

적용 조건: 기존 외부 미제출 초안의 심사 제출 후보는 US35의 관련 업무 목표 특수화로 연결. 정확 기존 외부 대상/초안·현재 제출 상태·권한 확인, 정확 제출만 선택/승인·수락 및 H06 재사용. 신규 생성·외부 SAVE는 별도 요청/필요 근거 없이는 수행하지 않음. 접수 증거 확인과 심사 승인/공개 독립; H06 실제 플랫폼 지원 HOLD.

### FLOW-I08

**생성·노출 갱신·삭제 인과 변형** · support / base · US38

**Case / 진입 조건:** 정확 효과에 필요한 전후/응답/관측 근거

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-009 자체 시스템 [BE]: 자체 시스템 · 검증 · 신규 생성 대상과 실행 업무의 대응； I-015 자체 시스템 [BE]: 자체 시스템 · 검증 · 동일 게시물의 갱신 효과； I-016 자체 시스템 [BE]: 자체 시스템 · 검증 · 정확 외부 삭제 효과 | same_boundary_or_independent_members |

**결과:** 해당 효과의 인과만 평가, 현재 값만으로 과거 성공 추정 금지

### FLOW-J02

**실행·확인·오류 경계 기록** · support / base · US40

**Case / 진입 조건:** 각 실행/확인/오류 경계 발생

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-003 자체 시스템 [BE]: 자체 시스템 · 기록 · 업무 실행 및 오류 결과 — 정확 실행·확인·오류 경계의 실제 업무/효과/시도/관측/판정 및 오류 근거를 AC07에서 최소 typed history로 기록. 기존 확정 결과 덮어쓰기 금지, 비밀 금지; 레슨 종료 후에도 정확 기존 근거 보존/추가 가능, 활성 APPLIED/레슨 복원 아님. 현재 사용자 OWN 로그인은 내부 증거 기록의 필수조건 아님. / ; U14: Append minimum exact immutable execution/error evidence at existing authoritative transition; not every read or raw body. | single |

**결과:** 정확 비민감 근거 기록, 결과와 독립

### FLOW-J16

**운영 알림 후보** · support / policy · 공통/조건부 흐름

**Case / 진입 조건:** 별도 운영 알림 기준 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-025 자체 시스템 [BE]: 자체 시스템 · 제공 · 기준선 미달 또는 안전 정리 오류의 운영 정보 | single |

**결과:** 비민감 오류/정리 정보 전달, 관리자 기능 확대 없음

적용 조건: CP-03/04 공통 판단 적용 및 정확 영향을 기록. 자동 재시도 0회, 독립 안전과 계속 정책 미적용 시 차단, 운영 자동 알림 비활성; 담당 상세 적용 검증은 HOLD.

### FLOW-K12

**자료 참조·보존 조건 확인** · support / base · 공통/조건부 흐름

**Case / 진입 조건:** 자료 정리 또는 파기 필요 검토

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-037 자체 시스템 [BE]: 자체 시스템 · 검증 · 자료 및 데이터의 유효 참조 — 실제 자료/기록 정리 또는 물리 폐기 후보가 있을 때 정확 참조·권리·보존 조건 확인; 일반 레슨 종료의 일률 하위 참조 제거 아님. / 실제 자료/기록 정리 또는 물리 폐기 후보가 있을 때 정확 참조·권리·보존 조건 확인; 일반 레슨 종료의 일률 하위 참조 제거 아님. | single |

**결과:** 유효 참조·권한·보존 근거 확인

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 물리 폐기 필요성/의무와 대상별 승인 보존/파기 조건·참조·근거 검증; H04 HOLD | [K13](USER-STORY-FLOWS-RB03.md#flow-k13) | policy |
| 별도 운영 기록 보존 목적 종료 및 정확 조건 검증; H04/H05 HOLD | [K14](USER-STORY-FLOWS-RB03.md#flow-k14) | policy |

## 관리 종료/생애주기

### FLOW-A08

**로그아웃 및 자체 세션 무효화** · lifecycle / base · US05

**Case / 진입 조건:** 사용자 로그아웃 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | A-017 사용자 [FE]: 사용자 · 요청 · 자체 로그아웃 | single |
| 2 | 처리/이전 화면 | A-018 자체 시스템 [BE]: 자체 시스템 · 무효화 · 자체 이용 세션 | single |

**결과:** 자체 세션만 사용 불가, 외부 등록물 불변

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자체 세션 정리 정책 허용 | [K15](USER-STORY-FLOWS-RB03.md#flow-k15) | policy |

### FLOW-B20

**편집본 삭제** · lifecycle / base · US13

**Case / 진입 조건:** 정확 DRAFT 삭제 의사, 소유·참조 조건 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI04 레슨 작성·편집 | B-031 사용자 [FE]: 사용자 · 요청 · 편집본 삭제 — Explicit A13 exact selected edit/generation + request_key. | single |
| 2 | 처리/이전 화면 | A-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 자체 객체 접근 권한 | single |
| 3 | 처리/이전 화면 | B-032 자체 시스템 [BE]: 자체 시스템 · 논리 삭제 · 편집본 — A13의 명시 정확 ACTIVE 본인 DRAFT 폐기, 정확 edit_id/generation·권한·보호 참조 검증. TX01B에서 DRAFT 슬롯/해당 참조만 제거, last_save_token=NULL, 세대 1회 증가, 영수증 원자 기록. LATEST/APPLIED/레슨·기존 수락 입력 불변. 동일 키 재생은 새 편집본 폐기 금지; 실제 물리 파기 아님. / Exact DRAFT logical removal, token cleared, generation increment, other references protected; no physical purge. | single |
| 4 | 처리/이전 화면 | B-033 자체 시스템 [BE]: 자체 시스템 · 제공 · 편집본 삭제 결과 — A13/A15 exact previous discard result vs A10 current presence; never infer old success from absence. | single |

**결과:** A13 정확 DRAFT만 폐기, generation+1/token NULL/영수증 원자; 재생으로 새 편집본 폐기 금지. LATEST/APPLIED/레슨 유지.

### FLOW-G13

**실행 전 승인 철회 후보** · lifecycle / policy · 공통/조건부 흐름

**Case / 진입 조건:** 별도 철회 정책과 허용 시점 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N10 사용자 [FE]: 사용자 · 요청 · 실행 전 승인 철회 | single |
| 2 | 처리/이전 화면 | N11 자체 시스템 [BE]: 자체 시스템 · 무효화 · 기존 승인 효력 | single |

**결과:** 해당 승인 효력 상실 근거, 일반 실행 취소 아님

### FLOW-I11

**대상별 반영 정보 관리 종료** · lifecycle / base · US33

**Case / 진입 조건:** 정확 대상/관계 부재 확인 또는 내부 관리 관계 종료

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-023 자체 시스템 [BE]: 자체 시스템 · 종료 · 외부 대상의 유효 반영 정보 — 정확 외부 대상/관리 관계의 실제 부재 또는 유효 관계 종료 및 적격 근거 확인 후 해당 APPLIED 필드/대상/바인딩 범위만 논리 종료. 다른 범위 유지; 마지막 유효 APPLIED 범위가 종료된 경우에만 ST13 APPLIED ABSENT. 레슨 관리 종료 자체로 전체 반영본 제거·외부 삭제·파기 금지. | single |

**결과:** 해당 활성 범위만 종료, 마지막 범위 없을 때 APPLIED 부재

### FLOW-K01

**레슨 논리 삭제 요청·수락** · lifecycle / base · US45

**Case / 진입 조건:** 본인 정확 레슨 삭제 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세 | K-001 사용자 [FE]: 사용자 · 요청 · 레슨 삭제 | single |
| 2 | 처리/이전 화면 | K-002 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 삭제의 영향 범위 — A26에서 현재 정확 본인 레슨과 실제 영향/보호 참조·기존 수락 업무·외부 잔존을 읽기 평가. 기존 업무 자체는 affected_refs, 무조건 blocker 아님. 현재 영향 기준을 산출하되 사용자 승인/RESERVED/신규 사용 제한/삭제 실행 없음. | single |
| 3 | 처리/이전 화면 | K-003 자체 시스템 [BE]: 자체 시스템 · 제공 · 레슨 삭제 영향 및 외부 등록물 잔존 안내 — K-002 검토 결과에서 정확 관리 종료 영향·보호 대상·외부 등록물 잔존·기준 impact_ref/현재 차단 사유를 제공. 표시 자체는 승인/예약/삭제 권한 아님; DELETING/DELETED는 A26 최소 현재 상태로 별도. | single |
| 4 | UI03 레슨 상세 | K-004 사용자 [FE]: 사용자 · 확인 · 레슨 삭제 범위 | single |
| 5 | 처리/이전 화면 | K-025 자체 시스템 [BE]: 자체 시스템 · 구성 · 삭제 대상과 진행 업무의 충돌 — 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. / 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. | single |
| 6 | 처리/이전 화면 | K-005 자체 시스템 [BE]: 자체 시스템 · 수락 · 레슨 삭제 요청 — 정확 ACTIVE 레슨·명시 확인·K-025 보호 확인. K-024와 동일 TX05A 원자 수락; K-008 관리 종료 조건을 충족하면 K-006까지 동일 커밋으로 DELETED, 실제 필수 후속 논리 정리 있는 경우만 DELETING. / 정확 ACTIVE 레슨·명시 확인·K-025 보호 확인. K-024와 동일 TX05A 원자 수락; K-008 관리 종료 조건을 충족하면 K-006까지 동일 커밋으로 DELETED, 실제 필수 후속 논리 정리 있는 경우만 DELETING.； K-024 자체 시스템 [BE]: 자체 시스템 · 차단 · 삭제 대상에 대한 신규 업무와 접근 — 레슨 종료 수락과 동일 원자 경계에서 신규 일반 사용 차단. 부모 lifecycle로 도출; 별도 gate 컬럼 없음. 기존 수락 업무·정확 역사 조회는 독립 권한. 계정/실제 권한 상실 규칙 유지. / 레슨 종료 수락과 동일 원자 경계에서 신규 일반 사용 차단. 부모 lifecycle로 도출; 별도 gate 컬럼 없음. 기존 수락 업무·정확 역사 조회는 독립 권한. 계정/실제 권한 상실 규칙 유지.； K-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 논리 삭제의 필수 종료 조건 — 새 일반 사용 차단 및 수락 업무·승인 입력·정확 참조 보호 확인. 실제 필요한 추가 논리 작업이 없으면 원자 종료 가능. 하위 저장본/관계/자료 참조 전체 ABSENT/UNLINKED 또는 파기 완료를 요구하지 않음. / 새 일반 사용 차단 및 수락 업무·승인 입력·정확 참조 보호 확인. 실제 필요한 추가 논리 작업이 없으면 원자 종료 가능. 하위 저장본/관계/자료 참조 전체 ABSENT/UNLINKED 또는 파기 완료를 요구하지 않음.； K-006 자체 시스템 [BE]: 자체 시스템 · 논리 삭제 · 레슨의 논리 삭제 상태 — K-008의 관리 종료 조건 충족. ACTIVE에서 K-005/K-024와 같은 원자 경계 또는 실제 미완료 처리가 있었던 DELETING에서 DELETED. 저장본/연결/자료 일괄 제거는 조건 아님. 원래 업무·근거·참조 보호. / K-008의 관리 종료 조건 충족. ACTIVE에서 K-005/K-024와 같은 원자 경계 또는 실제 미완료 처리가 있었던 DELETING에서 DELETED. 저장본/연결/자료 일괄 제거는 조건 아님. 원래 업무·근거·참조 보호.； K-044 자체 시스템 [BE]: 자체 시스템 · 기록 · 삭제·해제·파기 결과 — 실제 정확 삭제/해제/폐기 경계의 최소 typed 기록과 근거를 AC07을 통해 남김. DB 내 권위 변화는 해당 원자 경계와 정합; 실제 외부/물리 증거는 독립. 중복 영수증·기록 강제 없음. 논리 종료로 일괄 파기/보존 만료 추정 금지. | same_atomic_boundary: K-008 verifies closure; K-006 included iff no actual required pending logical cleanup. Otherwise commit DELETING and go conditional K02; no ACTIVE window. 승인된 영향 변경이면 재확인; 실제 로컬 변화의 최소 기록/영수증 동일 경계. |
| 7 | 처리/이전 화면 | K-009 자체 시스템 [BE]: 자체 시스템 · 제공 · 레슨 삭제 결과 — 정확 명령 영수증과 현재 레슨 관리 종료 상태/불명·필요 후속을 구분 제공. 관리 종료 수락과 논리 종료 완료·외부 삭제·실제 파기는 독립. K01 직접 DELETED 또는 DELETING 모두 제공; 응답 유실은 A15/A26으로 확인. /  U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single: 직접 DELETED 또는 DELETING 모두 현재 상태/영수증 독립 제공; 응답 유실은 A15/A26. |

**결과:** 유효 관리 종료 수락: 즉시 신규 사용 차단, 원자 종료 DELETED 기본; 실제 필요한 논리 처리 미완료일 때만 DELETING. 기존 업무/근거 독립.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| LESSON_RETIRE의 참조 보호 및 실제 신규 사용 경합 검증 K-025; 기존 업무 존재 자체는 차단 사유 아님 | [K08](USER-STORY-FLOWS-RB03.md#flow-k08) | policy |
| K01에서 실제 필수 미완료 논리 정리로 DELETING인 경우만 K02; 즉시 DELETED이면 K02 생략 | [K02](USER-STORY-FLOWS-RB03.md#flow-k02) | dependency |

### FLOW-K02

**레슨 삭제 하위 정리 및 확정** · lifecycle / base · 공통/조건부 흐름

**Case / 진입 조건:** 레슨 DELETING 및 정확 실제 필요한 미완료 논리 정리가 존재하는 경우만

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-101 자체 시스템 [BE]: 자체 시스템 · 논리 삭제 · 삭제 레슨의 각 유효 저장본 — 조건부: 해당 저장 슬롯의 유효성 자체 종료가 실제 필요하고 승인/보호 조건 충족할 때만. 상위 레슨 관리 종료의 필수 동작 아님. 일반 사용 제한은 부모 상태로 도출. 편집 취소 B-032 별도. / 조건부: 해당 저장 슬롯의 유효성 자체 종료가 실제 필요하고 승인/보호 조건 충족할 때만. 상위 레슨 관리 종료의 필수 동작 아님. 일반 사용 제한은 부모 상태로 도출. 편집 취소 B-032 별도.； K-007 자체 시스템 [BE]: 자체 시스템 · 연결 해제 · 삭제 레슨의 유효 외부 대상 관리 관계 — 상위 레슨 종료만으로 연결을 UNLINKED로 바꾸지 않는다. 해당 정확 관계 자체의 종료가 실제 필요한 명시 범위인 경우에만 조건부 K-007; 독점 새 연결 시 기존 관계 종료/보호 및 새 binding token; 다른 관계 및 외부 대상 불변. / 상위 레슨 종료만으로 연결을 UNLINKED로 바꾸지 않는다. 해당 정확 관계 자체의 종료가 실제 필요한 명시 범위인 경우에만 조건부 K-007; 독점 새 연결 시 기존 관계 종료/보호 및 새 binding token; 다른 관계 및 외부 대상 불변.； K-102 자체 시스템 [BE]: 자체 시스템 · 제거 · 삭제 범위의 유효 자료 참조 — 조건부: 실제 제거할 정확 자료 참조와 다른 보호 참조 확인. 레슨 관리 종료의 자동 처리 아님. 파일 실제 파기와 독립. / 조건부: 실제 제거할 정확 자료 참조와 다른 보호 참조 확인. 레슨 관리 종료의 자동 처리 아님. 파일 실제 파기와 독립. | conditional_independent_members: 각 동작의 정확 독립 필요성·범위·보호 조건 충족 시에만; 전부 생략 가능; 부모 종료만으로 수행하지 않음. |
| 2 | 처리/이전 화면 | K-008 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 논리 삭제의 필수 종료 조건 — 새 일반 사용 차단 및 수락 업무·승인 입력·정확 참조 보호 확인. 실제 필요한 추가 논리 작업이 없으면 원자 종료 가능. 하위 저장본/관계/자료 참조 전체 ABSENT/UNLINKED 또는 파기 완료를 요구하지 않음. / 새 일반 사용 차단 및 수락 업무·승인 입력·정확 참조 보호 확인. 실제 필요한 추가 논리 작업이 없으면 원자 종료 가능. 하위 저장본/관계/자료 참조 전체 ABSENT/UNLINKED 또는 파기 완료를 요구하지 않음. | single |
| 3 | 처리/이전 화면 | K-006 자체 시스템 [BE]: 자체 시스템 · 논리 삭제 · 레슨의 논리 삭제 상태 — K-008의 관리 종료 조건 충족. ACTIVE에서 K-005/K-024와 같은 원자 경계 또는 실제 미완료 처리가 있었던 DELETING에서 DELETED. 저장본/연결/자료 일괄 제거는 조건 아님. 원래 업무·근거·참조 보호. / K-008의 관리 종료 조건 충족. ACTIVE에서 K-005/K-024와 같은 원자 경계 또는 실제 미완료 처리가 있었던 DELETING에서 DELETED. 저장본/연결/자료 일괄 제거는 조건 아님. 원래 업무·근거·참조 보호.； K-044 자체 시스템 [BE]: 자체 시스템 · 기록 · 삭제·해제·파기 결과 — 실제 정확 삭제/해제/폐기 경계의 최소 typed 기록과 근거를 AC07을 통해 남김. DB 내 권위 변화는 해당 원자 경계와 정합; 실제 외부/물리 증거는 독립. 중복 영수증·기록 강제 없음. 논리 종료로 일괄 파기/보존 만료 추정 금지. | same_atomic_boundary: 실제 논리 종료와 최소 근거 기록 동일 TX05A; 물리 파기 별도. |
| 4 | 처리/이전 화면 | K-009 자체 시스템 [BE]: 자체 시스템 · 제공 · 레슨 삭제 결과 — 정확 명령 영수증과 현재 레슨 관리 종료 상태/불명·필요 후속을 구분 제공. 관리 종료 수락과 논리 종료 완료·외부 삭제·실제 파기는 독립. K01 직접 DELETED 또는 DELETING 모두 제공; 응답 유실은 A15/A26으로 확인. /  U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |

**결과:** 실제 필수 논리 종료 조건 K-008 확인 후 K-006 DELETED; 보존/파기와 독립.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 관리 관계 종료의 정확 활성 반영 범위 정리, 중복 금지 | [I11](USER-STORY-FLOWS-RB03.md#flow-i11) | reuse |
| 자료 정리 또는 파기 필요성 검토 | [K12](USER-STORY-FLOWS-RB03.md#flow-k12) | dependency |

### FLOW-K03

**외부 계정 연결 해제** · lifecycle / base · US46

**Case / 진입 조건:** 정확 본인 연결 및 영향 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | K-010 사용자 [FE]: 사용자 · 요청 · 외부 계정 연결 해제 | single |
| 2 | 처리/이전 화면 | K-011 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 계정 연결 해제 영향 | single |
| 3 | 처리/이전 화면 | K-025 자체 시스템 [BE]: 자체 시스템 · 구성 · 삭제 대상과 진행 업무의 충돌 — 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. / 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. | single |
| 4 | 처리/이전 화면 | K-012 자체 시스템 [BE]: 자체 시스템 · 연결 해제 · 자체 계정-외부 계정 연결 | single |
| 5 | 처리/이전 화면 | K-016 자체 시스템 [BE]: 자체 시스템 · 제공 · 관리 연결 해제 결과 —  U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |

**결과:** 정확 관계 UNLINKED, 의존 세션 종료 별도 연결

적용 조건: 정확 명시 해제 및 영향 확인 뒤 동일 사전 평가 사용. 상위 삭제 재사용은 사용자 개별 요청 중복 강제 없음; 외부 삭제 없음.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| K-012의 의존 외부 세션 종료 재사용 | [K10](USER-STORY-FLOWS-RB03.md#flow-k10) | reuse |

### FLOW-K04

**외부 등록물 관리 관계 해제** · lifecycle / base · US46

**Case / 진입 조건:** 정확 관리 제외 의사·해제 조건 충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | K-013 사용자 [FE]: 사용자 · 요청 · 레슨-외부 등록물 연결 해제 | single |
| 2 | 처리/이전 화면 | K-014 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 등록물 연결 해제 요청 | single |
| 3 | 처리/이전 화면 | K-025 자체 시스템 [BE]: 자체 시스템 · 구성 · 삭제 대상과 진행 업무의 충돌 — 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. / 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. | single |
| 4 | 처리/이전 화면 | K-015 자체 시스템 [BE]: 자체 시스템 · 연결 해제 · 레슨-외부 등록물 관리 관계 | single |
| 5 | 처리/이전 화면 | K-016 자체 시스템 [BE]: 자체 시스템 · 제공 · 관리 연결 해제 결과 —  U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |

**결과:** 정확 관계 UNLINKED 및 해당 활성 반영 종료 재사용

적용 조건: 정확 명시 해제 및 영향 확인 뒤 동일 사전 평가 사용. 상위 삭제 재사용은 사용자 개별 요청 중복 강제 없음; 외부 삭제 없음.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| K-015의 해당 활성 반영 종료 재사용 | [I11](USER-STORY-FLOWS-RB03.md#flow-i11) | reuse |

### FLOW-K06

**자체 계정 논리 삭제 요청·수락** · lifecycle / base · US47

**Case / 진입 조건:** 정확 본인 계정 삭제 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI08 설정·연결 관리 | K-019 사용자 [FE]: 사용자 · 요청 · 자체 계정 삭제 | single |
| 2 | 처리/이전 화면 | K-020 자체 시스템 [BE]: 자체 시스템 · 검증 · 계정 삭제 요청 및 영향 | single |
| 3 | 처리/이전 화면 | K-021 자체 시스템 [BE]: 자체 시스템 · 제공 · 계정 삭제 영향 안내 | single |
| 4 | UI08 설정·연결 관리 | K-022 사용자 [FE]: 사용자 · 확인 · 계정 삭제 범위 | single |
| 5 | 처리/이전 화면 | K-025 자체 시스템 [BE]: 자체 시스템 · 구성 · 삭제 대상과 진행 업무의 충돌 — 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. / 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. | single |
| 6 | 처리/이전 화면 | K-023 자체 시스템 [BE]: 자체 시스템 · 수락 · 자체 계정 삭제 요청 | single |
| 7 | 처리/이전 화면 | K-024 자체 시스템 [BE]: 자체 시스템 · 차단 · 삭제 대상에 대한 신규 업무와 접근 — 레슨 종료 수락과 동일 원자 경계에서 신규 일반 사용 차단. 부모 lifecycle로 도출; 별도 gate 컬럼 없음. 기존 수락 업무·정확 역사 조회는 독립 권한. 계정/실제 권한 상실 규칙 유지. / 레슨 종료 수락과 동일 원자 경계에서 신규 일반 사용 차단. 부모 lifecycle로 도출; 별도 gate 컬럼 없음. 기존 수락 업무·정확 역사 조회는 독립 권한. 계정/실제 권한 상실 규칙 유지.； K-027 자체 시스템 [BE]: 자체 시스템 · 무효화 · 삭제 계정의 자체 접근권 | same_boundary_or_independent_members |

**결과:** DELETING 및 신규 이용 제한, 자체 세션 사용 불가

적용 조건: 명시 삭제 확인 뒤 정확 사전 영향·신규 충돌 수락 제한·기존 수락 업무 안전 종료/참조 보호 확인 후 삭제 수락. 미충족·불명은 K08 또는 정확 거부/보류; K02/K07 진입은 실제 수락 후.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 수락 업무/유효 참조와 정리 충돌 | [K08](USER-STORY-FLOWS-RB03.md#flow-k08) | policy |
| 필수 소유 객체 정리 및 접근 차단 조건 확보 | [K07](USER-STORY-FLOWS-RB03.md#flow-k07) | dependency |

### FLOW-K07

**계정 소유 객체 정리 및 논리 삭제 확정** · lifecycle / base · US47

**Case / 진입 조건:** 계정 DELETING, 필수 소유 객체·참조 정리 범위와 보호 조건 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-026 자체 시스템 [BE]: 자체 시스템 · 종료 · 삭제 계정의 소유 객체 정리 흐름 | single |
| 2 | 처리/이전 화면 | K-028 자체 시스템 [BE]: 자체 시스템 · 검증 · 계정 논리 삭제 필수 종료 조건 | single |
| 3 | 처리/이전 화면 | N16 자체 시스템 [BE]: 자체 시스템 · 논리 삭제 · 자체 계정의 논리 삭제 상태 | single |
| 4 | 처리/이전 화면 | K-044 자체 시스템 [BE]: 자체 시스템 · 기록 · 삭제·해제·파기 결과 — 실제 정확 삭제/해제/폐기 경계의 최소 typed 기록과 근거를 AC07을 통해 남김. DB 내 권위 변화는 해당 원자 경계와 정합; 실제 외부/물리 증거는 독립. 중복 영수증·기록 강제 없음. 논리 종료로 일괄 파기/보존 만료 추정 금지. | single |
| 5 | 처리/이전 화면 | K-029 자체 시스템 [BE]: 자체 시스템 · 제공 · 계정 삭제 처리 결과 —  U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |

**결과:** 정확 필수 정리 확인 후 계정 DELETED, 물리 파기 독립

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 상위 계정 정리의 기존 선행 조건 유지; 필요한 레슨 관리 종료 재사용, 불필요한 하위 정리 강제 없음 | [K02](USER-STORY-FLOWS-RB03.md#flow-k02) | reuse |
| 소유 계정 연결 종료 계약 재사용, 사용자 요청 반복 강제 아님 | [K03](USER-STORY-FLOWS-RB03.md#flow-k03) | reuse |
| 남은 유효 관리 관계 종료 계약 재사용 | [K04](USER-STORY-FLOWS-RB03.md#flow-k04) | reuse |
| 의존 외부 세션 사용 불가 및 실제 폐기 | [K10](USER-STORY-FLOWS-RB03.md#flow-k10) | reuse |
| 소유 자료의 파기/보존 조건 확인 필요 | [K12](USER-STORY-FLOWS-RB03.md#flow-k12) | dependency |

### FLOW-K09

**외부 접근 권한 철회 요청** · lifecycle / base · US48

**Case / 진입 조건:** 본인 정확 업무용 외부 권한 철회 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI07 업무 진행·결과 상세, UI08 설정·연결 관리 | N17 사용자 [FE]: 사용자 · 요청 · 업무용 외부 접근 권한 철회 | single |
| 2 | 처리/이전 화면 | K-030 자체 시스템 [BE]: 자체 시스템 · 무효화 · 업무용 외부 인증 세션 — Exact current access fence, actual session UNUSABLE; no session remains null; no unrelated cancellation. | single |

**결과:** 정확 외부 세션 사용 불가 및 추가 외부 효과 차단

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용 불가 외부 세션의 실제 폐기 필요 | [K10](USER-STORY-FLOWS-RB03.md#flow-k10) | dependency |

### FLOW-K10

**외부 세션 폐기** · lifecycle / base · US48

**Case / 진입 조건:** 업무 종료/만료/오류/권한 상실, 정확 세션 식별

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-030 자체 시스템 [BE]: 자체 시스템 · 무효화 · 업무용 외부 인증 세션 — Exact current access fence, actual session UNUSABLE; no session remains null; no unrelated cancellation. | single |
| 2 | 처리/이전 화면 | K-031 자체 시스템 [BE]: 자체 시스템 · 폐기 · 서비스 측 외부 인증 비밀 및 접근 자료 — Required cleanup PENDING even pre-session sensitive runtime; no proof from logical block. | single |
| 3 | 처리/이전 화면 | K-034 자체 시스템 [BE]: 자체 시스템 · 검증 · 인증 자료 폐기 완료 여부 — Exact qualified independent proof only DISPOSED; failure/unknown stays PENDING. U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |
| 4 | 처리/이전 화면 | K-035 자체 시스템 [BE]: 자체 시스템 · 기록 · 인증 정리 결과 — Minimal nonsecret generation/scope/cleanup evidence; no grant/cookie/credential. | single |

**결과:** 사용 불가와 실제 폐기 확인 분리, 불명/실패 PENDING

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 공식 허용 서버 측 철회 별도 필요 | [K11](USER-STORY-FLOWS-RB03.md#flow-k11) | branch |
| 폐기 실패/불명 및 별도 허용 확인 경로 | [K16](USER-STORY-FLOWS-RB03.md#flow-k16) | policy |
| 정리 실패/불명으로 운영 알림 조건 충족 | [J16](USER-STORY-FLOWS-RB03.md#flow-j16) | policy |

### FLOW-K11

**외부 서버측 권한 철회** · lifecycle / external — 실제 활성 아님/HOLD · US48

**Case / 진입 조건:** 공식 허용·정확 범위·권한 확인, 철회 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-032 자체 시스템 [BE]: 자체 시스템 · 요청 · 외부 서버 측 세션 철회 — Official permitted provider-side revoke only; no activation H06; local disposal independent. | single |
| 2 | 처리/이전 화면 | K-033 외부 시스템: 외부 시스템 · 철회 · 외부 인증 세션 또는 권한 | single |

**결과:** 실제 외부 권한 상실 근거, 로컬 폐기 별개

### FLOW-K13

**필요 데이터 실제 파기** · lifecycle / policy · 공통/조건부 흐름

**Case / 진입 조건:** 정확 파기 의무/정책/보호 참조 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-038 자체 시스템 [BE]: 자체 시스템 · 판정 · 데이터 물리 파기 필요성 — 실제 물리 폐기 필요성·의무를 먼저 판단하고 대상별 보존/파기 조건 검토. 일괄 기한 없음. H04 HOLD. / 실제 물리 폐기 필요성·의무를 먼저 판단하고 대상별 보존/파기 조건 검토. 일괄 기한 없음. H04 HOLD. | single |
| 2 | 처리/이전 화면 | K-039 자체 시스템 [BE]: 자체 시스템 · 폐기 · 물리 파기가 필요한 데이터/파일 — H04 HOLD; 승인된 대상별 물리 폐기에서 의무·권리·참조·근거·안전·백업과 확인 한계 검증. 실제 인증 폐기는 CP-14 별도. / H04 HOLD; 승인된 대상별 물리 폐기에서 의무·권리·참조·근거·안전·백업과 확인 한계 검증. 실제 인증 폐기는 CP-14 별도. | single |
| 3 | 처리/이전 화면 | K-040 자체 시스템 [BE]: 자체 시스템 · 검증 · 물리 파기 처리 결과 — H04 HOLD; 정확 실제 폐기 결과를 확인. 논리 삭제나 근거 부재를 파기 확인으로 단정하지 않음. / H04 HOLD; 정확 실제 폐기 결과를 확인. 논리 삭제나 근거 부재를 파기 확인으로 단정하지 않음. | single |
| 4 | 처리/이전 화면 | K-044 자체 시스템 [BE]: 자체 시스템 · 기록 · 삭제·해제·파기 결과 — 실제 정확 삭제/해제/폐기 경계의 최소 typed 기록과 근거를 AC07을 통해 남김. DB 내 권위 변화는 해당 원자 경계와 정합; 실제 외부/물리 증거는 독립. 중복 영수증·기록 강제 없음. 논리 종료로 일괄 파기/보존 만료 추정 금지. | single |

**결과:** 실제 정확 대상 파기와 판정, 지정자 파기 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실제 파기 결과 미확인 | [K16](USER-STORY-FLOWS-RB03.md#flow-k16) | policy |

### FLOW-K14

**운영 기록 정리** · lifecycle / policy · 공통/조건부 흐름

**Case / 진입 조건:** 확정된 보존 종료 및 필요한 파기/비식별 조건

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-043 자체 시스템 [BE]: 자체 시스템 · 정리 · 보존 목적이 종료된 운영 기록 — H04/H05 HOLD; 운영 기록 목적 종료와 필요성/의무에 따른 별도 정리. 기존 사실·판단 근거 보호. / H04/H05 HOLD; 운영 기록 목적 종료와 필요성/의무에 따른 별도 정리. 기존 사실·판단 근거 보호. | single |
| 2 | 처리/이전 화면 | K-044 자체 시스템 [BE]: 자체 시스템 · 기록 · 삭제·해제·파기 결과 — 실제 정확 삭제/해제/폐기 경계의 최소 typed 기록과 근거를 AC07을 통해 남김. DB 내 권위 변화는 해당 원자 경계와 정합; 실제 외부/물리 증거는 독립. 중복 영수증·기록 강제 없음. 논리 종료로 일괄 파기/보존 만료 추정 금지. | single |

**결과:** 정확 기록 정리 및 최소 근거

### FLOW-K15

**자체 세션 실제 정리** · lifecycle / policy · 공통/조건부 흐름

**Case / 진입 조건:** 자체 세션 UNUSABLE, 별도 정책 확정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N18 자체 시스템 [BE]: 자체 시스템 · 폐기 · 정리가 필요한 자체 이용 세션 자료 | single |
| 2 | 처리/이전 화면 | K-034 자체 시스템 [BE]: 자체 시스템 · 검증 · 인증 자료 폐기 완료 여부 — Exact qualified independent proof only DISPOSED; failure/unknown stays PENDING. U13 accepted receipt vs current closure, external result and actual disposal distinct; current authorization required. | single |
| 3 | 처리/이전 화면 | K-035 자체 시스템 [BE]: 자체 시스템 · 기록 · 인증 정리 결과 — Minimal nonsecret generation/scope/cleanup evidence; no grant/cookie/credential. | single |

**결과:** 정확 자체 세션 정리 확인, 기본 정책 미확정

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 자체 정리 결과 미확인 | [K16](USER-STORY-FLOWS-RB03.md#flow-k16) | policy |

## 비정상적인 상황 (Error → 예외처리)

### FLOW-A03

**가입·로그인·접근 불가** · error / base · US01

**Case / Error:** 가입/인증/접근 검증 결과 불충족 또는 불명

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | A-007 자체 시스템 [BE]: 자체 시스템 · 거부 · 자체 인증 또는 접근 요청 | single |

**예외처리 및 결과:** 정확 거부/불명 및 조치 제공, 계정/세션 성공 생성 없음

### FLOW-B06

**자료 권리 확인** · error / base · US09

**Case / Error:** 자료 검증에서 사용자 확인 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집 | B-005 사용자 [FE]: 사용자 · 확인 · 레슨 자료 사용 권한 — Optional explicit assertion when needed; A14 CONFIRM_RIGHTS existing material without reupload; separate qualified check and external publication. | single |
| 2 | 처리/이전 화면 | B-004 자체 시스템 [BE]: 자체 시스템 · 검증 · 레슨 자료 — Verified bytes/MIME/type/rights and exact internal scope; bare user assertion not proof. | single |

**예외처리 및 결과:** 사용자 확인과 검증 결과 구별, 부족하면 첨부 미적용

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 권리 검증 충족 시 B-006 적용 단계만, 자료 확보 재호출 강제 없음 | [B05](USER-STORY-FLOWS-RB03.md#flow-b05) | resume_stage |

### FLOW-B17

**저장 검증 실패·충돌** · error / base · US14

**Case / Error:** 저장 요청 검증 결과 위반 또는 충돌

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | B-025 자체 시스템 [BE]: 자체 시스템 · 거부 · 충돌한 저장 요청 | single |
| 2 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**예외처리 및 결과:** 정확 충돌/거부 또는 불명 분리; 기존 서버/로컬 유효값 보호, 닫힌 초안 복원 안내 금지.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 충돌 후 기존 명령/현재 값 확인 의사 | [B18](USER-STORY-FLOWS-RB03.md#flow-b18) | new_request |

### FLOW-C03

**지원 불가·선행 조건 안내** · error / base · US15

**Case / Error:** 선택 후보 지원/필수조건 미충족 또는 미확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | C-011 자체 시스템 [BE]: 자체 시스템 · 제공 · 준비 불가 업무와 사유 | single |

**예외처리 및 결과:** 정확 제한과 조치 제공, 후보 미수락

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 후보 제외 의사 또는 준비 불가 확정 | [C04](USER-STORY-FLOWS-RB03.md#flow-c04) | branch |
| 등록 관련 선행 조건 미충족 | [C06](USER-STORY-FLOWS-RB03.md#flow-c06) | branch |
| 직접 수행 안내 필요 및 사용자 요청 | [J18](USER-STORY-FLOWS-RB03.md#flow-j18) | branch |
| 준비 불가 확정, 사용자 제외 의사 없더라도 정확 미수락 후보 종료 | [C10](USER-STORY-FLOWS-RB03.md#flow-c10) | branch |

### FLOW-C04

**사용자 제외 후 미수락 후보 준비 종료** · error / base · US16

**Case / Error:** 정확 후보 제외 의사 및 업무 미수락

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록 | C-012 사용자 [FE]: 사용자 · 제거 · 준비할 업무 후보 | single |
| 2 | 처리/이전 화면 | C-014 자체 시스템 [BE]: 자체 시스템 · 종료 · 미수락 업무 준비 — PREPARING 미수락 후보의 명시 제외/거절 또는 검증된 준비 불가 등 기존 종료 조건; 종료된 정확 후보의 준비/승인 근거 비활성화 및 사유, ST01 ENDED. 미수락 목표의 O39 결과·O48 시도/claim 생성 금지. 레슨 종료는 해당 후보 신규 이용 차단 원인 중 하나이며 이미 수락된 업무 종료/취소 아님. | single |

**예외처리 및 결과:** 사용자 제외가 해당 준비 종료로 이어지는 경우만 C-014; 수락 결과·집계 없음

### FLOW-D07

**필수 정보 누락과 확인 요청** · error / base · US19

**Case / Error:** 정확 필수 조건 불충족, 사용자 사실 결정 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-013 자체 시스템 [BE/D·ML]: 자체 시스템 · 차단 · 검증 불충족 업무 후보 | single |
| 2 | 처리/이전 화면 | D-014 자체 시스템 [BE/D·ML]: 자체 시스템 · 요청 · 부족하거나 불확실한 정보 | single |
| 3 | UI05 외부 업무 준비 공간 | D-015 사용자 [FE]: 사용자 · 제공 · 필요한 보완 정보 | single |
| 4 | 처리/이전 화면 | D-020 자체 시스템 [BE/D·ML]: 자체 시스템 · 변경 · 업무용 보완값 | single |
| 5 | 처리/이전 화면 | D-023 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 변경된 업무 정보 — Exact affected input/source/rule/rights/impact revalidation; no whole-lesson rewrite or blanket invalidation; stale projection not current approval basis. | single |
| 6 | 처리/이전 화면 | D-024 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 업무 정보 검증 결과 | single |

**예외처리 및 결과:** 보완된 항목과 재검증 결과, 미해소 시 실행 불가

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 재검증 후 필요한 정보 다시 구성, 같은 변경 없는 값 재사용 가능 | [D01](USER-STORY-FLOWS-RB03.md#flow-d01) | resume_stage |
| 사용자가 보완값 내부 재사용 선택 | [D11](USER-STORY-FLOWS-RB03.md#flow-d11) | new_request |

### FLOW-D09

**제약 충돌 대안 선택** · error / base · US19

**Case / Error:** 허용된 대안과 차이·영향 존재

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-017 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 제약 충돌의 해결 선택지 | single |
| 2 | UI05 외부 업무 준비 공간 | D-018 사용자 [FE]: 사용자 · 선택 · 제약 충돌 해결안 — Select exact currently offered alternative_ref with current prep_token; server resolves qualified answer patch; stale/foreign ref rejected; no automatic confirmation or arbitrary replacement. | single |
| 3 | 처리/이전 화면 | D-020 자체 시스템 [BE/D·ML]: 자체 시스템 · 변경 · 업무용 보완값 | single |
| 4 | 처리/이전 화면 | D-023 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 변경된 업무 정보 — Exact affected input/source/rule/rights/impact revalidation; no whole-lesson rewrite or blanket invalidation; stale projection not current approval basis. | single |
| 5 | 처리/이전 화면 | D-024 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 업무 정보 검증 결과 | single |

**예외처리 및 결과:** 사용자 선택 범위의 적용값 재검증

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 사용자 대안 거절 | [D10](USER-STORY-FLOWS-RB03.md#flow-d10) | branch |
| 대안 선택값 적용 후 재검증 | [D01](USER-STORY-FLOWS-RB03.md#flow-d01) | resume_stage |
| 사용자가 보완값 내부 재사용 선택 | [D11](USER-STORY-FLOWS-RB03.md#flow-d11) | new_request |

### FLOW-D10

**사용자 대안 거절로 준비 제한** · error / base · US19

**Case / Error:** 사용자가 제공된 대안을 거절함; 해당 조건의 유효 대안 없음 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | D-019 사용자 [FE]: 사용자 · 거절 · 보완 또는 대체 조건 — Decline option locally; unresolved required issue remains blocked; explicit candidate exclusion/end is distinct W02 action. | single |
| 2 | 처리/이전 화면 | D-025 자체 시스템 [BE/D·ML]: 자체 시스템 · 차단 · 유효한 대안이 없는 업무 준비 | single |

**예외처리 및 결과:** 정확 영향 업무 미실행/미수락, 다른 목표 정책 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 이후 새로운 준비 요청, 이전 외부 효과 없음 | [D12](USER-STORY-FLOWS-RB03.md#flow-d12) | new_request |
| 사용자 거절 후 정확 미수락 준비 종료 | [C10](USER-STORY-FLOWS-RB03.md#flow-c10) | branch |

### FLOW-E05

**잘못된 계정 선택·확인** · error / base · US22

**Case / Error:** 계정 불일치 또는 복수 후보

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | E-012 사용자 [FE]: 사용자 · 선택 · 외부 계정 — Select exact verified account, no inferred permission or stale access reuse. | single |
| 2 | UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | N07 사용자 [FE]: 사용자 · 확인 · 인증된 외부 계정 — User confirmation intent only, A20 explicit link or W02 exact selected account; no automatic retarget. | single |

**예외처리 및 결과:** 정확 선택 확인, 재인증/권한 검증 필요 시 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 계정의 새 직접 인증 필요 | [E02](USER-STORY-FLOWS-RB03.md#flow-e02) | new_request |
| 이미 정확 인증 근거 있으면 필요한 검증 단계만 | [E04](USER-STORY-FLOWS-RB03.md#flow-e04) | resume_stage |

### FLOW-E06

**인증·권한 불가로 효과 차단** · error / base · US22

**Case / Error:** 필수 인증·권한·세션 미충족/불명

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-013 자체 시스템 [BE]: 자체 시스템 · 차단 · 외부 권한 불충족 업무 — Block only exact affected protected access/effect; public allowed read independent. | single |
| 2 | 처리/이전 화면 | E-021 자체 시스템 [BE]: 자체 시스템 · 종료 · 인증 불가 업무 — Unaccepted candidate ends/held via existing path, no accepted result fabricated; accepted safe result/end only, U11/U12. | single |

**예외처리 및 결과:** 미수락이면 C-014, 수락 업무면 종료 결과 경로 재사용

적용 조건: 재사용 후보 경로에만 W05-Q08/Q09 적용; 미승인/불명/허용 미확인 시 공유 금지, 기존 직접 인증 가능 경로만 안내/적용. 각 플랫폼 권한 및 변경 업무 승인 별도. 실제 재사용 구현·활성 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 수락된 업무 안전 종료 및 목표 판정, 실제 미도달 근거 별도 | [J03](USER-STORY-FLOWS-RB03.md#flow-j03) | reuse |
| 확보했던 외부 세션 정리 필요 | [K10](USER-STORY-FLOWS-RB03.md#flow-k10) | dependency |
| 별도 정책상 새 인증 허용 및 새 의사 | [E07](USER-STORY-FLOWS-RB03.md#flow-e07) | policy |
| 미수락 인증 불가 준비 종료, 사용자 제외 동작 강제 금지 | [C10](USER-STORY-FLOWS-RB03.md#flow-c10) | reuse |

### FLOW-F05

**대상 식별 불충분 보완** · error / base · US24

**Case / Error:** 정확 대상/권한 근거 부족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | F-012 자체 시스템 [BE]: 자체 시스템 · 요청 · 불명확한 외부 대상의 확인 | single |
| 2 | UI05 외부 업무 준비 공간 | F-013 사용자 [FE]: 사용자 · 확인 · 관리할 외부 대상 — Exact selected candidate intent, W02/A23 separate permitted operation. | single |

**예외처리 및 결과:** 사용자 선택 근거 확보, 시스템 검증 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 허용된 최소 추가 권한 근거 필요 | [F06](USER-STORY-FLOWS-RB03.md#flow-f06) | branch |
| 사용자가 잘못된 후보 거절 | [F07](USER-STORY-FLOWS-RB03.md#flow-f07) | branch |
| 대상 후보 재확인, 필요한 식별/권한 단계만 | [F02](USER-STORY-FLOWS-RB03.md#flow-f02) | resume_stage |

### FLOW-F06

**외부 대상 권한 증거 보완** · error / external — 실제 활성 아님/HOLD · US24

**Case / Error:** 허용된 최소 근거 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | N09 사용자 [FE]: 사용자 · 제공 · 필요한 외부 대상 권한 확인 근거 — Minimum permitted clue/verified direct evidence; no raw secret or arbitrary unverified evidence upload. | single |
| 2 | 처리/이전 화면 | F-009 자체 시스템 [BE]: 자체 시스템 · 식별 · 외부 등록물 및 상위 관계 — Qualified kind/namespace/native key and required parent/account scope; public identity separate. | single |
| 3 | 처리/이전 화면 | F-010 자체 시스템 [BE]: 자체 시스템 · 검증 · 외부 등록물 관리 권한 — Current exact management permission independent of identity and user report. | single |

**예외처리 및 결과:** 비민감 근거로 재검증, 사용자 진술만으로 권한 확정 금지

### FLOW-F07

**잘못된 후보 제외** · error / base · US24

**Case / Error:** 정확하지 않은 후보 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | N08 사용자 [FE]: 사용자 · 거절 · 잘못 식별된 외부 대상 — Exclude exact candidate locally or W02; no auto alternative. | single |

**예외처리 및 결과:** 정확 후보 제외 또는 재확인, 다른 대상 자동 선택 금지

### FLOW-F09

**관리 연결 거부** · error / base · US25

**Case / Error:** 식별/권한/지원 조건 불충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | F-023 자체 시스템 [BE]: 자체 시스템 · 거부 · 불명확한 외부 대상 연결 요청 — Unverified/unsafe candidate not linked; precise reason. | single |

**예외처리 및 결과:** 관계 확정 금지 및 조치 제공

### FLOW-G07

**승인 거절 또는 변경 요청** · error / base · US29

**Case / Error:** 사용자 승인 거절/변경 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | G-011 사용자 [FE]: 사용자 · 거절 · 최종 정보 또는 실행 범위 — Decline not execution; local or explicit W02 exclusion/end before acceptance. | single |

**예외처리 및 결과:** 해당 승인 없음, 제외/재준비 선택

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 해당 후보 제외/준비 종료 | [C04](USER-STORY-FLOWS-RB03.md#flow-c04) | branch |
| 변경된 정보로 새 준비 요청 | [D12](USER-STORY-FLOWS-RB03.md#flow-d12) | new_request |

### FLOW-G10

**미수락 실행 거부** · error / base · US30

**Case / Error:** 수락 전 필수 조건·승인·권한 불충족/미확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-018 자체 시스템 [BE]: 자체 시스템 · 거부 · 승인되지 않거나 조건이 불충족된 실행 | single |

**예외처리 및 결과:** 새 외부 효과 없음, 미수락 집계 제외

적용 조건: 새 수락은 사전 삭제/해제 경합 검증 포함. 이미 수락된 업무 시작/계속은 기존 승인 고정·실제 권한/안전 검증과 독립. 새 접근/효과 허가로 해석하지 않음.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 미수락 거부로 준비 종료 조건 성립한 경우만 | [C10](USER-STORY-FLOWS-RB03.md#flow-c10) | branch |

### FLOW-G12

**같은 명령 키 다른 내용** · error / base · US30

**Case / Error:** 중복 검증에서 내용 불일치 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-024 자체 시스템 [BE]: 자체 시스템 · 거부 · 동일 식별자의 상이한 요청 — Same key different digest rejects new occurrence only, no mutation of old command/result. | single |

**예외처리 및 결과:** 충돌 거부, 자동 새 키 생성 없음

### FLOW-H14

**실행 오류 영향 범위 차단** · error / base · US41

**Case / Error:** 실행 오류·안전 조건 상실 또는 불명 효과

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-028 자체 시스템 [BE]: 자체 시스템 · 중단 · 오류 영향 범위의 외부 효과 시도 — ; U14: Stop exact affected/unsafe dependent additional effects; no auto retry/rollback; verify outcomes separately. | single |

**예외처리 및 결과:** 정확 영향 효과의 추가 실행 차단, 이후 판정 경로

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 추가 조회 안전하고 허용 | [H15](USER-STORY-FLOWS-RB03.md#flow-h15) | branch |
| 추가 확인 불가 또는 충분한 종료 근거 | [J03](USER-STORY-FLOWS-RB03.md#flow-j03) | branch |
| 복구 가능 내부 오류 검토 정책 대상 | [J13](USER-STORY-FLOWS-RB03.md#flow-j13) | policy |
| 일괄 개별 오류/공통 의존 평가 정책 | [J15](USER-STORY-FLOWS-RB03.md#flow-j15) | policy |
| 정확 문제 분류/조치 안내 | [J07](USER-STORY-FLOWS-RB03.md#flow-j07) | dependency |

### FLOW-I15

**조회 오류·불명 안내** · error / base · US34

**Case / Error:** 조회 BLOCKED/ERROR/UNKNOWN

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-027 자체 시스템 [BE]: 자체 시스템 · 제공 · 조회 불가·오류 정보 — Unknown/error/partial vs complete empty and historical receipt separate. | single |

**예외처리 및 결과:** 현재 미확인과 이전 확인값 구별

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 조회 업무 결과 제공 필요, 미확인 유지 | [I14](USER-STORY-FLOWS-RB03.md#flow-i14) | dependency |

### FLOW-I16

**부분 효과 또는 증거 충돌 기록** · error / base · US38

**Case / Error:** 복합 효과 일부 확인 또는 상충 증거

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-103 자체 시스템 [BE]: 자체 시스템 · 기록 · 개별 목표 안의 확인된 외부 효과 및 미확인 효과 | single |

**예외처리 및 결과:** 확인된 효과만 기록, 전체 성공 추정 금지

### FLOW-J07

**문제 분류 및 사용자 조치 안내** · error / base · US41

**Case / Error:** 실행 오류/심사 반려/불일치/조회 불가

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-012 자체 시스템 [BE]: 자체 시스템 · 분류 · 확인된 업무 문제 — ; U14: Stage, cause and confirmed/possible impact independent; EP precedence and current exact safety. | single |
| 2 | 처리/이전 화면 | J-013 자체 시스템 [BE]: 자체 시스템 · 제공 · 문제 사유와 후속 조치 후보 — ; U14: Current verified relevant action/guide only; do not manufacture solution or require retry. | single |
| 3 | UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세 | J-014 사용자 [FE]: 사용자 · 확인 · 심사 반려 또는 정보 불일치 — ; U14: W05 scoped current error/observation and A25 historical detail via UI07; later rejection not prior result rewrite. | single |

**예외처리 및 결과:** 정확 문제/범위/필요 조치 확인, 성공 상태 임의 변경 없음

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 대행 불가/직접 절차 가이드 요청 | [J18](USER-STORY-FLOWS-RB03.md#flow-j18) | new_request |
| 종료된 결과의 새 독립 목표 선택, 불명은 확인 우선 | [J12](USER-STORY-FLOWS-RB03.md#flow-j12) | new_request |

### FLOW-J11

**효과 불명 중복 변경 차단** · error / base · US41

**Case / Error:** 동일 효과 발생 여부 불명/증거 충돌

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-018 자체 시스템 [BE]: 자체 시스템 · 차단 · 효과 미확인 상태의 중복 변경 요청 — ; U14: Exact unresolved conflicting command/effect fence; simple read failure not same-effect unknown; no release by timeout/incident. | single |

**예외처리 및 결과:** 정확 영향 효과 중복 쓰기 차단

### FLOW-J13

**안전 내부 재시도 판정** · error / policy · 공통/조건부 흐름

**Case / Error:** 복구 가능 오류 및 정확 효과 경계 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-021 자체 시스템 [BE]: 자체 시스템 · 판정 · 안전한 내부 재시도 허용 여부 | single |

**예외처리 및 결과:** 안전 내부 처리 정책 판정, 미확정이면 실행 금지

적용 조건: CP-03/04 공통 판단 적용 및 정확 영향을 기록. 자동 재시도 0회, 독립 안전과 계속 정책 미적용 시 차단, 운영 자동 알림 비활성; 담당 상세 적용 검증은 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 별도 정책 허용 및 외부 추가 효과 없음 | [J14](USER-STORY-FLOWS-RB03.md#flow-j14) | policy |

### FLOW-J15

**일괄 오류 영향 평가** · error / policy · 공통/조건부 흐름

**Case / Error:** 개별 오류 및 의존 범위 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-023 자체 시스템 [BE]: 자체 시스템 · 판정 · 일괄 업무의 오류 영향 범위 | single |

**예외처리 및 결과:** 정확 영향을 받는 목표, 전체/개별 계속 정책 보류

적용 조건: CP-03/04 공통 판단 적용 및 정확 영향을 기록. 자동 재시도 0회, 독립 안전과 계속 정책 미적용 시 차단, 운영 자동 알림 비활성; 담당 상세 적용 검증은 HOLD.

### FLOW-J18

**대행 불가 직접 절차 가이드** · error / base · US44

**Case / Error:** 대행 불가/보류/직접 절차 필요 및 사용자 요청

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세 | N23 사용자 [FE]: 사용자 · 요청 · 대행 불가 또는 직접 절차의 사용자 가이드 — ; U14: Existing verified guide only, no inferred permission or completion. | single |
| 2 | 처리/이전 화면 | M-003 자체 시스템 [BE]: 자체 시스템 · 제공 · 대행 불가 또는 직접 절차의 사용자 가이드 — 정확 직접 확인 안내 제공 및 허용된 최소 제공 기록. 안내 생성/전달/확인과 외부 결과의 적격 확인은 독립; 보존 시작 시계나 자동 파기/claim 해제 없음. / 정확 직접 확인 안내 제공 및 허용된 최소 제공 기록. 안내 생성/전달/확인과 외부 결과의 적격 확인은 독립; 보존 시작 시계나 자동 파기/claim 해제 없음. | single |

**예외처리 및 결과:** 확인된 이유·필요 정보·직접 절차·미확인 범위, 대행 완료 아님

### FLOW-K08

**삭제 대상과 수락 업무 충돌** · error / policy · 공통/조건부 흐름

**Case / Error:** 삭제 범위의 자료/권한/레슨에 수락 업무 의존

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | K-025 자체 시스템 [BE]: 자체 시스템 · 구성 · 삭제 대상과 진행 업무의 충돌 — 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. / 현재 확인 범위와 실제 경합 및 보호 가능성 검증. 기존 수락 업무·공유 참조 존재 자체만으로 차단하지 않음. 레슨 관리 종료와 실제 관계 해제·자료 파기의 영향을 구별. | single |

**예외처리 및 결과:** 정확 참조 보호/안전 처리/경합 판단; LESSON_RETIRE는 기존 수락 종료 자체를 강제하지 않음, 실제 안전 불명만 해당 범위 보류

### FLOW-C10

**준비 불가의 시스템 종료** · error / base · US16

**Case / Error:** 정확 미수락 준비 후보의 조건 해소 불가 확인; 사용자 제외 동작 불필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | C-014 자체 시스템 [BE]: 자체 시스템 · 종료 · 미수락 업무 준비 — PREPARING 미수락 후보의 명시 제외/거절 또는 검증된 준비 불가 등 기존 종료 조건; 종료된 정확 후보의 준비/승인 근거 비활성화 및 사유, ST01 ENDED. 미수락 목표의 O39 결과·O48 시도/claim 생성 금지. 레슨 종료는 해당 후보 신규 이용 차단 원인 중 하나이며 이미 수락된 업무 종료/취소 아님. | single |

**예외처리 및 결과:** 미수락 준비 종료, 수락 목표 결과 생성 없음

### FLOW-D13

**유효 대안 없음의 시스템 차단** · error / base · US19

**Case / Error:** 필수 제약 불해소 및 유효 대안 부재 확인; 사용자 거절 불필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | D-025 자체 시스템 [BE/D·ML]: 자체 시스템 · 차단 · 유효한 대안이 없는 업무 준비 | single |

**예외처리 및 결과:** 정확 영향 업무 준비 차단/조치 안내

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 미수락 준비 종료 조건 충족 | [C10](USER-STORY-FLOWS-RB03.md#flow-c10) | branch |
| 이후 새로운 준비 요청 의사 | [D12](USER-STORY-FLOWS-RB03.md#flow-d12) | new_request |

## 반복/후속 확인

### FLOW-A07

**자체 접근 복구** · repeat / base · US04

**Case / 진입 조건:** 접근 불가 및 허용된 복구 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI01 자체 인증 | A-014 사용자 [FE]: 사용자 · 요청 · 자체 접근 복구 | single |
| 2 | 처리/이전 화면 | A-015 자체 시스템 [BE]: 자체 시스템 · 검증 · 접근 복구 증거 | single |
| 3 | 처리/이전 화면 | A-016 자체 시스템 [BE]: 자체 시스템 · 변경 · 자체 계정 접근 수단 | single |
| 4 | 처리/이전 화면 | A-101 자체 시스템 [BE]: 자체 시스템 · 제공 · 자체 계정 생성·변경·복구 처리 결과 | single |

**결과:** 검증된 인증 수단 변경, 새 로그인 별도

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 복구 검증 불충족/불명 | [A03](USER-STORY-FLOWS-RB03.md#flow-a03) | branch |
| 복구 완료 후 사용자 새 로그인 | [A02](USER-STORY-FLOWS-RB03.md#flow-a02) | new_request |

### FLOW-B18

**저장 결과 불명·동일 명령 재조회** · repeat / base · US14

**Case / 진입 조건:** 응답 불명 또는 충돌, 사용자 재확인 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | B-026 사용자 [FE]: 사용자 · 요청 · 저장 결과 확인 — A15 exact DRAFT_SAVE/LATEST_COMMIT/DRAFT_DISCARD command result and safe A09/A10 current views. | single |
| 2 | 처리/이전 화면 | B-027 자체 시스템 [BE]: 자체 시스템 · 조회 · 기존 내부 저장 명령의 처리 결과 — Historical exact receipt independent of current copies; missing/expired not no-effect proof. | single |
| 3 | 처리/이전 화면 | B-024 자체 시스템 [BE]: 자체 시스템 · 제공 · 내부 저장 결과 | single |

**결과:** A15 정확 과거 명령 영수증과 A10/A09 현재 값 독립 확인; 동일 값은 과거 성공 근거 아님, 자동 새 쓰기 금지.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 현재 정보 확인 후 편집 기준 선택 | [B19](USER-STORY-FLOWS-RB03.md#flow-b19) | new_request |

### FLOW-B19

**충돌 해결 후 새 작성 기준 선택** · repeat / base · US14

**Case / 진입 조건:** 현재 값과 기존 명령 확인, 사용자 선택

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI04 레슨 작성·편집 | B-028 사용자 [FE]: 사용자 · 선택 · 편집 기준 정보 — 정상 복귀는 선택한 기존 저장본 기준을 복원, 새 충돌·기준 변경·로컬/서버 차이가 실제 있는 경우에만 사용자 명시 재선택. 최신 기준/정확 edit와 세대 다시 확인. 조회/선택은 자동 저장·병합 아님. / A10 saved base vs current latest; explicit reselection/rebase only on conflict; no normal extra choice or auto-merge. | single |

**결과:** 실제 충돌/기준 변경에 대한 명시 선택; 새 저장 시 정확 현재 basis/CAS 재검증, 자동 병합/재생 없음.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 명시 확정 저장 의사 및 새 검증 | [B14](USER-STORY-FLOWS-RB03.md#flow-b14) | new_request |
| 새 명시 임시저장 의사 및 새 검증 | [B11](USER-STORY-FLOWS-RB03.md#flow-b11) | new_request |

### FLOW-B21

**미저장 로컬 복구 후보** · repeat / conditional_detail_hold — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** SC01 조건부 지원 허용. 실제 안전/편의성/실현 가능·IF 검증 및 필요한 활성 승인 후, 정확 미저장 복구 필요 문맥에 한정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | B-104 사용자 [FE]: 사용자 · 선택 · 미저장 로컬 편집 정보 복귀 | single |

**결과:** 정확 작성분 복귀(편집 문맥), 서버 저장/최신 확정/반영/업무 승인 독립. 지원 미확인/실패 시 기존 서버 편집본 경로 유지.

### FLOW-C05

**수락 전 선택 변경** · repeat / base · US16

**Case / 진입 조건:** 미수락 선택 변경 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록 | C-008 사용자 [FE]: 사용자 · 변경 · 실행 전 업무 선택 집합 | single |

**결과:** 실질 승인 내용 변경이면 N11 적용, 수락 후 변경 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 선택으로 준비 요청, 이전 조건/승인 보존하지 않음 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | new_request |

### FLOW-D03

**해석 오류 정정** · repeat / base · US18

**Case / 진입 조건:** 사용자가 잘못된 해석·값 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI04 레슨 작성·편집, UI05 외부 업무 준비 공간 | N03 사용자 [FE]: 사용자 · 변경 · 잘못 구조화된 레슨 정보 — Explicit local correction/selection; typed save or work-only W02 separately, revalidation affected scope only. | single |
| 2 | 처리/이전 화면 | D-020 자체 시스템 [BE/D·ML]: 자체 시스템 · 변경 · 업무용 보완값 | single |
| 3 | 처리/이전 화면 | D-023 자체 시스템 [BE/D·ML]: 자체 시스템 · 검증 · 변경된 업무 정보 — Exact affected input/source/rule/rights/impact revalidation; no whole-lesson rewrite or blanket invalidation; stale projection not current approval basis. | single |
| 4 | 처리/이전 화면 | D-024 자체 시스템 [BE/D·ML]: 자체 시스템 · 제공 · 업무 정보 검증 결과 | single |

**결과:** 정확 업무 후보값 보완, 영향 범위 재검증

### FLOW-D12

**준비 실패 후 새 준비** · repeat / base · US21

**Case / 진입 조건:** 외부 효과 전 준비 실패/조건 변경

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI06 외부 업무 목록 | N04 사용자 [FE]: 사용자 · 요청 · 실패한 정보 준비의 재수행 | single |
| 2 | UI02 내 레슨 목록, UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI08 설정·연결 관리, UI07 업무 진행·결과 상세 | C-013 사용자 [FE]: 사용자 · 요청 · 선택 업무의 정보 준비 | single |
| 3 | 처리/이전 화면 | C-009 자체 시스템 [BE]: 자체 시스템 · 구성 · 업무별 준비 단위 | single |

**결과:** 새 준비 문맥, 이전 종료 실행 재개 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 준비의 정확 기준/대상 확보 | [D01](USER-STORY-FLOWS-RB03.md#flow-d01) | dependency |

### FLOW-E03

**추가 인증** · repeat / external — 실제 활성 아님/HOLD · US22

**Case / 진입 조건:** 플랫폼 추가 인증 요구 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | E-005 사용자 [FE]: 사용자 · 수행 · 추가 외부 본인인증 — Additional provider auth challenge exact attempt/HUMAN; not independent new auth activation. | single |
| 2 | 처리/이전 화면 | E-004 외부 시스템: 외부 시스템 · 판정 · 외부 인증 시도 | single |
| 3 | 처리/이전 화면 | E-006 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 인증 결과 — Independent auth attempt outcome, FINISH fences human first; auth success not actual session/permission. | single |

**결과:** 정확 인증 시도의 추가 응답 결과

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 추가 인증 성공 및 세션 확보 조건 | [E04](USER-STORY-FLOWS-RB03.md#flow-e04) | branch |
| 추가 인증 거절/불명 또는 해소 불가 | [E06](USER-STORY-FLOWS-RB03.md#flow-e06) | branch |

### FLOW-E07

**새 외부 인증** · repeat / policy · 공통/조건부 흐름

**Case / 진입 조건:** 실패/만료 후 새 인증 허용 조건 별도 확정

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | E-020 사용자 [FE]: 사용자 · 수행 · 새 외부 인증 | single |
| 2 | 처리/이전 화면 | E-004 외부 시스템: 외부 시스템 · 판정 · 외부 인증 시도 | single |
| 3 | 처리/이전 화면 | E-006 자체 시스템 [BE]: 자체 시스템 · 판정 · 외부 인증 결과 — Independent auth attempt outcome, FINISH fences human first; auth success not actual session/permission. | single |

**결과:** 새 인증 시도, 종료된 업무 재개 아님

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 인증 성공 및 세션 확보 | [E04](USER-STORY-FLOWS-RB03.md#flow-e04) | branch |

### FLOW-G08

**수락 전 승인 기준 변경 및 재승인** · repeat / base · US29

**Case / 진입 조건:** 실질 승인 내용 변경, 업무 미수락

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간 | G-007 사용자 [FE]: 사용자 · 요청 · 승인 전 정보 변경 — Exact unaccepted change/reprepare; only affected live review invalidated. | single |
| 2 | 처리/이전 화면 | N11 자체 시스템 [BE]: 자체 시스템 · 무효화 · 기존 승인 효력 | single |
| 3 | 처리/이전 화면 | G-019 자체 시스템 [BE]: 자체 시스템 · 요청 · 변경된 조건에 대한 재확인 및 재승인 | single |
| 4 | UI05 외부 업무 준비 공간 | G-020 사용자 [FE]: 사용자 · 승인 · 재준비된 실행 정보와 범위 — Reapprove exact materially affected current basis only before admission. | single |
| 5 | 처리/이전 화면 | G-012 자체 시스템 [BE]: 자체 시스템 · 고정 · 승인된 업무 정보 및 범위 | single |

**결과:** 새 준비/정보 승인 충족 후 새 고정 후보, 기존 승인 자동 재사용 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 준비 및 재검증을 G-020 전에 수행 | [D12](USER-STORY-FLOWS-RB03.md#flow-d12) | dependency |
| 필요한 정보 승인과 범위 재승인, 기존 근거 무효 | [G04](USER-STORY-FLOWS-RB03.md#flow-g04) | reuse |

### FLOW-G11

**같은 명령 키 및 같은 내용 재전달** · repeat / base · US30

**Case / 진입 조건:** 중복 검증에서 동일 명령 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | G-023 자체 시스템 [BE]: 자체 시스템 · 제공 · 동일 명령의 기존 처리 결과 — Same exact key+digest replay before stale current data; no new mutation. | single |

**결과:** 기존 처리/결과 반환, 추가 외부 효과 없음

### FLOW-I12

**새 관측과 이전 확인값 비교** · repeat / base · US39

**Case / 진입 조건:** 같은 범위 새 관측/미확인 확인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | I-024 자체 시스템 [BE]: 자체 시스템 · 비교 · 새 관측값과 이전 확인 정보 — 동일 정확 대상/바인딩/필드/단위의 새 적격 관측 및 이전 독립 확인값을 비교. 조회 실패/미확인/오래됨은 별도 UNKNOWN·비교 불가 표시; 기존 확인값 덮어쓰기 금지. 비교는 APPLIED 변경 권한 아님. | single |

**결과:** 차이·비교 불가와 시점, 기존값 자동 덮어쓰기 금지

### FLOW-J08

**종료 결과 불명 후속 확인 요청** · repeat / base · US42

**Case / 진입 조건:** 원래 종료 UNKNOWN 목표 또는 종료 목표의 정확 미확인 효과, 사용자 확인 의사

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI05 외부 업무 준비 공간, UI07 업무 진행·결과 상세 | J-015 사용자 [FE]: 사용자 · 요청 · 기존 결과 미확인에 대한 후속 조회 — 사용자가 원래 ENDED UNKNOWN 또는 원래 종료 목표의 정확 미해결 개별 효과를 지정. 기존 목표의 결과 판정과 독립; 삭제 레슨에서 새 레슨 관리 금지. / 사용자가 원래 ENDED UNKNOWN 또는 원래 종료 목표의 정확 미해결 개별 효과를 지정. 기존 목표의 결과 판정과 독립; 삭제 레슨에서 새 레슨 관리 금지. | single |
| 2 | 처리/이전 화면 | I-002 자체 시스템 [BE]: 자체 시스템 · 구성 · 요청된 외부 조회 범위 | single |

**결과:** 정확 원래 결과/효과의 새 독립 READ 범위, 삭제 레슨 연결 재생성·기존 재실행 없음

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 정확 조회 및 필요 새 인증, 외부 변경 없음 | [J09](USER-STORY-FLOWS-RB03.md#flow-j09) | dependency |

### FLOW-J09

**기존 미확인 효과의 근거 조회** · repeat / external — 실제 활성 아님/HOLD · US42

**Case / 진입 조건:** 후속 조회 요청, 정확 원래 대상 및 허용 경로·필요 인증

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-016 자체 시스템 [BE]: 자체 시스템 · 조회 · 기존 업무의 외부 효과 근거 — 정확 prior effect/READ scope, 현재 허용 경로·권한·필요 인증. 종료 FAILED/CONFIRMED 내 미해결 효과도 안전한 읽기만. H06 비활성 유지. / 정확 prior effect/READ scope, 현재 허용 경로·권한·필요 인증. 종료 FAILED/CONFIRMED 내 미해결 효과도 안전한 읽기만. H06 비활성 유지. | single |
| 2 | 처리/이전 화면 | I-005 자체 시스템 [BE]: 자체 시스템 · 판정 · 조회 처리 결과 | single |

**결과:** 원래 효과의 안전한 추가 관측, 새 조회 결과는 독립; H06 유지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 후속 관측 근거 평가 | [I04](USER-STORY-FLOWS-RB03.md#flow-i04) | dependency |
| 새 증거가 원래 ENDED UNKNOWN 목표의 판정 조건을 충족한 경우만 J10; 이미 확정된 목표의 개별 효과 확인은 I04 등의 정확 관측 근거 처리, 목표 재판정 금지 | [J10](USER-STORY-FLOWS-RB03.md#flow-j10) | branch |
| 후속 조회 오류·불명이면 원래 목표 및 미해결 효과를 확정 변경하지 않음 | [I15](USER-STORY-FLOWS-RB03.md#flow-i15) | branch |

### FLOW-J10

**종료 UNKNOWN 해소** · repeat / base · US42

**Case / 진입 조건:** 원래 ENDED UNKNOWN 목표에 충분한 원래 결과 근거

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-017 자체 시스템 [BE]: 자체 시스템 · 변경 · 기존 미확인 목표의 판정 — 원래 ENDED UNKNOWN 목표를 원래 목표 전 범위의 새 적격 근거로 재판정하는 동작. 기존 FAILED/CONFIRMED는 결과 불변; 늦은 개별 효과 확인은 기존 I/N/J 근거 기록 경계에서 처리, J-017 목표 재판정 아님. / 원래 ENDED UNKNOWN 목표를 원래 목표 전 범위의 새 적격 근거로 재판정하는 동작. 기존 FAILED/CONFIRMED는 결과 불변; 늦은 개별 효과 확인은 기존 I/N/J 근거 기록 경계에서 처리, J-017 목표 재판정 아님. | single |

**결과:** 원래 UNKNOWN 목표만 재판정; 다른 확정 목표의 미해결 효과는 별도 근거 기록, ENDED 유지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 새 결과 및 집계 표시, 원래 실행 재개 아님 | [J04](USER-STORY-FLOWS-RB03.md#flow-j04) | dependency |

### FLOW-J12

**별도 후속 업무 선택 및 요청** · repeat / base · US43

**Case / 진입 조건:** 개별 종료 결과 확인, 새로운 독립 목표 필요

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세 | N15 사용자 [FE]: 사용자 · 선택 · 후속 업무 대상 — ; U14: Explicit new selected exact goal subset; no default repeat of all successful goals. | single |
| 2 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI06 외부 업무 목록, UI07 업무 진행·결과 상세 | J-019 사용자 [FE]: 사용자 · 요청 · 후속 개별 또는 일괄 업무 — ; U14: New explicit goal selection and W01/W02/W04, fresh applicable gates; no repeated original execution. | single |
| 3 | 처리/이전 화면 | J-020 자체 시스템 [BE]: 자체 시스템 · 검증 · 후속 요청의 실행 가능성 — 정확 새로운 후속 목표의 현재 지원·권한·정보·검토/승인 필요성과 기존 효과/claim/결과 근거 검증. 기존 수락 재개/확정 목표 자동 반복 금지. 종료 레슨 신규 일반 작업 차단; 정확 원래 결과에 대한 target-only READ 예외만 기존 허용 계약과 H06에 따름. / ; U14: Reconcile exact partial/unknown effect and fresh scope/permission/approval; no prior proof reuse as authority. | single |

**결과:** 새 요청과 현재 조건 재검증, 이전 성공 목표 자동 반복 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 동일 외부 효과 여전히 불명/상충 | [J11](USER-STORY-FLOWS-RB03.md#flow-j11) | branch |
| 새 요청으로 정확 조건/준비/승인/수락 수행 | [C02](USER-STORY-FLOWS-RB03.md#flow-c02) | new_request |

### FLOW-J14

**안전한 내부 단계 재시도** · repeat / policy · 공통/조건부 흐름

**Case / 진입 조건:** 별도 정책 허용·업무 미종료·외부 추가 효과 없음

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | J-022 자체 시스템 [BE]: 자체 시스템 · 재수행 · 허용된 내부 처리 단계 | single |

**결과:** 정확 내부 처리 재시도, 외부 불명 재쓰기 금지

적용 조건: CP-03/04 공통 판단 적용 및 정확 영향을 기록. 자동 재시도 0회, 독립 안전과 계속 정책 미적용 시 차단, 운영 자동 알림 비활성; 담당 상세 적용 검증은 HOLD.

### FLOW-K05

**종료 관계 재연결** · repeat / external — 실제 활성 아님/HOLD · US46

**Case / 진입 조건:** 새 관리 의사, 정확 계정/대상 재검증

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | UI03 레슨 상세, UI05 외부 업무 준비 공간, UI08 설정·연결 관리 | K-017 사용자 [FE]: 사용자 · 요청 · 종료된 관리 관계의 재연결 | single |
| 2 | 처리/이전 화면 | K-018 자체 시스템 [BE]: 자체 시스템 · 검증 · 재연결 대상 및 권한 | single |

**결과:** 정확 새 연결 검증 결과, E09/F08 재사용 시 명시 의사 유지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 계정 관계 재연결 조건 충족, 명시 선택 유지 | [E09](USER-STORY-FLOWS-RB03.md#flow-e09) | reuse |
| 레슨-등록물 관계 재연결 조건 충족, 명시 선택 유지 | [F08](USER-STORY-FLOWS-RB03.md#flow-f08) | reuse |

### FLOW-K16

**정리 미확인 결과 확인** · repeat / policy · 공통/조건부 흐름

**Case / 진입 조건:** 정확 정리 대상, 허용된 확인 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N19 자체 시스템 [BE]: 자체 시스템 · 조회 · 삭제/인증 정리의 미확인 결과 | single |

**결과:** 새 증거 확인, 삭제 계정 재접근·세션 재사용 금지

## 외부 조건별 흐름 (HOLD)

### FLOW-X01

**플랫폼 요청 수락 여부 판단** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 외부 변경 요청 도달

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-014 외부 시스템: 외부 시스템 · 검증 · 외부 업무 요청 | single |

**결과:** 외부 자체 검증 및 처리 여부, 내부 권한 판정과 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실제 CREATE 성립 | [X02](USER-STORY-FLOWS-RB03.md#flow-x02) | context |
| 실제 ADD_RELATION 성립 | [X03](USER-STORY-FLOWS-RB03.md#flow-x03) | context |
| 실제 SAVE 성립 | [X04](USER-STORY-FLOWS-RB03.md#flow-x04) | context |
| 실제 SUBMIT 성립 | [X05](USER-STORY-FLOWS-RB03.md#flow-x05) | context |
| 실제 PUBLISH/ACTIVATE 등 성립 | [X08](USER-STORY-FLOWS-RB03.md#flow-x08) | context |
| 실제 BUMP 성립 | [X09](USER-STORY-FLOWS-RB03.md#flow-x09) | context |
| 실제 DELETE 성립 | [X10](USER-STORY-FLOWS-RB03.md#flow-x10) | context |
| 외부 처리 거절/오류 | [X11](USER-STORY-FLOWS-RB03.md#flow-x11) | context |
| 실제 WITHDRAW 성립 | [X13](USER-STORY-FLOWS-RB03.md#flow-x13) | context |
| 실제 SET_PRIMARY 성립, 내부 요청 경로 미확인 | [X14](USER-STORY-FLOWS-RB03.md#flow-x14) | context |
| 실제 UPLOAD 성립 | [X15](USER-STORY-FLOWS-RB03.md#flow-x15) | context |
| 실제 외부 초안 SAVE 성립 | [X16](USER-STORY-FLOWS-RB03.md#flow-x16) | context |

### FLOW-X02

**플랫폼 실제 신규 생성** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 외부 생성 요청 수락 및 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-015 외부 시스템: 외부 시스템 · 생성 · 외부 등록 대상 | single |

**결과:** 정확 외부 관리 대상 성립

### FLOW-X03

**플랫폼 실제 관계 추가** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 서비스/분야 관계 요청 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-016 외부 시스템: 외부 시스템 · 연결 · 외부 제공 서비스 또는 분야 관계 | single |

**결과:** 외부 정확 관계 성립

### FLOW-X04

**플랫폼 실제 저장** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 외부 관리 대상 또는 제출안 실제 저장

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-017 외부 시스템: 외부 시스템 · 저장 · 외부 등록 대상의 정보 | single |

**결과:** 정확 대상 또는 제출안의 값 변화

### FLOW-X05

**플랫폼 실제 제출 및 심사 대기** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 제출안의 접수 실제 성립

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-018 외부 시스템: 외부 시스템 · 제출 접수 · 외부 심사 제출안 | single |

**결과:** SUBMITTED; 실제 심사 대기 상태 성립한 경우만 PENDING

적용 조건: 기존 외부 미제출 초안의 심사 제출 후보는 US35의 관련 업무 목표 특수화로 연결. 정확 기존 외부 대상/초안·현재 제출 상태·권한 확인, 정확 제출만 선택/승인·수락 및 H06 재사용. 신규 생성·외부 SAVE는 별도 요청/필요 근거 없이는 수행하지 않음. 접수 증거 확인과 심사 승인/공개 독립; H06 실제 플랫폼 지원 HOLD.

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 정확 제출안의 플랫폼 후속 자체 승인, 서비스 자동 모니터링 아님 | [X06](USER-STORY-FLOWS-RB03.md#flow-x06) | external_event |
| 정확 제출안의 플랫폼 후속 자체 반려, 서비스 자동 모니터링 아님 | [X07](USER-STORY-FLOWS-RB03.md#flow-x07) | external_event |

### FLOW-X06

**플랫폼 심사 승인** · external_context / context — 실제 활성 아님/HOLD · US38

**Case / 진입 조건:** 정확 제출안 자체 심사 승인

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-019 외부 시스템: 외부 시스템 · 심사 결정 · 외부 심사 제출안 — ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용. | single |

**결과:** APPROVED, 공개/활성 별개

### FLOW-X07

**플랫폼 심사 반려** · external_context / context — 실제 활성 아님/HOLD · US38

**Case / 진입 조건:** 정확 제출안 자체 심사 반려

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-020 외부 시스템: 외부 시스템 · 심사 결정 · 외부 심사 제출안 — ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용. | single |

**결과:** REJECTED, 외부 응답 사유 범위만 확인

### FLOW-X08

**플랫폼 공개 또는 운영 상태 변화** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 외부 규칙/실제 효과에 따른 상태 변화

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-021 외부 시스템: 외부 시스템 · 공개 · 외부 등록 대상； H-022 외부 시스템: 외부 시스템 · 변경 · 외부 등록 대상의 운영 또는 노출 상태 — ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용. | same_boundary_or_independent_members |

**결과:** 정확 공개/운영 범위의 실제 변화, 별개 축 및 선택 효과

### FLOW-X09

**플랫폼 실제 동일 게시물 갱신** · external_context / context — 실제 활성 아님/HOLD · US32

**Case / 진입 조건:** 정확 기존 대상의 갱신 요청 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-023 외부 시스템: 외부 시스템 · 노출 갱신 · 동일 외부 게시물의 노출 효과 | single |

**결과:** 동일 외부 대상 노출 갱신

### FLOW-X10

**플랫폼 실제 삭제** · external_context / context — 실제 활성 아님/HOLD · US33

**Case / 진입 조건:** 정확 외부 대상/관계 삭제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-024 외부 시스템: 외부 시스템 · 외부 삭제 · 정확 외부 등록 대상 또는 관계 | single |

**결과:** 정확 대상/관계 제거, 타 대상 불변

### FLOW-X11

**플랫폼 거절/오류** · external_context / context — 실제 활성 아님/HOLD · US38

**Case / 진입 조건:** 외부 규격/권한/정책 불충족

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-025 외부 시스템: 외부 시스템 · 거절 · 외부 업무 요청 | single |

**결과:** 외부 거절/오류 응답 근거, 목표 전체 실패 단정 금지

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 실제 오류/거절 응답 제공 | [X12](USER-STORY-FLOWS-RB03.md#flow-x12) | context |

### FLOW-X12

**플랫폼 처리 응답** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 외부 요청의 반환/오류 발생

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | H-026 외부 시스템: 외부 시스템 · 제공 · 외부 업무 처리 응답 | single |

**결과:** 응답 제공, 실제 효과 확인과 별개

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 서비스가 응답 수신, 또는 미수신 근거 별도 | [H13](USER-STORY-FLOWS-RB03.md#flow-h13) | dependency |

### FLOW-X13

**플랫폼 실제 제출 철회** · external_context / context — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 정확 철회 요청 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | XQ06-01 외부 시스템: 외부 시스템 · 철회 · 외부 제출안 | single |

**결과:** 정확 제출안 WITHDRAWN

### FLOW-X14

**플랫폼 실제 대표 서비스 지정** · external_context / context — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 정확 대표 지정 요청 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | XQ06-02 외부 시스템: 외부 시스템 · 지정 · 정확 프로필의 대표 서비스 관계 | single |

**결과:** 정확 대표 서비스 관계, 지원·요청 경로 미확인

### FLOW-X15

**플랫폼 실제 첨부** · external_context / context — 실제 활성 아님/HOLD · US31

**Case / 진입 조건:** 정확 첨부/업로드 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | XQ06-03 외부 시스템: 외부 시스템 · 저장 · 정확 외부 대상 또는 제출안 첨부 항목 | single |

**결과:** 정확 관리 대상 또는 제출안 첨부 효과

### FLOW-X16

**플랫폼 실제 외부 초안 저장** · external_context / context — 실제 활성 아님/HOLD · US35

**Case / 진입 조건:** 정확 외부 초안 저장 실제 처리

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | XQ06-04 외부 시스템: 외부 시스템 · 저장 · 정확 외부 초안 | single |

**결과:** 외부 초안의 정확 실제 값 및 미제출 상태(해당 시)

## 조건부 기능 (비활성/HOLD)

### FLOW-L01

**조건부 모니터링 설정·승인 후보** · conditional / inactive — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** 별도 기능 승인 및 지원 조건 충족 이후에만

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | L-001 사용자 [FE]: 사용자 · 변경 · 자동 모니터링 대상 및 조건 | single |
| 2 | 처리/이전 화면 | L-002 자체 시스템 [BE]: 자체 시스템 · 검증 · 자동 모니터링 허용 조건 | single |
| 3 | 처리/이전 화면 | L-003 자체 시스템 [BE]: 자체 시스템 · 제공 · 인증 유지 위험 및 범위 | single |
| 4 | 처리/이전 화면 | L-004 사용자 [FE]: 사용자 · 승인 · 조건부 인증 유지 범위 | single |
| 5 | 처리/이전 화면 | L-005 자체 시스템 [BE]: 자체 시스템 · 저장 · 승인된 모니터링 조건 | single |

**결과:** 조건부 대상/기간/인증 범위 활성 후보, 기본 비활성

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 별도 승인 활성 범위 및 기간 내 | [L02](USER-STORY-FLOWS-RB03.md#flow-l02) | conditional |
| 사용자가 인증 유지 승인 거절, L-005 전 | [L04](USER-STORY-FLOWS-RB03.md#flow-l04) | conditional |

### FLOW-L02

**조건부 반복 관측 및 알림 후보** · conditional / inactive — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** 별도 조건부 설정 활성, 유효 허용 경로

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | L-006 자체 시스템 [BE]: 자체 시스템 · 조회 · 승인 범위의 외부 상태 | single |
| 2 | 처리/이전 화면 | L-007 자체 시스템 [BE]: 자체 시스템 · 제공 · 대응 필요 상태 변화 | single |

**결과:** 확인된 관측/알림, 외부 변경 없음

| 조건 | 연결 흐름 | 관계 |
|---|---|---|
| 별도 조건부 종료/만료/철회/권한 상실 | [L03](USER-STORY-FLOWS-RB03.md#flow-l03) | conditional |

### FLOW-L03

**조건부 종료 및 폐기 후보** · conditional / inactive — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** 조건부 종료 요청/기간 만료/권한 상실

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | L-008 사용자 [FE]: 사용자 · 요청 · 자동 모니터링 | single |
| 2 | 처리/이전 화면 | L-009 자체 시스템 [BE]: 자체 시스템 · 종료 · 자동 모니터링 | single |
| 3 | 처리/이전 화면 | L-010 자체 시스템 [BE]: 자체 시스템 · 폐기 · 모니터링용 임시 인증 자료 | single |
| 4 | 처리/이전 화면 | N25 사용자 [FE]: 사용자 · 확인 · 조건부 모니터링 운영/종료 결과 | single |

**결과:** 조건부 접근 종료 및 비밀 폐기, 기본 실행 아님

### FLOW-L04

**조건부 인증 유지 거절** · conditional / inactive — 실제 활성 아님/HOLD · 공통/조건부 흐름

**Case / 진입 조건:** 별도 조건부 기능 위험 고지 후 사용자 거절

| 순서 | 화면 | 주체·행동·대상 (SVO) | 구분 |
|---|---|---|---|
| 1 | 처리/이전 화면 | N24 사용자 [FE]: 사용자 · 거절 · 조건부 인증 유지 승인 | single |

**결과:** 인증 유지 승인 없음, 자동 유지 금지

## RB-03 정확 적용 규칙

### R1

수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.

### R2

ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용.

### R3

LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도.

### R4

레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.

### R5

활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.

### R6

종료된 원래 목표 UNKNOWN 또는 원래 종료 목표 내부의 정확 UNKNOWN/DISPUTED/시도 불명 효과(목표 FAILED/CONFIRMED도 가능)의 안전한 후속 확인은 기존 W01/W02/W03/W04 READ 계약을 사용한다. 삭제 레슨이면 새로운 레슨 연결·편집·mutation 없이 target-only 조회(lesson_id 생략)와 exact PriorEffect(work/goal/effect) 또는 원래 UNKNOWN READ의 prior_query_ref. 원래 소유·환경·대상·계정·경로와 정확 미해결 효과 및 현재 권한·허용 경로 확인, H06 유지. J-017은 원래 ENDED UNKNOWN 목표만 적격 원래 근거로 재판정; FAILED/CONFIRMED 등 기존 확정 목표 결과와 ended_at은 불변, 해당 효과의 독립 근거/판정만 개선. 늦은 관측은 자동 재실행, 기존 수락 재개, claim 자동 해제 또는 새 업무 권한 아님.

### R7

LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

### R8

새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지. DR-01/02: A10 DraftRead permits only verified imported NULL token in open DRAFT; A11 strict native projection. Existing real token same-value save is no-change; first valid legacy normalization is actual metadata change, not content change.

### R9

반영본은 정확 owner+lesson+platform+external account+검증 target/관리 binding incarnation+field path/key에 대한 독립 확인값 및 anchor로 갱신. 같은 레슨·플랫폼·상품 종류의 크몽 상품 A/B를 합치지 않음. 후보 native ID·계정 일치만으로 대상 권한/근거 확정 금지. 접수만 확인되면 가격·그 값의 승인/근거 버전 유지. 오래됨/다른 대상/불명/삭제된 연결에는 활성 APPLIED 쓰지 않음. 실제 자료·저장 위치 선택은 PG 경합·참조·이관 검증 후.

### R10

월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.


## 사용자 목적별 완료 조건 (정확 원본)

### US01 자체 계정 가입

유효 가입 검증 후 정확 계정과 인증 수단이 성립하고, 거부·불명 시 성공 계정을 생성하지 않는다.

### US02 자체 로그인과 접근

정확 계정에 대한 사용 가능한 자체 세션과 접근 범위를 확인하고, 타인 접근은 차단한다.

### US03 계정 정보 확인 및 변경

허용된 계정 정보만 조회/변경하며 account_id 및 인증 수단을 임의 변경하지 않는다.

A05 stable account ID/allowed settings; provider-approved profile read/change separate from O06; A-011..013 profile field contract HOLD, not falsely covered by settings patch.

### US04 접근 복구

본인 검증 후 인증 수단을 복구하며 기존 인증 성공이나 세션 재활성화를 단정하지 않는다.

A03 verified recovery effect only; A02 separate login, never same session revival. Provider method HOLD.

### US05 로그아웃

정확 자체 세션을 사용 불가로 만들며 외부 등록물 및 다른 세션에 암묵적으로 영향을 주지 않는다.

A04 confirmed exact OWN invalidation, independent conditional N18/K-034/K-035 cleanup; unknown not 204.

### US06 레슨 신규 작성

작성 중인 문맥의 정확 필드를 입력하며 명시 저장 전 최신본을 확정하지 않는다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

Before first save transient edit; A11 CREATE or A12 CREATE direct first explicit latest; no forced draft.

### US07 레슨과 저장본 조회

정확 레슨/저장본/범위의 값과 부재·불명·조회 오류를 구별한다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.
DR-01: A10 read-only legacy NULL open draft distinguished from absent; no synthesized token.

ALL active incl empty; A09 exact flags/optional latest, A10 exact draft, A18 has_applied independent of managed bindings.

### US08 공통 및 플랫폼별 정보 편집

정확 편집 문맥·항목·범위만 변화하며 명시 제거와 미입력을 구별한다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

Exact local edits, typed copy save separate; absent/inherit vs CLEAR vs VALUE (incl 0/false); target override verified and price PATCH guarded.

### US09 자료 관리

자료와 참조를 구별하고 권리·규격·보호 참조 조건을 검증하며 타 저장본/원문을 임의 삭제하지 않는다.

A14 ACQUIRE or CONFIRM_RIGHTS, immutable result via A15; local exact reference add/replace/remove, qualified rights and publication separate; A11/A12 save only exact copy.

### US10 편집본 임시저장

최초 저장은 레슨 식별 성립과 정합하고 DRAFT만 저장한다. 자동저장과 명시저장 결과를 구별하며 LATEST/APPLIED는 불변이다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

A11 exact immutable DRAFT_SAVE receipt and optional current_draft; A15 lookup by save_token; A10 current independently; trigger AUTO/EXPLICIT shared effect.

### US11 저장된 편집본 복귀

정확 유효 편집본과 기준을 선택해 복귀하며 이전 전체 이력이나 미저장 로컬 복구를 강제하지 않는다.; 새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

A07 DRAFT filter, A10 exact current stored draft and saved base/current latest; no-open basis not invented copy; stale explicit choice only.

### US12 최신본 확정 저장

선택한 정확 LATEST를 교체하며 승인·외부 실행과는 별개이고 기존 APPLIED 및 수락 입력을 변경하지 않는다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

A12 CREATE/FROM_DRAFT/UPDATE_CONTENT exact explicit latest commit, no forced intermediate draft or auto discard; changed/no-change receipt vs A09 current; external approval separate.

### US13 편집본 삭제

정확 DRAFT만 논리 삭제하며 LATEST/APPLIED 및 레슨 자체를 보존한다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

A13 exact DRAFT_DISCARD and A15 prior receipt; A10 current independent; protect new draft and other copies/lesson/material refs.

### US14 저장 충돌 및 결과 불명 해결

정확 명령과 현재 값/변경 기준을 확인하고 동일 명령의 중복 쓰기를 막는다. 새 저장은 새 명시 요청·검증으로만 수행한다.; 새 DRAFT 저장 요청은 의미 해석 없는 1..64자 save_token 필수, 실제 저장 시 내용/세대/token 원자 갱신. 열린 DRAFT의 NULL last_save_token은 검증된 기존 데이터의 통제된 이관에만 허용(A10 DraftRead); 새 DRAFT 및 일반 저장은 실제 token 필수. 기존 NULL 열린 DRAFT의 첫 유효 저장은 동일 내용·동일 기준이어도 토큰 확립이라는 실제 상태 변경으로 changed=true, 동일 edit_id, 세대 1회 증가, 실제 token 및 영수증 원자 커밋; 실패·재생은 변경 없음. 이후 동일 내용·기준의 다른 명령은 changed=false, 세대/token 유지. 조회에서 token 생성·추정 금지. 같은 명령 정확 영수증 재사용 전 stale 검사하지 않음; 다른 키/다른 내용/오래된 세대는 기존 영수증·현재값 분리, 값 동일은 과거 명령 확인 아님. 닫힌 초안의 오래된 저장 충돌은 실제 has_open_draft=false, edit_id=null, 현재 세대·최신 revision; 로컬 값 보존/선택, 존재하지 않는 서버 DRAFT 복원 안내 금지.

A11/A12/A13 exact receipts, A15 current command result vs A09/A10 current copies; known rejection/failure/no-effect/unknown distinct; explicit new basis after actual conflict, newer unsaved input protected; OV07 HOLD.

### US15 플랫폼 지원 업무 확인

관련 목표·지원/허용·선행 조건 및 미확인을 구별 제공하고 불가능한 대행을 성공으로 표시하지 않는다.

### US16 개별·일괄 업무 선택

대상·목표별 준비 단위가 성립하고 미수락 후보 제외·변경·준비 종료를 구별한다. 수락 결과는 생성하지 않는다.

### US17 플랫폼별 정보 준비

정보 필요 업무는 확정 LATEST 기준으로 정확 필드/자료 및 출처를 구성하고 의미 보존 변환과 규칙 검증을 수행한다. 저장본 자체는 불변이다.; 월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.

### US18 자유형식 정보 구조화·정정

추출이 필요한 경우에만 후보와 근거를 제시하고 명시 정정 후 영향 범위를 재검증한다. 근거 없는 사실은 생성하지 않는다.

A35 optional, exact snapshot and grounded origins; user review/correction and explicit typed application, no permanent raw source. W02 only exact work-only change, U09 revalidates.

### US19 부족 정보와 제약 보완

정확 부족 항목·사유·대안을 확인하고 선택값을 재검증한다. 해결 불가/거절은 영향 목표만 준비 차단한다.; 월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.

### US20 보완 정보 재사용

업무에만 사용하거나 명시 선택한 DRAFT/LATEST에 저장하며 타 범위 자동 변경 금지.; 월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.
DR-01: A10 read-only legacy NULL open draft distinguished from absent; no synthesized token.

### US21 정보 준비 다시 요청

정확 새 준비 요청과 검증, 종료된 외부 실행의 재개가 아님.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.

### US22 외부 플랫폼 인증 및 권한 확인

공개 무인증 조회와 인증 필요 경로를 구별하고 실제 임시 세션·정확 계정·권한을 확인한다. 불충족/불명은 효과 차단, 비밀 보존 금지.; 종료된 원래 목표 UNKNOWN 또는 원래 종료 목표 내부의 정확 UNKNOWN/DISPUTED/시도 불명 효과(목표 FAILED/CONFIRMED도 가능)의 안전한 후속 확인은 기존 W01/W02/W03/W04 READ 계약을 사용한다. 삭제 레슨이면 새로운 레슨 연결·편집·mutation 없이 target-only 조회(lesson_id 생략)와 exact PriorEffect(work/goal/effect) 또는 원래 UNKNOWN READ의 prior_query_ref. 원래 소유·환경·대상·계정·경로와 정확 미해결 효과 및 현재 권한·허용 경로 확인, H06 유지. J-017은 원래 ENDED UNKNOWN 목표만 적격 원래 근거로 재판정; FAILED/CONFIRMED 등 기존 확정 목표 결과와 ended_at은 불변, 해당 효과의 독립 근거/판정만 개선. 늦은 관측은 자동 재실행, 기존 수락 재개, claim 자동 해제 또는 새 업무 권한 아님.

W03 exact auth-only or current prestart work-goal; public allowed read no auth row. Direct auth/extra challenge, independent actual session/account/permission; current view vs receipt vs fresh grant; A15 exact lookup; no SNS activation.

### US23 외부 계정 연결 및 조회

명시적 연결과 인증 세션을 구별하고 정확 계정 관계만 관리한다. 조회만으로 외부 로그인 또는 연결 성립을 강제하지 않는다.

A19 stored link/current scope access independent, A20 explicit verified canonical relation; A15 prior receipt; no login or target relation inferred.

### US24 기존 외부 등록물 탐색·식별

목록/직접 단서를 정확 대상과 권한 근거로 확인한다. 유사 제목 또는 사용자 진술만으로 대상/권한을 확정하지 않는다.

A22 list/detail by collection/locator/known target/scoped candidate_ref; identity/permission/coverage separate; public allowed no fake account/work; explicit candidate selection W02, no mandatory link.

### US25 외부 등록물 관리 연결

명시적 정확 레슨-외부 대상 연결을 검증해 성립시키며 외부 변경 및 반영값 확인과 독립이다.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
반영본은 정확 owner+lesson+platform+external account+검증 target/관리 binding incarnation+field path/key에 대한 독립 확인값 및 anchor로 갱신. 같은 레슨·플랫폼·상품 종류의 크몽 상품 A/B를 합치지 않음. 후보 native ID·계정 일치만으로 대상 권한/근거 확정 금지. 접수만 확인되면 가격·그 값의 승인/근거 버전 유지. 오래됨/다른 대상/불명/삭제된 연결에는 활성 APPLIED 쓰지 않음. 실제 자료·저장 위치 선택은 PG 경합·참조·이관 검증 후.

A23 exact verified managed target and explicit scope, exclusive/shared relation and current impact guard; A15 prior receipt/A18 current relation even no APPLIED; no external change.

### US26 외부 정보 가져오기

확인된 출처와 명시 선택 필드만 편집 문맥에 적용한다. 최신본 저장은 별도, 외부 대상 변경 없음.

A22/W05 qualified PRESENT exactly one typed import value and source; explicit selected local editor fields, then A11/A12 separately (no forced DRAFT); no implicit link, APPLIED or external change.

### US27 미리보기 이용 설정

정확 계정 설정 조회·변경과 저장 결과를 제공하며 필요한 명시 승인은 생략하지 않는다.

A05 current effective value; A06 exact ACCOUNT_SETTINGS_UPDATE receipt; A15 same command result; W05/W04 review and approval still mandatory.

### US28 적용 예정 정보와 영향 확인

예상 표현과 실제 외부 변경 없는 공식 미리보기를 구별한다. 변경·승인·실행은 자동 발생하지 않는다.; 반영본은 정확 owner+lesson+platform+external account+검증 target/관리 binding incarnation+field path/key에 대한 독립 확인값 및 anchor로 갱신. 같은 레슨·플랫폼·상품 종류의 크몽 상품 A/B를 합치지 않음. 후보 native ID·계정 일치만으로 대상 권한/근거 확정 금지. 접수만 확인되면 가격·그 값의 승인/근거 버전 유지. 오래됨/다른 대상/불명/삭제된 연결에는 활성 APPLIED 쓰지 않음. 실제 자료·저장 위치 선택은 PG 경합·참조·이관 검증 후.
월4회·60분·총20만 원 원본 유지. 회당 환산 5만 원은 명시 파생값. 모의 준비 실패의 exact /packages/{index}/minutes_per_session, field_key platform.packages, blocking=true, 해당 칸 옆 회당 수업 시간을 확인해 주세요. 제품·플랫폼 실제 제약 확인과 모의 오류 표시 분리. 기존 H1~H9/공통 Error 유지.

### US29 정보·실행 범위 승인

정보가 필요한 효과에만 정보 승인, 변경에는 정확 범위 승인. 실질 변경 시 재검증·재승인하고 수락 이후 고정값을 교체하지 않는다.

### US30 개별·일괄 업무 실행 요청 및 수락 확인

명시 요청의 필요한 검증 후 정확 개별 목표만 수락한다. 동일 명령 결과 재사용/충돌 거부, 고정 근거 및 실행 단위 초기화, 시작 직전 조건 재검증.; 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.
LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도.
레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.

W04/A15 immutable decision, W05 current status independent.

### US31 신규 외부 레슨 등록 대행

정확 승인 효과만 수행한다. 신규 생성과 관계 추가, 저장·제출·공개는 플랫폼 목표별로 구별하며 신규 대상 대응 근거를 포함해 완료 판정한다.

### US32 외부 레슨 정보 수정·노출 갱신

저장/재제출/공개 반영/동일 게시물 노출 갱신을 정확 목표별로 구별하고 관련 없는 대상 및 신규 생성은 금지한다.

### US33 외부 레슨 삭제 대행

삭제 효과 명시 승인 후 정확 대상의 실제 삭제/부재와 업무 인과를 확인한다. 내부 레슨·관리 관계·다른 반영 범위를 자동 삭제하지 않는다.

### US34 외부 등록물 정보 조회

명시 조회 목표의 정확 요청/범위 고정 및 수락과 사전 지원 조회를 구별한다. 변경 승인이나 LATEST 없이 허용 조회 가능, 부재/비적용/불명/부분 확인 구분.

### US35 등록 관련 추가 외부 업무

정확 목적별 효과/조회와 승인·완료 조건을 구별하며 내부 DRAFT/실행 취소와 혼동하지 않는다. 실제 지원 미확인, 임의 수행 금지.; ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용.

### US36 필수 사용자 직접 수행

직접 수행과 자체 시스템 수행은 동일 효과의 대체 경로이며 중복 실행 금지. 인증 입력/업무 효과와 결과 확인은 분리한다.; 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.
ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용.

W04 accepted exact performer, W05 stored committed direct step/guide; external supported route/fence/IF HOLD.

### US37 업무 진행 확인

정확 수락 업무 단계·개별 목표 결과·필요 조치를 구별하며 조회가 외부 실행을 유발하지 않는다.; 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.
활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.

### US38 업무 결과 및 확인 근거

응답·시도·실제 효과·완료를 구별하고 정확 목표별 근거에 따라 종료한다. 종료 수락 목표만 집계, 진행·미수락 별도. 심사 등 외부 후속 사건 자동 모니터링 없음.; 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.
ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용.
활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.

### US39 통합 관리 및 반영 정보 확인

독립 확인된 정확 대상별 APPLIED만 갱신하고 오래되거나 상충·불명인 조회는 기존 확인값을 보호한다. 현재 확인 여부/시점 구별.; 활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.
반영본은 정확 owner+lesson+platform+external account+검증 target/관리 binding incarnation+field path/key에 대한 독립 확인값 및 anchor로 갱신. 같은 레슨·플랫폼·상품 종류의 크몽 상품 A/B를 합치지 않음. 후보 native ID·계정 일치만으로 대상 권한/근거 확정 금지. 접수만 확인되면 가격·그 값의 승인/근거 버전 유지. 오래됨/다른 대상/불명/삭제된 연결에는 활성 APPLIED 쓰지 않음. 실제 자료·저장 위치 선택은 PG 경합·참조·이관 검증 후.

A18 managed binding independent of facts; account unlink preserves last confirmation.

### US40 업무 운영 기록 확인

허용된 비민감 업무 근거를 기록·제공하며 과거 전체 레슨 사본 또는 인증 비밀을 요구하지 않는다.; 활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.
LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

### US41 업무 오류 및 중복 위험 확인

정확 영향 효과를 차단하고 확인된 값과 결과를 보존한다. 불명 효과 중복 변경 금지, 계속/재시도 정책 미결.; 수락 목표만 ST03 결과가 존재한다. ENDED 전 UNDETERMINED. 요청한 필수 조건 모두 정확한 인과/조회 근거로 입증되면 CONFIRMED, 실제 시도와 필수 조건의 최종 미달성을 입증하면 FAILED, 전체 요청 효과의 미시도와 부분효과 없음이 입증되면 NOT_REACHED, 그 외 UNKNOWN. 사용자가 요청한 효과를 임의로 선택사항으로 낮추지 않는다. 개별 효과/시도/claim은 목표 결과와 독립; FAILED 또는 CONFIRMED 목표에도 별도 효과 UNKNOWN/DISPUTED 및 미해결 claim이 남을 수 있다. 미수락 목표 결과 없음, 수락 0개 완료 아님. READ의 RETURNED만으로 목표 완료 아님. 무변경 달성 및 실제 외부 허용 H06 유지.
종료된 원래 목표 UNKNOWN 또는 원래 종료 목표 내부의 정확 UNKNOWN/DISPUTED/시도 불명 효과(목표 FAILED/CONFIRMED도 가능)의 안전한 후속 확인은 기존 W01/W02/W03/W04 READ 계약을 사용한다. 삭제 레슨이면 새로운 레슨 연결·편집·mutation 없이 target-only 조회(lesson_id 생략)와 exact PriorEffect(work/goal/effect) 또는 원래 UNKNOWN READ의 prior_query_ref. 원래 소유·환경·대상·계정·경로와 정확 미해결 효과 및 현재 권한·허용 경로 확인, H06 유지. J-017은 원래 ENDED UNKNOWN 목표만 적격 원래 근거로 재판정; FAILED/CONFIRMED 등 기존 확정 목표 결과와 ended_at은 불변, 해당 효과의 독립 근거/판정만 개선. 늦은 관측은 자동 재실행, 기존 수락 재개, claim 자동 해제 또는 새 업무 권한 아님.
LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

### US42 종료 결과 미확인 해소

새 조회 및 근거에 따라 원래 UNKNOWN만 해소하며 ENDED 유지. 근거 부족이면 UNKNOWN 유지, 기존 효과 재실행 없음.; 종료된 원래 목표 UNKNOWN 또는 원래 종료 목표 내부의 정확 UNKNOWN/DISPUTED/시도 불명 효과(목표 FAILED/CONFIRMED도 가능)의 안전한 후속 확인은 기존 W01/W02/W03/W04 READ 계약을 사용한다. 삭제 레슨이면 새로운 레슨 연결·편집·mutation 없이 target-only 조회(lesson_id 생략)와 exact PriorEffect(work/goal/effect) 또는 원래 UNKNOWN READ의 prior_query_ref. 원래 소유·환경·대상·계정·경로와 정확 미해결 효과 및 현재 권한·허용 경로 확인, H06 유지. J-017은 원래 ENDED UNKNOWN 목표만 적격 원래 근거로 재판정; FAILED/CONFIRMED 등 기존 확정 목표 결과와 ended_at은 불변, 해당 효과의 독립 근거/판정만 개선. 늦은 관측은 자동 재실행, 기존 수락 재개, claim 자동 해제 또는 새 업무 권한 아님.

### US43 후속 업무 요청

새 정확 목표·대상에 대해 준비와 승인·수락을 새로 검증한다. 기존 성공 목표 자동 반복 또는 불명 효과 재쓰기 금지.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
종료된 원래 목표 UNKNOWN 또는 원래 종료 목표 내부의 정확 UNKNOWN/DISPUTED/시도 불명 효과(목표 FAILED/CONFIRMED도 가능)의 안전한 후속 확인은 기존 W01/W02/W03/W04 READ 계약을 사용한다. 삭제 레슨이면 새로운 레슨 연결·편집·mutation 없이 target-only 조회(lesson_id 생략)와 exact PriorEffect(work/goal/effect) 또는 원래 UNKNOWN READ의 prior_query_ref. 원래 소유·환경·대상·계정·경로와 정확 미해결 효과 및 현재 권한·허용 경로 확인, H06 유지. J-017은 원래 ENDED UNKNOWN 목표만 적격 원래 근거로 재판정; FAILED/CONFIRMED 등 기존 확정 목표 결과와 ended_at은 불변, 해당 효과의 독립 근거/판정만 개선. 늦은 관측은 자동 재실행, 기존 수락 재개, claim 자동 해제 또는 새 업무 권한 아님.

### US44 대행 불가 직접 절차 안내

정확 불가/보류 이유와 확인된 절차·필요 정보·미확인 범위를 제공한다. 실제 대행 완료나 권한 부여 아님.; ST07 제출, ST08 심사, ST09 공개, ST10 운영 상태는 독립. approved/activated는 정확 해당 제출 및 해당 운영 범위의 적격 obs.review APPROVED/obs.operation ACTIVE에 대응하는 표시이지 실행 권한이나 새로운 APPROVE 효과가 아니다. 신청 가능은 실제 해당 플랫폼의 정확 운영 범위·조건 근거가 있어야 하며 모든 ACTIVE를 일반 신청 가능으로 번역하지 않는다. 접수 성공은 이후 반려로 소급 변경하지 않음. 목표에 포함된 확인 조건만 완료 판단에 사용.
LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

### US45 레슨 삭제

LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도.
레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.
LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.
일반 이용 가능성은 부모 계정 ACTIVE, 레슨 ACTIVE, 정확 ST13 저장본 존재/ST14 해당 관계 존재, 실제 권한 등 각 해당 조건의 합성 판단. ST13은 레슨별 저장 슬롯의 유효 존재, ST14는 명시 관계 자체의 존재·종료를 나타내며 부모 비활성으로 각각 ABSENT/UNLINKED를 자동 기록하지 않는다. 종료 레슨의 보존된 연결/반영값은 일반 관리에 노출·활용하지 않음. 다른 활성 레슨에 독점 대상을 연결할 때는 정확 이전 관리 관계 종료/보호 참조/현재 권한을 검증하고 명시 연결로 새 incarnation을 생성; 암묵 재배정·옛 반영값 재사용 금지. 공유 대상의 다른 활성 관계 불변.

### US46 외부 연결 해제·재연결

정확 연결만 종료하고 관련 범위·세션/반영 정보를 정리한다. 재연결은 새 명시 의사와 현재 증거, 외부 대상 자체 삭제 없음.; LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도.
레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.

### US47 자체 계정 삭제

명시 삭제 수락 후 접근을 차단하고 필요한 소유 객체/참조 정리 확인 시 논리 삭제를 확정한다. 보존/파기 정책과 외부 삭제 별도. U13 accepted DELETING blocks OWN, no post-loss generic receipt; exact final result path H04.; LESSON_RETIRE: 현재 정확 owner/impact/revision/명시 승인과 보호 조건을 canonical→owner→정확 대상 잠금에서 재검증. 확인된 RESERVED만 실제 경합 신규 사용을 제한; GET/미승인 요청은 차단하지 않음. 기존 수락 업무 자체는 affected_refs이지 blocker 아님. 고정 승인 입력·필요 참조·실제 권한의 독립 처리가 가능하면 K-005/K-024와 관리 종료를 원자 수락. 실제 불가/충돌/기준 변경은 해당 범위 거절 또는 보류; 불명 명령 fence 유지. 계정 삭제/연결 해제 별도.
레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
활성 OWN 계정의 정확 본인만 삭제된 레슨에 연결된 기존 수락 업무의 보존된 결과/증거/영수증을 W05/W06/A17/A25/A15에서 조회. 일반 레슨 편집/현재 APPLIED는 ACTIVE 한정(A09/A10/A18). A26 최소 삭제 상태. 보존 자료가 불충분하면 명시적 partial/unavailable; 완전한 범위의 집계를 확인할 수 없으면 성공/0개로 단정 금지. 늦은 확인은 기존 업무의 정확 근거만 갱신, 활성 APPLIED·레슨·연결을 복원하지 않음. 계정 삭제 이후 일반 OWN 없음.

### US48 외부 접근 철회 및 세션 폐기

정확 세션을 사용 불가로 만든 뒤 실제 비밀 폐기를 확인한다. 외부 서버 철회는 공식 허용 경로만, 사용 차단만으로 폐기 성공 처리 금지. U13 revoke receipt fence only, W03 current cleanup and separate official provider revoke HOLD.; 레슨 관리 종료: LC-02/03/04. 원자적으로 관리 종료 조건을 충족하면 K-005/K-024/K-008/K-006을 TX05A 동일 커밋에서 처리하여 ACTIVE→DELETED; 실제로 필요한 논리 정리가 남을 때만 DELETING 후 확인하여 DELETED. 신규 저장·준비·변경 수락·일반 관리·새 연결/자료 참조 차단. 기존 저장본·관리 연결·자료 참조는 부모가 비활성이므로 일반 사용 불가이며 원래 사실/값/토큰을 일률 제거하지 않는다. 정확 필요·의존성이 확인된 하위 처리만 조건부 수행. 기존 수락 업무는 고정 승인 범위와 실제 현재 권한·안전·permit·claim으로만 진행, 권한 상실 즉시 차단. 기존 업무 결과와 관측 근거 유지, 외부 삭제·물리 파기·복구 독립. 레슨 자체 재활성화 미지원.
LC-05 / CP-12: 논리 삭제는 파기 의무나 보존 만료를 자동 발생시키지 않는다. 레슨 결과의 일괄 30일 정책 미채택. 실제 물리 폐기가 필요한 데이터별로 처리 목적, 권리·법적 의무, 유효/보호 참조, 백업, 보안, 미해결 효과/명령·키와 근거를 평가하여 필요한 범위·기간·접근·파기 검증 조건을 확정한다. 정당한 필요가 끝난 개인정보·자료를 무기한 유지하지 않음. 승인 입력/결과/확인 근거와 정확 claim을 임의 파기 금지; 필요하면 독립적으로 성립하는 최소 근거를 보호하고 불가피한 근거 소실은 확인 불가로 표시, 이전과 같은 증명 또는 재실행 허가로 간주하지 않음. 직접 확인 안내는 실제 결과/claim 해제 근거가 아님. 기존 CP-14 인증 비밀 즉시 차단 및 실제 폐기 유지; 기존 명령 영수증/만료키 계약은 해당 계약에만 적용. 일반 물리 폐기 활성화 H04 HOLD; 법/백업/권리 세부 정책 별도.

 W03 STATUS stored-only, no new grant, independent identity proof.


## 조건부·제외 원장 및 남은 검증

- HOLD01 미저장 로컬 복구: SC01 조건부 상세 허용, 실제 가능·안전·편의성 비저하 및 IF/활성 검증 전 HOLD; 관련 흐름 [B21](USER-STORY-FLOWS-RB03.md#flow-b21)
- HOLD02 새 외부 인증 및 공식 위임: 새 인증 허용 경계 및 공식 위임 경로·보안·권한 별도 확인.; 관련 흐름 [E07](USER-STORY-FLOWS-RB03.md#flow-e07), [E08](USER-STORY-FLOWS-RB03.md#flow-e08)
- HOLD03 실행 전 승인 철회: 수락/실행 전 철회 경계 W06. 일반 실행 취소 아님.; 관련 흐름 [G13](USER-STORY-FLOWS-RB03.md#flow-g13)
- HOLD04 내부 재시도·일괄 오류 영향·운영 알림: 계속/중단/재시도·운영 알림 기준 미확정. 안전 차단 원칙만 유지.; 관련 흐름 [J13](USER-STORY-FLOWS-RB03.md#flow-j13), [J14](USER-STORY-FLOWS-RB03.md#flow-j14), [J15](USER-STORY-FLOWS-RB03.md#flow-j15), [J16](USER-STORY-FLOWS-RB03.md#flow-j16)
- HOLD05 충돌·파기·보존·자체 세션 정리: 실제 파기 필요 방향 유지하되 정확 보존/충돌/정리 확인 정책 미확정.; 관련 흐름 [K08](USER-STORY-FLOWS-RB03.md#flow-k08), [K13](USER-STORY-FLOWS-RB03.md#flow-k13), [K14](USER-STORY-FLOWS-RB03.md#flow-k14), [K15](USER-STORY-FLOWS-RB03.md#flow-k15), [K16](USER-STORY-FLOWS-RB03.md#flow-k16)
- HOLD06 조건부 자동 모니터링: 기본 비활성. 별도 기능·지원·권한·보안 승인 없이는 동작하지 않음.; 관련 흐름 [L01](USER-STORY-FLOWS-RB03.md#flow-l01), [L02](USER-STORY-FLOWS-RB03.md#flow-l02), [L03](USER-STORY-FLOWS-RB03.md#flow-l03), [L04](USER-STORY-FLOWS-RB03.md#flow-l04)
- B-105 편집본을 외부 업무 직접 기준으로 쓰는 동작 제외. 실질 명령 수락/대행 지원 여부를 정상 단계로 오인하지 않음.
- 176개 세부 흐름 전수와 48개 목적 완료 기준 포함. 흐름에 직접 등장하지 않은 action은 조건/프로필/비활성·제외 및 원본 추적 대상으로 별도 보존; 누락을 신규 실행 경로로 보완하지 않음. 8개 직접 단계 외 action: B-105, W05-Q01, W05-Q02, W05-Q03, W05-Q04, W05-Q05, W05-Q06, W05-Q07.

### 직접 단계가 아닌 8개 동작 (원본 특수화·재사용·제외)

독립 화면 조작 또는 신규 실행 경로를 만들지 않는다. 원본에 있는 특수화 및 재사용 동작의 적용 범위를 표시한다.

| 동작 | 주체 · 동작 · 대상 | 원본 상태 | 관련 스토리 | 조건 |
|---|---|---|---|---|
| B-105 | 사용자 · 선택 · 편집본을 외부 업무의 직접 정보 기준으로 사용 | EXCLUDED | 해당 없음 | FALSE: DRAFT 직접 외부 업무 기준 사용은 제외 |
| W05-Q01 | 자체 시스템 · ACT.FREEZE · 명시 조회 업무의 고정 요청 근거 | REUSE_PARENT | US34, US35 | 사용자가 정확 조회 목표의 수락을 명시 요청; 조회 대상·사실 범위·허용 경로 식별; G-015의 필요한 조회 권한 및 허용 조건 충족; 미수락 준비 업무 |
| W05-Q02 | 자체 시스템 · ACT.REQUEST · 외부 프로필의 정확 대표 서비스 지정 | EXTERNAL_SUPPORT_HOLD | US35 | 해당 정확 효과의 레슨 업무 관련성 확인; 플랫폼 지원·허용·권한 및 완료 조건을 실제 근거로 확인; 해당 목표 수락 및 정확 승인 고정 기준 일치; 실행 직전 G-016/G-017 충족; 동일 효과에 사용자 직접 경로가 배정되지 않음 |
| W05-Q03 | 자체 시스템 · ACT.REQUEST · 외부 대상의 정확 운영/제공 범위 활성화 | EXTERNAL_SUPPORT_HOLD | US35 | 해당 정확 효과의 레슨 업무 관련성 확인; 플랫폼 지원·허용·권한 및 완료 조건을 실제 근거로 확인; 해당 목표 수락 및 정확 승인 고정 기준 일치; 실행 직전 G-016/G-017 충족; 동일 효과에 사용자 직접 경로가 배정되지 않음 |
| W05-Q04 | 자체 시스템 · ACT.REQUEST · 기존 외부 대상의 정확 공개 범위 개시 | EXTERNAL_SUPPORT_HOLD | US35 | 해당 정확 효과의 레슨 업무 관련성 확인; 플랫폼 지원·허용·권한 및 완료 조건을 실제 근거로 확인; 해당 목표 수락 및 정확 승인 고정 기준 일치; 실행 직전 G-016/G-017 충족; 동일 효과에 사용자 직접 경로가 배정되지 않음 |
| W05-Q05 | 자체 시스템 · ACT.REJECT · 자체 객체 변경 명령의 거부 또는 처리 불명 | REUSE_PARENT | US13, US14, US45, US46, US47 | 정확 명령 및 대상 범위 식별; 거부 사실 확인 또는 명령 처리 결과의 신뢰 가능한 판정 불가 |
| W05-Q06 | 자체 시스템 · ACT.PROVIDE · 정확 저장·삭제·해제 명령 결과 | REUSE_PARENT | US13, US14, US45, US46, US47 | 정확 본인 명령/정리 결과 또는 미확인 범위 식별; 해당 결과 제공 경로 및 정보 범위 허용 |
| W05-Q07 | 자체 시스템 · ACT.RECORD · 정확 내부 명령 처리 결과 및 근거 | REUSE_PARENT | US10, US12, US13, US14, US30, US45, US46, US47 | 정확 명령 식별 및 실제 효과/처리/응답 근거 확보 또는 불명 확인. 내부 결과 성공과 외부 목표 완료 별개. |


원본의 기존 공통 정책 오버레이, 정확 RB-03 변경 범위 및 활성 trace를 우선. 위 조건은 실제 모든 조합의 도달성/제품 실행·외부 허용을 입증하지 않는다. 상세 형식 참고: 이전 멘토용 V3.0의 이용 상황·번호 화면·FE/BE/D/ML·Case/Error/예외처리 구조를 활용했으며 과거 내용은 복제하지 않음.
