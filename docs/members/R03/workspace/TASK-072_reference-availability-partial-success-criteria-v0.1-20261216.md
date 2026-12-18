# R03 TASK-072 — Reference 사용 가능 여부 및 부분 성공 판정 기준 v0.1

- 작성일: 2026-12-16
- 상태: R03 독립 설계 초안 / R01 정책 방향 반영 / R04·R05 세부 계약 확인 대기
- 기준 설계: TASK-072 Reference 모니터링·업데이트 및 전문 예외 대응 통합 설계 v0.7
- 기준 데이터: main의 Reference V06.3 후보 7종 및 `reference.v06.3.schema.json`
- 적용 원칙: v0.7의 협업 기준과 기존 상태전이 ID를 변경하지 않는다. 이 문서는 판정 의미를 상세화하는 보조 명세이며 DB/API/운영 정책 확정본이 아니다.

## 1. 목적과 범위

본 명세는 플랫폼별 Reference가 특정 업무 목적에서 실제로 사용 가능한지, 일부 업무만 가능한지, 또는 판단할 근거가 부족한지를 일관되게 판정하기 위한 논리 기준을 정의한다.

R01이 전달한 정책 방향을 따른다.

- 테이블 스키마와 Reference 스키마 버전은 통합 관리한다.
- Reference 데이터 버전은 플랫폼별로 독립 관리한다.
- 현재 운영본과 신규 업데이트본을 비교한다.
- 전체 성공뿐 아니라 부분 성공도 고려한다.
- 두 버전 모두 부분 성공조차 불가능하면 운영자 개입이 필요하다.
- 전문 AI 임시 오류 대응 정책을 유지한다.
- 실제 저장 구조와 API 계약은 R01의 설계 범위로 남긴다.

본 명세가 정의하는 것은 Reference의 **업무별 사용 가능성**이다. 실제 외부 CRUD 성공, 플랫폼의 서비스 정상 여부, 사용자 승인, Reference 채택·활성화 권한을 대신 판정하지 않는다.

## 2. 핵심 판정 단위

### 2.1 판정 계층

판정은 다음 계층으로 구분한다.

1. **Reference 구조 유효성**: V06.3 JSON Schema와 구조·의미 검증을 통과하는가.
2. **관측 범위 충족성**: 해당 판정에 필요한 페이지·요소·필드·조건·전이의 근거가 충분한가.
3. **업무 단위 사용 가능성**: 특정 업무 목표를 완료하는 데 필요한 의존 항목이 모두 사용 가능한가.
4. **플랫폼 요약 상태**: 명시한 업무 목록에 대한 업무별 결과를 요약한 값인가.
5. **실제 실행 효과**: 외부 플랫폼에서 작업이 실제 반영되었는가. 이는 R05가 소유하며 Reference 판정과 별개다.

페이지 수, item 수, field 수의 단순 비율을 업무 성공률로 사용하지 않는다. 업무 간 중요도와 의존성이 다르기 때문이다.

### 2.2 업무 단위(Work Unit)

업무 단위는 사용자가 요청한 목표를 검증 가능한 최소 종단 간 단위로 분해한 것이다. 예를 들어 등록, 조회, 수정, 삭제는 각각 별도 업무 단위가 될 수 있다. 한 업무 단위는 목적·대상·계정 역할·필수 입력·필수 동작·예상 전이·결과 확인 기준을 가져야 한다.

각 업무 단위는 최소한 다음을 선언한다.

| 필드 | 의미 |
|---|---|
| work_unit_id | 업무 단위의 안정적인 식별자 |
| platform_id | 대상 플랫폼 |
| operation | CREATE / READ / UPDATE / DELETE 또는 승인된 세부 목적 |
| role/context | 사용자·강사 등 접근 역할과 로그인/상태 맥락 |
| target_scope | 정확한 페이지·게시물·레슨·계정 범위 |
| required_pages | 업무에 반드시 필요한 페이지 및 전이 |
| required_fields | 필수 입력과 그 제약 |
| required_actions | 필요한 동작과 조건부 분기 |
| expected_effect | 업무 목표의 의미상 결과 |
| verification_rule | 결과를 확인할 수 있는 READ/증거 규칙 |
| dependencies | 선행 조건 및 의존 업무 |
| evidence_refs | 각 정의를 뒷받침하는 관측 근거 |
| uncertainty_items | 미확인·미관측·모호한 요소 |

