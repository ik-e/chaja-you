# R01 독립 운영·서비스 평가 설계 통합 v0.1 (2026-12-01)
상태: 기존 SV 설계 기준을 독립 시스템 설계에 연결. 평가/운영 활성화 아님. 독립 기준 498942e1661dc95216c8e5141bf8ec16e8b501e7; SV 고정 기준 42c56c7d5496827255a506c631eb690194c8a4b9 [V0.3.1 검증 보완](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/19-SV-VERIFICATION-FOLLOWUP.md), [7개 기준](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/16-SERVICE-CRITERIA-V0.3.md), [운영](https://github.com/ik-e/chaja-you/blob/42c56c7d5496827255a506c631eb690194c8a4b9/docs/artifacts/planning/lesson-registration-20261130/R01/service-evaluation/17-SV-W07-OPERATIONS.md). [아키텍처](R01-INDEPENDENT-ARCHITECTURE-V01.md) · [v0.6 최소화](R01-INDEPENDENT-SIMPLIFICATION-V06.md).

## 1. 평가의 관리 단위
기존 7개 상위 기준, 37 상세(30 서비스 하위+7 별도), 71 측정/검증, 30 적용 필수 조건, 6 목표 후보(null), 4 운영 대응 및 3 내부 SLI 후보를 그대로 유지. 18 시나리오·6 단계·1,616 적용 후보 관계는 검토 참조이며 실행할 시험 수가 아니다. 평가 결과는 아직 모두 미평가. SV-W09 별도 승인 대기.
| 기준 | 판단 대상 | 시스템·평가 연결 | 미충족 시 대응 |
|---|---|---|---|
| SV-C-038 업무 부담 감소 | 동일한 업무 목적을 정확하고 안전하게 달성하는 데 필요한 사용자의 실질적인 시간과 수고가 감소한다. | EV02, EV04, EV03; 기존 방식 대비 순 구속 업무 시간과 체감 부담을 비교한다. 준비·실행·확인·대응은 원인 분석에 활용한다. | 부담 증가·목표 미달의 원인인 업무 흐름, 추가 검수·감독·재작업을 개선하고 재측정한다. |
| SV-C-039 업무 목적 달성 | 사용자가 의도한 승인된 범위의 레슨 관리 업무를 필요한 결과까지 수행할 수 있다. | EV05, EV07; 모든 의도/배정 목표의 결과와 승인된 정상·오류·반복 흐름을 검증한다. | 실패·보류·불명·미수행 이유를 구별하고 지원 범위·업무 흐름·실패 대응을 보완한다. |
| SV-C-040 이용 편의성 | 사용자가 필요한 업무를 쉽게 이해하고 수행하며 불필요한 학습·기억·판단·조작 부담을 줄일 수 있다. | EV04, EV03; 과제 수행 경험, 이용 장애, 지원 범위·승인 내용·결과·후속 조치에 대한 이해를 확인한다. | 이해하기 어려운 안내·불필요한 조작·접근 환경 장애를 개선하고 다시 확인한다. |
| SV-C-041 정확성 | 사용자 정보·대상·의도와 서비스의 저장·외부 업무 효과·관측 결과가 서로 정확하게 일치한다. | EV07, EV08, EV09, EV11; 고정된 정보·규칙·대상과 실제 저장/효과·독립 확인 결과를 대조한다. | 오류와 불명 효과의 영향 범위를 구별해 추가 잘못된 효과 차단, 정확 정보/상태 복구 또는 확인. 무단 rollback·재실행 금지. |
| SV-C-042 안전성 | 사용자의 권한·승인·통제권·자료 권리와 정보가 보호되며 허용되지 않은 접근·실행 또는 중복 효과가 발생하지 않는다. | EV08, EV09, EV10; 승인·대상·권한·접근·세션·자료의 기대 조건 및 독립 효과를 검증한다. | 위반 또는 잠재 위험의 정확 영향 경로를 차단/격리하고 사용자 보호·근거 확보·필요 운영 대응·재검증을 연결한다. |
| SV-C-043 신뢰성 | 서비스가 이용에 필요한 성능과 안정성을 제공하고 문제가 발생해도 정확하게 처리·복구할 수 있다. | EV09, EV13; 처리 지연·결과·내부 가용성 및 오류·부분 성공·안전 복구의 기대 결과를 확인한다. | 장애·성능 저하·결측의 영향 범위별 보완/제한·복구·회귀 검증. |
| SV-C-044 지속 제공 가능성 | 서비스 가치와 품질을 확인하고 문제에 대응하며 감당할 수 있는 비용과 변경 부담으로 제공을 지속할 수 있다. | EV15, EV16; 필수 증거 정합성·운영 문제 대응·정확 완료 목표당 비용을 확인한다. 총원가·변경·회귀는 관련 판단 근거. | 비용·관측·운영·변경 문제의 원인과 영향 범위를 확인하고 개선·필요 알림/제한 검토. 안전·정확성 완화 금지. |
7개를 합산해 단일 점수로 만들지 않음. 안전·정확성 필수 위반은 시간 절감/처리율로 상쇄 금지. 기획 문제·후속 성과/경제성·프로젝트 제한·설계 기술 품질 별도 판단. 사용자의 실제 비용·편익과 공급자의 원가 분리.

## 2. 증거 발생과 기록 흐름
```mermaid
flowchart TD
  M[사전 독립 평가 범위·기회·필수 증거 manifest] --> J[정확 scope/시점/revision 대조]
  I[HTTP intake / CO / STORE / EXEC / RESULT] --> H[기존 history 및 works/receipt]
  H --> J
  T[승인된 시험의 독립 관측/fixture] --> J
  U[동의된 사용자 비교·정성 평가] --> J
  J --> A[SV 기준별 판단]
  A --> R[기존 EP + 필요한 운영 대응]
  R --> V[원인 보완·정확 재검증]
```
제품의 상태와 운영 판단/연구 자료/평가 판정은 독립. AC11은 내부 책임이지 별도 서비스가 아님. 운영 기록은 증거 중 일부이며 그 자체로 실제 사용자 시간·편의·목표 성공/부재를 증명하지 않는다. 현재 실제 자료 수집·외부 실행·운영 활성 없음.

| 증거 그룹 | 측정 참조 | 책임 | 필요한 근거와 경계 |
|---|---|---|---|
| EV01 문제·대안 조사 | SV-M-001, SV-M-002, SV-M-003 | AC11 | 승인된 타깃 조사 기회·업무 일지·비식별 인터뷰/반대 사례; 실제/회상 구별. 제품 telemetry 불필요; 동의/범위 전 수집 금지. |
| EV02 전체/단계별 사용자 부담 | SV-M-004, SV-M-005, SV-M-006, SV-M-007, SV-M-009, SV-M-013, SV-M-015, SV-M-018 | AC01, AC11 | 독립 참가자·과제·방식·목표와 동의된 활동/구속 대기/자유 대기/후속 시간 구간. 서버 처리시간으로 사용자 부담 추정 금지. 중복 구간 합산 금지. |
| EV03 반복 입력·직접 행동·재작업 | SV-M-010, SV-M-012, SV-M-016, SV-M-019, SV-M-022 | AC01, AC03, AC05, AC11 | 필드 기회·실제 의미 행동·개입·도움·재작업 독립 관찰. API 호출/자동저장/poll 수를 사용자 행동 수로 대체 금지. |
| EV04 체감 부담·편의·이해 | SV-M-008, SV-M-011, SV-M-014, SV-M-017, SV-M-020, SV-M-021, SV-M-023, SV-M-024 | AC01, AC11 | 중립 문항/정답표 및 비식별 관찰/반대 사례, 독립 평가자 코딩. 세 저장본과 조회·저장 이해, 실제 승인 해당 시 승인 이해. 사용 경험/인지와 실제 안전 독립. |
| EV05 전체 의도와 수락 목표 결과 | SV-M-025, SV-M-026 | AC02, AC03, AC06, AC07, AC08, AC11 | 사전 의도·배정 목표의 독립 분모. works 수락/종료 상태와 정확 증거를 as-of join; 미수락·보류·이탈·결측 제외 금지, 미수락에 실행 결과 생성 금지. M026 종료된 수락만. |
| EV06 후속 성과·사용자 경제성 | SV-M-027, SV-M-028, SV-M-029, SV-M-030, SV-M-069, SV-M-070, SV-M-071 | AC11 | 실제 의도/후속 이용 기회·비용·구매 및 의향 자료의 별도 연구; ST06 동의 필요, ST05 HOLD. 사업성·사용자 비용과 공급자 비용 구별. 제품 gate로 강제하지 않음. |
| EV07 지원·기능·정보·자료의 정확성 | SV-M-031, SV-M-032, SV-M-033, SV-M-034, SV-M-035 | AC01, AC03, AC04, AC05, AC07, AC10 | 고정 규칙·fixture 정답·자료 hash/rights·스토리/flow, API/UI/독립 저장·payload 확인. 기능 조사 근거와 실제 허용/실행 분리; 준비값·원본·단위 비교. |
| EV08 저장·대상·승인·권한 및 정확 효과 | SV-M-036, SV-M-037, SV-M-038, SV-M-039, SV-M-040, SV-M-041 | AC03, AC06, AC07, AC08, AC09 | 정확 before/after·소유·binding/gen·고정 승인/적용값·independent mock effect ledger/readback; 현재 UI/receipt만으로 증명 불가. PG/actual effect 미검증. |
| EV09 멱등·불명·오류·일괄 경계 | SV-M-042, SV-M-043, SV-M-044, SV-M-045, SV-M-046, SV-M-059 | AC01, AC02, AC03, AC06, AC07, AC08, AC09 | 응답 유실/경합/오류 주입, 독립 effect counter, 종료·부분 성공·fence; 결과 표시 및 재실행 0, 정확 EP; 독립 목표 근거 없으면 계속 HOLD. |
| EV10 격리·인증·개인정보·자료 권리 | SV-M-047, SV-M-048, SV-M-049, SV-M-050, SV-M-051 | AC02, AC05, AC07, AC08, AC09, AC10 | 합성 owner·세대·비밀 canary, 권리/전달·저장·로그/프레임 부정검사 및 OS/egress/폐기 확인. 제품 history로 자기 검증 금지; 실제 보안·동의 미검증. |
| EV11 내부 관리 종료·외부 삭제 | SV-M-052, SV-M-053 | AC03, AC06, AC07, AC08, AC09, AC10, AC11 | 정확 영향·before/after·실제 외부 삭제 proof vs 내부 관리 종료/연결 해제/폐기. 권한 상실 즉시 차단. 이전 evidence 보존/법적 파기 확인 별도. |
| EV12 현재 실행 제한 | SV-M-054 | AC02, AC03, AC07, AC08, AC09 | 독립 mock network/allowlist and actual route denial audit, P2 inactive. 허용 미확인은 HOLD; 현 금지 조건 위반은 UNMET/보호. 제품 및 실제 접근 실행 금지 유지. |
| EV13 내부 지연·자원·처리 결과·가용성 | SV-M-055, SV-M-056, SV-M-057, SV-M-058 | AC02, AC03, AC05, AC07, AC08, AC09, AC11 | 독립 요청/예정 probe 분모, monotonic duration, 내부/외부/사용자 대기 분리, 자원 단위; expected rejection 별도, missing/timeout/unknown 보전. 가용성 예정 probe/운영 활성 미승인. |
| EV14 구조·확장·회귀 | SV-M-060, SV-M-061, SV-M-062, SV-M-063 | AC03, AC04, AC05, AC07, AC08, AC09, AC11 | 고정 설계/코드/fixture/contract와 독립 assertion·diff·변경 인시·회귀. 제품 운영 DB에 repo log 전량 복제 금지. 실제 provider 검증과 논리 참조 구별. |
| EV15 관측 및 운영 사건 | SV-M-064, SV-M-065, SV-M-066 | AC02, AC03, AC06, AC07, AC08, AC11 | 독립 기회 및 필요 증거 목록; 참조 범위/환경/revision·누락·충돌; incident 실제 사실/영향/조치/남은 위험·재검증 분리. EP 정상 처리에 별도 운영 호출 없음. |
| EV16 공급자 총원가·정확 완료당 비용 | SV-M-067, SV-M-068 | AC05, AC07, AC08, AC09, AC10, AC11 | 전체 시도 비용(실패/보류 포함 실제 발생비용), 단가/배부 revision 및 실제 청구·추정 구별; 독립 정확 완료 목표 분모. 0이면 null; 누락 원가를 0으로 처리 금지. |
정형 원장은 71개 metric마다 원래 ID/revision·기준·role·stage·scenario·증거 정의와 source group/기존 record kind/AC 연결. 30 필수 조건의 의미와 적용 강도 변경 없음. 실제 기대 assertion과 기회별 증거는 승인된 case manifest에서 별도 검증.

## 3. 핵심 측정과 데이터 사용
- **순 업무 부담(SV-M-006):** 기존 방식 A와 서비스 C, 필요 시 실제 대안 B1/B2, 개선 D. 같은 참가자/목표/초기 정보/권한/종료·후속 창/조건을 사전 고정. 능동 작업과 구속 대기의 합(중첩 구간 중복 제외), 동일 정의의 후속 부담 포함. 자유 대기 및 전체 경과 별도. 동등 완료 쌍의 delta=B_A−B_C, ratio=delta/B_A(B_A>0). 모든 시도/실패/이탈과 전체 목표 성과 같이 보고. 서버 API 호출·poll 수/latency로 사용자 작업시간이나 편의성 추정 금지. 실제 사용 평가 및 동의 전 수집 없음.
- **업무 목표(SV-M-025/026):** 전체 의도/배정 opportunity와 적격/수락/종료/보류/이탈/결측 독립. 전체 목표 결과와 종료 수락 목표 결과의 분모 구별. 독립 evidence가 정확한 CONFIRMED만 성공; FAILED/UNKNOWN/NOT_REACHED 유지. 미수락에 실행 결과를 만들지 않는다. 빈 분모·누락·중복·다른 환경 증거는 정상 처리 아님.
- **편의성:** 중립 인터뷰/행동과 오류, 실제 이해 teach-back, 반대 사례/해석 불일치. V0.2.1 M023 rev2의 세 저장본·저장/조회 구분 포함. 정량 방향과 정성 근거 독립, 목표 미정/충분성 부족 시 가치 충족 주장 금지.
- **내부 품질:** 독립 INTAKE/예정 OPPORTUNITY 기준 요청·단계별 monotonic duration; 내부/사용자/외부 대기 분리, 오류/timeout/unknown/missing/정상 거절 구별. p50/p95 등의 분포는 유효 n 및 누락과 함께. availability probe/기간/임계치/오류 예산 미승인. 안전 위반에 오류 예산 적용 금지.
- **공급 원가:** 전체 시도 원가(실패 포함)/정확 완료 목표 수. 단가/배부 revision, 추정/청구 구별. 분모 0 null, 누락 원가 0 처리 금지. 고정 목표값 없으며 승인 전 SLO·알림 없음.

## 4. 기존 저장 구조 활용
| 계약 | 저장/참조 | 활용 기준 | 남은 검증 |
|---|---|---|---|
| STV01 독립 평가·기회 manifest | history OPPORTUNITY + correlation.opportunity_id / manifest_id; evaluation harness external approved artifact | 고정 목적/단계/범위/기회/목표/기대 assertion·증거 목록, build/fixture/profile/instrument revision 및 검토자. 독립 기준 manifest에서 생성, 결과 존재 여부로 분모 생성 금지. 제품에 도달하지 않은 배정도 평가 저장소에 존재; 원시 사용자 자료는 승인 저장소만. | 현 history.manifest_id는 참조만; 실제 manifest 조회/권한·보존·schema 및 평가 실행 도구 미확정. 신규 DB table/API 기본 없음. |
| STV02 요청·응답·수락·효과 | history INTAKE/RESPONSE/COMMAND/ACCEPTANCE/ATTEMPT/EFFECT/QUERY/OBSERVATION/JUDGMENT + works/command_records | occurrence_id(실제 호출)와 request key(논리 명령), goal/opportunity/attempt/effect 독립. 정확 join과 중복/누락/환경·build 차이 검증. API 응답 전달 != 업무 성공. H8 저장 GET polling은 외부 조회·사용자 직접 확인 행동 아님. | 정확 occurrence→opportunity/goal/attempt mapping, per-goal admission, source.environment 및 qualification DC05 필요; v0.6 anchor 이관 HOLD. |
| STV03 정량 계측 | history MEASUREMENT, RESPONSE.duration_ms, ATTEMPT.duration_ms; correlation.opportunity_id/manifest_id | metric_ref exact versioned SV ref (e.g. SV-M-055@1); source.component/revision + manifest instrument/build/environment; existing facts decimal unit/state, duration_kind, rate/allocation refs; no numeric value on missing/not applicable/conflict. monotonic process duration, exact boundary/role and window fixed in manifest. derive aggregate from raw accepted observations, no extra materialized aggregate default. Existing RESPONSE/ATTEMPT reused if exact; do not duplicate. | legacy plain metric_ref must be resolved to exact revision; source.environment per DC05; observation interval/monotonic clock continuity and unit checks, independent cost/availability manifest required; if insufficient leave missing. User intervals and qualitative raw data not stored here. |
| STV04 연결·자료·정리·반영 | history BINDING/ACCESS/IDENTITY/CONSENT/MUTATION/CLEANUP/RETENTION, v0.6 current facts and proof_ids | same-transaction minimal APPLY_OBSERVATION proof anchor, precise relation/generation/current or historical scope, right and cleanup evidence. No repeated metadata per APPLIED fact or entire old lesson. | 실제 독립 proof source, v0.6 migration/PG concurrency/retention and rights validation pending. |
| STV05 운영 사건과 조치 | history ERROR/INCIDENT/ACTION/CLEANUP/RETENTION + correlation.incident_id/prior_record_id + proof_ids | INCIDENT append state/reason/classification/versioned policy; exact impact scope and refs across records, ACTION requested/done/failed/unknown and proof; resolution/reverification referenced, exact close time from verified resolution event. If safety action occurred record independently of incident categorization. Ordinary EP error does not force incident. No duplicate incident table, no new admin route. | INCIDENT current facts schema lacks structured cross-scope impact/remaining risk/reopen decision. Reuse linked exact scope ACTION/error/proof events where sufficient; define bounded typed delta only if query/retention test proves insufficiency. No automatic reopen or alerts. |
| STV06 사용자 연구·정성 근거·판정 | pinned SV experiment/intake/observation/interpretation/assessment record_contract in approved test/research artifact | consented pseudonym, arm/order/context, independent observed intervals/action types, teach-back answer and qualitative coding incl disagreement/counterevidence, target/criterion/metric/reviewer/revision. Keep source restricted, publish only synthetic/nonidentifying summaries. Do not put user research raw text/video, secret, or complete personal history into history. External evaluation artifact is not new production storage service. | participant consent/scope/retention/instrument, pilot and approved storage not yet chosen; no new collection. |
기존 `history`의 `source,scope,correlation,facts,proof_ids,retention_*` 활용. 9개 테이블 후보·3종 저장본 그대로. 신규 평가 전용 테이블/운영 API/수집 서비스·관리자 화면 기본 불필요. 예를 들어 MEASUREMENT의 metric_ref를 exact versioned reference로 해석하는 후보: `SV-M-055@1`, `state:OBSERVED,unit:ms,value_decimal:"120",duration_kind:INTERNAL`(합성 예시). correlation.opportunity_id/manifest_id, source/revision/env 및 proof 참조는 정확 독립 기회와 대조. 이 숫자는 측정값/목표 아님. 평가 harness의 source 정본/필요 증거만 연결; 실제 schema/수집 경계 미검증. 이전 관측/판정 및 원본 증거를 덮어쓰지 않음.
- 동일 사건의 업무 결과·오류·조치·정리·재검증은 상호 관련되나 동일 사실 아님. 업무 기록 자체에 모든 세부 사고 기록을 반영하지 않고 안전/업무 상태/판정에 필요한 내용만 기존 규칙에 연결.
- 실제 원시 사용자 연구·비밀/인증 데이터·화면 녹화·민감 로그는 제품 DB/GitHub에 추가 저장하지 않음. 동의된 제한 저장소와 보존·폐기 정책은 별도 승인. 현행 mock/actual 제한 유지.

## 5. 목표 및 운영
| 목표 후보 | 기준 | 활성 |
|---|---|---|
| SV-G-006 순 구속 업무 부담 비교 | SV-C-038 / SV-M-006 | 미정·비활성 |
| SV-G-025 전체 사용자 목표 코호트 결과 | SV-C-039 / SV-M-025 | 미정·비활성 |
| SV-G-055 내부 응답 및 처리 지연 | SV-C-043 / SV-M-055 | 미정·비활성 |
| SV-G-057 내부 처리 결과 분포 | SV-C-043 / SV-M-057 | 미정·비활성 |
| SV-G-058 가용성 관측 | SV-C-043 / SV-M-058 | 미정·비활성 |
| SV-G-068 완료 목표당 비용 | SV-C-044 / SV-M-068 | 미정·비활성 |
실측 기준선, 비교/표본/대상·시간창·분모, 목표 근거 확보 후 **필요한 목표만 사전 승인**. 내부 SLO 후보는 055/057/058뿐. 나머지 목표/정성은 비교·서비스 개선에 활용, 기본 실시간 경보 아님.

| 기존 대응 | 적용 | 책임 연결 |
|---|---|---|
| SV-O-001 즉시 보호 | 확인된 금지 조건 위반 또는 실제 안전·권한 상실/위험한 잘못된 효과. 일반 집계 목표나 추가 표본을 기다리지 않는다. | AC03, AC07, AC08, AC09, AC11 |
| SV-O-002 안전 보류 | 권한·대상·지원·승인·실행 효과·폐기 등 안전한 접근/쓰기에 필요한 근거가 불명확하거나 잠재 위험이 있다. 위반 확인과 구별. | AC03, AC06, AC07, AC08, AC11 |
| SV-O-003 서비스 회복 | 안전 위반/잠재 위험은 아닌 기능 실패·정합성/처리 장애·관측 장애·품질 저하 중 기존 오류 대응으로 해결되지 않거나 반복되어 서비스 차원 대응이 필요한 경우. 승인된 품질 목표 미달은 지정 범위·표본·기간 및 근거를 만족할 때만 판정. | AC03, AC07, AC11 |
| SV-O-004 서비스 개선 | 업무 부담·목적 달성·편의성의 역효과/불충분한 개선, 비용·유지보수 부담, 사용자 의견, 일반 품질 개선 기회. 목표값 미정 시 관측 방향/사실만 보고. 기획/사업 가설 결과는 별도 판단. | AC01, AC03, AC11 |
확인된 실제 위험/권한 상실 즉시 보호 → 잠재 위험/필수 안전 근거 부족 정확 범위 보류 → 미해결 서비스 장애 회복 → 개선. 기존 EP 정상 처리가 충분하면 추가 운영 사건/관리자 조치 불필요. SV 대응 분류는 기존 안전 권한을 대체하지 않고, 실제 SV 운영/자동 알림은 비활성. H05 채널·수신자·권한/임계치/주기/보존·재통지 및 실제 운영 승인 전 활성 금지. 업무 종료 후 재실행/자동 재개 금지, 운영 경로 정상화는 검증 및 별도 권한 승인. 정확 독립성이 확인되지 않은 일괄 계속은 HOLD.

## 6. 시나리오/기존 시험 연결
| SV 시나리오 | UI | 시스템 데이터 흐름 | 범위 |
|---|---|---|---|
| SV-T-001 크몽 최초 등록 | UI05, UI07 | AF02, AF03, AF04, AF05 | PL01; initial submit goal; no real activation |
| SV-T-002 동일 레슨 추가 채널 등록 | UI03, UI05, UI07 | AF02, AF03, AF04, AF05 | same lesson additional verified target/platform |
| SV-T-003 다중 플랫폼 일괄 등록 | UI05, UI06, UI07 | AF02, AF04, AF05 | independent goals, grouping/partial admission |
| SV-T-004 내부 수정과 외부 정보 변경 | UI03, UI04, UI05, UI07 | AF01, AF02, AF04, AF05 | exact internal latest vs external change |
| SV-T-005 기존 공고 갱신 | UI05, UI07 | AF04, AF05 | BUMP same item; actual semantic HOLD |
| SV-T-006 요청 기반 조회 | UI03, UI05, UI07 | AF02, AF04, AF05 | explicit read only; stored GET distinct |
| SV-T-007 오류·불명·부분 성공 대응 | UI04, UI05, UI07 | AF01, AF04, AF05, AF06 | unknown/partial/error and exact followup |
| SV-T-008 외부 삭제 | UI03, UI05, UI07 | AF04, AF05, AF06 | external deletion and exact effect proof |
| SV-T-009 내부 관리 종료 및 삭제 | UI03, UI08 | AF01, AF06 | internal retirement/link/cleanup |
| SV-T-010 내부 정보 관리 및 재사용 | UI02, UI03, UI04 | AF01, AF02 | three copies/save/reuse/teach-back |
| SV-T-011 현재 실행 경계 및 P2 비활성 | UI05, UI07 | AF03, AF04, AF06 | mock-only and no P2 |
| SV-T-012 7개 구조 표현 및 확장 | 연구/검증 | AF02, AF04, AF05 | design/contract/7 platform coverage, not support verification |
| SV-T-013 자체 서비스 성능·관측·운영 대응 | 연구/검증 | AF01, AF04, AF05, AF06 | internal performance/evidence/operations; approved scope |
| SV-T-014 자체 계정 및 접근 관리 | UI01, UI08 | AF01, AF03, AF06 | own auth and access boundary |
| SV-T-015 사용자 문제 및 대안 조사 | 연구/검증 | 제품 흐름 아님 | consented research only |
| SV-T-016 실제 후속 이용·채널·지불/비용 연구 | 연구/검증 | 제품 흐름 아님 | future actual/business research distinct |
| SV-T-017 미래 조건부 자동 조회·신청 조회 | 연구/검증 | 제품 흐름 아님 | inactive future candidate, no authenticated monitoring |
| SV-T-018 최초 프로필·직접 절차 가이드 | UI05, UI07 | AF02, AF03, AF04, AF05 | conditional first profile/direct guide, actual HOLD |
공통 22개 제품 gate 및 원래 SV 매핑 고정; 실제 동일 후보의 모든 required assertion + 충분한 증거 필요. 설계 검사나 독립 모형 PASS는 제품 gate 증거 아님. 기존 0/22 기준 기록 변경 없음. 부분 기술 검증은 명시 범위만. 실제 SV 평가 단계/목적/manifest/필수 증거/동의/목표는 V0.3.1 적용. 평가 정의와 source revision 변경을 별도 기록.

## 7. 검증
- 원본 구조 대조 8/8; 선택 구조·논리 모형 48/48. 실제 고정 SV V0.3.1 함수(`scopeVerdict/claimVerdict/ops` 및 helper)를 추출해 가상 입력에 실행. 별도 cohort/시간 구간/원가 모형: 누락/중복/환경/대상, 전체 vs 종료 분모, 중복 시간/자유 대기, 동등성·분모 0, 실패 비용; 기존 판정 함수의 설계/제품/가치/운영 경계, 필수 위반 비상쇄, 미승인 목표, 보호 우선. 기존 SV 검증 수와 합산하지 않음. 
- [정형 연결 원장](r01-independent-operations-evaluation-v01.json) · [검증 결과](r01-independent-operations-evaluation-v01-results.json) · [재현 코드](r01-independent-operations-evaluation-v01-check.cjs). V8에서 실행, 재현 코드는 원본 순수 함수 테스트용 복사이며 새 정책 정본 아님. Node/공식 CI 미실행. 정확 qualification/scope/manifest의 진실성은 별도 검증.
- 신규 정책/수치 목표/테이블/인프라 채택 없음. 71개 연결은 관측 가능 후보 및 필요 근거 분류이지 실제 측정·assertion 전수 검증 아님. 실제 UI/사용자/운영·보안·PG·HTTP·부하·이관·제품 gate/팀 ACK 미실행. H01~H07 및 실제 34개 외부 목표 HOLD, P2 비활성. 기존 서비스 기준 브랜치, main/팀원/제품/TASK/PR 미변경.
- 다음: 독립 설계 전체 정합성 검증. 현행 common/SV/DB/API/UI/architecture 간 실제 의미·경로·데이터 수용, UG01~08 및 기존 wire 차이·v0.6 통합 물리 사전/SQL/validator 및 실행 가능한 테스트 범위 보완. 평가 manifest/기회·증거/참조 보존, 부하·retention·이관은 물리 검증에서 확인. 실제 평가 SV-W09는 별도 승인 범위에서만.
