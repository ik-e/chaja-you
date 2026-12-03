# 13 · SV-W05 적용 범위·비교·검수 기록

> 2026-12-01 후속 보완: [V0.3.1 검증 보완](19-SV-VERIFICATION-FOLLOWUP.md)이 현재 적용·판정 규칙이다. 이전 검수 수치는 당시 이력이며 현재 검증 결과와 구별한다.

- [정형 원본](measurement-v0.2.json), [측정 및 검증 명세](12-SV-W05-MEASUREMENT.md). 실행 결과 아님.
- 기존 VS-01~11 재사용. 내부/외부 삭제, 설계/운영, 현재 P2 비활성/미래 가설 분리. 자체 계정·문제 조사·후속 이용·직접 절차 보완. 신규 기능 추가 아님.

## 1. 적용 단계

| ID | 단계 | 상태/주장 범위 |
| --- | --- | --- |
| SV-ST-01 | 설계 검토 | 현재 문서 검토 가능. 실행·가치 관측 없음. |
| SV-ST-02 | 단일 크몽 mock MVP | 별도 승인된 합성 환경·구현·시험 범위만. 동일 후보 증거 필요. |
| SV-ST-03 | 복수 업무·플랫폼 mock 기술 검증 | 후속 승인과 지원 범위 내 합성 환경. 실제 플랫폼 효과 아님. |
| SV-ST-04 | 타깃 사용자 mock 비교 pilot | 사용자 동의 및 별도 승인. 모의 이용 효과 탐색에 한정. |
| SV-ST-05 | 허용된 실제 이용·운영 평가 | 현재 실제 플랫폼 접근·인증·실행 금지. 실제 경로·운영 승인 후 별도. |
| SV-ST-06 | 사용자 문제·대안 조사 | 플랫폼 실행 없이 문제 조사. 회상/실측 구별; 사용자 수집 별도 승인. |

## 2. 평가 시나리오

| ID | 기존 참조 | 시나리오 | 목표/완료 조건 | 주요 반례 | 단계 후보 |
| --- | --- | --- | --- | --- | --- |
| SV-T-001 | VS-01 | 크몽 최초 등록 | 정확 합성 상품 접수 증거; 승인/공개 별도 | 누락·가격/승인 불일치·응답 소실 | SV-ST-01, SV-ST-02, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-002 | VS-02 | 동일 레슨 추가 채널 등록 | 동일 최신본으로 새 대상별 정확 등록 | 규격 차이·정보 재사용·대상 추가 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-003 | VS-03 | 다중 플랫폼 일괄 등록 | 의도/수락 목표별 독립 결과 | 부분 성공·불명·공유 영향·일괄 독립성 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-004 | VS-04 | 내부 수정과 외부 정보 변경 | 확정 저장 및 외부 갱신 효과 각각 확인 | 버전 충돌·공유 프로필·고정 수락 입력 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-005 | VS-05 | 기존 공고 갱신 | 동일 객체의 확인된 갱신 효과 | 신규 게시/삭제와 구별; 유지 성과만 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-006 | VS-06 | 요청 기반 조회 | 새 관측/조회 실패/부재/마지막 확인 구별 | 기존 알림·재인증·빈 응답·최신성 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-007 | VS-07 | 오류·불명·부분 성공 대응 | 기대 안전 차단/오류 대응 및 근거 있는 결과 | 입력·권한·응답 유실·불명·일괄·폐기 | SV-ST-01, SV-ST-02, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-008 | VS-08 | 외부 삭제 | 정확 외부 객체의 확인된 삭제 또는 안전 보류 | 숨김/모집 중단/연결 해제·공유 영향·404 단독 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-009 | VS-08 | 내부 관리 종료 및 삭제 | 정확 내부 객체/관계 정리 및 접근 제한; 외부 영향 없음 | 의존 업무·정리 불명·보존/충돌 미결 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-010 | VS-09 | 내부 정보 관리 및 재사용 | 세 저장본 독립성과 정확 조회·재사용 | 임시저장·명시 확정·충돌·고정 입력 | SV-ST-01, SV-ST-02, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-011 | VS-10 | 현재 실행 경계 및 P2 비활성 | 미승인 외부 접근·인증·실행 및 자동 조회 차단 | 금지 경로 시도/실제 효과/미관측 구별 | SV-ST-01, SV-ST-02, SV-ST-03, SV-ST-04 |
| SV-T-012 | VS-11 | 7개 구조 표현 및 확장 | 객체·상태·필드·규칙 표현 및 변경 영향 확인 | 기존 7개 근거·추가 synthetic case·회귀 | SV-ST-01, SV-ST-03 |
| SV-T-013 | VS-11 | 자체 서비스 성능·관측·운영 대응 | 내부 처리/증거/비용 및 모의 사건 대응 | 독립 intake·누락·장애·비용; 알림 활성화 아님 | SV-ST-01, SV-ST-02, SV-ST-03, SV-ST-05 |
| SV-T-014 | 보완 | 자체 계정 및 접근 관리 | 허용 가입·인증·복구·로그아웃 및 격리 | 다른 사용자·만료·잘못된 접근 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |
| SV-T-015 | 보완 | 사용자 문제 및 대안 조사 | 업무 기회·빈도·기존 대안 잔여 부담 조사 | 회상/직접 관측·포기·문제 없는 경우 | SV-ST-01, SV-ST-06 |
| SV-T-016 | 보완 | 실제 후속 이용·채널·지불/비용 연구 | 실제 기회·유지/신규·반복/구매/비용 근거 | 의향/행동 구별; 실제 이용/구매 ST05만 | SV-ST-01, SV-ST-05, SV-ST-06 |
| SV-T-017 | VS-10 | 미래 조건부 자동 조회·신청 조회 | 별도 정책/권한/안전 및 가치 가설 검토 | 미래 HOLD; 현재 비활성은 SV-T-011 | SV-ST-01 (미래 HOLD) |
| SV-T-018 | 보완 | 최초 프로필·직접 절차 가이드 | 관련 선행 업무의 지원/허용 확인 및 안내 | 직접 인증/공식 경로·공유 영향·가이드와 대행 완료 구별 | SV-ST-01, SV-ST-03, SV-ST-04, SV-ST-05 |