이 목록은 논리 모델이며 DB 컬럼/API 필드 확정이 아니다. 실제 업무 단위의 완전한 목록은 R04/R05 소비 계약 및 플랫폼별 근거를 대조하여 보완한다.

## 3. 관측 상태와 사용 가능성 상태

### 3.1 관측 상태

관측 결과는 다음 값을 구분한다.

| 관측 상태 | 의미 | 판정상 처리 |
|---|---|---|
| PRESENT | 동일 맥락에서 대상과 값/동작을 근거로 확인 | 다른 게이트를 계속 평가 |
| ABSENT_CONFIRMED | 동일 권한·조건·완전한 범위에서 대상 부재를 확인 | 삭제 후보가 될 수 있으나 참조·의존성 영향 확인 필요 |
| HIDDEN | DOM/화면에 존재하지만 현재 조건에서 숨김 | 삭제로 간주하지 않음. 조건·역할 별도 확인 |
| NOT_VISITED | 해당 페이지/범위를 방문하지 않음 | 미관측으로 보존 |
| NOT_QUERIED | 현재 승인된 관측 범위에서 조회하지 않음 | 미관측으로 보존 |
| UNAVAILABLE | 접근·로딩·인증·서비스 오류로 관측 불가 | 사용 불가로 단정하지 않고 원인 분류 |
| AMBIGUOUS | 대상 대응 후보가 둘 이상이거나 의미가 불명확 | HOLD |
| UNKNOWN | 근거 부족 또는 비교 불가능 | HOLD |
| PARTIAL | 요구 범위 중 일부만 관측 완료 | 해당 업무 단위는 기본적으로 보류 |

ABSENT_CONFIRMED만 부재의 적극적 근거다. 빈 배열, null, 누락된 JSON key, NOT_VISITED, NOT_QUERIED, UNAVAILABLE은 부재 증거가 아니다.

### 3.2 사용 가능성 상태

업무 단위별 판정은 아래 enum을 사용한다.

| 상태 | 정의 | 업무 실행 판단 |
|---|---|---|
| USABLE | 필수 정의·근거·조건·전이·결과 확인이 모두 충족되고 관련 검증 통과 | 추가 승인/권한 게이트를 통과하면 사용 검토 가능 |
| USABLE_WITH_LIMITATIONS | 사전에 정의된 제한 범위 안에서만 업무 완료 가능하며, 제한 밖 기능은 차단됨 | 제한된 목표에 한해 사용 검토 가능 |
| UNUSABLE | 해당 업무의 필수 조건이 명백히 충족되지 않거나 유효한 경로가 없음이 근거로 확인됨 | 해당 업무 차단 |
| UNKNOWN | 필수 사실이 미관측·불명확·접근 불가 등으로 판단 불가 | 차단 또는 보류; UNUSABLE로 승격 금지 |
| NOT_ASSESSED | 평가를 수행하지 않았거나 필요한 입력이 없음 | 사용 가능성 주장 금지 |

추가 검증 상태는 별도로 유지한다.

- schema_status: PASS / FAIL / NOT_RUN
- semantic_status: PASS / FAIL / NEEDS_REVIEW / NOT_RUN
- evidence_status: SUFFICIENT / INSUFFICIENT / CONFLICTING / NOT_RUN
- compatibility_status: PASS / FAIL / PENDING / NOT_RUN
- freshness_status: CURRENT / STALE / UNKNOWN
- admission_status: OPEN / BLOCKED / CHECKING / UNKNOWN

