> 이전 검토본 V02 — 현재 검토본은 [V03](../db-reference-v03/README.md). V02 JSON은 이전 비교 기준으로 보존한다.

# 플랫폼 DB reference 값 후보 v02 (불필요 정보 제거)

- 상태: R01 검토용 정리본. 7개 JSON 객체 각각이 `platforms.reference JSONB` 값 후보. 실제 DB 적재/DDL/제품 코드/지원 여부/외부 실행 권한 미변경.
- 기준: [V01 원본 고정 커밋](https://github.com/ik-e/chaja-you/blob/5ba2d3f216f8a87929315f6ed2c358d5e45a77f7/docs/artifacts/research/platform-reference-20261212/db-reference-v01/README.md), [관측 레퍼런스](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/README.md), [DBR-06](https://github.com/ik-e/chaja-you/blob/80f9dd8c9f7b4ca6f7407c3434b9ef239717fdef/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-independent-refinement-20261211.json).
- 기존 구현 대조: [숨고 mock 업무/검증](https://github.com/ik-e/chaja-you/blob/main/product/lesson-registration/src/lesson_registration/platforms/soomgo/operations.py), [숨고 mock adapter](https://github.com/ik-e/chaja-you/blob/main/product/lesson-registration/src/lesson_registration/platforms/soomgo/adapter.py), [크몽 mock 입력 정의](https://github.com/ik-e/chaja-you/blob/main/product/lesson-registration/web/js/kmong-form.js). 현재 V01 전송 키·UI binding을 실제 DB reference 소비자로 사용한다는 근거는 확인되지 않음. 기존 mock 코드는 실서비스 규격의 근거 아님.
- V01은 Git 이력에 유지. V02가 이 브랜치의 DB 값 검토본. 상위 관측자료/관측사실 파일은 변경하지 않음. 외부 플랫폼 추가 조사 없음.

| 플랫폼 | JSONB 값 | 업무 | 결과 경로 V01→V02 | 화면 V01→V02 | 입력 필드 | 복합 규칙 | compact JSON 문자 수 V01→V02 |
|---|---|---:|---:|---:|---:|---:|---:|
| 크몽 | [kmong.json](kmong.json) | 4 | 7→2 | 12→9 | 56 | 9 | 21269→10204 |
| 탈잉 | [taling.json](taling.json) | 4 | 8→4 | 16→16 | 26 | 4 | 14596→8216 |
| 숨고 | [soomgo.json](soomgo.json) | 4 | 6→4 | 10→8 | 18 | 1 | 8278→4083 |
| 프람피 | [prompie.json](prompie.json) | 4 | 9→4 | 15→15 | 38 | 1 | 11947→6694 |
| 뮬 | [mule.json](mule.json) | 4 | 5→3 | 6→6 | 13 | 0 | 5689→3542 |
| 힙합플레이야 | [hiphopplaya.json](hiphopplaya.json) | 4 | 5→3 | 6→6 | 15 | 3 | 6537→3905 |
| 힙합LE | [hiphople.json](hiphople.json) | 4 | 6→3 | 5→5 | 9 | 2 | 5414→3145 |
| 합계 | 7 | 28 | 46→23 | 70→65 | 175 | 20 | 73730→39789 |

compact JSON 문자 수 46.0% 감소 (JS 문자열 길이 비교, 실제 PostgreSQL 물리 저장 크기 아님).

## V02 저장 기준

- `workflows`: register/update/delete/query. 각 업무 `target`, 필요 시 플랫폼 고유 `start_conditions`, `paths`, 필요 시 `branches`. 공통 인증·정확 대상·소유·권한·비용 승인·불명 결과 중단/복구 정책은 서버의 기존 계약에 따른다. 
- `paths`: 목표 결과 `result`, 적용 범위 `condition`(필요 시), `steps[{screen,action}]`, `checks[{screen,condition}]`. V01에서 결과 관측 기록이 있는 23개 경로만 보존. 부분 14개 및 미관측 9개 경로는 관측 레퍼런스/V01에 유지하고 여기서는 제외. 빈 paths는 해당 업무에 검토 가능한 결과 경로가 확보되지 않았다는 뜻, 지원 불가 확정 아님. 목록에 있어도 완전한 Golden Case·실제 쓰기 권한·실행 가능·성공을 보장하지 않음. 부분 정보는 해당 화면 폼/규칙에 남음. 자연어 행동과 판정 기준이며 실행 명령/selector 아님.
- `screens`: 화면 키, name/type/url(string|null, 실제 확인 URL 또는 관측 경로 패턴; 상대 경로는 동일 플랫폼에서 해석), parent(필요 시), fields(array|null), 필요 시 groups/rules/conditions/available_when/notice/output_fields/status_values. fields=null은 입력 폼 미확인, []는 해당 범위에서 별도 폼이 없음. 정의된 배열도 전체 폼 완전성 보증 아님. `url=null`은 실제 접근 주소 미확인 또는 부모 화면 의존. URL 패턴과 변수 치환은 정확한 현재 대상 확인이 필요.
- `fields`: name/type/required(true/false/null). 필요 시 constraints, meaning, repeated, condition. null은 기본 필수 여부 미확인; 구조화된 rules의 require 조건이 적용되는 상황에서 필수 처리. constraints 생략은 구조화된 규격 미확인이지 제약 없음이 아님. allowed_values는 관측된 선택값, observed_values/options는 일부 관측; 실제 서버 허용 전체 집합이 아님. 화면·DOM·제공 메타·JS의 차이가 입력 해석에 영향을 주는 경우만 condition에 보존. 상위 폼과 하위 조건 미확정 상태에서 일률적 검증 통과/실행 승인 금지.
- `rules`는 when/then(복합 조건)만. 실행기 설계 아님. 그룹 활성, 하위 선택, 반복, 필수, 계산 등 기존 20개 규칙 유지. 탈잉 수강료 계산은 관측한 1:1 조건 및 저장 회차로 범위를 제한. 크몽 온라인 전환 시 오프라인 요소가 모두 숨는다는 단정 제거.
- 화면과 업무에서 중복되는 actions 삭제. 실제 조작과 결과 체크는 workflows에, 추가 유의 조건은 rules/conditions/branches에 둔다. 구현-specific locator/실제 전송 계약은 구현 또는 관측자료에 둔다.
- 삭제 포인트 차감, 유료서비스, 실명 안내, 자동 저장 복구, 임시저장/심사/공개 구분과 정확 대상 결과 확인 등 플랫폼 고유 효과·위험은 보존. 결과 판정은 실제 동일 대상 및 조회 가능 상태를 확인하며, 버튼 활성/HTTP 응답/단순 목록 부재로 완료를 확정하지 않음.

## 제거 및 정정

| 제거/정리 | 이유 및 보존 |
|---|---|
| coverage 전체 46개 | 조사 진척 필드. 미완료 경로 23개 제외, 기존 관측 기록 보존. |
| data_binding 80, ui_binding 42 | 현 구현이 소비한다는 근거 없음; 기존 전송 키 80개 모두 V01 verified_write=false. 원본/V01 보존. |
| basis(입력 175·규칙 20), required_note 34 | 조사 출처 반복 제거. 화면/DOM/JS·메타의 실질적 차이는 필요한 조건으로 유지. 모든 제약은 관측 규격이며 서버 집행 보증 아님. |
| actions, visible_sections, url_note, unknown | 절차 및 의미에 중복되거나 조사 설명. 실제 사용되는 특수 분기와 화면 조건 보존. |
| 단순 숫자/선택값 반복 문장, 빈 optional 객체/배열 | 구조화된 값 하나만 유지. required=null과 fields=null/[] 및 업무 paths=[]는 의미가 있어 보존. |
| option_count/observed_option_count 등 | 조사 수량·DOM 상세·표시 포맷·미검증 HTML 설정을 검증 한도로 사용하지 않음. 필요한 표시 의미/불확실성은 조건으로 유지. |
| 실제 경로·폼 없는 화면 5개 | kmong/expert_auth(미확인 설명/구역 목록뿐); kmong/submit_confirm(실제 완료 경로와 상세 폼 미확인); kmong/cancel_submission(취소 효과를 업무 분기에 보존, 화면 규격 미확인); soomgo/other_profile(미확인 설명/구역 목록뿐); soomgo/instant_quote(별도 견적 자원 URL뿐, 현재 네 업무 범위/입력 미정). 원본에 유지. |
| 잘못 일반화된 조건 | 탈잉 가격 공식 1:1 범위, 크몽 온라인 숨김 단정 제거, 힙합LE 미선택 분류 허용값에서 분리, 삭제 목록 조회 실패/필터 구별. |

## 검증

- 7개 JSON, 28개 업무, 원본에서 정의한 입력 175개 이름/타입/기본 필수값 보존. 의미/반복 표시와 유지 대상 구조화 규격 대조. 20개 복합 규칙 수 유지, 참조 대상·그룹 필드·계산 참조 검사. 결과 관측 경로 23개 및 화면 참조 검사. 빈 경로는 실제 실행을 만들지 않음.
- 합성 의미/정적 검사 13/13 통과:
  - 미관측/부분 경로는 실행용 목록에 포함하지 않음
  - 결과 관측 경로 23개·결과 구분 유지
  - 크몽 가격 5000/6000 허용, 5500/4999 불허
  - 크몽 75분/프람피 75분 조건 차이
  - 탈잉 가격 계산은 1:1, 저장 회차 참조 유지
  - 조건부 상세 주소 및 요청사항 규칙 보존
  - 숨고 직원 수 및 연락시간의 의미 보존
  - 뮬 무료 경로 및 삭제 비용 안내 보존
  - 힙합플레이야 설문 조건 유지, 확인 안 된 첨부 설정은 한도 아님
  - 힙합LE 레슨 초기 분류와 미선택 구분
  - 전송 경로와 UI 바인딩 제거
  - 조건 미확인 required=null과 폼 미확인 null 유지
  - 후보 경로의 실제 실행 권한/지원 여부는 별도
- 실제 DB/DDL/JSON Schema/실행기 및 7개 플랫폼 실제 입력·쓰기·서버 제약 검증은 하지 않음. 레슨 content 매핑과 정확한 외부 자원 식별/완료 기준의 구현은 후속 설계. DB 저장 여부는 R01 검토 후 확정. 자동 모니터링 실행은 기존 권한·정책 범위를 변경하지 않음.
