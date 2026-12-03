# W05 의미 경계 보완 및 상태 전이 검토 — 2026-12-01

상태: 논리 보완 및 상태 축별 추상 검증 완료, 전체 서비스 흐름 검증 미완료.

## 의미 경계 보완
- **AM01 (GAP-01)**: 순수 조회 업무는 W05-Q01로 고정 요청 후보 구성. 명시 조회 목표 수락에만 C-009/G-021 적용. 사전 탐색·준비·결과 확인은 해당 조회 목적/업무 귀속만으로 실행하며 신규 수락 목표를 강제하지 않음. 조회 목적 자체와 수락 여부는 독립. 중복 동일 명령 결과 재사용은 유지하되 불명 쓰기 효과는 안전한 새 읽기 요청을 막지 않음. F02 이후 기준 적용.
- **AM02 (GAP-02)**: 대표 지정/운영 활성/기존 대상 공개 개시 요청을 W05-Q02/03/04로 구별. 일반 SAVE, 신규 게시 PUBLISH와 같은 실제 호출에 구현될 수 있어도 논리 효과/완료 증거는 독립. 직접 수행 경로는 대체 관계, 중복 실행 금지. 실제 지원·허용·권한·완료 근거 미확인으로 활성화하지 않음.
- **AM03 (GAP-03)**: G-021 수락 논리 경계에서 목표별 정확 O48 실행 단위가 성립하며 신뢰 가능한 아직 미시도 경계를 근거로 ST02 NOT_ATTEMPTED 초기화. O39 ST03 UNDETERMINED 및 O25 ACCEPTED와 정합. 물리 행/시점은 후속. 미수락 새 O48 금지. H-002 실제 경계 도달 기록, N12 판정으로 구별. 재수락·초기화로 기존 시도를 덮어쓰지 않음.
- **AM04 (GAP-04)**: W05-Q05/Q06으로 정확 명령 거부와 처리 불명, 결과 제공 문맥을 분리. 거부 시 수락/삭제/해제 효과 없음. 응답 유실 시 실제 상태를 단정하지 않고 기존 명령 결과 확인; 수락 후 정리 실패/불명은 DELETING을 DELETED로 강제하지 않음. 이미 끝난 명령에 재실행 금지. 기존 A-007 인증 거부 및 B-025 저장 충돌 계약 유지.
- **AM05 (state_review)**: 정확 새 조회 식별 성립 시 O37 ST04 UNDETERMINED, 해당 요청 사실의 초기 평가 문맥 ST05 UNKNOWN/ST06 NOT_CHECKED. 최초 미관측은 파생 표현 가능하며 물리 행 강제 없음. 각 새로운 관측은 별도 observation_ref; 비적용/적용 불명에 현재 확인값 생성 금지. 이전 관측 기록은 불변; 오류는 ABSENT 아님.
- **AM06 (state_review)**: 실제로 확보된 새 세션의 최초 사용 가능 판정과 기존 세션 무효화를 구별. 동일 UNUSABLE 세션을 USABLE로 재활성화하지 않음; 새 인증은 새 세션 식별. PENDING은 폐기 필요 확정된 사용 불가 세션에만, DISPOSED에서 PENDING으로 복귀 금지.
- **AM07 (state_review)**: 실행 단위별 ATTEMPTED/NOT_ATTEMPTED/UNKNOWN을 목표 결과와 구별. FAILED에는 시도 및 미달성의 충분한 근거, NOT_REACHED에는 정확 목표 미도달 근거 필요. 복합 목표의 일부 효과만 시도·확인된 경우 전체 목표 NOT_REACHED/CONFIRMED 금지; 충분한 미달성 입증이면 FAILED, 아니면 UNKNOWN. 무변경 완료 정책 별도 확정 전 자동 CONFIRMED 금지. 후속 증거는 ENDED 유지.
- **AM08 (state_review)**: 레슨 삭제의 하위 관계/반영 범위 정리는 해당 관계·대상별 I-023 계약 재사용. 대상별 반영 범위가 남아 있으면 APPLIED PRESENT 유지; 상위 레슨 전체 삭제에서만 보호 조건 충족 후 모든 범위 종료와 해당 저장본 부재를 정합. 계정 삭제의 소유 레슨 정리는 상위 명시 삭제 범위에서 하위 조건을 검증하고 사용자의 개별 삭제 요청을 새로 강제하지 않음.

