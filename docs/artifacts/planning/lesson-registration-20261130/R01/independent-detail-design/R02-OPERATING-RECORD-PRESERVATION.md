# R02 독립 설계 — 운영 기록 보존 검토

- 기준: 2db9beef3ae0a5232daee2616fa79d1c93a4c991 (7개 관계 후보), 공통 f81071636b6286626008cae1ea73b17fbfd559d8, 서비스 기준 42c56c7d5496827255a506c631eb690194c8a4b9.
- 판정: **현재 구조만으로 요구 운영 기록의 보존 보장 불충분.** 운영 기록 독립 수명 보완 후보. 실제 활성화/구현/물리 구조 미채택.
- [정형 감사 원장](r02-operating-record-preservation.json)

## 기록 영역별 검증

| ID | 영역 | 기존 판단 | 보완 필요 |
| --- | --- | --- | --- |
| L01 | 독립 요청·처리 기회 | GAP | 실패·거절·미수락·timeout·응답 유실·중복 전달·업무 없는 조회의 분모가 빠질 수 있음 |
| L02 | 내부 저장·수정·삭제 및 명령 | PARTIAL | 동일 키 상이 내용 거부 및 응답 재전달 내역, 삭제 후 필요한 기존 근거/만료 경계 보존 계약 불충분 |
| L03 | 인증·접근·권리·폐기 | PARTIAL | 계정 미성립 인증 실패/권한 차단, runtime 종료·세션 폐기 불명 근거의 독립 수명 불명 |
| L04 | 준비·검증·보완·승인 | PARTIAL | 현재 준비값 교체 및 취소/제외로 과거 승인 무효화·필수 거부 근거 손실 가능 |
| L05 | 일괄 및 개별 수락 | PARTIAL | 미수락 목표/포기/조건 불명, 같은 일괄의 선택 집합과 수락 집합 차이 독립 관측 필요 |
| L06 | 실행 단위·시도·외부 응답 | REPRESENTABLE | 필요 시도/효과/응답 보존 가능. 응답 수신과 실제 효과 성공 독립; 업무 파기 후 필요 증거의 수명 검증 필요 |
| L07 | 조회·관측·반영값 | PARTIAL | 과거 관측 또는 오류가 현재 확인값 갱신/연결 해제/업무 정리와 함께 소실될 수 있음 |
| L08 | 업무 결과 및 불명 해소 | PARTIAL | UNKNOWN→CONFIRMED에서 기존 판정/시점/재판정 이유가 덮어쓰기 될 수 있음 |
| L09 | 오류·부분 효과·후속 대응 | PARTIAL | 업무 이전 오류·미해결·다중 목표 영향·관측 장애 및 조치 종료 이력 저장 경계 불충분 |
| L10 | 운영 사건·보호·회복·개선 | GAP | 특정 업무/사용자에 귀속되지 않는 자체 서비스 장애, 여러 업무 사건, 운영 검토/조치/재개 승인/재검증 이력 표현 불충분 |
| L11 | 내부 처리 시간·결과·가용성 | GAP | 시작/끝 monotonic duration·독립 예정 확인·timeout/결측·의존성, 분모가 없음 |
| L12 | 자원 사용·원가·관측 무결성 | GAP | 실패 포함 모든 시도 및 공유 비용 할당·단가 revision, 근거 완전성 검사 불가 |
| L13 | 삭제·해제·파기/보존 | PARTIAL | FK cascade/JSON 제거/영수증 만료로 운영 근거 및 참조 손실 가능. 기간/백업/법적 근거 미정 |
| L14 | 동의된 사용자 평가·연구·기술 검증 | SEPARATE | 제품 운영 로그로 사용자 실제 구속 시간·정성·비교군·정답/독립 effect·사업 성과 모두 추정 불가 |
| L15 | 조건부 자동 외부 모니터링 | HOLD | 활성 로그 수집 대상으로 오인 위험 |

REPRESENTABLE은 저장 위치가 표현 가능하다는 뜻이며 보존/원자성 시험 통과 아님. SEPARATE/HOLD는 제품 로그 전용 테이블이나 자동 수집 강제 아님.

## 권장 보완 (미채택)

운영 기록의 독립 수명을 보장하는 논리 기록 저장소 추가 후보. 동일 DB operation_records 단일 append-only 관계를 우선 검토하되 기존 durable log/telemetry/audit store가 동일 계약을 충족하면 재사용. 현재 7개 테이블 후보는 변경하지 않음.

| 대안 | 결과 | 이유 |
| --- | --- | --- |
| A 기존 7개 업무/명령에만 부속 저장 | NOT_SUFFICIENT_AS_SPECIFIED | pre-work/anonymous/system/multi-work/intake/mutable history/retention gaps. 이론적으로 기존 command_records를 범용 event로 바꾸면 가능하지만 영수증 키/수명/쓰기 의미 혼합. |
| B 단일 운영 기록 관계(또는 동등한 기존 독립 durable sink) | RECOMMENDED_CANDIDATE | 독립 event 식별·시간·범위·보존, 업무 생성 여부와 무관, 운영 대응 및 감사/계측 연결. 영수증/업무 정본 재사용. |
| C 유형마다 별도 로그/사건/계측 테이블 | DEFER | MVP 규모·조회/쓰기/보존 제약 검증 전 과도한 분리 |