위 상태를 단일 boolean `is_available`로 축약하지 않는다. 특히 Reference의 구조 유효성 PASS는 실제 업무 사용 가능 또는 외부 작업 성공을 의미하지 않는다.

## 4. 업무 단위 판정 규칙

업무 단위는 다음 게이트를 모두 통과해야 USABLE이 된다.

### G1. 목적·대상·권한 범위

- operation, 계정 역할, target, platform, context가 정확히 특정되어야 한다.
- URL 변수나 게시물 ID 등 동적 식별값은 승인된 입력 또는 실제 관측에서 가져와야 한다.
- 대상 또는 소유권이 모호하면 UNKNOWN/차단.
- 로그인/인증 요구는 우회하지 않으며 접근 실패를 기능 삭제로 해석하지 않는다.

### G2. 필수 페이지 및 전이 coverage

- 해당 업무의 필수 페이지와 선행 전이가 확인되어야 한다.
- 페이지가 열렸다는 사실만으로 그 페이지의 모든 입력·제약·동작이 확인된 것은 아니다.
- 업무 경로 중 필수 페이지/전이가 미관측이면 해당 업무는 PARTIAL 또는 UNKNOWN.
- 다른 독립 업무의 coverage 부족을 이유로 이 업무까지 자동 차단하지는 않되, 공통 의존성은 별도 평가한다.

### G3. 필수 필드 및 제약

- 필수 입력의 locator, type/value_type, 조건, 제약이 식별되고 근거가 있어야 한다.
- 필수 입력의 binding이 미해결이거나 UNBOUND/HOLD/CONSTRAINT_UNKNOWN/NEEDS_INPUT/CONFLICT 상태이면 해당 업무 차단.
- ABSENT는 공란 또는 삭제와 동일하지 않다.
- 전체 폼 저장이 기존 값을 덮어쓸 수 있다면, 미관측 필드를 비우지 않고 보존할 수 있다는 근거가 필요하다.
- 서버 측 제약을 DOM 속성만으로 확정하지 않는다.

### G4. 동작·조건·전이

- 필수 action의 대상, 유형, 조건 및 목적지 전이가 확인되어야 한다.
- 반복 요소는 안정적인 row identity 및 ancestor scope가 확인되어야 한다. 배열 index만으로 장기 식별하지 않는다.
- 조건부 필드는 해당 조건 맥락에서 관측해야 한다.
- 링크 href나 버튼 존재는 실제 저장·수정·삭제 효과의 증거가 아니다.

### G5. 결과 확인 및 효과 증거

- 목표에 맞는 결과 확인 규칙이 있어야 한다.
- CREATE/UPDATE/DELETE의 외부 효과는 R05가 승인된 실행과 결과 증거로 판정한다.
- Reference의 예상 effect 정의만으로 실제 효과가 확인되었다고 간주하지 않는다.
- HTTP 200, toast, 화면 이동만으로 업무 성공을 확정하지 않는다.
- 결과 확인 방법이 없거나 대상이 불명확하면 업무는 UNKNOWN/차단.

### G6. 구조·의미·근거·호환성

- V06.3 Schema 검증을 통과해야 한다.
- 범위, locator 유일성, 조건 분기, 참조 무결성, 제약 단위/한계값 등 의미 검증을 통과해야 한다.
- 모든 필수 정의는 해당 페이지·필드·동작·맥락의 evidence와 연결되어야 한다.
- R04 binding/PlanItem 소비 호환성 및 R05 operation/verification 소비 계약이 확인되지 않으면 compatibility_status=PENDING이며, 실제 실행 허용으로 해석하지 않는다.
- 기준 revision/digest가 바뀌었으면 기본 STALE이며 재검증한다.

### G7. 안전성 및 admission

