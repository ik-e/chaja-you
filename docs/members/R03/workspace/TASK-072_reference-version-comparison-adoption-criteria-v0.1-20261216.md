# R03 TASK-072 — 운영본·신규본 비교 및 채택 기준 v0.1

- 작성일: 2026-12-16
- 상태: R03 독립 설계 초안 / R01 정책 방향 반영 / R04·R05 세부 계약 확인 대기
- 선행 명세: `TASK-072_reference-availability-partial-success-criteria-v0.1-20261216.md`
- 기준 설계: `TASK-072_reference-monitoring-integrated-design-v0.7-20261216.md`
- 적용 원칙: v0.7의 협업 기준과 기존 상태전이 ID를 변경하지 않는다. 본 문서는 비교·채택 논리를 상세화하는 보조 명세이며 DB/API/운영 정책 확정본이 아니다.

## 1. 목적과 R01 정책 반영

본 명세는 현재 운영 Reference와 신규 업데이트 Reference 두 버전만을 비교하여 신규본의 사용 가능성 및 채택 여부를 판단하는 논리 기준을 정의한다.

R01이 전달한 정책 방향:
- 테이블 스키마와 Reference 스키마 버전은 통합 관리한다.
- Reference 데이터 버전은 플랫폼별로 독립 관리한다.
- 이전 Reference는 기존 platforms 테이블에서 행 단위로 보존하는 방향을 검토하되, 구체적인 저장 구조/API는 R01이 설계한다.
- 비교 대상은 현재 운영본과 신규 업데이트본이다.
- 전체 성공뿐 아니라 부분 성공도 고려한다.
- 두 버전 모두 부분 성공조차 불가능한 경우 운영자 개입이 필요하다.
- 기존 회의에서 합의한 전문 AI 임시 오류 대응 정책을 유지한다.

본 명세는 두 버전의 논리 비교와 채택 권고만 정의한다. DB 저장, revision 생성, active pointer 전환, admission gate 개방, 배포 또는 외부 플랫폼 실행 권한을 부여하지 않는다.

## 2. 비교 원칙 및 전제

### 2.1 비교 대상은 정확히 두 버전

- `O`: 현재 authoritative active 운영본.
- `N`: 검증을 위해 구성한 신규 업데이트 후보본.

비교 시 O와 N의 revision/digest, 플랫폼, Reference schema version, 평가 시점, 역할·계정 맥락, operation scope 및 업무 단위 목록을 고정한다.

세 번째 버전을 자동으로 비교 대상에 추가하거나, 다른 플랫폼의 Reference를 대신 사용하지 않는다. 다른 revision이 비교 도중 active가 되거나 generation이 바뀌면 결과를 STALE/CONFLICT로 처리하고 새 기준으로 재평가한다.

### 2.2 공정한 비교 범위

두 버전은 동일한 평가 계약으로 비교해야 한다.

- 동일 platform_id 및 허용된 role/context
- 동일한 업무 단위 목록 및 업무 목적
- 동일한 필수/선택 구분과 의존성 정의
- 동일한 결과 확인 요구사항
- 동일한 안전 정책과 승인 범위
- 각 버전에 대해 독립적으로 연결된 evidence와 관측 시점

한쪽에만 업무를 평가하거나 업무 정의를 바꾸어 점수를 유리하게 만드는 비교는 금지한다. 업무 정의 자체가 변경된 경우에는 비교 결과를 바로 채택 판단에 사용하지 않고 평가 기준 변경으로 별도 표시한다.

### 2.3 판정 입력

각 버전은 선행 명세의 업무 단위 결과를 입력으로 제공한다.

- availability: USABLE / USABLE_WITH_LIMITATIONS / UNUSABLE / UNKNOWN / NOT_ASSESSED
- schema_status, semantic_status, evidence_status, compatibility_status
- freshness_status, admission_status
- 업무별 required/optional dependency, limitations, unknown_items, evidence_refs
- 평가 scope 및 revision/digest/generation

Schema PASS만으로 업무 사용 가능성을 판단하지 않는다. 실제 외부 업무 효과는 R05의 책임이며 Reference 후보 비교와 분리한다.