| 기록 요소 | 의미 |
| --- | --- |
| record_id | unique immutable event ID; replay same ID same content idempotent; different content conflict |
| record_kind | typed kind: intake/command_boundary/approval_boundary/attempt/observation/judgment/error/incident/action/measurement/cleanup/retention etc; no catch-all arbitrary payload |
| recorded_at | server ingest timestamp; distinct from actual occurrence and trustworthy ordering |
| occurred_at | observed event time or explicit unknown; monotonic duration with clock context if measured |
| source | component/channel + build/rule/instrument revision as applicable, evidence grade |
| scope | owner/account optional pseudonymous or service scope; exact affected lesson/target/work/effect/query/attempt/command/incident/opportunity identifiers as applicable; no raw token/identity |
| correlation | occurrence/opportunity ID distinct from request key; parent/related evidence/incident refs; expected manifest for applicable evidence; nullable as appropriate |
| facts | kind-specific allowlisted minimum verdict/reason/measure(unit)/affected scope and stable proof reference; no entire request/response, no arbitrary secret text |
| retention_policy_ref | purpose/class and approved policy revision; expiry when determined; protected hold dependencies, not guessed period |
| access_scope | separate read scope/authorization; ownerless/service incidents restricted; deletion does not grant access |

### 보존 계약

- Use existing work_items/command_records as canonical full necessary accepted input/effect/receipt records. Operation record may reference them, but if a source can be purged before record need ends, preserve allowed minimum proof or hold source; do not keep dangling pointer as proof.
- Independent intake is captured before result; for service outage/requests never reach DB, approved independent source/schedule/observer or mark collection missing; no event stream proves its own completeness. Probe/actual evaluation activation remains HOLD.
- Safety/business-critical state transition and durable evidence atomically recorded in same transaction or transactional outbox equivalent; no successful internal effect without required durable proof. External effect cannot be atomic with DB: durable pre-effect intent/fence, actual evidence or UNKNOWN; failure to log afterward does not authorize repeat. Emergency protection must not depend on log success; mark missing evidence/restrict effect.
- Record fact and later correction/resolution as separate event; never replace known earlier judgment or original receipt. Same event replay dedup differs from separate occurrence of same command. Newer timestamp alone not ordering proof.
- Query/read by exact role/scope; runtime own/external secrets not retained; structured allowlist and independently test ingress, error path, export, backup and diagnostic sinks. No actual raw user records in public repo.
- Retention independent of active rows and command expiry; no ON DELETE CASCADE from lesson/work/account to still-needed operating evidence. Use stable scoped opaque refs, separate controlled minimization/redaction/purge path, record missing/removed proof state. Pseudonym not necessarily anonymous. H04/H05 legal/period/backup/access approval remains HOLD.
- SV evaluation and technical evidence stays separately versioned with existing record_contract; link only permitted refs. No new automatic monitoring/alert/actual user evaluation collection.

### 검증 범위

- 15개 기록 영역, 서비스 관측 항목 71개 근거 분류, 공통 동작 원장의 관련 기록 효과 35개 연결(정확 캡처 전수 증명 아님). 구조 검사 6/6.
- 기존 제품/업무 저장 구조와 운영 기록의 정본·파생 참조를 구별. 업무 성공률·SLO·사용자 가치 평가 활성화 아님.
- 실제 검증 필요: actual DB transaction rollback and failure injection, concurrency and crash recovery; separate ingress/manifest coverage and missingness, outage/clock semantics; secret canary and authorization isolation across writer/read/export/backup/diagnostics; retention/cleanup including account deletion, command expiry, evidence dependency, backups and redaction; load/size/retention cost and indexing; existing infrastructure comparison; H04/H05 + R03/R05 interface agreement.
- H04/H05 보존 기간/법적 근거/권한/알림 미정. SV-W09 실제 평가 미착수. 기존 7개 모델 및 main/팀원 설계 변경 없음.

## 참조 모형 검증 결과

- 가상 기록 보존/정합성 14/14 통과; 결함 대안 5/5 탐지.
- [실행 코드](r02-operating-record-replay.js) · [결과](r02-operating-record-replay-results.json)

| ID | 사례 | 결과 |
| --- | --- | --- |
| LG01 | request occurrence distinct from same-key receipt | PASS |
| LG02 | failed/unaccepted request without work | PASS |
| LG03 | state change and record rollback together | PASS |
| LG04 | logical delete preserves necessary evidence | PASS |
| LG05 | prior UNKNOWN preserved after rejudgment | PASS |
| LG06 | receipt removal does not purge intake or necessary proof | PASS |
| LG07 | ownerless incident and separate recovery | PASS |
| LG08 | missing observation does not count as good | PASS |
| LG09 | no raw secret or arbitrary field | PASS |
| LG10 | same event replay idempotent, conflicting event refused | PASS |
| LG11 | purpose hold prevents purge, eligible event can purge | PASS |
| LG12 | cross-owner and service record read refused | PASS |
| LG13 | pre-effect reservation survives unknown post-effect evidence | PASS |
| LG14 | actual disposal proof distinct from usage restriction | PASS |

실제 DB, 영속 로그 수집·원자성·장애 복구, 권한/보존/파기, 성능 및 실제 서비스 검증 아님. 운영 기록 독립 저장 후보 및 물리 테이블 추가는 사용자 판단 전 미채택.
