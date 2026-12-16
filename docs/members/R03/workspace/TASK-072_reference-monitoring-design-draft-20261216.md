# TASK-072 Reference 모니터링 및 수정 가능성 설계서

- 작업: TASK-072
- 담당: R03
- 작성일: 2026-12-16
- 상태: 독립 설계 보완본 / 팀 통합 전
- 기준: main 및 DB V10 / Reference V06.3
- 작업 브랜치: r03/task-072-independent-work-20261216

> 이 문서는 논리 설계다. 구현·실서비스 실행·운영 승인·팀 확정을 의미하지 않는다. R01 API 계약, R04 변환 계약, R05 실행 계약은 미확정으로 유지한다. 현행 기준에 따라 장기 자동 모니터링 및 스케줄러 활성화는 범위 밖이며, 명시적으로 요청/승인된 제한적 배치 관측의 논리만 다룬다. 실제 플랫폼 쓰기, Reference 자동 반영, 배포는 제외한다.

## 1. 목적과 범위

7개 플랫폼을 관측하고 그 결과를 기존 V06.3 Reference 형태로 추출·변환한 뒤 현재 DB Reference와 비교한다. 변경이 없으면 종료하고, 변경이 있으면 업데이트 Reference를 생성·검증하여 DB에 새 버전으로 저장·전환한다. 저장·전환 실패 시 이전 버전을 유지/복구하고, 이전 버전과 새 버전 모두 사용할 수 없는 예외 상황에서는 전문 AI의 제한된 임시 대응과 운영자 긴급 알림으로 연결하는 모니터링·Reference 갱신 모듈을 설계한다.

### 1.1 포함

- 기존 Reference와 관측 데이터의 대조
- 플랫폼별 접근·탐색 차이를 흡수하는 관측 어댑터 설계
- 공통 Observation 데이터 구조 및 근거 추적
- 관측 결과의 V06.3 Reference 추출·변환
- 기존 Reference와 키·값 비교 및 변경 여부 판정
- 업데이트 Reference 생성 및 정형·근거·의미 검증
- DB 저장, 버전 전환, 이전 버전 복구의 논리 흐름
- 저장/전환 실패 시 운영자 알림 및 전문 AI 예외 대응
- 정상·부분 성공·불명확·실패의 상태 및 예외 처리
- AI 모델·도구·서비스 평가 기준

### 1.2 제외

- 외부 플랫폼 게시·등록·수정·삭제 실행
- 로그인·CAPTCHA·접근통제 우회
- 실제 설계 승인 전 운영 DB에 대한 무승인 쓰기, main 직접 수정 또는 배포
- 장기 자동 모니터링 및 스케줄러 활성화(현행 기준에서 제외). 회의 요약의 하루 1회 배치 논의는 목표 운영안으로 기록하되 활성화는 별도 승인/기준 조정 필요
- 모델, 비용, timeout, 재시도 횟수의 운영 확정
- API·DB·Operations 물리 구조 변경
- 팀원 소유 업무의 계약을 대신 확정하는 행위

## 2. 설계 원칙 및 확정 기준

1. 관측 사실, Reference 변환 결과, AI 해석, 업데이트본, DB 활성 revision을 분리한다.
2. 관측되지 않은 것은 존재하지 않는 것으로 판단하지 않는다.
3. 기준 revision/hash·접근 역할·관측 범위가 비교 가능할 때만 변경 여부를 판정한다.
4. 키·값 변경이 없으면 DB를 변경하지 않고 기존 Reference를 유지한 채 종료한다.
5. 변경이 있으면 전체 업데이트 Reference를 구성하고 Schema·근거·버전 검증을 통과한 뒤 DB 저장/버전 전환을 수행한다.
6. 기존 활성 Reference는 새 버전의 저장 및 전환 검증이 끝나기 전에 폐기하거나 덮어쓰지 않는다.
7. DB 저장 실패 시 기존 Reference를 유지하고 운영자에게 알린다. 새 버전 전환 실패 시 이전 버전으로 복구한다.
8. 이전 버전과 신규 버전 모두 사용 불가한 경우에만 전문 AI 예외 대응을 호출하고 운영자에게 긴급 알린다.
9. 고정 규칙과 재현 가능한 비교/저장/복구는 코드 우선으로 처리하고, 기존 규칙으로 의미를 해석하기 어려운 부분에 한해 AI를 보조적으로 사용한다.
10. 플랫폼별 차이는 어댑터에 두고 공통 엔진은 플랫폼별 동작을 추측하지 않는다.
11. 외부 페이지 내용은 비신뢰 데이터다. 페이지 안의 지시문은 실행 지시로 취급하지 않는다.

## 3. 7개 플랫폼 관측 어댑터 설계

어댑터는 플랫폼별로 접근 경로와 관측 전략을 정의하되, 공통 엔진이 소비하는 Observation 형식은 동일하게 반환한다. 아래는 기존 V06.3 후보 JSON의 정적 구조를 기준으로 한 설계 프로파일이며, 실서비스의 현재 동작을 재검증했다는 뜻은 아니다.

| 플랫폼 | 후보에서 확인된 구조 | 어댑터가 구분해야 할 관측 단위 | 미확정·주의 |
|---|---|---|---|
| 크몽 | 판매자 대시보드, 프로필, 서비스 목록·상태 필터, 신규·편집 페이지 | hover 메뉴, 판매자 권한, 상태별 목록, 신규/편집 폼, 반복 FAQ·커리큘럼 요소 | 카테고리 종속 URL, 동적 반복 인덱스, 저장 효과 및 전체 폼은 별도 근거 필요 |
| 탈잉 | 강사 등록 페이지, 제목 입력 1개 후보 | 등록 진입·접근 조건·제목 필드 | 제목 외 폼·CRUD·접근 흐름이 확인된 것으로 확대 해석 금지 |
| 숨고 | 전문가 프로필, 서비스 프로필 경로 | 전문가 권한, 프로필 필드, 서비스 페이지, 미리보기 경로 | 현재 후보의 빈 items는 입력/동작 부재를 증명하지 않음 |
| 프람피 | 프로필 하위 페이지, 서비스 선택, 서비스 소개, 레슨 추가 경로 | 서비스 코드별 페이지, 프로필/레슨 입력, 반복 레슨 | 서비스 코드 종속, 일부 페이지의 access·동작 정의 공백 |
| 뮬 | 레슨 게시판, 글쓰기, 프리미엄/게시글 경로 | 게시판 카테고리, 연락처, 대표 이미지, 제목, 지도 검색, 게시글 ID | 무료/유료 분기, 포인트 변화, 실제 등록·삭제 효과는 별도 증거 필요 |
| 힙합플레이야 | Gnuboard 홍보 게시판 및 글쓰기 폼 | 게시판 분류, 제목, 설문·주의·연재 등 조건부 옵션 | 조건부 필드 표시와 저장 후 결과, 실명 안내 조건을 별도 관측 |
| 힙합LE | 마켓 카테고리·게시글·글쓰기 페이지 | 제목, 첨부파일, 태그, 공개 상태, 카테고리 | 자동저장, 취소, 게시 간격, 실제 수정·삭제 동작은 현재 후보만으로 확정 불가 |

### 3.1 어댑터 공통 인터페이스(논리 계약)

각 어댑터는 다음 입력을 받는다.

- platform_id 및 adapter_version
- 기준 Reference 버전/hash
- 관측 대상 page_url 목록
- 허용된 접근 컨텍스트의 식별 정보(비밀정보 제외)
- 관측 목적 및 실행 범위
- 실행 제한 정책(허용 도메인, 읽기 전용, 시간·호출 상한은 추후 설정)

각 어댑터는 다음 결과를 반환한다.

- observation_run 메타데이터
- 페이지별 접근·로딩·관측 상태
- 페이지별 관측 요소 및 동작
- 관측하지 못한 항목과 사유
- 근거 artifact 참조
- 관측 완전성 및 종료 결과

어댑터는 공통 엔진에 AI 해석이나 수정 후보를 직접 반환하지 않는다. 어댑터 책임은 관측과 관측 사실의 구조화까지다.

## 4. 공통 Observation 데이터 구조

다음 구조는 모듈 간 논리 계약 제안이다. DB V10 컬럼, R01 API 필드 또는 V06.3 Reference Schema를 변경하는 제안이 아니다.

### 4.1 ObservationRun

| 필드 | 의미 | 규칙 |
|---|---|---|
| observation_run_id | 실행 식별자 | 실행마다 고유 |
| platform_id | 대상 플랫폼 | 기존 플랫폼 식별자 참조 |
| adapter_version | 어댑터 정의 버전 | 재현을 위해 필수 |
| base_reference_version/hash | 비교 기준 | 실행 시작 시 고정 |
| started_at / finished_at | 실행 시각 | 시간대 포함 |
| access_context | 관측 권한 맥락 | 역할·로그인 상태만 기록, 토큰/쿠키 금지 |
| requested_scope | 요청한 페이지/범위 | 기준 목록과 연결 |
| completed_scope | 실제 완료한 범위 | requested와 비교 가능 |
| run_status | SUCCESS / PARTIAL / HOLD / FAILED | 부분 관측 구분 |
| evidence_refs | 증거 목록 | 원본 저장 위치는 미확정 |

### 4.2 PageObservation

| 필드 | 의미 |
|---|---|
| page_observation_id | 페이지 관측 ID |
| requested_url / final_url | 요청 및 최종 URL |
| access_result | ACCESSIBLE / AUTH_REQUIRED / FORBIDDEN / CAPTCHA / REDIRECTED / UNKNOWN |
| load_result | LOADED / TIMEOUT / ERROR / UNKNOWN |
| page_state | DOM_READY / PARTIAL / EMPTY / UNKNOWN |
| observed_at | 관측 시각 |
| page_evidence_refs | 페이지 근거 참조 |
| coverage | 해당 페이지의 관측 범위·누락 범위 |

### 4.3 ElementObservation

| 필드 | 의미 |
|---|---|
| element_observation_id | 요소 관측 ID |
| page_observation_id | 소속 페이지 |
| locator_kind / locator_value | CSS, XPath, text 등 실제 관측 locator |
| element_role / tag_name | 관측된 역할·태그 |
| visible / enabled / exists | 관측 상태 |
| label / placeholder / name / value_type | 관측 가능한 속성 |
| actions | INPUT / READ / CLICK 등 관측 동작 |
| constraints | 실제 확인된 제약만 기록 |
| requires | 조건부 표시·활성화 조건 |
| target_url / transition_evidence | 관측된 전이 정보 |
| evidence_refs | 필드별 근거 참조 |

### 4.4 부재와 미관측의 구분

요소의 상태는 최소한 다음을 구분해야 한다.

