# 공통 정책 통합 검토 원장 — 2026-12-01

**R01/TASK-058 · 검토 후보 · 신규 정책 승인 없음**

기준: [12/1 공동 검토 R1](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-REVIEW-BASELINE.md) (고정 검토 대상 d218884134d937098aca07cf7160090b44b0297d) · [11/30 착수 기준](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/COMMON-DESIGN-BASELINE.md) · [ADR-004](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) · [SV 설계](https://github.com/ik-e/chaja-you/blob/e7d269ee981bfd83990bf02738e8350c036b7dd0/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/08-SERVICE-CRITERIA-DESIGN-PLAN.md).

R01 요청에 따라 큰 틀만 정리한다. 이 원장은 공통 의미·책임·안전 경계를 정리한 검토 인덱스이며 원래 정책/계약을 대체하지 않는다. CP 번호는 검토용 참조이다. DB/API/UI·수치·플랫폼별 절차는 담당 자율로 유지한다.

- main ADR 및 기존 명시 승인 유지, 12/1 브랜치 승인 방향은 최종 공통 승인 전, 담당 합의는 당시 범위, 검토 후보는 미승인.
- 11/30 D/I와 12/1 D는 다른 namespace; ADR-004가 이전 전체 본문 보존 및 과거 버전 필수 후보를 대체.
- 11/30 ACK를 12/1 최신 기준 ACK로 승격하지 않음. R05 HOLD 유지.
- R01 요청: 큰 틀만 정하고 상세 설계에 불필요한 영향 금지.

## 1. 상위 정책 (17개 / 5영역)

### 오류 대응

| 정책 | 공통 원칙 | 상태·기존 근거 | 담당 및 상세 위임 |
| --- | --- | --- | --- |
| CP-01 오류 영향 및 정보 보호 | 오류 조건과 실제 영향 대상을 구별한다. 기존 정상 정보와 승인된 입력을 보호하고 필요한 보완을 안내하며 권한·근거가 부족한 정확 범위만 차단한다. | 기존 방향 및 상세 설계 재사용 (EP01~05; 11/30 I03/I14; S01, S04, S07, S10, S13, S15) | R02·R03·R04: 오류 코드·문구·필드·보완 화면 |
| CP-02 중복 방지와 처리 불명 | 같은 의미의 재전달은 기존 처리 결과 확인이며 다른 의미의 동일 명령은 충돌이다. 처리 불명과 실제 실패·부재를 구별하고 불명 효과에 같은 쓰기를 추가하지 않는다. 명령 결과 확인과 새 읽기를 분리한다. | 기존 승인·담당 협의 재사용 (I08/I09; EP04/08; H7; S04, S07, S09, S11, S12, S13, S17, S19) | R02·R03·R04·R05: 키·digest·영수증·원자성·조회 경로 |
| CP-03 자동 복구의 안전 경계 | 승인 의미 및 외부 효과를 바꾸지 않는 안전한 내부 복구만 후보로 둔다. 외부 동일 효과 자동 재실행과 종료 업무 자동 재개는 금지한다. 허용·상한·종료 조건 확정 전 내부 자동 재시도 비활성 유지. | 기존 원칙 계승; 활성 조건 위임 (I14; EP06/H01; S01, S04, S07, S10, S13, S17, S19, S20) | R03·R02·R05: 허용목록·횟수·시간·시험; 현행 0회 유지, 공유 정책 변경 시 승인 |
| CP-04 일괄 오류 및 부분 효과 | 오류 목표의 추가 효과를 차단하고 확인된 성공은 유지한다. 독립 안전성이 확인되고 계속 정책이 적용되는 다른 목표만 계속할 수 있다. 영향 또는 독립성이 불명이면 안전 범위에서 차단한다. | 11/30 공통 방향 존재; 최신 적용 확인 (I11; EP07/09; J15; S01, S04, S07, S12, S13, S16, S21) | R03·R02·R04·R05: 의존성·순서·병렬성·효과 예약·증거 |

### 업무 관리

| 정책 | 공통 원칙 | 상태·기존 근거 | 담당 및 상세 위임 |
| --- | --- | --- | --- |
| CP-05 서비스 업무 범위와 지원 | 등록·갱신·삭제·조회 및 반복 부담 해결에 필요한 관련 선행 업무를 구별한다. 기능 존재와 실제 지원·권한·대행 허용·완료 증거는 별개다. 대행 불가 시 확인된 직접 절차 안내; 범위 외 기능이나 실제 실행은 별도 승인. | 브랜치 승인 방향; 실제 지원 HOLD (C01/C08; 12/1 D01/D04; SC03~05; EP02/10; S01, S02, S03, S04, S07, S21) | R01·R05·R02: 플랫폼별 대상·제약·가이드·지원 여부 |
| CP-06 요청·승인·수락 | 정확 업무·대상·정보·효과·범위를 검증하고 외부 변경은 명시 승인한다. 수락 입력과 범위를 고정하고 미수락 효과 금지; 순수 조회는 변경 승인과 구별. 수락 이후 일반 사용자 중단·변경·재개·rollback 금지. | 기존 방향 및 담당 협의 재사용 (12/1 D05/D06; C04; EP05; I07; H7; S01, S02, S03, S04, S07, S11, S12, S15, S17) | R02·R03·R04·R05: 승인/수락 형식·UI; 별도 승인 대기 구간 필요성만 검토 |
| CP-07 업무 결과와 관측 | 종료·시도·목표 달성·조회·외부 상태를 구별한다. 정확 승인 목표별 충분한 증거로 판정하고 접수·공개·심사 승인·삭제를 대체하지 않는다. 불명은 불명으로 제공하며 성공은 보존; 종료 업무 후속 조회는 재실행 아님. | 원칙 계승; 결과 계약 대조 (12/1 D07/C05; EP07/08; AM07; I10/I11; S01, S02, S04, S06, S07, S12, S13, S16, S20, S21) | R03·R04·R05·R02: 판정값 전송·집계·증거·조회 절차; FAILED/NOT_REACHED 대응 확인 |
| CP-08 무변경·후속 업무 | 이미 달성된 상태와 새로운 외부 효과 목적을 구별한다. 값의 일치만으로 효과 발생을 주장하지 않는다. 외부 무변경 완료는 목표·증거가 충분한 경우의 후보이며 현재 자동 CONFIRMED 금지. 후속 쓰기는 새 준비·승인 및 안전 조건 필요. | 내부 no-op 합의와 외부 후보 분리 (H06/AM07; D07; B.SAVE_EXISTING; S01, S02, S06, S11, S13, S15, S21) | R03·R05·R04: 외부 업무별 완료 근거; 내부 동일 내용 저장 기존 계약 유지 |

### 데이터 관리

| 정책 | 공통 원칙 | 상태·기존 근거 | 담당 및 상세 위임 |
| --- | --- | --- | --- |
| CP-09 레슨 식별 및 세 저장본 | 안정적인 레슨 식별과 편집본·최신본·반영본 독립 관리. 각 종류의 존재·변경은 실제 동작에 따르며 과거 확정본 전체 본문을 누적하지 않는다. 명시 확정 최신본과 수락 입력을 구별한다. | main ADR 확정 및 브랜치 방향 계승 (ADR-004; 12/1 D03/SC01~02/C03; I04/I05(보존 대체); S01, S02, S03, S07, S08, S09, S10, S14) | R02·R03·R04: ID 발급·초안 세대·물리 저장·자동저장/복원; 자동저장은 편집본만 영향 |
| CP-10 정보 정확성·권리·반영 | 정보·자료의 의미와 권리를 보존하고 검증·보완한다. 최신본 변경과 외부 반영은 구별하며 실제 확인된 대상·범위의 반영 정보만 변경한다. 기존 확인값을 미확인으로 덮지 않는다. | 기존 방향 및 상세 설계 재사용 (12/1 D03/D05/D07; EP01/04; I04/I07; S01, S02, S03, S04, S08, S10, S11, S12, S16) | R02·R03·R04·R05: 스키마·값 비교·변환 규칙·자료 저장·보완 UI |
| CP-11 삭제·연결·자료 보호 | 내부 삭제·외부 삭제·연결 해제·인증 정리를 독립 효과로 처리한다. 논리 삭제 우선, 영향·권리·필요 참조와 진행 업무를 확인하고 충돌 시 보호한다. 삭제 수락 후 신규 사용 제한, 필수 정리 확인 전 완료 금지. 내부 삭제만으로 외부 삭제하지 않는다. | 브랜치 방향 및 기존 blocker 설계 재사용 (12/1 D08/C06; EP11/H04/K08; I06; S01, S02, S04, S05, S06, S07, S10, S11, S13, S15, S21) | R02·R03·R04·R05: 충돌·잠금·정리 순서·UI; 기존 active_registration blocker 활용 |
| CP-12 보존 및 파기 | 운영 목적에 필요한 승인·명령·효과·관측·정리 근거만 보존한다. 과거 전체 본문 영구 보존을 요구하지 않는다. 권리·보존 의무 및 유효 참조를 검토해 필요한 실제 파기/비식별을 수행한다. 인증 비밀은 종료 규칙대로 실제 폐기. 논리 삭제는 영구 보존 또는 복구 보장을 뜻하지 않는다. | 상위 방향 승인; 구체 보존 미결 (ADR-004; 12/1 D08; H04/K13~16; R03-06; S02, S05, S08, S09, S10, S11, S14, S22) | R01·R02·R03: 목적·기간·법적 근거·백업·키 종료조건; 30일/만료키 잠정 계약 유지 |

### 인증·보안

| 정책 | 공통 원칙 | 상태·기존 근거 | 담당 및 상세 위임 |
| --- | --- | --- | --- |
| CP-13 주체·소유·권한 | 사용자·자체 시스템·외부 시스템과 계정·역할·인증·권한을 구별한다. 정확 자체/외부 계정·대상·관리 관계로 허용 범위를 검증하고 권한 없는 접근·효과를 차단한다. | 기존 방향 계승 (C02; 12/1 D02/D04; I02/I03/I12; EP03; S01, S02, S04, S07, S10, S17, S18, S21) | R02·R03·R05: 자체 인증 구현·식별·연결 수량/공유 제약; 소유권 정책 변경만 상신 |
| CP-14 외부 인증 및 세션 생애주기 | 사용자 직접 인증, 최소 업무 범위의 임시 접근·격리·인증 비밀 저장/노출 금지. 종료·권한 상실·만료 시 접근 차단과 실제 폐기를 구별한다. 공식 위임은 허용·보안 근거 전 비활성. | 기존 계약 재사용; 외부 상세 HOLD (C02/C06; D02/D08; EP03/11; I12/I13; H02; S01, S02, S04, S07, S17, S18, S19, S21) | R03·R04·R05: 세션 시간·전송·grant/owner/generation 기존 세부 계약 유지 |
| CP-15 재인증 및 접근 종료 | 수락 전 인증 실패/만료 시 직접 새 인증 및 정확 계정·대상·승인 재검증 경로 유지. 수락 이후 상태 손실·만료는 기존 실행 경계에 따라 차단·결과 확인; 종료 업무 자동 재개 금지. 화면 연결 해제·자체 로그아웃·권한 철회와 업무 취소·폐기 구별. | 기존 계약 재사용; 확장 HOLD (E07/E08/H02; D02/D08; EP03/11; H6/H7; S02, S04, S05, S13, S17, S18, S19, S21) | R03·R04·R05: 새 인증 조건·이벤트·효과 검증; 수락 후 계속은 별도 변경 승인 전 금지 |

### 운영 관리

| 정책 | 공통 원칙 | 상태·기존 근거 | 담당 및 상세 위임 |
| --- | --- | --- | --- |
| CP-16 운영 확인·품질·개선 | 미해결 오류·안전 위험을 최소 비민감 근거로 기록한다. 위험·영향에 따라 보호/차단하고 사용자 후속 조치를 제공한다. 안전·기능·가치·운영 성과를 별도 판정하며 운영 확인을 정상 업무 필수 승인으로 확대하지 않는다. | SV 상위 방향; 운영 상세 별도 (EP12/H05; I15; SV-D01/08/09/11/12; S01, S04, S07, S10, S18, S22) | R01·R03·R02: SV-W07에서 알림·임계치·수신자·보존·권한; 활성 승인 전 비활성 |
| CP-17 제공·실행·변경 거버넌스 | 설계·모의 시험·실제 지원·운영 허용을 구별하고 mock-only·실제 외부 실행 금지·P2 비활성을 유지한다. 담당 내부 상세는 자율, 공유 계약은 제공자와 영향 소비자 합의. 공통 의미·범위·불변 조건 변경만 R01 상신. | 기존 범위·협업 결정 유지 (C08; I01/I16; SV-D11/12; PHASE/TASK; S01, S07, S17, S21, S22, S23, S24) | 전원: 상세 계약·시험 및 재개 범위 기존 TASK/IF; 일정·후보는 실행 승인 아님 |

## 2. 기존 보류의 처리

| 기존 ID | 정책 | 분류 | 처리 |
| --- | --- | --- | --- |
| H01 | CP-03 | 상세 위임 | I14 안전 복구 방향 계승; 승인 전 재시도 0. 허용목록·상한·시험은 담당 제안 후 필요한 활성화만 확인. |
| H02 | CP-14, CP-15 | 영향 범위 HOLD | 수락 전 직접 새 인증 기존 경로 활용; 수락 후 계속/공식 위임은 근거 및 IF 변경 승인 전 HOLD. |
| H03 | CP-06 | R01 선택 후보 | 별도 승인 대기 구간이 실제 필요할 때만 수락 전 철회 검토; 일반 실행 취소 추가 금지. |
| H04 | CP-11, CP-12 | 일부 위임·일부 결정 | 기존 진행 업무 blocker·참조 보호 재사용. 보존·파기 목적/권리/기간 및 보호 범위만 공통 검토. |
| H05 | CP-16 | SV 위임 | SV-W07 정본에서 운영 세부 설계; 중복 정책 금지. |
| H06 | CP-05, CP-08 | 영향 HOLD·상세 위임 | 플랫폼 지원·효과·무변경 증거는 상세 설계. 공통 의미 구별 불가 시만 상신. |
| H07 | CP-17 | 기존 IF | 새 정책 아님. 기존 TASK/IF 합의 및 영향 검증. |
| EP09/J15 | CP-04 | 계승 및 확인 | 11/30 I11 이미 독립 목표 계속 가능 명시. 적용 조건 합의 확인; 전체 재설계 불필요. |

## 3. 정합성 검토

| 검토 사항 | 확인 내용 | 처리 |
| --- | --- | --- |
| X01 ADR-004 ↔ 11/30 D02/I05/D09 | 이전 전체 확정본 보존은 대체, 과거 버전 목록은 필수 범위 제외. 12/1 D02는 주체·계정으로 다른 namespace. | 동기화; R01·R02·R03·R04: 이력 원문 보존; 현행 참조만 최신 결정 연결 (S07, S08, S10, S14, S15) |
| X02 AX04 및 결과 판정 | 명령 진행/처리 결과/영수증 보존·조회 가능 독립. 신규 FAILED·NOT_REACHED와 현행 GoalVerdict 3종의 의미 대응 확인. | 의미/IF 검증; R01·R03·R02·R04·R05: API enum 일괄 변경 없이 차이 표현 가능성 확인 (S06, S09, S12, S17) |
| X03 자동저장과 확정 저장 | SC01~02 자동저장 승인 방향. R03 초안 영수증 생략 제안과 이전 R02 명령 계약은 상세 협의 중. | 상세 협의; R02·R03·R04: 주기·키·복원 구현 위임; 다른 기기 복귀 등 범위 변경만 상신 (S03, S10, S12, S14) |
| X04 동일 내용 저장과 외부 무변경 | 내부 no_change=새 확정본 생성 없음과 외부 승인 목표 달성 독립. | 상세 위임/증거 HOLD; R03·R04·R05: 내부 기존 계약 유지, 외부 목적별 증거 검토 (S06, S11, S15, S21) |
| X05 관리 종료와 파기 | 진행 업무 blocker 설계 존재. R04 '확정 버전 보존' 안내는 최신 ADR 및 실제 보존/파기 범위와 대조. | 공통 보존·화면 동기화; R01·R02·R03·R04: 문구·물리 방식 위임; 법적 근거 검토 (S08, S10, S13, S15) |
| X06 재인증과 세션 계약 | 수락 전 직접 인증과 수락 후 실행 중 재인증은 별도. 수락 후 기존 금지 유지. | 계약 유지/영향 HOLD; R03·R04·R05: 신규 계속 실행 제안은 안전 조건/IF 확인 후 판단 (S13, S17, S18, S19, S21) |
| X07 보존기간과 최소 명령 키 | 30일 영수증 잠정 수용; 미확정 명령·만료키의 지연·재전송 위험과 권리 파기 근거 구별. | R01 보존 원칙 검토; R01·R02·R03: 새 기간·스키마 확정하지 않음 (S09, S10, S11, S12) |
| X08 이전 담당 ACK ↔ 12/1 R1 | 11/30 IF-01/07/08 합의·mock 검증은 최신 기준 공식 ACK 아님. R05 HOLD 보존. | 검토 상태 분리; 전원: 기존 PR69 결과 연결, 대리 ACK/재작업 없음 (S01, S12, S16, S21, S23) |

## 4. 판단 후보

1. **보존·파기 정책의 목적과 적용 범위** — R01·R02·R03. D08과 잠정 보존 계약 연결; 권리·참조·재전송 위험 및 법적 근거 검토. 수치·기술은 후속.
2. **승인 철회 기능의 필요성** — R01·R03·R04. 실제 별도 승인 대기 구간 존재 확인 후에만 결정. 수락 후 취소 금지 유지.
3. **자동 복구 및 일괄 계속 적용** — R03·R02·R04·R05 → 필요 시 R01. I14/I11 상위 원칙 존재. EP06/09 적용에서 실제 공통 충돌만 상신; 안전 기본값 보존.
4. **외부 무변경 완료·재인증 확장** — R05·R03·R04·R02. H02/H06 영향 범위 HOLD; 근거 확보 후 상세에서 종결, 공통 의미 변경만 상신.

**상신 조건:** 공통 객체·상태·동작·적용 조건으로 의미를 구별할 수 없음; 서비스 범위·공통 정책·불변 조건 변경; 담당 간 해결되지 않는 공유 계약 충돌 또는 다른 영역 영향. 나머지는 기존 TASK/IF로 협의한다. 미합의와 무관한 상세 설계는 중단하지 않는다.

## 5. 검증 및 한계

- 17개 정책/5분류/24개 출처, ID 중복·출처·정책 참조 검사
- C01~08, EP01~12, H01~07, 11/30 I01~16 추적 및 EP09 확인
- 권위 구별·상세 위임 명시
- 미수행: 모든 팀원 파일/개별 조항 및 전체 조합 독립 전수 의미 검증; 12/1 팀 ACK 및 상세 계약 실행; 공식 project_docs 생성/검사, CI, 실제 제품·플랫폼 시험; 법적 보존·파기 및 운영 기간 검토.
- 주요 관련 정본과 상세 설계의 상위 의미 추출. 기술 세부 전수 추출 아님.
- 기존 검토 pin·main·팀원 파일·TASK 상태·제품 코드 변경 없음. 새로운 TASK/PR, 구현 재개, 외부 실행, 운영 활성화 없음. 공식 생성 뷰가 아닌 검토용 Markdown과 JSON을 함께 작성.

## 6. 고정 출처

- S01 [R01 공동 검토 기준선](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-REVIEW-BASELINE.md) — C01~08/H01~07, 최종 승인 전
- S02 [R01 선행 결정](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/predecision-register.json) — 12/1 D01~08 브랜치 승인 방향
- S03 [R01 범위](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W03-SERVICE-SCOPE-REVIEW.md) — SC01~05 브랜치 승인 방향
- S04 [R01 오류 정책](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W06-PLATFORM-ERROR-POLICY-REVIEW.md) — EP01~12 검토 후보
- S05 [R01 흐름](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-FLOW-DEPENDENCIES-REVIEW.md) — E07/E08/G13/J13~16/K08/K13~16
- S06 [R01 상태 전이](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/W05-STATE-TRANSITION-REVIEW.md) — AM01/04/05/07/08 의미 후보
- S07 [11/30 공통 착수 기준](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/common-design-20261130/COMMON-DESIGN-BASELINE.md) — 11/30 D/I namespace, I01~16 공동 확인 후보
- S08 [ADR-004](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) — main 팀 합의; 전체 과거 본문 보존 대체
- S09 [R01 R03 검토 판단](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/human/responses/HRESP-20261130-04_r03-design-review.md) — R03-03/05/06 조건부·잠정
- S10 [R02 데이터·DB/PREP](https://github.com/ik-e/chaja-you/blob/a63c7ada574ed90b854c18f852f178fc35b66dc0/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) — PR70 이후 PR71 후속 후보 포함
- S11 [R03 API·Store](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_%EA%B3%84%EC%95%BD.md) — 기존 계약과 신규 초안 구별
- S12 [R03 교차 검토](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R03/workspace/test/2026-11-30_R03_R02-R04_%EA%B5%90%EC%B0%A8%EA%B2%80%ED%86%A0.md) — 이전 기준 담당자 합의
- S13 [R03 오류 복구](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R03/workspace/test/2026-11-30_R03_%EC%98%A4%EB%A5%98%EB%B3%B5%EA%B5%AC_%EA%B2%80%EC%A6%9D%EC%82%AC%EB%A1%80.md) — 독립 모형 및 미실행 구별
- S14 [R03 세 저장본 후속](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R03/workspace/test/2026-11-30_R03_%EC%A0%80%EC%9E%A5%EA%B0%9C%EB%85%90_%ED%9A%8C%EC%9D%98%EB%B0%98%EC%98%81.md) — 자동저장 변경 후보
- S15 [R04 UI 협의](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R04/workspace/2026-11-30_R04_R03R02_%ED%9B%84%EC%86%8D%EC%9A%94%EC%B2%AD_%ED%9A%8C%EC%8B%A0_G1G7_API_ACK.md) — 관리 종료/G7/no_change/보류
- S16 [R04 UI–API 경계](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/artifacts/planning/lesson-registration-20261126/R04/ui-api-boundary-design-20261130.json) — 이전 기준 IF-01/07/08 ACK
- S17 [현행 구현 계약](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/product/lesson-registration/contracts/CURRENT-BASELINE.md) — H6/H7/H8 기존 계약
- S18 [세션 보안](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/product/lesson-registration/contracts/SESSION-SECURITY.md) — mock 수용 방향; 실제 운영 별도
- S19 [R05 원격 실행](https://github.com/ik-e/chaja-you/blob/cdaf044604c27256e55b25b2396e4171029322d1/product/lesson-registration/tests/modules/remote/PLAN.md) — mock runtime/뷰어/폐기·재전송 방지
- S20 [R05 크몽 실행](https://github.com/ik-e/chaja-you/blob/52fe04091c4586f1e9aaa00058849b115bf9a39d/product/lesson-registration/tests/modules/kmong/PLAN.md) — mock adapter/readback/중복 방지
- S21 [R05 검토 처리](https://github.com/ik-e/chaja-you/blob/f1497660081ceeae969c271eaf29d6e68fcfa3eb/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/R05-COMMON-DESIGN-REVIEW-DISPOSITION-20261201.md) — HOLD 유지/상세 위임
- S22 [R01 서비스 기준](https://github.com/ik-e/chaja-you/blob/e7d269ee981bfd83990bf02738e8350c036b7dd0/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/08-SERVICE-CRITERIA-DESIGN-PLAN.md) — SV-D01~12 상위 방향; SV-W07 운영 후속
- S23 [상세 배정 및 주간 의도](https://github.com/ik-e/chaja-you/blob/becc9174dfbdde3d057a73a1191df04c175aea99/docs/human/phase-intents/PHASE-20261130-01.md) — PR69 후보, 재개 별도
- S24 [R03 12/2 검토 요약](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) — 남은 결정·구현 제외 범위

[정형 원장](common-policy-ledger.json) · [공동 검토 기준선](COMMON-DESIGN-REVIEW-BASELINE.md)
