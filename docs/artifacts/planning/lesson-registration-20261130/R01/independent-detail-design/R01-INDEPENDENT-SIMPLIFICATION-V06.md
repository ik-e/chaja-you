# R01 독립 상세 설계 보완 v0.6 — 기존 결정 재적용 및 최소 구조 (2026-12-01)
상태: downstream 독립 설계의 유효 보완 후보. 공통 기준선/기존 승인/팀 원본/제품 미변경. 이전 34df220ba6b288bf6007d89cdbbbefd0fe027e98의 v0.4/v0.5, 서비스 v0.2, 외부 연동 v0.1 검증은 그 범위에서 보존.

## 1. 판단 기준
새 결정 요청은 (1) 기존 의도/정책으로 도출 불가 (2) 조사·의미/기술 검증으로 해소 불가 (3) 복수 유효 대안 (4) 가치·범위·UX·위험·주요 자원 차이가 모두 충족할 때만. 나머지는 기존 결정 적용/상세 설계/조사 검증/IF 조율. D-A01은 구현 가능성 근거 확보 후 제품 범위 판단. 지금 새로운 정책 결정 요청 없음.
| ID | 기존 후보 | 분류 | 적용 |
|---|---|---|---|
| S01 | D-A01 | PRODUCT_SCOPE_LATER | 공통 34개 설계 추적 유지; 실제 지원/허용/구현 가능성 및 MVP 우선순위 검증 뒤 별도 제품 범위 판단 |
| S02 | D-A02 | EXISTING_DECISION_AND_IF | D10/C04 실제 적용값·정확 범위·권한/규칙 영향 기준 적용; 수락 이후 불변; 기존 H4/H5 wire pair 유지, 정확 계약 차이만 IF 검토 |
| S03 | D-A03 | EXISTING_DECISION_APPLIED | D09/D12 연결된 대상별 현재 확인 정보만 저장; 관측 이력·확인 시점·순서·근거는 history; 별도 필드 관리 생애주기·버전 금지 |
| S04 | D-A04 | EXISTING_CONDITIONAL_POLICY | C05/C08 H06 무변경 판단 조건 유지. 상태 충족/행위 발생 구별, actual activation HOLD |
| S05 | D-A05 | EXISTING_POLICY | 직접 안내를 대행과 같은 업무의 대체 지원으로 구별. 정확 검증된 절차/결과 관측; 미수락 안내와 수락 효과 분리, 안내 자체 성공 집계 금지 |
| S06 | D-A06 | EXISTING_POLICY | 업무 목적/영향/필수 확인 범위만 관측, 추가 조회는 명시 요청, H8 persisted GET only; 인증 모니터링 금지 |
| S07 | D-A07 | DETAIL_IF_COORDINATION | 내부 물리 구조 때문에 wire 변경 금지; 기존 의미를 보존할 수 없는 RegisteredTarget/FAILED 등의 정확 차이만 API에서 비교·직접 합의 |

