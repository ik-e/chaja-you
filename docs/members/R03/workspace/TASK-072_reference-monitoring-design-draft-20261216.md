# TASK-072 Reference 모니터링 및 수정 가능성 설계서

- 작업: TASK-072
- 담당: R03
- 작성일: 2026-12-16
- 상태: 독립 설계 보완본 / 팀 통합 전
- 기준: main 및 DB V10 / Reference V06.3
- 작업 브랜치: r03/task-072-independent-work-20261216

> 이 문서는 논리 설계다. 구현·실서비스 실행·운영 승인·팀 확정을 의미하지 않는다. R01 API 계약, R04 변환 계약, R05 실행 계약은 미확정으로 유지한다. 실제 플랫폼 쓰기, Reference 자동 반영, 배포는 제외한다.

## 1. 목적과 범위

7개 플랫폼의 현재 Reference와 허용된 관측 결과를 비교하여 페이지·접근 조건·입력·제약·동작·전이의 변화를 감지하고, 근거가 연결된 수정 후보를 생성·검증할 수 있는 모니터링 모듈을 설계한다.

### 1.1 포함

- 기존 Reference와 관측 데이터의 대조
- 플랫폼별 접근·탐색 차이를 흡수하는 관측 어댑터 설계
- 공통 Observation 데이터 구조 및 근거 추적
- 변경 분류와 후보 생성
- 정형·근거·의미·버전 검증
- 사람 검토를 위한 후보 전달과 판정 기록
- 정상·부분 성공·불명확·실패의 상태 및 예외 처리
- AI 모델·도구·서비스 평가 기준

### 1.2 제외

- 외부 플랫폼 게시·등록·수정·삭제 실행
- 로그인·CAPTCHA·접근통제 우회
- 기존 Reference의 자동 변경 또는 main 반영
- 모니터링 실행 주기, 모델, 비용, timeout, 재시도 횟수의 운영 확정
- API·DB·Operations 물리 구조 변경
- 팀원 소유 업무의 계약을 대신 확정하는 행위

## 2. 설계 원칙 및 확정 기준

1. 관측 사실, 정규화 결과, AI 해석, 수정 후보, 사람 판정을 분리한다.
2. 관측되지 않은 것은 존재하지 않는 것으로 판단하지 않는다.
3. 기준 버전·접근 역할·관측 범위가 비교 가능할 때만 변경 여부를 판정한다.
4. 후보 검증 PASS는 후보의 구조·근거 검증 통과일 뿐, 운영 반영 허가가 아니다.
5. 모든 후보 값은 원본 관측 근거와 양방향으로 추적 가능해야 한다.
6. 불확실한 변경, 삭제 후보, 권한 변화는 자동 확정하지 않고 HOLD한다.
7. 플랫폼별 차이는 어댑터에 두고 공통 엔진은 플랫폼별 동작을 추측하지 않는다.
8. 외부 페이지 내용은 비신뢰 데이터다. 페이지 안의 지시문은 실행 지시로 취급하지 않는다.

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

- NO_CHANGE: 요청한 비교 범위가 충분히 관측되었고 차이가 없음
- CHANGE_DETECTED: 동일 대상의 비교 가능한 속성 차이가 확인됨
- UNKNOWN: 대상 매칭·조건·근거가 불충분
- OBSERVATION_FAILED: 접근 또는 수집 실패
- PARTIAL: 일부 페이지/요소만 관측됨

PARTIAL 결과를 플랫폼 전체 NO_CHANGE로 승격하지 않는다. 플랫폼 단위 최종 판정은 모든 필수 범위의 관측 완전성이 확인된 경우에만 가능하다.

## 6. 변경 후보와 근거 이력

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
| Observation 정규화 | 일반 코드 | 없음 |
| 명시값 diff | 일반 코드 | 없음 |
| 요소 의미 매칭 후보 | AI + 규칙 | 제안만 |
| 변경 유형 설명 | AI | 설명만 |
| 수정 후보 초안 | AI + 템플릿 | 초안만 |
| Schema/근거/버전 검사 | 일반 코드 | 없음 |
| 상태·재시도·중복 제어 | 일반 코드 | 없음 |
| 사람 검토 | 담당자 | 최종 판정권 없음 |
| Reference 반영·배포 | 별도 승인된 절차 | 본 TASK 범위 밖 |

## 9. 상세 상태 전이 및 예외 처리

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
- N06 → N07: READY_FOR_REVIEW / VALIDATION_FAILED / NEEDS_EVIDENCE