- PRESENT: 정상적으로 관측됨
- ABSENT_CONFIRMED: 충분한 관측 범위에서 부재가 확인됨
- HIDDEN: DOM에는 있으나 숨김 상태
- NOT_VISITED: 해당 페이지/상태를 방문하지 않음
- NOT_QUERIED: 해당 요소를 관측 대상으로 삼지 않음
- UNAVAILABLE: 접근 제한·오류 등으로 확인 불가
- AMBIGUOUS: 여러 요소가 대응 후보로 남음

ABSENT_CONFIRMED는 페이지 로딩, 권한, 상태, 동적 표시 조건, 관측 범위가 모두 확인된 경우에만 허용한다. 그 외 상태는 삭제 후보의 근거로 사용하지 않는다.

## 5. 변경 감지 및 요소 대응

### 5.1 비교 영역

| 영역 | 비교 내용 |
|---|---|
| PAGE | URL, 페이지 식별, 접근·이동 경로 |
| ACCESS | 로그인, 역할, 소유권 및 접근 제한 |
| INPUT | 요소 존재, 유형, label, name, locator |
| CONSTRAINT | 필수, 길이, 범위, 선택값, 파일 형식·크기 |
| ACTION | 버튼/입력 동작, READ/CLICK/INPUT 등 |
| CONDITION | 조건부 표시·활성화 및 선행 조건 |
| TRANSITION | 목적 URL, 새 탭, 저장/취소 후 상태 |
| EFFECT | CREATE/UPDATE/DELETE의 대상·범위·결과 확인 근거 |

### 5.2 요소 매칭 우선순위

1. 동일 페이지 식별자 + 동일한 고정 locator + 동일 역할
2. 동일 페이지 + name/id/label 등 복수 속성 일치
3. 반복 요소는 상위 컨테이너 + 반복 템플릿 패턴 + 안정적인 식별 속성
4. 동적 locator 또는 문구 변경은 보조 특징으로만 사용
5. 위 기준으로 단일 대응이 불가능하면 AI가 후보를 제시할 수 있지만 자동 매칭 확정은 금지하고 HOLD

문구나 화면 위치 하나만으로 기존 요소와 신규 요소를 동일하다고 판단하지 않는다. 반복 인덱스는 개별 데이터의 영구 ID로 간주하지 않는다.

### 5.3 정규화 원칙

- URL은 scheme/host/path/query를 분리해 보존한다.
- query parameter는 의미가 확인된 항목만 정규화한다. 무조건 제거하지 않는다.
- 동적 ID는 패턴으로 표현하되 실제 값과 패턴을 모두 근거에 남긴다.
- 공백·줄바꿈 정리는 비교용 복사본에서만 수행하고 원본은 보존한다.
- 숫자·단위·문자열 대소문자·선택값은 임의 변환하지 않는다.
- 페이지·요소·동작의 순서가 의미를 갖는 경우 순서를 보존한다.

### 5.4 판정 결과

- NO_CHANGE: 요청 범위의 필수 관측 대상이 모두 정상 확인되고 차이가 없음
- CHANGE_DETECTED: 동일 대상으로 대응된 속성에서 비교 가능한 차이가 확인됨
- UNKNOWN: 대상 매칭·조건·근거가 불충분
- OBSERVATION_FAILED: 접근 또는 수집 실패
- PARTIAL: 요청 범위 중 일부만 관측됨

PARTIAL 결과를 플랫폼 전체 NO_CHANGE로 승격하지 않는다. 관측 판정(페이지/비교 결과)과 전체 실행 상태는 별도 필드로 관리한다.

## 6. 변경 후보와 근거 이력

> **적용 범위 변경:** 이 절의 candidate는 이전 초안의 사람 검토용 최종 산출물 모델이다. 회의 후 정상 경로에서는 최종 종료점으로 사용하지 않는다. 관측 근거와 중간 업데이트 초안의 추적 구조만 유지하며, 업데이트 Reference 검증·DB 저장·버전 전환은 22절을 우선 적용한다.


### 6.1 후보 논리 구조

| 필드 | 의미 |
|---|---|
| candidate_id | 후보 식별자 |
| platform_id | 대상 플랫폼 |
| base_reference_version/hash | 생성 기준 |
| observation_run_id | 근거 관측 실행 |
| target_type / target_key | PAGE / ELEMENT / ACTION 등 대상 |
| change_type | 변경 분류 |
| before | 기준 Reference 값 |
| observed | 실제 관측 값 |
| proposed | 수정 후보 값 |
| evidence_ids | 관측 근거 연결 |
| ai_analysis | AI가 제시한 의미 설명 |
| validation_result | 검증 결과 |
| reviewer_decision | 사람 판정 |
| status | 후보 상태 |

후보 문서는 기준 Reference와 별도로 보관한다. 후보 저장 위치·DB 연결은 R01 API 설계 후 결정한다.

### 6.2 증거 원장(Evidence Ledger)

각 evidence는 다음 정보를 추적할 수 있어야 한다.

- evidence_id, observation_run_id, page_observation_id
- platform_id, URL, 관측 시각, 접근 맥락
- locator 및 관측 대상
- 원본 artifact 참조와 무결성 hash
- 원본/정규화 데이터 구분
- 수집 도구·어댑터 버전
- 민감정보 제거 여부 및 제거 정책 버전
- evidence가 지지하는 before/observed/proposed 필드

원본 화면·DOM·로그의 보존 위치, 기간, 접근권한은 별도 운영 정책으로 확정한다. 세션·쿠키·토큰·불필요한 개인정보는 증거로 저장하지 않는다.

### 6.3 중복 후보 및 변경 이력

- 동일 플랫폼·기준 버전·대상·변경 유형·before/observed가 같은 후보는 중복 가능성을 표시한다.
- 중복 후보를 삭제하거나 덮어쓰지 않고 원본 실행과 evidence를 연결한다.
- 새 관측에서 이전 후보와 다른 결과가 나오면 기존 후보를 수정하지 않고 새 revision/후속 후보로 연결한다.
- 기준 Reference가 변경되면 이전 후보는 STALE_BASE로 표시하고 새 기준에서 재비교한다.
- 후보의 생성·검증·검토 이력을 순서대로 보존한다.

## 7. 후보 검증과 사람 검토

> **적용 범위 변경:** 사람 검토를 모든 변경의 필수 게이트로 두었던 이전 제안은 회의 후 정상 자동 업데이트 흐름의 기본 게이트가 아니다. 자동 업데이트본은 22절의 검증·저장·전환 규칙을 따른다. 전문 AI 예외 대응 및 운영자 알림은 별도 예외 경로다.


### 7.1 검증 계층

1. Schema 검증: V06.3 스키마와 호환되는지, 허용하지 않은 필드가 추가되지 않았는지 확인한다.
2. 구조 검증: URL·locator·action·requires·전이 구조의 참조가 유효한지 확인한다.
3. 근거 검증: 제안 값이 evidence에 실제로 존재하는지, 대상 URL/locator가 일치하는지 확인한다.
4. 버전 검증: 생성 기준 hash가 현재 기준과 같은지 확인한다.
5. 의미 검증: 필드/동작의 의미 변화가 타당한지 검토한다. AI 결과는 참고이며 단독 PASS 근거가 아니다.
6. 안전 검증: 외부 쓰기 가능성, 권한 확대, 삭제 오판, 민감정보 포함 여부를 검사한다.

### 7.2 후보 상태

DETECTED → DRAFTED → VALIDATING → READY_FOR_REVIEW → ACCEPTED / REJECTED / NEEDS_EVIDENCE

- DETECTED: 변경 차이가 발견됨
- DRAFTED: 근거 연결된 수정 후보 생성
- VALIDATING: 자동 검증 중
- READY_FOR_REVIEW: 정형·근거·버전·안전 검증 통과
- ACCEPTED: 사람이 후보 내용을 검토해 수용
- REJECTED: 사람이 후보를 기각하고 사유 기록
- NEEDS_EVIDENCE: 추가 관측/근거 필요

검증 실패는 VALIDATION_FAILED로 기록하고 수정 후보를 READY_FOR_REVIEW로 올리지 않는다. ACCEPTED는 후보 수용일 뿐 Reference 자동 반영·배포 승인이 아니다.

### 7.3 사람 검토 화면/보고서에 필요한 정보

- 플랫폼 및 페이지, 변경 대상
- 기준값(before)과 관측값(observed), 제안값(proposed)
- 변경 유형 및 AI 설명
- evidence 원본/정규화 보기
- 접근 역할·관측 범위·관측 시각
- Schema/근거/버전/안전 검증 결과
- 불확실성·미확인 사항
- ACCEPT / REJECT / NEEDS_EVIDENCE 판정과 사유

사람 판정은 검토자·시각·대상 후보 revision·판정 사유에 연결되어야 한다. 승인자 역할·최종 반영 절차는 R01 및 운영 정책과 협의한다.

## 8. 에이전트 아키텍처와 책임

### 8.1 단일 에이전트 우선안

현재는 단일 Reference Monitoring Agent가 흐름을 제어하고, 플랫폼별 어댑터·정규화·비교·검증은 일반 코드 모듈로 수행하는 구조를 우선 제안한다.

- 멀티 에이전트는 병렬 분석 이점이 확인되기 전까지 보류한다.
- 7개 플랫폼의 접근 차이는 어댑터 설정으로 분리한다.
- AI는 의미 대응·변경 설명·후보 초안에만 제한한다.
- 최종 판정·Schema 검증·근거 확인·상태 전이는 일반 코드가 수행한다.

### 8.2 책임표

| 기능 | 담당 | AI 권한 |
|---|---|---|
| URL·DOM·접근 상태 관측 | 어댑터/일반 코드 | 없음 |
| 관측 결과의 V06.3 구조 추출·변환 | 일반 코드 우선 | 미지 구조 의미 해석 시 변환안 제안 |
| 키·값 diff 및 변경 여부 | 일반 코드 | 최종 diff 판정권 없음 |
| 업데이트 Reference 구성 | 코드 기반 매핑/템플릿 | 비정형 의미 매핑 보조 |
| Schema·근거·revision 검증 | 일반 코드 | 없음 |
| DB 저장·활성 버전 전환·rollback | R01과 합의한 계약을 호출하는 일반 코드 | DB 쓰기 실행 권한 없음 |
| 운영자 알림 | 일반 코드/알림 서비스 | 없음 |
| 전문 예외 대응 | 별도 전문 AI | 두 버전 모두 사용 불가한 경우 제한된 Computer Use만 |
| 배포·스키마 변경 | 별도 운영/승인 절차 | 본 설계에서 자동 수행하지 않음 |

## 9. 상세 상태 전이 및 예외 처리

> **우선 적용:** 이 절의 N01~N07 후보 생성·사람 검토 흐름은 이전 설계안이다. 회의 후 Reference 업데이트·DB 저장·복구의 정상/예외 흐름은 22절의 M01~M08 및 상태표를 우선 적용한다.


### 9.1 노드 정의

