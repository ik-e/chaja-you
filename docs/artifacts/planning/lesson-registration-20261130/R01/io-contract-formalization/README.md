# 입출력·데이터 변환 계약 보완 — 통합 검토 진입점

2026-12-03 · R01 · TASK-058. **V0.5 합성 보완 후보 / 표준 스키마 및 선택 검증 통과 / 통합 전 정산 / 공유 계약 채택 아님**.
기준 [RB-03 상세 설계](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md). [정형 통합 원장](io-supplement-index-v03.json)은 선택 참조·담당자 검토·원본 pin·검증 범위의 단일 진입점이다. 기존 CURRENT, 채택 공통 정책, RB-03 및 승인된 독립 구현 범위를 우선한다.

## 통합 전 정산 (V0.3 원장)

[정형 원장](io-supplement-index-v03.json)은 관측 main `d386c58`와 후보 `ff9c763`의 비교, 고정 원본 16/16 일치, 변경 경로 중복 0건, 후보 ID 54개와 7개 영향 영역, 검증 기록 13개를 연결한다. [이전 V0.2 원장](io-supplement-index-v02.json)은 역사 근거. 실제 제품 검증/직접 IF ACK/공통 채택/병합은 미완료이며 현재 크몽 독립 mock 지시와 팀원 책임은 불변이다. 이후 main/WORK-CONTEXT에 반영하는 것은 별도 통합 단계이며 기본 필수 입력이나 실행 승인으로 승격하지 않는다.

## 최신 표준 스키마 검증 (V0.1)

[검증 보고](STANDARD-SCHEMA-REVIEW-V01.md) · [정형 기록](standard-schema-validation-v01.json). 표준 2020-12 metaschema 2/2, named defs 374/374 컴파일, 선택 shape 144/144, V05 관계 35/35. 전체 의미·실제 구현·권한 증명과 구별. 이전 문서의 표준 스키마 미실행은 당시 기록이며 현재 해당 범위는 실행됐다.

## 최신 전체 합성 재검토 (V0.5)

[합성 후보](FINAL-COMPOSITION-V05.md) · [교차 관계](final-composition-v05.json) · [검증](final-composition-validation-v05.json). V04 역사 검증 재실행 및 신규 cross-layer 반례/정상 검사 통과. READ dispatch/근거, UNKNOWN occurrence, 현재 APPLIED, claim resolution, 종료/dispatch closure의 정확 제약. 기존 V03 shape/relations, V04, PX/MB와 함께 읽으며 RB-03 우선. 실제 resolver/DB/runtime/IF/최소성 미완료; 채택 전.

## 최신 미연결 계약 및 구조 필요성 검토 (V0.1)

[검토 보고서](STRUCTURE-HANDOFF-REVIEW-V01.md) · [미연결 handoff](missing-handoffs-v01.json) · [구조/97 필드 원장](structure-necessity-review-v01.json) · [검증](structure-handoff-validation-v01.json). 8개 의미 경계 보완 후보, 기존 구조 전수 inventory, 11개 명시 reader 공백 및 account restriction writer 누락 확인. 논리 역할 유지, 물리 최소성/실제 권한·동시성·IF 합의 미완료. RB-03 우선; 신규 API/DB 구조/활성 정책 없음.

## 최신 행동·처리 분기 의미 검토 (V0.2)

[전수 행동 의미 검토](ACTION-BRANCH-REVIEW-V02.md) · [349행 정형 원장](action-branch-review-v02.json) · [검증](action-branch-validation-v02.json). 원본·guard·논리 입출력·상태·기존 계약 참조를 전수 대조하고 행동별 처리/분기 참조 역할을 구분했다. 12개 검토 영역과 미결 경계를 기록; 실제 권한/필드·잠금·후행 상태의 완전 증명과 채택 미완료. 이전 V0.1 행동 추적 및 V0.2 물리 분기 원장 보존.

## 최신 물리 접근 집중 검토 (V0.3)

[미결 분기 의미 검토](PHYSICAL-BRANCH-ACCESS-V03.md) · [정형 overlay](physical-branch-access-v03.json) · [검증](physical-branch-validation-v03.json). A11 새 편집/옛 충돌, A06 허용 설정, W02 no-change, 예약/consume/N12, READ 축 분리 및 dispatch/claim 후행 상태를 대조. 선택 원본 검사와 합성 사례만 통과; PG/실제 gateway/전체 행동 추적·최소성/직접 IF 미완료. V0.2 기본 원장 보존, RB-03 우선.

## 물리 접근 분기 검토 (V0.2)