- 허용된 도메인·역할·계정·scope 안에서만 평가한다.
- CAPTCHA, 인증, 접근 제한을 우회하지 않는다.
- 미확인 동작을 임의로 실행하지 않는다.
- admission_status가 BLOCKED/CHECKING/UNKNOWN이면 Reference가 구조적으로 유효해도 신규 업무 사용을 허용하지 않는다.
- 정상 업무 실행 승인과 예외 실행 승인은 별개다.

## 5. 업무별 최종 판정 로직

| 조건 | 업무 판정 |
|---|---|
| G1~G7 모두 PASS, 필수 coverage 완전 | USABLE |
| 업무의 필수 경로는 완전하고, 사전에 선언된 선택 기능만 제외 | USABLE_WITH_LIMITATIONS |
| 필수 조건의 불충족이 근거로 확인됨 | UNUSABLE |
| 필수 근거가 미관측·모호·충돌·접근 불가 | UNKNOWN |
| 평가 입력/검증이 수행되지 않음 | NOT_ASSESSED |

중요한 구분:

- 업무의 필수 요소가 명백히 없고 동일 맥락의 부재 증거가 있으면 UNUSABLE.
- 단지 확인하지 못했으면 UNKNOWN.
- 일부만 관측했으면 PARTIAL coverage와 UNKNOWN 사유를 보존한다.
- 일부 기능을 제외해도 목표가 완수되는 경우에만 USABLE_WITH_LIMITATIONS를 부여한다.
- 한 업무 단위 안에서 필수 단계가 미완료된 것을 부분 성공으로 세지 않는다. 부분 성공은 독립적으로 완결된 업무 단위가 일부 존재하는 상위 집계 개념이다.

## 6. 플랫폼 요약 상태와 부분 성공

플랫폼 요약은 반드시 평가 대상 업무 목록과 범위를 함께 표시한다. 플랫폼 전체의 무조건적인 가용성으로 표시하지 않는다.

| 업무 단위 집계 | 플랫폼 요약 |
|---|---|
| 모든 평가 대상 업무가 USABLE | ALL_USABLE |
| 모든 업무가 USABLE 또는 USABLE_WITH_LIMITATIONS이고 제한이 명시됨 | USABLE_WITH_LIMITATIONS |
| 하나 이상 업무가 사용 가능하고, 다른 독립 업무는 UNUSABLE/UNKNOWN/NOT_ASSESSED | PARTIALLY_USABLE |
| 모든 평가 대상 업무가 UNUSABLE로 근거 확인 | UNUSABLE |
| 사용 가능한 업무가 없고 하나 이상 UNKNOWN/NOT_ASSESSED | UNKNOWN |
| 평가 대상 업무가 정의되지 않음 | NOT_ASSESSED |

부분 성공은 다음 조건을 모두 만족해야 한다.

1. 적어도 하나의 독립 업무 단위가 USABLE 또는 허용된 제한 하에 USABLE_WITH_LIMITATIONS.
2. 완료 가능한 업무 단위와 실패/미확인 업무 단위가 식별되어 있음.
3. 공통 의존성(계정 인증, 공통 페이지, 권한, 플랫폼 접근 등)이 완료 가능한 업무를 막지 않음.
4. 실패한 업무 단위가 성공한 업무 단위의 전제 조건으로 숨겨져 있지 않음.
5. 미확인 범위를 성공으로 포함하지 않음.
6. 요약 결과에 평가한 업무 목록, 미평가 업무, 제한, 근거 시점을 함께 기록.

두 버전 모두 부분 성공조차 불가능한 경우 운영자 개입이 필요하다는 R01 정책을 적용한다. 단, 여기서 '불가능'은 두 버전 모두 평가 대상 업무 전체에 대해 사용 가능한 업무 단위가 0개이며, UNKNOWN/NOT_ASSESSED만 남은 경우와 구분해 기록해야 한다. 근거가 부족하여 양쪽 모두 UNKNOWN인 상황을 확정적인 기능 불능으로 오인하지 않는다. 두 버전 모두 사용 가능한 업무가 없고 원인이 불명확한 경우에도 안전상 자동 실행은 차단하고 운영자 확인 대상으로 올린다.

