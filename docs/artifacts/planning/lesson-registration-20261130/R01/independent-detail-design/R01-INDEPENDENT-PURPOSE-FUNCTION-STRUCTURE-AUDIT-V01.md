# 독립 설계 재검증 — 기획·기능·구조 (2026-12-02)

기준 `5b764ef43e7646a93b7657cd937b70e0a9c836ff`. 독립 설계안의 885개 이전 검사는 참조 정합성 및 제한적 모형 결과로 보존. 이번 검토의 합격 기준은 기획 목적·필요 기능·간결성·의미/데이터 정합성·실현/검증 가능성이다. 팀원안과의 우열 비교가 목적이 아니다. **현재 독립안은 통합 검토 후보이며 구현용 최종 설계로 충분하지 않다.**

[정형 검토 원장](r01-independent-purpose-audit-v01.json) · [검증 코드](r01-independent-purpose-audit-check.cjs) · [결과](r01-independent-purpose-audit-results-v01.json)

## 검증 기준
| 기준 | 판단 | 근거 |
|---|---|---|
| 기획 정합성 | 부분 충족 | P01~03 및 F01~29 범위 연결; RQ01/03/04/08 실제 순부담 검증 미완 |
| 기능 충분성 | 보완 필요 | RQ01 플랫폼 독립 구조화 호출, RQ02 효과 조회, RQ03 사용자 출력의 정확 계약 |
| 기능 필요성 | 조건부 충족 | 장기 자동 모니터링·매출 보장·수업 운영 제외; RQ07 실제 추가 route 소비자 검증 |
| 구조적 간결성 | 최소성 미입증 | RQ04~07. 3논리 저장본/단일 운영 history/모듈형 앱 방향 유지. 후보 개수 기준 합격 금지 |
| 의미적 정합성 | 보완 필요 | ST04/ST06 혼용·조회 목적 손실 RQ02, 공유 사실·시점 RQ03/05; FV01~06 여전히 후보 overlay |
| 데이터 정합성 | 보완·실검증 필요 | RQ02/04/05/06; array FK/owner/env/legacy alias and PG/retention pending |
| 실현 가능성 | 실검증 보류 | 기존 mock 기반·모듈형 모놀리스 방향 유지, 실제 지원/허용·DB/HTTP/browser/부하/IF 미확인 |
| 검증 가능성 | 설계 존재, 실검증 미완 | SV 7/71/30/6/4 유지; 대표 사용자 업무+필수 정확/안전+실제 순부담 평가 필요 |

## 보완 사항
### RQ01 플랫폼 선택 전 자유형식 정보 구조화·확정 최신본 재사용 — P1
- 근거: US18, D-003, N02, UI04, AF02, H1, H4, H5, A11, E01, APV01
- 발견: D-003 requires unstructured input and need, no platform; UI04 explicitly offers candidate structure/source confirmation. H1 returns immutable SourceView, H4 requires selector+source_id and registration context, H5 edits registration, A11 accepts structured content. E01 expanded goal still requires goal_spec. No exact platform-neutral freeform request/return and draft integration path in 43 routes; latest→legacy source bridge remains IF. Logical feature exists; detailed invocation and single-source path not complete.
- 보완 방향: 기존 PREP 책임 내에서 자유형식→검토 후보→선택 DRAFT→명시 LATEST를 하나의 편집 흐름으로 닫는다. 플랫폼과 무관한 사실 식별과 플랫폼별 변환 분리; 동일 확정 입력의 공통 사실은 재사용한다. UI04에서 필요한 경우만 구조화, 새 원본 전체 이력/업무/플랫폼 선택 강제 금지. 기존 H1~H9는 호환 경계로 유지; 새 wire는 최소 소비 요청으로 설계(기존 호출 활용 또는 별도 논리 호출 중 검증 후 결정).
- 완료 기준: 플랫폼 미선택 자유형식·사진에서 출처 있는 후보 도출/오류/수정/확정, 동일 레슨 2개 목표 준비 시 공통 재입력 없음; LATEST 없이 등록 실행 금지, legacy default wire roundtrip.
- 결정 범위: 상세 설계 보완, API 수/새 table 확정 아님