## 3. 비교 전 유효성 게이트

아래 게이트 중 하나라도 실패하거나 미확정이면 신규본 채택을 진행하지 않는다.

| 게이트 | 검사 | 실패/미확정 처리 |
|---|---|---|
| C0 Identity | O가 실제 active이고 N이 해당 플랫폼의 신규 후보인지 확인 | CONFLICT/HOLD |
| C1 Freshness | O revision/digest/generation이 비교 시작 및 채택 직전에도 동일한지 확인 | STALE_BASE, 새 기준으로 재평가 |
| C2 Schema | O와 N의 Reference schema version이 허용되고 후보 JSON이 해당 schema에 적합한지 확인 | INVALID/HOLD |
| C3 Scope parity | 동일 업무 목록·역할·맥락·범위로 비교하는지 확인 | NOT_COMPARABLE |
| C4 Evidence | 각 업무 판정이 해당 버전 고유의 유효한 근거와 연결되는지 확인 | UNKNOWN/HOLD |
| C5 Semantics | locator·조건·제약·전이·효과 참조의 의미 검증 | INVALID/NEEDS_REVIEW |
| C6 Compatibility | R04 binding/PlanItem 및 R05 실행·결과 확인 소비 계약이 해당 버전과 호환되는지 확인 | PENDING/HOLD |
| C7 Safety/Admission | 승인된 도메인·역할·scope 및 admission 정책 충족 여부 | BLOCKED/HOLD |

O의 사용 가능성이 확인되지 않았더라도 O의 authoritative active 상태와 평가 결과를 기록해야 한다. O에 대한 관측 실패는 N의 성공을 의미하지 않는다.

## 4. 업무 단위별 비교 분류

각 동일 work_unit_id에 대해 O와 N의 판정을 비교한다.

| O 운영본 | N 신규본 | 비교 분류 | 기본 처리 |
|---|---|---|---|
| USABLE | USABLE | SAME_USABLE | 신규본에 기능 회귀가 없는지 근거 확인 |
| USABLE | USABLE_WITH_LIMITATIONS | REGRESSION | 기존 지원 범위 축소. 영향이 허용되지 않으면 채택 거부 |
| USABLE | UNUSABLE | REGRESSION | 신규본 채택 차단 |
| USABLE | UNKNOWN/NOT_ASSESSED | REGRESSION_OR_UNVERIFIED | 기존 기능 보장 불가. 채택 보류 |
| USABLE_WITH_LIMITATIONS | USABLE | IMPROVEMENT | 근거·호환성 확인 후 채택 후보 |
| USABLE_WITH_LIMITATIONS | USABLE_WITH_LIMITATIONS | SAME_LIMITED 또는 LIMITATION_CHANGED | 제한 범위가 동일한지 비교 |
| USABLE_WITH_LIMITATIONS | UNUSABLE | REGRESSION | 채택 차단 |
| USABLE_WITH_LIMITATIONS | UNKNOWN/NOT_ASSESSED | REGRESSION_OR_UNVERIFIED | 채택 보류 |
| UNUSABLE | USABLE | IMPROVEMENT | 근거 및 호환성 확인 후 채택 후보 |
| UNUSABLE | USABLE_WITH_LIMITATIONS | PARTIAL_IMPROVEMENT | 제한 범위 명시 후 채택 후보 |
| UNUSABLE | UNUSABLE | SAME_UNUSABLE | 해당 업무는 계속 불가 |
| UNUSABLE | UNKNOWN/NOT_ASSESSED | UNKNOWN_TRANSITION | 개선으로 간주하지 않음 |
| UNKNOWN/NOT_ASSESSED | USABLE | EVIDENCE_BACKED_IMPROVEMENT | 신규 근거 충분성 확인 후 채택 후보 |
| UNKNOWN/NOT_ASSESSED | USABLE_WITH_LIMITATIONS | LIMITED_EVIDENCE_BACKED_IMPROVEMENT | 제한 및 근거 확인 후 채택 후보 |
| UNKNOWN/NOT_ASSESSED | UNUSABLE | CONFIRMED_UNUSABLE 또는 UNRESOLVED | O의 미확인 상태를 실패로 바꾸지 않음; 신규 근거 검증 |
| UNKNOWN/NOT_ASSESSED | UNKNOWN/NOT_ASSESSED | UNRESOLVED | 사용 가능성 결론 보류 |

