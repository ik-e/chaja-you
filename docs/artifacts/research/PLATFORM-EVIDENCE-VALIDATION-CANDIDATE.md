# 플랫폼 원천 데이터·완료 판정 세부 기준 참고안

- status: CANDIDATE / NOT_ADOPTED
- proposed_by: AI
- date: 2026-12-10
- authority boundary: [HRESP-20261210-02](../../human/responses/HRESP-20261210-02_platform-evidence-standard.md)
- purpose: 상위 완료 기준을 기계 검증 가능한 형태로 구체화할 때 선택적으로 참고
- review: R01 상위 기준 확인 완료; 아래 세부안은 미검토이며 의무/합격 게이트가 아니다.

## 1. 논리 데이터 구조 후보 (제품 DB 설계 아님)

| 단위 | 속성 후보 |
|---|---|
| Platform | id, name, base_url |
| Operation | id, platform_id, type, target, start_condition, success_condition, golden_path |
| Screen | id, url, type, parent_id, identification_rule, evidence_ids |
| Field | id, screen_id, locator, label, type, default, required, constraints, evidence_ids |
| Action | id, screen_id, locator, type, enable_condition, evidence_ids |
| Transition | id, from_screen, action_id, condition, to_screen, effect, evidence_ids |
| Condition | id, expression, effect, evidence_ids |
| Evidence | id, url, observed_at, context, source_type, source_ref, observation_id |

화면은 URL+관측 상태의 식별 조건으로 구분한다. 독립 URL 없는 팝업은 상위 URL과 parent/식별 조건을 연결한다. 여러 업무가 같은 화면·폼을 재사용할 수 있다. 구조를 물리 테이블 수로 해석하지 않는다. 정확한 타입, 필수 속성, 관계 cardinality, 참조 방식은 아직 확정하지 않는다.

## 2. 원천 확보 검사 후보

| ID | 조건 |
|---|---|
| E01 | 실제 URL 또는 상위 URL/상태 식별 |
| E02 | 원본 HTML 또는 동일 원본 참조 |
| E03 | 해당 상태 DOM |
| E04 | 해당 상태 스크린샷 |
| E05 | URL·DOM·스크린샷이 동일 관측 단위에 연결 |
| E06 | 화면 변화의 원인 행동 및 전후 관계 |
| E07 | 관측 조건(플랫폼, 계정 유형, 카테고리, 등록물 상태 등) |
| E08 | 원천 데이터 접근 및 무결성 확인 |
| E09 | 비밀/개인정보 보호 및 보존 권한 |

후보 판정: 적용 가능한 E01~E09 모두 충족. 시작 화면 등 해당 없음은 근거를 보존한다. 필요한 사실에 따라 JS·네트워크·공식 자료를 추가한다. 무단 수집으로 충족하지 않는다.

## 3. 화면 완전성 검사 후보

- Fo: 원천에서 식별된 업무 관련 입력 필드 집합. Fd: 정의된 필드 집합.
- Ao: 원천에서 식별된 업무 관련 행동 집합. Ad: 정의된 행동 집합.
- 후보: Fo = Fd 및 Ao = Ad; 누락(Fo - Fd), 무근거 추가(Fd - Fo) 집합이 공집합이어야 한다.
- 업무 무관 요소/숨은 시스템 제어값은 사유와 함께 구별하되 전송 구조의 필요 시스템 값은 별도 분석 대상일 수 있다.
- 원천 집합 자체의 불완전성을 집합 비교가 검출하지 못할 수 있다. 동적 DOM, JS, 네트워크, 실제 화면 및 독립 검토를 통해 분모를 검증한다.

## 4. 필드 검사 후보

| ID | 검사 대상 |
|---|---|
| F01 | 식별자/locator |
| F02 | 입력 타입 |
| F03 | 필수 여부 |
| F04 | 기본값 또는 기본값 없음 |
| F05 | 허용값/선택지 |
| F06 | 길이 제한 |
| F07 | 수치 최소/최대/증감 단위 |
| F08 | 형식·문자·파일 규격 |
| F09 | 반복 최소/최대 |
| F10 | 표시 조건 |
| F11 | 활성 조건 |
| F12 | 조건부 필수 |
| F13 | 필드 간 복합 조건 |
| F14 | 적용 행동(임시저장·제출 등) |
| F15 | 원천 근거 |

후보 상태: VERIFIED, NOT_APPLICABLE(근거 필요), UNKNOWN, CONFLICT; 접근 제한은 BLOCKED 사유로 남긴다. 후보 판정: 적용되는 요구 모두 VERIFIED 또는 NOT_APPLICABLE. 모든 제약이 모든 필드에 존재한다고 가정하지 않는다. 확인된 제한 없음과 미확인을 혼동하지 않는다.

