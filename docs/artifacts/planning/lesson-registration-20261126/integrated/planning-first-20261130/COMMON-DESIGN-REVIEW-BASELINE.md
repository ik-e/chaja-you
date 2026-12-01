# 공통 설계 공동 검토 기준선 R1 — 2026-12-01

**검토 기준선 확정** · 최종 공통 설계 승인 대기 · R01/TASK-058

- 기준 커밋: [`d218884134d937098aca07cf7160090b44b0297d`](https://github.com/ik-e/chaja-you/commit/d218884134d937098aca07cf7160090b44b0297d) (고정, 이후 검토 시 같은 ref 사용)
- 기존 배정: [PR #69](https://github.com/ik-e/chaja-you/pull/69), [TASK-058](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-058.json) / TASK-060~063; 기존 owner/일정/작업 경로 유지.
- 현행 main: `aeb420aa7c4a505d5cb549d01805e8e0d321e1f2`; [ADR-004 레슨 3종 관리](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md). 이 패키지는 검토 대상 고정이며 main·현행 구현 계약 변경, 신규 구현/실제 외부 실행 승인 아님.

## 1. 검토 목적과 기준

팀원은 각자 보유한 조사·설계·구현 근거로 공통 설계가 구별되는 의미로 해석되고 담당 상세 설계를 진행할 수 있는지 검토한다. 모호한 대상/값/동작, 독립 상태 혼재, 정상·오류·반복 순서 및 영향 범위의 모순, 누락/중복, 실제 지원 근거 부족을 확인한다. 모든 세부 구현 조건이나 모든 UI 조작을 미리 고정하지 않는다. 기존 산출물은 재사용하고 공통 의미 변경은 R01이 통합한다.

## 2. 공통 기준의 권위와 경계

- **C01 네 핵심 업무:** 등록·갱신(수정 포함)·삭제·조회 구별. 세부 갱신 효과는 검증 전 후보.
- **C02 주체·인증:** 사용자/자체 시스템/외부 시스템 3종. 계정·인증·권한·역할은 별도; 자체 계정 및 외부 직접 인증 원칙.
- **C03 세 저장본:** ADR-004(main) 및 D03: 편집본·최신본·반영본, 공통 lesson_id, 독립 변경, 전체 과거 본문 누적 없음, 최소 운영 기록. 외부 업무는 명시 확정 최신본(정보가 필요한 경우) 및 수락 고정 입력.
- **C04 승인·범위:** 개별/명시 선택 일괄 지원, 외부 변경 명시 승인, 순수 조회는 변경 승인 없음. 미수락 효과 금지.
- **C05 결과와 증거:** 수락/시도/목표 결과/조회·관측/외부 상태 구별. 확인된 정확 범위만 반영, 불명은 실패/부재 아님. 종료 목표 자동 재개 및 rollback 없음.
- **C06 삭제·연결:** 논리 삭제 우선. 내부 레슨/계정 삭제와 외부 등록물 삭제·연결 해제·세션 폐기 구별. 인증 비밀 실제 폐기.
- **C07 공통 정책 검토안:** EP01~12 및 OV01~04: 자동 내부 재시도 0(상세 승인 전), 동일 외부 효과 자동 재실행 금지, 일괄 독립 안전성과 정책 적용 시만 계속, 아니면 차단. 상세 정책/실행 계약 미확정.
- **C08 실제 지원·실행 경계:** 23/28 직접 기능 근거, 28/34 논리 목표 후보; 대행 허용 및 실제 지원 미확인. 기존 mock-only·구현 보류 유지, 자동 모니터링 비활성.

D01~D08은 해당 브랜치 승인 방향, W03 범위 승인 방향 유지. W04~W06은 팀 검토 후보. AM/INT/OV 보완은 기존 원장과 함께 읽으며 문서 간 의미 충돌은 CHANGE_REQUEST로 기록. 이전 11/30 공통 기준의 추적·기존 산출물·합의 IF를 보존하고, 변경 의미만 대조한다.

## 3. 검토 문서 — 반드시 고정 링크 사용

| ID | 문서 | 확인 내용 |
|---|---|---|
| A01 | [선행 결정 D01~D08](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/predecision-register.json) | 공통 결정 권위 및 미결, W01~W07 |
| A02 | [서비스 범위](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W03-SERVICE-SCOPE-REVIEW.md) | 범위·후보·제외 기준 |
| A03 | [공통 용어](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W04-COMMON-TERMS-REVIEW.md) | 주체·객체·동작·상태 |
| A04 | [용어 구별 검증](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W04-SEMANTIC-REMEDIATION-REVIEW.md) | 구별 가능성과 잔여 경계 |
| A05 | [사용자 스토리 v3](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-USER-STORIES-MENTOR-REVIEW.md) | 12개 시간순 이용 상황 및 45 오류 |
| A06 | [전체 사용자 목적](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-USER-STORIES-REVIEW.md) | 48개 목적과 동작 참조 |
| A07 | [시스템 흐름](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-FLOW-DEPENDENCIES-REVIEW.md) | 176개 흐름/조건/의존성 |
| A08 | [상태 전이](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-STATE-TRANSITION-REVIEW.md) | 16 상태 축/50 값 및 전이 |
| A09 | [플랫폼·오류 정책](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W06-PLATFORM-ERROR-POLICY-REVIEW.md) | 7×4 근거 및 EP01~12 |
| A10 | [의미 검증 보고](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-W06-SEMANTIC-REVIEW.md) | v3 보완과 28개 합성 검사 |

정형 자료(자동 분석 및 세부 확인):

| ID | 원장 | 확인 내용 |
|---|---|---|
| J01 | [정규화 개념](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-common-concepts.json) | 개념 원장 |
| J02 | [원자 동작/의미 효과](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w04-q06-consolidated.json) | 구별되는 대상·읽기·변화 |
| J03 | [동작 원장](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-service-action-ledger.json) | 동작 후보 |
| J04 | [흐름 원장](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-flow-dependencies.json) | 176 흐름/34 목표 |
| J05 | [상태 원장](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-state-transition-ledger.json) | 상태 전이 |
| J06 | [정형 사용자 스토리](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-user-stories.json) | 48 목적/349 검토행 |
| J07 | [W05 의미 보완](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-semantic-amendments.json) | AM01~08 |
| J08 | [W05 통합 보완](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-integration-refinements.json) | INT01~05 |
| J09 | [W05/W06 적용 보완](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-policy-overlay.json) | OV01~04, 최신 해석 |
| J10 | [플랫폼 업무 근거](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-platform-work-evidence.json) | 28행, 기능 존재와 지원 분리 |
| J11 | [공통 오류 정책](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-error-response-policy.json) | 12 정책, 미결 |
| J12 | [오류 사례 분류](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w06-r02-error-case-mapping.json) | 153행, 67/15/71 |
| J13 | [검증 원장](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-w06-semantic-review.json) | 의미 검토 및 참조 모형 |
| J14 | [기존 통합 참조 검사](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/w05-integration-replay-results.json) | 39 시나리오+214 목표 사례 |
| J15 | [공통 상태/판정](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-state-baseline-proposal.json) | D07 기준선 |
| J16 | [플랫폼별 완료 목표](https://github.com/ik-e/chaja-you/blob/d218884134d937098aca07cf7160090b44b0297d/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/d07-platform-completion-proposal.json) | 28 업무/34 목표/12 조건 |

## 4. 팀원별 독립 검토

### R02 — 데이터·DB·정보 준비 ([TASK-060](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-060.json))

우선 문서: A01, A03, A05, A08, A09, J01, J05, J10, J11, J12. 공통 A01/A05/A09/A10 및 필요한 원장 확인.

- 객체 식별·관계·세 저장본 독립성, 최신본/고정 승인/반영 범위와 공유 프로필의 표현 가능성
- 부재·미확인·비적용·조회 오류의 데이터 구별 및 저장 충돌/응답 유실/동일 명령
- 플랫폼별 필수 정보·제약·가격/자료·보완값 저장 경로와 오류 정책
- 기존 PR71/70과 데이터·PREP 계약의 의미 충돌 및 DB 최소 구조 영향

IF: IF-02, IF-03, IF-04, IF-07, IF-08. 기존 TASK-060 산출물/브랜치에 변경점과 검토 근거 기록. 12/2 구현 필수 인계 목표, 12/4 기존 목표 유지.

### R03 — 시스템 동작·상태·API/오류 ([TASK-061](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-061.json))

우선 문서: A01, A04, A05, A07, A08, A09, J02, J03, J04, J05, J07, J08, J09, J11, J13. 공통 A01/A05/A09/A10 및 필요한 원장 확인.

- 요청/수락/실행/확인/종료 및 내부·외부 효과/응답 유실의 분리; 순수 조회와 쓰기 게이트
- 목표별 결과, 부분 효과, 일괄 오류 영향 및 안전한 후속 읽기/새 요청·멱등성
- 권한 상실/세션 폐기 및 삭제 충돌, 도달 불가·누락·중복 동작
- 현행 H1~H9/Store/CO/KNOW/RESULT 및 PR70·기존 테스트와 변경 영향

IF: IF-01, IF-02, IF-03, IF-05, IF-06, IF-08. 기존 TASK-061 산출물에 영향표 및 필요한 재검증 사례 연결. 12/2 필수 계약 검토, 12/4 기존 목표 유지.

### R04 — 사용자 스토리·UI ([TASK-062](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-062.json))

우선 문서: A01, A03, A05, A06, A09, J06, J09, J11. 공통 A01/A05/A09/A10 및 필요한 원장 확인.

- 12 이용 상황 전체 사용자 SVO, 정상/오류/반복 순서와 복귀 조건, 사용자/시스템 동작 분리
- 등록·갱신·삭제·조회 목적 독립, 저장/승인/요청/결과 확인 구별; 불필요 조작 최소화
- 미지원/불명/직접 가이드, 대상 및 영향 확인, 부분 결과/후속 조치의 이해 가능성
- 기존 사용자 흐름·화면/기능 명세와의 변경 영향, API/정보 준비 협의 필요 지점

IF: IF-01, IF-06, IF-07, IF-08. 기존 TASK-062 사용자 흐름/기능명세에 변경점·누락만 반영. 12/1 핵심 스토리 인계 및 12/2 필수 교차 검토, 12/4 기존 목표 유지.

### R05 — 외부 업무·실행·인증/보안 ([TASK-063](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-063.json))

우선 문서: A01, A05, A08, A09, J04, J09, J10, J11, J16. 공통 A01/A05/A09/A10 및 필요한 원장 확인.

- 7 플랫폼×4 업무의 직접 기능 근거, 정확 외부 대상과 실제 효과·권한·대행 허용·기술 검증의 구별
- 뮬 최신글의 실제 전후 효과/ID·제약, 미확인 삭제/갱신, 공유 프로필 영향, 추가 등록 선행 업무
- 플랫폼별 완료 근거와 실제 readback, 모의 테스트와 실증 구별
- Runtime/Adapter/Viewer/인증 세션 및 실패·정리의 기존 계약 영향

IF: IF-04, IF-05, IF-06, IF-08. 기존 TASK-063/조사 산출물 재사용. 기존 부재·복귀 후 협의 조건 유지, 기한 없음. 대리 ACK 금지. 외부 관련 미합의 IF는 HOLD.

## 5. 검토 결과 판정 및 제출

| 판정 | 의미 |
|---|---|
| ACK | 검토 범위에서 공통 의미 충돌 없음 |
| CHANGE_REQUEST | 공통 의미/범위/불변 조건의 변경 필요 |
| DETAIL_DELEGATED | 담당 상세 설계에서 해결 가능 |
| HOLD | 근거/합의 부족, 영향 범위만 보류 |
| NOT_REVIEWED | 미검토 또는 미응답 |

[검토 결과 작성 양식](COMMON-DESIGN-REVIEW-RESPONSE-TEMPLATE.md)을 기존 소유 경로 또는 기존 검토 문서에 사용한다. PR #69 Conversation에 역할, 기준 커밋, 판정 요약과 결과 문서 링크를 남긴다. 무응답·형식 통과·mock 통과는 ACK가 아니다. 리뷰 대상 원본 직접 편집/다른 owner 파일 수정 금지. 이미 합의된 결정에 변경 요청을 하려면 구체 반증/영향을 제시한다.

## 6. 미결 항목 및 보류

| ID | 항목 | 검토 주체 | 경계 |
|---|---|---|---|
| H01 | 내부 재시도 허용목록·횟수·타임아웃 | R03·R01 | 상세 정책; 기본 비활성 |
| H02 | 새 외부 인증/공식 위임, 외부 접근 종료 | R05·R03·R01 | 지원·권한 근거 및 보안; 복귀 후 외부 구간 HOLD |
| H03 | 수락 전 승인 철회 | R03·R04·R01 | 일반 실행 취소 아님 |
| H04 | 진행 업무와 삭제 충돌·보존/파기·정리 순서 | R02·R03·R01 | 논리 정책/DB 영향, 인증 실제 폐기 유지 |
| H05 | 운영 알림 채널/임계치/보존 | R01·R03 | 자동 알림 비활성 |
| H06 | 무변경 완료·실제 플랫폼 효과·허용·읽기 경로 | R05·R02·R03·R04 | 기능 존재≠효과≠대행 가능. 미검증 목표 활성 금지 |
| H07 | DB/ERD·API/Port/UI 및 기존 계약 영향 | R02·R03·R04·R05 | 담당 설계와 교차 검토; 전체 조합 독립 검증 미완료 |

## 7. 검증 근거와 종료 기준

기존 의미 검토: 12개 이용 상황, 48개 목적·99개 사용자 동작 참조, 45개 오류 정책 연결, 153개 사례 분류(67/15/71), 합성 28/28. 기존 W05 39+214 참조 모형 결과 보존(이번 재실행 아님). 전체 176개 흐름/349개 행의 독립 조합 검증과 실제 플랫폼/제품 시험은 미완료. 26개 핵심 문서/원장 링크 및 blob 기준선 확인.

R01은 변경 요청·보류의 정확 영향 범위를 통합하고 필요한 소비자 ACK와 재검증 결과로 최종 기준선을 별도 확정한다. 진행 가능한 비영향 상세 설계는 병행하되 미합의 외부 IF/실행·마이그레이션은 보류. 기존 구현 재개는 별도 명시 승인 조건을 따른다.

[기계 판독용 기준선 및 검토 배정](common-design-review-baseline.json)