업무별 비교는 단순 상태 순위가 아니다. N에서 UNUSABLE이 확인되면 그 근거가 실제 부재/기능 불능인지, 관측 실패인지 구분한다. 상태 변화의 모든 근거와 limitation 변경을 기록한다.

## 5. 플랫폼 수준 비교 및 채택 판단

### 5.1 요약 상태

O와 N 각각에 대해 선행 명세의 플랫폼 요약 규칙을 독립적으로 계산한다.

- ALL_USABLE
- USABLE_WITH_LIMITATIONS
- PARTIALLY_USABLE
- UNUSABLE
- UNKNOWN
- NOT_ASSESSED

두 요약 상태만으로 자동 채택하지 않는다. 반드시 업무 단위 변화 목록, 필수 업무 회귀 여부, 공통 의존성, evidence 및 소비자 호환성을 함께 평가한다.

### 5.2 채택 판단 상태

| 결정 상태 | 의미 |
|---|---|
| ADOPT_CANDIDATE | 논리상 신규본 채택을 권고할 수 있으나 저장/활성화 권한은 별도 |
| KEEP_CURRENT | 현재 운영본을 유지하는 것이 안전하다는 논리 판단 |
| HOLD_FOR_REVIEW | 증거·호환성·범위·권한 중 미확정 항목이 있어 판단 보류 |
| OPERATOR_REQUIRED | 두 버전 모두 사용 가능한 업무가 없거나 운영 안전성 확인이 필요한 상황 |
| NOT_COMPARABLE | 비교 전제 또는 동일 평가 범위가 성립하지 않음 |
| STALE_BASE | 비교 후 기준 운영본이 바뀌어 결과가 무효화됨 |

### 5.3 채택 결정표

