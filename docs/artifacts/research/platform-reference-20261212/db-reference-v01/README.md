> 이전 검토본 V01 — 현재 검토본은 [V02](../db-reference-v02/README.md). 이 디렉터리의 JSON 값은 이전 비교 기준으로만 유지하며 현재 DB 값 후보로 사용하지 않는다.

# 플랫폼 DB reference 값 후보 v01

- 목적: DBR-06의 `platforms.reference JSONB` 값 7개. 조사 원자료가 아니라 검증·변환·외부 업무 수행·결과 확인용 기준 후보.
- 출처: [R01 통합 관측 레퍼런스 5397edc](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/README.md), [DBR-06 합의](https://github.com/ik-e/chaja-you/blob/80f9dd8c9f7b4ca6f7407c3434b9ef239717fdef/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-independent-refinement-20261211.json).
- 상태: R01 검토 후보. 기존 4테이블 방향·platforms 기존 6컬럼 + reference 유지. 물리 DDL/ID 타입·지원 여부·실행 권한·레슨 스키마·API·코드 변경 없음. 추가 외부 조사/접속/쓰기 없음. 실제 DB 적재 없음.
- 각 JSON 파일의 루트 전체가 한 플랫폼의 reference 값. 기존 플랫폼 행과 이름/기존 PK로 결합. 이름·PK·homepage_url·is_supported·사용자/실제 등록물 값·원본/증거/조사 이력을 JSON에 복제하지 않음. 조사 원본은 상위 디렉터리의 같은 파일명에 유지. 

| 플랫폼 | JSONB 값 | 업무 | 결과별 경로 | 화면 | 필드 정의 | 구조화 제약 필드 |
|---|---|---:|---:|---:|---:|---:|
| 크몽 | [kmong.json](kmong.json) | 4 | 7 | 12 | 56 | 40 |
| 탈잉 | [taling.json](taling.json) | 4 | 8 | 16 | 26 | 18 |
| 숨고 | [soomgo.json](soomgo.json) | 4 | 6 | 10 | 18 | 8 |
| 프람피 | [prompie.json](prompie.json) | 4 | 9 | 15 | 38 | 16 |
| 뮬 | [mule.json](mule.json) | 4 | 5 | 6 | 13 | 6 |
| 힙합플레이야 | [hiphopplaya.json](hiphopplaya.json) | 4 | 5 | 6 | 15 | 9 |
| 힙합LE | [hiphople.json](hiphople.json) | 4 | 6 | 5 | 9 | 7 |
| 합계 | 7 | 28 | 46 | 70 | 175 | 104 |

## 상세 구조
- `workflows` object: register/update/delete/query. 각 업무 `target` string, `start_conditions` string[], `paths` array, `branches` array. 각 경로의 result는 목표 결과(임시저장·심사접수·공개·변경·삭제·조회 등), coverage는 result_observed/partial/unobserved(이전 결과 관측 기록/일부/미관측), condition은 필요한 대상·경로 한정, steps는 순서대로 {screen,action}, checks는 목표 확인 {screen,condition}. screen null은 확인 화면 미확인. 미관측 경로는 steps=[]. 결과 관측 자체가 실제 실행 허용/전체 규격 검증/실행 성공 보장이 아니다.
- `screens` object: 키는 해당 플랫폼 내 화면의 의미 있는 이름. name(표시명), type(page/popup/tab/section/menu/dialog/page_group/unknown), url(string|null, 정확 URL 또는 변수 패턴), parent(동일 URL의 부모 화면 필요시), url_note(불완전한 주소 기록 필요시), fields(array|null), actions(string[]), rules(array), conditions(나머지 자연어 조건, 필요시), available_when(표시 조건 필요시), groups(반복 입력 묶음), output_fields/status_values(확인된 화면 출력), unknown(남은 규격 공백). url=null은 미확인 또는 상위 URL 의존, parent가 있으면 그 화면에서 접근. URL 변수는 기존 대상 식별자로 치환하며 문자열만으로 이동 가능하다고 간주하지 않는다.
- `fields` array: name/type/required/constraints/basis/condition. required true/false/null은 관측상 필수/선택/미확인·조건부; required_note 및 rules와 함께 해석. type은 입력 형식(select/multi_select, string/html/rich_text, number/integer, boolean, file/file_array, url 등)이며 repeat은 반복 입력 표시(repeated). constraints는 min/max/step/unit, min_length/max_length, min_items/max_items, allowed_values, observed_values/observed_options(불완전 선택 목록), 파일 규격, 기본값 등 **확인된 형태의 구조화 값**. 빈 constraints는 제약 없음이 아니라 구조화 가능한 제약 미확인. condition은 수치·조건의 의미와 남은 불확실성. basis는 화면/DOM/메타/보고 출처 종류; 원문 위치는 조사 레퍼런스. ui_binding/data_binding은 확보된 식별자/폼 경로 후보만. verified_write=false는 실제 전송 원문 미검증이지 쓰기 불가 여부가 아님.
- fields=null: 입력 여부 또는 폼 미확인, []: 관측 범위에서 별도 폼 없이 행동/출력만 확인. 배열이 있어도 모든 폼을 완전하게 확인했다고 판정하지 않는다. allowed_values는 관측 화면 목록이며 서버 전체 허용값을 보증하지 않는다.
- rules: 단순 when/then/basis 구조; 필드 조건·상위 목록 변경·반복·그룹·표시값 계산 등 확인된 조건. 독립 실행 가능한 범용 DSL이나 확정된 validator 아님. 특히 표시/DOM/JS/서버 제공 메타의 규격과 서버 수락 여부를 구별한다. 가격 공식 등은 화면에서 관측된 조건으로 제한. 원문 없는 조건은 자연어로 남겨두고 임의의 제약을 만들지 않는다.
- 공통 레슨 content에서 어느 필드를 매핑할지(lesson schema)는 다음 검토 범위. 현재 reference는 외부 폼만 정의하므로 플랫폼 필드를 공통 레슨 필드로 강제하지 않는다.

## 데이터 사용 및 변경 비교
1. 플랫폼 행의 is_supported 및 현재 요청·권한·외부 허용 조건을 별도로 검사한다. 해당 경로 및 화면/폼/결과 확인 기준이 확인된 범위에서만 준비한다.
2. 해당 화면 fields, rules에서 입력 요구·변환 대상·조건을 도출. 미확인/조건부를 단순 선택 입력으로 취급하지 않는다. 필수/조건/실제 결과를 확인할 수 없는 경우 현재 설계의 보완/중단 분기로 처리.
3. 외부 실행 및 결과 확인에서 checks를 정확 대상·현재 상태에 적용. 단순 버튼 활성, 응답 HTTP 200, 목록 부재만으로 성공 단정하지 않는다. 승인·실행권·중복 방지·불명 결과 정책은 기존 계약 유지.
4. 비교 대상은 업무/화면/폼/조건 및 결과 확인 기준의 의미 변화. JSONB 키 순서나 조사 일시 때문에 변경으로 처리하지 않음. 업데이트 정책/실제 자동 감시 활성화는 기존 합의 전까지 보류.

## 작성 검사 및 한계
- 구조 정적 확인: 7개 reference, 28개 업무, 70개 화면, 175개 입력 정의 원본과 수량 일치; 필드 타입/required/constraints, 내부 화면 참조, 목표별 46개 경로 및 확인 조건 검사. 결과 관측 경로 23개 / 부분 14개 / 미관측 9개(업무별 경로 수이며 기존 28 업무 관측 집계와 다름).
- 기존 관측 자료를 기계적으로 복제하지 않고 필요한 내용만 구조화한 설계 후보. 실제 DOM selector, 복합 조건 집행, DB schema 검증·적재, 플랫폼 실제 요청 및 결과 시험은 미수행. 부분/미관측 정보가 실행에 필요할 때만 원본 재확인 또는 추가 조사. 이번 작성자가 정한 영어 화면 키/결과 이름과 JSON 내부 구조는 검토 대상.
