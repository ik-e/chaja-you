# 레슨 상세 Content V02 — 공통 정보 + 수강 옵션

상태: **R01 상위 구조 합의 반영 / 상세 규격 검토본**. [이전 구조 검증](../lesson-content-structure-review/README.md)과 기존 7개 V04 reference를 기준으로 구성. 기존 `programs[]`는 도입하지 않고 `packages[]` 및 독립 curriculum 배열 대신 한 레슨과 options[] 및 커리큘럼 객체로 정리. 기존 4테이블·33컬럼, 세 저장본, materials URL 배열, applied_refs(정수 platform_id, URL, record_id), 운영·API 계약은 변경 없음.

[JSONB 상세 규격](json-values.schema.json) · [175개 항목 대응](field-crosswalk.json) · [실제 구조 예시](examples.json) · [검증 결과](validation.json).

## 레슨 경계

하나의 레슨 = 하나의 일관된 수업 상품/교육 내용. 시간/횟수/가격/일부 실제 수업 내용이 선택에 따라 바뀌면 옵션. 독립적인 교육 과정은 별도 레슨. 새로운 물리 테이블·중간 programs·옵션 ID·상속/덮어쓰기 체계 없음. 한 광고로 여러 독립 과정 묶음을 반드시 보존해야 하는 요구가 생길 때만 중간 계층 검토.

- `profile`: 기존 display_name, headline, introduction, credentials, links, material_refs. 경력의 start_month/end_month/ongoing 선택 추가. 실제 진행 중과 종료 미상 구별; 진행 중+종료일 동시 금지. 공유 외부 프로필 수정 범위는 별도.
- `lesson`: 공통 제목/분야/요약/설명/태그/FAQ/공지/링크/자료. 공통 수업 정보는 purpose/level/audience/recruitment/participants/delivery/locations/availability/process/preparations/conditions/minutes_per_session/session_count/count_basis/curriculum. `options[]`에 name/description/price 및 실제 옵션별 수업 정보를 저장. 한 개 옵션이면 선택지 이름을 강제하지 않으며 미완성 편집본의 options 자체도 강제하지 않음. 가격은 해당 옵션에만, 환산 금액 중복 저장 없음.
- 동일 속성은 common과 option 양쪽에 두지 않음(스키마 allOf/if/then/not 검사). 모든 옵션 공통이면 lesson, 다르면 각 option에 명시. session_count/count_basis는 같은 범위에서 관리, 아직 일부 사실만 알려졌으면 부분 보존 가능. curriculum.stages와 sessions는 각각 독립적으로 범위 결정. 공통 단계 + 옵션별 회차 가능. 동일 property를 섞는 복잡한 상속 없음. 옵션 이름은 고유키 아님; 동일 승인 스냅샷의 선택 대상 확인 필요. 다른 스냅샷 간 의미 일치 임의 추정 금지.
- 서로 다른 옵션 일부에만 동일 사실을 공유해야 할 때는 현재 구조에서 각 옵션 명시가 필요. 특히 공통/옵션별 distinct conditions를 함께 저장하고 싶은 경우 현재 단일 소유 규칙의 범위 조정은 추후 필요성에 따라 검토. 불필요한 중간 계층을 미리 추가하지 않음.

## 상세 규격

| 단위 | 필드 | 제약 및 의미 |
|---|---|---|
| profile.credentials[] | type, description, start_month?, end_month?, ongoing?, material_refs? | 기존 종류/내용 유지, 연월 YYYY-MM, 시작≤종료 의미 검사, 진행 중+종료일 금지 |
| lesson | title, subjects[], summary, description, tags[], faq[], notice, links[], material_refs[] | 모두 선택적 사실. 플랫폼별 필수·글자/개수 제한은 reference |
| 공유 가능한 수업 조건 | purpose, level, audience[], recruitment[], participants, delivery[], locations[], availability[], process, preparations[], conditions[] | common 또는 option 중 실제 적용 범위 한 곳. 일반 준비/제공 조건 원본 보존, 구체 폼 자동 변환은 별도 |
| 수업 수량 | minutes_per_session, session_count, count_basis | 양의 정수, 기준 TOTAL/MONTH/PACKAGE 유지(기존 의미). 실제 전체 횟수 확인 전 환산 금지 |
| participants | min?, max? | 양의 정수, max=null은 명시적 상한 없음, 누락은 미확인. min≤max는 별도 의미 검증 |
| delivery[] | ONLINE/OFFLINE/TRAVEL/INSTRUCTOR_LOCATION | 오프라인 상세 미상/강사의 이동/강사 장소 방문 구별. 기존 데이터 자동 변경 없음 |
| locations[] | region?, address?, description?, negotiable?, public_scope? | 일부만 알려져도 보존. NONE/REGION/ADDRESS 공개 선호; 실제 게시 승인 별도. 이전 public boolean 자동 마이그레이션 금지 |
| availability[] | day, times[{start,end}] | 기존 요일·HH:mm. 중복/동일 시간 경계 검사 예시; 자정/겹침/시간대 정책 별도 |
| curriculum | stages[], sessions[] | 학습 단계 및 실제 회차 구별. 각각 ordered rows. title 또는 description, links/material_refs 선택 |
| options[] | name?, description?, price?, 해당 옵션의 실제 수업 조건 | 비어 있는 행 금지, 이름/가격 미확인 부분 허용. 가격은 선택지 귀속 |
| price | amount?, currency?, basis?, tax_included? | 원본 금액(0 이상 정수), KRW 유지, SESSION/HOUR/MONTH/PACKAGE, 알려진 세금 여부만. 변환 시 실제 기준/수량/세금 검증 |
| FAQ/링크/자료 | question+answer, url+role | 기존 결합 관계 유지. materials는 URL 문자열 배열; 실제 소유/불변/공개·본문 참조 검증 별도 |