## 2. 전체 최소화 검토
| ID | 영역 | 판단 | 처리 | 남은 검증 |
|---|---|---|---|---|
| M01 | 반영본 | CHANGE | last_confirmed wrapper, last_observation pointer 및 per-field evidence_id/confirmed_at/order_ref는 history에서 파생. APPLIED 값·명시 부재만 유지. v0.5 applied_target.binding_ref 삭제; binding_token은 기존 연결 정본 및 history scope에만. | 필드별 최신 적용 근거 검색/보존·원자성 확인 필요 |
| M02 | 준비/승인 정보 | REUSE_AND_BOUND | I2 native canonical 또는 불변 참조 하나; apply_values 의미 projection, 미리보기/전체 레슨 복제 금지. 준비 중은 재개/오류 보호에 필요한 범위만; 수락 근거 정확 고정. | 기존 SourceView 및 정확 I2 wire 이관 검증 필요 |
| M03 | 목표별 수락 및 legacy identity | RETAIN | per-goal admission과 기존 registration/job identity는 독립 수락/기존 API 복구에 필요. work parent accepted_at은 first accepted_at 파생 가능; 기존 물리 후보 유지, 새 권위 값으로 사용 금지. aggregate count/step UI를 별도 정본으로 중복 저장 금지. | wire/DB 변경은 API 상세 결정 |
| M04 | 계정·대상 연결 | RETAIN | 현재 연결 정본 external_targets.lesson_id 또는 shared_target_links만; APPLIED에서 연결 상태/토큰/검증 참조 중복 금지. 역사 binding 근거 기존 history. 같은 공유 대상 레슨별 정보 독립. | 역사적 token/범위 자격 확인 필수 |
| M05 | 외부 효과 및 권한 | RETAIN_NEEDED | goal/effect/attempt/claim/lease/permission 개념은 혼동 방지·멱등·보안용; 새 table/service 강제 금지. existing H6 grant 및 비밀 메모리, claims/permission/current guard만 필요한 저장; evidence history. | 실제 PG 경합/런타임 검증 |
| M06 | 운영 기록·조회 모델 | REUSE_AND_BOUND | 원 사건/판정 기록 보존; 최신 상태/뷰·집계는 필요한 정본에서 파생. 근거 자격·환경·범위는 독립 검증에 필요한 경우 history에만 저장, raw 로그/비밀/전체 본문 복제 금지. | 보존/권리/비용/실측 미확정 |
| M07 | 자료/규칙/직접 안내 | REUSE_AND_BOUND | 자료 참조/권리와 고정 profile registry 재사용. 별도 rule DB, 강사 원본, direct guidance 서비스, 추가 논리 저장본 금지. 준비값·안내 결과 재생성 가능 시 저장 안 함. | native 규칙 및 실제 support/allowance HOLD |
| M08 | 삭제·정리 | RETAIN_NEEDED | 삭제 영향/권한 상실/실제 폐기/참조 보호는 독립 의미. 기존 deletion_gate/cleanup/history 활용; 별도 recycle bin/full snapshot 금지. 저장 이력 삭제는 증거 보호 및 법적 기준 이후. | H04/PG/법적 검증 대기 |

## 3. 반영본의 실제 보완
기존 D09/D12: 레슨별 연결된 외부 등록물의 현재 확인 정보. 필드별 별도 객체 생애주기, 별도 버전, 확인 이력·상태·근거의 중복 저장 불필요.
기존 nested `facts[path][field].last_confirmed.{verdict,value,evidence_id,confirmed_at,order_ref}` + 선택 `last_observation` → `facts[path][field].{verdict,value}`만. 확인된 부재는 ABSENT, 미확인은 키 없음 또는 기존 확인값 유지. 조회 결과의 UNKNOWN/NOT_APPLICABLE/ERROR는 history/업무 결과; APPLIED에는 쓰지 않는다. 0/false와 명시 부재를 구별. 타입/값 범위는 기존 검증된 observation catalog를 계속 적용. path와 field 구별은 정확한 관측 범위를 위한 것으로 독립 관리 단위가 아니다.

```json
{
  "targets": {
    "00000000-0000-4000-8000-000000000005": {
      "facts": {
        "/listing/title": {
          "obs.title": {
            "verdict": "PRESENT",
            "value": "보컬 레슨"
          }
        }
      }
    }
  }
}
```