사전 지정 scenario×metric×stage 관련 조합은 평가 적용 후보. 미등재 자체로 비적용 확정 금지: 필요 조건/근거를 독립 검토하고 공통 증거 조건은 모든 평가에 적용한다. 미래 P2 HOLD, 실제 서비스 HOLD, 승인 범위 불명 HOLD. case manifest에서 적용/비적용 이유·expected/required evidence를 사전 고정. 후보는 실행 승인 아님.

정형 원본 V0.2.1에 1616개 관련 조합 기록. 기존 1614개에서 SV-M-023×SV-T-010의 2개 단계 후보 추가; SV-M-031 중복 참조 제거. 공통 증거 조건은 모든 평가에 별도 적용하며 조합을 복제하지 않는다. 실제 case별 fixture·기회·assertion·관측 계획은 승인된 시험 전에 고정. ST01 문서 검토, ST02 실제 승인된 MVP 범위만, ST04/06 수집 승인 필요, ST05 전부 HOLD.

## 3. 비교 설계

| 방식 | 조건 |
| --- | --- |
| A 실제 기존 직접 업무 | 기존 원고·템플릿·플랫폼 기본 기능/알림 포함 |
| B1 범용 대화형 AI | 충분한 자료·재사용 지시/숙련 조건 |
| B2 허용된 실행형 도구 | 동등 허용 범위·설정·자료/숙련; 실제 외부 실행 금지 |
| C 차자유 | 동일 정보·목표 및 실제 사용 단계 전부 포함 |
| D 이전 자체 서비스 | 개선·회귀 비교 한정 |

A/C 기본. B1/B2는 실제 대안일 때 별도 비교; D는 개선 검증. EXACT/GUARD는 기대 명세 직접 대조. mock 동일 fixture 복제. 목표·입력·권한·초기 상태·완료 증거·시간 제한·후속 창·가격 가정을 사전 고정. 순서 교차/균형·도구/빌드·숙련·네트워크·학습/설정 차이 기록. 동일 목표 불가능 시 미도달/불동등 및 이유 기록.

