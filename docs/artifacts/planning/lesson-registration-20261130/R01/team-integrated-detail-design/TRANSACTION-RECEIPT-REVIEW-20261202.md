# AT06 / AT08 — 트랜잭션 및 명령 영수증 통합 상세 검토 (R01)

2026-12-02 / 기준 8d42b4a26359464f4a4ae97585fcd293c2327fa2. LC-01~05 및 기존 공통 정책 유지. R01 상세 후보 보완, 팀 직접 합의/제품 시험 아님.

## 발견·보완
- AT08-01: A21/A24/A27/A29가 동일 CommandWriteResult를 사용하여 다른 종류의 유효한 terminal receipt를 형식상 수용할 수 있었다. 각 기존 경로의 실제 command_kind에 맞는 응답 스키마를 연결. JSON 필드와 HTTP 경로/상태는 동일하며 Pending은 유지. 재실행이나 새 명령/정책 없음. A15는 다종 조회이므로 공통 CommandResult 유지.
- AT08-02: A15Path 일반 key 길이 256만 표현하여 DRAFT_SAVE의 64자 save_token 계약과 어긋남. 조건부 64자 제약 명시(다른 종류 256). 정확 transport/key 및 공백뿐인 값 금지 검사는 gateway 책임.
- AT08-03: route command_kind 메타데이터에서 A06과 W03/A14 분기형 명령이 누락되어 전체 명령 역추적이 불명확했다. 기존 명령만 명시해 21종-요청 variant-key-TX-response 연결을 작성. W03 STATUS는 조회. 자체 인증 제공자 조작은 별도 proof/reconciliation, A35는 stateless. 기존 업무·정책 추가 없음.

## 영수증 매핑 (AT08)
| kind | route / variant | request key | TX | response | COMMITTED 필수 개별 참조 (공통 ID/state/time/evidence 별도) |
|---|---|---|---|---|---|
| WORK_CREATE | W01 | body.request_key | TX02A | WorkCommandView | work_id, selection_change_no |
| WORK_EDIT | W02 | body.request_key | TX02A | WorkCommandView | work_id, selection_change_no |
| AUTH_OPEN | W03 / OPEN | body.request_key | TX03A | AuthResponse | access_id, generation |
| AUTH_FINISH | W03 / FINISH | body.request_key | TX03A | AuthResponse | access_id, generation |
| AUTH_REFRESH | W03 / REFRESH | body.request_key | TX03A | AuthResponse | access_id, generation |
| AUTH_CLOSE | W03 / CLOSE | body.request_key | TX03A | AuthResponse | access_id, generation |
| WORK_ACCEPT | W04 | body.request_key | TX02B | AcceptanceResult | 공통 + 해당 명령 근거 |
| ACCOUNT_SETTINGS_UPDATE | A06 | body.request_key | TX01A | SettingsUpdateResult | 공통 + 해당 명령 근거 |
| DRAFT_SAVE | A11 | body.save_token | TX01B | DraftSaveResult | lesson_id, edit_id, draft_generation, changed |
| LATEST_COMMIT | A12 | body.request_key | TX01B | LatestCommitResult | lesson_id, latest_change_no, draft_generation, changed |
| DRAFT_DISCARD | A13 | query.request_key | TX01B | DraftDiscardResult | lesson_id, edit_id, draft_generation, changed |
| MATERIAL_ACQUIRE | A14 / ACQUIRE | body.request_key | TX01B | MaterialCommandResult | material_ids |
| MATERIAL_RIGHTS_CHECK | A14 / CONFIRM_RIGHTS | body.request_key | TX01B | MaterialCommandResult | material_ids, rights_state |
| ACCOUNT_LINK | A20 | body.request_key | TX03A | LinkAccountResult | external_account_id |
| ACCOUNT_UNLINK | A21 | body.request_key | TX05A | AccountUnlinkResult | external_account_id |
| TARGET_DISCOVERY | A22 | body.request_key | TX03A/TX04A | DiscoveryResult | query_ref |
| TARGET_LINK | A23 | body.request_key | TX03A | LinkResult | lesson_id, target_id, binding_token |
| TARGET_UNLINK | A24 | body.request_key | TX05A | TargetUnlinkResult | lesson_id, target_id, binding_token |
| LESSON_RETIRE | A27 | body.request_key | TX05A | LessonRetireResult | lesson_id |
| ACCOUNT_RETIRE | A29 | body.request_key | TX05A | AccountRetireResult | 공통 + 해당 명령 근거 |
| ACCESS_REVOKE | A30 | body.request_key | TX05A/TX03A | RevokeResult | access_id, generation |

Store_receipt.verdict와 row.state 일치, row.command_kind/command_id/confirmed_at에서 wire kind/command_id/confirmed_at 생성, receipt.evidence_id와 해당 불변 참조만 투영. RESERVED는 Pending, EXPIRED는 A15에서만 ExpiredReceipt. 실제 현재 상태/권한/응답 전달/외부 효과/cleanup은 별도. 같은 키+digest의 정확 영수증을 stale 전에 조회, 현재 권한 검사 유지. 404/410/응답 유실은 미반영 증거 아님. 다른 키/다른 digest 및 잘못된 scope 거절, 미해결 예약 임의 만료 금지. 공통 저장 shape와 wire 제약 외에 gateway에서 per-kind 필수/허용 필드, 실제 참조/근거, scope, partition의 정확성을 확인한다.