연결 정본은 개별 대상 external_targets.lesson_id/binding_token 또는 공유 관계 lessons.shared_target_links. APPLIED에 별도 binding_ref/token 반복 없음. 관측 당시 관계 토큰은 필요한 history.scope에만 남긴다. 정확 scope·시도·source/env·적격 proof는 DC05 및 EX06/07을 그대로 적용.
- 원래 관측 기록/조회 실패/판정/연결 이력을 삭제하지 않는다. 기존 history MUTATION(APPLY_OBSERVATION) 사건의 proof_ids로 정확 적용에 사용한 관측 및 연결 근거를 연결한다. 별도 테이블/새 이벤트 종류/전체 레슨 버전/두 번째 APPLIED 저장 없음. 같은 값의 새로운 적격 확인은 값 복제를 하지 않고 필요한 확인 anchor만 보전. 단순 미적용 관측을 적용 완료 근거로 삼지 않음.
- 적용 트랜잭션: 기존 정확 연결·소유/환경/범위·현재 세대·적격 관측을 검증. 현재값과 이전 적용 완료 근거를 정확 path+field+binding으로 조회하여 선후 검증. timestamp 또는 arrival order 단독 비교 금지. 더 오래됨/불명/분쟁/anchor 부족 → 갱신 금지. 해당 필드 범위의 값 patch 및 적용 MUTATION/증거 참조를 같은 commit으로 기록; 실패 시 둘 모두 rollback. 연결 해제 시 해당 current target 제거, 과거 증거 보호, 새 연결 token으로 이전 값 자동 복원 금지. 다른 본/대상/레슨 값은 유지.
- 현재 반영값의 마지막 확정 시점/근거/최근 조회 실패는 정확 history 관계로 조회. 혼합 확인 정보의 단일 registration_id/lesson_revision/confirmed_at 투영은 여전히 불가능할 수 있음. API 계약을 위해 반영본에 필드별 version을 다시 추가하지 않음.
- 기존 record_scope에 필요한 binding_token만 추가 후보. history 기존 표를 이용. 정확 anchor와 필요한 proof chain은 사용 중 보존 및 파기 전 참조 검증; 불필요한 원문·비밀·전체 기록 복제 금지. 기존 owner/time index로 부족하면 조건부 expression index를 검토(원장에 후보). 추가 조회 비용·행 경합/성능 실측 필요. retention/법적 정책 HOLD.
- 현재 v0.4 fixture의 관측 record와 value ref는 있으나 당시 BINDING 및 APPLIED 원자적 적용 사건이 없다. 현재 연결만 근거로 과거 사실을 만들어 내면 안 된다. 따라서 기존 fixture의 v0.6 무손실 변환은 HOLD. 이전 원본 보전, 실제 이관 시 적격 증거·anchor 검증/미확정 범위 격리 후에만 적용. 삭제/부재/성공을 추정하지 않는다. 모의 신규 긍정 사례는 synthetic binding/qualification/application 입력.

## 4. 변경 적용 범위와 검증
[정형 유효 보완 원장](r01-independent-baseline-v06.json)에 APPLIED의 JSONB 필드 정의(타입·필수·범위·sample·변경), history scope/MUTATION 계약, 기존 v0.5의 두 DC06 추가 후보 철회, TX04A/SP10/I-021, EX06/EX07, TC08 적용 우선순위를 지정. 9개 관계/DDL 컬럼은 유지. 기존 정본 파일과 검증을 소급 변경하지 않고 README에서 v0.6 우선 적용을 명시. API 이후 최종 물리 사전/스키마 및 통합 validator 합성 필요.
- 구조 검사 4/4.
- 선택 반영 처리/증거 참조 모형 41/41. 부분 갱신, 0/false/부재, 늦은/충돌 관측, 동일 값 확인, 연결 해제/재연결, 다른 레슨/대상, rollback 모형, 현재값-근거 누락/불일치, 기존 fixture guard 및 이관 HOLD. 기존 691/42/457 등과 합산하지 않음.
- [결과](r01-v06-simplification-results.json) · [재현 코드](r01-v06-simplification-check.cjs). 실제 Node 명령이 아니라 동일 JS 로직을 V8에서 실행. 선택 모형의 MUTATION 관측 데이터는 proof_ids 조인 대용이며 실제 DB에 복제할 payload가 아님. 선후 비교 숫자는 synthetic verified ordering; native 순서 증명 아님. 명시 proof qualification flag는 synthetic precondition. 원래 17 fixture 반례 전체 재실행, 실제 PG/lock/load/retention/migration/HTTP/UI/provider/IF ACK 미수행.
- 전체 최소화는 8개 주요 구조 경계의 의미 검토이며 모든 349 동작 또는 363 기존 속성 전수 중복 검증 아님. 기존 데이터 계약 v0.5의 다른 후보는 실제 필요성·파생 여부를 API/최종 물리 설계에서 다시 확인. 실제 외부 업무 34개 HOLD.
- 다음: 독립 API 설계; existing H1~H9/I1~I5와 정확 상태/응답 투영, 기존 H4/H5/RegisteredTarget/FAILED 조율. 추가 정책 판단 조건 미충족 시 자체 설계·검증. 공통/main/팀원 원본/TASK/PR 미변경.