| O 플랫폼 상태 | N 플랫폼 상태 | 추가 조건 | 결정 |
|---|---|---|---|
| ALL_USABLE | ALL_USABLE | 동일 scope, 모든 필수 업무 회귀 없음, C0~C7 통과 | ADOPT_CANDIDATE |
| ALL_USABLE | USABLE_WITH_LIMITATIONS/PARTIALLY_USABLE | 기존에 사용 가능했던 필수 업무가 제한/실패/미확인으로 바뀜 | KEEP_CURRENT 또는 HOLD |
| ALL_USABLE | UNUSABLE/UNKNOWN/NOT_ASSESSED | 기존 운영 기능의 보장 상실 또는 N 검증 불충분 | KEEP_CURRENT 또는 HOLD |
| USABLE_WITH_LIMITATIONS | ALL_USABLE | N에서 제한 해소 근거 충분, 기존 지원 업무 회귀 없음 | ADOPT_CANDIDATE |
| USABLE_WITH_LIMITATIONS | USABLE_WITH_LIMITATIONS | 동일/개선된 제한, 필수 업무 회귀 없음 | ADOPT_CANDIDATE 후보 또는 KEEP_CURRENT |
| USABLE_WITH_LIMITATIONS | PARTIALLY_USABLE | N에서 기존 지원 업무의 회귀 여부에 따라 결정 | 회귀 있으면 KEEP_CURRENT/HOLD |
| USABLE_WITH_LIMITATIONS | UNUSABLE/UNKNOWN | O의 일부 지원 범위를 보존할 수 없음 | KEEP_CURRENT 또는 HOLD |
| PARTIALLY_USABLE | ALL_USABLE | 기존 USABLE 업무 회귀 없음, 추가 업무의 N 근거·호환성 PASS | ADOPT_CANDIDATE |
| PARTIALLY_USABLE | PARTIALLY_USABLE | 동일 업무 집합 비교, N의 독립적으로 완결된 업무 집합이 O보다 같거나 넓고 기존 업무 회귀 없음 | ADOPT_CANDIDATE 후보; limitation/evidence 검토 |
| PARTIALLY_USABLE | PARTIALLY_USABLE | O와 N의 사용 가능 업무가 서로 다르거나 교차함 | HOLD_FOR_REVIEW; 자동 병합 금지 |
| PARTIALLY_USABLE | USABLE_WITH_LIMITATIONS | 기존 지원 업무 보존 및 제한 차이 확인 | 조건 충족 시 ADOPT_CANDIDATE, 아니면 HOLD |
| PARTIALLY_USABLE | UNUSABLE/UNKNOWN/NOT_ASSESSED | N이 기존 지원 업무를 보장하지 못함 | KEEP_CURRENT 또는 HOLD |
| UNUSABLE | ALL_USABLE | N의 모든 필수 업무 근거·호환성·안전성 PASS | ADOPT_CANDIDATE |
| UNUSABLE | USABLE_WITH_LIMITATIONS/PARTIALLY_USABLE | N에서 적어도 한 독립 업무 완결, limitation 명시, C0~C7 통과 | ADOPT_CANDIDATE 후보; 제한 운영 검토 |
| UNUSABLE | UNUSABLE | 두 버전 모두 사용 가능한 업무 없음이 근거로 확인 | OPERATOR_REQUIRED |
| UNUSABLE | UNKNOWN/NOT_ASSESSED | 신규본 상태를 판단할 수 없음 | HOLD_FOR_REVIEW 및 운영자 확인 |
| UNKNOWN/NOT_ASSESSED | ALL_USABLE | N의 독립 근거 및 비교 전제 충분 | ADOPT_CANDIDATE 후보 |
| UNKNOWN/NOT_ASSESSED | PARTIALLY_USABLE/USABLE_WITH_LIMITATIONS | N에서 일부 독립 업무 완결 및 근거 충분 | 제한 명시 후 ADOPT_CANDIDATE 후보 |
| UNKNOWN/NOT_ASSESSED | UNUSABLE/UNKNOWN/NOT_ASSESSED | 사용 가능한 업무가 확인되지 않음 | HOLD_FOR_REVIEW 또는 OPERATOR_REQUIRED |

표의 ADOPT_CANDIDATE는 R03의 논리적 권고일 뿐이다. 실제 저장·전환은 R01 trusted writer 계약, 승인, 활성화 preflight 및 authoritative health 확인을 별도로 통과해야 한다.

### 5.4 기존 업무 회귀 보호

N이 새로운 업무를 지원하게 되었더라도 O에서 이미 USABLE이었던 필수 업무가 N에서 UNUSABLE/UNKNOWN/NOT_ASSESSED가 되면 자동 채택하지 않는다.

예외적으로 업무 범위가 제품 정책상 의도적으로 폐기된 경우는 이 명세에서 자동 승인하지 않는다. 업무 폐기 및 사용자 영향은 별도 제품/운영 결정과 소비자 계약 변경을 요구한다.

## 6. 부분 성공의 비교 및 상호 보완 버전 처리

### 6.1 업무 집합 비교

O와 N의 플랫폼 요약이 모두 PARTIALLY_USABLE인 경우 다음 집합을 만든다.

- `O_usable`: O에서 USABLE 또는 USABLE_WITH_LIMITATIONS인 업무
- `N_usable`: N에서 USABLE 또는 USABLE_WITH_LIMITATIONS인 업무
- `O_regressed`: O에서 사용 가능했으나 N에서 사용 불가/미확인으로 바뀐 업무
- `N_improved`: O에서 사용 불가/미확인이었으나 N에서 사용 가능해진 업무
- `O_unknown`, `N_unknown`: 각 버전의 미확인 업무

N 채택 후보는 최소한 기존 필수 업무 회귀가 없고, 신규 개선 업무의 근거·호환성·안전성 검증이 완료되어야 한다. 단순히 `|N_usable| > |O_usable|`라는 개수만으로 채택하지 않는다.

