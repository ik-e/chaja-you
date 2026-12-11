# 레슨 상세 설계 검증 — 2026-12-12

상태: **보완 필요 / 최종 채택 아님**. [검토 대상 고정 커밋](https://github.com/ik-e/chaja-you/tree/9352168c8bbddf90346606ba21dd7c9aad8715c9/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/)의 Content/Profile/Lesson/Package/Location/MaterialRef/Applied 등과 7개 V04 저장값·175개 대응표 검증. [상세 검증 JSON](lesson-detail-validation-20261212.json). 플랫폼 추가 조사·실행, 설계/DDL/API/제품 변경 없음.

## 검증 범위와 실제 결과

- 175개 입력의 기존 대응 분류 유지: 직접 55, 변환 53, 플랫폼 입력 50, 외부 계정 14, 행동/동의 3. 누락 없이 검토, 100개는 하나 이상의 구체적 발견사항과 연결. 직접 대응 중 20개는 화면 입력형식과 공통 데이터 구조의 차이 때문에 적어도 변환/의미 확인 필요. 직접 대응은 실행 계약의 통과가 아님.
- 56개 공통/하위 속성의 필요성과 중복 가능성 검토. 가격/인원/커리큘럼/위치/자료/일정/반영본 구조 및 기존 매핑을 대상으로 함.
- 32개 형식·계산·관측 대조 probe의 실제 결과가 기대한 결과와 일치. 이는 정상 설계 32개 통과라는 뜻이 아님: 현재 형식이 잘못된 범위를 받아들이거나 필요한 구조를 거부하는 반례 포함.
- 실제 저장 SQL 정적 검사 0/4 통과, 4 실패. 이전 42개 검사에서 놓친 결함. 이 파일의 실제 엔진 실행 검증 필요.
- 독립 검증, 실제 PostgreSQL/서비스/플랫폼 서버 입출력, 완전 JSON Schema 엔진 및 실제 변환기 검증 미수행.

## 발견사항
| ID | 심각도 | 분류 | 문제 | 권장 처리 |
|---|---|---|---|---|
| L01 | P1 | STRUCTURE_GAP | 커리큘럼과 가격 구성의 결합 관계 손실 | 레슨 하나 안에서 판매/수업 구성의 단위를 먼저 정의하고 구성별 시간·가격 선택지와 단계/회차 연결을 표현. 중첩 배열을 우선 검토하고 실제 구별이 필요한 경우에만 안정된 내부 식별 참조. 전체 레슨 공통 내용은 중복 금지. 별도 테이블 불필요. |
| L02 | P1 | STRUCTURE_GAP | 실제 참여인원 범위를 충분히 표현하지 못함 | 최소·최대가 각각 알려진 범위만 저장하고 상한 미확인과 명시적 무제한을 구별. 둘 다 존재 시 min<=max 검증. 모집 형태(개인/그룹/기업)와 인원은 동일 개념으로 취급하지 않음. |
| L03 | P1 | SEMANTIC_GUARD | 가격·시간·회차·세금 기준 검증 부족 | 기존 amount/basis/minutes/session_count/count_basis/tax_included 보존. 정확한 구성·가격 단위·횟수 기준·세금 정보가 확보된 경우에만 정확 환산. 환산 불가·다의성은 실제 사용자 보완. 총 수강료와 환산 가격의 중복 저장 불필요. |
| L04 | P1 | SEMANTIC_GUARD | 커리큘럼의 단계와 실제 회차가 혼재 | 커리큘럼은 단계/회차의 의미를 명확히 하며, 탈잉 변환 때 해당 구성의 실제 회차별 설명이 준비됐는지 검사. 플랫폼별 행수 규칙을 공통 스키마에 일괄 강제하지 않음. |
| L05 | P1 | MAPPING_GAP | 재사용 가능한 레슨 정보와 플랫폼 전용 입력의 분류가 불완전 | 서비스 제공 방식/절차, 목적·수준, 안내 및 구성별 판매 조건의 지속 저장 필요를 검토. 실제 재사용할 사실은 공통 또는 구성 단위에 포함하고 플랫폼 특수 선택은 기존 승인된 입력/정확 기록 재사용 정책에서 관리. 50개 전체를 신규 필드로 만들지 않음. |
| L06 | P1 | MAPPING_GAP | 레슨과 공유 강사 프로필 대상의 구분 불충분 | 기존 profile/lesson 분리 유지. 서비스 설명과 프로필 소개의 의미를 확인 전 동일시하지 않음. 프로필 단위 변경은 별도 대상과 승인 범위 검증, 계정 인증/직원 수/연락 가능 시간은 레슨 값에서 유도 금지. 새 계정 컬럼/테이블 도입 근거 없음. |
| L07 | P2 | STRUCTURE_GAP | 경력의 종류·기간·상세설명 연결 부족 | 경력 시작·종료와 진행 중 여부가 실제 재사용 필요할 때 같은 경력 항목에 귀속. 미상 종료일과 실제 진행 중 구분; 총 경력 산출은 중복/기간 정의 확인 후만 가능. 별도 프로필 테이블 불필요. |
| L08 | P1 | SEMANTIC_GUARD | 자료의 역할·소유·본문 내 참조 검증 필요 | 기존 materials와 url 참조 구조 유지. 사용 위치/역할 및 배열 순서 정확 확인, 동일 URL의 소유·불변성·목록 포함 및 본문에서 참조된 자료 검증, 실제 파일 규격과 공개 권한 확인. 제거하려는 URL은 세 본 및 보호 작업 참조 검사. 파일 메타데이터 중복 저장 불필요. |
| L09 | P1 | SEMANTIC_GUARD | 주소·수업 방식·공개 범위의 의미 보완 | 공통 위치 정보와 실제 공개 범위를 분리해 해석, 누락값·미동의에 공개 기본값 금지. 수업 장소/이동/협의 여부는 해당 레슨 또는 구성의 실제 사실로만 처리. 상세 지역 선택/주소 검색은 플랫폼 변환. URL 공개 시 민감/인증 링크 배제. |
| L10 | P2 | SEMANTIC_GUARD | 요일별 시간대의 유효성 검증 부족 | 요일별 그룹 관계 유지. 같은 요일의 중복 정규화, 시간대 순서와 겹침 정책, 자정 경계 및 시간대 기준 명시. 관측되지 않은 외부 시간 제한을 추정하지 않음. 숨고 고객 연락 시간과 별개. |
| L11 | P1 | SEMANTIC_GUARD | draft/latest/applied 공통 형식과 유효 조건 구분 | 공통 구조는 유지. 저장/명시 확정/변환/반영 각각의 유효성 규칙을 별도 적용. latest는 플랫폼 전체 등록 가능 보장이 아님. 확인되지 않은 값/공란/명시적 없음 구분. 전체 공통 필수값을 추정해 추가하지 않음. |
| L12 | P1 | SEMANTIC_GUARD | 반영본 공통 콘텐츠의 배열 일치 및 외부 대상 판정 | 공통 content 1개 유지. 실제 외부 자원 동일성은 기존 정확 기록·관측에서 확인, 현재 관계당 하나의 유효 head. 배열은 의미상 동일한 구성과 단위를 확인한 후 비교, 불일치/미확인 값 제외. 필요한 외부 식별 단위가 확인되면 기존 ref 모델 검토; 새 필드를 즉시 추가하지 않음. |
| L13 | P0 | ARTIFACT_DEFECT | 저장된 통합 DDL의 레슨 검사 함수 손상 및 platforms 중복 정의 | 기존 합의의 물리 설계는 바꾸지 말고 손상된 SQL을 안전한 문자열 조합으로 복원. 실제 저장 blob을 다시 읽어 정확한 CREATE TABLE 4개, 함수 정의 유일성/달러 구분자/레슨 CHECK를 검사한 뒤 PostgreSQL 엔진으로 검증. 이번 레슨 상세 감사에서는 변경하지 않음. |

## 공통 필드 필요성
| 경로 | 판단 | 근거 |
|---|---|---|
| `profile.display_name` | KEEP | 활동명은 프로필 제목·레슨 제목과 다른 정보 |
| `profile.headline` | KEEP | 숨고 한 줄 소개/프람피 프로필 제목. introduction과 길이·의미 다름 |
| `profile.introduction` | KEEP_REVIEW | 튜터/강사 소개. 숨고 서비스 설명과 동일시 금지 L06 |
| `profile.credentials` | KEEP_REVIEW | 학력·경력·증빙의 결합 필요. 기간 보완 L07 |
| `profile.links` | KEEP | 홈페이지/SNS/영상 링크 역할 필요; lesson.links와 적용 대상 구별 |
| `profile.material_refs` | KEEP_REVIEW | 강사 사진/증빙 등 레슨 첨부와 적용 대상 구별 L08 |
| `lesson.title` | KEEP | 실제 제목; 공통으로 10~30자 강제하지 않음 |
| `lesson.description` | KEEP | 본문/상세 소개. HTML 플랫폼별 변환/본문 자료 참조 L08 |
| `lesson.summary` | KEEP | 탈잉 클래스 요약 별도; 사용자가 제공한 요약과 생성 요약 구분 |
| `lesson.recruitment` | KEEP_REVIEW | 모집/판매 대상 형태, 기업강의와 인원 숫자 독립 L02 |
| `lesson.delivery` | KEEP_REVIEW | 수업 방식/이동. 프로필 이동 정책과 구별 L06/L09 |
| `lesson.locations` | KEEP_REVIEW | 수업 위치와 공개 범위 L09 |
| `lesson.audience` | KEEP | 대상자; 참여인원/난이도와 구별. 문자열·배열 변환 필요 |
| `lesson.participants` | KEEP_REVIEW | 인원 범위; 상한 미확인/5명 이상 표현 L02 |
| `lesson.packages` | KEEP_REVIEW | 가격-횟수-시간 및 구성 결합 L01/L03 |
| `lesson.price_conditions` | REVIEW_SCOPE | 전체 가격 참고 사항 vs 구성별 conditions. scope 확정되면 둘 다 가능, 동일 정보 이중저장 금지 |
| `lesson.curriculum` | KEEP_REVIEW | 단계/회차 의미와 구성 결합 L01/L04 |
| `lesson.preparations` | KEEP_REVIEW | 의뢰인 준비사항과 강사 제공 물품은 다름 L05 |
| `lesson.links` | KEEP | 레슨 관련 링크/SoundCloud; 역할 필요 |
| `lesson.material_refs` | KEEP_REVIEW | 대표·상세·영상·첨부 등 용도와 순서 L08 |
| `lesson.subjects` | KEEP | 제목에서 임의 분류하지 않음, 플랫폼 카테고리와 분리 |
| `lesson.tags` | KEEP | 사용자가 지정할 검색 키워드/태그, 플랫폼 구분·길이 제한은 reference |
| `lesson.faq` | KEEP | 질문-답변 결합, 고정 FAQ는 실제 질문 의미 일치 시만 변환 |
| `lesson.availability` | KEEP_REVIEW | 요일별 수업 가능 시간 L10 |
| `Package.name` | KEEP_REVIEW | 구성명; 커리큘럼 제목과 항상 같지 않고 고유 식별자 아님 L01 |
| `Package.description` | KEEP | 구성별 설명, 레슨 전체 소개와 다름 |
| `Package.minutes_per_session` | KEEP | 회당 시간; 플랫폼 선택값은 reference L03 |
| `Package.session_count` | KEEP | 수업 횟수; 총/월/구성 기준과 회차별 내용 검증 L03/L04 |
| `Package.count_basis` | KEEP_REVIEW | 월/총 횟수 구분 필요; PACKAGE/TOTAL 의미 중첩 여부 정의 필요 |
| `Package.price` | KEEP | 가격값과 기준/단위 결합 L03 |
| `Package.conditions` | REVIEW_SCOPE | 구성별 조건, 공통 price_conditions와 중복 저장 금지 |
| `Package.price.amount` | KEEP | 실제 금액; 환산 결과는 별도 공통값 저장 불필요 |
| `Package.price.currency` | REVIEW_LOW_VALUE | 현재 관측 모두 KRW. 서비스 전역 단일 통화 확정 시 상수로 도출 가능. 지금 제거하지 않음 |
| `Package.price.basis` | KEEP | 회당/시간당/월/패키지 구별 |
| `Package.price.tax_included` | KEEP_REVIEW | VAT 포함 가격 관측. 미확인 값을 true/false 추정 금지 |
| `Location.region` | KEEP_REVIEW | 지역 선택/공개; 부분값 허용 여부 L09 |
| `Location.address` | KEEP | 상세 장소, 공개 범위 검증 L09 |
| `Location.public` | KEEP_REVIEW | 공개 의사 필요, boolean의 공개 대상 범위 명확화 |
| `Credential.type` | KEEP | 학력/경력/교육 구분 |
| `Credential.description` | KEEP | 실제 이력 내용 |
| `Credential.material_refs` | KEEP_REVIEW | 동일 이력의 증빙 연결 L07/L08 |
| `Link.url` | KEEP | 실제 외부 참조 |
| `Link.role` | KEEP_REVIEW | 여러 URL의 역할 분류, 실제 허용 역할/의미 필요 |
| `MaterialRef.url` | KEEP | materials URL 참조 |
| `MaterialRef.role` | KEEP_REVIEW | 혼합 자료 배열의 의미 분리, 역할·적용 위치/대표 표시 확정 |
| `Lesson.curriculum[].title` | KEEP | 프람피 단계 제목; 탈잉은 설명만 가능 |
| `Lesson.curriculum[].description` | KEEP | 실제 단계/회차별 설명 |
| `Lesson.curriculum[].links` | KEEP | 크몽 커리큘럼 URL |
| `Lesson.curriculum[].material_refs` | KEEP | 탈잉 회차별 자료 |
| `Lesson.faq[].question` | KEEP | 질문과 답변의 같은 행 |
| `Lesson.faq[].answer` | KEEP | 같은 행의 답변 |
| `Lesson.participants.min` | KEEP_REVIEW | 알려진 하한 |
| `Lesson.participants.max` | KEEP_REVIEW | 상한 미확인 또는 5명 이상 표현 L02 |
| `Lesson.availability[].day` | KEEP | 요일별 묶음 |
| `Lesson.availability[].times[].start` | KEEP | 시작·종료 같은 시간대 L10 |
| `Lesson.availability[].times[].end` | KEEP | 시작·종료 같은 시간대 L10 |

## 대표 반례

| 사례 | 현재 스키마/계산 결과 | 의미 |
|---|---|---|
| 참가 min=4, max=2 | 허용 | 범위 관계 검사 필요 |
| 참가 5명 이상, 상한 미입력 | 거부 | 실제 프람피 관측 분류 표현 제약 |
| 한 커리큘럼에 60분 5만원, 90분 7만원 가격 배열 | 직접 중첩 표현 거부 | 그룹 결합 관계 보완 |
| 이름 같은 두 가격 구성과 독립 커리큘럼 단계 | 허용 | 구조적 관계 식별 부족 |
| 4회 수업 + 3단계 커리큘럼 | 허용 | 공통 원본 정상 가능, 탈잉 회차별 등록은 추가 검증 |
| 회당 7만원/90분을 정수 시간당 원으로 환산 | 불가능 | 임의 반올림 금지 |
| 75분 수업 | 크몽 허용 규격, 프람피 선택값 없음 | 공통 저장과 플랫폼 검증 분리 |
| 임시 서명 URL처럼 보이는 자료 문자열 | 허용 | 실제 저장소 소유/불변성 검증 필요 |
| 같은 외부 자원 후보에 서로 다른 record_id 두 개 | 허용 | 실제 현재 head/대상 writer 검증 필요 |

## 결론 및 다음 판단
1. 먼저 구성/가격 행/회차 및 단계의 실제 정보 결합 단위를 확정한다(L01~04). 기존 단일 content, 3본 및 4테이블 유지.
2. 재사용할 수업 사실/판매 조건과 플랫폼 고유 선택을 나누고 프로필 대상/경력/장소를 검토한다(L05~07,L09). 한 플랫폼에서만 쓰인다는 이유로 실제 원본 사실을 폐기하지 않되 모든 입력 필드를 공통 레슨에 추가하지 않는다.
3. 자료, 일정, 저장본 유효성, 반영 관계는 구조와 writer 계약을 구분해 해결한다(L08,L10~12).
4. 저장 SQL 손상(L13)은 별도 보완 후 실제 PG 검증 필요. 신규 테이블, API/권한, 레퍼런스 버전, 실제 외부 대상/정의 버전 또는 모니터링 활성화는 임의 변경하지 않음.

기존 설계와 검증 원본을 보존. 이번 감사에서 추천한 구조/정책은 R01 검토 대상이며 적용하지 않았다.