공통 형식은 draft/latest/applied.content에 모두 동일. partial/unknown 허용은 실제 latest 확정/플랫폼 준비/반영 증명과 다른 조건. 전체 공통 필수값을 추가로 강제하지 않음. `applied` 외부 참조 구조 그대로, 공통 확인값만 projection. 기존 자료 참조 및 다른 DB JSON 정의는 유지. `Location.public` 등 구형 데이터의 마이그레이션/API 수정은 이 작업 범위 밖.

## 최소 예시

```json
{
  "lesson": {
    "title": "개인 보컬 레슨",
    "subjects": [
      "보컬"
    ],
    "description": "발성과 호흡을 지도합니다.",
    "participants": {
      "min": 1,
      "max": 1
    },
    "minutes_per_session": 60,
    "options": [
      {
        "price": {
          "amount": 50000,
          "currency": "KRW",
          "basis": "SESSION"
        }
      }
    ]
  }
}
```

## 실제 결합 관계 — 같은 단계, 옵션별 회차/가격

[examples.json](examples.json) 참고. 공통 stages와 옵션별 sessions[4]/sessions[6]이 서로 혼동되지 않음. 같은 4회 과정에서 60분/90분 옵션만 다르면 session_count/count_basis를 공통에 한 번 저장. 신규 단계나 회차, 세금, 가격 기준을 임의 생성하지 않음.

## 검증

52/52 자체 형식·의미·산술·참조 검사가 기대와 일치. 175개 필드의 화면/필드/type/required와 모든 후보 경로 확인(카탈로그 101개 경로). 7개 V04 reference 본문 및 정의 불변. 33 직접, 94 변환, 22 플랫폼 입력, 18 외부 맥락, 4 행동, 4 미정 분류 유지. 127개 의미상 출처가 있다는 의미이지 실제 변환 완료가 아님.

사용자에게는 자연어 원본 → AI 추출 → 레슨과 가격 옵션 → 필요한 보완만 표시하는 UI 방식. 상세 JSON 계층 노출 불필요. 실제 사용자 평가·독립 검증·전체 JSON Schema 엔진·PostgreSQL·실제 플랫폼/제품 실행 검증 없음. 기존 L13 DDL 손상, API와 작업기록 연결, 공유 외부 대상/반영, 실제 자료/시간 정책 보완 필요. 이번 변경은 R01 합의한 레슨 구조와 검토용 상세 데이터 정의 반영이며 운영 적용/DDL 수정/팀 메인 병합 없음.

## 2026-12-12 단계 1 재검증

[재검증 결과](stage1-verification-20261212.json) · [재현 스크립트](stage1-audit.mjs) (이 디렉터리에서 `node stage1-audit.mjs`). 43/43 검사 기대 일치. 175개 관측 키·타입·필수 여부와 101개 상세 경로 재대조, 7개 reference blob 일치. 입력 대응 6개 행을 보완했으며 물리/JSON 구조와 V04 원본은 변경하지 않았다. 합성 검사는 실제 변환기·전체 JSON Schema·서버·PostgreSQL·독립 검증을 대체하지 않는다. 4개 HOLD 및 89개 필수 미확인, 결과 미정 9개, 전이 목적 미정 3개, L13 및 B01~B06 미결 유지. 다음 검토는 applied/자료/계정 및 operations 규격 연결.