### 6.2 상호 보완적 부분 성공

예를 들어 O는 등록·조회만 가능하고 N은 수정·삭제만 가능하더라도, 두 Reference의 데이터를 합쳐 운영 가능한 것으로 판단하지 않는다.

- R01 정책의 비교 대상은 현재 운영본과 신규 업데이트본이다.
- Reference를 혼합한 제3의 운영본을 자동 생성하지 않는다.
- 업무별로 서로 다른 revision을 선택하여 한 플랫폼에서 혼합 소비하는 것도 현재 계약에서 허용된 것으로 간주하지 않는다.
- 양 버전의 업무 지원 집합이 서로 교차하면 HOLD_FOR_REVIEW.
- 별도 composition 설계·검증·R01 저장/API 계약·R04/R05 소비 계약이 승인되기 전까지 O 또는 N 중 하나만 채택 대상으로 검토한다.

### 6.3 업무 의존성

업무 단위는 독립성만으로 평가하지 않는다. 공통 로그인, 계정 역할, 공통 레슨 식별, 필수 선행 등록 등 공유 의존성이 있을 수 있다.

- 공통 의존성이 실패하면 그 의존성을 요구하는 모든 업무에 영향 반영.
- 독립 업무에 영향이 없으면 해당 업무까지 자동 차단하지 않는다.
- 업무 그래프의 순환·누락·미확인 dependency는 HOLD.
- 하나의 성공 업무를 여러 업무 성공으로 중복 집계하지 않는다.

## 7. 두 버전 모두 사용 불가한 경우

R01 정책에 따라 O와 N 모두 부분 성공조차 불가능한 경우 운영자 개입이 필요하다.

다만 다음 두 상황을 구분한다.

### 7.1 양쪽 모두 UNUSABLE이 근거로 확인됨

- 같은 평가 scope 및 업무 단위에 대해 O와 N 모두 사용 가능한 업무가 0개.
- 각 업무의 UNUSABLE 근거가 실제 필수 조건 불충족을 입증.
- 공통 인프라/인증 장애나 단순 관측 실패를 기능 불능으로 오인하지 않음.
- 결정: OPERATOR_REQUIRED.
- v0.7의 MI 및 S01 인계 조건에 연결한다.
- 긴급 알림 및 incident durable 상태는 R01 계약에 따른다.

### 7.2 양쪽 모두 UNKNOWN/NOT_ASSESSED 또는 공통 장애

- 사용 가능한 업무가 확인되지 않았으나 양쪽 기능 불능은 입증되지 않음.
- 공통 접근 장애, 인증 만료, 네트워크/브라우저 오류, 증거 부족일 수 있음.
- 결정: 자동 실행 차단 + HOLD_FOR_REVIEW/운영자 확인.
- 양쪽 FAIL로 승격하지 않으며 전문 AI의 예외 실행 허용 근거로 사용하지 않는다.
- 승인된 읽기 전용 진단 범위가 있는 경우에만 원인 확인을 검토한다.

전문 AI의 임시 오류 대응은 v0.7의 S01~S08 정책을 따른다. 전문 AI가 개입하려면 동일 영향 범위의 두 버전 실패 근거, 유효 incident, 정책/예산/권한, R05의 승인된 work/goal 계약이 필요하다. 두 버전의 단순 UNKNOWN만으로 전문 AI 외부 실행을 허용하지 않는다.

## 8. 채택 후보 생성 이후의 저장·전환 경계

본 명세에서 채택 후보가 되더라도 자동으로 저장·활성화하지 않는다.

1. 비교 시작 시 O의 active revision/digest/generation 고정.
2. N의 candidate revision/digest 및 근거 고정.
3. C0~C7 및 업무별 비교 완료.
4. 결과를 ADOPT_CANDIDATE/KEEP_CURRENT/HOLD 등으로 기록.
5. R01 trusted writer가 저장 및 활성화 계약·승인을 확인.
6. 저장은 immutable 신규 revision으로 처리하는 방향이며 구체 DB 구조는 R01 결정.
7. 활성화는 expected active revision/generation의 CAS 및 authoritative 확인을 요구.
8. 신규본 사용 확인은 해당 revision/hash/generation과 admission gate OPEN을 확인해야 한다.
9. 전환 실패/불명확 시 v0.7 M08A~M08F의 저장·복구 상태전이를 따른다.
10. 결과 불명확 시 쓰기/전환/rollback을 무조건 재발행하지 않고 동일 attempt의 authoritative 상태 조회를 우선한다.

