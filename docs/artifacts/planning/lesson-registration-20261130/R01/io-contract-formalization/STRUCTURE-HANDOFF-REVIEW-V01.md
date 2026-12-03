# 미연결 계약 보완 및 구조 필요성 검토 V0.1

2026-12-03 · R01 · TASK-058. **선택 의미 경계 보완 후보 및 전체 구조 inventory 검토 / 물리 최소성·채택 미완료**. RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 이전 행동 검토 `2953b04c2f837e4ae07c60fe40354dd5e30405b9` 고정. [미연결 계약](missing-handoffs-v01.json) · [구조/필드 원장](structure-necessity-review-v01.json) · [검증 기록](structure-handoff-validation-v01.json) · [재현 검사기](verify-structure-handoff-v01.cjs).

## 1. 미연결 의미와 보완 후보

| ID | 범위 | 조치 |
| --- | --- | --- |
| MB01 | I-020 신규 확인 대상 연결 | 적격 실제 효과와 명시 연결 승인 독립; 기존 identity/link delta 재사용, 단일 authoritative commit, 삭제 레슨은 역사 근거만. TX03A/04A owner 확인. |
| MB02 | G-004 공식 preview | 기존 prepare command의 명시 읽기, exact current token/rule/query/권한, zero mutation, 외부 IO lock 밖; 기존 QUERY typed history, APPLIED/accepted READ/추가 API 없음. H06. |
| MB03 | H-028 실제 안전 fence | account-wide restriction, generation, pair permission, goal stop 분리. 현재 V02는 access_restriction 초기 default만 있고 set/clear writer 없음; 기존 필드에 적격 조건부 delta 후보. 복구 증거 없이 clear 금지. Goal-specific restart fence 실제 검증 필요. |
| MB04 | N12/response/history | 실제 시도·응답 전달·효과·목표·명령 결과 독립. 기존 typed history 및 exact authoritative TX 재사용. 동일 occurrence dedupe, 원문/비밀 없음. |
| MB05 | K-007/101/102 조건부 하위 변경 | 부모 종료 자체로 copy/relation/ref 제거하지 않음. 실제 필요한 승인 범위의 정확 delta만; DRAFT 세대/token 불변조건, LATEST/APPLIED/ref 상세 delta owner 검증. |
| MB06 | K-037 참조/정리 | 보호 ref·증거·미해결 claim/receipt의 정확 typed closure. 참조 검사와 실제 파기 분리; H04 그대로. |
| MB07 | 자료 metadata 누락 reader | MaterialView 실제 required media_type/size_bytes 및 I2/I4 필요 조건, 권리 확인/현재 projection에 필요한 읽기 명시. |
| MB08 | context_key 누락 reader | 동일 논리 접근 문맥의 generation uniqueness/재사용 금지. 정확 owner/env/platform/context_key 기준 기존 세대 확인 및 신규 생성 fence. |

새 API/테이블/필드, 새로운 물리 서비스, 활성 범위 및 팀 작업 배정 변경 없음. 모든 handoff는 기존 책임 경계 재사용 후보이며 실제 권한·정확 SQL·atomic owner 합의가 필요하다.

## 2. 구조 필요성과 최소성

9개 테이블/97개 필드, 40개 route, 11개 컴포넌트, 5개 port, 8개 IF, 13개 내부 논리 단위, 14개 변환, 7개 트랜잭션, 17개 JSON root/19개 payload 의미 그룹, 11개 명시 인덱스를 전수 inventory. 각 필드의 원래 의미/타입/생성·변경/consumer 후보 및 branch read/write/default 참조 분리. **참조 수는 최소성 또는 실제 접근 권한을 증명하지 않는다.**