## 5. 조건식 표현 후보

비교 EQ/NE/GT/GTE/LT/LTE; 논리 AND/OR/NOT; 포함 IN/NOT_IN; 집합 ANY/ALL/COUNT; 존재 EXISTS/IS_EMPTY; 계산 ADD/SUB/MUL/DIV. 정의된 대상/필드 참조와 조건 충족 시 변화(visible, required, enabled, value, transition 등)를 연결한다.

예시(가상 식별자·불완전한 규칙, 실제 크몽 채택 규격 아님):

```json
{
  "id": "KM-COND-001",
  "expression": {
    "operator": "ANY",
    "source": "active_packages",
    "predicate": {"operator": "GTE", "field": "revision_count", "value": 1}
  },
  "effect": {"field": "revision_description", "visible": true, "required": true},
  "evidence_ids": ["E-KM-001"]
}
```

무제한 수정과 패키지 미사용 등 추가 분기는 실제 근거로 검토한다. 조건 언어 자체도 미검토이다.

## 6. 흐름 검사 후보

그래프 G=(S,T), T=(from_screen, action, condition, to_screen, effect). 동일 URL 또는 같은 화면의 상태 변화도 전이로 표현할 수 있다.

| ID | 검사 조건 |
|---|---|
| G01 | 시작 화면 존재 |
| G02 | 종료 화면 또는 관측 가능한 성공 상태 존재 |
| G03 | 모든 전이의 출발·도착 상태 참조 유효 |
| G04 | 전이 행동 정의 |
| G05 | 전이 발생 조건 정의 |
| G06 | 시작에서 성공까지 도달 가능 |
| G07 | 종료 결과와 요청 목표 일치 |
| G08 | 각 전이 관측 근거 존재 |
| G09 | 알려진 동일 효과의 복수 정상 경로 비용 비교 근거 |

후보 분기 signature = (P,F,C,A,R,E): 페이지/팝업 구성, 필드 집합, 조건, 가능 행동, 결과/상태, 외부 효과/비용. 이 중 하나라도 구조적으로 달라지면 별도 분기 후보. 동일 구조라는 판단도 근거가 필요하다. 단순 입력값 전수 조합을 요구하지 않는다.

탐색 대상별 RESOLVED / EXCLUDED(근거) / OPEN. 발견한 업무 관련 이동·행동·선택지/조회 방식·조건 결과·분기·성공 상태에 대한 미처리 OPEN=0을 후보 종료 기준으로 사용한다. 미발견 동작 전체의 부재를 증명하는 것은 아니다.

## 7. 완료 판정식 후보

```python
def operation_complete(op):
    return all([
        op.scope_defined, op.golden_case_complete,
        op.success_condition_verified,
        op.unresolved_targets == 0,
        all(s.complete for s in op.screens),
        all(f.complete for f in op.fields),
        all(a.complete for a in op.actions),
        all(t.complete for t in op.transitions),
        all(c.complete for c in op.conditions),
        all(e.valid for e in op.evidence),
        op.unresolved_conflicts == 0,
    ])
```

플랫폼 판정은 등록/수정/삭제/조회 범위의 업무 판정 결합, 프로젝트 판정은 7개 플랫폼 판정 결합을 제안한다. 미지원은 입증된 제외만 허용. 빈 집합으로 all()이 참이 되는 문제, 독립 원천 검증, 조건별 scope와 미발견 범위, 실제 서버 제약의 검증 가능성 등은 검증기 채택 전에 보완해야 한다.

정량 기준 후보: 범위 처리율, 화면 식별률, 원천 확보율, 필드/제약/행동/전이/조건 정의율, 대표 분기 처리율, 근거 연결률 각 100%; 범위 내 미처리·미확인·미해결 충돌 0. 이는 합격 수치의 제안일 뿐 실제 진행률 또는 팀 공통 의무가 아니다. 분모/적용 범위·제외 근거의 검증이 필요하다.

## 8. 채택 전 검토

기존 플랫폼 자료 하나에 적용해 과도한 요구와 누락, 동적 선택지/화면, 미확인 서버 조건, 접근·보존 제한, 의미 검증과 구조 검증의 경계를 평가하는 것을 제안한다. 코드가 구조를 검사해도 원천 의미의 정확성까지 자동 보장하지 않는다. 필요성·비용·효과 및 R01 판단 전 적용을 강제하지 않는다. 신규 TASK/파일 포맷/검증기 구현/제품 설계/외부 실행을 승인하지 않는다.