## 7. 7개 플랫폼 후보 데이터에 대한 적용 제한

현재 main의 V06.3 후보 JSON은 관측 레퍼런스 후보이지, 모든 플랫폼·모든 CRUD 업무가 검증 완료되었다는 증거가 아니다. 후보의 페이지/item/action/INPUT 존재만으로 업무 단위 USABLE을 부여하지 않는다.

| 플랫폼 | 현재 후보에서 확인 가능한 내용 | 이 명세로 판정할 때 주의점 |
|---|---|---|
| 크몽 | 판매자 대시보드·서비스 목록/등록 관련 후보 및 일부 요소 | 편집 URL 변수, 반복 항목, 저장·삭제 효과, 계정/소유권 조건을 별도 확인 |
| 탈잉 | 강사 등록 화면의 제목 입력 후보와 LOGIN access | 단일 제목 필드만으로 전체 등록 업무를 USABLE로 판단할 수 없음 |
| 숨고 | 프로필 입력 필드 후보, 일부 제약 및 미관측/빈 페이지 | 빈 items는 삭제 증거가 아니며 서비스 등록 전체 경로와 결과 확인 필요 |
| 프람피 | 다수 프로필/서비스 경로 후보, 일부 페이지의 입력 요소 | 빈 items 페이지는 미관측으로 보존하고 동적 service_code 및 반복 요소 identity 확인 |
| 뮬 | 레슨 작성 페이지의 카테고리·연락처 등 입력 후보 | 무료/유료 선택, 포인트 영향, 게시 결과·삭제 효과는 별도 근거 필요 |
| 힙합플레이야 | 홍보 게시판 작성 폼의 분류·제목·옵션 후보 | 실명 안내 조건, 실제 수정/삭제 경로, 게시 효과와 권한 확인 필요 |
| 힙합LE | 장터 작성 폼의 제목·첨부파일 등 입력 후보 | 자동저장 복구, 게시 간격 제한, 수정·삭제 효과 및 결과 확인 필요 |

위 표는 후보 데이터에 나타난 내용과 미확인 영역을 구분한 것이다. 플랫폼의 현재 실제 동작을 새로 관측하거나 지원 가능성을 인증한 결과가 아니다.

## 8. 기존 v0.7 상태전이와의 연결

본 명세는 v0.7의 상태전이 ID를 변경하지 않고 다음 의미를 보충한다.

| v0.7 전이/노드 | 본 명세의 적용 |
|---|---|
| MT-04 M02→M03 | 보존 가능한 관측 근거가 있을 때 진행. coverage 부족은 PARTIAL/UNKNOWN으로 보존 |
| MT-06/07 | 접근 거부·근거 없음·재시도 소진은 기능 삭제/UNUSABLE로 단정하지 않음 |
| MT-10 | 의미 대응 불가 또는 증거 불충분은 보류 |
| MT-14 NO_CHANGE | 평가된 범위에서만 무변경. 서비스 health/admission과 구분 |
| MT-16 UNKNOWN_OR_PARTIAL | 필수 coverage 부족, 비교 불가, 일부 관측을 저장 후보 생성으로 넘기지 않음 |
| MT-19/20/21 | 구조·의미·근거·호환성·freshness 게이트 결과에 따라 진행 또는 보류 |
| M06 G1~G7 | 본 명세의 업무별 게이트를 적용하되 R01/R04/R05 미확정 계약은 PENDING 유지 |
| M09 | 변경 없음과 서비스 정상 여부를 별도로 평가 |
| M08F | 양 버전의 같은 업무 범위 및 독립된 근거로 건강 상태를 비교 |

업무 단위의 부분 성공 판정은 M04의 diff 상태와 동일하지 않다. M04는 Reference 변경 비교 상태를 판단하고, 본 명세는 특정 업무 목적에 대한 Reference 사용 가능성을 평가한다. 따라서 NO_CHANGE와 ALL_USABLE은 서로 다른 개념이다.