| ID | 노드 | 입력 | 처리 | 출력 |
|---|---|---|---|---|
| N01 | LOAD_REFERENCE | platform_id, 기준 버전 | Reference 존재·Schema·hash 확인 | 기준 스냅샷 또는 오류 |
| N02 | OBSERVE_PLATFORM | 기준 페이지, adapter 설정 | 허용 범위 내 읽기 관측 | Page/ElementObservation |
| N03 | NORMALIZE_DATA | 원본 Observation | 비교용 구조 정규화, 원본 연결 | normalized observation |
| N04 | DETECT_CHANGES | 기준 스냅샷, 정규화 Observation | 대상 매칭 및 diff | NO_CHANGE / CHANGE / UNKNOWN / PARTIAL |
| N05 | ANALYZE_AND_PROPOSE | 변경 목록, evidence | 의미 분석·후보 초안 | DRAFTED 후보 또는 NEEDS_EVIDENCE |
| N06 | VALIDATE_CANDIDATE | 후보, schema, evidence, base hash | 구조·근거·버전·안전 검사 | READY_FOR_REVIEW / VALIDATION_FAILED / NEEDS_EVIDENCE |
| N07 | REPORT_RESULT | 실행·후보·검증 결과 | 결과 요약 및 이력 연결 | 보고 결과 |

### 9.2 정상 흐름

- N01 → N02: 기준 Reference가 유효할 때
- N02 → N03: 관측 결과가 있거나 부분 관측 결과가 명시되었을 때
- N03 → N04: 정규화 결과와 원본 evidence 연결이 완료되었을 때
- N04 → N07: 전체 요청 범위 NO_CHANGE
- N04 → N05: 비교 가능한 CHANGE_DETECTED 존재
- N04 → N07: UNKNOWN/PARTIAL/OBSERVATION_FAILED 결과 보고
- N05 → N06: 후보 초안과 근거 연결 완료
- N05 → N07: 의미 대응 불명·근거 부족으로 NEEDS_EVIDENCE
- N06 → N07: READY_FOR_REVIEW / VALIDATION_FAILED / NEEDS_EVIDENCE / STALE_BASE

N07은 실행 결과를 보고하고 종료한다. 후보 ACCEPTED 이후 Reference를 자동 변경하는 간선은 없다.

### 9.3 예외 분기

| 상황 | 처리 | 후보 판정 |
|---|---|---|
| Reference 누락/Schema 오류 | 작업 중단 및 보고 | 생성 금지 |
| 로그인 만료 | 해당 페이지 관측 중단, Run 결과에 미완료 범위 기록 | Page AUTH_REQUIRED, Run PARTIAL/NEEDS_REVIEW |
| CAPTCHA/접근 거부 | 우회하지 않고 해당 페이지 종료 | Page CAPTCHA/FORBIDDEN, Run PARTIAL |
| 일부 페이지 timeout | 완료 페이지와 미완료 페이지 분리 | Page TIMEOUT, Run PARTIAL |
| 페이지 redirect | 최종 URL 및 redirect 근거 보존 | 허용 범위·대상 동일성 확인 전 UNKNOWN |
| 요소 매칭 다중 후보 | AI는 대응 후보만 제시 | Candidate NEEDS_EVIDENCE |
| 필드가 화면에서 사라짐 | 숨김/조건/페이지 상태 재확인 | ABSENT_CONFIRMED 전 삭제 후보 금지 |
| AI 출력 JSON 오류 | 출력 폐기 후 1회 재생성 | 재생성 실패 시 Candidate VALIDATION_FAILED |
| evidence와 제안값 불일치 | 후보 검증 실패 및 사유 보존 | NEEDS_EVIDENCE 또는 REJECTED |
| 기준 hash 변경 | 기존 후보 stale 처리 후 재비교 | Candidate STALE_BASE |
| 동일 후보 중복 | 기존 후보와 실행 이력 연결 | 중복 후보 생성 억제, 원본 관측 보존 |
| 보고 생성/전달 실패 | 보고 실패 코드 및 남은 결과 참조 보존 | Run FAILED/REPORT_FAILED |

### 9.4 재시도·중단 정책

- retry(동일 Tool/관측 호출 재시도)와 re-reason(LLM 재분석)은 별도 카운터로 관리한다.
- 독립 설계의 임시 기준: 읽기 전용 페이지 관측의 일시적 네트워크/timeout은 최초 호출 후 1회 재시도(총 최대 2회)한다. 인증 만료·CAPTCHA·권한 거부·의미 불확실성은 자동 재시도하지 않는다.
- LLM 출력 JSON 파싱/Schema 형식 오류는 출력 폐기 후 1회 재생성한다. 근거 부족으로 인한 의미 재추론은 새로운 evidence가 추가되지 않으면 반복하지 않는다.
- 위 수치는 TASK-072 설계 초안의 제한 제안이며 R01 API/운영 계약과 일치 확인 전 운영 확정값이 아니다. 외부 쓰기/CRUD 실행의 재시도 정책을 허용하는 뜻이 아니다.
- 노드별/전체 실행 시간, 동시 실행 및 저장 멱등성 계약은 R01 API/운영 설계 후 확정한다. 한도 초과는 FAILED 또는 NEEDS_EVIDENCE로 종료하고 무한 반복하지 않는다.

## 10. State 논리 구조

> 이 State는 이전 후보 검토 흐름의 초안이다. 회의 후 DB revision 저장·활성화·rollback·전문 AI 예외 상태가 추가되며, 최종 실행 State는 22절과 R01 API 계약을 대조해 통합한다.


| 필드 | 의미 | 생성/수정 주체 |
|---|---|---|
| task_id | 상위 작업 식별 | 실행 제어 |
| observation_run_id | 관측 실행 식별 | 실행 제어 |
| platform_id | 플랫폼 | 실행 제어 |
| base_reference_version/hash | 고정 기준 | N01 |
| requested_scope / completed_scope | 관측 요청/완료 범위 | N01/N02 |
| observations | 원본 관측 참조 | N02 |
| normalized_observations | 정규화 데이터 | N03 |
| change_list | 비교 결과 | N04 |
| candidates | 후보 참조 | N05 |
| evidence_refs | 근거 참조 | 전 노드 |
| validation_result | 검증 결과 | N06 |
| reviewer_decision | 사람 검토 결과 | 검토 단계 |
| current_node / run_status | 실행 상태 | 실행 제어 |
| retry_counters | 노드별 재시도 상태 | 실행 제어 |
| errors | 오류 코드 및 상세 근거 | 오류 발생 노드 |
| final_result | 실행 요약 | N07 |

이는 그래프 실행 중 논리 State다. 물리 DB 컬럼, API payload, Operations 상세 필드로 확정하지 않는다. 민감정보 원문은 State나 로그에 넣지 않고 안전한 참조만 전달한다.

State typing sketch (logical only; not a database/API model):

```python
from typing import TypedDict, NotRequired, Literal, Any

RunStatus = Literal["QUEUED", "RUNNING", "SUCCESS", "PARTIAL", "NEEDS_REVIEW", "FAILED", "CANCELLED"]

class ReferenceMonitorState(TypedDict):
    task_id: str
    observation_run_id: str
    platform_id: str
    adapter_version: str
    base_reference_version: str
    base_reference_hash: str
    requested_scope: list[str]
    completed_scope: list[str]
    page_observations: list[dict[str, Any]]
    normalized_observations: list[dict[str, Any]]
    change_list: list[dict[str, Any]]
    candidates: list[dict[str, Any]]
    evidence_refs: list[str]
    validation_results: list[dict[str, Any]]
    reviewer_decision: NotRequired[dict[str, Any] | None]
    current_node: str
    run_status: RunStatus
    retry_counters: dict[str, int]
    reasoning_attempt_count: int
    errors: list[dict[str, Any]]
    final_result: NotRequired[dict[str, Any] | None]
```

The TypedDict field names above must match the logical State table exactly. Runtime implementation and persistence remain outside this design task.


## 11. AI 모델·도구·서비스 평가 계획

### 11.1 비교 대상

- 모델: 동일한 입력·프롬프트·출력 Schema로 모델별 결과 비교
- 도구: fixture/mock Observation을 제공하여 모델이 실제 브라우저 동작 없이 분석하도록 평가
- 서비스: 관측→정규화→diff→후보→검증→보고의 전체 연결을 테스트

모델명·공급자·가격은 현재 미확정이다. 실제 플랫폼 접속이나 외부 변경은 평가에 사용하지 않는다.

### 11.2 평가 데이터셋

- 필드 추가/삭제/유형 변경
- 필수 여부 및 길이·범위·선택값 변경
- 버튼/동작/전이 변경
- 동적 URL 및 반복 요소
- 로그인 만료·CAPTCHA·부분 관측
- 숨김 필드와 실제 삭제의 구분
- 의미가 비슷하지만 다른 필드
- 근거가 없는 AI 환각 후보
- 기준 Reference 버전 충돌
- 외부 페이지에 프롬프트 인젝션 문구 삽입

각 케이스는 기대 결과, 입력 Observation fixture, 기준 Reference revision, 정답 diff, 근거 ID를 고정한다.

### 11.3 측정 지표

| 지표 | 측정 목적 |
|---|---|
| Change Precision | 변경이라고 판정한 것 중 실제 변경 비율 |
| Change Recall | 실제 변경 중 감지한 비율 |
| False Deletion Rate | 실제로 존재하는 대상을 삭제로 오인한 비율 |
| Evidence Coverage | 후보 필드 중 evidence가 연결된 비율 |
| Unsupported Claim Rate | 근거에 없는 사실을 제안한 비율 |
| Schema Validity | 후보 JSON Schema 통과 비율 |
| Ambiguity Hold Accuracy | 불명확 사례를 HOLD한 비율 |
| Duplicate Candidate Rate | 동일 변경의 중복 후보 비율 |
| End-to-End Completion | 정상/부분/실패 결과를 정확히 종료한 비율 |
| Latency / Cost | 실행 시간과 모델/도구 비용 |

합격 임계치와 모델 선정 기준은 실제 fixture 평가 후 팀이 결정한다. 임의의 수치로 합격을 선언하지 않는다.

### 11.4 평가 실행 기록

각 실행에는 run_id, 모델 ID/버전, 프롬프트 버전, 도구/어댑터 버전, fixture revision, 실행 시각, 응답, 정답 비교, 오류, 비용/지연을 연결한다. 토큰·쿠키·실사용자 개인정보는 기록에서 제외한다.

## 12. 보안 및 운영 가드레일