[분기 접근 검토](PHYSICAL-BRANCH-ACCESS-V02.md) · [분기/필드 원장](physical-branch-access-v02.json) · [검증](physical-branch-validation-v02.json). 명령 재생/불명/변경 없음과 실제 변경 분리. 제한 경로/변경범위 검증 통과; 실제 SQL/권한/최소성/전체 행동 대응 및 IF 미완료. 이전 V0.1은 상한 근거로 유지.

## 물리 접근 검토 (1차)

[물리 접근 검토](PHYSICAL-ACCESS-REVIEW-V01.md) · [필드 및 처리 경계 원장](physical-access-review-v01.json). 검토용 상한 후보, 실제 SQL/최소성 미확정.

## 최신 행동 의미 추적 (1차)

[행동 입출력·상태 추적](ACTION-IO-TRACE-V01.md) · [349개 행동 정형 원장](action-io-trace-v01.json) · [검증 결과](action-io-trace-validation-v01.json). 기획/행동의 정확 guard, 논리 operand, 상태, route/contract를 연결. 37개 비직접 참조 분류, 기존 HOLD 유지. 물리 read/write/lock 및 전체 의미 검증, IF 합의는 미완료.

## V0.4 합성 기반 (V0.5와 함께 사용)

[합성 보완 설명](COMPOSITION-REPAIR-V04.md) · [합성 계약](composition-contract-v04.json) · [검증](composition-validation-v04.json). 기존 V0.3 shape 및 13개 관계 원장과 함께 읽는다. 8개 감사 영역 보완 및 선택 검증 통과. 실제 resolver/동시성/행동·필드 전수/IF 합의 미완료. RB-03 우선.

## 이전 독립 합성 감사 (V0.3)

[독립 감사 보고](COMPOSITION-AUDIT-V03.md) · [정형 감사](composition-audit-v03.json) · [재현 입력](composition-audit-fixtures-v03.json). **CHANGE_REQUIRED_BEFORE_ADOPTION**. 기존 V0.3 제한 검사는 재실행 통과했으나 신규 22개 반례에서 관계/후행 상태/검증 범위가 부족함을 확인. 기존 후보를 그대로 채택하지 않는다. RB-03 및 승인된 구현 범위는 불변. 아래 V0.3 산출물은 검토 대상이다.

## V0.3 관계 및 shape 기반

[관계 보완 설명](RELATION-REPAIR-V03.md) · [13개 관계 원장](relation-contract-v03.json) · [V0.3 shape](internal-io-v03.schema.json) · [검증](relation-validation-v03.json). V0.2 감사 10건에 대한 후보 보완을 작성하고 제한 검사를 실행했다. 아래 V0.2 자료는 이전 근거이며 V0.4는 V0.3 관계/shape 위에 합성 제약을 적용한다. 기존 RB-03, 공통 정책, 승인된 범위 우선. 실제 resolver/동시성/전수 의미/IF 합의 및 최종 채택 미완료.

## 목적

사용자 요구와 시스템의 관측 가능한 변화를 입력, 변환, 출력, 이전/이후 상태 및 부수 효과로 설명한다. 전체 시스템(L0), 컴포넌트/공유 경계(L1), 담당자 선택 내부 처리(L2)에 같은 관점을 적용한다. 타입의 일치뿐 아니라 의미·전제조건·권한·시간·근거·실패/불명의 보장이 이어져야 한다. 새 클래스, API, 테이블, 서비스나 복제본을 강제하지 않는다.

## 필요한 자료만 선택

| 검토 질문 | 자료 |
| --- | --- |
| 전체 시스템·컴포넌트 경계는 무엇인가? | [L0/L1 정형 원장](io-model-v01.json) |
| 데이터가 어디에서 생성·변환·소비·소멸하는가? | [데이터 lineage](DATA-LINEAGE.md) · [정형 원장](data-lineage-v01.json) |
| 내부 계약의 의미·전제·보장·효과는 무엇인가? | [기존 13개 경계 의미 원장](internal-contract-v01.json) + [V0.3 관계](relation-contract-v03.json) |
| 최신 후보의 입출력 타입은 무엇인가? | [V0.3 JSON Schema](internal-io-v03.schema.json) (V0.4/V0.5 재사용) |
| 연결 보장·누락·구조 필요성은? | [V0.4 합성 계약](composition-contract-v04.json) · [V0.5 교차 관계](final-composition-v05.json) · [구조 검토](STRUCTURE-HANDOFF-REVIEW-V01.md) |
| 어떤 검증을 실행했고 무엇이 남았나? | [검증 기록 및 담당자별 선택 검토](io-supplement-index-v03.json) |