6개 특수화: W05-Q01 명시 조회 업무의 고정 요청 근거; W05-Q02 외부 프로필의 정확 대표 서비스 지정; W05-Q03 외부 대상의 정확 운영/제공 범위 활성화; W05-Q04 기존 외부 대상의 정확 공개 범위 개시; W05-Q05 자체 객체 변경 명령의 거부 또는 처리 불명; W05-Q06 정확 저장·삭제·해제 명령 결과. 신규 기능 승인 아님. 대표 지정·활성화·기존 대상 공개 요청의 실제 플랫폼 지원 및 완료 증거는 미확인이다.

## 상태 전이 연결
NEW는 새 상태값이 아닌 정확 객체/범위의 최초 성립 또는 평가 문맥을 표현한다. 동일값 유지에 별도 쓰기를 요구하지 않는다. 아래 조건은 원래 동작 조건 및 의미 보완 원장과 함께 적용한다.

| 축 | 귀속 | 동작 | 이전 | 이후 | 의미 조건 |
|---|---|---|---|---|---|
| ST01 | O25 | C-009 | NEW | PREPARING | 정확 신규 준비 업무 |
| ST01 | O25 | C-014 | PREPARING | ENDED | 미수락 종료; O39/O48 생성 없음 |
| ST01 | O25 | G-021 | PREPARING | ACCEPTED | 정확 수락과 O39/O48 초기화 정합 |
| ST01 | O25 | H-001 | ACCEPTED | EXECUTING | 시작 조건 충족 |
| ST01 | O25 | H-029 | EXECUTING | VERIFYING | 추가 효과 시도 종료 |
| ST01 | O25 | J-004 | ACCEPTED, EXECUTING, VERIFYING | ENDED | 수락 목표 종료 판정과 정합 |
| ST02 | O48 | G-021 | NEW | NOT_ATTEMPTED | 신규 수락 실행 단위 및 미도달 근거 |
| ST02 | O48 | N12 | NOT_ATTEMPTED, UNKNOWN | ATTEMPTED | 실제 시도 경계 입증 |
| ST02 | O48 | N12 | NOT_ATTEMPTED | UNKNOWN | 시도 경계 불명 |
| ST02 | O48 | N12 | UNKNOWN | NOT_ATTEMPTED | 미도달의 충분한 근거 |
| ST03 | O39 | G-021 | NEW | UNDETERMINED | 신규 수락 목표만 |
| ST03 | O39 | J-004 | UNDETERMINED | CONFIRMED, FAILED, UNKNOWN, NOT_REACHED | 수락 목표 종료 및 근거별 판정 |
| ST03 | O39 | J-017 | UNKNOWN | CONFIRMED, FAILED, NOT_REACHED | 원래 업무 ENDED 및 새로운 충분한 근거 |
| ST04 | O37 | I-002 | NEW | UNDETERMINED | 정확 신규 조회 식별 |
| ST04 | O37 | I-005 | UNDETERMINED | RETURNED, BLOCKED, ERROR, UNKNOWN, NOT_REACHED | 정확 조회 종료 증거 |
| ST05 | O38 | I-002 | NEW | UNKNOWN | 새 요청 사실 평가 문맥; 파생 가능 |
| ST05 | O38 | I-006 | UNKNOWN | APPLICABLE, NOT_APPLICABLE | 정확 규칙/관측 근거; 이전 기록 불변 |
| ST06 | O38 | I-002 | NEW | NOT_CHECKED | 새 요청 사실 초기 표현; 이전 기록 불변 |
| ST06 | O38 | I-007 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | 정확 적용 및 관측 근거; 적용 불명/비적용에서 값 확정 금지 |
| ST06 | O38 | I-008 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | I-007 존재 관측 변형 |
| ST06 | O38 | I-010 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | I-007 제출 관측 변형 |
| ST06 | O38 | I-011 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | I-007 심사 관측 변형 |
| ST06 | O38 | I-012 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | I-007 공개 관측 변형 |
| ST06 | O38 | I-013 | NOT_CHECKED | PRESENT, ABSENT, UNKNOWN | I-007 운영 관측 변형 |
| ST07 | O21 | XQ06-04 | NEW | NOT_SUBMITTED | 실제 신규 미제출 외부 초안 성립 |
| ST07 | O21 | H-018 | NEW, NOT_SUBMITTED | SUBMITTED | 실제 정확 제출 성립; NEW는 외부 직접 제출 건 성립 |
| ST07 | O21 | XQ06-01 | SUBMITTED | WITHDRAWN | 실제 정확 제출 철회 |
| ST08 | O21 | H-018 | NEW | PENDING | 실제 새 심사 범위의 대기 성립 |
| ST08 | O21 | H-019 | PENDING | APPROVED | 외부 실제 승인 |
| ST08 | O21 | H-020 | PENDING | REJECTED | 외부 실제 반려 |
| ST09 | O15 | H-021 | NEW, NOT_VISIBLE | VISIBLE | 실제 공개 범위 성립 |
| ST09 | O15 | H-022 | NEW, NOT_VISIBLE | VISIBLE | 실제 공개 효과 |
| ST09 | O15 | H-022 | NEW, VISIBLE | NOT_VISIBLE | 실제 비공개 범위 성립/변경 |
| ST10 | O15 | H-022 | NEW, INACTIVE | ACTIVE | 실제 운영 활성 |
| ST10 | O15 | H-022 | NEW, ACTIVE | INACTIVE | 실제 운영 비활성 |
| ST11 | O01 | A-003 | NEW | ACTIVE | 정확 신규 계정 생성 |
| ST11 | O01 | K-023 | ACTIVE | DELETING | 정확 삭제 수락 |
| ST11 | O01 | N16 | DELETING | DELETED | 필수 논리 정리 확인 |
| ST12 | O07 | B-020 | NEW | ACTIVE | 최초 저장과 정합 |
| ST12 | O07 | K-005 | ACTIVE | DELETING | 정확 삭제 수락 |
| ST12 | O07 | K-006 | DELETING | DELETED | 필수 논리 정리 확인 |
| ST13 | O08 | B-021 | ABSENT, PRESENT | PRESENT | DRAFT만; 자동 B-103 재사용 |
| ST13 | O08 | B-023 | ABSENT, PRESENT | PRESENT | LATEST만; 명시 확정 |
| ST13 | O08 | B-032 | PRESENT | ABSENT | DRAFT만 |
| ST13 | O08 | I-021 | ABSENT, PRESENT | PRESENT | APPLIED 실제 확인된 범위; 기존 PRESENT 유지 |
| ST13 | O08 | I-023 | PRESENT | ABSENT | 마지막 활성 APPLIED 범위 종료 |
| ST13 | O08 | K-101 | PRESENT | ABSENT | 삭제 수락된 레슨의 정확 저장본별 필수 조건 |
| ST14 | O16 | E-016 | UNLINKED | LINKED | 정확 계정 연결 검증 및 명시 선택 |
| ST14 | O17 | F-016 | UNLINKED | LINKED | 정확 레슨 관리 관계 검증 및 명시 선택 |
| ST14 | O17 | I-020 | UNLINKED | LINKED | 신규 확인 대상 및 연결 승인 |
| ST14 | O17 | K-007 | LINKED | UNLINKED | 삭제 범위 내 관리 관계 종료 |
| ST14 | O16 | K-012 | LINKED | UNLINKED | 정확 계정 연결 해제 |
| ST14 | O17 | K-015 | LINKED | UNLINKED | 정확 레슨 관리 연결 해제 |
| ST15 | O04 | A-006 | NEW | USABLE | 실제 신규 OWN 세션 |
| ST15 | O04 | E-101 | NEW | USABLE, UNUSABLE | 실제 신규 EXTERNAL_WORK 세션의 최초 판정 |
| ST15 | O04 | E-101 | USABLE | UNUSABLE | 기존 세션 권한/범위/만료 불충족 또는 불명 |
| ST15 | O04 | A-018 | USABLE | UNUSABLE | 자체 로그아웃/만료/철회 |
| ST15 | O04 | K-027 | USABLE | UNUSABLE | 계정 삭제 수락으로 정확 OWN 접근 종료 |
| ST15 | O04 | K-030 | USABLE | UNUSABLE | 정확 외부 세션 접근 종료 |
| ST16 | O04 | K-031 | NEW | PENDING | 폐기 필요 확정 및 사용 불가 세션 |
| ST16 | O04 | N18 | NEW | PENDING | 자체 세션 정리 정책 별도 확정 필요 |
| ST16 | O04 | K-034 | PENDING | DISPOSED | 실제 폐기 충분한 증거 및 UNUSABLE |

