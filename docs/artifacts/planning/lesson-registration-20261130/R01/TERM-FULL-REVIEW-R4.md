# 용어 전수 검토 — R01 TASK-058 (R4 기준)

검토 후보. 기준 커밋 `cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294`; 주체 원장 기준 `a4595023f92be60e2ff7270fdcc8b9053ad7afe1`. 정본/정책/DB/구현 변경 없음. 현재 문서는 검토 진입점과 원본 전수 대조를 제공하며, 미확정 계약을 새로 확정하지 않는다.

## 1. 검토 범위와 순서

| 검토 대상 | 수량 | 원문 |
|---|---:|---|
| 주체 유형 | 2 | [주체 원장](https://github.com/ik-e/chaja-you/blob/a4595023f92be60e2ff7270fdcc8b9053ad7afe1/docs/artifacts/planning/lesson-registration-20261126/integrated/subject-normalization-v0.8/subject-plan.json) |
| 기존 주체 매핑 | 11 | 아래 전수 |
| 객체·문맥·관계 원본 | 141 | [R2 전수 정의/상태/레슨 필드](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/TERM-STATE-NORMALIZATION-G1-G2-R2.md) |
| 의미 필요성 | 141 | [R3 원장](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/term-semantic-necessity-r3.json) |
| 기본 동작 | 14 + HOLD | [R4 기본형·211 계열](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/BASIC-ACTION-NORMALIZATION-R4.md) |
| 구체 행동 | 1123 | [R4 행동 원장](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/basic-action-normalization-r4.json) |

## 2. 주체 전수 정의

| id | label | definition | identity | excludes |
| --- | --- | --- | --- | --- |
| S.HUMAN | 사용자 | 실제 동작을 직접 수행한 사람 한 명. 비인증 접속자, 강사, 운영 담당자, 권리 행사자 등은 역할·상태·관계이지 독립 주체 유형이 아니다. | 행위자 자체의 자연인 식별은 서비스가 별도로 증명할 수 있는 범위로 제한. 실행 시 해당 상호작용/행위 문맥의 참조 및 관측 가능한 근거로 바인딩. 계정, 세션, 접속 ID는 그 문맥의 식별자이지 자연인 ID가 아님. | ["계정","세션","역할","권한","인증 상태","조직 자체"] |
| S.SYSTEM | 실행 시스템 | 자신의 논리적 책임 경계에서 동작을 직접 수행하는 소프트웨어 서비스 하나. | 명시된 논리 시스템 식별자 및 실행/요청/관측 문맥. 다른 운영 시스템과 동일시 금지. | ["기능 이름","내부 도구","실행 권한","조사 대상 플랫폼이라는 범주","응답 데이터 객체"] |

### 시스템 후보
| id | meaning | status |
| --- | --- | --- |
| SYS.CHAJAYOU | 찾아you 제품의 논리 실행 시스템 | PRODUCT_DESIGN_SUBJECT |
| SYS.KMONG | 크몽의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.TALING | 탈잉의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.SOOMGO | 숨고의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.PROMPIE | 프람피의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.MULE | 뮬의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.HIPHOPPLAYA | 힙합플레이야의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |
| SYS.HIPHOPLE | 힙합LE의 논리 실행 시스템 | EXTERNAL_RESEARCH_CANDIDATE_NO_EXECUTION_AUTHORITY |

### 별도 정의 축
| id | meaning | note |
| --- | --- | --- |
| D.ROLE_RELATION | 사람/시스템과 도메인 대상 사이의 업무상 관계 또는 배정; 레슨 제공·계정 사용·운영 담당·권리 대리·자료 권리 귀속 등. | 정확 관계 유형과 근거는 P02 검토. 독립된 역할 테이블/RBAC 도입을 뜻하지 않음. |
| D.AUTH_CONTEXT | 접속·서비스 인증 시도·세션·외부 인증 시도·본인확인 등 관측 가능한 인증 문맥과 상태. | 주체 종류가 아니며 자연인 동일성의 자동 증명 아님. |
| D.PERMISSION | 정확 동작과 대상에 대한 허용 여부 및 허용 조건. | P04에서 계약별 검증. 역할 단독으로 권한 부여하지 않음. |
| D.EXECUTION_BOUNDARY | 서비스 내부, 서비스의 승인된 외부 요청, 사람의 공식 외부 화면 직접 수행, 외부 시스템의 처리/관측 등. | 동작의 성격과 책임 경계이며 별도 주체 타입 아님. |
| D.PARTICIPATION_SCOPE | 기본 설계, 조건부, 외부 직접, 외부 실행 차단, 제외 등 채택/근거 상태. | 실제 서비스 제공 범위 또는 실행 허가와 구별. |

### 기존 주체 매핑
| legacy | subject_kind | binding | separate | disposition | legacy_status | operation_count |
| --- | --- | --- | --- | --- | --- | --- |
| A.VISITOR | S.HUMAN | 실제 요청을 시작한 사람; 최초 접속 이벤트 또는 기존 접속 문맥 참조. 계정 보유 여부를 추정하지 않음. | ["접속 문맥 O.VISIT","인증 상태","공개 접근 범위"] | 접속/인증 상태이며 독립 주체 아님. 공개 안내의 인증 여부 제한은 별도 계약에서 검토. | PROPOSED | 10 |
| A.ACCOUNT_HOLDER | S.HUMAN | 해당 서비스 세션을 사용해 행동한 사람; 계정 참조와 세션 유효성 근거. | ["계정 O.ACCOUNT","세션 O.SESSION","계정 사용 권한 관계"] | 계정과 사람은 별개. 인증된 행위자라는 사실은 계정의 법적 소유나 자연인 동일성 증명이 아님. | PROPOSED | 1 |
| A.INSTRUCTOR | S.HUMAN | 레슨 관련 동작을 시작한 사람; 서비스 접속/세션과 대상 권한을 동작별로 검증. | ["레슨 제공자 역할","대상 소유/관리 권한","등록/수정/승인 허용 정책"] | 레슨 제공자 역할 자체가 권한을 부여하지 않음. 533개 개별 동작의 소유·승인 범위는 후속 계약. | PROPOSED | 533 |
| A.EXTERNAL_LOGIN_HUMAN | S.HUMAN | 공식 외부 화면에서 직접 행동한 사람; 정확 인증 시도 또는 공식 선행 절차 문맥. 서비스가 알 수 있는 범위만 기록. | ["외부 인증 시도 O.EXTERNAL_AUTH","공식 외부 화면/실행 경계","외부 계정 접근 권한","공식 약관/직접 제출 조건"] | 외부 직접 수행 경계이며 별도 사람 유형 아님. 서비스 사용자와 동일인이라고 추정 금지; owner/job 검증과 외부 비밀 수집 금지는 보존. | PROPOSED | 8 |
| A.SERVICE | S.SYSTEM | 찾아you 제품의 해당 논리 실행 시스템 인스턴스; 내부 동작 및 승인된 외부 요청 시도. | ["서비스 실행 권한","업무 승인","실행 정책"] | 실제 수행 시스템. UI/백엔드/AI/브라우저 도구는 독립 책임과 외부 관측 동작이 확정되기 전 내부 구현으로 유지. | PROPOSED | 566 |
| A.EXTERNAL_PLATFORM | S.SYSTEM | 응답 또는 관측 근거의 정확 플랫폼 코드로 결정. 외부 플랫폼 객체와 플랫폼 실행 시스템은 구별. | ["플랫폼 구분","공식 규칙·권한","외부 상태 관측"] | 7개 조사 대상 시스템 후보. 외부 실행 승인 없음. 0개 기존 직접 동작은 누락/외부 관측 여부 재검토. | PROPOSED | 0 |
| A.AUTH_PROVIDER | S.SYSTEM | 도입이 확정된 공식 인증 시스템의 개별 식별자와 검증된 인증 시도. 현 시점 공급자 미확정. | ["인증 제공 관계","인증 방식","공급자 신뢰 및 검증 규칙"] | 조건부 외부 시스템. 신규 실제 주체 인스턴스 미등록; 계약 추가/실행 승인 아님. | CONDITIONAL | 0 |
| A.OPERATOR | S.HUMAN | 운영 동작 수행 사람; 담당자 참조 및 운영 배정/권한 근거. | ["운영 담당 역할","운영 배정 관계","운영 사건 대상 접근 권한"] | 운영 전용 기능 확장 아님. 강사 승인 대행 금지. 기존 B.OPS_RESPONSE의 세부 범위 후속 검증. | PROPOSED | 1 |
| A.DATA_SUBJECT | S.HUMAN | 권리 요청/조회 수행 사람; 정보주체 본인인지 검증된 대리인인지 별도 확인. | ["개인정보의 정보주체 관계","권리 행사 대상 O.RIGHT_SCOPE","본인 확인","대리권 검증"] | 정보주체는 개인정보와 사람의 관계. 요청 수행자와 권리 귀속자를 동일시하지 않음. 계정 보유 전제 없음. | PROPOSED | 5 |
| A.RIGHTS_REPRESENTATIVE | S.HUMAN | 대리 행위를 직접 수행한 사람; 정확 위임 근거·범위·유효성 필요. | ["대리 관계","위임 범위","만료/철회","대상 정보주체"] | 조건부 관계이며 새 사람 유형 아님. 기존 동작 0개; 도입 미확정. | CONDITIONAL | 0 |
| A.RIGHTSHOLDER | — | 직접 행동이 채택될 경우 실제 행동한 사람 또는 시스템을 별도 확인. 권리 귀속자 자체는 자연인 또는 법인 등일 수 있음. | ["자료의 권리 귀속 관계","권리 진술","권리 근거·이용 범위"] | 제품 직접 수행 주체 미채택. 권리 귀속자는 대상/관계로 보존하며 사람으로 강제 매핑하지 않음. | CONDITIONAL | 0 |

### 바인딩 규칙
- 주체 유형은 범주이며 개별 동작에는 실제 행위자를 특정하는 바인딩 규칙이 필요하다.
- 정의 시 subject_kind + actor_selector; 실행 시 actor_ref + 동작 문맥 + 관측 가능한 식별/검증 근거. 계정 ID나 임의 실행 문맥 ID를 자연인 고유 ID로 사용하지 않는다.
- 접속 이벤트 이전에 계정/세션/기존 접속 객체의 존재를 전제하지 않는다. 최초 요청의 관측 문맥으로 식별하고 이후 O.VISIT 생성과 연결.
- 권한 판단은 주체 유형, 대상, 관계, 인증/권한 증거, 상태, 정책을 별도로 결합한다. S.HUMAN 또는 S.SYSTEM 자체는 권한을 부여하지 않는다.
- 외부 직접 수행자는 서비스가 직접 실행한 것으로 기록하지 않는다. 외부 시스템 동작은 서비스가 관측한 것과 구분; 승인 없는 실제 실행 금지.
- 권리 귀속자, 계정 소유자, 레슨 제공자, 운영 담당자는 역할 또는 관계이다. 필요에 따라 대상 객체로도 참조 가능. 실제 수행자가 아닌 권리 귀속자를 주체로 강제하지 않음.
- 역할·관계·권한·인증 상태는 각각 독립 개념으로 관리한다. 역할/관계 자체와 그 관계가 유효한 상태, 인증 문맥의 상태, 동작 허용 판정을 혼합하지 않는다. 로그인/로그아웃은 주체 유형 자체를 변경하지 않는다.

## 3. 객체·값·관계 전수 검토

| source_id | candidate_type | category | axes | activation | disposition | review |
| --- | --- | --- | --- | --- | --- | --- |
| OBJ.ACCOUNT | OBJ.ACCOUNT | ENTITY | ["ST.ACCOUNT_LIFECYCLE","ST.ACCOUNT_ACCESS_POLICY"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 계정과 사람·역할·접속은 다른 단위. 계정의 생명주기와 접근 제한 축을 유지.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EVIDENCE | OBJ.EVIDENCE | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 여러 판단과 업무가 동일 출처·위치·시점의 근거를 참조(REL.EVIDENCE_REFERENCE).; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.TERMS_DECISION | VAL.TERMS_DECISION_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 가입 결정 근거값; 계정 생성 별도. 기존 결정 ID 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_TEXT | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_TEXT | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_TEXT | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_IMAGE | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_IMAGE | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_IMAGE | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_VIDEO | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_VIDEO | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_VIDEO | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_AUDIO | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_AUDIO | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_AUDIO | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_DOCUMENT | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_DOCUMENT | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_DOCUMENT | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MATERIAL_URL | OBJ.MATERIAL | ENTITY | ["ST.MATERIAL_RETENTION"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료는 여러 레슨/버전에 공유되어 사용 관계와 독립 보유/제거. 레슨 소유 구성 요소로 강제하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_URL | OBJ.MATERIAL_RIGHT_DECLARATION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DISCLOSURE_URL | OBJ.MATERIAL_DISCLOSURE_DECISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 자료·목적·주체·범위·시점의 진술/결정을 이후 이용 판정에서 참조. 권리 진술과 공개 결정은 별개이며 현재 적용 판정은 파생.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.CURRICULUM | OBJ.CURRICULUM | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.FAQ | OBJ.FAQ | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.PORTFOLIO | OBJ.PORTFOLIO | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.PACKAGE | OBJ.PACKAGE | COMPONENT | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXTRA_OPTION | OBJ.EXTRA_OPTION | COMPONENT | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 부모·버전 내 항목 ID로 개별 참조/변경; 순번/내용은 ID가 아님. 부모의 편집/확정 수명을 상속. 별도 테이블 강제 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.LESSON | OBJ.LESSON | ENTITY | ["ST.LESSON_MANAGEMENT"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 관리 ID; 최초 확정 이전 부재, 편집이나 최신/과거 버전은 별개. 내부 관리 종료와 외부 삭제 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.NEW_EDIT | OBJ.LESSON_EDIT | OCCURRENCE | ["ST.EDIT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXISTING_EDIT | OBJ.LESSON_EDIT | OCCURRENCE | ["ST.EDIT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 같은 레슨/입력안에서 여러 편집 발생의 ID와 수명 구별. 편집 동작, 편집값, 저장 초안 및 확정 내용은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.SNAPSHOT | OBJ.SNAPSHOT | RECORD | [] | DESIGN_CANDIDATE_ONLY | RECORD_NECESSITY_HOLD | 승인/실행의 정확 값 고정 참조; 레슨 revision과 별도 객체/복제 필요성은 범위·digest·재현 반례로 판단. |
| OBJ.EXTERNAL_ACCOUNT | VAL.EXTERNAL_ACCOUNT_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_KMONG_PRODUCT | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_KMONG_PACKAGE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_KMONG_OPTION | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_KMONG_EXPERT_PROFILE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_TALING_CLASS | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_TALING_TUTOR_PROFILE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_TALING_CURRICULUM_SESSION | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_TALING_SCHEDULE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_SOOMGO_PROFILE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_SOOMGO_SERVICE_REL | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_PROFILE | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_FIELD_REL | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_CURRICULUM | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_PRICE_ENTRY | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_PORTFOLIO_ITEM | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_FAQ_ANSWER | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_EDUCATION_ENTRY | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_TRAINING_ENTRY | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_PROMPIE_CAREER_ENTRY | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_MULE_POST | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_MULE_BOARD | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_HIPHOPPLAYA_POST | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_HIPHOPPLAYA_BOARD | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_HIPHOPLE_POST | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXT_HIPHOPLE_CATEGORY | VAL.EXTERNAL_TARGET_REF | VALUE | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.TARGET_OBSERVATION | OBJ.TARGET_OBSERVATION | RECORD | [] | BLOCKED | RECORD_NECESSITY_HOLD | 외부 식별 근거의 특정 관측. 공식 native ID 미확정. |
| OBJ.JOB | OBJ.JOB | ENTITY | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 업무 ID는 귀속 루트. 선택/준비/수락/실행/결과 생명주기를 한 축으로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.GOAL | OBJ.GOAL | COMPONENT | [] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 정확 부모/버전/슬롯에 귀속된 구성/후보/결과 데이터의 주소가 필요. 독립 부모 없는 관리 수명은 근거 없음 후보. 정확 목표별 영향·결과·시도를 독립 참조. 상태는 준비/효과 판정으로 투영.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.INPUT_PLAN | OBJ.INPUT_PLAN | RECORD | [] | DESIGN_CANDIDATE_ONLY | RECORD_NECESSITY_HOLD | 정확 목표·원본 버전·규칙·입력안 버전. 변경 가능한 준비값과 승인 고정본 구별; 불변 승인 참조 필요성은 유지하되 전체 중간본 보존 결정하지 않음. |
| OBJ.INPUT_EDIT | OBJ.INPUT_EDIT | OCCURRENCE | ["ST.INPUT_EDIT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | OCCURRENCE_HOLD | 정확 입력안 기반 편집 발생. 레슨 편집과 별도 범위; SAVED의 원자 효과와 편집 저장 계약 HOLD. |
| OBJ.INPUT_CHECK | VAL.CHECK_RESULT_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | VALUE_ALIAS | 필드 검증 결과값. host=exact plan revision/field/parent/rule/check kind; 후보가 없을 수 있음. 독립 가변 상태 없음. |
| OBJ.QUESTION | OBJ.QUESTION | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | COMPONENT | 부재/미확정/규칙 충돌과 정확 보완값을 연결하는 질문. 검증 결과 자체와 구별. |
| OBJ.APPLY_DECISION | VAL.APPLY_SCOPE_DECISION | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 적용 범위 결정 결과값; 실제 원본/업무 입력안 저장과 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.ACCESS_CHECK | VAL.CHECK_RESULT_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | VALUE_ALIAS | 내부 접근 권한 검증 결과값. 세션/계정/규칙/시점 일치; 별도 가변 상태 없음. |
| OBJ.EXT_PERMISSION | VAL.CHECK_RESULT_DATA | VALUE | [] | BLOCKED | VALUE_ALIAS | 외부 권한 검증 결과값. 공식 근거 및 exact account/target/scope HOLD. |
| OBJ.PREREQUISITE | VAL.CHECK_RESULT_DATA | VALUE | [] | BLOCKED | VALUE_ALIAS | 요건 검증 결과값. 규칙과 관측 근거 분리. |
| OBJ.EXTERNAL_TERMS | VAL.EXTERNAL_TERMS_REPORT_DATA | VALUE | [] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 외부 약관 보고값; 공식 동의 아님, 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DIRECT_REPORT | VAL.DIRECT_REPORT_DATA | VALUE | [] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 직접 수행 보고값; 실제 효과 근거 아님, 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.INFO_APPROVAL | OBJ.INFO_APPROVAL | RECORD | [] | DESIGN_CANDIDATE_ONLY | RECORD_NECESSITY_HOLD | 사용자 정보 승인 결정값과 이후 실행 승인에서 참조하는 불변 기록을 구별. 독립 테이블 결정 아님. |
| OBJ.EXEC_APPROVAL | OBJ.EXEC_APPROVAL | RECORD | [] | DESIGN_CANDIDATE_ONLY | RECORD_NECESSITY_HOLD | 실행 승인 결정값 및 exact scope/version 참조 기록. 철회/유효성은 현재 판정이나 별도 사건; 기록 변경 금지. |
| OBJ.EXEC_CHECK | VAL.CHECK_RESULT_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | VALUE_ALIAS | 실행 조건 검증 결과값. 세부 predicate와 gate 판정 분리. 실제 실행 권한 확정 아님. |
| OBJ.ACCEPTED_EXECUTION | OBJ.ACCEPTED_EXECUTION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 복수 실행/시도가 동일 수락 기록과 고정 목표별 입력을 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.OBSERVATION | OBJ.OBSERVATION | RECORD | [] | BLOCKED | RECORD_NECESSITY_HOLD | 외부 관측 시점/대상/근거 값, 후속 독립 비교/판정용 기록. 실제 외부 상태와 동일시 금지. |
| OBJ.EFFECT_RESULT | OBJ.EFFECT_RESULT | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 개별 효과/시도별 판정을 후속 조회·나머지 처리에서 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.ISSUE | OBJ.ISSUE | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 후속 조치·문제 조회가 동일 문제 발생/영향 범위를 참조. 부모 귀속 대안 검토.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.JOB_RESULT | VAL.JOB_RESULT_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 목표별 결과 묶음. 부모 내 과거 결과 참조 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.SESSION_CLEANUP | VAL.SESSION_CLEANUP_RESULT | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 차단과 실제 폐기 확인값을 분리; 세션 수명과 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_REQUEST | OBJ.RIGHT_REQUEST | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 계정 없는 권리자 요청도 독립 식별. 처리 및 결과가 원 요청을 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RIGHT_RESULT | VAL.RIGHT_PROCESS_RESULT | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 범위별 권리 처리 결과. 요청 및 처리 발생 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.QUALITY_SAMPLE | OBJ.QUALITY_SAMPLE | RECORD | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 정확 기간/범위/기준 버전 측정 근거를 사건 생성에서 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.OPS_INCIDENT | OBJ.OPS_INCIDENT | ENTITY | ["ST.INCIDENT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 사건은 여러 조치 발생을 가질 수 있다. 사건 개폐는 사건에 귀속하는 후보; 조치별 응답은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.OPS_RESPONSE | VAL.OPS_RESPONSE_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 조치 내용 및 근거값. 독립 응답 발생 수명은 HOLD.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MONITOR | OBJ.MONITOR | ENTITY | ["ST.MONITOR_CONFIG_LIFECYCLE_CANDIDATE"] | P2_HOLD | RETAIN_R2_REVIEW_PENDING | 설정과 개별 읽기 실행 분리. P2 비활성; 기존 상태 코드의 정확 귀속 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.RETENTION_APPROVAL | OBJ.RETENTION_APPROVAL | RECORD | [] | P2_HOLD | RETAIN_R2_REVIEW_PENDING | P2 조건부 설정 버전과 철회 대상의 정확 참조.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.MONITOR_ALERT | VAL.MONITOR_ALERT_DATA | VALUE | [] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 자동 조회 알림 후보 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.WORKSPACE | OBJ.WORKSPACE | ENTITY | ["ST.WORKSPACE_LIFECYCLE"] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 독립 작업 공간 미채택. 기존 후보 ID/정의만 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.SAVE_NEW_REQUEST | VAL.COMMAND_REQUEST_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.SAVE_EXISTING_REQUEST | VAL.COMMAND_REQUEST_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.LINK_REQUEST | VAL.COMMAND_REQUEST_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.EXEC_REQUEST | VAL.COMMAND_REQUEST_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 요청값과 내부 명령 발생 및 처리 결과값을 구별. 하나의 논리 명령에 여러 요청 전달이 가능하므로 과거 요청 ID를 무조건 1:1로 합치지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.OPS_INQUIRY | VAL.OPS_INQUIRY_DATA | VALUE | [] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 운영 문의 기능 미채택; 요청 내용 후보만.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.DIRECT_DRAFT | OBJ.DIRECT_DRAFT | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | COMPONENT_HOLD | 입력안에서 파생하는 직접 수행용 값/작성안. 서비스 내 값 준비와 사용자 외부 실행의 효과 구별. |
| OBJ.MONITOR_CLEANUP | VAL.MONITOR_CLEANUP_DATA | VALUE | [] | NOT_ADOPTED | RETAIN_R2_REVIEW_PENDING | 자동 조회 정리 후보 미채택.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.INPUT | OBJ.INPUT | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | COMPONENT | 정확 플랫폼 입력안/버전/필드/반복 부모에 귀속된 입력 후보값. 후보 존재, 자료 출처, 검증 결과 구별. |
| OBJ.EXTRACT | OBJ.EXTRACT | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | CONDITIONAL_COMPONENT | 비정형 자료→정확 LF 후보. 부모=정확 추출 발생·편집 세대·자료/버전; 선택값과 후보 실제 반영 분리. 정형 입력에는 후보 없음. |
| OBJ.CONFLICT | OBJ.CONFLICT | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | COMPONENT | 정확 비교/검증 근거와 연결된 충돌 정보. 비교 자체·판정·사용자 해소 선택·저장 구별. |
| OBJ.ALTERNATIVE | OBJ.ALTERNATIVE | COMPONENT | [] | DESIGN_CANDIDATE_ONLY | COMPONENT | 정확 질문/버전/필드의 대안값 후보. 사용 결정/반영 분리. |
| OBJ.OPS_NOTICE_DELIVERY | VAL.OPS_NOTICE_DELIVERY_DATA | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 운영 전달 결과값, 실패/불명 보존.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| OBJ.LESSON_REVISION | OBJ.LESSON_REVISION | RECORD | [] | DESIGN_CANDIDATE_ONLY | RECORD_NECESSITY_HOLD | 최신 확정 레슨 내용과 정확 과거 참조를 구별. 모든 과거 원본 무조건 보존 결정 아님; D02/R02 계약 유지. |
| OBJ.EXTERNAL_APPLICATION_REF | VAL.EXTERNAL_TARGET_REF | VALUE | [] | P2_HOLD | RETAIN_R2_REVIEW_PENDING | 원본은 실제 외부 실체가 아닌 식별 정보. 외부 실제 대상/관계는 별도 foreign referent; 내부 참조값 및 관측·권한 근거 구별. 공식 native identity/parent/account/state 미확정.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.VISIT | CTX.VISIT | OCCURRENCE | ["ST.VISIT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 접속 발생 ID; 접속 행위·브라우저 상태·인증은 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.AUTH_ATTEMPT | CTX.AUTH_ATTEMPT | OCCURRENCE | ["ST.AUTH_ATTEMPT_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 서비스 인증 시도. 정확 realm/attempt; 로그인 입력과 결과 분리.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.SESSION | CTX.SESSION | RESOURCE | ["ST.SESSION_GRANT"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 서비스 접근 부여 세대. 인증 결과·토큰 원문·실제 권한 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.EXTERNAL_AUTH | CTX.EXTERNAL_AUTH | OCCURRENCE | ["ST.AUTH_ATTEMPT_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 외부 인증 시도. owner/job/platform/generation의 엄격한 격리; 자체 인증과 통합하지 않음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.EXTERNAL_SESSION | CTX.EXTERNAL_SESSION | RESOURCE | ["ST.SESSION_GRANT"] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 외부 접근 세션 자원. owner/job/account/generation 및 정리 의무; 비밀 보존 금지.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.WRITE_ATTEMPT | CTX.WRITE_ATTEMPT | OCCURRENCE | ["ST.WRITE_ATTEMPT_PHASE"] | BLOCKED | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 예약된 외부 쓰기 한 시도. 종료와 외부 효과 발생 여부 독립.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.INTERNAL_COMMAND | CTX.INTERNAL_COMMAND | OCCURRENCE | ["ST.COMMAND_COMMIT"] | DESIGN_CANDIDATE_ONLY | OCCURRENCE | 내부 처리 발생 ID/멱등 키/세대와 요청·응답 값 분리. 처리 수명과 사용자가 결과를 알았는지 분리. |
| CTX.RESULT_CHECK | CTX.RESULT_CHECK | OCCURRENCE | [] | DESIGN_CANDIDATE_ONLY | OCCURRENCE_NECESSITY_HOLD | 독립 조회 시도/상관 ID가 필요한 경우에만 유지. 단순 조회, 외부 관측, 규칙 검증, 현재 결과 인지 판정을 구별. |
| CTX.SELECTION | CTX.SELECTION | OCCURRENCE | ["ST.SELECTION_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 변경 가능한 선택 발생; 수락된 범위는 불변 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.WORK_EXECUTION | CTX.WORK_EXECUTION | OCCURRENCE | ["ST.WORK_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 수락된 목표/업무의 실행 세대; 종료와 목표 성공 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.READ_REQUEST | CTX.READ_REQUEST | OCCURRENCE | ["ST.READ_REQUEST_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 조회 요청 세대. 관측 기록 및 실제 외부 상태와 독립.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.EFFECT_SCOPE | VAL.EFFECT_SCOPE | VALUE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 효과 범위는 정확 복합 참조/충돌 조건; 예약 및 분쟁 발생은 별도. 범위 자체의 상태 없음.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.RIGHT_PROCESS | CTX.RIGHT_PROCESS | OCCURRENCE | ["ST.RIGHT_REQUEST_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 권리 요청 한 처리 발생. 원 요청과 범위별 처리 결과 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.OPS_INCIDENT_RESPONSE | CTX.OPS_INCIDENT_RESPONSE | OCCURRENCE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 사건 조치 발생 세대; 사건 개폐를 이 발생마다 복제하지 않음. 조치 처리 수명 필요성 미확인.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.JOB_PREPARATION | CTX.JOB_PREPARATION | OCCURRENCE | ["ST.PREP_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 정확 준비 세대/목표에 대한 검사 실행. 준비 완료와 준비 가능 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.EXTERNAL_ACCESS | CTX.EXTERNAL_ACCESS | OCCURRENCE | ["ST.EXTERNAL_ACCESS_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 직접 인증→검증→차단의 외부 접근 발생/세대. 권한 판정 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.APPROVAL_REVOCATION | CTX.APPROVAL_REVOCATION | OCCURRENCE | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 철회 요청 발생 및 적용 근거. 승인 자체 상태나 기존 효과 원복 아님; 처리 수명 필요성 미확인.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.EXTRACTION_RUN | CTX.EXTRACTION_RUN | OCCURRENCE | ["ST.EXTRACTION_PHASE"] | DESIGN_CANDIDATE_ONLY | CONDITIONAL_OCCURRENCE | 비정형 자료로부터 후보를 도출할 독립 실행 필요 시에만 생성. 정형 입력/단순 변환에는 발생 및 상태 없음; 독립 수명 필요성 R02/R03 확인. |
| CTX.MATERIAL_RECEIVE | CTX.MATERIAL_RECEIVE | OCCURRENCE | ["ST.MATERIAL_RECEIVE_PHASE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. 자료 수신 항목별 시도; 자료 객체 존재와 결과 인지 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.VIEWER_GRANT | CTX.VIEWER_GRANT | RESOURCE | ["ST.VIEWER_GRANT_LIFECYCLE"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 접근 자원 ID/세대, 발급/사용 동작 및 현재 권한 판정 분리. 원격 viewer 1회 부여 자원. 토큰 원문·소비 이후 접근 권한 별도.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| CTX.MONITOR_RUN | CTX.MONITOR_RUN | OCCURRENCE | ["ST.MONITOR_RUN_LIFECYCLE_CANDIDATE"] | P2_HOLD | RETAIN_R2_REVIEW_PENDING | 동작 종류가 아닌 정확 발생 ID/세대; 입력·출력·상태 조합과 구별. P2 설정 버전에 귀속한 개별 조회 실행. 설정 수명과 실행 수명 분리, 미활성.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.OWNER | REL.OWNER | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.CONTAINS | REL.CONTAINS | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.ROLE_ASSIGNMENT | REL.ROLE_ASSIGNMENT | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.AUTH_SCOPE | REL.AUTH_SCOPE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.APPROVAL_BINDING | REL.APPROVAL_BINDING | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.ACCEPTANCE_FREEZE | REL.ACCEPTANCE_FREEZE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.EVIDENCE_REFERENCE | REL.EVIDENCE_REFERENCE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.ATTEMPT_CORRELATION | REL.ATTEMPT_CORRELATION | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.OBSERVATION_TARGET | REL.OBSERVATION_TARGET | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.PASSWORD_BINDING | REL.PASSWORD_BINDING | RELATION | ["ST.CREDENTIAL_BINDING"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.PROVIDER_BINDING | REL.PROVIDER_BINDING | RELATION | ["ST.CREDENTIAL_BINDING"] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_TEXT | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_IMAGE | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_VIDEO | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_AUDIO | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_DOCUMENT | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.USE_URL | REL.MATERIAL_USE | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 동일 관계 구조; 정확 kind·parent·position 보존. 해제와 자료 제거는 별개.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.ACCOUNT_LINK | REL.ACCOUNT_LINK | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 양 끝점 정확 식별. 외부 계정 활성 owner 최대 1은 미확정 정책(D10).; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |
| REL.LESSON_LINK | REL.LESSON_LINK | RELATION | [] | DESIGN_CANDIDATE_ONLY | RETAIN_R2_REVIEW_PENDING | 독립 참조 관계 유지; 관계 사실과 권한/현재 유효성 판정 구별.; R3 직접 의미 검증 범위 밖. 기존 R2 후보 유지. |


## 4. 하위 정의와 관계 검토

[R2 원문](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/TERM-STATE-NORMALIZATION-G1-G2-R2.md)의 141개 개별 판정, 레슨 확정/편집 각 43 필드, 상태 귀속, 관계 L01~L26을 함께 검토한다. [R2 기계 원장](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/term-state-normalization-g1-g2-r2.json) 및 [동작 연결](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/term-state-normalization-g1-g2-r2-action-bindings.json)은 상세 근거다.

## 5. 기본 동작과 구체 행동

[R4 기본 동작 검토](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/BASIC-ACTION-NORMALIZATION-R4.md)에는 기본형 14개, 211 계열, 검증 조건과 원자성, 추가 계약/상태 연결이 있다. 아래 행동 인덱스는 R3 원본 ID와 주체 및 의미 검토를 전수 표시하며 최종 R4 기본형 매핑은 [R4 기계 원장](https://github.com/ik-e/chaja-you/blob/cd8ca7ca0a80dc4a56f04fc9dadf2ce3fa0fb294/docs/artifacts/planning/lesson-registration-20261130/R01/basic-action-normalization-r4.json)을 참조한다. R4 전체 JSON은 도구 응답 크기 제한으로 파싱 검증하지 못했으므로 아래를 R4 구체 계약 완성본으로 간주하지 않는다.

| source_id | source_family | subject | fields | candidate_family | disposition | source_scope |
| --- | --- | --- | --- | --- | --- | --- |
| B.VISIT | ACT.VISIT | S.HUMAN | [] | ACT.VISIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_SUPPORT | ACT.READ_SUPPORT | S.HUMAN | [] | ACT.READ_SUPPORT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_AUTH | ACT.CHOOSE_AUTH | S.HUMAN | [] | ACT.CHOOSE_AUTH | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.DECIDE_TERMS | ACT.DECIDE_TERMS | S.HUMAN | [] | ACT.DECIDE_TERMS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_SIGNUP | ACT.START_SIGNUP | S.HUMAN | [] | ACT.START_SIGNUP | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_LOGIN | ACT.START_LOGIN | SYS.CHAJAYOU | [] | ACT.START_LOGIN | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_RECOVERY | ACT.START_RECOVERY | S.HUMAN | [] | ACT.START_RECOVERY | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.SUBMIT_PASSWORD | ACT.SUBMIT_PASSWORD | S.HUMAN | [] | ACT.SUBMIT_PASSWORD | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.SUBMIT_OTP | ACT.SUBMIT_OTP | S.HUMAN | [] | ACT.SUBMIT_OTP | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.SUBMIT_FEDERATED | ACT.SUBMIT_FEDERATED | S.HUMAN | [] | ACT.SUBMIT_FEDERATED | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.VERIFY_PASSWORD | ACT.VERIFY_PASSWORD | SYS.CHAJAYOU | [] | ACT.VALIDATE_PASSWORD | VALIDATE | CONDITIONAL |
| B.VERIFY_PROVIDER | ACT.VERIFY_PROVIDER | SYS.CHAJAYOU | [] | ACT.VALIDATE_PROVIDER | VALIDATE | CONDITIONAL |
| B.VERIFY_OTP | ACT.VERIFY_OTP | SYS.CHAJAYOU | [] | ACT.VALIDATE_OTP | VALIDATE | CONDITIONAL |
| B.CREATE_ACCOUNT | ACT.CREATE_ACCOUNT | SYS.CHAJAYOU | [] | ACT.CREATE_ACCOUNT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.BIND_PASSWORD | ACT.BIND_PASSWORD | SYS.CHAJAYOU | [] | ACT.BIND_PASSWORD | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.ISSUE_SESSION | ACT.ISSUE_SESSION | SYS.CHAJAYOU | [] | ACT.ISSUE_SESSION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_AUTH_ERROR | ACT.READ_AUTH_ERROR | S.HUMAN | [] | ACT.READ_AUTH_ERROR | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.LOGOUT | ACT.LOGOUT | S.HUMAN | [] | ACT.LOGOUT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REVOKE_SESSION | ACT.REVOKE_SESSION | SYS.CHAJAYOU | [] | ACT.REVOKE_SESSION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHECK_ACCESS | ACT.CHECK_ACCESS | SYS.CHAJAYOU | [] | ACT.VALIDATE_ACCESS | VALIDATE | PROPOSED |
| B.LIST_LESSONS | ACT.LIST_LESSONS | SYS.CHAJAYOU | [] | ACT.LIST_LESSONS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_LESSONS | ACT.READ_LESSONS | S.HUMAN | [] | ACT.READ_LESSONS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_LESSON | ACT.SELECT_LESSON | S.HUMAN | [] | ACT.SELECT_LESSON | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_LESSON | ACT.READ_LESSON | S.HUMAN | [] | ACT.READ_LESSON | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_NEW_EDIT | ACT.CREATE_LESSON_EDIT_COPY | SYS.CHAJAYOU | [] | ACT.CREATE_LESSON_EDIT_COPY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_NEW_EDIT | ACT.REQUEST_LESSON_EDIT | S.HUMAN | [] | ACT.REQUEST_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EXISTING_EDIT | ACT.REQUEST_LESSON_EDIT | S.HUMAN | [] | ACT.REQUEST_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_EXISTING_EDIT | ACT.CREATE_LESSON_EDIT_COPY | SYS.CHAJAYOU | [] | ACT.CREATE_LESSON_EDIT_COPY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SAVE_NEW_REQUEST | ACT.REQUEST_LESSON_SAVE | S.HUMAN | [] | ACT.REQUEST_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SAVE_EXISTING_REQUEST | ACT.REQUEST_LESSON_SAVE | S.HUMAN | [] | ACT.REQUEST_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SAVE_NEW | ACT.SAVE_NEW | SYS.CHAJAYOU | [] | ACT.SAVE_NEW | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SAVE_EXISTING | ACT.SAVE_EXISTING | SYS.CHAJAYOU | [] | ACT.SAVE_EXISTING | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DISCARD_NEW | ACT.DISCARD_LESSON_EDIT | SYS.CHAJAYOU | [] | ACT.DISCARD_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DISCARD_EXISTING | ACT.DISCARD_LESSON_EDIT | SYS.CHAJAYOU | [] | ACT.DISCARD_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DELETE_LESSON | ACT.REQUEST_DELETE_LESSON | S.HUMAN | [] | ACT.REQUEST_DELETE_LESSON | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DELETE_LESSON | ACT.DELETE_LESSON | SYS.CHAJAYOU | [] | ACT.DELETE_LESSON | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SNAPSHOT | ACT.SNAPSHOT | SYS.CHAJAYOU | [] | ACT.SNAPSHOT | FREEZE | PROPOSED |
| B.READ_SUPPORT_AUTH | ACT.READ_SUPPORT_AUTH | S.HUMAN | [] | ACT.READ_SUPPORT_AUTH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_PLATFORM | ACT.CHOOSE_PLATFORM | S.HUMAN | [] | ACT.CHOOSE_PLATFORM | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_SELECTION | ACT.CREATE_SELECTION | SYS.CHAJAYOU | [] | ACT.CREATE_SELECTION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_ACCOUNT | ACT.SELECT_ACCOUNT | S.HUMAN | [] | ACT.SELECT_ACCOUNT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SET_ACCOUNT | ACT.SET_ACCOUNT | SYS.CHAJAYOU | [] | ACT.SET_ACCOUNT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_TARGET | ACT.SELECT_TARGET | S.HUMAN | [] | ACT.SELECT_TARGET | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.SET_TARGET | ACT.SET_TARGET | SYS.CHAJAYOU | [] | ACT.SET_TARGET | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.PREPARE_REQUEST | ACT.PREPARE_REQUEST | S.HUMAN | [] | ACT.PREPARE_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PREPARE_JOB | ACT.PREPARE_JOB | SYS.CHAJAYOU | [] | ACT.PREPARE_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_GOAL | ACT.CREATE_GOAL | SYS.CHAJAYOU | [] | ACT.CREATE_GOAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_INPUT_PLAN | ACT.CREATE_INPUT_PLAN | SYS.CHAJAYOU | [] | ACT.CREATE_INPUT_PLAN | ASSEMBLE | PROPOSED |
| B.READ_INPUT_PLAN | ACT.READ_INPUT_PLAN | S.HUMAN | [] | ACT.READ_INPUT_PLAN | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_INPUT_CHECK | ACT.READ_INPUT_CHECK | S.HUMAN | [] | ACT.READ_VALIDATION_RESULT | READ | PROPOSED |
| B.CREATE_QUESTION | ACT.CREATE_QUESTION | SYS.CHAJAYOU | [] | ACT.CREATE_QUESTION | GENERATE_QUESTION | PROPOSED |
| B.READ_QUESTION | ACT.READ_QUESTION | S.HUMAN | [] | ACT.READ_QUESTION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_APPLY_SCOPE | ACT.DECIDE_APPLY_SCOPE | S.HUMAN | [] | ACT.DECIDE_APPLY_SCOPE | DECISION | PROPOSED |
| B.PRICE_CONVERT | ACT.PRICE_CONVERT | SYS.CHAJAYOU | [] | ACT.PRICE_CONVERT | TRANSFORM | PROPOSED |
| B.READ_PRICE_CONVERSION | ACT.READ_PRICE_CONVERSION | S.HUMAN | [] | ACT.READ_PRICE_CONVERSION | READ | PROPOSED |
| B.START_EXTERNAL_AUTH_REQUEST | ACT.START_EXTERNAL_AUTH_REQUEST | S.HUMAN | [] | ACT.START_EXTERNAL_AUTH_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_EXTERNAL_AUTH | ACT.START_EXTERNAL_AUTH | SYS.CHAJAYOU | [] | ACT.START_EXTERNAL_AUTH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DIRECT_EXTERNAL_PASSWORD | ACT.DIRECT_EXTERNAL_PASSWORD | S.HUMAN | [] | ACT.DIRECT_EXTERNAL_PASSWORD | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.DIRECT_EXTERNAL_OTP | ACT.DIRECT_EXTERNAL_OTP | S.HUMAN | [] | ACT.DIRECT_EXTERNAL_OTP | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.CANCEL_EXTERNAL_AUTH | ACT.CANCEL_EXTERNAL_AUTH | S.HUMAN | [] | ACT.CANCEL_EXTERNAL_AUTH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECORD_EXTERNAL_AUTH | ACT.RECORD_EXTERNAL_AUTH | SYS.CHAJAYOU | [] | ACT.RECORD_EXTERNAL_AUTH | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.IDENTIFY_EXTERNAL_ACCOUNT | ACT.IDENTIFY_EXTERNAL_ACCOUNT | SYS.CHAJAYOU | [] | ACT.IDENTIFY_EXTERNAL_ACCOUNT | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.READ_EXTERNAL_ACCOUNT | ACT.READ_EXTERNAL_ACCOUNT | S.HUMAN | [] | ACT.READ_EXTERNAL_ACCOUNT | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.REJECT_EXTERNAL_ACCOUNT | ACT.REJECT_EXTERNAL_ACCOUNT | S.HUMAN | [] | ACT.REJECT_EXTERNAL_ACCOUNT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ISOLATE_EXTERNAL_SESSION | ACT.ISOLATE_EXTERNAL_SESSION | SYS.CHAJAYOU | [] | ACT.ISOLATE_EXTERNAL_SESSION | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.CHECK_EXTERNAL_PERMISSION | ACT.CHECK_EXTERNAL_PERMISSION | SYS.CHAJAYOU | [] | ACT.VALIDATE_EXTERNAL_PERMISSION | VALIDATE | EXTERNAL_BLOCKED |
| B.READ_PERMISSION | ACT.READ_PERMISSION | S.HUMAN | [] | ACT.READ_PERMISSION | READ | PROPOSED |
| B.DIRECT_TERMS_READ | ACT.DIRECT_TERMS_READ | S.HUMAN | [] | ACT.DIRECT_TERMS_READ | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.DIRECT_TERMS_DECISION | ACT.DIRECT_TERMS_DECISION | S.HUMAN | [] | ACT.DIRECT_TERMS_DECISION | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.DIRECT_VERIFICATION_DOCUMENT | ACT.DIRECT_VERIFICATION_DOCUMENT | S.HUMAN | [] | ACT.DIRECT_VERIFICATION_DOCUMENT | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.REPORT_DIRECT | ACT.REPORT_DIRECT | S.HUMAN | [] | ACT.REPORT_DIRECT | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.CHECK_PREREQUISITE | ACT.CHECK_PREREQUISITE | SYS.CHAJAYOU | [] | ACT.VALIDATE_PREREQUISITE | VALIDATE | EXTERNAL_BLOCKED |
| B.REQUEST_TARGET_LOOKUP | ACT.REQUEST_TARGET_LOOKUP | S.HUMAN | [] | ACT.REQUEST_TARGET_LOOKUP | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.OBSERVE_TARGET | ACT.OBSERVE_TARGET | SYS.CHAJAYOU | [] | ACT.OBSERVE_TARGET | OBSERVE | EXTERNAL_BLOCKED |
| B.READ_TARGET | ACT.READ_TARGET | S.HUMAN | [] | ACT.READ_TARGET | READ | EXTERNAL_BLOCKED |
| B.REJECT_TARGET | ACT.REJECT_TARGET | S.HUMAN | [] | ACT.REJECT_TARGET | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_LINK | ACT.REQUEST_LINK | S.HUMAN | [] | ACT.REQUEST_LINK | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_LINK | ACT.CREATE_LINK | SYS.CHAJAYOU | [] | ACT.CREATE_LINK | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.REMOVE_LINK_REQUEST | ACT.REMOVE_LINK_REQUEST | S.HUMAN | [] | ACT.REMOVE_LINK_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REMOVE_LINK | ACT.REMOVE_LINK | SYS.CHAJAYOU | [] | ACT.REMOVE_LINK | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_DIFF | ACT.CREATE_DIFF | SYS.CHAJAYOU | [] | ACT.CREATE_DIFF | COMPARE | EXTERNAL_BLOCKED |
| B.READ_DIFF | ACT.READ_DIFF | S.HUMAN | [] | ACT.READ_DIFF | READ | EXTERNAL_BLOCKED |
| B.READ_INFO_APPROVAL | ACT.READ_INFO_APPROVAL | S.HUMAN | [] | ACT.READ_INFO_APPROVAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_INFO | ACT.DECIDE_INFO | S.HUMAN | [] | ACT.DECIDE_INFO | DECISION | PROPOSED |
| B.READ_EXEC_SCOPE | ACT.READ_EXEC_SCOPE | S.HUMAN | [] | ACT.READ_EXEC_SCOPE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_EXEC | ACT.DECIDE_EXEC | S.HUMAN | [] | ACT.DECIDE_EXEC | DECISION | PROPOSED |
| B.WITHDRAW_APPROVAL | ACT.WITHDRAW_APPROVAL | S.HUMAN | [] | ACT.WITHDRAW_APPROVAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.INVALIDATE_APPROVAL | ACT.INVALIDATE_APPROVAL | SYS.CHAJAYOU | [] | ACT.INVALIDATE_APPROVAL | DERIVE_OR_REVOKE_HOLD | PROPOSED |
| B.CHECK_EXECUTION | ACT.CHECK_EXECUTION | SYS.CHAJAYOU | [] | ACT.VALIDATE_EXECUTION | COMPOSITE_GATE_HOLD | PROPOSED |
| B.ACCEPT_EXECUTION | ACT.ACCEPT_EXECUTION | SYS.CHAJAYOU | [] | ACT.ACCEPT_EXECUTION | ACCEPT | PROPOSED |
| B.RECORD_ATTEMPT | ACT.RECORD_ATTEMPT | SYS.CHAJAYOU | [] | ACT.RECORD_ATTEMPT | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.OBSERVE_STATUS | ACT.OBSERVE_STATUS | SYS.CHAJAYOU | [] | ACT.OBSERVE_STATUS | OBSERVE | EXTERNAL_BLOCKED |
| B.JUDGE_EFFECT | ACT.JUDGE_EFFECT | SYS.CHAJAYOU | [] | ACT.JUDGE_EFFECT | ASSESS | PROPOSED |
| B.UPDATE_LAST_OBS | ACT.UPDATE_LAST_OBS | SYS.CHAJAYOU | [] | ACT.UPDATE_LAST_OBS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_LAST_OBS | ACT.CREATE_LAST_OBS | SYS.CHAJAYOU | [] | ACT.CREATE_LAST_OBS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.COMPARE_OBSERVATIONS | ACT.COMPARE_OBSERVATIONS | SYS.CHAJAYOU | [] | ACT.COMPARE_OBSERVATIONS | COMPARE | PROPOSED |
| B.READ_JOB | ACT.READ_JOB | S.HUMAN | [] | ACT.READ_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_JOB_RESULT | ACT.READ_JOB_RESULT | S.HUMAN | [] | ACT.READ_JOB_RESULT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_EFFECT | ACT.READ_EFFECT | S.HUMAN | [] | ACT.READ_EFFECT | READ | PROPOSED |
| B.READ_LAST_OBS | ACT.READ_LAST_OBS | S.HUMAN | [] | ACT.READ_LAST_OBS | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.OPEN_EXTERNAL_URL | ACT.OPEN_EXTERNAL_URL | S.HUMAN | [] | ACT.OPEN_EXTERNAL_URL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_STATUS_READ | ACT.REQUEST_STATUS_READ | S.HUMAN | [] | ACT.REQUEST_STATUS_READ | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_OBSERVATION | ACT.READ_OBSERVATION | S.HUMAN | [] | ACT.READ_OBSERVATION | READ | PROPOSED |
| B.CREATE_ISSUE | ACT.CREATE_ISSUE | SYS.CHAJAYOU | [] | ACT.CREATE_ISSUE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_FOLLOWUP | ACT.CREATE_FOLLOWUP | SYS.CHAJAYOU | [] | ACT.CREATE_FOLLOWUP | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_ISSUE | ACT.READ_ISSUE | S.HUMAN | [] | ACT.READ_ISSUE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_FOLLOWUP | ACT.READ_FOLLOWUP | S.HUMAN | [] | ACT.READ_FOLLOWUP | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EFFECT_READ | ACT.REQUEST_EFFECT_READ | S.HUMAN | [] | ACT.REQUEST_EFFECT_READ | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_REMAINDER | ACT.REQUEST_REMAINDER | S.HUMAN | [] | ACT.REQUEST_REMAINDER | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_REJECTION_FIX | ACT.REQUEST_REJECTION_FIX | S.HUMAN | [] | ACT.REQUEST_REJECTION_FIX | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_REVIEW | ACT.REQUEST_REVIEW | S.HUMAN | [] | ACT.REQUEST_REVIEW | RETAIN_R2_REVIEW_PENDING | EXTERNAL_BLOCKED |
| B.HOLD_JOB | ACT.HOLD_JOB | S.HUMAN | [] | ACT.HOLD_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.EXCLUDE_JOB | ACT.EXCLUDE_JOB | S.HUMAN | [] | ACT.EXCLUDE_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECONSIDER_JOB | ACT.RECONSIDER_JOB | S.HUMAN | [] | ACT.RECONSIDER_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SET_HELD | ACT.SET_HELD | SYS.CHAJAYOU | [] | ACT.SET_HELD | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SET_EXCLUDED | ACT.SET_EXCLUDED | SYS.CHAJAYOU | [] | ACT.SET_EXCLUDED | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.FINISH_JOB | ACT.FINISH_JOB | SYS.CHAJAYOU | [] | ACT.FINISH_JOB | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EXTERNAL_REVOKE | ACT.REQUEST_EXTERNAL_REVOKE | S.HUMAN | [] | ACT.REQUEST_EXTERNAL_REVOKE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.BLOCK_EXTERNAL_SESSION | ACT.BLOCK_EXTERNAL_SESSION | SYS.CHAJAYOU | [] | ACT.BLOCK_EXTERNAL_SESSION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DISCARD_EXTERNAL_SESSION | ACT.DISCARD_EXTERNAL_SESSION | SYS.CHAJAYOU | [] | ACT.DISCARD_EXTERNAL_SESSION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.VERIFY_CLEANUP | ACT.VERIFY_CLEANUP | SYS.CHAJAYOU | [] | ACT.VALIDATE_CLEANUP | VALIDATE | PROPOSED |
| B.READ_CLEANUP | ACT.READ_CLEANUP | S.HUMAN | [] | ACT.READ_CLEANUP | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_RIGHT_RESULT | ACT.READ_RIGHT_RESULT | S.HUMAN | [] | ACT.READ_RIGHT_RESULT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.VERIFY_RIGHT_SCOPE | ACT.VERIFY_RIGHT_SCOPE | SYS.CHAJAYOU | [] | ACT.VALIDATE_RIGHT_SCOPE | COMPOSITE_GATE_HOLD | PROPOSED |
| B.MEASURE_QUALITY | ACT.MEASURE_QUALITY | SYS.CHAJAYOU | [] | ACT.MEASURE_QUALITY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CREATE_OPS_INCIDENT | ACT.CREATE_OPS_INCIDENT | SYS.CHAJAYOU | [] | ACT.CREATE_OPS_INCIDENT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.OPS_RESPONSE | ACT.OPS_RESPONSE | S.HUMAN | [] | ACT.OPS_RESPONSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_OPS | ACT.READ_OPS | S.HUMAN | [] | ACT.READ_OPS | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.REQUEST_WORKSPACE | ACT.REQUEST_WORKSPACE | S.HUMAN | [] | ACT.REQUEST_WORKSPACE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SELECT_WORKSPACE | ACT.SELECT_WORKSPACE | S.HUMAN | [] | ACT.SELECT_WORKSPACE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SEARCH_LESSON | ACT.SEARCH_LESSON | S.HUMAN | [] | ACT.SEARCH_LESSON | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.SEARCH_EXTERNAL | ACT.SEARCH_EXTERNAL | S.HUMAN | [] | ACT.SEARCH_EXTERNAL | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.OPEN_DIRECT_PLATFORM | ACT.OPEN_DIRECT_PLATFORM | S.HUMAN | [] | ACT.OPEN_DIRECT_PLATFORM | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.SET_MONITOR_TARGET | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_FIELDS | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_START | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_END | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_INTERVAL | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_ALERT_RULE | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_CHANNEL | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.SET_MONITOR_METHOD | ACT.PROVIDE_MONITOR_CONFIG_VALUE | S.HUMAN | [] | ACT.PROVIDE_MONITOR_CONFIG_VALUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.RECEIVE_SAVE_NEW | ACT.RECEIVE_LESSON_SAVE | SYS.CHAJAYOU | [] | ACT.RECEIVE_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_SAVE_NEW | ACT.READ_LESSON_SAVE_RESULT | S.HUMAN | [] | ACT.READ_LESSON_SAVE_RESULT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RETRY_SAVE_NEW | ACT.RETRY_LESSON_SAVE | S.HUMAN | [] | ACT.RETRY_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DISCARD_NEW | ACT.REQUEST_LESSON_EDIT_DISCARD | S.HUMAN | [] | ACT.REQUEST_LESSON_EDIT_DISCARD | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.LEAVE_NEW_EDIT | ACT.LEAVE_LESSON_EDIT | S.HUMAN | [] | ACT.LEAVE_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CONTINUE_NEW_EDIT | ACT.CONTINUE_LESSON_EDIT | S.HUMAN | [] | ACT.CONTINUE_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_SAVE_EXISTING | ACT.RECEIVE_LESSON_SAVE | SYS.CHAJAYOU | [] | ACT.RECEIVE_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_SAVE_EXISTING | ACT.READ_LESSON_SAVE_RESULT | S.HUMAN | [] | ACT.READ_LESSON_SAVE_RESULT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RETRY_SAVE_EXISTING | ACT.RETRY_LESSON_SAVE | S.HUMAN | [] | ACT.RETRY_LESSON_SAVE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DISCARD_EXISTING | ACT.REQUEST_LESSON_EDIT_DISCARD | S.HUMAN | [] | ACT.REQUEST_LESSON_EDIT_DISCARD | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.LEAVE_EXISTING_EDIT | ACT.LEAVE_LESSON_EDIT | S.HUMAN | [] | ACT.LEAVE_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CONTINUE_EXISTING_EDIT | ACT.CONTINUE_LESSON_EDIT | S.HUMAN | [] | ACT.CONTINUE_LESSON_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.BUILD_LESSON_EDIT_DIFF | ACT.BUILD_LESSON_EDIT_DIFF | SYS.CHAJAYOU | [] | ACT.BUILD_LESSON_EDIT_DIFF | COMPARE | PROPOSED |
| B.READ_LESSON_EDIT_DIFF | ACT.READ_LESSON_EDIT_DIFF | S.HUMAN | [] | ACT.READ_LESSON_EDIT_DIFF | READ | PROPOSED |
| B.REQUEST_LIST_RETRY | ACT.REQUEST_LIST_RETRY | S.HUMAN | [] | ACT.REQUEST_LIST_RETRY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DESELECT_PLATFORM | ACT.DESELECT_PLATFORM | S.HUMAN | [] | ACT.DESELECT_PLATFORM | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DIRECT_SIGNUP | ACT.DIRECT_SIGNUP | S.HUMAN | [] | ACT.DIRECT_SIGNUP | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.DIRECT_SETTLEMENT | ACT.DIRECT_SETTLEMENT | S.HUMAN | [] | ACT.DIRECT_SETTLEMENT | RETAIN_R2_REVIEW_PENDING | EXTERNAL_DIRECT |
| B.RECEIVE_LINK_REQUEST | ACT.RECEIVE_LINK_REQUEST | SYS.CHAJAYOU | [] | ACT.RECEIVE_LINK_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_LINK_REQUEST | ACT.READ_LINK_REQUEST | S.HUMAN | [] | ACT.READ_LINK_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_INPUT_EDIT | ACT.REQUEST_INPUT_EDIT | S.HUMAN | [] | ACT.REQUEST_INPUT_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.START_INPUT_EDIT | ACT.START_INPUT_EDIT | SYS.CHAJAYOU | [] | ACT.START_INPUT_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_EXEC_REQUEST | ACT.RECEIVE_EXEC_REQUEST | SYS.CHAJAYOU | [] | ACT.RECEIVE_EXEC_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_EXEC_REQUEST | ACT.READ_EXEC_REQUEST | S.HUMAN | [] | ACT.READ_EXEC_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.BUILD_JOB_HISTORY | ACT.BUILD_JOB_HISTORY | SYS.CHAJAYOU | [] | ACT.BUILD_JOB_HISTORY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_JOB_HISTORY | ACT.READ_JOB_HISTORY | S.HUMAN | [] | ACT.READ_JOB_HISTORY | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_DIRECT_DRAFT | ACT.READ_DIRECT_DRAFT | S.HUMAN | [] | ACT.READ_DIRECT_DRAFT | RETAIN_R2_REVIEW_PENDING | INCLUDED_INTERNAL_ONLY_IF_VERIFIED |
| B.RETURN_DRAFT_JOB | ACT.RETURN_DRAFT_JOB | S.HUMAN | [] | ACT.RETURN_DRAFT_JOB | RETAIN_R2_REVIEW_PENDING | INCLUDED_INTERNAL_ONLY_IF_VERIFIED |
| B.CALCULATE_DELETE_IMPACT | ACT.CALCULATE_DELETE_IMPACT | SYS.CHAJAYOU | [] | ACT.CALCULATE_DELETE_IMPACT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_DELETE_IMPACT | ACT.READ_DELETE_IMPACT | S.HUMAN | [] | ACT.READ_DELETE_IMPACT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CALCULATE_LINK_IMPACT | ACT.CALCULATE_LINK_IMPACT | SYS.CHAJAYOU | [] | ACT.CALCULATE_LINK_IMPACT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_LINK_IMPACT | ACT.READ_LINK_IMPACT | S.HUMAN | [] | ACT.READ_LINK_IMPACT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_ACCOUNT_LINK | ACT.REQUEST_ACCOUNT_LINK | S.HUMAN | [] | ACT.REQUEST_ACCOUNT_LINK | RETAIN_R2_REVIEW_PENDING | INCLUDED_ACCOUNT_RELATION_ACTUAL_EXTERNAL_BLOCKED |
| B.REQUEST_REMOVE_ACCOUNT_LINK | ACT.REQUEST_REMOVE_ACCOUNT_LINK | S.HUMAN | [] | ACT.REQUEST_REMOVE_ACCOUNT_LINK | RETAIN_R2_REVIEW_PENDING | INCLUDED_ACCOUNT_RELATION_ACTUAL_EXTERNAL_BLOCKED |
| B.LEAVE_INPUT_EDIT | ACT.LEAVE_INPUT_EDIT | S.HUMAN | [] | ACT.LEAVE_INPUT_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CONTINUE_INPUT_EDIT | ACT.CONTINUE_INPUT_EDIT | S.HUMAN | [] | ACT.CONTINUE_INPUT_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DISCARD_INPUT_EDIT_REQUEST | ACT.DISCARD_INPUT_EDIT_REQUEST | S.HUMAN | [] | ACT.DISCARD_INPUT_EDIT_REQUEST | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DISCARD_INPUT_EDIT | ACT.DISCARD_INPUT_EDIT | SYS.CHAJAYOU | [] | ACT.DISCARD_INPUT_EDIT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_PRIVACY_RULE | ACT.READ_PRIVACY_RULE | S.HUMAN | [] | ACT.READ_PRIVACY_RULE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.READ_ACCOUNT_LINK | ACT.READ_ACCOUNT_LINK | S.HUMAN | [] | ACT.READ_ACCOUNT_LINK | RETAIN_R2_REVIEW_PENDING | INCLUDED_ACCOUNT_RELATION_ACTUAL_EXTERNAL_BLOCKED |
| B.RETURN_HOME | ACT.RETURN_HOME | S.HUMAN | [] | ACT.RETURN_HOME | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_IDENTITY_EVIDENCE | ACT.PROVIDE_IDENTITY_EVIDENCE | S.HUMAN | [] | ACT.PROVIDE_IDENTITY_EVIDENCE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_DRAFT_SAVE | ACT.REQUEST_DRAFT_SAVE | S.HUMAN | [] | ACT.REQUEST_DRAFT_SAVE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_DRAFT_READ | ACT.REQUEST_DRAFT_READ | S.HUMAN | [] | ACT.REQUEST_DRAFT_READ | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_FIRST_SCHEDULE | ACT.REQUEST_FIRST_SCHEDULE | S.HUMAN | [] | ACT.REQUEST_FIRST_SCHEDULE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_REPRESENTATIVE | ACT.REQUEST_REPRESENTATIVE | S.HUMAN | [] | ACT.REQUEST_REPRESENTATIVE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.READ_MONITOR_RISK | ACT.READ_MONITOR_RISK | S.HUMAN | [] | ACT.READ_MONITOR_RISK | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.DECIDE_RETENTION | ACT.DECIDE_RETENTION | S.HUMAN | [] | ACT.DECIDE_RETENTION | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.READ_MONITOR_CONFIG | ACT.READ_MONITOR_CONFIG | S.HUMAN | [] | ACT.READ_MONITOR_CONFIG | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_MONITOR_START | ACT.REQUEST_MONITOR_START | S.HUMAN | [] | ACT.REQUEST_MONITOR_START | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_MONITOR_CHANGE | ACT.REQUEST_MONITOR_CHANGE | S.HUMAN | [] | ACT.REQUEST_MONITOR_CHANGE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_MONITOR_EXCLUDE | ACT.REQUEST_MONITOR_EXCLUDE | S.HUMAN | [] | ACT.REQUEST_MONITOR_EXCLUDE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.READ_MONITOR_ISSUE | ACT.READ_MONITOR_ISSUE | S.HUMAN | [] | ACT.READ_MONITOR_ISSUE | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.READ_MONITOR_ALERT | ACT.READ_MONITOR_ALERT | S.HUMAN | [] | ACT.READ_MONITOR_ALERT | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_MONITOR_STOP | ACT.REQUEST_MONITOR_STOP | S.HUMAN | [] | ACT.REQUEST_MONITOR_STOP | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.WITHDRAW_RETENTION | ACT.WITHDRAW_RETENTION | S.HUMAN | [] | ACT.WITHDRAW_RETENTION | RETAIN_R2_REVIEW_PENDING | CONDITIONAL |
| B.READ_MONITOR_CLEANUP | ACT.READ_MONITOR_CLEANUP | S.HUMAN | [] | ACT.READ_MONITOR_CLEANUP | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.REQUEST_OPS_INQUIRY | ACT.REQUEST_OPS_INQUIRY | S.HUMAN | [] | ACT.REQUEST_OPS_INQUIRY | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.READ_RETENTION_NOTICE | ACT.READ_RETENTION_NOTICE | S.HUMAN | [] | ACT.READ_RETENTION_NOTICE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DRAFT_REVISION | ACT.REQUEST_DRAFT_REVISION | S.HUMAN | [] | ACT.REQUEST_DRAFT_REVISION | RETAIN_R2_REVIEW_PENDING | INCLUDED_INTERNAL_ONLY_IF_VERIFIED |
| B.REQUEST_REINCLUDE | ACT.REQUEST_REINCLUDE | S.HUMAN | [] | ACT.REQUEST_REINCLUDE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DIRECT_REGISTRATION | ACT.DIRECT_REGISTRATION | S.HUMAN | [] | ACT.DIRECT_REGISTRATION | RETAIN_R2_REVIEW_PENDING | NOT_ADOPTED_OR_EXCLUDED |
| B.PROVIDE_AUDIENCE_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_AUDIENCE_DESCRIPTION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_AVAILABILITY_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_AVAILABILITY_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_BEFORE_LESSON_REQUEST_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_BEFORE_LESSON_REQUEST_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CAREER_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CAREER_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_AVAILABILITY_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_AVAILABILITY_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_PHONE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_PHONE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_PUBLIC_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CONTACT_PUBLIC_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CURRICULUM_SESSION_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_CURRICULUM_SESSION_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DELIVERY_MODE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DELIVERY_MODE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DELIVERY_PROCEDURE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DELIVERY_PROCEDURE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_DESCRIPTION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_EDUCATION_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_EDUCATION_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_FAQ_ANSWER_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_FAQ_ANSWER_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_FAQ_QUESTION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_FAQ_QUESTION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_GROUP_MODE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_GROUP_MODE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INCLUDED_ITEMS_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INCLUDED_ITEMS_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INSTRUCTOR_BIO_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INSTRUCTOR_BIO_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INSTRUCTOR_DISPLAY_NAME_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_INSTRUCTOR_DISPLAY_NAME_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PARTICIPANT_COUNT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PARTICIPANT_COUNT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PORTFOLIO_VIDEO_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PORTFOLIO_VIDEO_DESCRIPTION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_AMOUNT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_AMOUNT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_BASIS_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_BASIS_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_CURRENCY_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_CURRENCY_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_NOTE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PRICE_NOTE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_QUALIFICATION_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_QUALIFICATION_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_REGION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_REGION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SEARCH_KEYWORD_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SEARCH_KEYWORD_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SESSION_COUNT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SESSION_COUNT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SESSION_DURATION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SESSION_DURATION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SKILL_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SKILL_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_STUDENT_PREPARATION_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_STUDENT_PREPARATION_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SUBJECT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SUBJECT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SUMMARY_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_SUMMARY_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TAG_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TAG_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TITLE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TITLE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TRAINING_TEXT_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_TRAINING_TEXT_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_ADDRESS_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_ADDRESS_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_NAME_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_NAME_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_NEGOTIABLE_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_VENUE_NEGOTIABLE_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_WEBSITE_URL_EXISTING_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_WEBSITE_URL_NEW_EDIT | ACT.FAMILY.PROVIDE_EDIT_VALUE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.PROVIDE_EDIT_VALUE | PROVIDE | PROPOSED |
| B.SET_AUDIENCE_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_AUDIENCE_DESCRIPTION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_AVAILABILITY_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_AVAILABILITY_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_BEFORE_LESSON_REQUEST_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_BEFORE_LESSON_REQUEST_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CAREER_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CAREER_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_AVAILABILITY_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_AVAILABILITY_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_PHONE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_PHONE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_PUBLIC_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CONTACT_PUBLIC_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CURRICULUM_SESSION_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_CURRICULUM_SESSION_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DELIVERY_MODE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DELIVERY_MODE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DELIVERY_PROCEDURE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DELIVERY_PROCEDURE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_DESCRIPTION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_EDUCATION_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_EDUCATION_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_FAQ_ANSWER_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_FAQ_ANSWER_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_FAQ_QUESTION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_FAQ_QUESTION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_GROUP_MODE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_GROUP_MODE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INCLUDED_ITEMS_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INCLUDED_ITEMS_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INSTRUCTOR_BIO_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INSTRUCTOR_BIO_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INSTRUCTOR_DISPLAY_NAME_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_INSTRUCTOR_DISPLAY_NAME_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PARTICIPANT_COUNT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PARTICIPANT_COUNT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PORTFOLIO_VIDEO_DESCRIPTION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PORTFOLIO_VIDEO_DESCRIPTION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_AMOUNT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_AMOUNT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_BASIS_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_BASIS_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_CURRENCY_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_CURRENCY_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_NOTE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_PRICE_NOTE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_QUALIFICATION_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_QUALIFICATION_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_REGION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_REGION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SEARCH_KEYWORD_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SEARCH_KEYWORD_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SESSION_COUNT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SESSION_COUNT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SESSION_DURATION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SESSION_DURATION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SKILL_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SKILL_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_STUDENT_PREPARATION_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_STUDENT_PREPARATION_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SUBJECT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SUBJECT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SUMMARY_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_SUMMARY_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TAG_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TAG_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TITLE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TITLE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TRAINING_TEXT_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_TRAINING_TEXT_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_ADDRESS_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_ADDRESS_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_NAME_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_NAME_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_NEGOTIABLE_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_VENUE_NEGOTIABLE_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_WEBSITE_URL_EXISTING_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.SET_WEBSITE_URL_NEW_EDIT | ACT.FAMILY.SET_EDIT_VALUE | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.SET_EDIT_VALUE | APPLY | PROPOSED |
| B.EXTRACT_AUDIENCE_DESCRIPTION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_AVAILABILITY | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_BEFORE_LESSON_REQUEST | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_CAREER_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_CONTACT_AVAILABILITY | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_CONTACT_PHONE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_CONTACT_PUBLIC | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_DELIVERY_MODE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_DELIVERY_PROCEDURE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_DESCRIPTION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_EDUCATION_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_FAQ_ANSWER | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_FAQ_QUESTION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_GROUP_MODE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_INCLUDED_ITEMS | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_INSTRUCTOR_BIO | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PARTICIPANT_COUNT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PRICE_AMOUNT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PRICE_BASIS | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PRICE_CURRENCY | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_PRICE_NOTE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_QUALIFICATION_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_REGION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SEARCH_KEYWORD | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SESSION_COUNT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SESSION_DURATION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SKILL_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_STUDENT_PREPARATION | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SUBJECT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_SUMMARY | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_TAG | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_TITLE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_TRAINING_TEXT | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_VENUE_ADDRESS | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_VENUE_NAME | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_VENUE_NEGOTIABLE | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.EXTRACT_WEBSITE_URL | ACT.FAMILY.EXTRACT_VALUE | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.EXTRACT_VALUE | CONDITIONAL_EXTRACT | PROPOSED |
| B.DECIDE_EXTRACT_AUDIENCE_DESCRIPTION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_AVAILABILITY | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_BEFORE_LESSON_REQUEST | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_CAREER_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_CONTACT_AVAILABILITY | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_CONTACT_PHONE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_CONTACT_PUBLIC | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_DELIVERY_MODE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_DELIVERY_PROCEDURE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_DESCRIPTION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_EDUCATION_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_FAQ_ANSWER | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_FAQ_QUESTION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_GROUP_MODE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_INCLUDED_ITEMS | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_INSTRUCTOR_BIO | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PARTICIPANT_COUNT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PRICE_AMOUNT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PRICE_BASIS | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PRICE_CURRENCY | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_PRICE_NOTE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_QUALIFICATION_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_REGION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SEARCH_KEYWORD | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SESSION_COUNT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SESSION_DURATION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SKILL_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_STUDENT_PREPARATION | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SUBJECT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_SUMMARY | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_TAG | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_TITLE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_TRAINING_TEXT | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_VENUE_ADDRESS | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_VENUE_NAME | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_VENUE_NEGOTIABLE | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.DECIDE_EXTRACT_WEBSITE_URL | ACT.FAMILY.DECIDE_EXTRACT_VALUE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.DECIDE_EXTRACT_VALUE | DECISION | PROPOSED |
| B.PROVIDE_PLATFORM_ACTIVITY_AREA | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_AGE_BAND | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.AGE_BAND"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_AGE_PUBLIC | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.AGE_PUBLIC"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_AUDIENCE_DESCRIPTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_AVAILABILITY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_BEFORE_LESSON_REQUEST | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CAREER_CATEGORY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CAREER_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CATEGORY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CATEGORY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CLASS_NOTICE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_NOTICE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CLASS_SUMMARY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CONTACT_AVAILABILITY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CONTACT_PHONE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CONTACT_PUBLIC | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CURRICULUM_DURATION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CURRICULUM_PRICE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_CURRICULUM_SESSION_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_CURRICULUM_STAGE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_DELIVERY_MODE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_DELIVERY_PROCEDURE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_DESCRIPTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_EDUCATION_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_EMPLOYEE_COUNT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_EXTRA_OPTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.EXTRA_OPTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_FAQ_ANSWER | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_FAQ_QUESTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_FAX | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.FAX"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_FIELD_BIO | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.FIELD_BIO"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_GENDER_CONDITION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.GENDER_CONDITION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_GROUP_MODE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_INCLUDED_ITEMS | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_INSTRUCTOR_BIO | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_LESSON_PURPOSE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_OPEN_CHAT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.OPEN_CHAT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PACKAGE_DESCRIPTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PACKAGE_PRICE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PACKAGE_REVISION_COUNT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PACKAGE_WORK_DAYS | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PARTICIPANT_COUNT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_POST_NOTIFICATION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_POST_PREFIX | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.POST_PREFIX"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_POST_PUBLIC | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.POST_PUBLIC"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_POST_TRACKBACK | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.POST_TRACKBACK"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PRICE_AMOUNT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_PRICE_BASIS | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_PRICE_CURRENCY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_PRICE_NOTE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_PRICE_PUBLIC | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_PROFILE_EVENT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.PROFILE_EVENT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_QUALIFICATION_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_REGION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SEARCH_KEYWORD | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SERVICE_CONDITION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_SESSION_COUNT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SESSION_DURATION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SKILL_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_STUDENT_PREPARATION | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SUBJECT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_SUMMARY | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_TAG | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_TITLE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_TRAINING_TEXT | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_TUTOR_CHANNEL | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | CONDITIONAL |
| B.PROVIDE_PLATFORM_VENUE_ADDRESS | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_VENUE_NAME | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_VENUE_NEGOTIABLE | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.PROVIDE_PLATFORM_WEBSITE_URL | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.PROVIDE_PLATFORM_VALUE | PROVIDE | PROPOSED |
| B.BUILD_PLATFORM_ACTIVITY_AREA | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_AGE_BAND | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.AGE_BAND"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_AGE_PUBLIC | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.AGE_PUBLIC"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_AUDIENCE_DESCRIPTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_AVAILABILITY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_BEFORE_LESSON_REQUEST | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CAREER_CATEGORY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CAREER_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CATEGORY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CATEGORY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CLASS_NOTICE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CLASS_NOTICE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CLASS_SUMMARY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CONTACT_AVAILABILITY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CONTACT_PHONE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CONTACT_PUBLIC | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CURRICULUM_DURATION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CURRICULUM_PRICE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CURRICULUM_SESSION_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_CURRICULUM_STAGE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_DELIVERY_MODE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_DELIVERY_PROCEDURE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_DESCRIPTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_EDUCATION_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_EMPLOYEE_COUNT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_EXTRA_OPTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.EXTRA_OPTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_FAQ_ANSWER | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_FAQ_QUESTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_FAX | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.FAX"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_FIELD_BIO | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.FIELD_BIO"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_GENDER_CONDITION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.GENDER_CONDITION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_GROUP_MODE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_INCLUDED_ITEMS | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_INSTRUCTOR_BIO | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_LESSON_PURPOSE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_OPEN_CHAT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.OPEN_CHAT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PACKAGE_DESCRIPTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PACKAGE_PRICE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PACKAGE_REVISION_COUNT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PACKAGE_WORK_DAYS | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PARTICIPANT_COUNT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_POST_NOTIFICATION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_POST_PREFIX | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.POST_PREFIX"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_POST_PUBLIC | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.POST_PUBLIC"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_POST_TRACKBACK | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.POST_TRACKBACK"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PRICE_AMOUNT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PRICE_BASIS | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PRICE_CURRENCY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PRICE_NOTE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PRICE_PUBLIC | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_PROFILE_EVENT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.PROFILE_EVENT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_QUALIFICATION_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_REGION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SEARCH_KEYWORD | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SERVICE_CONDITION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SESSION_COUNT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SESSION_DURATION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SKILL_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_STUDENT_PREPARATION | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SUBJECT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_SUMMARY | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_TAG | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_TITLE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_TRAINING_TEXT | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_TUTOR_CHANNEL | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_VENUE_ADDRESS | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_VENUE_NAME | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_VENUE_NEGOTIABLE | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.BUILD_PLATFORM_WEBSITE_URL | ACT.FAMILY.BUILD_PLATFORM_VALUE | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.BUILD_PLATFORM_VALUE | TRANSFORM_OR_BIND | EXTERNAL_BLOCKED |
| B.READ_PLATFORM_ACTIVITY_AREA | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_AGE_BAND | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.AGE_BAND"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_AGE_PUBLIC | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.AGE_PUBLIC"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_AUDIENCE_DESCRIPTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_AVAILABILITY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_BEFORE_LESSON_REQUEST | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CAREER_CATEGORY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CAREER_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CATEGORY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CATEGORY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CLASS_NOTICE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_NOTICE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CLASS_SUMMARY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CONTACT_AVAILABILITY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CONTACT_PHONE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CONTACT_PUBLIC | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CURRICULUM_DURATION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CURRICULUM_PRICE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CURRICULUM_SESSION_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_CURRICULUM_STAGE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_DELIVERY_MODE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_DELIVERY_PROCEDURE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_DESCRIPTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_EDUCATION_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_EMPLOYEE_COUNT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_EXTRA_OPTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.EXTRA_OPTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_FAQ_ANSWER | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_FAQ_QUESTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_FAX | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.FAX"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_FIELD_BIO | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.FIELD_BIO"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_GENDER_CONDITION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.GENDER_CONDITION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_GROUP_MODE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_INCLUDED_ITEMS | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_INSTRUCTOR_BIO | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_LESSON_PURPOSE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_OPEN_CHAT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.OPEN_CHAT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PACKAGE_DESCRIPTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PACKAGE_PRICE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PACKAGE_REVISION_COUNT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PACKAGE_WORK_DAYS | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PARTICIPANT_COUNT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_POST_NOTIFICATION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_POST_PREFIX | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.POST_PREFIX"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_POST_PUBLIC | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.POST_PUBLIC"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_POST_TRACKBACK | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.POST_TRACKBACK"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PRICE_AMOUNT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PRICE_BASIS | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PRICE_CURRENCY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PRICE_NOTE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PRICE_PUBLIC | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_PROFILE_EVENT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.PROFILE_EVENT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_QUALIFICATION_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_REGION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SEARCH_KEYWORD | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SERVICE_CONDITION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SESSION_COUNT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SESSION_DURATION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SKILL_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_STUDENT_PREPARATION | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SUBJECT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_SUMMARY | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_TAG | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_TITLE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_TRAINING_TEXT | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_TUTOR_CHANNEL | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_VENUE_ADDRESS | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_VENUE_NAME | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_VENUE_NEGOTIABLE | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.READ_PLATFORM_WEBSITE_URL | ACT.FAMILY.READ_PLATFORM_VALUE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.READ_PLATFORM_VALUE | READ | PROPOSED |
| B.CHECK_REQUIRED_ACTIVITY_AREA | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_AGE_BAND | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.AGE_BAND"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_AGE_PUBLIC | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.AGE_PUBLIC"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_AUDIENCE_DESCRIPTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_AVAILABILITY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_BEFORE_LESSON_REQUEST | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CAREER_CATEGORY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CAREER_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CATEGORY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CATEGORY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CLASS_NOTICE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CLASS_NOTICE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CLASS_SUMMARY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CONTACT_AVAILABILITY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CONTACT_PHONE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CONTACT_PUBLIC | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CURRICULUM_DURATION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CURRICULUM_PRICE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CURRICULUM_SESSION_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_CURRICULUM_STAGE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_DELIVERY_MODE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_DELIVERY_PROCEDURE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_DESCRIPTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_EDUCATION_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_EMPLOYEE_COUNT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_EXTRA_OPTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.EXTRA_OPTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_FAQ_ANSWER | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_FAQ_QUESTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_FAX | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.FAX"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_FIELD_BIO | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.FIELD_BIO"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_GENDER_CONDITION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.GENDER_CONDITION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_GROUP_MODE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_INCLUDED_ITEMS | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_INSTRUCTOR_BIO | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_LESSON_PURPOSE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_OPEN_CHAT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.OPEN_CHAT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PACKAGE_DESCRIPTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PACKAGE_PRICE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PACKAGE_REVISION_COUNT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PACKAGE_WORK_DAYS | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PARTICIPANT_COUNT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_POST_NOTIFICATION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_POST_PREFIX | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.POST_PREFIX"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_POST_PUBLIC | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.POST_PUBLIC"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_POST_TRACKBACK | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.POST_TRACKBACK"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PRICE_AMOUNT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PRICE_BASIS | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PRICE_CURRENCY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PRICE_NOTE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PRICE_PUBLIC | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_PROFILE_EVENT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.PROFILE_EVENT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_QUALIFICATION_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_REGION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SEARCH_KEYWORD | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SERVICE_CONDITION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SESSION_COUNT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SESSION_DURATION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SKILL_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_STUDENT_PREPARATION | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SUBJECT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_SUMMARY | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_TAG | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_TITLE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_TRAINING_TEXT | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_TUTOR_CHANNEL | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_VENUE_ADDRESS | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_VENUE_NAME | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_VENUE_NEGOTIABLE | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_REQUIRED_WEBSITE_URL | ACT.FAMILY.CHECK_REQUIRED | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.VALIDATE_REQUIRED | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_ACTIVITY_AREA | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_AGE_BAND | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.AGE_BAND"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_AGE_PUBLIC | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.AGE_PUBLIC"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_AUDIENCE_DESCRIPTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_AVAILABILITY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_BEFORE_LESSON_REQUEST | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CAREER_CATEGORY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CAREER_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CATEGORY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CATEGORY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CLASS_NOTICE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CLASS_NOTICE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CLASS_SUMMARY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CONTACT_AVAILABILITY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CONTACT_PHONE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CONTACT_PUBLIC | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CURRICULUM_DURATION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CURRICULUM_PRICE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_CURRICULUM_STAGE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_DELIVERY_MODE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_DELIVERY_PROCEDURE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_DESCRIPTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_EDUCATION_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_EMPLOYEE_COUNT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_EXTRA_OPTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.EXTRA_OPTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_FAQ_ANSWER | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_FAQ_QUESTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_FAX | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.FAX"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_FIELD_BIO | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.FIELD_BIO"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_GENDER_CONDITION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.GENDER_CONDITION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_GROUP_MODE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_INCLUDED_ITEMS | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_INSTRUCTOR_BIO | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_LESSON_PURPOSE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_OPEN_CHAT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.OPEN_CHAT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PACKAGE_DESCRIPTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PACKAGE_PRICE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PACKAGE_REVISION_COUNT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PACKAGE_WORK_DAYS | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PARTICIPANT_COUNT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_POST_NOTIFICATION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_POST_PREFIX | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.POST_PREFIX"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_POST_PUBLIC | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.POST_PUBLIC"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_POST_TRACKBACK | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.POST_TRACKBACK"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PRICE_AMOUNT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PRICE_BASIS | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PRICE_CURRENCY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PRICE_NOTE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PRICE_PUBLIC | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_PROFILE_EVENT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.PROFILE_EVENT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_QUALIFICATION_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_REGION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SEARCH_KEYWORD | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SERVICE_CONDITION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SESSION_COUNT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SESSION_DURATION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SKILL_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_STUDENT_PREPARATION | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SUBJECT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_SUMMARY | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_TAG | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_TITLE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_TRAINING_TEXT | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_TUTOR_CHANNEL | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_VENUE_ADDRESS | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_VENUE_NAME | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_VENUE_NEGOTIABLE | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_FORMAT_WEBSITE_URL | ACT.FAMILY.CHECK_FORMAT | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.VALIDATE_FORMAT | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_ACTIVITY_AREA | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_AGE_BAND | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.AGE_BAND"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_AGE_PUBLIC | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.AGE_PUBLIC"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_AUDIENCE_DESCRIPTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_AVAILABILITY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_BEFORE_LESSON_REQUEST | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CAREER_CATEGORY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CAREER_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CATEGORY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CATEGORY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CLASS_NOTICE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CLASS_NOTICE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CLASS_SUMMARY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CONTACT_AVAILABILITY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CONTACT_PHONE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CONTACT_PUBLIC | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CURRICULUM_DURATION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CURRICULUM_PRICE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CURRICULUM_SESSION_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_CURRICULUM_STAGE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_DELIVERY_MODE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_DELIVERY_PROCEDURE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_DESCRIPTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_EDUCATION_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_EMPLOYEE_COUNT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_EXTRA_OPTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.EXTRA_OPTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_FAQ_ANSWER | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_FAQ_QUESTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_FAX | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.FAX"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_FIELD_BIO | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.FIELD_BIO"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_GENDER_CONDITION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.GENDER_CONDITION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_GROUP_MODE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_INCLUDED_ITEMS | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_INSTRUCTOR_BIO | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_LESSON_PURPOSE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_OPEN_CHAT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.OPEN_CHAT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PACKAGE_DESCRIPTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PACKAGE_PRICE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PACKAGE_REVISION_COUNT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PACKAGE_WORK_DAYS | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PARTICIPANT_COUNT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_POST_NOTIFICATION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_POST_PREFIX | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.POST_PREFIX"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_POST_PUBLIC | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.POST_PUBLIC"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_POST_TRACKBACK | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.POST_TRACKBACK"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PRICE_AMOUNT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PRICE_BASIS | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PRICE_CURRENCY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PRICE_NOTE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PRICE_PUBLIC | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_PROFILE_EVENT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.PROFILE_EVENT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_QUALIFICATION_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_REGION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SEARCH_KEYWORD | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SERVICE_CONDITION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SESSION_COUNT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SESSION_DURATION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SKILL_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_STUDENT_PREPARATION | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SUBJECT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_SUMMARY | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_TAG | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_TITLE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_TRAINING_TEXT | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_TUTOR_CHANNEL | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_VENUE_ADDRESS | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_VENUE_NAME | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_VENUE_NEGOTIABLE | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_SOURCE_WEBSITE_URL | ACT.FAMILY.CHECK_SOURCE | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.VALIDATE_SOURCE | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_ACTIVITY_AREA | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.ACTIVITY_AREA"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_AGE_BAND | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.AGE_BAND"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_AGE_PUBLIC | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.AGE_PUBLIC"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_AUDIENCE_DESCRIPTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_AVAILABILITY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.AVAILABILITY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_BEFORE_LESSON_REQUEST | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CAREER_CATEGORY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CAREER_CATEGORY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CAREER_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CAREER_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CATEGORY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CATEGORY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CLASS_APPROVAL_MESSAGE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CLASS_APPROVAL_MESSAGE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CLASS_NOTICE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CLASS_NOTICE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CLASS_SUMMARY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CLASS_SUMMARY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CONTACT_AVAILABILITY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CONTACT_PHONE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CONTACT_PHONE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CONTACT_PUBLIC | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CURRICULUM_DURATION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CURRICULUM_DURATION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CURRICULUM_PRICE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CURRICULUM_PRICE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_CURRICULUM_STAGE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.CURRICULUM_STAGE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_DELIVERY_MODE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.DELIVERY_MODE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_DELIVERY_PROCEDURE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_DESCRIPTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.DESCRIPTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_EDUCATION_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_EMPLOYEE_COUNT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.EMPLOYEE_COUNT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_EXTRA_OPTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.EXTRA_OPTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_FAQ_ANSWER | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.FAQ_ANSWER"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_FAQ_QUESTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.FAQ_QUESTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_FAX | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.FAX"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_FIELD_BIO | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.FIELD_BIO"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_GENDER_CONDITION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.GENDER_CONDITION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_GROUP_MODE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.GROUP_MODE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_INCLUDED_ITEMS | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_INSTRUCTOR_BIO | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_LESSON_PURPOSE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.LESSON_PURPOSE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_OPEN_CHAT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.OPEN_CHAT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PACKAGE_DESCRIPTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PACKAGE_DESCRIPTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PACKAGE_PRICE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PACKAGE_PRICE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PACKAGE_REVISION_COUNT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PACKAGE_REVISION_COUNT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PACKAGE_WORK_DAYS | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PACKAGE_WORK_DAYS"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PARTICIPANT_COUNT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_POST_NOTIFICATION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.POST_NOTIFICATION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_POST_PREFIX | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.POST_PREFIX"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_POST_PUBLIC | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.POST_PUBLIC"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_POST_TRACKBACK | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.POST_TRACKBACK"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PRICE_AMOUNT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PRICE_BASIS | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PRICE_BASIS"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PRICE_CURRENCY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PRICE_NOTE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PRICE_NOTE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PRICE_PUBLIC | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PRICE_PUBLIC"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_PROFILE_EVENT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.PROFILE_EVENT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_QUALIFICATION_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_REGION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.REGION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SEARCH_KEYWORD | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SERVICE_CONDITION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SERVICE_CONDITION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SESSION_COUNT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SESSION_COUNT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SESSION_DURATION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SESSION_DURATION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SKILL_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SKILL_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_STUDENT_PREPARATION | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SUBJECT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SUBJECT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_SUMMARY | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.SUMMARY"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_TAG | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.TAG"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_TITLE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.TITLE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_TRAINING_TEXT | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.TRAINING_TEXT"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_TUTOR_CHANNEL | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.TUTOR_CHANNEL"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_VENUE_ADDRESS | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_VENUE_NAME | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.VENUE_NAME"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_VENUE_NEGOTIABLE | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHECK_CONFLICT_WEBSITE_URL | ACT.FAMILY.CHECK_CONFLICT | SYS.CHAJAYOU | ["LF.WEBSITE_URL"] | ACT.FAMILY.VALIDATE_CONFLICT | VALIDATE | PROPOSED |
| B.CHOOSE_EDIT_SLOT_AUDIENCE_DESCRIPTION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_AVAILABILITY | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_BEFORE_LESSON_REQUEST | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_CAREER_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_CONTACT_AVAILABILITY | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_CONTACT_PHONE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_CONTACT_PUBLIC | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_DELIVERY_MODE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_DELIVERY_PROCEDURE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_DESCRIPTION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_EDUCATION_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_FAQ_ANSWER | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_FAQ_QUESTION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_GROUP_MODE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_INCLUDED_ITEMS | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_INSTRUCTOR_BIO | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PARTICIPANT_COUNT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PRICE_AMOUNT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PRICE_BASIS | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PRICE_CURRENCY | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_PRICE_NOTE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_QUALIFICATION_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_REGION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SEARCH_KEYWORD | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SESSION_COUNT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SESSION_DURATION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SKILL_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_STUDENT_PREPARATION | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SUBJECT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_SUMMARY | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_TAG | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_TITLE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_TRAINING_TEXT | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_VENUE_ADDRESS | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_VENUE_NAME | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_VENUE_NEGOTIABLE | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.CHOOSE_EDIT_SLOT_WEBSITE_URL | ACT.FAMILY.CHOOSE_EDIT_SLOT | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.CHOOSE_EDIT_SLOT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_CONFLICT_AUDIENCE_DESCRIPTION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_AVAILABILITY | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_BEFORE_LESSON_REQUEST | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_CAREER_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_CONTACT_AVAILABILITY | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_CONTACT_PHONE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_CONTACT_PUBLIC | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_CURRICULUM_SESSION_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_DELIVERY_MODE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_DELIVERY_PROCEDURE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_DESCRIPTION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_EDUCATION_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_FAQ_ANSWER | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_FAQ_QUESTION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_GROUP_MODE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_INCLUDED_ITEMS | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_INSTRUCTOR_BIO | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PARTICIPANT_COUNT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PRICE_AMOUNT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PRICE_BASIS | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PRICE_CURRENCY | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_PRICE_NOTE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_QUALIFICATION_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_REGION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SEARCH_KEYWORD | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SESSION_COUNT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SESSION_DURATION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SKILL_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_STUDENT_PREPARATION | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SUBJECT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_SUMMARY | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_TAG | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_TITLE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_TRAINING_TEXT | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_VENUE_ADDRESS | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_VENUE_NAME | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_VENUE_NEGOTIABLE | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_CONFLICT_WEBSITE_URL | ACT.FAMILY.DECIDE_CONFLICT | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.DECIDE_CONFLICT | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_AUDIENCE_DESCRIPTION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.AUDIENCE_DESCRIPTION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_AVAILABILITY | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.AVAILABILITY"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_BEFORE_LESSON_REQUEST | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.BEFORE_LESSON_REQUEST"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_CAREER_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.CAREER_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_CONTACT_AVAILABILITY | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.CONTACT_AVAILABILITY"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_CONTACT_PHONE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.CONTACT_PHONE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_CONTACT_PUBLIC | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.CONTACT_PUBLIC"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_CURRICULUM_SESSION_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.CURRICULUM_SESSION_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_DELIVERY_MODE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.DELIVERY_MODE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_DELIVERY_PROCEDURE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.DELIVERY_PROCEDURE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_DESCRIPTION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.DESCRIPTION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_EDUCATION_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.EDUCATION_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_FAQ_ANSWER | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.FAQ_ANSWER"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_FAQ_QUESTION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.FAQ_QUESTION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_GROUP_MODE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.GROUP_MODE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_INCLUDED_ITEMS | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.INCLUDED_ITEMS"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_INSTRUCTOR_BIO | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.INSTRUCTOR_BIO"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_INSTRUCTOR_DISPLAY_NAME | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.INSTRUCTOR_DISPLAY_NAME"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PARTICIPANT_COUNT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PARTICIPANT_COUNT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PORTFOLIO_VIDEO_DESCRIPTION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PORTFOLIO_VIDEO_DESCRIPTION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PRICE_AMOUNT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PRICE_AMOUNT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PRICE_BASIS | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PRICE_BASIS"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PRICE_CURRENCY | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PRICE_CURRENCY"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_PRICE_NOTE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.PRICE_NOTE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_QUALIFICATION_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.QUALIFICATION_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_REGION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.REGION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SEARCH_KEYWORD | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SEARCH_KEYWORD"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SESSION_COUNT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SESSION_COUNT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SESSION_DURATION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SESSION_DURATION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SKILL_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SKILL_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_STUDENT_PREPARATION | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.STUDENT_PREPARATION"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SUBJECT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SUBJECT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_SUMMARY | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.SUMMARY"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_TAG | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.TAG"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_TITLE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.TITLE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_TRAINING_TEXT | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.TRAINING_TEXT"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_VENUE_ADDRESS | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.VENUE_ADDRESS"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_VENUE_NAME | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.VENUE_NAME"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_VENUE_NEGOTIABLE | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.VENUE_NEGOTIABLE"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.DECIDE_ALTERNATIVE_WEBSITE_URL | ACT.FAMILY.DECIDE_ALTERNATIVE | S.HUMAN | ["LF.WEBSITE_URL"] | ACT.FAMILY.DECIDE_ALTERNATIVE | DECISION | PROPOSED |
| B.RIGHT_REQUEST_163 | ACT.FAMILY.REQUEST_RIGHT | S.HUMAN | [] | ACT.FAMILY.REQUEST_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RIGHT_REQUEST_164 | ACT.FAMILY.REQUEST_RIGHT | S.HUMAN | [] | ACT.FAMILY.REQUEST_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RIGHT_REQUEST_165 | ACT.FAMILY.REQUEST_RIGHT | S.HUMAN | [] | ACT.FAMILY.REQUEST_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_WORK_ADD_RELATION | ACT.FAMILY.SELECT_WORK_KIND | S.HUMAN | [] | ACT.FAMILY.SELECT_WORK_KIND | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_WORK_BUMP | ACT.FAMILY.SELECT_WORK_KIND | S.HUMAN | [] | ACT.FAMILY.SELECT_WORK_KIND | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_WORK_CREATE | ACT.FAMILY.SELECT_WORK_KIND | S.HUMAN | [] | ACT.FAMILY.SELECT_WORK_KIND | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_WORK_UPDATE | ACT.FAMILY.SELECT_WORK_KIND | S.HUMAN | [] | ACT.FAMILY.SELECT_WORK_KIND | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EXEC_BUMP | ACT.FAMILY.REQUEST_EXECUTION | S.HUMAN | [] | ACT.FAMILY.REQUEST_EXECUTION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EXEC_CREATE | ACT.FAMILY.REQUEST_EXECUTION | S.HUMAN | [] | ACT.FAMILY.REQUEST_EXECUTION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_EXEC_UPDATE | ACT.FAMILY.REQUEST_EXECUTION | S.HUMAN | [] | ACT.FAMILY.REQUEST_EXECUTION | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_AUDIO | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_DOCUMENT | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_IMAGE | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_TEXT | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_URL | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.PROVIDE_VIDEO | ACT.FAMILY.PROVIDE_MATERIAL | S.HUMAN | [] | ACT.FAMILY.PROVIDE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_AUDIO | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_DOCUMENT | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_IMAGE | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_TEXT | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_URL | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.RECEIVE_VIDEO | ACT.FAMILY.RECEIVE_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.RECEIVE_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_AUDIO_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_AUDIO_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_DOCUMENT_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_DOCUMENT_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_IMAGE_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_IMAGE_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_TEXT_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_TEXT_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_URL_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_URL_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_VIDEO_EXISTING_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.ATTACH_VIDEO_NEW_EDIT | ACT.FAMILY.ATTACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.ATTACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_AUDIO_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_AUDIO_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_DOCUMENT_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_DOCUMENT_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_IMAGE_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_IMAGE_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_TEXT_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_TEXT_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_URL_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_URL_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_VIDEO_EXISTING_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DETACH_VIDEO_NEW_EDIT | ACT.FAMILY.DETACH_MATERIAL | SYS.CHAJAYOU | [] | ACT.FAMILY.DETACH_MATERIAL | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_AUDIO | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_DOCUMENT | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_IMAGE | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_TEXT | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_URL | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECLARE_RIGHT_VIDEO | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | S.HUMAN | [] | ACT.FAMILY.DECLARE_MATERIAL_RIGHT | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_AUDIO | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_DOCUMENT | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_IMAGE | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_TEXT | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_URL | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.DECIDE_DISCLOSURE_VIDEO | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | S.HUMAN | [] | ACT.FAMILY.DECIDE_MATERIAL_DISCLOSURE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_AUDIO | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_DOCUMENT | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_IMAGE | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_TEXT | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_URL | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.REQUEST_DETACH_VIDEO | ACT.FAMILY.REQUEST_MATERIAL_DETACH | S.HUMAN | [] | ACT.FAMILY.REQUEST_MATERIAL_DETACH | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_AUDIO | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_DOCUMENT | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_IMAGE | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_TEXT | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_URL | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |
| B.SELECT_PURPOSE_VIDEO | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | S.HUMAN | [] | ACT.FAMILY.SELECT_MATERIAL_PURPOSE | RETAIN_R2_REVIEW_PENDING | PROPOSED |


## 6. 검토 기준과 보류

| id | title | rule | verdict |
| --- | --- | --- | --- |
| SV01 | 존재 필요성 | 해당 개념이 서비스에 실제로 필요한가? 직접 입력은 추출 없이 가능, 비정형에서만 조건부 도출. | PARTIAL |
| SV02 | 의미 중복 | 같은 대상·입력·효과인지 비교. 검사/검증 통일, 조회/관측/비교/변환 분리. | PARTIAL |
| SV03 | 입출력·정보 역할 | 값/구조/출처/목적 구분. 추출 입력에 결과값 요구 금지; source trace 유지. | PARTIAL |
| SV04 | 식별 필요성 | 독립 식별/참조/수명 반례 검토. 후보·결과값·발생 구별. | PARTIAL |
| SV05 | 상태 귀속 | 구조화 입력에는 추출 발생/상태 없음; 판정값과 생명주기 분리. | PARTIAL |
| SV06 | 상황과 동작 원자성 | 정확 owner/version/selector/rule/근거, 단일 의미 효과. 복합 gate 분리 HOLD. | PARTIAL |
| SV07 | 기획·설계 추적 및 반례 | R2 및 기존 1123 동작·70 LF·delta 연결 유지; SW/UA/IF 전체 의미 검증 미완료. | PARTIAL |
| SV08 | 용어 정확성 | 용어가 실제 의미를 정확하게 전달하는가? 한국어 표준명과 legacy ID 분리. | PARTIAL |

- SV02~07 정확 원문 복원 및 사용자 검토
- 기존 R2 13개 HOLD 유지; 모든 미집중 항목 의미 검증 필요
- R02: 비정형 지원 범위/정확 자료와 field mapping, 규칙·선택·보완 저장
- R03: extraction input/result, 조건부 occurrence 및 버전/멱등/저장·게이트 원자 계약, G3/G4
- R04: 구조화 직접 입력과 추출 후보 선택을 별도 경로로 표시; 필수 UI 강제 금지
- R05: 공식 외부 ID/규칙·readback·허용 범위; 외부 실행 및 P2 금지
- G5 330 UA/37 SW/7 FLO/65 platform/IF01~08 전수 대조 미완료
- 정책 및 DB 테이블/전체 버전 보존 여부는 기존 합의와 별도 결정

- 검토 방법: ID별 정의·대상·상태·관계·조건·동작·입출력·오류의 정확성과 누락 여부를 확인한다. 누락은 미정의로 기록하고 추정하지 않는다.
- 이 문서는 R3 행동 인덱스와 R4 원문 링크를 포함하는 전수 탐색용이며, 모든 R4 동작 계약을 한 화면에 펼친 완성본은 아니다.