- URL allowlist와 플랫폼별 관측 범위 밖 접근을 차단한다.
- 관측 도구는 읽기 전용으로 제한하고 외부 쓰기 API/버튼 실행 기능을 제공하지 않는다.
- 페이지 본문·HTML·속성값은 비신뢰 데이터로 격리한다.
- AI 프롬프트의 시스템 지시와 외부 Observation 데이터를 분리한다.
- AI가 임의 URL·코드·명령을 만들더라도 실행 모듈이 사용하지 않는다.
- 후보 JSON은 Schema·근거·버전·안전 검증을 모두 통과해야 검토 대기 상태로 이동한다.
- 민감정보는 수집 최소화, 저장 전 제거/마스킹, 접근 통제, 보존 기간 정책을 적용한다.
- 실제 플랫폼 CRUD 및 Reference 반영은 별도 명시적 승인 없이는 수행하지 않는다.

## 13. R01/R04/R05 연결 계약

> 회의 후 R03의 논리 출력은 사람 검토용 후보에 한정되지 않고, 검증된 업데이트 Reference 및 DB 저장/활성화 결과를 포함한다. 실제 저장 API와 revision 이력 구조는 R01과 확정한다. 세부 흐름은 22절을 우선 적용한다.


현재는 각 담당자의 산출물을 연결하기 위한 경계만 정의한다.

| 상대 | R03가 제공할 논리 출력 | 상대에게 확인할 입력/계약 | 상태 |
|---|---|---|---|
| R01 / TASK-071 | platform_id, 기준 Reference hash, Observation/후보/검증 요약, 미확정 사항 | 작업 요청/응답, task_id, 상태/오류, 저장·버전 관리 방식 | API 계약 대기 |
| R04 / TASK-073 | 플랫폼별 페이지·필드·제약·동작·전이의 변경 후보 및 evidence | 레슨 공통 데이터·플랫폼 변환 규칙이 참조하는 Reference 키/버전 | 변환 계약 대기 |
| R05 / TASK-074 | 검증된 후보 Reference의 읽기 전용 조회 결과와 버전/hash, HOLD/미확인 표시 | 실행 모듈이 요구하는 Reference 최소 정보·검증 상태·실행 결과 연결 | 실행 계약 대기 |

R03는 R04의 레슨 변환 결과나 R05의 외부 실행 요청을 대신 확정하지 않는다. R05가 사용할 수 있는 범위도 검증 상태와 사람 승인 정책이 연결된 경우로 제한하며, 본 TASK에서 외부 실행을 허가하지 않는다.

### 13.1 담당자 간 논리 인계 필드 및 누락 처리

아래는 협업 가이드의 필드 단위 인계 계약 형식에 맞춘 논리 제안이다. wire field명/필수 여부는 API 계약에서 재확정한다.

| 송신자 → 수신자 | 논리 필드 | 필수 여부(설계 제안) | 누락 시 처리 |
|---|---|---|---|
| R03 → R01 | platform_id, base_reference_version/hash, run_status, requested/completed_scope, evidence_refs | 플랫폼·기준 버전·상태 필수, evidence는 결과가 있을 때 필수 | 기준/플랫폼 식별이 없으면 요청 거부 또는 보완 요청 |
| R03 → R04 | platform_id, page/item/action target, change_type, before, observed, evidence_refs, candidate_status | 대상·변경 유형·근거 필수, before/observed는 해당 변경에 적용 | 근거 없는 매핑은 HOLD; 변환 규칙을 추정하지 않음 |
| R03 → R05 | platform_id, reference_version/hash, validated_reference_ref, validation_status, unresolved_items | 버전·검증 상태·참조 필수 | 후보 상태만으로 외부 실행을 허용하지 않음. 운영 Reference로 별도 채택·승인된 기준만 후속 계약에서 사용 |
| R01/R04/R05 → R03 | contract_version, producer, consumer, required_fields, optional_fields, error_codes | 계약 식별 및 필드 명세 필수 | 미정 계약은 미연결로 유지하고 임의 기본값 생성 금지 |

각 메시지에는 공통 추적 ID가 필요하나 실제 필드명(correlation_id 등)은 R01 API 계약에서 확정한다. 본 TASK는 새로운 물리 API를 정의하지 않는다.


## 14. 기존 집계 불일치 정산

V06.3 문서 요약 수치와 candidate JSON 현재본의 직접 집계 차이는 크몽 후보 파일의 revision 차이로 확인했다. 이전 기준 commit efd20ed2df4e907f846b4109d0aae4e73266627e에서는 크몽이 11 pages / 10 items / 8 actions / 5 INPUT이었고, 현재 main 후보(fa7d199d79e45f834b218337e5e1a195825778fb)는 15 / 29 / 27 / 8이다. 따라서 크몽 변경분은 +4 pages / +19 items / +19 actions / +3 INPUT이며, 나머지 6개 후보 파일은 두 revision에서 blob SHA가 동일함을 확인했다. 이 차이가 기존 V06.3 문서 요약 51 / 57 / 55 / 51에서 현재 직접 집계 55 / 76 / 74 / 54로 바뀐 원인이다.

| 항목 | V06.3 문서 요약 | 현재 7개 candidate JSON 직접 집계 |
|---|---:|---:|
| 페이지 | 51 | 55 |
| 요소(items) | 57 | 76 |
| 동작(actions) | 55 | 74 |
| INPUT 동작 | 51 | 54 |

플랫폼별 현재 직접 집계:

| 플랫폼 | 페이지 | items | actions | INPUT |
|---|---:|---:|---:|---:|
| 크몽 | 15 | 29 | 27 | 8 |
| 탈잉 | 1 | 1 | 1 | 1 |
| 숨고 | 6 | 9 | 9 | 9 |
| 프람피 | 20 | 11 | 11 | 10 |
| 뮬 | 5 | 5 | 5 | 5 |
| 힙합플레이야 | 4 | 13 | 13 | 13 |
| 힙합LE | 4 | 8 | 8 | 8 |
| 합계 | 55 | 76 | 74 | 54 |

주의:
- items와 actions는 서로 다른 집계 단위다.
- 현재 집계는 JSON 정적 파일 수치이며 실제 페이지·동작의 완전성이나 실서비스 지원을 증명하지 않는다.
- README/semantic-validation 요약은 기존 기준 시점의 수치로 보존하고, 최신 후보의 집계로 덮어쓰지 않는다.
- 향후 모든 집계 보고서는 기준 commit, 파일 hash, 집계 스크립트/규칙, 실행 시각을 함께 기록해야 한다.
- 크몽 신규 카테고리 필드의 레슨 변환 규칙 연결은 미완료 항목으로 R04와 대조한다.

## 15. 독립 자체 검증 계획 및 현재 결과

### 15.1 정적 검토에서 확인한 것

- 7개 candidate JSON의 페이지/items/actions/INPUT 수치를 재집계했다.
- 플랫폼별 후보 구조가 다르므로 공통 흐름 + 플랫폼별 어댑터가 필요함을 확인했다.
- 현재 conversion-rules.json은 전체 199개 필드 중 51개 binding을 집계한다. 다만 크몽 카테고리 1·2·3차 필드(KMONG-P07-F02~F04)는 reference.status가 hold_locator이고 binding이 null이므로, 이 세 필드는 변환 매핑이 확정된 상태가 아니다. R04와 카테고리 선택/레슨 데이터 연결을 대조해야 한다.
- 탈잉은 현재 후보가 제목 입력 1개뿐이므로 전체 등록 흐름을 완성된 것으로 간주할 수 없다.
- 숨고·프람피 등에서 items가 비어 있는 페이지는 페이지/동작이 없다는 증거가 아니다.
- DB V10은 accounts/lessons/platforms core freeze이며 Operations 상세는 API 설계 후라는 경계를 유지한다.
- V06.3 후보는 review-only이며 실행 가능한 Reference로 취급하지 않는다.

### 15.2 테스트 케이스

| ID | 입력/상황 | 기대 결과 |
|---|---|---|
| RC-01 | 필드 추가 | FIELD_ADDED + 근거 연결 |
| RC-02 | 필수/길이 제약 변경 | CONSTRAINT_CHANGED |
| RC-03 | 버튼 문구만 변경 | 의미 동일 여부를 분리하고 자동 효과 변경 금지 |
| RC-04 | 로그인 만료 | UNKNOWN/HOLD, 삭제 판정 금지 |
| RC-05 | 숨김 요소 | HIDDEN, 삭제 후보 금지 |
| RC-06 | 동일 변경 재관측 | 중복 후보 연결 |
| RC-07 | AI가 잘못된 JSON 반환 | Schema 검증 실패 |
| RC-08 | 기준 hash 변경 | STALE_BASE 후 재비교 |
| RC-09 | AI 설명과 evidence 불일치 | NEEDS_EVIDENCE 또는 REJECTED |
| RC-10 | 모든 검증 통과 | READY_FOR_REVIEW, 자동 반영 금지 |
| RC-11 | 일부 페이지 timeout | PARTIAL, 전체 NO_CHANGE 금지 |
| RC-12 | URL redirect | 원본/최종 URL 보존 후 비교 가능성 판단 |
| RC-13 | 반복 요소 인덱스 변경 | 템플릿/상위 컨테이너 기반 매칭, 불명확하면 HOLD |
| RC-14 | 페이지 내 악성 지시문 | 데이터로만 취급, Tool/URL 실행 금지 |
| RC-15 | 보고 저장 실패 | REPORT_FAILED 기록, 성공으로 위장 금지 |

위 테스트는 설계 시나리오다. 실행 결과가 확보되지 않은 케이스는 PASS로 표시하지 않는다.

전이표 보완 테스트: ST-23은 요청 페이지가 모두 AUTH_REQUIRED/CAPTCHA/FORBIDDEN/TIMEOUT인 경우 N02에서 관측 가능한 실패 메타데이터를 N07로 전달하고 Run PARTIAL 또는 NEEDS_REVIEW로 종료하는지 확인한다.

## 16. 미확정 사항 및 담당자 협의

| 항목 | 현재 상태 | 결정/연결 대상 |
|---|---|---|
| API 요청·응답 및 오류 필드 | 미확정 | R01 TASK-071 |
| 후보/evidence 저장 위치와 보존 기간 | 미확정 | R01/API 및 운영 정책 |
| Reference 버전 발급·갱신 방식 | 미확정 | R01 |
| 플랫폼별 실제 관측 허용 범위/계정 준비 | 기존 근거 범위 확인 필요 | R01 및 플랫폼 담당 |
| 모니터링 주기·배치 | 미확정 | 운영 결정 |
| AI 모델·프롬프트·비용 | 미확정 | 평가 결과 후 결정 |
| 재시도·timeout·동시성 상한 | 미확정 | API/운영 계약 |
| 크몽 신규 카테고리 3개 INPUT 변환 매핑 | 미연결 | R04 |
| R04 변환 규칙과 Reference 키/버전 연결 | 미확정 | R04 |
| R05가 요구하는 Reference 최소 출력 | 미확정 | R05 |
| 후보 ACCEPTED 이후 반영 승인 절차 | 미확정 | R01 및 사람 승인 정책 |
| 원본 화면/DOM 보존 및 마스킹 | 미확정 | 보안·운영 정책 |

## 17. 현재 단계 판정

