# 12월 2일 멘토링 — 서비스 설계 검토 자료

2026-12-02 · 찾아you 레슨 등록 지원 · R01 검토용. 설계 기준 RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 개발환경 DEV-BASELINE-20261202 `154b5b8d869407e541df402b25cefc9e944319bf`. 고정 기준 지정 및 정책 확정, 공식 전체 validator·직접 계약 합의·실제 제품 수용은 대기. 공식 제출/멘토 확인/구현 완료를 의미하지 않음.

## 1. 어떤 문제를 해결하는가
- 타깃: 여러 플랫폼에 음악 레슨을 등록·관리하는 개인 강사. 같은 소개·수업 조건·가격·이미지 등을 반복 입력하고, 플랫폼별 형식에 맞추고, 결과를 각각 확인해야 함.
- 기획 V1.2에서 관찰한 최초 크몽 등록 1~2시간은 기존 이용 경험이지 우리 제품의 실측 절감 성과가 아님.
- 해결 방식: 레슨 정보 한 번 관리 → 플랫폼별 변환·필수 보완 → 사용자 인증과 명시 승인 → 허용된 등록 지원 → 실제 확인 가능한 결과와 후속 안내.
- 크몽·탈잉·숨고·프람피·뮬·힙합플레이야·힙합LE의 서로 다른 데이터/업무 구조를 조사해 공통 설계 입력으로 활용. 7개 모두를 MVP 구현하거나 외부 대행이 허용되었다는 뜻이 아님.

## 2. 기획을 설계에 어떻게 연결했는가
기획의 문제/핵심 기능 → 사용자 행동을 SVO 단위로 도출 → 정상·오류 흐름 및 상태를 분리 → 업무·데이터·화면·API·처리 책임을 연결 → 독립 설계와 담당자 상세안 교차 검토 → 통합 기준 고정. 설계 추적 원장에서 핵심 기능 29개와 사용자 스토리 48개를 추적함. 조건부 확장 5개는 기본 범위와 구분. 논리적 구조를 먼저 정리하고, 구현 기술과 세부 구조는 담당자 계획에 맡김.

### 정상 흐름 (Golden Path, 예시: 신규 레슨 크몽 등록 지원)

| 순서 | 사용자 행동 | 시스템 처리 및 데이터 | 화면/계약 연결 |
|---|---|---|---|
| 1 | 사용자가 레슨 원본을 입력하고 저장한다. | 편집본과 확정 최신본을 구별한다. | A10/11/12, A14, A35 |
| 2 | 사용자가 등록할 플랫폼과 목표를 선택한다. | 플랫폼 요구사항·입력 후보·누락/충돌을 준비한다. | A16, W01/02, I1/I2 |
| 3 | 사용자가 외부 플랫폼 인증을 수행하고 대상을 확인한다. | 정확한 계정·세대·권한·대상 범위를 확인한다. | W03, A19~23, I3 |
| 4 | 사용자가 최종 입력과 대상을 확인하고 승인한다. | 승인된 범위를 불변으로 동결하여 수락한다. | W04, I4 |
| 5 | 사용자가 진행·결과를 확인한다. | 허용된 실행 결과를 독립 관측하고 근거 있는 상태만 저장한다. | W05/06, A17/18/25/32, I5 |

현 단계 실제 외부 실행 HOLD. 모의 외부 사이트로 검증하더라도 실제 등록 성과와 구분.

### 오류 흐름 (오류 → 예외 처리)

| 오류 | 처리 | 사용자에게 보여주는 것 |
|---|---|---|
| 원본 필수값 누락·가격 단위 충돌 | 기존 근거만 사용하고 추측 금지. | 정확한 보완 입력 위치와 사유 |
| 다른 창에서 먼저 저장 | 세대/버전 검사, 기존 명령 영수증과 현재 저장본 분리. | 로컬 입력과 현재값 비교, 명시 선택 |
| 인증 만료·계정 불일치 | 현재 권한을 확인하고 실행 차단, 세션 접근 및 폐기 상태 분리. | 재인증 또는 직접 수행 안내 |
| 수락 응답 유실·외부 접수 불명 | 정확 원본 명령 키 영수증 조회, 외부 효과 독립 확인. 자동 재제출 없음. | 성공·실패·불명 및 확인 경로 |
| 논리 삭제·관리 종료 | 새 관리/실행은 차단; 기존 업무·결과·근거 보호. 실제 파기는 별도. | 관리 종료와 외부 삭제/물리 파기 구별 |

## 3. 논리 아키텍처 (11개 논리 책임, 별도 서버 11개가 아님)

```mermaid
flowchart LR
  U[사용자] --> UI[Web UI / Viewer]
  UI --> API[HTTP / 자체 인증]
  API --> CO[업무 및 레슨 조정]
  CO --> KNOW[플랫폼 규칙]
  CO --> PREP[정보 준비 / AI 후보]
  PREP --> KNOW
  CO --> STORE[제한된 저장 게이트웨이]
  CO --> EXEC[실행 중개]
  EXEC --> REMOTE[격리 원격 브라우저 / Adapter]
  REMOTE --> EXT[합성 외부 사이트 / 실제는 HOLD]
  EXEC --> RESULT[결과 및 근거 판정]
  RESULT --> STORE
  STORE --> DB[(PostgreSQL 목표 / 자료 저장)]
  CO --> OPS[운영 기록 / 증빙]
```

AI는 후보 정보 추출·구조화·플랫폼 매핑을 돕고, 승인·정확한 쓰기·권한·실제 완료 판정은 검증 가능한 계약으로 제한. 내부 정보 준비에서 자기 성찰 가능성을 검토하되, 승인 뒤 외부 등록 자동 재시도/자동 수정은 사용하지 않음. 전체 서비스 업무 상태와 AI 그래프의 노드/실행 State는 다른 개념.

