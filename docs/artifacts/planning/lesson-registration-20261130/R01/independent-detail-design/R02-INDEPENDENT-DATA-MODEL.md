# R02 독립 데이터 모델 — 최소성 보완 후보

- 이전 모델: 304fc64c8e0d09a1b06f02d009e527c538a516b1
- 상태: D01~D12 승인 방향 안에서의 7관계 후보. 최종 스키마 또는 실제 DB 검증 결과 아님.
- [정형 모델](r02-independent-data-model.json) / [조사 필드 매핑](r02-platform-field-coverage.json) / [스토리·목표 매핑](r02-story-work-trace.json)

## 발견 사항 보완

| ID | 발견 | 보완 방향 |
| --- | --- | --- |
| V01 | 외부 계정 연결 없는 공개 조회에서 external_targets 등록/관리 관계를 요구할 위험 | READ의 PUBLIC 경로는 target_spec의 검증된 공개 locator/범위로 수행 가능; target_id/external_account_id nullable. 관리 연결/반영값/소유권 생성 없음. 공개 locator가 실제 정확 관리 대상과 연결되는 것은 별도 증거 및 명시 연결 후. |
| V02 | 승인 근거를 accepted_input에만 두면 수락 전 승인 및 변경 판정 표현 누락 | preparation에 현재 실제 적용값, 대상/효과, 규칙/권리 검증, 명시 승인 범위를 보존 가능. 준비 결과/승인 유효 조건이 바뀐 영향 목표만 무효화. 정확 값·범위·조건 비교 및 수락 원자 경계에서 accepted_input 고정, 이후 편집본/최신본과 독립. 순수 조회/내부 저장에 외부 변경 승인 요구 금지. |
| V03 | 계정 삭제 사전 제한, 자료 파기와 참조 추가/업무 수락의 경합 및 lock order 미정 | 계정/레슨의 삭제 사전 gate를 정확 범위로 저장. 모든 소유 데이터의 변경/수락/자료 참조 추가·제거/파기 예약은 동일 계정 행의 짧은 DB 직렬화 경계에서 검사와 변경을 한 트랜잭션으로 처리. 외부 I/O 동안 잠금 유지 금지; 실제 권한 상실 즉시 차단, 수락 업무의 필요한 근거 보호, 필수 정리 불명 DELETING 유지. 물리 파일 삭제는 참조 없음 검증→삭제 예약→외부 파일 삭제→정확 완료/불명 확인, 예약된 자료의 새 참조 금지. |
| V04 | 레슨별 관측값 독립 저장과 실제 공유 외부 대상의 정확 동일성/관계/경합 혼동 가능 | 외부 정확 대상 식별 anchor는 값의 공유 저장소가 아님. 관리 연결은 lessons.target_links JSONB에서 독립 표현, APPLIED 유무와 독립. 대상 범위/권한/공유 영향 검증 후 연결. 동일한 정확 관측 근거의 범위·순서가 확인된 관련 연결에만 APPLIED 반영 가능. 과거/순서 불명 관측은 확인값 보존. 동일 외부 대상/상위 범위의 겹치는 효과는 경합 차단, 확인 불명 미해소 시 새 쓰기 금지. |
| V05 | 내부 명령 영수증과 업무 입력/결과 중복 저장, 동일 키 처리 권위 모호 | 독립 내부 쓰기/일괄 수락의 owner+request_key command record를 필요한 경우 단일 재확인 원천으로 사용. 업무 자체 정보는 work_items만 보유, 영수증은 명령 효과 및 안정된 결과 참조와 필요한 응답 스냅샷만 보존. 동일 키 상이 의미는 기존 결과 불변. 가입 전 명령은 인증 제공자의 검증된 등록 문맥으로 별도 처리; 미생성 owner FK를 가정하지 않음. 세부 영수증 만료·가입 절차 HOLD. |

## 9개 후보 최소성 비교

| 관계 | 판단 | 이유 |
| --- | --- | --- |
| accounts | retain | 독립 계정과 소유권/인증/삭제 기준. 모든 소유 데이터의 짧은 직렬화 기준으로도 사용. |
| lessons | retain | 승인된 A안. 안정 ID, 생애주기와 3종 독립 JSON 키. |
| materials | retain | 불변 원문과 소유/삭제 예약, 여러 레슨/업무에서 참조 가능. |
| external_accounts | retain | 플랫폼과 검증 계정의 동일성, 별도 연결/권한, 경합 범위. 외부 인증 비밀 저장 안 함. |
| external_targets | retain_candidate | 정확 외부 대상의 식별/상위 범위/고유키/권리와 여러 레슨·업무의 안정된 참조. 내용 저장 없음. |
| lesson_targets | merge_candidate | 레슨 자체에 target_links 객체로 관리 관계/증거를 포함. APPLIED와 독립, 대상 ID별 정확 관계. |
| work_items | retain | 독립 목표/업무 승인과 수락, 진행 및 관측, 레슨 수정 후에도 고정값 유지. |
| command_records | retain | 업무 없는 저장·폐기·연결/삭제 명령 및 중복 방지의 독립 식별과 atomic receipt. |
| material_refs | merge_candidate | 자료 사용은 copies와 유효 업무 preparation/accepted_input의 정확 material_refs 목록을 정본으로 유지. 전체 유효 참조를 필요 시 역조회. |