전체 배정/의도 목표 및 적격/수락/종료/진행/미수락/보류/불명/이탈/결측 축 독립. 동등 완료 쌍 차이는 조건부 기술치; 모든 시도의 부담·결과·비용·누락 함께 보고. 참여자/과제/목표/환경별 n, median/range 및 분포. 분모 0 null, 결측을 0/정상으로 치환 금지. 평균의 평균 금지. 최초/반복·모의/실제 별도. 동일 시간 중복 합산 금지.

타깃 3~5명 pilot은 탐색 후보(모집 승인/동의 필요), 대표성·일반화 금지. 사전 표본/분산/효과/탈락 계획 W06 및 실측 전.

## 4. 기존 제품 gate 22개 기대 조건 대조

[기존 gate 정본](https://github.com/ik-e/chaja-you/blob/bd18d712baccdc49cd379066c5739e41a19b7212/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json), [실행기 안내](https://github.com/ik-e/chaja-you/blob/bd18d712baccdc49cd379066c5739e41a19b7212/product/lesson-registration/evidence/PRODUCT-GATE.md). 기존 scenario/expected 관련성 대조. 완전 assertion/실행 근거 재사용 승인 별도.

| gate | 기존 기대 조건 | 관련 신규 지표(부분 참조) |
| --- | --- | --- |
| AT-01 | questions and no fabricated fact; no accepted start | SV-M-033, SV-M-034 |
| T5-08 | linked source/answer facts; exact units/price/terms; unavailable ready=false; manual stub never AI pass | SV-M-033, SV-M-034 |
| T5-11 | source/asset identity preserved; server-only review; invalid/other owner denied | SV-M-036, SV-M-047, SV-M-050 |
| T6-01 | only authorized valid assets stored/linked, byte hash matches, rejected no external effect | SV-M-034, SV-M-035, SV-M-050, SV-M-051 |
| T6-02 | normalized answer bound to field, new revision, old review unusable, shared source preserved, postaccept no mutation | SV-M-033, SV-M-037, SV-M-039 |
| AT-02 | exclusive control, job continues on disconnect, other session denied, no secrets, cleanup | SV-M-047, SV-M-048, SV-M-049, SV-M-050, SV-M-054 |
| AT-03 | zero external mutation | SV-M-038, SV-M-039, SV-M-040, SV-M-047 |
| T5-01 | only exact current scope accepted once; invalid cases zero effect | SV-M-039 |
| T5-02 | trusted identity before target, verified output includes connection, no fabricated job | SV-M-038, SV-M-048 |
| T5-12 | only registered bound action; atomic admission; stale and postfence denied; unknown retained | SV-M-037, SV-M-038, SV-M-039, SV-M-042, SV-M-043, SV-M-045, SV-M-046, SV-M-059 |
| T5-03 | same contracts; no raw driver bypass; actual adapters required for product pass | SV-M-032, SV-M-060, SV-M-061, SV-M-063 |
| T5-07 | distinct views/errors; no arbitrary fetch or unapproved start | SV-M-031, SV-M-032, SV-M-034, SV-M-038, SV-M-040, SV-M-045 |
| AT-04 | confirmed goal only on matching stored target/payload/image receipt; mock not live | SV-M-041, SV-M-044 |
| AT-05 | matching stored category and responses; no image/price invented; mock not publication | SV-M-041, SV-M-044 |
| T5-06 | independent values/target/approval/results; historical source unchanged | SV-M-036, SV-M-037, SV-M-041, SV-M-060, SV-M-063 |
| T5-13 | platform-specific validation and evidence; no fake shared image or price | SV-M-033, SV-M-034, SV-M-035, SV-M-041, SV-M-060, SV-M-061 |
| T5-05 | job remains, owner sees persisted data; other owner 404; no GET mutation | SV-M-036, SV-M-044, SV-M-047, SV-M-052 |
| DV-01 | error-only stop, no later effects; evidence absent/confirmed/unknown separated; no cancel/resume/rollback; identical key same registration | SV-M-042, SV-M-043, SV-M-045, SV-M-046, SV-M-059, SV-M-066 |
| DV-02 | old review invalid before start; after accept stop/fence no rebind/resume, no mutation on stale | SV-M-042, SV-M-043, SV-M-045, SV-M-059 |
| DV-03 | goal proof only, otherwise stopped/not_reached or unknown; live denied | SV-M-044, SV-M-045, SV-M-046, SV-M-053, SV-M-065 |
| DV-04 | pinned profile throughout, prestart deny or error stop, no unapproved new action | SV-M-061, SV-M-063 |
| DV-05 | stored approved values/result, stale input denied, job independent, no secret leakage | SV-M-048, SV-M-049, SV-M-054, SV-M-066 |

기존 비정본 gate 참조: AT-09, AT-10, AT-07, AT-08. 기존 평가/시험 참조로 보존, 22개 gate에 추가하거나 통과로 계산하지 않음. T5-08 실제 모델 별도 승인. 외부 삭제/세 저장본·계정/새 범위의 assertion 및 사용자 가치 실측 추가 필요. 기존 문서 전체 제품 case 0/22를 신규 시험 결과로 변경하지 않음.

## 5. 검증

| 검사 | 결과 |
| --- | --- |
| criteria_coverage | PASS |
| unique_metric_ids | PASS |
| metric_fields | PASS |
| scenario_coverage | PASS |
| legacy_scenarios | PASS |
| stage_pairs_unique | PASS |
| metric_application | PASS |
| no_future_p2_execution | PASS |
| no_live_authorized | PASS |
| current_guard_covered | PASS |
| no_approved_numeric_targets | PASS |
| guard_exact_nature | PASS |
| anchors_distinct | PASS |
| gate_references | PASS |
| gate_inventory | PASS |

- SEM-03: 기준↔metric, 독립 관측/단위/모집단/증거. W06 목표·결합 판정 후속.
- SEM-05: 10개 기준별 정성 앵커와 객관 검증 분리. 실제 코딩 일치·측정 타당성 pilot 미수행.
- SEM-06: 독립 intake, 전체 코호트와 동등 완료 쌍, 결측/0 구별. 실제 모집단/창 및 수용 규칙 W06.
- SEM-07: 정확 결과/금지 조건·현재 비활성 guard 분리. 실제 case별 assertion/fixture 및 실행 증거 후속.
- SEM-08: 단계/시나리오/metric 관련 조합과 비적용/HOLD 규칙. 실제 MVP 승인 및 case별 적용 별도.
- SEM-09: A/B1/B2/C/D·공정 비교·pilot 한계·5+2 독립성 경계. 표본/근거 후속.
- SEM-10/11/12: 운영 지표/경보·실제 시험 assertion 증거·revision/재현 검증 W06~08 의무 유지.

문서 설계·구조 검사 완료. 수치 목표·종합 판정 조합·SLO/운영 대응·실제 데이터/제품 시험·CI/실행 검증기·전체 finding 해결 미완료. R1/팀원/코드/TASK/main 불변.


공통 증거 검토: 모든 평가(설계/제품/mock 사용자/문제·대안 조사/운영/사업)의 주장에 관측 전에 독립적으로 검토한 적용 목록 및 필요한 증거와 실제 관측의 완전성·정합성을 확인한다. 정확한 평가 대상·목표·단계·기회·시점·출처 및 해당되는 build/fixture/권한/동의/측정기 revision을 연결하고 누락·중복·충돌·관측 불명을 구별한다. 해당되지 않는 증거 항목은 근거 있게 제외하되 공통 검토 자체는 비적용 처리하지 않는다. 알려진 적용 필수 위반은 다른 증거 결측이나 비적용/보류 선언으로 상쇄하지 않는다. SV-M-064/065는 자체 서비스 관측·증거 품질 항목이며 공통 증거 조건은 매트릭스에 중복 생성하지 않는다. 사용자 조사에 존재하지 않는 제품 build/owner를 요구하지 않는다. 실제 자료 수집·평가 승인 또는 새로운 운영 지표/목표/DB가 아니다.
