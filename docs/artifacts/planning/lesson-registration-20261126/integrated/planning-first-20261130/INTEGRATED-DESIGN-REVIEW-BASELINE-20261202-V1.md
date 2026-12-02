# 통합 상세 설계 검토·검증 기준선 v1.0 — 2026-12-02

R01 / TASK-058 및 TASK-060~063 · 상태: **검토 기준선 확정(팀 통합 판단 및 직접 합의 대기)**.
R01의 12/2 요청에 따른 검토·검증 범위/방법의 확정이다. 독립 후보 v0.11을 구조적 출발점으로 사용한다. 독립안 그대로 채택, 팀원 ACK, main 통합, 구현 재개·외부 실행·평가 활성화는 승인하지 않는다.
기존 [12/1 전원 검토 배정](https://github.com/ik-e/chaja-you/blob/97df57ab15777272eb66e1f37dbbb3257bda3d4b/docs/human/responses/HRESP-20261201-01_integrated-design-review-assignment.md)과 [PR #69](https://github.com/ik-e/chaja-you/pull/69)의 책임·기한·판정·기록 체계를 유지한다. 신규 TASK/PR, 기존 owner 산출물의 무단 변경 없음.

## 1. 판단 권위 및 검토 입력

판단 순서: (1) 승인된 목적·범위·정책/서비스 기준, (2) 실제 사실·제약과 범위가 명시된 검증 근거, (3) 독립 v0.11 구조 후보, (4) 팀 상세 대안과 필수 정보, (5) 기존 구현 재사용·전환 부담. 사실이 후보와 충돌하면 후보를 수정한다. 사실이 정책의 실현 가능성을 반증하면 R01 결정으로 회부하며 정책을 임의 변경하지 않는다. 기존 wire/DB 호환 자체는 신규 설계 필요성이 아니다. 과거 설계와 실제 구현·증거는 보존한다.

| 구분 | 고정 원본 (commit 및 경로) | 사용 |
| --- | --- | --- |
| 기획 | [기획 V1.2](https://github.com/ik-e/chaja-you/blob/aeb420aa7c4a505d5cb549d01805e8e0d321e1f2/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) | 설계 목적·기능의 입력, 실제 지원/제품 범위 확정 아님 |
| 승인 공통 기준 | [공통 기준선](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/COMMON-DESIGN-BASELINE.md) / [정형 원장](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json) / [12/1 CP](https://github.com/ik-e/chaja-you/blob/40650bcd9f656d68365439a77b2dccd3d3607c63/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-policy-ledger.json) | C01~08, D·CP·OV·EP 및 이들이 고정 참조하는 개념·행동·흐름·상태·스토리 적용. 최신 승인 조건 우선, R1 결과 보존 |
| 3종 관리 | [ADR-004](https://github.com/ik-e/chaja-you/blob/c1b5b4ef940bef551d3e42e534d60498b45ba014/docs/adr/ADR-004_%EB%A0%88%EC%8A%A8_3%EC%A2%85_%EA%B4%80%EB%A6%AC.md) | 편집본/최신본/반영본 독립 |
| 서비스 가치 | [SV V0.3.1 현행 원본](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/service-criteria-v0.3.json) | SV-C-038~044; 정량/정성, 필수 조건. 실제 평가 미실행 |
| R01 | [독립 v0.11 최종 검토본](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/R01-INDEPENDENT-FINAL-DESIGN-V11.md) / [활성 인덱스](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-active-design-index-v11.json) / [검증 결과](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-final-validation-v11.json) / [전환 경계](https://github.com/ik-e/chaja-you/blob/a478488e00cef99276b5478e05154b44ab4c2549/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/R01-INDEPENDENT-TRANSITION-BOUNDARY-V11.md) | 활성 index의 계약/DDL/사전/구조/교환/trace를 함께 사용. 이전 독립 버전은 원본 추적/이력만 |
| R02 | [상세 설계 및 후속 검토](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/review/lesson-registration/R02-DATA-DB-DETAIL-20261130.md) / [정형 원본](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/research/R02_DATA_DB_DETAIL_20261130.json) / [PR #73](https://github.com/ik-e/chaja-you/pull/73) | 저장/복원, PREP, 실제 필드 제약, 검증 및 미확인 경계 |
| R03 | [12/2 검토 요약](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_12-02_%EA%B2%80%ED%86%A0%EC%9A%94%EC%95%BD.md) / [API-DB 대응표](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_API-DB_%EB%8C%80%EC%9D%91%ED%91%9C.md) / [API·Store 계약](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_API_Store_port_%EA%B3%84%EC%95%BD.md) / [OpenAPI](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_openapi.json) / [HTTP 검증 명세](https://github.com/ik-e/chaja-you/blob/1320738c8188bf25bbeb98041234998a46eb290c/docs/members/R03/workspace/test/2026-11-30_R03_HTTP_%EC%9E%AC%EA%B2%80%EC%A6%9D_%EB%AA%85%EC%84%B8.md) | 처리/트랜잭션/상태/오류/시험, 기존 코드 재사용·전환 |
| R04 | [Workspace 목록](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/members/R04/workspace/README.md) / [스토리·화면](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/user-stories-svo-flow-20261130.json) / [UI-API](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/ui-api-boundary-design-20261130.json) / [크몽·복원](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/kmong-submit-restore-flow-20261201.json) / [흐름·시퀀스](https://github.com/ik-e/chaja-you/blob/5948ddb78632a808b8f37bcfa3e44f35c2b9d53e/docs/artifacts/planning/lesson-registration-20261126/R04/flow-sequence-design-20261201.json) | 12/1 현행 제안·화면 프로토타입·실제 관찰, 기존 부분 ACK의 정확 범위 |
| R05 | [7개 플랫폼 후속 검토 포함](https://github.com/ik-e/chaja-you/blob/a090852b961484a3f83e9643d53855483e76b1a6/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.md) / [정형 원본](https://github.com/ik-e/chaja-you/blob/a090852b961484a3f83e9643d53855483e76b1a6/docs/artifacts/planning/lesson-registration-20261126/R05/three-platform-detail-design-20261130.json) / [최신 회신](https://github.com/ik-e/chaja-you/pull/69#issuecomment-7305823986) | 실제 지원/허용/효과, 인증/실행/증거, 직접 제출, HOLD |
| 검토 회신 | [PR #69](https://github.com/ik-e/chaja-you/pull/69) | 기존 결과의 범위·근거만 재사용. 각자 최신 원본의 추가/누락을 확인해 delta와 commit/path 기록. 미응답·기존 부분 ACK를 새 후보 ACK로 간주 금지 |

고정 시점 main 5948ddb78632a808b8f37bcfa3e44f35c2b9d53e; 독립 a478488e00cef99276b5478e05154b44ab4c2549; R03 1320738c8188bf25bbeb98041234998a46eb290c; R05 a090852b961484a3f83e9643d53855483e76b1a6. R02/R04 현행 원본 main에서 확인. 다른 브랜치의 최신 결과가 발견되면 기존 pin 변경 대신 추가 pin/변경 영향 기록 후 검토한다. 독립 v0.11 자체 검증 대상 snapshot 12c6e7fbd4a6135f9a92f63ce5a338198a1f08eb과 최종 문서 pin을 구별한다. 1,286/1,286 정적·선택 모의, 0/22 실제 제품 수용 시험; 이번 기준선 작업에서 재실행하지 않음.

## 2. 공통 검증 기준 (모든 담당자, 모두 적용)

| ID | 기준 | 통과 조건과 요구 근거 |
| --- | --- | --- |
| V01 | 기획·범위 | 지원 범위의 모든 사용자 목적/기능과 정상·오류·반복·불명/후속 행동이 설계에 연결. 제외·조건부·HOLD는 이유와 경계 명시. 새 기능은 별도 결정. |
| V02 | 의미·완전성 | 주체·정확 대상·소유·권한·동작·독립 상태·생애주기·값의 범위가 구별되며 SVO/조건/전이/결과가 모순 없이 추적. 미입력·제거·0/false·미확인, 미수락/실행/결과/관측 구별. |
| V03 | 필요성·간결성 | 각 테이블/필드/API/컴포넌트/화면·상태의 서비스 기능/불변 조건/운영 필요 연결. 제거 또는 단순화 시 어떤 요구가 깨지는지 확인. 중복 저장·파생값·불필요한 절차/호환 전용 구조 배제. 수량 목표 없음. |
| V04 | 내부·데이터 정합성 | 저장본·승인값·참조·세대/버전·원자성/권한·동시성·멱등·삭제/파기·근거 보존 조건 충족. 데이터 사전의 타입/의미/필수·범위/예시/변경·부하 근거. 정상과 경합 반례 대조. |
| V05 | 계약 및 추적 | 모든 필요한 제공자→소비자 및 역방향 사용을 스토리→행동→상태/흐름→컴포넌트→API/데이터→UI/외부 효과·시험에 연결. 정확 대상/입출력/조건/책임/오류·불명/후속과 양쪽 예시가 일치. 미합의 영향만 HOLD. |
| V06 | 안전·실현 가능성 | 정확한 승인·수락·외부 실행 fence·계정/범위·권한/세션·독립 근거·재실행 차단. 실제 플랫폼 지원/허용과 설계 가능성 구별. 실제 근거 부족한 경로 미활성. |
| V07 | 적정 구체성·구현 | 구현 담당자가 중요한 의미/정책/경계/실패 처리를 다시 결정할 필요 없음. 내부 알고리즘·코드 배치·시각 표현 등 계약을 바꾸지 않는 선택 위임. 실제 환경 시험 및 이관 범위 구별. |
| V08 | 서비스 가치 | SV-C-038~044 7개 전부에 담당 설계의 기여/저해·관측 계획·정량/정성 및 필수 조건 연결. 동일 업무 목적/정확·안전 충족 기준 비교, 실패/불명/이탈/결측 포함. 안전/정확 필수 실패 상쇄 금지; 수치 목표/실제 성과 단정 금지. |
| V09 | 검증 가능성·증거 | 원본 commit/path/ID, 적용된 조건, 예상/관측 결과, 반례·실패, 판정 범위 명시. 정적/모형/mock/제품 HTTP·DB/브라우저/실외부/사용자 평가 구분. 변경 영향 재검증, 시험 통과 수를 전체 기능 증명으로 사용 금지. |
| V10 | 전환·운영 | 기존 코드/데이터/계약은 유지·재사용·전환·종료 대안과 비용/위험을 별도 기록. 데이터·효과/증거 유실·재실행 금지. 필요한 마이그레이션/회귀시험·운영 대응 및 이관 책임 명시. |

검토 범위: 기존 배정 4범위(공통 설계, 담당 상세, 설계 간 연결, 서비스 기준)를 유지하며 위 V01~10으로 판정. 독립안의 활성 48 스토리/349 행동/62 상태 전이 원본/40 논리 API/9관계/97컬럼/11 컴포넌트/8 UI 문맥/4 공통 영역은 추적·대조할 입력이며 달성 수량이 아님. 공통 원본 176 흐름 및 외부 목표 34+8은 고정 원본의 범위/보류를 유지. 누락·불필요·의미 충돌을 전수 확인하되 기존 검사 중 동일 source/조건/판정은 재사용하고 변경된 부분만 재검증.

## 3. 영역별 판단 및 계약의 직접 합의

| 담당/TASK | 독립 판단의 초점 및 필요한 팀 근거 |
| --- | --- |
| R01/058 | 공통 정책, 기획/가치/의존성, 논리 구조; 팀원 대안과 독립안 자체 반증 검토 및 전체 종료 판단 |
| R02/060 | 3종 저장본, 자료/권리/정확한 레슨·대상, 필드 의미·단위·검증/변환, 데이터 모델/경합/보존. 기존 12+2 후보의 필요와 독립 9 관계의 제약을 기능 기준으로 비교; 숫자로 결정 금지 |
| R03/061 | 상태·동작·API/Store/Port·트랜잭션·효과 fence·명령·오류 복구 및 구현 검증. 기존 mock/실제 코드와 신규 계약의 차이 구별 |
| R04/062 | 사용자 목적→행동→화면/조작/상태·오류·후속, 편집/복원/검토·직접 제출/인증, 화면 접근성과 편의성. 실제 화면/프로토타입 근거 |
| R05/063 | 7개 플랫폼 정확한 업무/필드/대상/권한·세션·실행 및 독립 완료 증거. 가능한 기존 검토 재사용, 기존 가용성 조건 유지; 외부 효과 미확인 HOLD |

공유 계약은 제공자와 **모든 영향 소비자**가 직접 검토하고 동일 commit/path/계약 ID와 검증 조건을 ACK한다. 불일치는 먼저 계약 자체의 필요성과 영향을 논의하고 상세 설계를 그 계약에 맞춘다. R01은 공통 정책/전체 구조/해결 불가 충돌만 판단. 대리 ACK 없음.

| IF | 제공→소비 | 검증 핵심 |
| --- | --- | --- |
| IF-01 | R03→R04 | 사용자 행동·대상·입력→요청/응답/오류/진행·후속, 승인 및 직접 제출 |
| IF-02 | R02→R03 | 3종 본/ID/세대·버전/소유, Store의 원자성·CAS·명령 영수증, 읽기·삭제/정리 |
| IF-03 | R02→R03 | 입력 사실·출처/단위/필드 적용 우선순위, 검증·보완, 준비 결과와 blocking 범위 |
| IF-04 | R05→R02 | 플랫폼 업무/대상/정확 필드·제약·증거와 관측/반영 범위, 지원/허용 별개 |
| IF-05 | R05→R03 | 승인된 정확 목표/효과·account/permit·실행 fence, 실행 중단/unknown 및 독립 결과 근거 |
| IF-06 | R05→R03/R04 | 직접 인증·접근 범위·제어권, viewer same-origin, H6/H8 기존 경계/전환, 폐기 확인 |
| IF-07 | R02→R04 | 필드/단위/자료, 자동저장·복원·충돌, 플랫폼별 값/제약 및 검증 안내 |
| IF-08 | R03→R02/R04/R05 | 오류/복구/부분 결과/불명/독립 목표/후속, 운영 근거 및 비활성 확장 |

의존 순서: 공통 의미·정책 → 도메인/동작/상태·컴포넌트 경계 → IF-02/03 및 IF-04 → IF-01/07 및 IF-05 → IF-06 → IF-08 전체 관통 검증. 독립 검토/독립 IF는 병렬 가능; 상위 의미 변경 시 영향 하위 재검증. IF-08 안전 불변은 초기부터 적용, 최종 관통 대조는 마지막.

## 4. 공통 반례 및 검증 방법

대표 필수 흐름은 (a) 신규/기존 편집·임시저장 응답 유실·복원·경합·정확 최신본 확정, (b) 월 4회/총 20만원/회당 60분의 크몽 재준비 및 단위/필수값 충돌/원본 보존, (c) 권한/승인·수락·개별/일괄/부분 실패, (d) 외부 제출 응답 유실·이번 제출 독립 증거 부족·UNKNOWN·중복 차단, (e) 인증/세션 종료·권한 상실·대상/계정 불일치, (f) 정확 관측만 반영·후속 조회·직접 안내, (g) 삭제/연결 해제/보존·참조 및 진행 업무 충돌, (h) 서비스 가치 관측 및 운영 이력. 지원 전체 스토리와 목표는 정적 추적하고, 대표 반례가 전수 제품 시험을 대체하지 않는다. 기존 모의와 실제 코드는 pin 및 적용 계약이 같을 때만 근거 재사용한다.

## 5. 판단·회의·작업 결과 (기존 양식에 추가)

담당자가 먼저 자기 판단을 준비한다. R01은 후보/기준을 제공하되 해답을 선결정하지 않는다.
각 변경/문제에 대해 `대상 ID + 근거(commit/path/조건) + 적용 V/IF + 현재 차이/결함 + 권장안 및 이유/대안 + 영향 및 관련 담당자 + 검증(예상·실제·종류) + 차단 범위/해제 조건 + 판정`을 기존 담당 문서에 기록한다. 차이 없음은 확인 범위와 근거를 묶어 기록한다. 현안/근거 없는 구조 및 단순 문구 차이를 새 TASK로 만들지 않는다.
설계 조치: KEEP(유지), AMEND(보완), REPLACE(교체), REMOVE(제거), DELEGATE(구현 위임), HOLD(보류). 판정은 기존 ACK / CHANGE_REQUEST / DETAIL_DELEGATED / HOLD / NOT_REVIEWED 유지. 조치와 판정은 독립. CHANGE_REQUEST는 실제 반영/영향 재검증 전 완료 아님. 기존 합의의 범위를 확장하지 않는다.
1차 회의: 기준선·책임·선행 결정·범위 확인(이견 포함). 병렬 독립 검토 → 관련 담당자 직접 계약 합의 → 2차 회의에서 공통 변경·미합의 및 차단 범위만 결정. 각자 owner 문서에 합의 반영 → 전체 연결 검증. PR #69에 역할/고정 입력/4범위 판정/결과 링크/미합의 및 차단 범위 인계. 담당자 직접 근거 없는 응답/수신/완료 대리 기록 금지.

## 6. 종료 판단 및 보류

READY: 실제 구현 대상으로 정한 범위의 V01~10 충족, 필요한 IF 직접 합의, 공통 정책 및 사용자 목적 충족, 변경 영향 검증, 한 개의 통합 정본 및 시험 계획/전환 경계 명확. CONDITIONAL: 안전한 독립 범위만 준비 완료, 영향 범위와 조건·담당자를 명시한 나머지 HOLD. HOLD: 목적·필수 기능/권한/데이터·의미/연결 계약 결함 또는 근거 부족으로 해당 범위 차단. NOT_REVIEWED를 ACK로 취급 금지. 설계 종료 차단·구현 위임·외부 사실/조건부 기능 보류를 분리하고 기존 미합의 범위에만 적용.
H01~07 및 HOLD01(조건부 로컬 복구), 외부 34+8 목표 실제 활성화, 자동 재시도/알림/모니터링, P2 및 SV 실제 평가의 기존 HOLD 보존. 특히 H07의 8 IF 모두 직접 최신 합의 필요; 외부 실제 경로와 구현 승인·제품 검증(22 gate)은 별도. 실제 PostgreSQL/HTTP/browser/provider, 권한·부하·이관·사용자 실측 미검증을 숨기지 않는다. H04 삭제/보존 등은 영향 범위 내 의미 결정과 상세 조건 구별. 독립안의 9개 관계/40 API를 확정 수량으로 간주하지 않는다.
최종 통합 시 최신 팀 증거·검토를 바탕으로 하나의 활성 인덱스/계약 정본 및 영향 범위별 시험·인계 확정. 기존 분기 브랜치 통째 병합 금지. 이 문서 작성 자체는 제품·TASK 상태 변경이나 승인 아님.