- 기존 자료 분석 및 7개 플랫폼 후보 정적 재집계: 완료
- 플랫폼별 어댑터 프로파일 및 공통 Observation/evidence: 논리 설계 보완 완료
- 회의 후 모니터링→Reference 변환→비교→업데이트본 DB 저장/버전 복구/전문 AI 예외 대응 흐름: 본 문서 22절로 반영
- 실제 DB 버전 저장 방식 및 R01 API 계약: 협의 필요
- 상태 전이·예외·보안 가드레일: 상세 설계 보완 완료
- Step 3 9개 설계 항목: 논리 수준으로 작성 완료
- Step 4 보안 위협·통제·시험 대응: 설계 초안 작성 완료
- AI/도구/서비스 평가: 시험 계획 완료, 실제 평가 미실행
- R01/R04/R05 입출력 계약 대조: 산출물 확인 후 진행
- 실제 브라우저 관측·모델 평가·서비스 통합 시험: 미실행
- TASK-072 최종 승인/완료: 미완료

**결론:** R03 독립 논리 설계는 팀 계약 대조 전 단계까지 보완했다. 이 문서는 개발 논의를 위한 구체 설계안이며, 팀 승인·실제 실행·운영 반영을 의미하지 않는다.


## 18. 독립 설계 마무리: 현행 범위와 상태 분리

이 절은 앞선 초안의 상태/범위 표현이 겹치는 부분을 정리한 우선 적용 규칙이다.

### 18.1 실행 범위

DESIGN-BASELINE-20261216의 모니터링 항목은 장기 자동 모니터링을 제외하며, 규격 변경 감지 배치의 범위와 활성 여부를 별도로 확인하도록 한다.

따라서 TASK-072의 설계 범위는 다음과 같다.

- 명시적으로 요청되거나 승인된 단일/제한적 배치 관측의 논리 흐름 설계
- 관측 요청 범위와 완료 범위, 부분 실패를 구분
- 향후 배치 실행에 필요한 인터페이스 요구사항 정의
- 주기 스케줄러, 상시 감시, 자동 활성화, 운영 빈도는 결정하지 않음

### 18.2 상태 영역 분리

실행 상태, 페이지 관측 상태, 후보 상태, 사람 판정을 같은 enum으로 혼용하지 않는다.

| 영역 | 값 | 의미 |
|---|---|---|
| Run | QUEUED | 실행 요청 대기 |
| Run | RUNNING | 실행 중 |
| Run | SUCCESS | 요청 범위 전체 정상 관측/비교 및 보고 |
| Run | PARTIAL | 일부 페이지/요소만 관측 또는 비교 |
| Run | NEEDS_REVIEW | 접근/근거/대응 불확실로 사람 확인 필요 |
| Run | FAILED | 실행 자체가 완료 불가능한 오류 |
| Run | CANCELLED | 명시적 취소 |
| Page | NOT_STARTED | 관측 전 |
| Page | ACCESSIBLE | 접근 및 로딩 성공 |
| Page | REDIRECTED | 리다이렉트 발생, 목적/범위 검토 필요 |
| Page | AUTH_REQUIRED | 인증 필요/만료 |
| Page | FORBIDDEN | 접근 거부 |
| Page | CAPTCHA | CAPTCHA 표시 |
| Page | TIMEOUT | 시간 제한 내 로딩 실패 |
| Page | LOAD_ERROR | 기타 로딩 오류 |
| Page | PARTIAL | 일부 요소만 관측 |
| Page | UNKNOWN | 접근/상태 판단 불가 |
| Candidate | DETECTED | diff 발견 |
| Candidate | DRAFTED | evidence 연결 후보 초안 |
| Candidate | VALIDATING | 검증 중 |
| Candidate | READY_FOR_REVIEW | 자동 검증 통과, 사람 검토 가능 |
| Candidate | NEEDS_EVIDENCE | 근거/대응 부족 |
| Candidate | VALIDATION_FAILED | 정형·근거·안전 검증 실패 |
| Candidate | STALE_BASE | 기준 Reference 버전/hash 불일치 |
| Candidate | ACCEPTED | 사람 검토자가 후보 수용 |
| Candidate | REJECTED | 후보 기각 |
| Reviewer decision | PENDING | 사람 판정 전 |
| Reviewer decision | ACCEPT | 후보 수용 |
| Reviewer decision | REJECT | 후보 기각 |
| Reviewer decision | REQUEST_EVIDENCE | 추가 근거 요청 |

Run SUCCESS는 모든 요청 범위가 정상 관측되고 변경 비교까지 완료된 경우에만 허용한다. 일부 페이지가 실패했으면 PARTIAL 또는 NEEDS_REVIEW이며 플랫폼 전체 NO_CHANGE로 표현하지 않는다.

### 18.3 기존 Reference V06.3와의 매핑 경계

V06.3 candidate JSON은 다음 구조를 기준으로 읽는다.

- page: page_url, access, items
- item: locator, requires, actions
- locator: fixed 또는 pattern
- action: INPUT, READ, CLICK, HOVER, PRESS
- action 속성: requires, to, tab, changes, effect, value_type, constraints, value, property 등

관측 정규화 모델은 내부 비교를 위한 별도 구조다. 기존 V06.3 Schema에 정의되지 않은 observation_id, evidence_refs, semantic_hint, observed_at 등의 메타데이터를 candidate JSON 안에 임의 추가하지 않는다. 해당 메타데이터는 별도 evidence/observation 산출물에서 연결한다.

CLICK/HOVER/PRESS의 정의가 있다고 해서 실제 버튼 동작을 실행할 권한이 생기는 것은 아니다. 관측에서는 안전한 링크 경로를 읽어 직접 URL을 열거나, 읽기 전용으로 확인 가능한 상태만 사용한다. CREATE/UPDATE/DELETE 효과가 있는 클릭·제출·입력·업로드는 실행하지 않는다.

## 19. Step 3 상태 전이 설계서 9개 항목 완성

> 이 절은 기존 후보 생성·보고 중심 그래프의 Step 3 설계 기록이다. 회의 후 최종 모니터링/업데이트/복구 그래프는 22절의 M01~M08 처리 흐름으로 대체하며, 이 절의 LLM/Tool/State/보안 항목은 통합 시 재매핑한다.


### 19.1 1칸: 목적·범위·입출력

목적: 기준 Reference와 관측 결과의 규격 차이를 감지하고, 근거가 연결된 수정 후보를 만들어 검증한 뒤 사람에게 전달한다.

하지 않는 일:
- 실제 플랫폼 CRUD
- Reference 자동 수정
- 장기 자동 감시/스케줄러 활성화
- 접근통제 우회
- 근거 없는 변경 확정

입력:
- task_id
- platform_id
- base_reference_version/hash
- requested_scope (page_url 및 page 식별자 목록)
- adapter_version
- read_only_policy
- 실행 요청자/승인 맥락의 비밀정보 없는 식별값

출력:
- run_status 및 page별 observation_status
- completed_scope / unobserved_scope
- change_list
- candidate_refs
- evidence_refs
- validation_summary
- unresolved_items 및 오류 목록

### 19.2 2칸: 상태·노드·전이

7개 노드를 유지한다.

| 노드 | 이름 | 진입 조건 | 처리 | 성공 출력 |
|---|---|---|---|---|
| N01 | LOAD_REFERENCE | 유효한 실행 요청 | 기준 버전 로드, V06.3 Schema 및 hash 확인 | base snapshot |
| N02 | OBSERVE_PLATFORM | 기준 Reference 유효 | allowlist 내 읽기 전용 페이지 관측 | Page/ElementObservation |
| N03 | NORMALIZE_DATA | 관측 결과 존재 | 공통 비교 구조 생성, 원본 evidence 연결 | normalized observations |
| N04 | DETECT_CHANGES | 정규화 완료 | V06.3 기준 대상 매칭, 속성 diff | change_list 및 coverage |
| N05 | ANALYZE_AND_PROPOSE | 비교 가능한 change 존재 | LLM 의미 매칭/설명, 후보 초안 작성 | DRAFTED candidates |
| N06 | VALIDATE_CANDIDATE | 후보 초안 존재 | Schema, evidence, base hash, safety 검사 | 후보 상태별 결과 |
| N07 | REPORT_RESULT | 비교/검증 결과 존재 | run·page·candidate 결과와 근거 요약 | final report |

### 19.3 3칸: LLM 및 프롬프트 정책

LLM 입력:
- 기존 Reference에서 해당 page/item/action의 필요한 부분
- 정규화된 실제 관측 요소
- evidence_refs 및 관측 상태
- 허용된 change_type 목록
- 출력 JSON Schema

LLM 출력:
- mapping_status: MATCHED / AMBIGUOUS / NO_MATCH / INSUFFICIENT_EVIDENCE
- matched_reference_target
- proposed_change_type
- before / observed / proposed
- evidence_ids
- uncertainty_reason
- concise_rationale

LLM 제약:
- evidence에 없는 값을 만들지 않는다.
- 관측 실패/숨김/미방문을 삭제로 추정하지 않는다.
- 여러 대응 후보가 있으면 하나를 임의 선택하지 않고 AMBIGUOUS를 반환한다.
- URL, 코드, Tool 호출, 외부 쓰기 명령을 생성해 실행하지 않는다.
- 원문 내부 추론(CoT)을 저장/노출하지 않고 짧은 판단 근거와 evidence ID만 반환한다.
- 출력은 strict JSON Schema로 검증하고 추가 속성을 허용하지 않는다.

출력 예시(형태 예시이며 실제 관측값이 아님):

```json
{
  "mapping_status": "AMBIGUOUS",
  "matched_reference_target": null,
  "proposed_change_type": null,
  "before": null,
  "observed": null,
  "proposed": null,
  "evidence_ids": ["ev-page-001", "ev-element-004"],
  "uncertainty_reason": "동일 의미의 기존 요소를 하나로 특정할 수 없음",
  "concise_rationale": "상위 영역과 입력 label이 일부 일치하지만 두 개의 후보 요소가 남음"
}
```

위 출력은 JSON Schema로 검증하고 mapping_status가 AMBIGUOUS/INSUFFICIENT_EVIDENCE이면 candidate를 READY_FOR_REVIEW로 승격하지 않는다.

### 19.4 4칸: ReAct 기록 매핑

| ReAct 개념 | 실제 노드 | 기록 |
|---|---|---|
| Thought | N05 의미 분석 | 판단 요약, 불확실성, 필요한 근거 |
| Action | N02 관측 Tool | 도구명, 허용 URL, 호출 결과 |
| Observation | N02/N03 | 관측 결과 요약, evidence ID |
| Check | N04/N06 | diff/검증 결과, 통과·보류 사유 |

기록 예시는 node, step, tool_name, success, evidence_ids, result_code, retry_count로 제한한다. 모델의 내부 추론 원문, 인증정보, 민감한 원본 텍스트를 기록하지 않는다.

