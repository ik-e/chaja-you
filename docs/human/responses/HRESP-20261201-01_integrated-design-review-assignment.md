# HRESP-20261201-01 · 전원 통합 설계 검토 배정

- target: INTENT-DESIGN-003, PHASE-20261130-01, TASK-058, TASK-060~063, SV-SERVICE-CRITERIA
- action: modify
- authority: R01
- date: 2026-12-01
- drafted_by: AI (R01 대화 지시 기록; 담당자 수신/착수/ACK 아님)
- 적용: 기존 배정 및 12/2 구현 필수 설계 검토, 12/3 조건부 mock 재개 판단 보완. 새 TASK/PR, 담당 변경, 실제 실행 승인 아님.

## 사람의 지시 원문

> 지금 공통 설계 및 팀원 자신의 설계 그리고 서비스 기준 설계 검토를 모든 팀원에게 작업을 할당하면 좋을 것 같은데 너 생각은 어때?

> 그러면 팀원들이 검토작업을 할 수 있도록 할당해봐

## 목적과 고정 입력

전원이 각자 관점에서 공통 설계·담당 설계·설계 간 연결·서비스 기준을 독립 검토하여 구현 전 누락·모순·모호성·가치 저해를 발견한다. 모든 구현 세부를 선결정하거나 문서를 늘리는 작업이 아니다.

- [공동 검토 R1 및 A/J 목록](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-REVIEW-BASELINE.md) (원 검토 pin d218884134d937098aca07cf7160090b44b0297d), [결과 양식](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-REVIEW-RESPONSE-TEMPLATE.md).
- [12/1 공통 정책 원장](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-POLICY-REVIEW.md), [정형 원장](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json), [내부 통합 검증](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-internal-integration-review.json). CP 10개 판단 기준과 기존 참조; 설계 브랜치 내 판단 기준 확정과 최종 통합 승인 구별.
- [서비스 기준 V0.3.1 현행 정형 원본](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json), [최종 검토](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/18-SERVICE-CRITERIA-FINAL-REVIEW.md), [검증 보완](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/19-SV-VERIFICATION-FOLLOWUP.md). 설계 기준 채택, 실제 평가 미착수. 상세 지표/필수 조건은 필요한 근거만 참조.
- 각자 담당 TASK·최신 본인 산출물/IF/검증 근거의 commit/path/ID 고정. 기존 근거 재사용, R1 대비 변경·미확인·충돌만 추가 검토.
- [R02 표본 HOLD](https://github.com/ik-e/chaja-you/pull/69#issuecomment-7297962138), [R05 HOLD 처리](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.md) 보존. 전체 ACK로 확대 금지.

## 전원 공통 검토 범위 및 완료 조건

1. 공통 설계: 범위·주체/객체/상태/동작·사용자 스토리·시스템 흐름·정책·정상/오류/반복/불명·권한의 구별, 누락/모순 및 담당 설계 영향 확인. R1과 CP 보완 적용 차이 확인.
2. 자신의 상세 설계: 기획→사용자 목적/동작→데이터/상태/계약→검증 추적, 구현 가능성, 책임·완료 조건, 기존 설계/코드 영향. 구별 가능한 수준이면 불필요한 상세 고정 없음.
3. 설계 간 연결: 제공/소비 IF의 정확 대상·입출력·조건·효과·책임·오류/불명·시험 조건 대조 및 관련 담당자 직접 합의. 미합의 영향만 HOLD, 타 owner 원본 임의 변경/대리 ACK 금지.
4. 서비스 기준: SV-C-038 업무 부담 감소, 039 업무 목적 달성, 040 이용 편의성, 041 정확성, 042 안전성, 043 신뢰성, 044 지속 제공 가능성 모두 검토. 담당 설계가 가치·품질을 충족/저해하는 방식, 필요한 관측, 필수 조건·정량/정성 검증·운영 대응 적절성 및 미확인/비적용 근거 제시. 필수 실패는 다른 성과로 상쇄 금지. 실제 시험/평가, 수치 목표 확정, 자동 운영/알림/새 기능 활성화 지시 아님.

기존 양식에 기준 commit, 검토 범위·판정(ACK / CHANGE_REQUEST / DETAIL_DELEGATED / HOLD / NOT_REVIEWED), 근거·발견 사항·영향/IF·차단 여부·보완/검증 방법·실제 실행 여부·미검토 사유를 기록한다. 4개 범위 모두 확인하되 근거 없는 전수 PASS 금지. 본인 영역 결함 보완 및 직접 IF 협의, 공통 의미/범위/필수 기준/미해결 충돌은 R01 상신. 기존 결과/경로/브랜치 재사용, 신규 파일/PR 강제 없음. PR #69에 역할·기준선·범위별 판정·결과 링크·차단/미확인 요약 인계.

## 기존 TASK에 연결한 담당별 중점

| 담당/TASK | 중점 (공통 4개 범위 모두 적용) | 인계 목표 |
| --- | --- | --- |
| R01 / TASK-058 | 서비스 목적/가치·공통 정책/용어/상태/스토리·SV 기준 자체·설계 간 의존성·판정 통합. 자신의 공통·SV 설계도 검토/보완, READY/CONDITIONAL/HOLD 및 재개 범위 결정. | 12/2 |
| R02 / TASK-060 | 세 저장본/정확 대상·데이터/DB/PREP·정보 출처/권리·동시성/중복/삭제/보존; 정확성·부담 감소·안전·지속성. | 12/2 필수, 12/4 기존 잔여/부재 전 인계 |
| R03 / TASK-061 | 시스템 동작/상태/API·수락/효과/관측/불명·오류/복구/일괄·시험/계측; 목적 달성·신뢰성·안전. | 12/2 필수, 12/4 기존 잔여 |
| R04 / TASK-062 | 사용자 SVO/흐름/UI·편집/저장/승인/직접 수행·오류 안내/후속 행동·불필요 조작; 부담 감소·편의성·목적 달성/신뢰. | 12/1 핵심 인계 유지, 12/2 필수, 12/4 잔여 |
| R05 / TASK-063 | 플랫폼 기능/지원/허용/효과·정확 대상·인증/세션·외부 증거/실행·제약·실패 안전/비용; 안전·목적 달성·정확성·신뢰/지속성. | 기존 부재/가용성 확인 조건 유지; 가능한 기존 검토 재사용, 추가 일정 협의, 대리 ACK 없음 |

## 통합·일정·보류

12/1~2 가용 담당자 병렬 검토, 12/2 R01 통합·차단 결함/교차 계약/서비스 필수 기준 검토 및 보완·영향 재검증. 12/3은 명시 재개 승인된 독립 mock 영역만; 12/4 잔여 인계/발표/제출 계획 유지. R05 미응답/외부 IF 불명은 영향 구간만 HOLD. 실제 로그인/외부 실행/자동화·P2·SV-W09 실제 평가 및 운영 활성화는 별도 승인 전 금지. 모든 영역 완료를 독립 구현의 선행조건으로 하지 않는다. 기존 TASK owner·상태·기한 및 산출물은 변경하지 않고 이 응답과 Phase의 적용 안내로 검토 범위를 보강한다. main 병합·팀 수신/착수/ACK/완료는 별도 확인.