## 9. 결과 기록 논리 모델

아래는 저장 구조를 확정하지 않는 논리 출력 예시다.

```json
{
  "platform_id": "example-platform",
  "schema_version": "V06.3",
  "reference_revision": "revision-ref",
  "reference_digest": "sha256:...",
  "evaluated_at": "timestamp",
  "evaluation_scope": {
    "role": "approved-role",
    "context": "approved-context",
    "work_unit_ids": ["CREATE-LESSON", "READ-LESSON", "UPDATE-LESSON"]
  },
  "work_unit_results": [
    {
      "work_unit_id": "CREATE-LESSON",
      "availability": "USABLE_WITH_LIMITATIONS",
      "limitations": ["unverified_optional_feature"],
      "gate_results": {
        "scope": "PASS",
        "coverage": "PASS",
        "fields": "PASS",
        "actions": "PASS",
        "verification": "PASS",
        "compatibility": "PENDING",
        "safety": "PASS"
      },
      "evidence_refs": ["evidence-1"],
      "unknown_items": ["optional_feature"]
    },
    {
      "work_unit_id": "UPDATE-LESSON",
      "availability": "UNKNOWN",
      "limitations": [],
      "gate_results": {
        "scope": "PASS",
        "coverage": "PARTIAL",
        "fields": "UNKNOWN",
        "actions": "UNKNOWN",
        "verification": "UNKNOWN",
        "compatibility": "PENDING",
        "safety": "PASS"
      },
      "evidence_refs": ["evidence-2"],
      "unknown_items": ["edit_target_identity", "save_effect"]
    }
  ],
  "platform_summary": {
    "status": "PARTIALLY_USABLE",
    "usable_work_units": ["CREATE-LESSON"],
    "limited_work_units": ["CREATE-LESSON"],
    "unusable_work_units": [],
    "unknown_work_units": ["UPDATE-LESSON"],
    "not_assessed_work_units": ["DELETE-LESSON"]
  },
  "execution_admission": "BLOCKED",
  "notes": ["Compatibility contract is pending; no execution permission implied."]
}
```

이 예시는 wire/API 계약이 아니다. 실제 필드명, enum, revision ID, evidence 저장 참조는 R01/R04/R05 협의 후 매핑한다. `execution_admission=BLOCKED`는 계약이 미확정인 현재 예시를 설명하기 위한 값이다.

## 10. 검증 기준 및 테스트 시나리오

최소한 다음 사례를 단위·조합 테스트로 검증한다.

| ID | 입력 상황 | 기대 판정 |
|---|---|---|
| AV-01 | 모든 필수 페이지·필드·동작·결과 근거 완전, 모든 게이트 PASS | USABLE |
| AV-02 | 필수 경로 완전, 선택 기능만 제외되고 목표 완료 가능 | USABLE_WITH_LIMITATIONS |
| AV-03 | 필수 입력의 부재가 동일 맥락에서 확인됨 | 해당 업무 UNUSABLE |
| AV-04 | 페이지가 방문되지 않음 | UNKNOWN/NOT_ASSESSED; 삭제 금지 |
| AV-05 | 페이지는 열렸으나 필수 필드 제약 미관측 | UNKNOWN |
| AV-06 | 로그인 실패 또는 CAPTCHA | UNKNOWN/차단; 기능 삭제로 판정 금지 |
| AV-07 | 한 업무 USABLE, 독립 업무 하나 UNUSABLE | PARTIALLY_USABLE |
| AV-08 | 한 업무 USABLE, 다른 업무 UNKNOWN | PARTIALLY_USABLE, UNKNOWN 범위 표시 |
| AV-09 | 모든 업무 UNUSABLE이 근거로 확인 | UNUSABLE |
| AV-10 | 모든 업무 UNKNOWN 또는 NOT_ASSESSED | UNKNOWN 또는 NOT_ASSESSED; 운영자 확인 |
| AV-11 | 필수 binding UNBOUND/HOLD/CONSTRAINT_UNKNOWN | 해당 업무 차단 |
| AV-12 | Reference Schema PASS이나 R04/R05 compatibility 미확정 | 구조 유효, 실행 가능 판정은 PENDING/BLOCKED |
| AV-13 | Reference 변경 없음이나 R05 실패 피드백 존재 | NO_CHANGE와 health/incident 상태를 별도 기록 |
| AV-14 | 일부 업무만 관측했는데 플랫폼 전체 성공으로 요약 시도 | 요약 검증 실패 |
| AV-15 | 두 버전 모두 사용 가능한 업무가 없고 양쪽 실패 근거가 충분 | 운영자 개입 |
| AV-16 | 두 버전 모두 사용 가능한 업무가 없으나 원인이 미확인 | 자동 실행 차단 및 운영자 확인; 확정 FAIL로 승격 금지 |