기존 운영본의 보존 방식, platforms 행 단위 이력, projection 및 pointer 구현은 R01 설계 영역이다. R03은 특정 DB schema/column/API를 강제하지 않는다.

## 9. STALE 및 비교 무효화

다음 중 하나라도 발생하면 기존 비교 결과를 채택 근거로 사용하지 않는다.

- O의 active revision/digest/generation 변경
- N candidate digest 변경
- 업무 단위 목록·필수 의존성·역할·scope 변경
- 승인된 관측 범위 또는 정책 버전 변경
- evidence가 만료되거나 모순이 확인됨
- R04 binding 또는 R05 실행/결과 확인 계약 변경
- admission gate가 BLOCKED/CHECKING/UNKNOWN으로 바뀜

기본 처리는 STALE 및 새 기준 재평가다. 표시 변경만으로 기존 승인을 유지하는 예외는 별도 공동 합의 전까지 비활성이다. 기존 사용자 승인 유지 여부는 R03이 단독 판단하지 않는다.

## 10. 검증 시나리오

| ID | O 운영본 | N 신규본 | 추가 조건 | 기대 결정 |
|---|---|---|---|---|
| CMP-01 | ALL_USABLE | ALL_USABLE | 모든 필수 업무 동일 scope PASS | ADOPT_CANDIDATE |
| CMP-02 | ALL_USABLE | PARTIALLY_USABLE | 기존 USABLE 업무 하나가 UNKNOWN | KEEP_CURRENT/HOLD |
| CMP-03 | PARTIALLY_USABLE | ALL_USABLE | 기존 사용 가능 업무 회귀 없음 | ADOPT_CANDIDATE |
| CMP-04 | PARTIALLY_USABLE | PARTIALLY_USABLE | N의 사용 가능 업무 집합이 O의 상위집합 | ADOPT_CANDIDATE 후보 |
| CMP-05 | PARTIALLY_USABLE | PARTIALLY_USABLE | 두 집합이 서로 교차 | HOLD_FOR_REVIEW |
| CMP-06 | PARTIALLY_USABLE | PARTIALLY_USABLE | N이 O의 기존 필수 업무 하나를 잃음 | KEEP_CURRENT/HOLD |
| CMP-07 | UNUSABLE | ALL_USABLE | N evidence·compatibility·safety PASS | ADOPT_CANDIDATE |
| CMP-08 | UNUSABLE | PARTIALLY_USABLE | 독립 업무 하나 이상 사용 가능 | ADOPT_CANDIDATE 후보 |
| CMP-09 | UNUSABLE | UNUSABLE | 양쪽 모두 동일 평가 scope에서 근거 충분 | OPERATOR_REQUIRED |
| CMP-10 | UNKNOWN | UNKNOWN | 공통 인증/접근 장애 | HOLD_FOR_REVIEW; FAIL 승격 금지 |
| CMP-11 | UNKNOWN | ALL_USABLE | N만 독립적 최신 근거 충분 | ADOPT_CANDIDATE 후보 |
| CMP-12 | ALL_USABLE | ALL_USABLE | 비교 후 O generation 변경 | STALE_BASE |
| CMP-13 | ALL_USABLE | ALL_USABLE | 업무 목록이 서로 다름 | NOT_COMPARABLE |
| CMP-14 | ALL_USABLE | ALL_USABLE | N의 R04/R05 compatibility PENDING | HOLD_FOR_REVIEW |
| CMP-15 | PARTIALLY_USABLE | PARTIALLY_USABLE | N에서 새 업무 개선, 기존 업무 회귀 없음 | ADOPT_CANDIDATE 후보 |
| CMP-16 | PARTIALLY_USABLE | PARTIALLY_USABLE | O와 N의 기능을 혼합해야만 전체 업무 가능 | HOLD_FOR_REVIEW; 자동 혼합 금지 |
| CMP-17 | ALL_USABLE | ALL_USABLE | N schema PASS지만 required evidence 부족 | HOLD_FOR_REVIEW |
| CMP-18 | PARTIALLY_USABLE | UNUSABLE | O에서 일부 독립 업무 정상 사용 | KEEP_CURRENT |
| CMP-19 | NOT_ASSESSED | ALL_USABLE | 비교 대상 O의 active identity는 확인됨 | ADOPT_CANDIDATE 후보; O 결과 미평가 명시 |
| CMP-20 | ALL_USABLE | USABLE_WITH_LIMITATIONS | 제한이 선택 기능에 한정되고 기존 필수 업무 보존 | 제한 검토 후 ADOPT_CANDIDATE 후보 |

