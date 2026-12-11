# 플랫폼 DB reference V04 — 의미 및 중복 보완

상태: R01 검토 후보. 기존 4테이블, platforms.reference JSONB 유지. [V03](https://github.com/ik-e/chaja-you/blob/a06c0b71cc03f915e753d33cdc637fede65cbe39/docs/artifacts/research/platform-reference-20261212/db-reference-v03/README.md) 및 [관측 레퍼런스](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/README.md) 기준. 추가 외부 조사, 외부 실행, DB 적재, DDL·제품 계약·코드 변경 없음.

| 플랫폼 | JSONB 전체 값 | 화면 | 필드 | 규칙 | 그룹 | 전이 | 외부 쓰기 확인 전이 | 결과 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 크몽 | [kmong.json](kmong.json) | 9 | 56 | 10 | 6 | 10 | 2 | 2 |
| 탈잉 | [taling.json](taling.json) | 16 | 26 | 4 | 1 | 19 | 4 | 4 |
| 숨고 | [soomgo.json](soomgo.json) | 8 | 18 | 0 | 0 | 10 | 2 | 4 |
| 프람피 | [prompie.json](prompie.json) | 16 | 38 | 1 | 3 | 15 | 3 | 4 |
| 뮬 | [mule.json](mule.json) | 7 | 13 | 0 | 0 | 9 | 2 | 3 |
| 힙합플레이야 | [hiphopplaya.json](hiphopplaya.json) | 7 | 15 | 3 | 0 | 9 | 2 | 3 |
| 힙합LE | [hiphople.json](hiphople.json) | 7 | 9 | 2 | 0 | 8 | 2 | 3 |
| 합계 | 7 | 70 | 175 | 20 | 10 | 80 | 17 | 23 |

## 변경과 해석

- 루트 screens/results 유지. 업무 순서 없음. 각 JSON 전체가 플랫폼 행의 reference 후보.
- screens: name/type/url/parent/fields 및 필요한 conditions/available_when/groups/rules/transitions/outputs/status_values. 화면 자체의 접근 조건과 행동별 조건 구별. url=null과 fields=null은 미확인 또는 상위 화면 의존; fields=[]는 별도 폼 없음(관측 범위).
- fields: name/type/required, 필요한 constraints/meaning/condition/repeated. required true/false/null은 해당 입력 폼에서 확인한 필수/선택/미확인(조건부 포함)이지 모든 버튼에 동일하게 적용되는 서버 강제 규격 아님. 행동별 추가 적용 범위는 transitions.when과 rules, 화면 조건에서 확인. 탈잉 생성 창의 클래스명 필수 표시와 편집 탭의 필수 표시 구분. 임시 저장/심사 제출의 전체 강제 조건 미확인. 미확인 값을 선택·불필요로 처리하지 않는다. 서버 집행 검증 안 됨. 제약이 없다는 뜻으로 constraints 생략을 해석하지 않음.
- groups: name/fields, 필요한 keys(고정 패키지 구분), max_rows(행 수), parent(같은 화면에서 상위 반복 그룹 이름). 동일 행에 속한 필드를 묶고 repeated 및 중복 max_rows 제거. FAQ 50행, 커리큘럼 20행 제한을 각각 그룹으로 이전. 요일별 일정 하위 시간대 및 프람피 커리큘럼 하위 가격 행 묶음. 제목은 커리큘럼의 고유 식별자로 가정하지 않음. 탈잉 repeat 규칙은 group/count_from으로 참조. 반복 필드가 하나뿐인 프람피 FAQ는 repeated 유지. 기존 관측된 데이터 결합 관계만 표현, 행 추가/삭제/필수 등 미관측 규칙 생성 없음.
- rules: 입력값 의존 관계, 반복, 표시, 계산만. 숨고 대표 서비스 해제 제한/메시지는 transitions로 이전. 크몽 보컬 선택 후 폼 구역 표시를 rules로 이전(show_sections는 화면 표시 라벨이며 실행 가능 화면 ID를 의미하지 않음; 편집 페이지 전이 미확인). 순수 입력 변경과 실제 저장 효과 구별.
- transitions: when(적용 범위/조건), action{type,target,value?}, to(목적 화면), effect{write?,detail}. action.value는 고정 분기 선택값만. 가변 검색/선택 입력은 실행환경이 실제 요청·화면에 맞게 공급. 값 생략은 임의 입력 허용 아님. 조건 생략은 무조건 실행 가능 아님. effect.write=create/update/delete는 기존 관측에서 확인된 외부 등록물/프로필 등 쓰기 효과의 종류; 동일값 저장도 update 요청으로 분류. write 미정의 및 effect 미정의는 외부 쓰기 없음이 아니라 **미확인**. detail에는 필요한 상태/표시/비용 조건만. to 미확인 3개는 생략. 자동 저장/첨부 업로드 및 알림 이전 실제 쓰기 시점 미확인 유지. 권한/승인/비용/중복 방지/실제 결과 정책은 시스템 계약이 담당하며 이 값으로 허용을 결정하지 않음.
- notice 삭제: 저장/삭제 완료, 글 없음, 확인 문구는 outputs로 이동. 복구 불가/포인트 차감은 해당 삭제 effect.detail로 이동. 비용 실제 차감 미확인.
- results: 업무 target, 필요한 고유 conditions, outcomes[{result,when?,checks:[{screen,condition?}]}]. condition은 외부 플랫폼에서 관찰되는 구체적인 조건만. screen만 있으면 그 화면의 실제 대상/요청값/상태에 대한 공통 결과 비교 수행 위치(화면 접근만으로 성공 아님). checks 전체는 필요한 조건으로 해석. 사용자 요청과 일치하는 동일 대상/권한/조회 실패·이동·필터 구별, 결과 불명확 시 성공 금지 등 공통 정책은 시스템 계약에 따른다. outcomes=[]는 결과 기준 미확정이지 미지원 확정 아님. 결과의 checks는 순서가 아니라 조건 집합. 삭제의 글 없음 메시지 단독으로 삭제 성공 단정 금지.
- 관측 당시 팀원/일시/샘플 수치의 운영 조건 사용 방지. 기존 관측 사실/V03에는 원형 보존. 모든 정의는 관측 범위이며 실행 권한과 독립적.

## 검증

- [x] 175개 입력 이름·타입·required·제약·의미 보존, 반복 행 한도 그룹 이전
- [x] 탈잉 생성 폼 필수와 편집 저장/심사 강제 여부 구분
- [x] FAQ 질문·답변 및 요청 행 결합, 50행 한도 보존
- [x] 요일별 가능 시간 시작·종료 연결
- [x] 커리큘럼 반복 그룹 및 저장 회차 가격 조건 보존
- [x] 프람피 커리큘럼 단계와 가격 행 결합
- [x] 고정 선택값과 가변 입력 분리
- [x] 숨고 대표 서비스 해제 제한은 전이 한 곳에만 정의
- [x] 크몽 동일 화면 입력 표시를 규칙으로 이동, 20개 규칙 유지
- [x] 관측 외부 쓰기 효과 명시, 미확인 쓰기 추정 금지
- [x] 포인트 차감 안내와 삭제 효과 보존
- [x] notice 8개 통합, 관찰 메시지 및 삭제 비용/복구 안내 보존
- [x] 23개 관측 결과와 9개 미정 업무 유지, 공통 checks 문장 제거
- [x] 순차 업무 절차, 미관측 심사/결제/복구 전이 재도입 금지

7개 JSON, 화면/부모/그룹/필드/규칙/결과 참조 정적 검사, V03 필드 정체성·제약·의미 및 결과 종류 비교. 45577→41693 compact JSON 문자 수. 이는 실제 DB 물리 저장량이 아님. 실제 전체 서버 조건, 외부 동작, 독립 검증, PostgreSQL 적재, 실행 코드 및 CI 검증 미실행. V04에서 그룹 parent/max_rows 및 effect.write/detail 표현, 화면만 참조하는 결과 checks 해석은 R01 검토 대상.
