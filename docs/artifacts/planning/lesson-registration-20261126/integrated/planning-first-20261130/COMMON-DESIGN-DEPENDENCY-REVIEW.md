# 공통 설계 의존 관계 및 결정 구조 — 2026-12-01

**R01/TASK-058 · 구조 검토 완료 · 잔여 공통 판단 및 최종 기준선 확정 대기**

검토 기준: [설계 작업 head f360491](https://github.com/ik-e/chaja-you/commit/f3604919301fa2bea1535468dfbdcfc9f30ef465) · 기존 공동 검토 pin `d218884134d937098aca07cf7160090b44b0297d` 유지. main snapshot `c96165b51bfe1f667d97383c0c36b83936965025`. 이 문서는 기존 원장 참조 인덱스이며 새로운 정책 정본/승인 또는 TASK 배정이 아니다.

## 1. 설계 구조와 책임

기획 및 ADR → 선행 공통 결정 → 서비스 범위 → 용어/동작/상태 → 사용자·시스템 흐름 → 공통 판단·논리 DB 검토 → 최종 공통 기준선 → 상세 계약 통합 → 제품 검증. 이는 검증 선후 관계이며 팀원 착수의 직렬화가 아니다. 상세 설계 초안은 병행, 공통 의미가 깨지는 반증만 상위에 환류한다.

```mermaid
flowchart TD
  P[기획 / ADR-004] --> D[D01~D08 공통 방향]
  D --> W3[W03 서비스 범위]
  W3 --> W4[W04 용어·동작]
  W4 --> W5[W05 사용자/시스템 흐름·전이]
  W5 --> W6[W06 공통 판단 및 논리 DB 검토]
  W6 --> C[공통 내부 통합 검증 / R01 기준선]
  D -. 공통 방향 참조 .-> R[팀원 상세 설계 병행]
  R -. 공통 반증만 환류 .-> W6
  C --> W7[W07 상세 계약·통합 검증]
  R --> W7
  W7 --> T[별도 구현 재개 판단]
```

## 2. 선행 결정 D01~D08

아래 D ID는 12/1 predecision-register namespace다. 11/30 기존 D/I 원장 ID와 동일 이름이어도 별도이며, ADR-004 및 명시 합의를 우선한다. 다음 그래프는 기존 원장 직접 선행 관계를 그대로 사용한다.

```mermaid
flowchart TD
  D01[D01 서비스 범위]
  D02[D02 주체·소유·권한]
  D03[D03 레슨 식별·3종 저장본]
  D04[D04 외부 계정·대상·지원 업무]
  D05[D05 정보 준비·검증·보완]
  D06[D06 승인·수락·실행]
  D07[D07 결과·관측·반영]
  D08[D08 삭제·연결 종료·보존/파기]
  D01 --> D02
  D01 --> D03
  D02 --> D03
  D02 --> D04
  D03 --> D04
  D01 --> D05
  D03 --> D05
  D04 --> D05
  D02 --> D06
  D04 --> D06
  D05 --> D06
  D04 --> D07
  D06 --> D07
  D02 --> D08
  D03 --> D08
  D04 --> D08
  D06 --> D08
  D07 --> D08
```

| 결정 | 직접 선행 | 후속 영향 예시 | 현재 |
| --- | --- | --- | --- |
| D01 서비스 범위 | 기획·ADR | W03, CP-06, CP-13, CP-14 | 브랜치 방향 확정 |
| D02 주체·소유·권한 | D01 | W04, CP-13, CP-14 | 브랜치 방향 확정 |
| D03 레슨 식별·3종 저장본 | D01, D02 | W04, CP-10, CP-11, CP-12, IF-02, IF-07 | 브랜치 방향 확정 |
| D04 외부 계정·대상·지원 업무 | D02, D03 | W03, CP-07, CP-13, CP-14, IF-04, IF-05, IF-06 | 브랜치 방향 확정 |
| D05 정보 준비·검증·보완 | D01, D03, D04 | W04, W05, CP-10, IF-03, IF-07 | 브랜치 방향 확정 |
| D06 승인·수락·실행 | D02, D04, D05 | W05, CP-02, CP-04, CP-06, IF-01, IF-05, IF-08 | 브랜치 방향 확정 |
| D07 결과·관측·반영 | D04, D06 | W05, CP-02, CP-03, CP-04, CP-07, IF-05, IF-08 | 브랜치 방향 확정 |
| D08 삭제·연결 종료·보존/파기 | D02, D03, D04, D06, D07 | W05, CP-11, CP-12, CP-14, IF-02, IF-05, IF-06, IF-08 | 브랜치 방향 확정 |

## 3. 설계 단계의 의존 관계

| 단계 | 산출물 | 기존 원장 상태 | 통과 조건 |
| --- | --- | --- | --- |
| W01 | 기획 기준선과 확정 사항·검증 원칙 선별 | initial_review_done | 기획·ADR·기존 계약의 권위와 변경 범위 구별 |
| W02 | 선행 결정 원장 | completed_branch_only | D01~D08의 의미 및 보류 범위 확인 |
| W03 | 기획 기반 독립 동작 후보 | scope_baseline_approved_branch_only | 동작 포함/제외/조건부 구별 |
| W04 | 최소 공통 용어 | distinguishability_review_candidate_ready_for_r01 | 정확 대상·상태·동작·관계 및 영향 구별; 세부 필드 불필요 |
| W05 | 사용자 스토리/서비스 동작 원장 및 범위 결정 | mentor_v3_semantic_review_remediated_candidate_pending_final_review | 정상·오류·반복 목적과 시스템 전이의 의미 일치 |
| W06 | 정책 및 논리 DB·ERD | error_policy_semantic_remediation_candidate_db_not_started | 공통 판단의 적용 범위와 위임/HOLD 결정; R02 논리 DB와 교차 대조 |
| W07 | API·프로토콜·기능/UI·상세 설계와 영향 대조 | not_started | 담당 상세 설계·IF 직접 합의·구현 영향과 시험 조건 검증 |

W06은 공통 정책과 논리 DB를 같은 원장 단계에서 검토하되, R02가 담당하는 물리 DB·세부 필드·저장 형식 전체 완료를 공통 설계 확정의 일률적 선행 조건으로 삼지 않는다. W07은 상세 설계 검증·합의의 단계이지 팀원이 지금까지 미착수였다는 뜻이 아니다.

## 4. 기존 정책 의존·적용 위치

기존 17개 CP의 10개 유지/3개 통합/4개 참조 권장 구조를 유지한다. 통합/참조는 규율 제거 또는 정책 승인 아님. 상세 적용 의미는 필요성 검토 원장 및 기존 D/EP/ADR/계약에서 참조한다.

| 기존 정책 | 검토 처분 | 선행 결정 | 관련 IF (유지 항목 중심) |
| --- | --- | --- | --- |
| CP-01 오류 영향 및 정보 보호 | 통합 | D06, D07 | 통합·참조 목적지 |
| CP-02 중복 방지와 처리 불명 | 유지 | D06, D07 | IF-01, IF-02, IF-05, IF-08 |
| CP-03 자동 복구의 안전 경계 | 유지 | D06, D07 | IF-05, IF-08 |
| CP-04 일괄 오류 및 부분 효과 | 유지 | D06, D07 | IF-01, IF-05, IF-08 |
| CP-05 서비스 업무 범위와 지원 | 참조 | D01, D04 | 통합·참조 목적지 |
| CP-06 요청·승인·수락 | 유지 | D05, D06 | IF-01, IF-02, IF-03, IF-05, IF-07 |
| CP-07 업무 결과와 관측 | 유지 | D04, D07 | IF-01, IF-02, IF-05, IF-08 |
| CP-08 무변경·후속 업무 | 통합 | D06, D07 | 통합·참조 목적지 |
| CP-09 레슨 식별 및 세 저장본 | 참조 | D03 | 통합·참조 목적지 |
| CP-10 정보 정확성·권리·반영 | 유지 | D03, D05 | IF-02, IF-03, IF-04, IF-07 |
| CP-11 삭제·연결·자료 보호 | 유지 | D02, D03, D04, D08 | IF-01, IF-02, IF-04, IF-05, IF-08 |
| CP-12 보존 및 파기 | 유지 | D03, D06, D07, D08 | IF-02, IF-05, IF-08 |
| CP-13 주체·소유·권한 | 유지 | D02, D04 | IF-01, IF-02, IF-04, IF-05, IF-06 |
| CP-14 외부 인증 및 세션 생애주기 | 유지 | D02, D04, D08 | IF-05, IF-06, IF-08 |
| CP-15 재인증 및 접근 종료 | 통합 | D02, D06, D08 | 통합·참조 목적지 |
| CP-16 운영 확인·품질·개선 | 참조 | D07, D08 | 통합·참조 목적지 |
| CP-17 제공·실행·변경 거버넌스 | 참조 | D01, D04 | 통합·참조 목적지 |

## 5. 남은 결정과 정확한 차단 범위

| 항목·우선 | 차단 범위 | 현재 안전 기본값 | 다음 판단·책임 |
| --- | --- | --- | --- |
| H01 상세 위임·조건부 | 자동 내부 재시도 활성화만 | 기본 자동 재시도 0, 동일 외부 효과 자동 재실행 금지. 최초 수행·안전 읽기/정리는 별개. | R03이 실패 위치/외부 효과 없음/승인 불변 조건을 구분, 허용목록·횟수·타임아웃은 상세. 새 활성화는 R01 판단. (R03·R01) |
| H02 공통 경계 확인·외부 HOLD | SNS 인증 상태 재사용·재인증·공식 위임·세션 종료 관련 외부 경로 | 사용자 직접 인증, 플랫폼별 관리 권한·업무 승인·세션 격리, grant 비노출 유지. SNS 공유는 사용자 명시 승인 필요 방향이지만 플랫폼 허용/보안/실제 지원 전 비활성. | R01·R05·R03·R04가 승인 범위/철회/만료/실제 권한 상실과 뷰어 종료 구별. 사용자 승인만으로 공유를 허용하지 않음. (R05·R03·R01) |
| H03 조건부 확인 | 별도 승인 대기 단계에서의 철회 UX/API만 | 수락 전 명시 승인 및 범위 검증, 수락 후 일반 취소·변경·자동 재개 없음. | R03/R04가 독립 승인 대기 단계 실제 필요·존재를 제시할 때만 R01 판단. 없으면 기존 수락 경계 적용. (R03·R04·R01) |
| H04 최우선 공통 판단 | 진행 업무와 삭제 충돌, 참조 정리·보존/물리 파기 및 이에 종속된 DB/API/UI 완료 판정 | 내부 삭제와 외부 삭제/연결 해제 구별; 실제 권한 상실 즉시 해당 접근/효과 차단; 인증 비밀 실제 폐기; 불명/지연 효과 근거 보호. 전체 과거 레슨 본문 미누적. 30일 잠정 계약 일반화 금지. | R01이 CP-11 삭제 수락/신규 사용 제한/완료 경계를 먼저 결정하고 CP-12 보존 목적·최소 항목·파기 조건·책임을 결정; R02/R03과 참조·지연 효과·법적 근거 및 상세 기간/백업 검토. (R02·R03·R01) |
| H05 SV/운영 상세 위임 | 자동 운영 알림·운영 접근 활성화만 | SV-W07/EP12 참조, 비민감 최소 기록, 일반 사용자 업무 관리자 개입 강제 없음; 알림 비활성. | SV-W08 검토 및 R01/R03 역할·채널·임계치·보존 결정. 기존 SV ID 보존. (R01·R03) |
| H06 공통 판정 확인·플랫폼 HOLD | 무변경 완료 및 실제 플랫폼 효과·지원·대행 허용·독립 readback이 미검증된 목표 | 기능 존재/대행 허용/실행/확인 별개. 목표의 정확 효과 증거만 완료. 상품 존재·승인 전만으로 이번 크몽 접수 확정 금지. 불명 유지, 동일 효과 추가 쓰기 금지. | R01은 무변경·부분효과·불명 판정 원칙만, R05/R02/R03/R04는 목표별 증거/직접 제출/실제 경로를 검증. 내부 no_change 계약과 외부 무변경 구별. (R05·R02·R03·R04) |
| H07 통합 검증 게이트 | 미합의 IF에 실제 의존하는 구현/최종 상세 설계 | 다른 독립 상세 설계 병행; 미응답·mock 통과·R05 의견 대리 ACK 금지. | 제공자와 모든 영향 소비자 직접 합의·고정 근거/시험 확인. 공통 반증만 R01 환류. R05 외부 HOLD 유지. (R02·R03·R04·R05) |

H04(삭제·보존/파기)를 가장 먼저 검토한다. H02/H06은 공통 경계를 명확히 하더라도 실제 플랫폼 증거와 권한이 없으면 해당 외부 목표를 계속 HOLD한다. H01/H03/H05는 필요성 및 적용 조건을 구분하고 상세 수치·UX를 공통 설계에서 과잉 결정하지 않는다. H07은 새 공통 정책이 아니라 통합 검증 게이트다.

## 6. 상세 설계와 계약 연결

| IF | 제공 → 소비 | 연결 정책(유지 항목 중심) | 현재 검증 경계 |
| --- | --- | --- | --- |
| IF-01 UI–API | R03 → R04 | CP-02, CP-04, CP-06, CP-07, CP-11, CP-13 | 해당 구간 직접 합의 확인 |
| IF-02 API–DB | R02 → R03 | CP-02, CP-06, CP-07, CP-10, CP-11, CP-12, CP-13 | 해당 구간 직접 합의 확인 |
| IF-03 정보 준비–API | R02 → R03 | CP-06, CP-10 | 해당 구간 직접 합의 확인 |
| IF-04 플랫폼 규격–데이터 | R05 → R02 | CP-10, CP-11, CP-13 | 외부 HOLD |
| IF-05 Coordinator–실행기 | R05 → R03 | CP-02, CP-03, CP-04, CP-06, CP-07, CP-11, CP-12, CP-13, CP-14 | 외부 HOLD |
| IF-06 인증 뷰어–UI/API | R05 → R04,R03 | CP-13, CP-14 | 외부 HOLD |
| IF-07 필드–UI | R02 → R04 | CP-06, CP-10 | 해당 구간 직접 합의 확인 |
| IF-08 오류·복구·P2 확장 | R03 → R02,R04,R05 | CP-02, CP-03, CP-04, CP-07, CP-11, CP-12, CP-14 | 외부 구간 HOLD |

관련 TASK: R02 TASK-060, R03 TASK-061, R04 TASK-062, R05 TASK-063. R05의 전달 의견은 공통 변경 요구 없음으로 처리됐으나 R05 HOLD를 ACK로 변경하지 않는다. 정확한 IF 제공자·소비자 직접 합의 및 기존 근거 재사용, 변경·누락·불명만 보완한다.

## 7. 통합 시 주의할 기존 차이 및 후속 검증

| 항목 | 근거 | 영향 | 처리 |
| --- | --- | --- | --- |
| 서로 다른 D namespace | 11/30 baseline D02/D09 vs 12/1 D02/D03; necessity review X01 계승 | 기존 TASK/IF의 D ID를 날짜 없는 동일 결정으로 해석하면 잘못된 범위 적용 | 기존 11/30 D/I 참조를 역사로 유지, 12/1 D는 predecision-register 기준으로 한정. ADR-004 우선. |
| 전체 확정 버전 보존 문구 | TASK-060 배정 scope의 전체 버전 기본/최신+이전5 fallback 및 R02 main의 불변 revision 참조 vs ADR-004/D03 | 레슨 저장·이력 UI·DB FK·업무 증거 보존 | 세 저장본과 승인/업무 최소 기록으로 의미 대조. revision 식별/동시성 유지 가능하나 전체 본문 누적은 별도 승인 없이 적용 금지. R02/R03/R04 소비자 대조 및 R01 판단; migration 미승인. |
| 정책 필요성 검토와 보완 적용 분리 | common-policy-necessity-review PV01~08 보완 미적용 | 통합/참조 분류만으로 정책 결함 해소나 H01~07 해제를 선언할 위험 | PV08까지 실제 소비 원장/설계에서 필요한 규칙·상태·판정만 연결하고 대표 반례 재검증. 사건 원문 복제 금지. |
| 검토 기준선과 현재 팀 상세 자료 | d218884 고정 검토 pin 및 R05 HOLD, 이후 R02 main 변경 | 기존 팀원 검토를 새 후보에 무조건 승계하거나 최신 작성본을 최종 ACK로 오인 | 핀을 유지해 원 검토 재현, 변경 영향만 별도 대조 및 직접 ACK. 설계 작성/검증/채택/구현 활성 별도. |
| 사용자 스토리의 외부 기존 초안 제출 | SC03 관련 지원 업무 및 D07 크몽/탈잉 심사 제출; R04 협의 의제 | 새 상품 등록과 기존 외부 임시저장 상품의 제출에서 대상·효과·확인 경로가 다를 수 있음 | R04·R05 기존 스토리/목표를 비교해 구별이 필요할 때만 공통 사용자 목적·동작 보완. 실제 허용/실행은 H06 HOLD. |

사건 기록은 원문·사건 로그를 유지하되 작업 기준에는 재사용할 상태/판단/규칙/검증 조건만 연결한다. PV01~08 및 EP01~12의 참조와 필요성 분류는 기존 원장에 보존되어 있으며, 이번 구조 검토는 해당 보완 적용 완료를 선언하지 않는다.

## 8. 남은 작업 순서와 완료 조건

| 단계 | 선행 입력 | 산출물 | 완료 조건 |
| --- | --- | --- | --- |
| 공통 판단 보완 | D01~D08 방향, W03~05 후보, CP 필요성/의미 검토 | H04 우선: 삭제·보존 경계; H02/H06 공통 조건; H01/H03/H05 위임·비활성 조건; PV01~08 실제 규칙/상태/판정 연결 | 판단 주체·정확 조건·영향 범위·보류 범위 구별, 기존 권위 및 사용자 승인 경계 유지 |
| 공통 내부 통합 검증 | 잔여 공통 판단의 결정/명시 HOLD | 범위↔용어↔동작↔스토리↔상태↔정책의 양방향 추적 및 충돌 대조 | 구별 불가·영향 모호성·논리 모순/누락이 남지 않음 또는 정확 영향 HOLD. 실제 상세 수치/물리 구현을 요구하지 않음 |
| 공통 기준선 확정 | R01 공통 변경 판단, 필요한 팀원 영향 검토 | 승인 commit, 범위 및 공통 규칙, 적용/미결/HOLD, 변경 영향 | 기존 공동 검토 pin 보존, R01 명시 승인, 필요한 소비자 검토/ACK. 최종 공통 승인과 전체 상세 통합 완료 구별 |
| 담당 상세 설계 통합 | 공통 확정 부분+해당 IF 합의; 초안/독립 영역 병행 가능 | R02 DB/정보, R03 상태/API, R04 흐름/UI, R05 실행/보안 교차 검증 및 기존 성과 재사용 | IF-01~08 단위 검증, 충돌/미확인 범위만 HOLD; TASK-058 완료 의존 TASK-060~063 유지 |
| 제품 검증·구현 재개 판단 | 해당 영역 확정 계약/시험/기존 구현 영향 검증, 별도 승인 | 12/2 필수 구간 검토, 12/3 이후 승인된 mock 구현 재개 조건 및 2트랙 동기화 | 명시 승인 구간·ref·IF·시험·HOLD 기록. 날짜/설계 초안은 승인 아님. 실제 외부 실행/P2 비활성. |

## 9. 검증 결과와 한계

| 검사 | 결과 | 내용 |
| --- | --- | --- |
| D dependency | PASS | D01~08 원장 직접 선행 참조와 영향 대상 존재·순환 없음 |
| W order | PASS | W01~07 통합 검토 순서의 참조 및 순환 없음; 담당 착수의 강제 순서 아님 |
| CP coverage | PASS | 17/17 정책 필요성 분류 보존, 참조 검증 |
| H coverage | PASS | H01~07 정확 차단·안전 기본값·담당 판단 연결 |
| IF coverage | PASS | IF-01~08 공급자·소비자·정책·보류 참조 확인 |
| PV/EP preservation | PASS | PV01~08 및 EP01~12 기존 보존 위치 모두 참조; 적용 완료 아님 |
| authority | PASS | 브랜치 방향·검토 pin·정책 채택 대기 구별 |
| external holds | PASS | 외부 IF의 보류 분리 |

- 구조 검사와 원본 직접 의존·정책 위치·책임 대조 및 대표 의미 경계 검토. 전체 176 흐름/349 행·팀원 최신 상세 전수 검증 아님.

- PV 보완 적용, H 해소 및 최종 기준선 확정 아님. R05 대리 ACK 없음.

- 법적 보존 기간 검증, 실제 제품/플랫폼 실행, 공식 CI/project_docs 미수행. main 및 타 owner 원본 변경 없음.

## 10. 원본 근거

- [predecision-register.json](https://github.com/ik-e/chaja-you/blob/f3604919301fa2bea1535468dfbdcfc9f30ef465/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/predecision-register.json) @ `f360491`

- [common-design-review-baseline.json](https://github.com/ik-e/chaja-you/blob/f3604919301fa2bea1535468dfbdcfc9f30ef465/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-review-baseline.json) @ `f360491`

- [common-policy-necessity-review.json](https://github.com/ik-e/chaja-you/blob/f3604919301fa2bea1535468dfbdcfc9f30ef465/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-necessity-review.json) @ `f360491`

- [common-policy-semantic-review.json](https://github.com/ik-e/chaja-you/blob/f3604919301fa2bea1535468dfbdcfc9f30ef465/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-semantic-review.json) @ `f360491`

- [R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.json](https://github.com/ik-e/chaja-you/blob/f3604919301fa2bea1535468dfbdcfc9f30ef465/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.json) @ `f360491`

- [common-design-baseline.json](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/common-design-baseline.json) @ `a459502`

- [ADR-004_레슨_3종_관리.md](https://github.com/ik-e/chaja-you/blob/c96165b51bfe1f667d97383c0c36b83936965025/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) @ `c96165b`

- [TASK-058.json](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-058.json) @ `becc917`

- [TASK-060.json](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/artifacts/tasks/TASK-060.json) @ `becc917`

- [R02-DATA-DB-DETAIL-20261130.md](https://github.com/ik-e/chaja-you/blob/c96165b51bfe1f667d97383c0c36b83936965025/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) @ `c96165b`

[기계 판독용 의존 관계 인덱스](common-design-dependency-review.json)