V0.1 스키마, [V0.1 내부 설명](INTERNAL-IO.md), 각 단계 시험/검증 기록은 당시 결과·비교 근거로 보존한다. 이전 **V0.2 후보**는 V0.2 shape + 기존 의미 원장 + 합성 변경 원장으로 읽는다. 과거 문서의 "다음 작업"은 당시 상태다. 최신 후보를 기존 공유 타입으로 자동 교체하지 않는다.

## 전체 연결

```mermaid
flowchart LR
 U[사용자 입력·선택] --> L[편집·확정 데이터]
 L --> P[필요 LATEST / I1·I2 준비]
 P --> V[검토·명시 승인]
 V --> A[수락 고정 입력]
 A --> F[현재 권한·새 consume]
 F --> E[실제 시도·외부 효과]
 E --> Q[필요 독립 확인 READ]
 E --> K[독립 근거 적격]
 Q --> K
 K --> J[I5 판정 후보]
 J --> S[권한 있는 조건부 확정]
 S --> R[업무 결과·반영본·근거]
```

정보 비의존 업무는 가짜 LATEST를 만들지 않는다. 위 흐름은 정보 의존 mutation의 대표 경로이며 READ, 탐색, 인증, 저장·오류·불명 경로는 별개다. 후보 판단은 직접 durable write를 하지 않는다.

## V0.2 검토 핵심

- 변경 후 독립 확인 READ 추가, 독립 탐색에 불필요한 업무 목표/중복 query 제거.
- 관련 의미가 같다는 신뢰 근거가 확인될 때 원래 준비 basis 유지; 준비/검토/승인에 필요한 실제 context 조합.
- 외부 후보 occurrence와 독립 적격·권위 있는 기록 연결; 새로운 consume과 이미 소비된 과거 결과 구별. 응답/수락/인증은 실제 효과/권한/완료 증거가 아님.
- 새 API/테이블 없음. 기존 9관계/97필드의 최소성은 실제 소비·변경·잠금 검증 전 확정하지 않음.

## 담당자 선택 검토 및 범위

| 담당 | 필요한 검토 | 관련 원장 항목 |
| --- | --- | --- |
| R02 | 의미·변환·규칙·자료 권리, 정확 데이터 read/write 및 lineage | R-IO-02/03/04/05 |
| R03 | 준비 조합·업무·상태·영수증·TX/claim/evidence·실행 및 조회 경계 | R-IO-01~05 |
| R04 | 정확 검토안/승인/불명·현재/과거 영수증·UI 및 viewer 연결 | R-IO-03/05 |
| R05 | 플랫폼 읽기/쓰기/독립 확인, exact permission·one-shot·실제 근거/cleanup | R-IO-01~05 |

기존 TASK와 IF에 연결된 검토 항목이며 신규 배정이나 착수 요구가 아니다. 해당 범위의 후보 변경은 IF 제공자 및 모든 영향 소비자 직접 합의가 필요하다. 다른 owner의 진행 범위/상태를 변경하지 않으며 미응답은 ACK가 아니다.

## 검증 범위와 완료 의미

이전 단계 기록: L0/색인 20/20 구조·5/5 결함 주입, lineage 20/20·6/6, V0.1 내부 14/14·35/35 사례, 합성 13/13·14/14 비교 반례·35/35 shape 회귀·30/30 합성 참조 시나리오. 서로 다른 범위이며 제품 수용의 총점이 아니다. 최신 표준 스키마 및 선택 합성 재실행은 위 보고와 V0.3 원장을 따른다. 실제 PG/HTTP/UI/runtime/provider/AI, 추가 형식·의미 경로, 실제 권한·근거·동시성, field-level lock 및 직접 IF ACK는 별도.

이번 단계는 위 산출물과 책임·의존·후속 검토를 연결한다. 이전 7단계 보완 검토는 정리됐지만 TASK-058 전체 완료나 최종 상세 설계 승인, 실행·P2 활성화, 물리 폐기 정책 및 제품 수용을 의미하지 않는다. 현행 승인 범위 내 구현은 기존 기준을 따른다.

## 이전 독립 의미 검토 (2026-12-03, 역사 기록)

[V0.2 의미 재검토](SEMANTIC-AUDIT.md) · [정형 감사 기록](semantic-audit-v02.json). 보완 후보에 CHANGE_REQUIRED 판정. 이전 정리 완료는 문서 정리 범위이며 최신 후보의 채택 승인 아님. 기존 RB-03/실행 범위 불변.