### RQ02 일반 조회와 불명 효과 재확인 요청의 저장 구별 — P0
- 근거: C05, ST04, ST06, US34, US42, E01, E07, API v0.2 goal_contract.read, query_spec, A32, FV04
- 발견: API QuerySpec example purpose EFFECT, prior_registration_id, effect_id, paths; API goal_contract requires STATUS/EFFECT vs DISCOVERY. Closed query_spec has route/locator/collection_key/filters/search_text/path only; cannot persist exact effect ID or distinguish purpose. ObservationFactProjection query_outcome omits ST04 UNDETERMINED/UNKNOWN/NOT_REACHED and includes NOT_CHECKED (ST06). A32 effect/access axes still HOLD in FV04.
- 보완 방향: 기존 query_spec/goal selection 내부의 정확 목적과 이전 work/goal/effect 참조(legacy ID는 alias 가능), 필요 경로 집합을 보완. STATUS, EFFECT, DISCOVERY 구별; DISCOVERY는 준비 지원으로 수락 READ 결과 없음. ST04 조회 결과와 ST06 관측 존재값 독립 투영, 새 route/table/상태 축 추가 불필요.
- 완료 기준: 동일 대상의 일반 상태 조회, 서로 다른 불명 effect 두 건, 준비 탐색을 재시작 후 구별하고 정확 이전 효과만 판정 보완; UNKNOWN/NOT_REACHED/NOT_CHECKED 혼동 금지; GET 외부 호출 0.
- 결정 범위: 공통 기준 유지, 구현 전 해당 IF-01/02/05/08 해소

### RQ03 변경 전후 비교와 통합 관리 정보의 정확한 사용자 전달 — P1
- 근거: G-001, G-002, US28, US39, UI05, UI03, UI07, A18, A32, AppliedProjection, APV05, FV04
- 발견: G-001/G-002 and UI05 define exact comparison, but prior H4/H5/H8 default review returns planned values not prior/current comparison. New candidate output types no exact diff descriptor; AppliedProjection has target_id/facts and optional history-derived evidence, lacks explicit platform/object/observed locator/time and env in target response. F25 calls for last confirmed status/time/link. Candidate lack of complete contract, not absence of logical feature.
- 보완 방향: 기존 준비·조회 응답에 필요한 범위만 이전 확인값·적용 예정값·미확인/삭제/공유 영향 비교 투영. 확인 시각/출처·플랫폼/대상 표시·허용된 확인 링크는 연결/기록에서 파생, 확인한 값만 표시. 미확인 이전값은 0/null로 발명하지 않음. 이미 확인된 과거 값과 최근 조회 실패/미확인 독립. 별도 비교 테이블·자동 조회 불필요.
- 완료 기준: 한 필드 수정/전체 수정/기존값 미확인/공유 영향/조회 실패 후 과거 확인값 표시, 최신본 수정만으로 외부 반영 표시 금지; MOCK/ACTUAL 혼동 0.
- 결정 범위: 응답 최소 계약 보완, 전체 version 협의

### RQ04 공통값과 플랫폼별 부분 차이의 재사용 — P1
- 근거: C03, lesson_content, price, lesson.price, US08, US17, US20
- 발견: lesson_content VALUE replaces whole catalog field. price is grouped object and partial allowed. Changing only amount in platform override removes common basis/currency/session duration under whole-field replace, so missing conversion or duplicate full group required unless explicit preparation rule. Not a current product bug; semantic counterexample to default reuse behavior.
- 보완 방향: 독립적으로 변경 가능한 의미 항목은 정규화된 세부 키/명시 override만 저장하거나 가격 그룹 내 허용 override를 명확히 한다. 금액·통화·가격 기준·회차·시간의 결합 유효성은 검증 단위로 유지. 단위가 다른 경우 자동 병합/환산 금지; 해당 항목만 질문. 전체 그룹 복제·새 테이블 기본 금지.
- 완료 기준: 공통 6회×120분, 플랫폼별 금액 변경만 필요할 때 공통 조건 재사용 가능, 다른 가격 기준/불확실 단위는 명시 확인, 공통 수업 조건 변경 시 실제 override 아닌 부분의 중복 갱신 없음, explicit CLEAR/0/false/unset 구별.
- 결정 범위: 필드 분리/합성 규칙 후보; 사용자 승인된 기존 가격 의미 유지

### RQ05 공유 외부 프로필의 중복 반영값과 변경 영향 — P1
- 근거: C02, C03, external_targets.management_scope, lessons.shared_target_links, applied_target, v0.6 APPLY_OBSERVATION, TX04A
- 발견: ACCOUNT_SHARED can link multiple lessons. APPLIED is per lesson, observation application one exact binding per batch. For same shared target/path in L1 and L2, one qualified observation may update L1 while L2 retains prior confirmed value. Per-binding last-confirmed views can be valid if accurately qualified/time-labeled, but canonical shared current fact, impacted stale state and fanout rules not resolved. Do not infer unauthorized cross-binding propagation.
- 보완 방향: 공유 동일 대상/경로의 확인 사실을 한 곳에 두고 레슨 APPLIED는 연결에 따라 파생할 수 있는지 검토(예: 기존 external_targets 내부 facts, 새 table 없음). 권한/환경/경로/연결 당시 근거는 별도로 보전. per-lesson 저장 유지 시 공유 변경 영향 표시 및 정확 적격 관측 적용 규칙 필수. 외부 사실을 모든 레슨에 무단 복사하거나 마지막 확인값을 현재 실시간값으로 표시 금지.
- 완료 기준: 두 레슨이 같은 프로필 일부 범위 연결: 정확 새 관측이 해당 범위에만 적용되고 다른 연결의 권한·확인 시점 보존; 한 레슨 해제·삭제해도 다른 연결 유지; MOCK/ACTUAL 또는 다른 계정 혼입 금지.
- 결정 범위: 물리 정본 위치는 실측/공유 범위·권한 검증 뒤 선택; 레슨 3종 논리 유지

