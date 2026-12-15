# V05.3 — 22개 복합 규칙 대응 검토

원본은 기존 6개 *.audit.json 및 고정된 조사 자료(아래 REVIEW.md 참조). 표는 설계 표현 가능성 검토이며 실제 완전한 변환이 아님.

| 근거 ID | 관측 내용 | 표현 위치 | 보류 |
|---|---|---|---|
| K-C01 | 카테고리 활성·하위 분류/다음 버튼 | item requires(값 비교) 또는 대상 자체 활성 확인; choices/when/checks/writes 유지 | 실제 선택 상자·오류 locator 미확인 |
| K-C02 | 모집 형태 복수 선택 충돌 | input.constraints/관측 충돌 | 서버 허용 cardinality 미확인 |
| K-C03 | 온라인/오프라인/협의 여부 | item requires의 단순 비교 및 AND 가능; 상세 주소 필수는 constraints.when | 같은 행 실제 locator 및 값 미확인 |
| K-C04 | 패키지 ON/OFF | 스위치 비교로 추가 사용 조건 표현 가능; STANDARD에 중복 조건 금지; 활성화 결과는 checks | 등급별 실제 locator·복원 미확인 |
| K-C05 | 준비물·강의실·옵션 | 개별 체크/선택값 비교 가능; 입력 제약은 별도 | 하위 입력·실제 활성 조건 미확인 |
| K-C06 | 활성 등급의 수정 횟수 | 복합 조건은 constraints.when 및 표시 결과 checks; 실제 대상의 존재/활성 여부로 사용 판단 | 집합 참조 대상 미확인; 추가 requires로 집계가 반드시 필요하다면 별도 근거와 확장 필요 |
| K-C07 | FAQ/요청사항 추가 행 | 행 locator 및 required/count 제약 | 목록·행 locator 미확인 |
| K-C08 | 요약·커리큘럼·시간표 | 입력 count/length; 시간 조합은 조건부 제약 검토 | 시작·종료 관계 미확인 |
| K-C09 | 동적 금지어 | input.constraints; requires 범위 아님 | 갱신 및 일치 규칙 미확정 |
| K-C10 | 독립 쓰기 경계 | outcomes.checks/writes | 요청 범위와 실제 값 변화 구분 |
| K-C11 | 카테고리 변경 확인 | action.outcomes | 실제 변경·저장 미확인 |
| K-C12 | 스크롤과 펼침 | checks / item의 표시·활성 확인; 필요 시 단순 상태 비교 | 펼침 경로 부분 확인 |
| SOOMGO-P07.1.1#cross_rule:1 | 선택 수 및 버튼 활성 | checks; 상한은 확인 시 input.constraints | 3/20 표시를 강제 상한으로 해석 금지 |
| SOOMGO-P07.1.2#cross_rule:2 | 대표 서비스 해제 차단 | outcomes.checks; 차단 자체를 requires로 변환하지 않음 | 일반 제거·저장 미확인 |
| SOOMGO-P08#cross_rule:3 | 서비스별 질문지 | 서비스 선택 비교로 추가 조건 표현 가능; 질문별 input | 정확한 질문 locator/저장 미확인 |
| PROMPIE-P15.1#cross_rule:1 | 상위 분류/하위 목록 | 선택값 비교 가능; 하위 목록/선택지는 read/choices | 하위 locator 미확인 |
| PROMPIE-P17#cross_rule:2 | 단계별 제목/설명 | 반복 item/constraints | 행 범위·전체 폼 미확인 |
| PROMPIE-P19.1#cross_rule:3 | 복수 가격 행 | 동일 행 locator 변수; 값 제약 및 checks | 행 식별 및 서버 추가·삭제 미확인 |
| MULE-P04#cross_rule:1 | 필수 표시/메인사진 기본값 | constraints 및 저장 결과 checks | 서버 동작 미확인 |
| HIPHOPPLAYA-P05.1#cross_rule:1 | 설문·경고·시리즈 하위 폼 | 실제 기존 6개 requires 전부 단순 eq로 변환 | DOM 유일성 및 서버 집행 미확인 |
| HIPHOPLE-P05.2#cross_rule:1 | 진입별 초기 분류 | outcomes.checks | 정확한 작성 URL 미확인 |
| HIPHOPLE-P05.1#cross_rule:2 | 자동 저장 복구창 | dialog locator 및 action 결과 | 복원 여부·URL 미확인 |

별도 선행요건 KM-READY-01: 신규 생성/심사 제출 전 로그인·전문가 인증 완료·프로필 완료. 화면 관측 위치가 다른 경우 `l.page_url` + 실제 `locator`/`read`/`property`로 같은 계정·세션의 유효 관측값을 참조할 수 있음. 완료 조건의 정확한 locator/값, 관측 유효기간 및 미완료 계정 차단 위치 미확인. 구체적 실행 requires로 승격하지 않음. 요청 대상 ID·계정·사용자 승인 및 위험 쓰기 통제는 실행 범위의 불변조건이며 본 비교식으로 대체하지 않음.