위 사례는 논리 테스트 명세이며 실제 실행 결과가 아니다. 각 테스트는 업무 집합, evidence, gate, revision/digest/generation 및 expected decision을 함께 기록해야 한다.

## 11. 미결 협의 사항

| ID | 항목 | 협의 대상 | 현재 처리 |
|---|---|---|---|
| CMP-P01 | 실제 업무 단위 및 필수/선택 구분 | R04/R05 | 선행 v0.1 논리 명세 참조, 업무 목록 확정 대기 |
| CMP-P02 | 두 버전 비교 결과를 저장/조회하는 API와 이력 구조 | R01 | 논리 결과만 정의 |
| CMP-P03 | 플랫폼별 revision/digest/generation 및 active pointer 계약 | R01 | R01 설계 대기 |
| CMP-P04 | 부분 성공 업무의 소비/제공 범위와 PlanItem 영향 | R04/R05 | 교차 기능 자동 혼합 금지 |
| CMP-P05 | Reference health와 admission 상태의 authoritative source | R01/R05 | 실제 소유·API 미확정 |
| CMP-P06 | 양 버전 사용 불가 시 incident/운영자 알림 durable 계약 | R01/R05 | v0.7 MI/S01 참조, 계약 대기 |
| CMP-P07 | 예외 실행 및 기존 승인 유지 허용 조건 | R01/R04/R05 | 기본 STALE, 별도 합의 전 비활성 |
| CMP-P08 | 채택 후보에 필요한 evidence freshness/보존 기준 | R01/R04/R05 | 수치/기간 미정; 임의 설정 금지 |

## 12. 결론 및 적용 경계

본 v0.1은 R01의 Reference 버전 관리 및 갱신 정책에 따라 O(현재 운영본)와 N(신규 후보본)의 업무별 사용 가능성을 동일한 범위에서 비교하고, 신규본 채택 권고·운영본 유지·보류·운영자 개입을 구분하는 논리 기준이다.

핵심 원칙:
- 플랫폼 요약 점수보다 업무별 완결성과 회귀 여부를 우선한다.
- 부분 성공은 독립적으로 완결된 업무 단위에 한정한다.
- 서로 보완적인 두 버전을 자동 혼합하지 않는다.
- 두 버전 모두 근거상 사용 불가일 때 운영자 개입한다.
- 양쪽 모두 UNKNOWN인 상황을 기능 불능으로 단정하지 않는다.
- 전문 AI는 v0.7의 제한된 진단·계획 제안 정책을 따르며 R05 실행 관문을 우회하지 않는다.
- 채택 후보는 DB 저장·활성화·실행 허가와 다르다.
- R01의 저장/API 계약, R04의 binding/PlanItem 계약, R05의 실행·효과 계약이 미확정이면 해당 부분은 PENDING/HOLD다.

- v0.7 변경: 없음
- 선행 v0.1 명세 변경: 없음
- DB/API 변경: 없음
- 외부 플랫폼 실행: 없음
- Reference 저장/활성화/복구: 없음
- R01/R04/R05 공동 계약 확정: 없음
