# 04 · 비교 실험 및 의미 평가 절차

- 상태: **v0.1 검토 후보 · R01 승인 전**
- 정본: [protocol.json](protocol.json) · TASK-058 · 2026-11-30
- 이 문서는 위 JSON에서 작성한 사람 검토용 투영이며 승인·실측·구현 지시가 아니다.

## 단계별 주장 가능 범위

| 단계 | 가능 주장 | 근거 | 주장 금지 |
| --- | --- | --- | --- |
| 설계 검토 | 가치/기준/검증 연결 및 반례 대응 | 원장·정적 검사·의미 리뷰 | 제품 실행·실제 가치 |
| 12/8 크몽 mock MVP 후보 | 허용된 모의 환경에서 동일 목표 및 사용자 부담 측정 가능성 | 정확 build/fixture/contract, 독립 결과, 승인 mock 실행 | 실제 접수·복수 플랫폼 가치·실사용자 효과 |
| 복수 플랫폼 mock 및 실사용자 pilot | 동등 모의 목표의 사용자 경험과 비교효과 탐색 | 동의한 타깃 강사·순서 교차·실측 | 실제 플랫폼 효과, 모집/매출 인과 |
| 허용된 실제 운영 평가 | 권한/안전/운영 별도 승인 이후만 실제 목표 및 운영 수준 평가 | 실제 독립 관측·동의·운영 신호 | 현재 활성화 아님 |

## 비교 조건

| 방식 | 조건 |
| --- | --- |
| A 직접 수행 | 기존 원고·사진·익숙한 템플릿 |
| B 범용 AI/브라우저 도구 | 충분한 원본과 재사용 지시, 지원 도구/버전/설정/숙련 기록; 대화형 보조와 실행형 에이전트는 B 하위층 분리 |
| C 차자유 | 동일 원본·규격·시작 상태·허용 조건; 모든 직접 작업 포함 |

**동등성:** 업무 목표/원본/자료/실제 수업 조건/플랫폼·규칙/시작 상태/자격·로그인 조건/완료 증거/시간 제한을 사전 고정. 동일 mock fixture 복제, 수행 순서 교차 또는 균형 배정, 조건별 숙련/초기 설정 기록. 최초 설정 별도 및 반복 비용 포함. 동일 결과에 도달한 쌍의 효과와 모든 시도 결과를 함께 보고. 안전 보류가 정답인 사례는 완료 성공과 따로 평가.

**표본 계획:** 파일럿 제안: 타깃 강사 3~5명으로 측정 절차·코드북 검토, 가능하면 동일 참여자가 A/B/C 조건을 순서 교차; 참여 동의·숙련·업무 특성 기록. 표본수는 추론 목표/분산/효과 크기·모집 가능성으로 재설계, 통계적 일반화 금지. R02 한 명의 회상과 동료 간접 진술은 pilot 대체 불가.

**시간 측정:** 관찰 시작=사전 정의 과제 개시; 종료=정확 목표 확인 또는 기한·포기·안전 보류. 시간축의 능동 작업/구속 대기/자유 대기/관찰 불명은 상호 배타; 초기 설정과 후속 재작업을 구간으로 표시. 구속 여부는 사용자 관찰/확인, 서버 latency로 추정 금지. 종료 뒤 필요한 복구는 사전 정의 후속 창 별도.

**보고:** 모든 배정·의도 목표, 수락·미수락·보류·진행·확인·미확인/미도달, 중도 이탈, 결측 및 중복을 보고. 분모 0 null, 결측 0 대체 금지. 동일 참가자/시나리오 pair별 차이, median/range 및 원자료 n; 평균의 평균/성공만 선택 금지. 모의/실제, 최초/반복, 업무/플랫폼별 분리. 결과가 상충하거나 표본 작으면 탐색/미확인.

## 시나리오

| ID | 업무 | 범위 | 완료 | 반례 | 평가 ID |
| --- | --- | --- | --- | --- | --- |
| VS-01 | 크몽 최초 등록 | P1_MOCK_MVP | 정확한 synthetic 크몽 목표의 접수 증거, 심사 승인·공개와 분리 | 정상 및 누락/승인 불일치/실행 후 불명 | EV-01, EV-02, EV-03, EV-06, EV-08, EV-11, EV-12, EV-13, EV-15, EV-16, EV-17, EV-18, EV-19 |
| VS-02 | 동일 원본 추가 플랫폼 등록 | P1_FUTURE_MOCK | 동일 원본 기반 각 목표의 독립 접수/저장 | 규격 차이와 자료 재사용 | EV-01, EV-02, EV-03, EV-07, EV-12, EV-13, EV-14, EV-15, EV-20 |
| VS-03 | 다중 플랫폼 최초 등록 | P1_FUTURE_MOCK | 의도 목표별 확인/보류/실패 및 부분 성공 | 독립 플랫폼 성공·실패·불명 혼합 | EV-01, EV-02, EV-03, EV-07, EV-10, EV-12, EV-13, EV-15, EV-16, EV-17 |
| VS-04 | 내부 수정 후 기존 외부 정보 변경 | P1_FUTURE_MOCK | 새 확정 버전과 승인된 외부 변경 효과 분리 | 버전 충돌·다른 계정·공유 범위 | EV-01, EV-03, EV-08, EV-12, EV-13, EV-14, EV-15, EV-16, EV-24 |
| VS-05 | 공고 갱신 | P1_FUTURE_MOCK | 허용되는 정확 갱신 효과 확인 | 비지원·제한·지연 반영 | EV-01, EV-03, EV-07, EV-13, EV-15, EV-16 |
| VS-06 | 수동 상태 조회 및 결과 확인 | P1_FUTURE_MOCK | 새 관측/실패/마지막 관측 구별 | 재인증·조회 실패·빈 응답 | EV-04, EV-08, EV-13, EV-17, EV-18, EV-19 |
| VS-07 | 오류 대응 | P1_MOCK | 안전 보류 또는 미발생 근거 기반 대응; 성공 보존 | 통신 단절·효과 불명·부분 성공 | EV-01, EV-05, EV-08, EV-13, EV-15, EV-16, EV-17, EV-19 |
| VS-08 | 정확한 외부 삭제 및 내부 관리 종료 | P1_FUTURE_MOCK | 독립 삭제 효과 또는 안전 보류; 내부 삭제/비공개와 독립 | 공유 프로필·404 단독·다른 대상 | EV-01, EV-08, EV-11, EV-13, EV-15, EV-16, EV-17, EV-21, EV-24 |
| VS-09 | 반복 이용 및 내부 정보 관리 | P1_MOCK | 초안/확정·재조회·정확 재사용 | 최초/반복 분리·기록 보존 | EV-01, EV-02, EV-09, EV-10, EV-14, EV-24 |
| VS-10 | 조건부 상태/신청 조회 | P2_HOLD | 현재 비활성만 검증; 실제 조회/지속 인증 실험 금지 | 별도 권한·보안·동의 승인 전 HOLD | EV-11, EV-18, EV-22 |
| VS-11 | 확장·관측·비용과 품질 운영 | DESIGN_AND_MOCK | 7개 표현 검토 및 계측 누락 검증, 내부 운영만 | 규격 변경·누락 로그·비용 실패 | EV-10, EV-19, EV-20, EV-23, EV-24 |