### RQ06 선택·준비·수락 입력 및 승인 근거의 중복 관리 — P1
- 근거: works.selection, works.preparation, works.approval, works.accepted_inputs, admission.selection_snapshot, i2_output, FV01, FV02
- 발견: selection is frozen per accepted goal; admission.selection_snapshot requires exact duplicate-shaped goal selection; preparation and accepted_input both apply_values, rule_ref, prep_token, effect_plan, consents and optional i2_output. Dict already says remove unnecessary preparation after acceptance, but exact move/ref/freezing/retention/partial acceptance contract unproven. No reason to retain all identical payloads; approved accepted exact scope must survive mutable LATEST.
- 보완 방향: 목표마다 수락 전 가변 준비와 수락 후 고정 실행 근거를 분리하되 동일 값은 전환(이동)/불변 참조로 한 정본만 유지. 기존 선택 식별·미수락 상태와 실행 고정값 연결; 전체 I2 출력 vs 필요한 승인 근거를 정규화, legacy immutable scope 보호. 정보 불필요 READ/DELETE에서 prep_token은 요청 검증 문맥일 때만 사용; 등록 양식/빈 가짜 준비 생성 금지.
- 완료 기준: 두 목표 중 하나 수락 후 다른 목표 준비 수정, LATEST 수정, 결과 지연, 수락 결과 유실에서도 수락값·승인·명령 동일; 두 번째 목표 독립 수락 가능; 동일 본문 중복/준비 전체 보존 최소화, 필요한 근거는 유실되지 않음.
- 결정 범위: 스키마/트랜잭션 보완 및 부하 비교, 새 사용자 정책 아님

### RQ07 43 API 및 10개 통합 관계를 필수 구조로 간주하면 과잉 설계 — P2
- 근거: APV01, APV08, CV10, P02, PWL02, H1~H9, A07/A08, A26/A28/A31/A33/A34, A14, legacy_sources
- 발견: 9 H routes actual pinned, 13 overlap candidates, 21 new logical candidates; H2/H3 no new screen but old consumer. A14/H1 same ingestion, 5 impact GETs need same evaluator, list/draft list may derive, work wrappers same pipeline. 9 domain relation + legacy source candidate = 10; old SQLite remains. Array reference bypass known. Count is candidate not lower bound.
- 보완 방향: 구현 필수 기능 흐름부터 각 API/관계의 독립 책임/소비자/삭제 가능성 입증. 기존 H 계약 보존하되 새 서비스 경로에 old source 복제를 강제하지 않음. scope별 인터페이스는 유지 가능, 내부 평가/ingress/projection 공유. 9+기존 호환 경계/10 통합/11 FK 관계 비교; 무결성 실패를 개수 감소로 상쇄 금지. 시스템 11 logical components remain modular monolith, 8 logical screens not mandatory steps.
- 완료 기준: 각 추가 route/table 제거 시 깨지는 정확 기능 또는 독립 생애주기 근거, 실 schema/권한/경합/부하 및 legacy roundtrip; 업무 흐름에서 불필요한 호출과 사용자 입력 제거. 기존 소비자 무단 제거 없음.
- 결정 범위: API/테이블 개수 확정 보류

### RQ08 실제 실행·운영·사용자 가치 검증 미완 — P1
- 근거: C08, H02, H04, H06, H07, SV-C-038~044, P1~P4, CV13, OB01~06
- 발견: All 34 external goals and 8 supplemental held; 22 product gate not_run in pinned baseline. 7 SV criteria, 71 metric definitions, 30 required condition metrics, 6 numerical candidates unset, 4 operational modes disabled. No actual PG/HTTP/remote-browser/permission/real readback/load/retention evidence or direct IF. Past trace/synthetic checks cannot prove net time/effort savings.
- 보완 방향: 설계 단계에서는 정확 기능 완료·오류·권한/증거의 필수 조건 및 대표 사용자 업무를 먼저 검증. 구현·실제 실행 별도 승인 후 기존 수동과 동일 목적의 사용 흐름을 비교; 사용자의 실제 입력/인증/승인/감독/예외 대응/재작업·대기 및 비용 분리. 71 측정 전부 구현/수집 강제하지 않고 해당 SV 필수·핵심만 사용, 자동 알림/모니터링 미활성.
- 완료 기준: 기획 핵심 경로와 실패 사례에 대한 실제 동작 검증, 목표 정확성/안전 필수 조건 실패 상쇄 금지, 순부담 감소와 비용·유지 가능성 증거; 미측정 수치나 제품 성공 주장 금지.
- 결정 범위: 기존 HOLD 및 별도 제품 범위 승인 유지

