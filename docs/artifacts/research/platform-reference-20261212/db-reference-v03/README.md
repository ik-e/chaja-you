> 이전 검토본 V03 — 현재 검토본은 [V04](../db-reference-v04/README.md). V03 JSON은 비교 기준으로 보존한다.

# 플랫폼 DB reference 값 후보 v03 — 화면 중심 전이 모델

- 상태: R01 검토 후보. V02의 순차 업무 절차를 제거하고 화면·입력 규격·조건·관측 행동과 전이·효과·결과 기준을 분리. 실제 DB 적재, 제품 코드, DDL, API, 지원 여부 및 권한 변경 없음.
- 사용자 결정: 업무 순서 자체를 저장하지 않음. 어떤 화면에서 어떤 조건·행동으로 어떤 화면 또는 상태로 바뀌는지는 저장. 기존 4테이블 및 platforms.reference JSONB 유지. 전이 모델은 정해진 업무 순서나 범용 상태 머신 실행기가 아님.
- 기준: [V02](https://github.com/ik-e/chaja-you/blob/7f11d34100a034d99ae7beb15b2fbc722fdc93c9/docs/artifacts/research/platform-reference-20261212/db-reference-v02/README.md), [7개 플랫폼 관측 레퍼런스](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/README.md), [R05 관측 기록](https://github.com/ik-e/chaja-you/blob/1340a8e21c29c00aff4cee1f7a80fd60c5a7c11b/docs/artifacts/research/R05-PLATFORM-OBSERVATION-20261211.json), R04 개별 실제 수행 상세보고(아래). 새 외부 조사/실행 없음. 이전 JSON 및 관측 사실 보존.

| 플랫폼 | DB 값 | 화면·영역 | 입력 정의 | 입력 규칙 | 행동/전이 | 목적 화면 확인 | 효과만 확인 | 결과 종류 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 크몽 | [kmong.json](kmong.json) | 9 | 56 | 9 | 11 | 11 | 0 | 2 |
| 탈잉 | [taling.json](taling.json) | 16 | 26 | 4 | 19 | 18 | 1 | 4 |
| 숨고 | [soomgo.json](soomgo.json) | 8 | 18 | 1 | 9 | 8 | 1 | 4 |
| 프람피 | [prompie.json](prompie.json) | 16 | 38 | 1 | 15 | 14 | 1 | 4 |
| 뮬 | [mule.json](mule.json) | 7 | 13 | 0 | 9 | 9 | 0 | 3 |
| 힙합플레이야 | [hiphopplaya.json](hiphopplaya.json) | 7 | 15 | 3 | 9 | 9 | 0 | 3 |
| 힙합LE | [hiphople.json](hiphople.json) | 7 | 9 | 2 | 8 | 8 | 0 | 3 |
| 합계 | 7 | 70 | 175 | 20 | 80 | 77 | 3 | 23 |

전이 수는 정의된 개별 행동/결과 관계 수이며 업무 완료 수, 전체 전이 조사 완료율이 아니다. 화면 수는 구역·팝업·알림을 포함. V02 40077자 → V03 45577자(compact JSON 문자 수). 경로 삭제 후 관측 화면 전이를 새로 도출했으므로 크기 감소를 목표로 삼지 않는다.

## 저장 구조와 해석

- 루트는 `screens`, `results` 두 항목. 각 파일 전체가 기존 플랫폼 행의 reference 값. DB에 등록할 실제 사용자 값, 실행 순서, 외부 계정 인증, 원본 영상·보고 및 조사 진척 상태 없음.
- `screens[screen_key]`: name/type/url/parent(필요 시)/fields, 필요한 rules/groups/conditions/available_when/notice/outputs/status_values와 transitions. V02 입력 필드 175개 및 입력 규칙 20개 유지. output_fields 명칭은 outputs로 변경. URL null/폼 null은 미확인 또는 부모 화면 의존; fields=[]는 별도 입력 폼 없는 관측 범위. unknown/page_group 화면은 정확한 화면 분해/식별 전 실행 대상으로 취급하지 않음.
- `transitions[]`: 현재 화면은 상위 screen_key. when(해당 전이 관측 범위/조건, 필요 시), action{type,target,value?}, to(확인된 다음 화면 key), effect(관측된 외부 또는 화면 상태 변화, 필요 시). action.type은 click/select/input/unselect/open/close처럼 실제 행동의 의미를 표현하며 selector나 실행 명령이 아님. target은 화면 내 식별 가능한 라벨/대상 표현. 동일 화면 변화는 to=현재 key. 편집 화면의 공통 탭/버튼 전이는 활성 하위 탭에서 부모 화면을 통해 참조; 임의 상속으로 모든 상태에서 가능하다고 해석하지 않음. 순서는 의미 없음. when 생략은 추가 관측 조건이 정의되지 않았다는 뜻이지 무조건 실행 가능이 아님. 목적 화면이 확인되지 않았지만 저장 효과가 기록된 경우에만 to를 생략하고 effect 보존. 행동/목적/효과 모두 미관측인 가상 전이는 만들지 않음.
- `rules`는 입력 값 제약·표시/활성·복합 조건 및 계산(탈잉 가격 등)을 표현. 단순 UI 의존 관계를 transitions에 반복하지 않음. 대표 서비스 해제 차단처럼 이미 있는 rule에 관측 메시지 보완. rules 및 transitions는 독립 실행 가능한 DSL/validator로 확정하지 않음.
- `results[register|update|delete|query]`: target, 필요시 플랫폼 고유 conditions, outcomes[]. outcome은 result, 필요시 when(적용 범위), checks[{screen,condition}]. V02의 23개 결과 종류 보존. outcomes=[]는 현 근거로 완료 결과 정의를 확정하지 못함; 업무 미지원 확정 아님. 임시 저장/심사 접수/공개, 프로필/서비스/상품, 무료/유료를 혼동하지 않음. 부분 전이 존재가 업무 완료·지원·권한·실행 허용을 뜻하지 않음. 결과 기준은 화면 이동과 별개로 정확한 대상에서 확인.
- 화면 구조에 접근·조작 코드(Playwright locator/selector)는 저장하지 않음. 실행환경에서 현재 화면/실제 상태/승인된 목표에 따라 경로 선택 및 각 단계 확인. 쓰기·삭제·비용·로그인 및 동일 대상·권한·불명 결과 정책은 기존 시스템 계약. 관측된 액션도 승인 이전 실행 금지. 업무 그래프 탐색/공통 규칙 실행기 신규 구현 없음.
- 모든 필드·조건은 기존 관측 범위이며 전체 서버 집행/동작 가능성 보장 아님. 모든 화면·전이를 채우기 위해 추가 조사하지 않으며, 필요한 경우에만 기존 원본을 우선 대조한다.

## 플랫폼별 주요 전이 및 검증 근거
- **크몽** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_크몽_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/kmong.json). 신규 폼과 기존 TEMP 편집을 구별. 제목 변경하기 자체가 임시 저장 쓰기 효과. 제출·취소는 보고된 상태 변화만 보존, 직접 화면 전이 미확인.
- **탈잉** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_탈잉_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/taling.json). 생성 클릭 자체가 임시 저장 클래스 생성(12/10 STEP02), 취소 후 목록 복귀(12/11 오전), 저장·미리보기·삭제 전이. 오픈 후 일정과 심사 제출 전이 미관측.
- **숨고** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_숨고_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/soomgo.json). 내 소개 저장 후 팝업 닫힘/프로필 반영, 상세 설명 동일값 저장 효과, 대표 서비스 해제 차단/선택 원복 후 활성 유지. 등록하기 결과 미확인.
- **프람피** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_프람피_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/prompie.json). 제목 확인→기본 정보, 가격 저장→저장 완료 알림, 기존 커리큘럼 수정 상태. 실제 추가/삭제 전이 없음.
- **뮬** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_뮬_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/mule.json). 저장→프리미엄 권유(이미 게시 효과), 무료 선택→상세, 삭제 확인→완료 알림→목록. 유료 결제 전이 없음.
- **힙합플레이야** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_힙합플레이야_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/hiphopplaya.json). 비로그인 분기, 실명 안내 확인이 게시를 이어가는 쓰기 효과, 삭제 후 글 없음 알림. 임시 저장 실제 효과는 미확인.
- **힙합LE** — [12/10 실제 수행 상세보고](https://github.com/ik-e/chaja-you/blob/cefa1aa3d12aa7268d88c5940847a84a6dea95dd/docs/members/R04/workspace/2026-12-10_R04_힙합LE_MVP5단계_실제진행_화면녹화_상세보고서.md), [통합 관측 사실](https://github.com/ik-e/chaja-you/blob/5397edcaf60caf5590481f76c975e37d8940e082/docs/artifacts/research/platform-reference-20261212/hiphople.json). 레슨 진입 초기값, 자동 저장 복구 확인, 직접 쓰기 등록, 삭제 후 일반 장터 목록. 복원/취소 실제 결과 미확인.

## 작성 검사
- [x] 7개 JSON 루트 screens/results만, workflow/path/steps 없음
- [x] V02 입력 정의 175개 이름·타입·제약·조건·의미·반복 정보 전부 일치
- [x] 복합 조건 20개 유지 및 숨고 대표 서비스 차단 메시지 보완
- [x] 4개 업무 × 7플랫폼 결과 정의, 기존 23개 관측 결과 이름 유지
- [x] 크몽 제목 변경 쓰기 및 기존 TEMP 적용 범위
- [x] 탈잉 생성과 취소 전이·임시 저장 효과 구별
- [x] 탈잉 오픈 후 일정 탭 이동·심사 제출의 미관측 전이를 만들지 않음
- [x] 숨고 서비스 추가 선택과 실제 등록 분리
- [x] 프람피 가격 저장 안내와 신규 생성/삭제 미관측 구분
- [x] 뮬 저장 시 게시 효과·무료 선택·삭제 확인 팝업 구분
- [x] 힙합플레이야 실명 안내 확인이 실제 게시 효과를 가짐
- [x] 힙합LE 자동저장 복구 결과 미추정 및 일반 장터와 레슨 목록 분리
- [x] 효과만 확인된 전이에 가짜 목적 화면 미생성
- [x] 누락된 결과를 임의로 완료 결과로 추가하지 않음

7개 JSON 파싱, 175개 필드 V02 내용 전체 일치, 20개 규칙, 화면/부모/규칙/결과 참조 검사. 28개 업무 결과 대상 및 23개 결과 이름 유지. 전이의 근거는 고정 커밋의 기존 팀원 보고·관측 사실; 이번 세션은 기록을 재구성한 자체 검토이지 원본 영상 전수 재생이나 독립 실행 아님. 실제 DB/JSON schema/에이전트 실행/CI/실제 플랫폼 입출력·서버 제약 검증 미수행. 확인되지 않은 화면·조건은 그대로 유지.