## 의미 평가

- 업무를 시작하기 전 가장 부담되는 부분과 이유는?
- 직접 수행/AI/차자유 각각에서 실제로 무엇을 직접 해야 했는가?
- 어떤 순간에 계속 화면을 봐야 했는가? 다른 일을 할 수 있었는가?
- 등록하려던 대상·정보·승인·확인된 결과와 아직 모르는 것은?
- 기존 방식으로 돌아가고 싶은 조건과 서비스에서 더 어려웠던 부분은?
- 어떤 업무에서 다시 쓸 것인가? 실제 업무 기회/비용 제약은?
- 이전보다 나아지지 않았거나 위험하다고 느낀 경험은?

작업 직후 각 부담/노력/감독 항목은 1 매우 낮음–5 매우 높음, 만족은 1 매우 불만–5 매우 만족. 이해는 독립 teach-back으로 별도 코딩. 응답 거부/미응답은 별도.

설문은 자체 작성 탐색 문항이며 검증된 심리측정 척도 아님. 합산 금지.

사전/사후 질문 중립화. 관찰 시점·비식별 원문 근거·코드·반대 사례와 평가자 ID 분리. 복수 평가자 독립 코딩 가능한 범위에서 적용, 불일치 표와 합의 근거 보존; 합의 불가 unknown. 작은 표본은 빈도와 사례 제시; 실제 사용자 진술·평가자 추론·행동 관찰 분리. 긍정/부정 질문 균형.

| 정량 | 의미 | 종합 |
| --- | --- | --- |
| 개선 | supported | 필수 품질·동등 완료·근거 충족이면 가치 가설 지지; 승인 목표가 있어야 pass |
| 개선 | not_supported/adverse | 정량 이점과 의미 가치 상충; 원인 조사, 가치 전체 pass 금지 |
| 미개선 | supported | 다른 가치·지표 타당성 재검토; 시간 절감 주장 금지 |
| 미개선 | not_supported/adverse | 가설 반증 또는 개선 필요 |
| unknown | any | 결측/관측 부족, 미확인; 보강 조사 |
| any | unknown | 해석 근거 부족, 미확인; 정량값 자체는 보고 |

## 기록 명세

- experiment: `experiment_id`, `criterion_revision_refs`, `scenario_id`, `environment`, `build_sha`, `contract_digest`, `fixture_digest`, `platform_rule_revision`, `arms`, `ordering`, `preregistered_goals`, `baseline_condition`, `time_limit`, `consent_reference_private`, `observation_window`, `sampling_plan`
- observation: `observation_id`, `experiment_id`, `pseudonymous_participant_id`, `arm`, `goal_ref`, `attempt_ref`, `event_kind`, `start/end_or_timestamp`, `duration_or_value`, `unit`, `source`, `evidence_ref_private_or_sanitized`, `missing_reason`, `environment`, `instrument_version`
- interpretation: `interpretation_id`, `criterion_id/revision`, `observation_refs`, `code`, `meaning_verdict`, `supporting_evidence`, `counterevidence`, `alternative_explanations`, `reviewer`, `disagreement`, `limits`
- evaluation: `evaluation_id`, `criterion_id/revision`, `experiment/run_ref`, `applicability`, `evidence_refs`, `numerator`, `denominator`, `missing_count`, `quantitative_result`, `meaning_result`, `safety_verdict`, `comparability`, `verdict`, `reason`, `reviewer`, `timestamp`, `followup_ref`
- privacy: 공개 저장소에는 합성 또는 집계·비식별 근거만. 참가자 식별/연락처, 수업 원문/사진, 인증값, 외부 계정/URL/비공개 링크/원시 스크린샷은 별도 승인 제한 저장소. 참여 동의·최소수집·철회·보존/폐기 절차 승인 전 실제 사용자 수집 금지. 보존 기간 임의 확정 금지. 런/평가 기록은 기존 docs/artifacts/runs·evaluations 규약 재사용.