P0은 기존 의미를 손실하는 정확 계약 결함, P1은 기획·기능·구조 개선/실현에 필요한 보완, P2는 최소성 후보 최적화. 우선순위는 새 정책이나 구현 범위 채택 아님.

## 사용자 목적별 검증
- V01: 한 레슨 자유형식 원본+자료→정정·확정→두 플랫폼 준비. 정상: 공통 내용 한 번, 플랫폼별 실제 필요 차이만 입력·변환·검증. 오류: 모호한 90분/가격 단위, 자료 권리 미확인, 모델 실패; 입력 보호, 임의 생성 금지. 실제 NOT_RUN.
- V02: 개별/일괄 신규 등록과 부분 수락. 정상: 정확 승인 범위·계정·대상만 수락, 단일 업무 pipeline, 실제 목표 완료 근거. 오류: 한 목표 미지원/인증 실패/부분 효과/응답 유실; 성공 보호·불명 재쓰기 금지. 실제 NOT_RUN.
- V03: 기존 외부 레슨 식별 후 필요한 일부 정보 수정·노출 갱신. 정상: 변경 전후·영향 명확, 내용 없는 갱신에 정보 양식 없음. 오류: 이전값 미확인/다른 계정/공유 프로필/다른 단위; 해당 효과만 차단. 실제 NOT_RUN.
- V04: 통합 마지막 확인값 조회와 불명 효과 명시 재확인. 정상: 일반 조회와 정확 이전 효과 조회 구별, 저장 조회로 사용자 반복 확인 감소. 오류: 조회 차단/오류/불명/미도달/권한 상실, 이전 확인값 및 시점 유지. 실제 NOT_RUN.
- V05: 외부 삭제·연결 해제·내부 레슨/계정 삭제 구별. 정상: 정확 영향 확인, 안전한 종료와 권한 차단/실제 파기 별도, 공유 다른 연결 보존. 오류: 진행/불명 효과 충돌, stale impact, 삭제 이후 receipt 무단 접근; H04. 실제 NOT_RUN.
- V06: 기존 수동 업무 대비 서비스 순부담/비용. 정상: 같은 정확 완료 목표·동일 적용 범위, 사용자 활동/감독/대기/예외/재작업 비용 분리. 오류: 기존 알림으로 충분/대행 불가/반복 로그인 부담/실패 포함; 미달이면 해당 기능 제외 또는 보완. 실제 NOT_RUN.
F01~F29 사용자 스토리 참조 전부 존재; E01~E05 조건부 자동 모니터링 비활성. 참조 존재를 기능 구현 완료/실제 가치로 해석 금지.

## 확인 결과
40/40 source/static·반례 재현·선택 대안 모형 검사. 조회 목적 4개 문맥 기존 저장 투영에서 1개로 축소되는 반례 및 ST04 enum 누락, 가격 whole-field override의 공통 단위·회차 손실, 공유 대상의 per-binding 확인 시점 차이 등 확인. 대안 모형은 합성으로만 검증. 실제 PostgreSQL/HTTP/browser/외부 지원·허용·readback·제품 평가·22 게이트 NOT_RUN. PG/DB 부하, 보안, 보존 기간/백업, 직접 IF 및 실제 사용자 편의성 미검증. 실제 사용/수익 목표 수치 미설정. 팀원 브랜치·main·기획/공통 기준선·기존 제품은 변경하지 않음.

## 순서
1. RQ02 exact query and state projection + RQ01 first-use/freeform canonical path (direct purpose blockers)
2. RQ03 comparison/result view, RQ04 atomic semantic override fields (value and convenience)
3. RQ05 shared fact canonicality, RQ06 move/ref/frozen input, RQ07 count/removal/actual measurement
4. Revalidate V01~V06 including normal/negative and scoped existing gates; RQ08 actual only with separate approval; then evaluate integrated design against same criteria.

새 공통 정책 결정 사항은 발견되지 않았다. 기존 3종 논리 관리 및 실제 HOLD는 유지. 현재 10 관계와 43 API는 후보일 뿐이며, 신규 구조나 원본 호환 물리 이관을 이 단계에서 확정하지 않는다.
