# R01 발견 결함 최소 보완안 (고정 기준선 유지)

기준 `8d9c667bc293058574bb0aa99f102aa0408d56e4`; **PROPOSED / NOT_APPLIED**. 팀 의견 종합 전 활성 파일 미수정.

| ID | 제안 | 상태 |
|---|---|---|
| RB-R01-004 | Store_goal_selection의 READ anyOf에 STATUS+prior_query_ref를 추가. 기존 exact gateway guards 그대로. | JSON patch + 합성 검증 완료, 반영 대기 |
| RB-R01-005 | GoalCounts 조건을 GoalSummary와 동일하게 조정; 필드/경로 변경 없음. 정확 산술과 전체 모집단은 gateway. | JSON patch + 합성 검증 완료, 반영 대기 |
| RB-R01-006 | 기존 accepted_at으로 수락 집합이 고정되었음을 projection에 일관되게 반영. 기존 work에 남은 미수락 목표의 변경/재수락 불가; live basis와 가능 CTA 억제, 명시 새 업무 선택. | 팀 IF-01/02/03 확인 필요 |
| RB-R01-007 | UI-08 문구를 '수락 0이면 완료 아님; 실제 PREPARING/보류/준비 ENDED를 구분하고 미수락 결과 없음'으로 정정. | 문구 제안 완료, R04 확인 대기 |

[적용 전 patch와 16개 회귀 fixture](R01-REPAIR-PROPOSAL.json). 기존 blob 검증 test 포함. patch는 파일을 직접 바꾸지 않으며 반영 전 대상 SHA 및 영향 계약 재검토. 합성 JS 평가기에서 before/after 기대값 16/16 일치(32개 판정), 공식 전체 JSON Schema/제품 시험 아님.

## RB-R01-006 최소 계약 (추가 구조 없이 우선)
1. W05 전체/goal_id 필터에 관계없이 exact work의 non-null accepted_at을 사용해 모든 미수락 목표의 current admission eligibility=false, live approval basis 없음, 새 W01 안내(정확 사유). PREPARING은 과거 선택/정리 가능 상태일 수 있으며 새 수락 가능과 동일하지 않다. 기존 W02 end/cleanup만 허용; 권한/retention 보호. W04 재수락 금지. 기존 work-only token/approval/permit 새 업무에 전달 금지.
2. 새 W01은 정확 선택된 목표, 최신본 및 현재 권한/조건의 새 검증. 기존 W05에 표시 가능한 명시 선택 값이 현재 동일 의미·scope 및 권리에서 적합하면 UI에서 사용자가 명시 재사용하고 새 W02 CHANGE/answers와 새 prep_token을 통해 재검증. 기존 명시 LATEST 저장값은 I2에서 재사용. 변환된 값을 raw answer로 역추정하거나 자동 LATEST 저장 금지.
3. Store_preparation.answers의 실제 사용자 명시 보완값을 existing W05 review/provenance만으로 안전하게 재구성할 수 없는 경우, R02/R03/R04가 저장 수명·권한 및 재사용의 필요성에 합의한 뒤 기존 projection의 최소 typed answer candidate를 검토. 새 테이블/새 API/새 필드 기본 추가 아님. 보존되지 않은 값은 사용자에게 명시 부족으로 표시, 자동 사실 추정 금지.
4. 검토 사례: A만 수락 B 미수락, B만 W05 조회→이전 work에서 수락/CHANGE 불가; 새 업무에서 B 동일 의미 답변 명시 선택/재검증→기존 A 불변; 바뀐 target/rights/rule 및 종료된 B의 보존 부재→자동 재사용 차단; 모든 목표 미수락 ENDED→준비 중/성공 미표시. R02/R03/R04 검증 근거 필요.

## 합의 및 영향
004 IF-01/02/08, 005 IF-01/08, 006 IF-01/02/03, 007 IF-01/08. 모든 영향 제공자/소비자 의견 확인 후 일괄 보완; 실제 권한/HOLD/기존 정책 불변. 기존 설계 파일에 수정하지 않음.