`lesson_targets`와 `material_refs` 전용 관계는 제거 후보로 선택. 참조 자체를 없애는 것이 아니라 각 레슨/업무의 정확한 위치를 정본으로 유지한다. JSONB 참조는 일반 FK가 아니므로 모든 변경 경로의 검증 및 실제 DB 제약/동시성 확인 전 확정하지 않는다. 외부 대상은 식별 정보만 별도 후보로 두며 프로필 본문은 각 레슨에 유지.

```mermaid
erDiagram
 ACCOUNTS ||--o{ LESSONS : owns
 ACCOUNTS ||--o{ MATERIALS : owns
 ACCOUNTS ||--o{ EXTERNAL_ACCOUNTS : owns
 EXTERNAL_ACCOUNTS ||--o{ EXTERNAL_TARGETS : identifies
 ACCOUNTS ||--o{ WORK_ITEMS : owns
 LESSONS o|--o{ WORK_ITEMS : context
 EXTERNAL_TARGETS o|--o{ WORK_ITEMS : verified_target
 ACCOUNTS ||--o{ COMMAND_RECORDS : command
 LESSONS {
 uuid lesson_id PK
 uuid owner_id FK
 text lifecycle
 jsonb copies
 jsonb target_links
 uuid draft_token
 uuid latest_token
 }
```

JSONB 논리 참조: copies/valid work inputs→materials, lessons.target_links→external_targets. 위 ERD 실선은 구조화 관계 후보; JSON 참조를 실제 FK라고 표시하지 않음.

## 저장 및 경합 규칙

- PK lessons.lesson_id, owner stable; copies object only allowed keys; absent is not {}, present object not null
- first valid save creates lesson and initial tokens atomically; DRAFT/LATEST independent; no auto deletion when empty
- DRAFT/LATEST tokens not content history, rotate on meaningful writes and removal; keep absent-state token; comparison+patch in one transaction; on commit check exact draft and latest base if relevant; no-change handling keeps existing common contract until IF decision
- Patch current row in transaction using path-scoped JSONB updates; no full stale copies overwrite; APPLIED update with row lock/current facts and exact scope/order evidence; no APPLIED token by default
- Target identity unique in verified namespace (external_account_id,kind,canonical_native_key); target relation distinct from copy; no native ID guessed; external account unlink does not remove target/last confirmed values
- Never persist external passwords, OTP, cookies/session/Grant secrets; isolated runtime only, disposal evidence without secret; no monitoring activation
- Short owner transaction gate: lock accounts row first for own-data changes, save/accept/link/cleanup reservation and reference changes; verify account lifecycle and exact active gate, then relevant rows in stable order. All mutation paths including cleanup must obey one gateway or equivalent proven DB procedure; rollback all on failure. Do not hold DB locks across browser/file/network I/O. Measure same-owner contention and scope. Actual PostgreSQL locking not tested.
- JSON target_links refs must point to verified same-owner external target/account with permitted scope; existing unlinked historical APPLIED values can remain under retention rule; external target purge blocked while needed links/work/observations exist. No unbounded multi-lesson sharing assumption. Public read may be unbound; do not infer owner or link.
- External effect admission: exact target/parent/NEW candidate scope conflict predicate under owner gate; durable reservation/unknown state before external boundary. Distinct effects allowed when independent; exact rights revalidated at start, loss blocks further effect. Scope ambiguity HOLD; no auto external retry.
- Canonical material refs in each copy and necessary current preparation/accepted input with path/role; verify same owner, existence, usable immutable bytes, publication/approval scope. Reverse query all valid current refs at deletion reservation under same owner lock; reject new refs after reserve; only actual disposal proof clears pending. Use indexed exact predicates, not heuristic string search. No separate duplicated material_refs relation in candidate; DB enforcement/permissions and scan cost must be tested.
- Command record owner+request_key unique and stable semantics; internal effect+receipt atomic. Work payload/result authoritative in work_items. Batch receipt exact work refs and stable outcome. No duplicate work full content in receipt. Unknown or expired receipt cannot authorize replay; actual retention policy HOLD.
- Account/lesson deletion gate scope distinct from lifecycle, exact conflicting new acceptances blocked before deletion acceptance; no new conflicting refs, protect fixed work and actual permission loss immediate. DELETING until required cleanup proof. No auto external deletion. Retained tombstone/evidence only purpose-limited; purge only after safe reference cleanup.

## 검증 범위

- 공통 개념 48, 관계 38, 상태 축 16; 조사 그룹 243; 스토리 48; 외부 업무 28 및 세부 목표 34 HOLD.
- 구조 검사 8/8. 참조 모형 반례 시험 및 실제 PostgreSQL 시험은 별도.
- 기존 R02 상세와 비교 전 독립 후보로 고정. main/팀원 설계·실행 권한 불변.