## 검증
- 의미 보완 참조 검사: 5/5
- 상태 전이 참조·경계 검사: 11/11
- 축·귀속별 추상 그래프 상태값 도달: 17/17
- 허용·금지 전이 사례: 38/38

- PASS ST01/O25 G-021: PREPARING → ACCEPTED (허용)
- PASS ST01/O25 G-021: ENDED → ACCEPTED (금지)
- PASS ST01/O25 H-001: PREPARING → EXECUTING (금지)
- PASS ST01/O25 H-001: ACCEPTED → EXECUTING (허용)
- PASS ST01/O25 H-001: VERIFYING → EXECUTING (금지)
- PASS ST01/O25 J-004: ACCEPTED → ENDED (허용)
- PASS ST01/O25 C-014: ACCEPTED → ENDED (금지)
- PASS ST02/O48 G-021: NEW → NOT_ATTEMPTED (허용)
- PASS ST02/O48 G-021: ATTEMPTED → NOT_ATTEMPTED (금지)
- PASS ST02/O48 N12: UNKNOWN → ATTEMPTED (허용)
- PASS ST02/O48 N12: ATTEMPTED → NOT_ATTEMPTED (금지)
- PASS ST03/O39 J-004: UNDETERMINED → UNKNOWN (허용)
- PASS ST03/O39 J-017: UNKNOWN → CONFIRMED (허용)
- PASS ST03/O39 J-017: CONFIRMED → FAILED (금지)
- PASS ST03/O39 J-004: UNKNOWN → CONFIRMED (금지)
- PASS ST04/O37 I-002: RETURNED → UNDETERMINED (금지)
- PASS ST04/O37 I-005: UNDETERMINED → ERROR (허용)
- PASS ST04/O37 I-005: ERROR → RETURNED (금지)
- PASS ST05/O38 I-006: APPLICABLE → NOT_APPLICABLE (금지)
- PASS ST06/O38 I-007: PRESENT → ABSENT (금지)
- PASS ST07/O21 XQ06-01: SUBMITTED → WITHDRAWN (허용)
- PASS ST07/O21 XQ06-04: WITHDRAWN → NOT_SUBMITTED (금지)
- PASS ST08/O21 H-019: PENDING → APPROVED (허용)
- PASS ST08/O21 H-019: REJECTED → APPROVED (금지)
- PASS ST09/O15 I-012: NOT_VISIBLE → VISIBLE (금지)
- PASS ST10/O15 H-019: INACTIVE → ACTIVE (금지)
- PASS ST11/O01 K-023: ACTIVE → DELETING (허용)
- PASS ST11/O01 N16: ACTIVE → DELETED (금지)
- PASS ST12/O07 K-006: DELETING → DELETED (허용)
- PASS ST12/O07 B-020: DELETED → ACTIVE (금지)
- PASS ST13/O08 B-021: ABSENT → PRESENT (허용)
- PASS ST13/O08 I-023: PRESENT → ABSENT (허용)
- PASS ST14/O16 K-012: LINKED → UNLINKED (허용)
- PASS ST14/O17 K-012: LINKED → UNLINKED (금지)
- PASS ST15/O04 E-101: UNUSABLE → USABLE (금지)
- PASS ST15/O04 E-101: NEW → USABLE (허용)
- PASS ST16/O04 K-034: PENDING → DISPOSED (허용)
- PASS ST16/O04 K-031: DISPOSED → PENDING (금지)

검증은 실제 조건의 증거 충족을 가정한 개별 축의 논리 그래프 및 참조 검사다. 다중 객체 조합의 전체 서비스 흐름, 실제 플랫폼 지원 및 제품 실행은 검증하지 않았다. W05 특수화는 replay의 variant_flow_bindings로 연결하고 기존 176개 흐름 원장과 함께 읽는다. 기존 흐름 원장 자체를 재생성하지 않았다. main 및 팀원 계약 미변경.

## 정본 참조
- [의미 보완](w05-semantic-amendments.json)
- [상태 전이 원장](w05-state-transition-ledger.json)
- [추상 검증 결과 및 특수화 연결](w05-state-reference-replay.json)

다음: 전체 사용자 목적별 시나리오에서 여러 객체의 조건과 상태 변화, 정상/오류/반복 경로, 미수락과 수락 종료, 누락/중복 및 기획 필요성을 검증하고 사용자 스토리 및 시스템 동작 명세를 구성한다. 정책 미확정 및 외부 지원 미확인은 실행 허가하지 않는다.