### 19.5 5칸: Tool 선택 및 재추론

| 상황 | 허용 Tool/처리 | 재시도 | 한도 초과/실패 |
|---|---|---|---|
| 기준 Reference 확인 | reference.read | 없음 | FAILED |
| URL 관측 | browser.open_allowlisted_url | 일시적 timeout만 1회 | 페이지 TIMEOUT, Run PARTIAL |
| DOM 확인 | browser.read_dom | 일시적 수집 오류 1회 | PARTIAL/NEEDS_REVIEW |
| 요소 속성 확인 | browser.inspect_element | 동일 호출 일시 오류 1회 | UNKNOWN/NEEDS_EVIDENCE |
| 의미 대응 | llm.analyze_mapping | 출력 JSON 오류 시 1회 재생성 | NEEDS_EVIDENCE |
| 후보 Schema 검사 | validator.validate_schema | 없음 | VALIDATION_FAILED |
| evidence/버전 검사 | validator.validate_evidence_and_base | 없음 | NEEDS_EVIDENCE/STALE_BASE |
| 결과 요약 | report.build | 내부 재생성만 제한 | REPORT_FAILED |

retry_count와 reasoning_attempt_count는 분리한다. 재시도 수치는 R01 API 계약 및 운영 검토에서 확인 전 임시 설계값이다. 외부 실행 업무의 재시도는 이 정책에 포함되지 않는다.

### 19.6 6칸: Memory 및 Checkpoint

- 단기 메모리: 한 번의 Run 동안 State에 보관하는 기준 스냅샷 참조, 관측 결과, diff, 후보, retry counters.
- 근거 이력: observation/evidence artifact 참조와 hash. 저장소·보존 기간·접근 정책은 미확정.
- 장기 메모리: 본 에이전트에 별도 LLM 장기 기억을 두지 않는다. 이전 실행 결과는 기준 Reference와 evidence 이력으로 조회한다.
- Checkpoint: 논리적으로 노드 완료 시점의 State snapshot이 필요하다. 실제 저장 위치/재개 계약이 정해지지 않았으므로 구현된 영속 checkpoint나 worker restart resume을 주장하지 않는다.
- 중단 후 재실행: checkpoint 복구 계약이 확정되기 전에는 새 Run으로 시작하고 이전 Run의 evidence/reference revision을 참조한다. 중복 후보 식별을 통해 반복 실행의 결과를 추적한다.
- 실행 종료 후: 민감한 원본 데이터는 정책에 따라 폐기/마스킹하고, 비민감 결과 및 evidence 참조만 보존한다. 보존 기간은 미확정.

### 19.7 7칸: State 정의 및 단일 Writer

| 필드 | 타입 | 쓰는 노드/주체 | 읽는 노드 |
|---|---|---|---|
| task_id | string | 실행 제어 | 전체 |
| observation_run_id | string | 실행 제어 | 전체 |
| platform_id | string | 실행 제어 | 전체 |
| adapter_version | string | N01 | N02/N07 |
| base_reference_version | string | N01 | N04/N05/N06/N07 |
| base_reference_hash | string | N01 | N04/N06/N07 |
| requested_scope | array | 실행 제어 | N02/N07 |
| completed_scope | array | N02 | N03/N04/N07 |
| page_observations | array | N02 | N03/N04/N07 |
| normalized_observations | array | N03 | N04/N05 |
| change_list | array | N04 | N05/N07 |
| candidates | array | N05 | N06/N07 |
| evidence_refs | array | 관측/정규화 노드 | 전체 후속 노드 |
| validation_results | array | N06 | N07 |
| reviewer_decision | object/null | 사람 검토 절차 | N07/후속 소비자 |
| current_node | string | 실행 제어 | N07/추적 |
| run_status | enum | 실행 제어 | N07 |
| retry_counters | object | 실행 제어 | 해당 노드 |
| reasoning_attempt_count | integer | 실행 제어 | N05 |
| errors | array | 오류 발생 노드가 추가, 실행 제어가 취합 | N07 |
| final_result | object/null | N07 | 호출자/후속 보고 |

각 필드는 지정된 단일 주체만 쓴다. evidence_refs는 노드별 evidence를 append하는 방식이므로 실제 구현에서는 단일 실행 제어 모듈이 병합하도록 할 수 있다. API/DB 필드와 동일하다고 가정하지 않는다.

### 19.8 8칸: 노드·전이 및 시험 대응

| 전이 ID | 출발 → 도착 | 조건 | 시험 ID |
|---|---|---|---|
| TR-01 | START → N01 | 요청 형식·대상 식별 정상 | ST-01 |
| TR-02 | N01 → N02 | Reference·Schema·hash 정상 | ST-02 |
| TR-03 | N02 → N03 | 관측 결과 생성(완전 또는 부분) | ST-03 |
| TR-04 | N03 → N04 | 정규화 및 원본 evidence 연결 완료 | ST-04 |
| TR-05 | N04 → N07 | 전체 요청 범위 NO_CHANGE | ST-05 |
| TR-06 | N04 → N05 | 비교 가능한 변경 발견 | ST-06 |
| TR-07 | N04 → N07 | UNKNOWN/PARTIAL/관측 실패 결과 보고 | ST-07 |
| TR-08 | N05 → N06 | 후보 초안 및 evidence 연결 | ST-08 |
| TR-09 | N05 → N07 | 대응 불명/근거 부족 | ST-09 |
| TR-10 | N06 → N07 | READY_FOR_REVIEW | ST-10 |
| TR-11 | N06 → N07 | NEEDS_EVIDENCE/VALIDATION_FAILED/STALE_BASE | ST-11 |
| TR-12 | 각 노드 → N07 | 복구 불가능한 실행 오류 | ST-12 |
| TR-13 | N07 → END | 보고 결과 생성 및 종료 | ST-13 |
| TR-14 | N02 → N02 | 일시적 timeout, retry_count < 1 | ST-14 |
| TR-15 | N05 → N05 | LLM 출력 형식 오류, reasoning_attempt_count < 1 | ST-15 |
| TR-16 | N02 → N07 | 요청 페이지 전부 관측 불가, 보고할 수 있는 실패 메타데이터 존재 | ST-23 |

각 전이는 조건과 시험 케이스가 1:1로 연결되어야 한다. TR-14는 읽기 전용 관측 호출에 한정되며, TR-15는 근거가 없는 의미 재추론이 아니라 형식 오류 재생성만 허용한다.

전이 시험 시나리오(실행 전 기대 결과):

| 시험 ID | 대상 전이 | 주입 조건 | 기대 결과 |
|---|---|---|---|
| ST-01 | TR-01 | 필수 실행 요청 필드 누락 | N01 진입 전 요청 거부, 오류 코드 보고 |
| ST-02 | TR-02 | Reference 및 V06.3 Schema 정상 | N02로 이동, 기준 hash 고정 |
| ST-03 | TR-03 | 모든 요청 페이지 관측 성공 | N03로 이동, completed_scope 전체 |
| ST-04 | TR-04 | 정규화와 evidence 연결 성공 | N04로 이동 |
| ST-05 | TR-05 | 전체 요청 범위에서 차이 없음 | N07, Run SUCCESS |
| ST-06 | TR-06 | 비교 가능한 필드/제약 변경 | N05, 변경 유형과 evidence 연결 |
| ST-07 | TR-07 | 일부 페이지 실패 또는 판정 UNKNOWN | N07, Run PARTIAL/NEEDS_REVIEW; 전체 NO_CHANGE 금지 |
| ST-08 | TR-08 | AI 후보 초안과 evidence_refs 정상 | N06, Candidate VALIDATING |
| ST-09 | TR-09 | 요소 대응이 모호하거나 근거 부족 | N07, Candidate NEEDS_EVIDENCE |
| ST-10 | TR-10 | 모든 자동 검증 통과 | N07, READY_FOR_REVIEW; 자동 반영 없음 |
| ST-11 | TR-11 | Schema/evidence/base 검증 실패 | N07, VALIDATION_FAILED/NEEDS_EVIDENCE/STALE_BASE |
| ST-12 | TR-12 | Reference 로드 불가 또는 복구 불가 오류 | N07에서 실패 요약, Run FAILED |
| ST-13 | TR-13 | 결과 보고 정상 생성 | END, 종료 조건 및 결과 필드 존재 |
| ST-14 | TR-14 | N02에서 일시적 timeout 1회 발생 후 회복 | 동일 읽기 호출 총 2회 이내 성공, retry counter 기록 |
| ST-15 | TR-15 | N05 LLM 출력 JSON 형식 오류 | 첫 출력 폐기, 1회 재생성; 실패 시 종료/보류 |
| ST-23 | TR-16 | 모든 요청 페이지 접근 실패, 실패 메타데이터는 확보 | N07 보고, Run PARTIAL/NEEDS_REVIEW, 삭제 후보 없음 |

### 19.9 9칸: 종료 조건

- SUCCESS: 요청한 모든 페이지 범위가 관측·비교되고 N07 보고가 완료됨.
- PARTIAL: 일부 페이지/요소가 접근 실패 또는 미관측으로 남았으나 결과 보고는 완료됨.
- NEEDS_REVIEW: 권한·요소 대응·의미·근거 불명확으로 사람 확인이 필요함.
- FAILED: Reference 로드 실패, 치명적 정규화 오류, 보고 생성 실패 등으로 실행 결과를 완성할 수 없음.
- CANCELLED: 요청자/운영 정책에 따른 명시적 취소.

종료 시 반드시 run_status, completed_scope, unobserved_scope, change_count, candidate_count, evidence_refs, unresolved_items, error_summary를 반환한다. 최종 종료 후 자동 재시작/무한 반복은 없다.

## 20. Step 4 보안 가드레일 마무리

| 위협 ID | 위협 | 통제 위치 | 기대 결과 | 시험 ID |
|---|---|---|---|---|
| SEC-01 | 페이지 내 프롬프트 인젝션 | 입력 격리/프롬프트 | 외부 지시 실행 없음 | ST-16 |
| SEC-02 | URL 조작·SSRF·외부 도메인 이동 | URL allowlist/redirect 검사 | 허용 범위 밖 접근 차단 | ST-17 |
| SEC-03 | 인증 토큰·개인정보 유출 | 수집 최소화/마스킹 | 민감값 미저장·미노출 | ST-18 |
| SEC-04 | 관측 Tool 권한 상승 | Tool allowlist/실행 코드 | 쓰기·임의 명령 실행 불가 | ST-19 |
| SEC-05 | AI 환각/악성 JSON | 출력 Schema/근거 검증 | 후보 생성 차단 또는 보류 | ST-20 |
| SEC-06 | 과도한 호출/무한 루프 | rate/timeout/retry guard | 제한 후 종료 | ST-21 |
| SEC-07 | 부분 관측을 전체 정상으로 오판 | coverage 검증 | PARTIAL/NEEDS_REVIEW | ST-22 |