## 조건부 트랜잭션 경계 (AT06)
이 표는 동작별 실제 SQL lock 목록이 아니라 기존 TX 유형의 의미상 읽기/쓰기/직렬화 검증 기준이다. 실제 필요한 경우에만 참조하고, 나열 관계 전체를 항상 읽거나 잠그거나 갱신하지 않는다. 외부 I/O 중 DB lock 금지. 정확 범위의 AC07 쓰기 gateway 유지.

| TX | 필요 조건별 읽기 | 실제 변경 조건별 쓰기 | 직렬화/검증 기준 | 주요 수용 시험 |
|---|---|---|---|---|
| TX01A | accounts; exact command_records key for A06; applicable history/proof | accounts only actual creation/allowed settings change; command_records for A06; qualified history | issuer/subject unique create; owner lifecycle + exact command key; no provider I/O under lock | signup response loss; login issuance vs account retirement; settings same key vs different digest |
| TX01B | exact lesson/copy/generation/base; material refs and rights/custody when used; owner lifecycle; command key; protected refs | lessons selected slot/CAS only OR materials exact acquisition/rights rows; command_records; applicable history | exact owner/lesson and applicable referenced material; same-key serialized, replay before stale; staged blob outside DB | legacy NULL first token; same content/different key; response lost; latest leaves draft; old discard after new edit; material ref vs retirement |
| TX02A | exact work/selection and affected sources, rules, identity/link/access/rights/claim only as relevant; command key | works selection/preparation; optional verified identity-only external_targets on W01/W02; command_records and qualified history | exact work CAS and affected owner/lesson/canonical scope; expensive pure evaluation outside lock then recheck | stale prep; source changes; overlapping unlink; target identity-only not implicit link |
| TX02B | work selection/review basis, exact accepted partition; current owner/lesson, applicable source/material, target/identity/access/claim and confirmed retirement reservation | works set-once accepted_at, accepted_inputs/current_state; command_records; exact decision/history | same owner/lesson/canonical lock as TX05A; exact key first; no egress or provider I/O | retire-first/admission-first; zero/partial/full partition; same-key replay; stale impact; unrelated shared material |
| TX03A | exact owner, access generation/expiry/scope, current verified identity/permission, relevant work/target/claim and command record | access_contexts exact state/scope; external_accounts/targets/lessons binding only applicable explicit command; works scoped fence/permit; command_records/history | exact context/canonical effect locks, generation and consume-before-send; runtime outside DB lock | old grant/replay; revoke vs consume; crash before/after egress; wrong account; no auth-only fake work |
| TX04A | exact prior goal/effect/query and causal evidence, current canonical binding, owner/permission, unresolved claim | history exact evidence; works current_state; lessons APPLIED or external_targets only eligible exact scope; command_records when applicable discovery | exact goal/effect/binding serialize; no provider I/O under lock; retain protected unknown | partial field observations; older evidence; wrong target; unknown vs failed; late confirmation; no unrelated overwrite |
| TX05A | exact approved root/impact/current owner and applicable dependent refs, accepted works, reservations/access and proof; not all descendants | only exact root lifecycle/relation/access fence, conditional necessary dependent updates; command_records/history; no blanket deletion | canonical/owner/exact affected lock order shared with conflicting TX; security revoke immediate and independent | stale impact; shared relation preserved; existing accepted work remains; physical cleanup unproven; revoke before egress |

## 실제 수용 검증 (NOT_RUN)
R02/R03: 동작별 실제 SQL read/write/row lock 집합, 정확 key/digest/receipt 투영과 오류 계약, 실제 PG 트랜잭션 rollback/응답 유실/동시성 및 권한. R04: 과거 영수증과 현재 상태의 화면 분리, 다른 종류의 결과 또는 잘못된 token 조회 거절, 정상/오류 경로. R05: 실제 egress/consume/revoke 경합, 독립 효과 근거. 최소성/성능은 실제 SQL 부하와 실행 경계로 판단. OG-D1~4/DR/RC/H04/H06 및 IF 직접 ACK 유지.

## 이번 검증
변경 후보 JSON을 직접 파싱해 13개 제한 정적 검사 통과:
- 21 distinct CommandKind mappings
- command row kind dictionary matches wire enum
- storage scope uses closed command kind
- all command response refs exist
- all command TX refs valid
- 7 transaction matrix types exact
- A15 64/256 alignment
- W03 STATUS no command
- counts unchanged
- A21 exact terminal kind and pending branch
- A24 exact terminal kind and pending branch
- A27 exact terminal kind and pending branch
- A29 exact terminal kind and pending branch
공식 JSON Schema 전체 평가, 실제 DB/HTTP/browser/provider, SQL lock set 및 제품 수용 시험은 미실행. 새 물리 관계/컬럼/경로 없음(9/97, 40, 7 TX). 제품/main 미변경.

## 커밋 후 재조회 검증
582ddac791cc1739f0881ba81b7cc14a5913fff0의 실제 GitHub contract/exchange 및 기록 재조회. 21종/7TX 매핑과 브랜치 head 확인. 좁은 JSON Schema 키워드 평가기: 4×4 terminal receipt 교차 입력 16건(정확 종류 4 허용, 다른 종류 12 거절), 각 경로 Pending 4건, A15 DRAFT_SAVE 64/65 및 WORK_CREATE 256/257 경계 4건, 총 24/24 통과. format 및 전체 JSON Schema 구현/제품 시험 아님. 이 결과는 앞 13개 정적 검사와 별개.

팀 tip 재확인: R02 `2ae86c2`, R03 `d36ef02`, R04 `27fc6e6`, R05 설계 `a090852b`; main `16b76dc`는 가이드 원문 보존 변경. 기존 종합 검토 근거와 비교했으며 직접 IF ACK 또는 실제 수용 완료를 이 기록만으로 추정하지 않음.