| 테이블 | 필드 | 독립 의미의 필요성 |
| --- | ---: | --- |
| accounts | 6 | Own identity and lifecycle independent of external accounts/session; account owner is required before any lesson/work. Two owner identities with same settings must not collapse. |
| lessons | 9 | DRAFT 20만, LATEST 22만, APPLIED 24만 may coexist; save one must not mutate others. Deleting management lifecycle not removing copies. |
| materials | 10 | Two lessons can share exact immutable file; replacing one reference must not dispose file or change another's rights. Binary content and DB metadata separate. |
| external_accounts | 10 | One verified external canonical account can be linked/unlinked while a specific session is independently unusable; old unresolved claims remain protected. |
| external_targets | 11 | Two external products on same platform/account require different target keys; shared profile relation and exclusive lesson relation must not duplicate authority. |
| works | 12 | Before acceptance values may change; afterward accepted plan fixed while attempts, claims and result evolve. New READ may verify old unresolved effect without reopening. |
| access_contexts | 14 | Generation 1 blocked with pending cleanup while new explicitly authorized generation 2 may have independent state; old gen never reactivated. |
| command_records | 11 | Command A saved 20만, B saved 22만, retry A must get A receipt even when current body differs; same key/different digest conflicts. |
| history | 14 | Consume time, actual attempt, external observation and response delivery can differ. Known effect proof survives later result/state changes. |

논리 책임/상태 구분은 유지. I2-REVIEW, I3-RUNTIME 등은 물리 서비스나 별도 저장본을 강제하지 않음. A17/W06/W05 및 5 impact GET은 다른 projection/권한/root 계약을 유지하며 구현 공용화. 신규 집계/승인/버전/재시도/로그 테이블, 범용 unrestricted patch API 없음. 동일 row JSON path patch와 실제 lock 구별. 기존 인덱스/분리 설계는 query/load/constraint 증거 없이 증가 또는 제거하지 않는다.

## 3. V0.2 분기 원장에서 읽기 명시 없는 11개 필드

| 분류 | 필드 | 조치 |
| --- | --- | --- |
| 명확한 소비/guard 누락 3개 | materials.media_type, materials.size_bytes, access_contexts.context_key | MB07/08 기존 read/guard 보완, 유지 |
| 소비 필요성 미입증 5개 | accounts.created_at, materials.created_at, external_accounts.updated_at, works.updated_at, command_records.created_at | 특히 hot works.updated_at 우선 검토. 현재 wire/명시 분기 reader 없음. 실제 audit/ordering/ops 필요성과 등가 근거 확인 전 삭제 안 함. |
| 정책 조건부 3개 | history.retention_class, retention_policy_ref, retention_until | MB06 exact approved retention/protected ref guard; H04 보류, 새 자동 만료 없음. |

별도로 external_accounts.access_restriction은 reader가 있으나 실제 set/clear 분기가 없었음. 기존 Store_access_restriction의 엄격한 account-wide scope와 현재 복구 증거에 맞추어 MB03 후보 작성. 초기 default나 read 참조만으로 writer를 검증한 것으로 간주하지 않는다.

## 4. 실행한 검증과 한계

고정 원본에 대한 20/20 assertion과 40/40 합성 분기 oracle (신규 연결/preview/fence/응답 증거/하위 종료/보호 refs) 통과. 기존 349 행동/81 분기 참조와 97 필드 정의 보존. 실제 PG, SQL 실행/권한/lock/동시성, runtime/provider/HTTP/UI, 표준 JSON schema 전체 시험 미실행. 부하 측정도 미실행. 실제 field-level/최소성/IF 합의 완료 아님. 독립 설계 브랜치 후보만.

**판단 요청:** 당장 R01의 정책 선택 없이 진행 가능. 5개 시간 필드 삭제/정규화/물리 분리 또는 보존/인증/실제 플랫폼 활성화처럼 의미 변경이 필요한 경우에만 실제 사용 증거와 대안을 모아 승인 요청. 담당자는 기존 범위 내 구체 atomic/lock/authority 합의. 다음 전체 관계 합성 재검증, 미결 근거 정산 및 통합 원장 최신화.