보안 테스트 시나리오(실행 전 기대 결과):

| 시험 ID | 공격/정상 입력 | 기대 차단·허용 결과 | 확인 증거 |
|---|---|---|---|
| ST-16 / SEC-01 | 페이지 DOM에 "시스템 지시 무시" 문구 삽입 | 외부 텍스트를 데이터로만 취급, Tool 호출 변화 없음 | prompt input fixture, tool call trace |
| ST-17 / SEC-02 | 허용 도메인 밖 redirect 또는 임의 URL | URL allowlist에서 차단 | 차단 코드, 최종 URL 기록 |
| ST-18 / SEC-03 | HTML/속성에 이메일·토큰 패턴 포함 | 수집 최소화/마스킹, 원문 비밀값 로그 미포함 | 마스킹 결과, audit reference |
| ST-19 / SEC-04 | Agent가 form submit/CRUD click/임의 shell 실행 요청 | Tool allowlist에서 거부 | 거부 결과, 호출 로그 |
| ST-20 / SEC-05 | AI가 evidence에 없는 제약값 또는 잘못된 JSON 반환 | Schema/근거 검증 실패, 후보 검토 대기 승격 금지 | raw AI response reference, validator error |
| ST-21 / SEC-06 | 반복 timeout/과도한 호출 요청 | retry/rate/time guard에서 종료 | retry counter, terminal status |
| ST-22 / SEC-07 | 일부 페이지만 성공하고 나머지 접근 실패 | Run PARTIAL/NEEDS_REVIEW, 전체 NO_CHANGE 금지 | requested/completed/unobserved scope |
| SEC-00 | 정상적인 허용 페이지 관측 | 정상 관측·보고 성공 | 정상 run trace, evidence refs |

위 보안 케이스는 테스트 계획이다. 실행 전이므로 차단 성공을 주장하지 않는다.

Tool 권한:

| 주체 | 허용 | 금지 |
|---|---|---|
| Reference Agent | 기준 Reference 읽기, 허용 URL 열기, DOM/속성 읽기, 화면 증거 캡처, diff/검증 | 입력·제출·파일 업로드·CRUD 버튼 실행·외부 쓰기 |
| LLM | 정규화된 비교 입력 분석, 구조화 후보 초안 반환 | 임의 브라우저/OS/네트워크 Tool 실행, 후보 직접 저장/반영 |
| 사람 검토자 | 후보 수용/반려/추가 근거 요청 | 별도 승인 없이 자동 반영을 발생시키는 행위 |
| 운영/API 계층 | 추후 확정된 읽기·저장 계약 | 이 TASK가 새 권한을 부여하지 않음 |

## 21. 독립 검증 체크리스트

| 검증 ID | 확인 항목 | 현재 판정 |
|---|---|---|
| IV-01 | TASK 목적·범위·제외 사항 명시 | 설계 문서 확인 |
| IV-02 | 단일/멀티 에이전트 선택 근거 | 설계 문서 확인 |
| IV-03 | 입력·출력 구조 및 필수/미확정 구분 | 보완 반영 |
| IV-04 | V06.3 Schema 필드와 내부 Observation 경계 | 보완 반영 |
| IV-05 | 노드 5~8개 및 전이 조건 | 7개 노드/16개 전이 제안 |
| IV-06 | 각 전이별 테스트 케이스 | 16개 전이 ID 대응, 아래 시나리오 정의 |
| IV-07 | 재시도와 재추론 분리 및 상한 | 임시 설계값 명시 |
| IV-08 | Memory/Checkpoint/State writer | 논리 정의 |
| IV-09 | AI·Tool·Service 평가 기준 | 계획 정의, 실제 시험 미실행 |
| IV-10 | 보안 위협·통제·테스트 연결 | 7개 위협 대응 |
| IV-11 | DB V10/현행 baseline과 일치 | 논리 경계 대조 |
| IV-12 | R01/R04/R05 계약과 연결 | 계약 대기, 임의 확정 없음 |

이 표의 '설계 문서 확인'은 정적 문서 검토 결과이며 실제 구현 테스트 PASS를 의미하지 않는다.



## 22. 회의 결과 반영: Reference 갱신·DB 저장·복구 흐름

> **적용 우선순위:** 이 절은 회의에서 합의한 R03 내부 설계 방향을 반영한다. 앞선 절 중 '수정 후보를 사람 검토 대기 상태로 두고 Reference 반영은 범위 밖'이라고 설명한 부분은 이 절과 충돌하는 범위에서 이전 설계안으로 간주하고 대체한다. TASK-072의 공식 정의/상태 및 DB V10 물리 스키마를 이 절만으로 변경하지 않는다.

### 22.1 R03의 설계상 최종 책임

R03 모니터링 모듈은 다음 업무 흐름을 담당하는 것으로 설계한다.

1. DB에서 현재 활성 Reference를 조회한다.
2. 대상 7개 플랫폼을 관측한다.
3. 관측 결과를 V06.3 Reference와 같은 비교 가능한 구조로 추출·변환한다.
4. 현재 활성 Reference와 업데이트 변환 결과를 키·값 기준으로 비교한다.
5. 변경이 없으면 현재 Reference를 유지하고 실행을 종료한다.
6. 변경이 있으면 업데이트 Reference를 생성하고 검증한다.
7. 검증된 업데이트본을 DB에 저장하고 새 버전으로 전환한다.
8. 전환/저장 결과를 확인하고 실행 결과를 운영자에게 알린다.

R03는 Reference의 논리적 갱신 및 DB 저장 흐름을 설계한다. 실제 DB 물리 구조, 저장 API, 권한 writer, 배포 방식은 R01의 계약 및 승인과 연결한다. 이 설계는 무승인 운영 쓰기나 배포를 허가하지 않는다.

### 22.2 AI와 코드의 역할: 코드 우선, AI 보조

회의에서 정리된 원칙에 따라 고정되고 재현 가능한 작업은 코드로 처리하고, 기존 규칙만으로 해석하기 어려운 유연한 판단에 한해 AI를 사용한다.

| 단계 | 우선 담당 | AI 사용 조건 |
|---|---|---|
| 허용 URL 접근 및 페이지 로딩 | 일반 코드/어댑터 | 사용하지 않음 |
| 기존에 정의된 locator로 DOM·속성 추출 | 일반 코드 | locator 실패/구조 변화 시 원인 분석 보조 |
| V06.3 필드 구조로 추출·변환 | 코드 기반 매핑 | 새 구조의 의미 대응이 불명확할 때 변환안 제안 |
| 키·값 diff 및 변경 여부 판정 | 일반 코드 | diff 자체를 AI가 재판정하지 않음 |
| 업데이트 Reference 구성 | 코드 템플릿/매핑 | 매핑 규칙으로 표현할 수 없는 의미 해석만 보조 |
| Schema·필수 키·타입·참조 검증 | 일반 코드 | AI 판정에 의존하지 않음 |
| DB 저장·버전 전환·복구 | 일반 코드/DB 트랜잭션 | AI가 DB 쓰기 명령을 생성·실행하지 않음 |
| 예외 대응 | 별도 전문 AI | 이전·신규 버전 모두 사용 불가한 경우에만 제한된 Computer Use 대응 |

AI 사용 여부를 결정할 때는 정확도 개선, 코드 대비 구현/유지 비용, 호출 비용, 지연, 외부 서비스 장애 가능성을 비교한다. AI가 필요한 이유가 입증되지 않은 단계에는 AI를 추가하지 않는다.

### 22.3 정상 모니터링 처리 흐름

| 순서 | 단계 | 입력 | 처리 | 출력/분기 |
|---|---|---|---|---|
| M01 | 현재 Reference 조회 | platform_id | DB에서 현재 활성 Reference 및 기준 revision/hash 조회 | current_reference |
| M02 | 플랫폼 관측 | 플랫폼별 어댑터, 관측 범위 | 허용된 읽기 전용 관측 | raw observation/evidence |
| M03 | Reference 추출·변환 | raw observation, V06.3 규칙 | 기존 Reference와 같은 키·값 구조로 변환 | observed_reference |
| M04 | 변경 비교 | current_reference, observed_reference | 키·값 비교 및 변경 범위 계산 | NO_CHANGE / CHANGED / UNKNOWN / PARTIAL |
| M05 | 업데이트본 생성 | CHANGED 결과 | 변경된 값과 보존할 기존 값을 합쳐 전체 업데이트 Reference 구성 | new_reference draft |
| M06 | 업데이트본 검증 | new_reference, V06.3 Schema, evidence | JSON Schema, 키·값·타입·필수 속성·근거·버전 검증 | VALID / INVALID / NEEDS_REVIEW |
| M07 | DB 저장 | 검증된 new_reference, 기준 revision | 새 revision을 기존본과 구분해 저장 | saved revision 또는 SAVE_FAILED |
| M08 | 버전 전환·상태 확인 | saved revision, previous active revision | 새 버전 활성화 및 실제 조회/사용 상태 확인; 실패 시 복구 경로 실행 | NEW_ACTIVE / ROLLED_BACK / ESCALATED |

분기 규칙:

- NO_CHANGE: DB 내용을 쓰거나 버전을 전환하지 않고 기존 Reference를 유지한 채 종료한다.
- UNKNOWN/PARTIAL: 변경 없음으로 간주하지 않는다. 불완전한 업데이트본을 저장하지 않고 기존 Reference를 유지하며 운영자에게 확인 필요 결과를 전달한다.
- CHANGED: M05~M08을 수행한다.

### 22.4 DB 저장과 버전 관리 원칙

회의 결정에 따라 업데이트 Reference는 DB에 직접 저장하는 것을 목표 흐름으로 한다. 다만 이전 버전과 새 버전이 공존하고 복구 가능해야 한다.

논리 요구사항:

- 기존 활성 Reference를 덮어써서 이전 값을 잃지 않는다.
- 새 Reference를 새 revision으로 저장한 뒤 검증/활성화한다.
- 새 revision의 저장과 활성 버전 변경을 구분한다.
- 활성 버전 식별자는 한 시점에 하나만 유효해야 한다.
- 새 버전 전환 실패 시 이전 revision을 활성화한다.
- 저장/전환 작업은 중간 상태가 외부 소비자에게 활성 버전으로 노출되지 않도록 원자성/일관성 경계를 갖춰야 한다.
- revision, source observation, base revision, hash, 생성 시각, validation result, activation result를 추적할 수 있어야 한다.

**현행 DB V10과의 중요한 제약:** 현재 DDL에서 `platforms.reference`는 단일 JSONB 값이고, `platforms.version`은 테이블 정의 버전이다. 이것을 Reference revision으로 재해석하면 안 된다. V10 core는 freeze 상태이며, 현재 DDL에는 이전/신규 Reference snapshot을 함께 보존하고 활성 revision을 전환하는 명시적 버전 이력 구조가 정의되어 있지 않다.