## 4. 데이터 모델 및 상태

| 관계 | 관리하는 독립 사실 |
|---|---|
| accounts | 자체 계정·소유·권리 |
| lessons | 동일 레슨의 편집본·최신본·반영값(외부 대상별 확인 근거) |
| materials | 자료·권리·재사용 참조 |
| external_accounts | 정확한 외부 계정 연결 |
| external_targets | 외부 등록 대상·관리 범위·연결 |
| works | 작업 요청·승인 입력·수락 범위·진행 |
| access_contexts | 인증 세대·접근 권한·폐기 상태 |
| command_records | 명령 멱등 키·불변 영수증 |
| history | 사건·관측·결과의 독립 증거 |

물리 설계 후보 9관계/97컬럼. 세 저장본은 동일 lesson_id로 관리; 과거 본문 전체 버전을 무제한 쌓지 않음. 반영값은 외부에서 확인한 필드별 값/시점/근거에 한정. 관리 종료, 외부 삭제, 물리 파기는 서로 다른 동작이다. 논리 삭제 우선, 일괄 30일 파기 미채택. 설계상 40 API / 5 port / 7 트랜잭션 유형 / 16 독립 상태축·62 전이, 8 화면·4 패널. 숫자는 설계 범위이며 구현 완료 수량이 아님.

## 5. 검증 및 다음 개발
- 서로 다른 플랫폼 계약/데이터 구조와 사용자 행동·오류를 연결. R02·R03·R05가 A15 원본 키의 URL 경로 정규화 위험에 같은 수정 방향을 제안; RB-03 query 방식으로 수정. 동일 명령의 정확 조회 및 중복 쓰기 차단은 실제 HTTP/PG 수용 시험 대상.
- RB-02 공식 validator 158/158은 이전 SHA의 담당자 보고. RB-03 R01 독립 스키마 부분 평가 191/191, 별도 합성 A15 HTTP/영수증 모형 113/113. 실제 제품/실제 PG/브라우저/외부 효과 전체 검증, RB-03 공식 validator 및 직접 IF 합의는 대기.
- 동일 main 기반 각자 로컬·CI 검증, 공통 계약·소유 경계 유지, 별도 중앙 시험 서버 강제하지 않음. 배포 기본은 강사 SSH VM 테스트 → AWS Docker/EC2·PostgreSQL 목표; 상세 배포는 구현 결과 기반.
- 12/8 크몽 최초 등록 목표는 유지하되 실제 대행 권한·독립 확인 조건을 충족해야 실제 달성으로 판정. 중간 발표에서는 안정적으로 재현되는 핵심 기능 한 가지 이상을 우선, 실시간/모의/녹화와 MVP 전체 진척을 구별.

## 6. 오늘 멘토님께 확인받고 싶은 사항
1. **사용자 관점**: 반복 입력/업무 전환/결과 확인이라는 문제를 위 정상·오류 흐름으로 풀어내는 것이 타깃 강사의 실제 업무에 맞는가? 빠진 행동이나 불필요한 단계가 있는가?
2. **제품 범위**: 7개 조사와 크몽 우선 검증, 이후 동일 원본의 추가 플랫폼 재사용이라는 순서가 타당한가? 크몽 실제 대행이 제한되는 경우 정보 준비·직접 수행 안내로 제공하는 가치의 범위는 적절한가?
3. **설계**: 편집/최신/확인된 반영값 분리와 계정·대상·업무·영수증·근거의 구별에서 추가로 필요한 사용자 행동 또는 과도한 설계가 있는가?
4. **교육 요구사항**: 상태 전이 그래프와 자기 성찰은 안전한 정보 준비(PREP)에 한정하고, 실행은 사용자 승인·정해진 계약 기반으로 통제하는 방향이 평가 취지와 부합하는가? 멀티 에이전트의 추가 역할이 핵심 가치를 실제로 높이는 범위와 검증 기준은 무엇인가?
5. **중간 발표**: 핵심 기능의 안정적 모의 시연, 실서비스 제한의 명확한 고지, 사용자 가치 측정 계획으로 현재 단계의 진행을 설명하는 구성에서 보완할 점은 무엇인가?

## 원본 근거
- [기획 V1.2](https://github.com/ik-e/chaja-you/blob/61c99e845dde2aaa299dbdbe5577b478bc75c3e0/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.md)
- [통합 설계 고정 트리](https://github.com/ik-e/chaja-you/tree/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design) · [스토리·API/UI 추적](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json) · [활성 DDL](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) · [데이터 사전](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/dictionary-v03.json) · [논리 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) · [종합 검토](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/OVERALL-INTEGRATION-REVIEW-20261202.md)
- [R02·R03·R05 검토 및 검증 상태](https://github.com/ik-e/chaja-you/blob/a1272285c29429baedf79b68e34603fff342dfe8/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/reviews-20261202/R01-R03-R05-REVIEW-INTAKE-RB02.md) · [RB-03 공지](https://github.com/ik-e/chaja-you/blob/a1272285c29429baedf79b68e34603fff342dfe8/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/TEAM-REVIEW-BASELINE-20261202-03.md)
- [개발 환경 기준](https://github.com/ik-e/chaja-you/blob/154b5b8d869407e541df402b25cefc9e944319bf/docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEV-BASELINE-20261202.md)

멘토 의견은 답변/판단과 분리해 이후 기존 피드백 기록에 보존한다. Notion 중복 복제 없음; 필요시 링크만 전달. 실제 전달/회신 기록은 별도.