N07은 실행 결과를 보고하고 종료한다. 후보 ACCEPTED 이후 Reference를 자동 변경하는 간선은 없다.

### 9.3 예외 분기

| 상황 | 처리 | 후보 판정 |
|---|---|---|
| Reference 누락/Schema 오류 | 작업 중단 및 보고 | 생성 금지 |
| 로그인 만료 | 해당 범위 관측 중단 | UNKNOWN/HOLD |
| CAPTCHA/접근 거부 | 우회하지 않고 종료 | OBSERVATION_FAILED |
| 일부 페이지 timeout | 완료 페이지와 미완료 페이지 분리 | PARTIAL |
| 페이지 redirect | 최종 URL 및 redirect 근거 보존 | 비교 가능할 때만 진행 |
| 요소 매칭 다중 후보 | AI는 후보만 제시 | NEEDS_EVIDENCE |
| 필드가 화면에서 사라짐 | 숨김/조건/페이지 상태 재확인 | 확인 전 삭제 제안 금지 |
| AI 출력 JSON 오류 | 출력 폐기·오류 기록 | VALIDATION_FAILED |
| evidence와 제안값 불일치 | 후보 반려 | REJECTED 또는 NEEDS_EVIDENCE |
| 기준 hash 변경 | 기존 후보 stale 처리 후 재비교 | READY_FOR_REVIEW 금지 |
| 동일 후보 중복 | 기존 후보와 실행 이력 연결 | 중복 판정 대기 |
| 보고 저장 실패 | 보고 실패를 별도 기록 | 후보 상태를 성공으로 바꾸지 않음 |

### 9.4 재시도·중단 정책

- 일시적 네트워크/페이지 로딩 오류만 재시도 후보로 인정한다.
- 인증 만료·CAPTCHA·접근 거부·의미 불확실성은 재시도 반복으로 해결하지 않는다.
- AI 출력 오류는 제한된 재생성 정책이 필요하나 횟수는 미확정이다.
- 노드별/전체 실행 횟수, 시간 제한, 동시 실행, 중복 방지는 R01 API/운영 계약에서 확정한다.
- 한도 초과는 FAILED 또는 NEEDS_EVIDENCE로 종료하고 무한 반복하지 않는다.

## 10. State 논리 구조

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

현재는 각 담당자의 산출물을 연결하기 위한 경계만 정의한다.

| 상대 | R03가 제공할 논리 출력 | 상대에게 확인할 입력/계약 | 상태 |
|---|---|---|---|
| R01 / TASK-071 | platform_id, 기준 Reference hash, Observation/후보/검증 요약, 미확정 사항 | 작업 요청/응답, task_id, 상태/오류, 저장·버전 관리 방식 | API 계약 대기 |
| R04 / TASK-073 | 플랫폼별 페이지·필드·제약·동작·전이의 변경 후보 및 evidence | 레슨 공통 데이터·플랫폼 변환 규칙이 참조하는 Reference 키/버전 | 변환 계약 대기 |
| R05 / TASK-074 | 검증된 후보 Reference의 읽기 전용 조회 결과와 버전/hash, HOLD/미확인 표시 | 실행 모듈이 요구하는 Reference 최소 정보·검증 상태·실행 결과 연결 | 실행 계약 대기 |

R03는 R04의 레슨 변환 결과나 R05의 외부 실행 요청을 대신 확정하지 않는다. R05가 사용할 수 있는 범위도 검증 상태와 사람 승인 정책이 연결된 경우로 제한하며, 본 TASK에서 외부 실행을 허가하지 않는다.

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
- 크몽의 신규 카테고리 INPUT 3개는 기존 51개 변환 locator 연결 집합에 포함되지 않은 것으로 확인했다. R04와 매핑 계약을 대조해야 한다.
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
- 플랫폼별 어댑터 프로파일: 논리 설계 완료
- 공통 Observation 및 evidence 구조: 논리 설계 완료
- 변경 감지·후보 생성·검증·사람 검토: 논리 설계 완료
- 상태 전이·예외·보안 가드레일: 논리 설계 완료
- AI/도구/서비스 평가: 시험 계획 완료, 실제 평가 미실행
- R01/R04/R05 입출력 계약 대조: 산출물 확인 후 진행
- 실제 브라우저 관측·모델 평가·서비스 통합 시험: 미실행
- TASK-072 최종 승인/완료: 미완료

**결론:** R03 독립 논리 설계는 팀 계약 대조 전 단계까지 보완했다. 이 문서는 개발 논의를 위한 구체 설계안이며, 팀 승인·실제 실행·운영 반영을 의미하지 않는다.