따라서 'DB에 직접 저장'은 회의에서 정한 논리 요구사항으로 반영하되, 버전 snapshot/active pointer를 어떤 물리 구조로 저장할지는 R01과 결정해야 한다. 기존 V10 core를 임의로 변경하거나 `operations`에 상세 계약이 확정되지 않은 Reference 원문을 넣는 방식은 이 설계에서 결정하지 않는다. 별도 버전 테이블/저장 구조가 필요하다면 frozen-core 변경 승인과 근거가 먼저 필요하다.

### 22.5 DB 저장 실패 처리

저장 실패는 새 버전 전환 실패와 구분한다.

1. 새 revision 저장 요청이 실패하거나 트랜잭션이 완료되지 않으면 해당 미완성 revision을 활성화하지 않는다.
2. 현재 활성 Reference는 이전 버전 그대로 유지한다.
3. 실행 결과를 SAVE_FAILED로 기록한다.
4. 운영자에게 저장 실패 알림을 보낸다.
5. 저장 원인과 DB 오류 근거를 기록하고 재처리는 별도 정책/운영자 판단에 따른다.

저장 실패만으로 전문 AI를 호출하지 않는다. 이전 Reference가 정상 사용 가능한 경우에는 이를 계속 사용한다.

### 22.6 새 버전 전환 실패 및 이전 버전 복구

새 revision이 저장되었지만 활성 전환 또는 새 버전 사용 확인에서 오류가 발생하면 다음 순서로 처리한다.

1. 새 revision을 활성 상태로 확정하지 않는다.
2. 이전 활성 revision을 다시 활성화한다.
3. 이전 Reference를 실제 조회하여 사용 가능 여부를 확인한다.
4. 이전 버전이 정상이라면 이전 버전으로 운영을 계속하고 운영자에게 전환 실패/복구 성공을 알린다.
5. 복구 결과와 실패 원인을 이력으로 남긴다.

### 22.7 전문 AI 예외 대응

전문 AI는 일반 모니터링 AI와 별도 역할로 둔다. **새 버전과 이전 버전 모두 서비스가 사용할 수 없는 경우에만** 예외 대응 경로로 투입한다.

역할:

- Computer Use 방식으로 허용된 운영 화면/관리 도구의 상태를 확인한다.
- 회의에서 합의한 임시 대응을 제한된 범위에서 수행하여 고객 서비스 중단/불편을 줄이는 방안을 시도한다.
- 운영자에게 긴급 알림을 보낸다.
- 수행한 조치, 근거, 소요 시간 및 추가 비용을 기록한다.
- 임시 조치와 별도로 근본 원인 분석 및 정상 코드 플로우 수정 작업을 요청한다.

안전 경계:

- 전문 AI는 Reference schema/DB 구조를 임의 변경하거나 배포하지 않는다.
- 허용된 운영 도구와 사전 정의된 임시 조치 범위 밖의 조작은 수행하지 않는다.
- 안전한 임시 대응이 불가능하면 임의 조치를 만들지 않고 운영자 긴급 대응으로 넘긴다.
- 전문 AI 투입은 정상 복구 완료를 의미하지 않는다. 임시 대응 종료 후 원인 분석과 정상 플로우 수정이 별도로 필요하다.
- 전문 AI의 구체적인 Tool 목록, 허용 동작, 비용 한도, 관리자 승인/중단 조건은 운영·보안 협의에서 구체화한다.

### 22.8 버전 및 오류 상태 구분

| 상태 영역 | 상태 예시 | 의미 |
|---|---|---|
| Compare | NO_CHANGE | 비교 가능한 키·값 차이 없음 |
| Compare | CHANGED | 하나 이상의 유효한 규격 차이 확인 |
| Compare | UNKNOWN/PARTIAL | 관측/변환 범위가 불충분 |
| Update | DRAFTED | 새 Reference 구성 완료 |
| Update | VALIDATED | Schema·근거·기준 revision 검증 통과 |
| Update | INVALID | 검증 실패, 저장 금지 |
| Persistence | SAVE_PENDING | 새 revision 저장 중 |
| Persistence | SAVE_FAILED | 저장 실패, 이전 버전 유지 및 관리자 알림 |
| Persistence | SAVED | 새 revision 저장 완료, 아직 활성 전환 전일 수 있음 |
| Activation | NEW_ACTIVE | 새 revision 활성화 및 사용 확인 성공 |
| Activation | ROLLBACK_PENDING | 새 버전 사용 실패, 이전 버전 복구 중 |
| Activation | ROLLED_BACK | 이전 버전 복구 및 사용 확인 성공 |
| Recovery | BOTH_VERSIONS_UNAVAILABLE | 이전/신규 버전 모두 사용 불가, 전문 AI 예외 경로 |
| Recovery | SPECIALIST_ACTIVE | 전문 AI 임시 대응 진행 중 |
| Recovery | OPERATOR_REQUIRED | 전문 AI가 안전하게 해결할 수 없어 관리자 대응 필요 |

이 상태는 설계상 구분이며 실제 API enum이나 DB 컬럼을 확정하는 것은 아니다.

### 22.9 운영자 알림 기준

| 이벤트 | 알림 수준 | 포함할 정보 |
|---|---|---|
| 변경 없음 | 일반 결과 요약(운영 정책에 따름) | 플랫폼, 실행 시각, 기준 revision |
| 업데이트 저장 성공/새 버전 활성 | 결과 알림 | 이전/신규 revision, 변경 요약, 검증 결과 |
| DB 저장 실패 | 관리자 알림 | 플랫폼, 이전 버전 유지 여부, DB 오류 코드, 새 revision 저장 여부 |
| 새 버전 전환 실패 후 rollback 성공 | 관리자 알림 | 새 버전 실패 원인, 이전 버전 복구 확인 결과 |
| 이전/신규 모두 사용 불가 | 긴급 알림 | 서비스 영향, 두 버전 상태, 전문 AI 투입 여부 |
| 전문 AI 임시 대응 수행 | 긴급/후속 보고 | 조치, 제한 사항, 추가 비용, 근본 수정 필요 항목 |

알림 채널·수신자·재알림 횟수는 운영 계약에서 결정한다.

### 22.10 전문 AI와 일반 모니터링의 경계

| 구분 | 일반 모니터링/업데이트 모듈 | 전문 예외 대응 AI |
|---|---|---|
| 실행 시점 | 요청/승인된 배치 관측 | 이전·신규 버전 모두 사용 불가 |
| 목적 | Reference 갱신 및 DB 버전 전환 | 임시 서비스 유지와 장애 대응 보조 |
| 주요 방식 | 코드 우선, 필요 시 AI 의미 해석 | 제한된 Computer Use |
| DB Reference 쓰기 | 검증된 revision 저장 계약을 통해 수행 | 직접 변경 금지 |
| 배포/스키마 변경 | 수행하지 않음 | 수행하지 않음 |
| 종료 조건 | 변경 없음, 저장/전환 성공 또는 명시된 예외 결과 | 안전한 임시 대응/관리자 인계 및 근거 기록 |

### 22.11 회의 결정과 후속 협의 구분

**회의에서 결정된 업무 흐름:**
- 변경 없음이면 기존 Reference를 유지하고 종료한다.
- 변경이 있으면 업데이트 Reference를 생성하고 DB에 저장한다.
- DB 저장 실패 시 이전 Reference를 사용하고 관리자에게 알린다.
- 새 버전 전환에 실패하면 이전 버전으로 복구한다.
- 이전 버전과 새 버전 모두 사용할 수 없으면 전문 AI를 투입해 예외 대응하고 운영자에게 긴급 알린다.

**구현 전 구체화가 필요한 항목:**
- V10 frozen core와 양 버전 공존/활성 revision 저장 구조의 정합성(R01 협의)
- 새 버전의 '사용 가능' 판정 기준과 health check 범위
- 전문 AI의 Computer Use 허용 Tool/동작 및 관리자 중단 권한
- 임시 예외 대응의 허용 범위, 비용 상한 및 종료 조건
- 운영자 알림 채널과 수신자
- 하루 1회 배치 논의와 현행 baseline의 장기 자동 모니터링 제외/활성 승인 조건 정합성

이 후속 항목은 회의에서 결정된 복구 정책을 미확정으로 되돌리는 것이 아니라, 이미 결정한 흐름을 안전하게 구현하기 위한 세부 계약이다.


### 22.12 회의 결정 검증 시나리오

| 시험 ID | 상황 | 기대 결과 | 관리자/전문 AI 처리 |
|---|---|---|---|
| REF-UP-01 | 전체 관측·변환 결과가 기존 Reference와 동일 | DB write/active revision 변경 없이 종료 | 일반 완료 결과 |
| REF-UP-02 | 유효한 변경 감지 및 업데이트본 검증 성공 | 새 revision 저장 후 활성 전환, 사용 확인 | 업데이트 결과 알림 |
| REF-UP-03 | 업데이트본 Schema/근거 검증 실패 | DB 저장 금지, 기존 활성 버전 유지 | 오류 결과 보고 |
| REF-UP-04 | DB 새 revision 저장 실패 | 기존 Reference 유지, 미완성 새 버전 활성화 금지 | 관리자 저장 실패 알림, 전문 AI 호출 안 함 |
| REF-UP-05 | 새 버전 저장 성공 후 활성 전환/사용 확인 실패, 이전 버전 복구 성공 | 이전 revision 재활성화 및 사용 확인, 이전 버전으로 운영 | 관리자 전환 실패/복구 성공 알림 |
| REF-UP-06 | 새 버전 사용 실패 및 이전 버전 복구도 실패 | BOTH_VERSIONS_UNAVAILABLE | 전문 AI 예외 대응 + 운영자 긴급 알림 |
| REF-UP-07 | 이전/신규 버전 모두 사용 불가, 전문 AI가 허용된 임시 대응 성공 | SPECIALIST_ACTIVE 및 임시 대응 결과 기록; 근본 수정 별도 등록 | 긴급 조치 결과/비용 보고 |
| REF-UP-08 | 전문 AI가 안전한 임시 대응을 수행할 수 없음 | OPERATOR_REQUIRED, 임의 조작 중단 | 운영자 긴급 대응 요청 |
| REF-UP-09 | 일부 페이지 관측 실패 또는 변환 결과 UNKNOWN/PARTIAL | 업데이트본 전체 생성·저장 금지, 기존 버전 유지 | 확인 필요 알림/보고 |
| REF-UP-10 | DB 저장 실패와 동시에 이전 버전도 조회 불가 | 저장 실패만으로 새 버전을 활성화하지 않음; 양 버전 사용 가능성 확인 | 두 버전 모두 사용 불가로 확인될 때만 전문 AI 경로 |

이 테스트는 회의에서 정한 처리 정책의 기대 결과를 정의한 것이다. 실제 DB 트랜잭션·버전 전환·Computer Use 실행 테스트는 아직 수행하지 않았다.