검증 완료의 최소 조건:
- 모든 판정 결과에 evaluation_scope와 reference revision/digest가 연결됨.
- 업무별 필수 의존성 및 evidence가 누락되지 않음.
- NOT_VISITED/NOT_QUERIED/UNAVAILABLE을 ABSENT_CONFIRMED로 바꾸지 않음.
- 부분 성공에서 완료된 업무와 실패·미확인 업무가 분리됨.
- 플랫폼 요약 상태가 업무별 상태와 모순되지 않음.
- Schema PASS, 업무 사용 가능, 실행 admission, 외부 효과 성공을 서로 혼동하지 않음.
- 미확정 소비 계약은 PENDING으로 보존하고 실행 권한을 추정하지 않음.

## 11. 미결 협의 사항

| ID | 항목 | 협의 대상 | 현재 처리 |
|---|---|---|---|
| AV-P01 | 실제 업무 단위 목록과 CRUD별 필수 의존성 | R04/R05 | 논리 초안; 업무 정의 근거 보완 대기 |
| AV-P02 | ReferenceRead 및 업무 판정 결과의 실제 wire/API 필드 | R01 | 논리 모델만 정의 |
| AV-P03 | revision/digest/generation 및 admission 정보의 전달 방식 | R01/R04/R05 | 미확정 |
| AV-P04 | USABLE_WITH_LIMITATIONS의 소비자 처리 및 허용 범위 | R04/R05 | 실행 허용 의미로 사용 금지 |
| AV-P05 | 기존 승인 유지 예외와 업무별 동일성 판단 | R01/R04/R05 | 기본 STALE 유지; 예외 비활성 |
| AV-P06 | 두 버전 모두 부분 성공 불가 시 운영자 인계 세부 절차 | R01/R05 | 운영자 확인 필요로 라우팅; 알림/상태 저장 계약 미확정 |
| AV-P07 | 부분 성공 업무를 사용자에게 제공할 수 있는 범위 | 제품/운영 및 R04/R05 | 본 명세에서 사용자 노출 정책 확정하지 않음 |

## 12. 결론

본 v0.1은 R01이 요청한 Reference 사용 가능 여부와 부분 성공의 논리 판정 기준을 정의한 R03 초안이다. 핵심은 플랫폼 단위 단일 성공률이 아니라 **업무 단위의 완결성과 독립성**을 기준으로 부분 성공을 판정하는 것이다.

현재 V06.3 후보 JSON은 7개 플랫폼의 관측 후보 데이터이며, 모든 CRUD 업무의 사용 가능성을 보장하지 않는다. 따라서 본 명세를 후보 JSON에 기계적으로 적용해 실제 플랫폼 사용 가능 여부를 확정하지 않는다. 다음 단계에서 2단계의 운영본·신규본 비교 정책을 설계할 때 본 판정 기준을 입력으로 사용한다.

- v0.7 변경: 없음
- DB/API 변경: 없음
- 외부 플랫폼 실행: 없음
- 실제 Reference 활성화/복구: 없음
- R01/R04/R05 계약 확정: 없음
