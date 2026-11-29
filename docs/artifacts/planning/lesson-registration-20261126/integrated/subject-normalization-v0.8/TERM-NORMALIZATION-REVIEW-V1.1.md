# 용어 정규화 V1.1 — 전수 재분류

[검증 규칙](./TERM-NORMALIZATION-VALIDATION-V1.1.md) · [기계 원장](./term-normalization-v1.1.json) · [동작 계약 추적](./term-action-contract-review-v1.1.json). 기준 e72cda2a7d0b7f1e766f7d5eaed631c13aa3682f.

**권장 재분류 / 사용자 검토 대기 / 실제 정본·DB·실행 권한 변경 없음.**

## 1. 기존 155개 객체 후보의 분류
| 분류 | 기존 후보 수 |
|---|---:|
| 값 | 35 |
| 처리 문맥 | 6 |
| 객체 | 98 |
| 관계 | 10 |
| 규칙 | 5 |
| 파생 판정 | 1 |

독립 객체 개수나 DB 테이블 수가 아니다. 모든 기존 ID 및 세부 subtype 보존.

## 2. 객체 후보 전수 재분류
| 기존 ID | 새 분류 및 정확 용어 | 분리 이유 |
|---|---|---|
| `O.SERVICE_PASSWORD_CREDENTIAL` | VALUE · **자체 비밀번호 인증 정보** | 정확 슬롯의 원자/복합 데이터; 로그인 식별 문자열과 해당 인증 제공자의 비밀번호를 결합한 일시 입력. |
| `O.EXTERNAL_PASSWORD_CREDENTIAL` | VALUE · **외부 비밀번호 인증 정보** | 정확 슬롯의 원자/복합 데이터; 로그인 식별 문자열과 해당 인증 제공자의 비밀번호를 결합한 일시 입력. |
| `O.SERVICE_OTP_CREDENTIAL` | VALUE · **자체 일회 인증 정보** | 정확 슬롯의 원자/복합 데이터; 특정 인증 도전값과 그에 대한 일회 코드를 결합한 일시 입력. |
| `O.FEDERATED_CREDENTIAL` | VALUE · **연계 인증 응답 데이터** | 응답 행위가 아니라 인증 제공자와 응답 증명 데이터. |
| `O.VISIT` | CONTEXT · **서비스 접속 문맥** | 접속한다는 동작과 접속 발생 귀속을 분리. 영구 접속 기록 필요성 미입증. |
| `O.ACCOUNT` | OBJECT · **서비스 계정** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 차자유 내 레슨 소유권과 접근 권한이 귀속되는 계정 하나. |
| `O.PASSWORD_BINDING` | RELATION · **계정-비밀번호 검증자 연결** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 서비스 계정에 연결된 정확 인증 수단 하나. 비밀번호 검증자 또는 제공자 내 인증 주체로 구분. |
| `O.PROVIDER_BINDING` | RELATION · **계정-연계 인증 주체 연결** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 서비스 계정에 연결된 정확 인증 수단 하나. 비밀번호 검증자 또는 제공자 내 인증 주체로 구분. |
| `O.AUTH_ATTEMPT` | CONTEXT · **자체 인증 처리 문맥** | 인증 시도 자체는 처리 문맥, 인증한다는 행위 및 결과 데이터 분리. |
| `O.SESSION` | CONTEXT · **자체 인증 세션 문맥** | 세션은 접근 세대의 논리 문맥. 접근 증표는 비밀값, 실제 접근 권한은 판정. |
| `O.EVIDENCE` | OBJECT · **판정 근거 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 어떤 출처의 어느 위치를 언제 확인했는지와 정확 근거 유형을 보유한 기록. |
| `O.RULE` | RULE · **규칙 버전** | 대상·행위·조건·제약·효과·판정 방법의 정확 버전 명세; 대상·동작·필드·업무 범위의 판정 조건을 정의한 규칙의 정확 버전. |
| `O.TERMS_DECISION` | OBJECT · **자체 약관 결정 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 자체 약관 동의 기록과 외부 공식 약관에 대한 사용자의 직접 결정 보고. |
| `O.SIGNUP_INPUT` | VALUE · **가입 신청 정보** | 정확 슬롯의 원자/복합 데이터; 가입 시 접속 문맥, 선택 인증 방식, 약관 결정의 묶음. |
| `O.ERROR` | VALUE · **오류 정보값** | 정확 슬롯의 원자/복합 데이터; 정확 처리 문맥에서 반환할 비민감 오류 코드, 설명, 근거 참조. |
| `O.INTERVAL` | VALUE · **현지 시간 범위값** | 정확 슬롯의 원자/복합 데이터; 같은 현지 시간대에서 의미가 확정된 시작·종료 시각의 범위. |
| `O.WEEKLY_SLOT` | VALUE · **요일별 가능 시간값** | 정확 슬롯의 원자/복합 데이터; 요일과 현지 시간 범위를 결합한 반복 주간 시간 조건. |
| `O.SUBJECT` | VALUE · **레슨 분야 분류값** | 정확 슬롯의 원자/복합 데이터; 분류 체계와 그 안의 정확 코드로 표현되는 분야·지역·플랫폼 분류값. |
| `O.REGION` | VALUE · **지역 분류값** | 정확 슬롯의 원자/복합 데이터; 분류 체계와 그 안의 정확 코드로 표현되는 분야·지역·플랫폼 분류값. |
| `O.PRICE` | VALUE · **저장 가격 조건값** | 정확 슬롯의 원자/복합 데이터; 레슨 가격을 나타내는 금액, 통화, 적용 단위의 조합. |
| `O.PRICE_CONVERSION` | VALUE · **가격 환산 결과값** | 정확 슬롯의 원자/복합 데이터; 원 가격 조건을 특정 근거 규칙과 수업 시간/회차 조건에 따라 환산한 가격 조건. |
| `O.CAPACITY` | VALUE · **수강 인원 조건값** | 정확 슬롯의 원자/복합 데이터; 레슨 제공 시 인원 수 관련 조건의 묶음. |
| `O.FILE_CONTENT` | VALUE · **파일 내용값** | 정확 슬롯의 원자/복합 데이터; 파일 이름, 내용 바이트, 미디어 형식, 바이트 수의 묶음. |
| `O.MATERIAL_TEXT` | OBJECT · **텍스트 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_TEXT` | RELATION · **텍스트 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_TEXT` | OBJECT · **텍스트 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_TEXT` | OBJECT · **텍스트 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.MATERIAL_IMAGE` | OBJECT · **이미지 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_IMAGE` | RELATION · **이미지 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_IMAGE` | OBJECT · **이미지 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_IMAGE` | OBJECT · **이미지 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.MATERIAL_VIDEO` | OBJECT · **영상 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_VIDEO` | RELATION · **영상 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_VIDEO` | OBJECT · **영상 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_VIDEO` | OBJECT · **영상 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.MATERIAL_AUDIO` | OBJECT · **음원 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_AUDIO` | RELATION · **음원 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_AUDIO` | OBJECT · **음원 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_AUDIO` | OBJECT · **음원 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.MATERIAL_DOCUMENT` | OBJECT · **문서 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_DOCUMENT` | RELATION · **문서 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_DOCUMENT` | OBJECT · **문서 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_DOCUMENT` | OBJECT · **문서 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.MATERIAL_URL` | OBJECT · **링크 제공 자료** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스가 하나의 수신 결과로 관리하는 텍스트·이미지·영상·음원·문서·링크 중 한 자료. |
| `O.USE_URL` | RELATION · **링크 사용 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 정확 부모의 특정 위치/목적에 자료 하나를 사용한다는 연결. |
| `O.RIGHT_URL` | OBJECT · **링크 이용 권리 진술 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료와 이용 목적에 대해 권리 보유/허용 여부를 주체가 진술한 기록. |
| `O.DISCLOSURE_URL` | OBJECT · **링크 공개 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 자료의 특정 목적에 허용할 공개 범위에 관한 사용자 결정. |
| `O.CURRICULUM` | OBJECT · **커리큘럼 회차 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 레슨의 회차 순번과 해당 회차 제공 내용·조건·자료 사용의 묶음. |
| `O.FAQ` | OBJECT · **FAQ 항목 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 부모 레슨의 하나의 공개 FAQ 질문과 그에 대응하는 답변. |
| `O.PORTFOLIO` | OBJECT · **포트폴리오 항목 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 레슨 소개에 포함하는 하나의 작업 사례, 설명 및 그 자료 사용 관계. |
| `O.PACKAGE` | OBJECT · **가격 패키지 정보 후보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 플랫폼이 요구하는 하나의 가격 패키지 제목, 가격, 설명과 제공 조건 후보. |
| `O.EXTRA_OPTION` | OBJECT · **추가 옵션 정보 후보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 기본 제공 조건에 덧붙는 추가 서비스/가격의 한 항목. |
| `O.LESSON_CONTENT` | VALUE · **저장 레슨 내용값** | 정확 슬롯의 원자/복합 데이터; 저장 레슨 또는 그 편집에 포함된 제목·제공 조건·소개·자료 사용 관계 등 의미 필드의 묶음. |
| `O.LESSON` | OBJECT · **저장 레슨** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스 계정이 관리하는 하나의 레슨에 대한 최신 저장 정보 단위. |
| `O.NEW_EDIT` | OBJECT · **신규 레슨 편집본** | 편집하는 동작이 아니라 실제 변경·저장·폐기할 편집 데이터. |
| `O.EXISTING_EDIT` | OBJECT · **기존 레슨 편집본** | 편집하는 동작이 아니라 실제 변경·저장·폐기할 편집 데이터. |
| `O.SNAPSHOT` | OBJECT · **승인·실행용 고정 입력 정보** | 승인·실행 재현에 필요한 불변 정보만. 전체 과거 레슨 복사 강제 금지. |
| `O.EXTERNAL_AUTH` | CONTEXT · **외부 인증 처리 문맥** | 인증 시도 자체는 처리 문맥, 인증한다는 행위 및 결과 데이터 분리. |
| `O.EXTERNAL_ACCOUNT` | OBJECT · **외부 계정 식별 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 플랫폼에서 공식 인증·관측 근거로 구별되는 외부 계정의 참조. |
| `O.EXTERNAL_SESSION` | CONTEXT · **업무용 외부 인증 세션 문맥** | 세션은 접근 세대의 논리 문맥. 접근 증표는 비밀값, 실제 접근 권한은 판정. |
| `O.ACCOUNT_LINK` | RELATION · **계정 관리 연결** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 서비스 계정과 검증된 외부 계정 사이의 내부 관리 연결. |
| `O.EXT_KMONG_PRODUCT` | OBJECT · **크몽 서비스 상품 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_KMONG_PACKAGE` | OBJECT · **크몽 가격 패키지 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_KMONG_OPTION` | OBJECT · **크몽 가격 옵션 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_KMONG_EXPERT_PROFILE` | OBJECT · **크몽 전문가 소개 프로필 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_TALING_CLASS` | OBJECT · **탈잉 클래스 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_TALING_TUTOR_PROFILE` | OBJECT · **탈잉 튜터 프로필 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_TALING_CURRICULUM_SESSION` | OBJECT · **탈잉 커리큘럼 회차 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_TALING_SCHEDULE` | OBJECT · **탈잉 클래스 일정 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_SOOMGO_PROFILE` | OBJECT · **숨고 고수 프로필 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_SOOMGO_SERVICE_REL` | OBJECT · **숨고 제공 서비스 관계 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_PROFILE` | OBJECT · **프람피 전문가 프로필 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_FIELD_REL` | OBJECT · **프람피 제공 레슨 분야 관계 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_CURRICULUM` | OBJECT · **프람피 커리큘럼 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_PRICE_ENTRY` | OBJECT · **프람피 시간별 비용 항목 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_PORTFOLIO_ITEM` | OBJECT · **프람피 포트폴리오 항목 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_FAQ_ANSWER` | OBJECT · **프람피 FAQ 답변 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_EDUCATION_ENTRY` | OBJECT · **프람피 학력 항목 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_TRAINING_ENTRY` | OBJECT · **프람피 교육 이수 항목 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_PROMPIE_CAREER_ENTRY` | OBJECT · **프람피 경력 항목 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_MULE_POST` | OBJECT · **뮬 개인레슨 게시글 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_MULE_BOARD` | OBJECT · **뮬 개인레슨 게시판 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_HIPHOPPLAYA_POST` | OBJECT · **힙합플레이야 홍보 게시글 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_HIPHOPPLAYA_BOARD` | OBJECT · **힙합플레이야 홍보 게시판 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_HIPHOPLE_POST` | OBJECT · **힙합LE 레슨 장터 게시글 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.EXT_HIPHOPLE_CATEGORY` | OBJECT · **힙합LE 레슨 분류 식별 정보 후보** | 공통 참조 데이터 후보. 실제 외부 실체·관계·값의 구별은 공식 근거 후. 25개 subtype 유지. |
| `O.TARGET_OBSERVATION` | OBJECT · **외부 대상 식별 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 외부 대상의 정확 키·부모·계정 등 동일성 근거를 특정 시점에 관측한 기록. |
| `O.LESSON_LINK` | RELATION · **레슨 관리 관계** | 정확 양 끝점·방향·범위·필요시 기간으로 정의하는 연결 사실; 저장 레슨과 정확하게 식별·검증된 외부 모집 대상 사이의 내부 관리 관계. |
| `O.SUPPORT_RULE` | RULE · **플랫폼 업무 지원 규칙** | 대상·행위·조건·제약·효과·판정 방법의 정확 버전 명세; 정확 플랫폼·대상 유형·업무 종류에 대해 지원/차단/직접 수행 범위를 정한 버전 규칙. |
| `O.NATIVE_FIELD_SPEC` | RULE · **외부 필드 규격** | 대상·행위·조건·제약·효과·판정 방법의 정확 버전 명세; 특정 플랫폼과 대상 유형에서 쓰기/조회하는 정확 외부 필드의 이름, 식별 키와 규칙. |
| `O.SELECTION` | VALUE · **업무 범위 정보** | 선택한 정확 범위의 값. 선택 동작·선택 처리 문맥·수락 범위 고정 분리. |
| `O.JOB` | OBJECT · **업무 정보** | 조회·연결 대상인 업무 정보와 준비/실행 문맥의 수명 분리. |
| `O.GOAL` | OBJECT · **업무 목표 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 하나의 업무에서 정확 외부 대상/신규 slot에 대해 달성해야 하는 구체적인 처리 또는 조회·안내 목표. |
| `O.INPUT_PLAN` | OBJECT · **플랫폼 입력안** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 업무 목표와 고정 원본 입력에 기초해 변환한 플랫폼 입력 후보들의 버전 집합. |
| `O.INPUT_EDIT` | OBJECT · **플랫폼 입력안 편집본** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 입력안 버전에 대해 수정할 값 또는 변경 명령을 관리하는 편집 단위. |
| `O.INPUT_CHECK` | OBJECT · **필드 검사 근거 기록** | 검사하는 동작 및 파생 판정과 정확 근거 기록 구별. 검사별 보유 필요성 검토. |
| `O.QUESTION` | OBJECT · **정보 보완 질문 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 입력안 버전에서 누락·불확실·충돌 등의 검사를 해결하기 위해 사용자에게 요구하는 구체적인 정보 요청. |
| `O.APPLY_DECISION` | OBJECT · **보완값 적용 범위 결정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 사용자가 특정 보완값을 이번 업무에만, 저장 레슨에도, 또는 재사용 범위에 적용할지 결정한 기록. |
| `O.ACCESS_CHECK` | OBJECT · **내부 접근 검사 근거 기록** | 검사하는 동작 및 파생 판정과 정확 근거 기록 구별. 검사별 보유 필요성 검토. |
| `O.EXT_PERMISSION` | OBJECT · **외부 권한 검사 근거 기록** | 검사하는 동작 및 파생 판정과 정확 근거 기록 구별. 검사별 보유 필요성 검토. |
| `O.PREREQUISITE` | OBJECT · **외부 선행 요건 검사 근거 기록** | 검사하는 동작 및 파생 판정과 정확 근거 기록 구별. 검사별 보유 필요성 검토. |
| `O.EXTERNAL_TERMS` | OBJECT · **외부 약관 결정 보고 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 자체 약관 동의 기록과 외부 공식 약관에 대한 사용자의 직접 결정 보고. |
| `O.DIRECT_REPORT` | OBJECT · **외부 직접 수행 보고 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 사용자가 외부 공식 절차에서 직접 행동했다는 보고. |
| `O.DIFF` | VALUE · **외부 정보 변경 차이값** | 정확 슬롯의 원자/복합 데이터; 기존 외부 대상의 관측값과 플랫폼 입력안의 변경값, 공유 정보 영향 범위를 비교한 결과. |
| `O.INFO_APPROVAL` | OBJECT · **정보 승인 결정 기록** | 승인/거절 결정값과 승인한다는 행위 및 불변 결정 기록 분리. 철회는 별도 사실. |
| `O.EXEC_APPROVAL` | OBJECT · **실행 승인 결정 기록** | 승인/거절 결정값과 승인한다는 행위 및 불변 결정 기록 분리. 철회는 별도 사실. |
| `O.EXEC_CHECK` | OBJECT · **업무 조건 검사 근거 기록** | 검사하는 동작 및 파생 판정과 정확 근거 기록 구별. 검사별 보유 필요성 검토. |
| `O.ACCEPTED_EXECUTION` | OBJECT · **업무 수락 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 내부 실행 요청을 승인된 정확 대상·목표·입력 버전·권한 범위로 수락했음을 보존한 기록. |
| `O.WRITE_ATTEMPT` | CONTEXT · **외부 쓰기 처리 문맥** | 외부 쓰기 한 시도의 발생·정확 효과 영역·세대. 시도 기록/실제 쓰기 동작 분리. |
| `O.OBSERVATION` | OBJECT · **외부 관측 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 외부 대상의 특정 차원 또는 필드 값을 조회 시점에 독립적으로 관측한 기록. |
| `O.EFFECT_RESULT` | OBJECT · **개별 외부 효과 판정 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 수락 목표의 외부 효과 발생 여부를 시도 및 독립 증거로 판정한 기록. |
| `O.LAST_OBSERVATION` | ASSESSMENT · **최근 유효 관측 선택 판정** | 정확 대상·차원별 유효 관측을 선택하는 판정. 독립 상태/객체 정본 불필요. |
| `O.OBS_CHANGE` | VALUE · **외부 관측 차이값** | 전후 비교 산출값. 미관측과 변화 없음 구별. |
| `O.ISSUE` | OBJECT · **업무 문제 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 처리 또는 운영 문맥에서 발견된 해결이 필요한 문제 한 건. |
| `O.FOLLOWUP` | VALUE · **후속 조치 후보값** | 후속 조치 후보의 값. 승인 또는 실행 요청 아님. |
| `O.JOB_RESULT` | OBJECT · **업무 결과 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 수락 업무의 개별 목표 결과와 문제·후속 후보를 연결한 결과 보고 단위. |
| `O.SESSION_CLEANUP` | OBJECT · **외부 세션 정리 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 외부 세션의 새 접근 차단과 실제 자원 폐기가 확인되었는지의 검사 기록. |
| `O.RIGHT_REQUEST` | OBJECT · **개인정보 권리 요청 정보** | 권리 요청 정보와 처리 문맥 분리. |
| `O.RIGHT_RESULT` | OBJECT · **개인정보 권리 처리 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 권리 요청의 처리된 범위, 제한된 범위 및 그 근거를 확인한 기록. |
| `O.QUALITY_RULE` | RULE · **운영 품질 기준** | 대상·행위·조건·제약·효과·판정 방법의 정확 버전 명세; 정확 서비스 운영 지표에 대해 정상/미달을 판정하는 기준. |
| `O.QUALITY_SAMPLE` | OBJECT · **운영 지표 측정 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 품질 기준이 지정한 측정 범위/기간에서 얻은 지표 값. |
| `O.OPS_INCIDENT` | OBJECT · **운영 사건 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 운영 기준 미달 또는 장애의 발생과 해결을 관리하는 사건. |
| `O.OPS_RESPONSE` | OBJECT · **운영 조치 근거 기록** | 조사·조치·기록 동작은 분리하고 필요한 근거 데이터만 객체. |
| `O.MONITOR` | OBJECT · **자동 조회 설정 정보** | 조건부 설정 데이터와 실행 문맥 분리; 기본 채택 아님. |
| `O.RETENTION_APPROVAL` | OBJECT · **인증 유지 승인 결정 기록** | 승인/거절 결정값과 승인한다는 행위 및 불변 결정 기록 분리. 철회는 별도 사실. |
| `O.MONITOR_ALERT` | OBJECT · **자동 조회 알림 전달 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 자동 조회 설정이 허용한 정확 변화가 확인되었을 때의 전달 기록. |
| `O.WORKSPACE` | OBJECT · **작업 공간 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 별도 채택되는 작업 공간의 관리 단위. |
| `O.SEARCH_FILTER` | VALUE · **조회 검색 조건값** | 정확 슬롯의 원자/복합 데이터; 특정 조회에서 적용할 검색 조건과 페이지 증표. |
| `O.PLATFORM_CATEGORY` | VALUE · **플랫폼 분류값** | 정확 슬롯의 원자/복합 데이터; 분류 체계와 그 안의 정확 코드로 표현되는 분야·지역·플랫폼 분류값. |
| `O.PRICE_EDIT` | VALUE · **편집 가격 조건값** | 정확 슬롯의 원자/복합 데이터; 레슨 가격을 나타내는 금액, 통화, 적용 단위의 조합. |
| `O.LESSON_EDIT_CONTENT` | VALUE · **레슨 편집 내용값** | 정확 슬롯의 원자/복합 데이터; 저장 레슨 또는 그 편집에 포함된 제목·제공 조건·소개·자료 사용 관계 등 의미 필드의 묶음. |
| `O.EXTERNAL_OTP_CREDENTIAL` | VALUE · **외부 일회 인증 정보** | 정확 슬롯의 원자/복합 데이터; 특정 인증 도전값과 그에 대한 일회 코드를 결합한 일시 입력. |
| `O.EXTERNAL_VERIFICATION_DOCUMENT` | VALUE · **외부 공식 자격 제출 정보** | 정확 슬롯의 원자/복합 데이터; 공식 외부 자격·사업자 검증 화면에서 제출하는 파일과 해당 요건의 조합. |
| `O.DIRECT_PREREQUISITE_INPUT` | VALUE · **외부 직접 수행 요건 참조값** | 직접 수행해야 하는 정확 업무·규칙의 참조값; 수행 동작과 별개. |
| `O.MONITOR_EDIT` | VALUE · **자동 조회 편집 내용값** | 정확 슬롯의 원자/복합 데이터; 자동 조회 설정을 생성/수정하기 전 편집값의 묶음. |
| `O.MONITOR_ALERT_RULE` | RULE · **자동 조회 알림 조건 규칙** | 대상·행위·조건·제약·효과·판정 방법의 정확 버전 명세; 관측 변화 중 알림을 발생시킬 차원과 조건. |
| `O.AUTH_METHOD_OFFER` | VALUE · **제공 인증 방식 목록값** | 정확 슬롯의 원자/복합 데이터; 현재 서비스가 제공하는 자체 인증 방식과 해당 규칙의 목록. |
| `O.RIGHT_SCOPE` | VALUE · **개인정보 권리 범위값** | 정확 슬롯의 원자/복합 데이터; 정확 정보주체의 특정 정보 인스턴스·처리 목적 또는 필드에 대해 행사하려는 권리의 범위. |
| `O.SAVE_NEW_REQUEST` | OBJECT · **신규 레슨 저장 요청 정보** | 정확 payload·멱등키·결과 조회 근거에 필요한 요청 정보와 요청 동작·처리 수명 분리. |
| `O.SAVE_EXISTING_REQUEST` | OBJECT · **기존 레슨 저장 요청 정보** | 정확 payload·멱등키·결과 조회 근거에 필요한 요청 정보와 요청 동작·처리 수명 분리. |
| `O.LINK_REQUEST` | OBJECT · **레슨 관리 연결 요청 정보** | 정확 payload·멱등키·결과 조회 근거에 필요한 요청 정보와 요청 동작·처리 수명 분리. |
| `O.EXEC_REQUEST` | OBJECT · **업무 실행 요청 정보** | 정확 payload·멱등키·결과 조회 근거에 필요한 요청 정보와 요청 동작·처리 수명 분리. |
| `O.LESSON_EDIT_DIFF` | VALUE · **레슨 변경 차이값** | 비교 산출값; 필요한 근거만 고정 입력에 포함. 별도 영구 ID 불필요 후보. |
| `O.LESSON_DELETE_IMPACT` | VALUE · **레슨 관리 종료 영향값** | 영향 검사 결과값; 내부 삭제/해제와 실제 외부 삭제 구별. |
| `O.LINK_REMOVE_IMPACT` | VALUE · **관리 관계 해제 영향값** | 영향 검사 결과값; 내부 삭제/해제와 실제 외부 삭제 구별. |
| `O.RETENTION_NOTICE` | VALUE · **보존 제한 안내 정보** | 안내 내용값과 전달 동작 및 실제 권리 처리 구별. |
| `O.JOB_HISTORY` | VALUE · **업무 이력 조회값** | 원기록 조회값. 별도 영구 이력 객체 불필요. |
| `O.OPS_INQUIRY` | OBJECT · **운영 문의 요청 정보** | 정확 payload·멱등키·결과 조회 근거에 필요한 요청 정보와 요청 동작·처리 수명 분리. |
| `O.DIRECT_DRAFT` | OBJECT · **직접 수행용 작성안** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 서비스 대행이 허용되지 않는 범위에서 사용자가 직접 활용할 수 있는 작성 후보. |
| `O.MONITOR_RISK` | VALUE · **인증 유지 위험 안내 정보** | 정확 슬롯의 원자/복합 데이터; 조건부 인증 유지 범위와 만료·위험을 설명하는 안내. |
| `O.MONITOR_CLEANUP` | OBJECT · **자동 조회 정리 근거 기록** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 조건부 자동 조회의 실행 종료, 접근 차단, 자원 폐기 판정을 각각 기록한 결과. |
| `N.INPUT` | OBJECT · **플랫폼 입력 후보값 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 입력안 버전의 특정 의미 필드에 대응하는 하나의 플랫폼 입력 후보. |
| `N.EXTRACT` | OBJECT · **추출 후보값 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 제공 자료에서 추출된 특정 의미 필드의 후보값 한 건. |
| `N.CONFLICT` | OBJECT · **편집 충돌 정보** | 정확 충돌 후보 데이터와 충돌 판단/선택 동작 분리. |
| `N.ALTERNATIVE` | OBJECT · **대체 후보값 정보** | 실제 동작에서 독립 참조·관리하거나 필요한 근거로 보유할 실체/정보 산출물; 정확 보완 질문의 제약을 충족하기 위해 제안된 하나의 대체 의미값. |

## 3. 상태·값·판정 60개
| 기존 축 | 분류·귀속 | 정의 |
|---|---|---|
| `ST.VISIT_LIFECYCLE` 접속 문맥 수명 | STATE · CTX.VISIT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.ACCOUNT_LIFECYCLE` 서비스 계정 존속 | STATE · OBJ.ACCOUNT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.ACCOUNT_ACCESS_POLICY` 계정 접근 제한 | STATE · OBJ.ACCOUNT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.CREDENTIAL_BINDING` 인증 수단 연결 유효성 | STATE · REL.PASSWORD_BINDING \| REL.PROVIDER_BINDING | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.AUTH_ATTEMPT_PHASE` 인증 시도 처리 단계 | STATE · CTX.AUTH_ATTEMPT \| CTX.EXTERNAL_AUTH | 인증 수명과 검증 성공/거절의 결과값 분리 검토 |
| `ST.KNOWLEDGE` 결과 인지 상태 | ASSESSMENT · CTX.RESULT_CHECK | 확인 기록 부재·진행·근거 부족·확인 결과의 인지 판정; 처리 세대 수명 분리 |
| `ST.SESSION_GRANT` 세션 접근 부여 상태 | STATE · CTX.SESSION \| CTX.EXTERNAL_SESSION | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.TIME_VALIDITY` 시간 유효성 | ASSESSMENT · expires_at 또는 until에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.SESSION_ACCESS` 유효 세션 접근 판정 | ASSESSMENT · 세션 부여·만료·권한 검사에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.CLEANUP_KNOWLEDGE` 외부 접근 자원 폐기 확인 | ASSESSMENT · 종료 조건·실제 자원 할당/폐기 근거·CTX.RESULT_CHECK에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.LESSON_MANAGEMENT` 저장 레슨 관리 상태 | STATE · OBJ.LESSON | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.EDIT_LIFECYCLE` 편집 문맥 수명 | STATE · OBJ.NEW_EDIT \| OBJ.EXISTING_EDIT \| OBJ.INPUT_EDIT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.EDIT_DIRTY` 편집 변경 여부 | ASSESSMENT · 편집값 비교에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.FIELD_PRESENCE` 필드 값 존재 상태 | ASSESSMENT · LF 및 정확 저장/편집 슬롯 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.FIELD_EDIT_INTENT` 필드 변경 의도 | VALUE · 편집 변경 명령의 정확 필드 슬롯; 객체 자체 상태 아님 | 변경 요청 payload, 상태 및 동작 자체 아님 |
| `ST.FIELD_CHECK_RESULT` 개별 필드 검사 판정 | ASSESSMENT · OBJ.INPUT_CHECK 및 기타 검사 근거에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VALUE_COMPLETENESS` 복합값 구성 완결성 | ASSESSMENT · 복합값 필수 구성에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.SCOPED_MEMBERSHIP` 부모-하위 항목 소속 | ASSESSMENT · 실제 소속 관계에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.MATERIAL_RETENTION` 자료 보존 상태 | STATE · O.MATERIAL_* | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.RELATION_LIFECYCLE` 관리·사용 연결 상태 | ASSESSMENT · REL.ACCOUNT_LINK \| REL.LESSON_LINK \| O.USE_*의 현재 관계 정본 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.MATERIAL_USE_PERMISSION` 자료 이용 허용 판정 | ASSESSMENT · 권리 진술·공개 결정·공식 정책에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VERSION_RELATION` 기준 버전 정합 상태 | ASSESSMENT · 현재 버전/참조 관계에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.SELECTION_LIFECYCLE` 업무 범위 선택 문맥 | STATE · CTX.SELECTION | OPEN/REMOVED 문맥 상태, FROZEN은 수락 관계에서 파생 |
| `ST.PREPARATION` 대상별 업무 준비 상태 | ASSESSMENT · OBJ.JOB의 준비 버전; 새 독립 축 및 참조 관계에서 파생 | 기존 혼합 표시 호환 투영, 상태 정본 없음 |
| `ST.PREPARATION_BLOCKERS` 준비/수락 차단 조건 집합 | ASSESSMENT · 정확 준비/수락/실행 문맥의 필요한 검사에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.TARGET_RESOLUTION` 외부 작업 대상 식별 판정 | ASSESSMENT · OBJ.GOAL/VAL.SELECTION의 정확 목표·대상 판정 문맥 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.APPROVAL_APPLICABILITY` 승인 적용 가능성 | ASSESSMENT · 정확 승인 결정/현재 대상·버전·범위·평가시점 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.COMMAND_COMMIT` 내부 명령의 처리 정본 | STATE · CTX.INTERNAL_COMMAND + 정확 요청 정보 | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.WORK_LIFECYCLE` 수락 대상 업무 수명 | STATE · CTX.WORK_EXECUTION | 수락 이후 실행 문맥; NOT_ACCEPTED는 문맥 부재/수락 판정 |
| `ST.WRITE_ATTEMPT_PHASE` 외부 쓰기 시도 수명 | STATE · CTX.WRITE_ATTEMPT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.EFFECT_ASSESSMENT` 개별 외부 효과 판정 | ASSESSMENT · 정확 목표·논리 효과·시도별 OBJ.EFFECT_RESULT의 최신 근거 판정 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.READ_REQUEST_PHASE` 외부 조회 요청 수명 | STATE · CTX.READ_REQUEST | PENDING/ENDED 요청 수명과 관측 확보·실패 판정 분리 권장 |
| `ST.OBSERVATION_QUALITY` 외부 관측 근거 품질 | ASSESSMENT · OBJ.OBSERVATION/OBJ.TARGET_OBSERVATION의 정확 관측 기록과 CTX.READ_REQUEST 최신 시도 투영 | 실제 외부 상태와 조회/관측 품질 구별 |
| `ST.OBS_RECEIPT` 외부 접수 관측값 | VALUE · OBJ.OBSERVATION.receipt | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_REVIEW` 외부 심사 관측값 | VALUE · OBJ.OBSERVATION.review | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_PUBLICATION` 외부 공개 관측값 | VALUE · OBJ.OBSERVATION.publication | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.OBS_RECRUITMENT` 외부 모집 가능 관측값 | VALUE · OBJ.OBSERVATION.recruitment | 공식 관측값; 미확인/미적용은 별도 판정 |
| `ST.NATIVE_STATE_KNOWLEDGE` 플랫폼 고유 상태 확인 | ASSESSMENT · 공식 native 관측 기록/최신 투영 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.RECRUITMENT_GOAL_ASSESSMENT` 사용자 모집 목표 판정 | ASSESSMENT · 개별 목표와 관측에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.JOB_RESULT_ASSESSMENT` 대상 업무 결과 판정 | ASSESSMENT · OBJ.JOB의 정확 승인 목표별 OBJ.JOB_RESULT 최신 투영 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EFFECT_DISPUTE` 외부 효과 충돌 영역 상태 | ASSESSMENT · CTX.EFFECT_SCOPE의 활성 분쟁 episode | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.ISSUE_RESOLUTION` 문제 해결 여부 | ASSESSMENT · OBJ.ISSUE \| OBJ.QUESTION의 현재 해결 판정; 불변 발생/검사 기록에서 파생 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.VALUE_DECISION` 후보값 사용 의사 | VALUE · OBJ.EXTRACT \| OBJ.ALTERNATIVE | 사용/거절/보류 결정값. 미결정은 결정 부재 판정 |
| `ST.CONFLICT_CHOICE` 저장 버전 충돌 선택 | VALUE · OBJ.CONFLICT | 충돌 선택값; 저장값 선택은 저장 완료 아님 |
| `ST.RIGHT_REQUEST_PHASE` 권리 요청 처리 단계 | STATE · CTX.RIGHT_PROCESS | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.RIGHT_RESULT_ASSESSMENT` 권리 요청 처리 결과 | VALUE · OBJ.RIGHT_RESULT | 불변 결과 기록의 판정 결과값; 처리 단계 아님 |
| `ST.INCIDENT_LIFECYCLE` 운영 사건 대응 상태 | STATE · CTX.OPS_INCIDENT_RESPONSE | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.MONITOR_LIFECYCLE` 조건부 자동 조회 설정 상태 | STATE · CTX.MONITOR_RUN | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.WORKSPACE_LIFECYCLE` 조건부 작업 공간 관리 상태 | STATE · OBJ.WORKSPACE | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.PREP_PHASE` 준비 처리 단계 | STATE · CTX.JOB_PREPARATION | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |
| `ST.PREP_DISPOSITION` 준비 대상 처분 | VALUE · 정확 목표/영향 범위의 처분 결정, CTX.JOB_PREPARATION | 정확 목표/영향 범위의 포함·보류·제외 결정값. 현재 처분은 결정에서 도출 |
| `ST.PREP_READINESS` 검토 준비 충족 판정 | ASSESSMENT · OBJ.JOB 준비 세대의 검사 결과 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.ACCOUNT_MATCH` 외부 예상 계정 일치 판정 | ASSESSMENT · CTX.EXTERNAL_AUTH/CTX.EXTERNAL_SESSION/CTX.EXTERNAL_ACCESS의 예상 계정과 검증 근거 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.APPROVAL_WITHDRAWAL` 수락 전 승인 철회 | ASSESSMENT · 정확 승인 기록+CTX.APPROVAL_REVOCATION | 철회 사실의 현재 판정; 불변 승인 기록 직접 수정 금지 |
| `ST.WRITE_CLAIM` 동일 효과 영역 실행 예약 | ASSESSMENT · CTX.EFFECT_SCOPE의 활성 쓰기 예약 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EFFECT_WRITE_BLOCKERS` 정확 효과 영역 쓰기 차단 | ASSESSMENT · CTX.EFFECT_SCOPE의 현재 검사 | 정확 근거 기반 현재 판정/투영; 직접 상태 변경 금지 |
| `ST.EXTRACTION_PHASE` 자료 정보 추출 처리 단계 | STATE · CTX.EXTRACTION_RUN | 추출 수명과 완료/실패 결과값 분리 |
| `ST.MATERIAL_RECEIVE_PHASE` 자료 수신 처리 단계 | STATE · CTX.MATERIAL_RECEIVE | 수신 처리 수명과 실제 수신 결과 분리 |
| `ST.EXTERNAL_ACCESS_PHASE` 업무 한정 외부 접근 문맥 | STATE · CTX.EXTERNAL_ACCESS | 접근 처리 문맥과 실제 접근 권한 판정 구별 |
| `ST.VIEWER_GRANT_LIFECYCLE` 일회용 뷰어 접근 증표 수명 | STATE · CTX.VIEWER_GRANT | 동일 귀속 대상/문맥의 상태; 실제 전이 계약 별도 검증 |

## 4. 문맥 및 관계 후보
| 정확 문맥 | 키 |
|---|---|
| `CTX.RESULT_CHECK` 결과 확인 문맥 | 확인 주체 + 정확 대상 ID 또는 멱등 키 + 질문/필드/목적 + 확인 세대 |
| `CTX.INTERNAL_COMMAND` 내부 명령 문맥 | owner + 명령 종류 + 정확 대상 + 멱등 키 + 정규 입력 digest |
| `CTX.EXTRACTION_RUN` 원본 정보 추출 처리 문맥 | owner + 편집 ID + 편집 revision + 자료 ID/revision 집합 + 추출 요청 ID |
| `CTX.MATERIAL_RECEIVE` 자료 수신 문맥 | owner + 수신 요청 ID + 자료 유형 + 입력 digest(가능 시) |
| `CTX.READ_REQUEST` 외부 조회 요청 문맥 | 요청 ID + 정확 대상 ID/후보 + 목적/조회 차원 + 권한 문맥(해당 시) |
| `CTX.EFFECT_SCOPE` 외부 효과 충돌 범위 | 환경 + 플랫폼 + 검증 외부 계정 ID + 정확 외부 객체/신규 slot + 겹치는 변경 영역 + 분쟁 episode ID(해당 시) |
| `CTX.EXTERNAL_ACCESS` 업무 한정 외부 접근 문맥 | owner + job + platform + auth_attempt + generation |
| `CTX.VIEWER_GRANT` 일회 뷰어 접근 증표 문맥 | grant_id + owner + generation + purpose + expires_at |
| `CTX.SELECTION` 업무 범위 선택 처리 문맥 | 선택 세대+정확 범위값 |
| `CTX.JOB_PREPARATION` 업무 준비 처리 문맥 | 업무 ID+준비 세대+정확 목표/영향 범위 |
| `CTX.WORK_EXECUTION` 수락 업무 실행 문맥 | 업무 ID+수락 기록+실행 세대 |
| `CTX.RIGHT_PROCESS` 개인정보 권리 처리 문맥 | 요청 ID+처리 세대 |
| `CTX.MONITOR_RUN` 조건부 자동 조회 실행 문맥 | 설정 ID+버전+실행 세대 |
| `CTX.APPROVAL_REVOCATION` 승인 철회 발생 문맥 | 승인 ID+주체/권한+시점 |
| `CTX.OPS_INCIDENT_RESPONSE` 운영 사건 대응 문맥 | 사건 ID+대응 세대 |

- `REL.OWNER` 계정과 레슨/자료의 소유 귀속 — 정확 끝점·수량 검증 대기
- `REL.CONTAINS` 정확 부모/하위 항목의 소속 — 정확 끝점·수량 검증 대기
- `REL.ROLE_ASSIGNMENT` 수행자와 정확 업무 역할 배정 — 정확 끝점·수량 검증 대기
- `REL.AUTH_SCOPE` 인증 문맥과 계정/업무/범위의 귀속 — 정확 끝점·수량 검증 대기
- `REL.APPROVAL_BINDING` 승인 기록과 정확 대상/버전의 연결 — 정확 끝점·수량 검증 대기
- `REL.ACCEPTANCE_FREEZE` 수락 기록과 고정된 목표/승인/입력값 — 정확 끝점·수량 검증 대기
- `REL.EVIDENCE_REFERENCE` 정확 기록/규칙/판정의 근거 참조 — 정확 끝점·수량 검증 대기
- `REL.ATTEMPT_CORRELATION` 요청 정보와 처리 문맥의 상관 관계 — 정확 끝점·수량 검증 대기
- `REL.OBSERVATION_TARGET` 관측 기록과 안정 외부 대상 식별정보 — 정확 끝점·수량 검증 대기

## 5. 동작 228개 전수 분류
효과 분류 및 처분 권장, 실제 동작 계약 확정 아님.
| 기존 동작 | 효과 종류·검토 처분 | 근거 |
|---|---|---|
| `B.VISIT` 서비스 접속 | NAVIGATE / SPLIT | 사용자가 서비스에 접속한다 / 내부 시스템이 접속 문맥을 개시한다. |
| `B.READ_SUPPORT` 서비스 이용 안내 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CHOOSE_AUTH` 서비스 인증 방식 선택 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DECIDE_TERMS` 서비스 약관 동의 결정 | MAKE_DECISION / BOUNDARY | 사용자 의사와 내부 결정 기록 반영 분리 |
| `B.START_SIGNUP` 가입 요청 전달 | REQUEST / SPLIT | 가입 신청 정보를 전달한다 / 가입 목적 인증 문맥을 개시한다. |
| `B.START_LOGIN` 로그인 인증 시도 시작 | START_CONTEXT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_RECOVERY` 계정 복구 인증 시작 | REQUEST / SPLIT | 복구 요청을 전달한다 / 복구 인증 문맥을 개시한다. |
| `B.SUBMIT_PASSWORD` 자체 로그인 인증 정보 제출 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SUBMIT_OTP` 서비스 일회 코드 제출 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SUBMIT_FEDERATED` 공식 인증 연계 응답 전달 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.VERIFY_PASSWORD` 자체 로그인 자격 검증 | EVALUATE / BOUNDARY | 자격 검증과 비밀 폐기 안전 경계 |
| `B.VERIFY_PROVIDER` 공식 인증 응답 검증 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.VERIFY_OTP` 서비스 일회 인증 코드 검증 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_ACCOUNT` 검증된 가입 계정 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.BIND_PASSWORD` 가입 계정의 비밀번호 검증자 연결 | CREATE_RELATION / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.ISSUE_SESSION` 로그인 세션 발급 | START_CONTEXT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_AUTH_ERROR` 인증 실패 사유 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.LOGOUT` 서비스 로그아웃 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REVOKE_SESSION` 서비스 세션 무효화 | END_CONTEXT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CHECK_ACCESS` 서비스 계정 접근 권한 판정 | EVALUATE / TARGET_GAP | 정확 동작 ID·대상·슬롯·범위 추가 |
| `B.LIST_LESSONS` 소유 레슨 목록 조회 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LESSONS` 저장 레슨 목록 확인 | READ_DATA / TARGET_GAP | 목록 조회값과 레슨 인스턴스 및 빈 목록 구별 |
| `B.SELECT_LESSON` 저장 레슨 선택 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LESSON` 저장 레슨 내용 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_NEW_EDIT` 신규 레슨 편집 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_NEW_EDIT` 신규 레슨 작성 시작 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_EXISTING_EDIT` 기존 레슨 편집 시작 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_EXISTING_EDIT` 기존 레슨 편집 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SAVE_NEW_REQUEST` 신규 레슨 저장 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SAVE_EXISTING_REQUEST` 기존 레슨 저장 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SAVE_NEW` 신규 레슨 최초 저장 | CREATE_DATA / TARGET_GAP | 정확 신규 저장 요청·멱등키 연결 |
| `B.SAVE_EXISTING` 기존 레슨 변경 저장 | MODIFY_DATA / TARGET_GAP | 정확 기존 저장 요청·기준 버전·멱등키 연결 |
| `B.DISCARD_NEW` 신규 편집 폐기 | END_OBJECT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DISCARD_EXISTING` 기존 미저장 편집 폐기 | END_OBJECT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_DELETE_LESSON` 저장 레슨 삭제 의사 전달 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DELETE_LESSON` 저장 레슨 내부 삭제 | END_OBJECT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SNAPSHOT` 준비·승인에 필요한 레슨 값 고정 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_SUPPORT_AUTH` 플랫폼 지원 범위와 제약 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CHOOSE_PLATFORM` 업무 대상 플랫폼 선택 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_SELECTION` 대상별 업무 선택 문맥 생성 | START_CONTEXT / RENAME | 범위값과 선택 문맥 개시를 분리 |
| `B.SELECT_ACCOUNT` 업무 외부 계정 선택 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_ACCOUNT` 수락 전 업무 선택 계정 반영 | MODIFY_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SELECT_TARGET` 기존 외부 모집 대상 선택 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_TARGET` 수락 전 업무 기존 대상 반영 | MODIFY_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.PREPARE_REQUEST` 대상별 업무 준비 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.PREPARE_JOB` 대상별 업무 준비 생성 | START_CONTEXT / SPLIT | 업무 정보를 생성한다(필요 시) / 정확 준비 세대를 개시한다. |
| `B.CREATE_GOAL` 정확 외부 업무 목표 구성 | CREATE_DATA / TARGET_GAP | 신규 slot과 기존 대상 구별 |
| `B.CREATE_INPUT_PLAN` 플랫폼 입력안 버전 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_INPUT_PLAN` 플랫폼 입력안 검토 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_INPUT_CHECK` 입력 검증 문제 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_QUESTION` 보완 질문 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_QUESTION` 보완 질문 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DECIDE_APPLY_SCOPE` 보완값 적용 범위 결정 | MAKE_DECISION / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.PRICE_CONVERT` 가격 조건 환算 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_PRICE_CONVERSION` 가격 단위·환산 결과 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_EXTERNAL_AUTH_REQUEST` 업무용 외부 인증 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_EXTERNAL_AUTH` 공식 외부 인증 시도 생성 | START_CONTEXT / TARGET_GAP | 미확인 외부 계정 선행 요구 금지 |
| `B.DIRECT_EXTERNAL_PASSWORD` 외부 공식 로그인 입력 | PROVIDE_DATA / BOUNDARY | 공식 외부 입력; 내부 비밀 수신 없음 |
| `B.DIRECT_EXTERNAL_OTP` 외부 공식 추가 인증 입력 | PROVIDE_DATA / BOUNDARY | 공식 외부 입력; 내부 코드 수신 없음 |
| `B.CANCEL_EXTERNAL_AUTH` 진행 중 외부 인증 취소 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RECORD_EXTERNAL_AUTH` 외부 인증 결과 확인 | EVALUATE / SPLIT | 외부 인증 결과를 관측한다 / 근거를 기록한다 / 업무 접근 조건을 검증한다. |
| `B.IDENTIFY_EXTERNAL_ACCOUNT` 공식 외부 계정 식별 | EVALUATE / BOUNDARY | 계정 관측과 안정 식별 판정 분리 |
| `B.READ_EXTERNAL_ACCOUNT` 인증된 외부 계정 식별 정보 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REJECT_EXTERNAL_ACCOUNT` 외부 계정 후보 거절 | MAKE_DECISION / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.ISOLATE_EXTERNAL_SESSION` 업무용 외부 세션 생성 및 격리 | START_CONTEXT / BOUNDARY | 격리는 필수 불변식, 접근 부여·정리 검증 별도 |
| `B.CHECK_EXTERNAL_PERMISSION` 외부 업무 권한 검증 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_PERMISSION` 외부 권한 제한 판정 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DIRECT_TERMS_READ` 외부 공식 약관 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DIRECT_TERMS_DECISION` 외부 공식 약관 동의 결정 | MAKE_DECISION / BOUNDARY | 외부 의사 전달과 공식 효력·내부 보고 구별 |
| `B.DIRECT_VERIFICATION_DOCUMENT` 공식 외부 증빙 제출 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REPORT_DIRECT` 외부 공식 직접 수행 사실 보고 | PROVIDE_DATA / BOUNDARY | 보고 전달과 기록 생성, 독립 확인 구별 |
| `B.CHECK_PREREQUISITE` 공식 외부 선행 요건 판정 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_TARGET_LOOKUP` 기존 외부 대상 식별 조회 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.OBSERVE_TARGET` 기존 외부 대상 식별 관측 생성 | OBSERVE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_TARGET` 외부 대상 후보 및 식별 근거 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REJECT_TARGET` 외부 등록 대상 후보 거절 | MAKE_DECISION / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_LINK` 레슨-외부 모집 대상 내부 연결 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_LINK` 레슨-외부 모집 대상 내부 연결 생성 | CREATE_RELATION / TARGET_GAP | 연결 요청과 안정 외부 대상 identity 연결 |
| `B.REMOVE_LINK_REQUEST` 정확 내부 관리 연결 해제 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REMOVE_LINK` 내부 관리 연결 해제 | REMOVE_RELATION / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_DIFF` 외부 기존 정보와 변경 예정 정보 비교 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_DIFF` 변경 전후 차이 및 영향 검토 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_INFO_APPROVAL` 최종 정보 승인 대상 검토 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DECIDE_INFO` 최종 등록·변경 정보 승인 결정 | MAKE_DECISION / BOUNDARY | 사용자 승인 의사와 내부 기록 확정 분리 |
| `B.READ_EXEC_SCOPE` 최종 업무 범위 및 확인 읽기 범위 검토 | READ_DATA / BOUNDARY | 정확 목표·입력 버전·계정·읽기 범위 |
| `B.DECIDE_EXEC` 실행 범위 승인 결정 | MAKE_DECISION / BOUNDARY | 사용자 승인 의사·내부 반영·수락 분리 |
| `B.WITHDRAW_APPROVAL` 수락 전 실행 승인 철회 요청 | REQUEST / BOUNDARY | 사용자 철회 요청과 실제 철회 사실 반영 분리 |
| `B.INVALIDATE_APPROVAL` 승인 적용 불가 상태 반영 | EVALUATE / PROJECTION_REVIEW | 승인 적용 가능성 재판정; 승인 원기록 state 직접 수정 제거 후보 |
| `B.CHECK_EXECUTION` 정확 업무 실행 조건 확인 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.ACCEPT_EXECUTION` 승인된 업무 수락 | ACCEPT_REQUEST / TARGET_GAP | 실행 요청·목표별 승인 입력·멱등키 연결 |
| `B.RECORD_ATTEMPT` 외부 쓰기 시도 기록 생성 | START_CONTEXT / SPLIT | 쓰기 문맥을 예약한다 / 시도 근거를 기록한다 / 실제 외부 쓰기 요청을 보낸다. 외부 쓰기 차단 유지. |
| `B.OBSERVE_STATUS` 정확 외부 대상 최신 상태 독립 조회 | OBSERVE / SPLIT | 내부 조회 요청 / 외부 응답 / 내부 관측 근거 기록 및 판정 분리. |
| `B.JUDGE_EFFECT` 목표 외부 효과 발생 여부 판정 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.UPDATE_LAST_OBS` 마지막 유효 관측 참조 갱신 | DERIVE_PROJECTION / PROJECTION_REVIEW | 차원별 최신 유효 관측 재계산; 직접 정본 갱신 제거 후보 |
| `B.CREATE_LAST_OBS` 최초 유효 관측 참조 생성 | DERIVE_PROJECTION / PROJECTION_REVIEW | 최근 유효 관측 파생 선택; 별도 영구 생성 제거 후보 |
| `B.COMPARE_OBSERVATIONS` 동일 대상 상태 변화 비교 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_JOB` 대상별 업무 진행 상태 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_JOB_RESULT` 업무 결과 확인 | READ_DATA / BOUNDARY | 목표 종류별 결과; 종료와 성공 구별 |
| `B.READ_EFFECT` 업무 외부 효과 근거 검토 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LAST_OBS` 마지막 유효 외부 조회 정보 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.OPEN_EXTERNAL_URL` 확인된 외부 게시 주소 열기 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_STATUS_READ` 정확 등록 대상 최신 상태 조회 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_OBSERVATION` 외부 조회 결과 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_ISSUE` 업무 문제 기록 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_FOLLOWUP` 허용된 후속 조치 후보 구성 | DERIVE_CANDIDATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_ISSUE` 업무 문제 및 제한 사유 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_FOLLOWUP` 후속 조치 후보 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_EFFECT_READ` 효과 불명 목표 독립 확인 조회 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REMAINDER` 미발생 잔여 목표 새 준비 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REJECTION_FIX` 반려 외부 모집 대상 수정 준비 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REVIEW` 변경안 재심사 준비 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.HOLD_JOB` 대상별 업무 보류 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.EXCLUDE_JOB` 수락 전 대상별 업무 제외 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RECONSIDER_JOB` 보류 대상 조건 재검토 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_HELD` 업무 보류 상태 반영 | MAKE_DECISION / PROJECTION_REVIEW | 정확 영향 범위의 처분 적용; JOB 혼합 state 직접 갱신 제거 |
| `B.SET_EXCLUDED` 수락 전 업무 제외 상태 반영 | MAKE_DECISION / PROJECTION_REVIEW | 정확 영향 범위의 처분 적용; 수락 후 금지 |
| `B.FINISH_JOB` 대상별 업무 종료 결과 생성 | END_CONTEXT / SPLIT | 실행 문맥 종료 / 목표별 결과 기록 및 집계 분리. 등록 성공과 구별. |
| `B.REQUEST_EXTERNAL_REVOKE` 업무용 외부 접근 철회 요청 | REQUEST / BOUNDARY | 접근 철회 요청, 업무 취소/원복 아님 |
| `B.BLOCK_EXTERNAL_SESSION` 업무용 외부 세션 접근 차단 | END_CONTEXT / BOUNDARY | 접근 차단과 폐기 구별 |
| `B.DISCARD_EXTERNAL_SESSION` 업무용 외부 세션 폐기 | DISPOSE_RESOURCE / BOUNDARY | 정확 자원 generation과 폐기 확인 |
| `B.VERIFY_CLEANUP` 접근 차단 및 세션 폐기 검증 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_CLEANUP` 외부 세션 정리 결과 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_RIGHT_RESULT` 정보 권리 처리 결과 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.VERIFY_RIGHT_SCOPE` 정보 권리 요청 범위 및 자격 판정 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.MEASURE_QUALITY` 운영 품질 지표 측정 | OBSERVE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CREATE_OPS_INCIDENT` 운영 기준 미달 사건 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.OPS_RESPONSE` 운영 사건 조사·조치 기록 | MULTI_EFFECT_REVIEW / SPLIT | 운영 사건을 조사한다 / 조치한다 / 근거를 기록한다. |
| `B.READ_OPS` 운영 문의 처리 상태 확인 후보 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_WORKSPACE` 작업 공간 생성 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SELECT_WORKSPACE` 작업 공간 선택 후보 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SEARCH_LESSON` 레슨 목록 검색 조건 전달 후보 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SEARCH_EXTERNAL` 외부 대상 검색 조건 전달 후보 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.OPEN_DIRECT_PLATFORM` 외부 공식 화면 이동 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_TARGET` 조건부 MONITOR_TARGET 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_FIELDS` 조건부 MONITOR_FIELDS 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_START` 조건부 MONITOR_START 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_END` 조건부 MONITOR_END 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_INTERVAL` 조건부 MONITOR_INTERVAL 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_ALERT_RULE` 조건부 MONITOR_ALERT_RULE 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_CHANNEL` 조건부 MONITOR_CHANNEL 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.SET_MONITOR_METHOD` 조건부 MONITOR_METHOD 설정 의도 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RECEIVE_SAVE_NEW` 레슨 저장 요청 수신 — NEW | RECEIVE_REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_SAVE_NEW` 레슨 저장 요청 처리 결과 확인 — NEW | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RETRY_SAVE_NEW` 미반영 확인된 레슨 저장 새 요청 — NEW | REQUEST / BOUNDARY | 미반영 및 지연 반영 불가 근거 필요 |
| `B.REQUEST_DISCARD_NEW` 미저장 레슨 편집 폐기 선택 — NEW | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.LEAVE_NEW_EDIT` 레슨 편집 문맥 이탈 — NEW | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CONTINUE_NEW_EDIT` 미저장 레슨 편집 계속 — NEW | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RECEIVE_SAVE_EXISTING` 레슨 저장 요청 수신 — EXISTING | RECEIVE_REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_SAVE_EXISTING` 레슨 저장 요청 처리 결과 확인 — EXISTING | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RETRY_SAVE_EXISTING` 미반영 확인된 레슨 저장 새 요청 — EXISTING | REQUEST / BOUNDARY | 미반영 및 지연 반영 불가 근거, 기준 버전 재검사 |
| `B.REQUEST_DISCARD_EXISTING` 미저장 레슨 편집 폐기 선택 — EXISTING | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.LEAVE_EXISTING_EDIT` 레슨 편집 문맥 이탈 — EXISTING | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CONTINUE_EXISTING_EDIT` 미저장 레슨 편집 계속 — EXISTING | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.BUILD_LESSON_EDIT_DIFF` 레슨 저장본·편집 및 준비 영향 비교 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LESSON_EDIT_DIFF` 레슨 변경 차이·준비 영향 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_LIST_RETRY` 레슨 목록 재조회 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DESELECT_PLATFORM` 수락 전 대상 플랫폼 선택 해제 | SELECT_SCOPE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DIRECT_SIGNUP` 외부 공식 계정 가입 절차 직접 수행 | DIRECT_EXTERNAL_PROCEDURE / BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |
| `B.DIRECT_SETTLEMENT` 외부 공식 정산 설정 직접 수행 | DIRECT_EXTERNAL_PROCEDURE / BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |
| `B.RECEIVE_LINK_REQUEST` 내부 연결 요청 수신 | RECEIVE_REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LINK_REQUEST` 내부 연결 요청 처리 결과 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_INPUT_EDIT` 최종 입력안 수정 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.START_INPUT_EDIT` 입력안 편집 생성 | CREATE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RECEIVE_EXEC_REQUEST` 실행 요청 수신 기록 | RECEIVE_REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_EXEC_REQUEST` 실행 요청 수락 상태 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.BUILD_JOB_HISTORY` 업무 이력 조회 구성 | DERIVE_PROJECTION / PROJECTION_REVIEW | 업무 이력 조회값 구성; 영구 이력 객체 아님 |
| `B.READ_JOB_HISTORY` 업무 이력 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_DIRECT_DRAFT` 제한 업무 직접 작성안 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RETURN_DRAFT_JOB` 직접 작성안에서 준비 문맥 복귀 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CALCULATE_DELETE_IMPACT` 저장 레슨 삭제 영향 검사 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_DELETE_IMPACT` 레슨 삭제 영향 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CALCULATE_LINK_IMPACT` 관리 연결 해제 영향 검사 | EVALUATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_LINK_IMPACT` 관리 연결 해제 영향 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_ACCOUNT_LINK` 외부 계정 관리 연결 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REMOVE_ACCOUNT_LINK` 외부 계정 연결 해제 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.LEAVE_INPUT_EDIT` 입력안 편집 문맥 이탈 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.CONTINUE_INPUT_EDIT` 입력안 편집 계속 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DISCARD_INPUT_EDIT_REQUEST` 미저장 입력안 폐기 선택 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DISCARD_INPUT_EDIT` 미저장 입력안 편집 폐기 | END_OBJECT / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_PRIVACY_RULE` 서비스 설정·권리 안내 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_ACCOUNT_LINK` 외부 계정 관리 정보 열람 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.RETURN_HOME` 서비스 홈 문맥 복귀 | NAVIGATE / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.PROVIDE_IDENTITY_EVIDENCE` 비민감 대상 확인 자료 제공 | PROVIDE_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_DRAFT_SAVE` 외부 임시저장 업무 준비 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_DRAFT_READ` 외부 임시저장 조회 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_FIRST_SCHEDULE` 최초 모집 일정 설정 준비 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REPRESENTATIVE` 대표 서비스 지정 준비 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_MONITOR_RISK` 인증 유지 위험·기간 확인 후보 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DECIDE_RETENTION` 인증 유지 승인 결정 후보 | MAKE_DECISION / BOUNDARY | 조건부 결정과 실제 인증 유지 분리 |
| `B.READ_MONITOR_CONFIG` 자동 조회 설정·운영 상태 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_MONITOR_START` 자동 조회 시작 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_MONITOR_CHANGE` 자동 조회 설정 변경 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_MONITOR_EXCLUDE` 제한 자동 조회 대상 제외 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_MONITOR_ISSUE` 자동 조회 실패·종료 제한 사유 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_MONITOR_ALERT` 상태 변화 알림과 관측 근거 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_MONITOR_STOP` 자동 조회 종료 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.WITHDRAW_RETENTION` 인증 유지 승인 철회 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_MONITOR_CLEANUP` 자동 조회 종료 및 인증 정리 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_OPS_INQUIRY` 운영 장애 확인 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.READ_RETENTION_NOTICE` 자료·계정·개인정보 보존 제한 확인 | READ_DATA / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_DRAFT_REVISION` 직접 작성안 보완 요청 후보 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.REQUEST_REINCLUDE` 제외 등록 대상 재포함 요청 | REQUEST / KEEP_PENDING_CONTRACT | 정확 주체·대상·효과·권한·전이·오류 계약 의미 검증 미완료 |
| `B.DIRECT_REGISTRATION` 내부 작성안으로 직접 등록 후보 | DIRECT_EXTERNAL_PROCEDURE / BLOCKED_COMPOUND | 외부 직접 수행의 복합 절차; 공식 세부 행위/범위 근거 전 원자 동작 확정 금지 |
| `N.B.PROVIDE_EDIT_VALUE` 편집값 제공 | PROVIDE_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.SET_EDIT_VALUE` 편집값 반영 | MODIFY_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.EXTRACT_VALUE` 추출 후보 생성 | DERIVE_CANDIDATE / KEEP_TYPED_PENDING_CONTRACT | 정확 자료·추출 세대·필드·편집 버전 연결; 후보 결정과 저장 분리. |
| `N.B.DECIDE_EXTRACT_VALUE` 추출 후보 사용 결정 | MAKE_DECISION / KEEP_TYPED_PENDING_CONTRACT | 정확 자료·추출 세대·필드·편집 버전 연결; 후보 결정과 저장 분리. |
| `N.B.PROVIDE_PLATFORM_VALUE` 플랫폼 입력 후보값 제공 | PROVIDE_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.BUILD_PLATFORM_VALUE` 플랫폼 입력 후보 생성 | DERIVE_CANDIDATE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.READ_PLATFORM_VALUE` 플랫폼 입력 후보 조회 | READ_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.CHECK_REQUIRED` 필수값 검사 | EVALUATE / KEEP_TYPED_PENDING_CONTRACT | 후보 부재도 검사 대상. 정확 필드 슬롯·규칙·검사 종류 연결. |
| `N.B.CHECK_FORMAT` 형식 검사 | EVALUATE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.CHECK_SOURCE` 근거 검사 | EVALUATE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.CHECK_CONFLICT` 충돌 검사 | EVALUATE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.CHOOSE_EDIT_SLOT` 수정 항목 선택 | SELECT_SCOPE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.DECIDE_CONFLICT` 저장 버전 충돌 해결값 선택 | MAKE_DECISION / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.DECIDE_ALTERNATIVE` 대체 후보 사용 결정 | MAKE_DECISION / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.REQUEST_RIGHT` 정보 권리 행사 요청 | REQUEST / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.SELECT_WORK_KIND` 업무 종류 선택 | SELECT_SCOPE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.REQUEST_EXECUTION` 승인 업무 실행 요청 | REQUEST / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.PROVIDE_MATERIAL` 자료 제공 | PROVIDE_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.RECEIVE_MATERIAL` 자료 수신 | RECEIVE_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.ATTACH_MATERIAL` 자료 사용 관계 추가 | CREATE_RELATION / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.DETACH_MATERIAL` 자료 사용 관계 제거 | REMOVE_RELATION / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.DECLARE_MATERIAL_RIGHT` 자료 이용 권리 진술 | PROVIDE_DATA / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.DECIDE_MATERIAL_DISCLOSURE` 자료 공개 범위 결정 | MAKE_DECISION / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.REQUEST_MATERIAL_DETACH` 자료 사용 관계 제거 요청 | REQUEST / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |
| `N.B.SELECT_MATERIAL_PURPOSE` 자료 사용 목적 선택 | SELECT_SCOPE / KEEP_TYPED_PENDING_CONTRACT | 정확 변형별 허용 대상·구성값·부모·권한·효과를 보존. 사용자 제공과 내부 반영, 외부 실행은 구분. |

### 유형화 통합 후보 11개
| 제안 동작 | 기존 변형 | 제약 |
|---|---|---|
| 신규/기존 편집 요청을 전달한다 | `B.REQUEST_NEW_EDIT`, `B.REQUEST_EXISTING_EDIT` | 신규는 저장 대상 없음, 기존은 정확 레슨 |
| 레슨 편집본을 생성한다 | `B.START_NEW_EDIT`, `B.START_EXISTING_EDIT` | 신규 빈값, 기존 격리 기준 버전; 저장 효과 없음 |
| 레슨 저장 요청을 전달한다 | `B.SAVE_NEW_REQUEST`, `B.SAVE_EXISTING_REQUEST` | 실제 생성/수정은 별도 동작 |
| 레슨 저장 요청을 수신한다 | `B.RECEIVE_SAVE_NEW`, `B.RECEIVE_SAVE_EXISTING` | 정확 요청·키 |
| 레슨 저장 요청 결과를 확인한다 | `B.READ_SAVE_NEW`, `B.READ_SAVE_EXISTING` | 읽기만 |
| 미반영 확정된 저장을 다시 요청한다 | `B.RETRY_SAVE_NEW`, `B.RETRY_SAVE_EXISTING` | 지연 반영 불가, 기준 버전 재검사 |
| 편집본 폐기를 요청한다 | `B.REQUEST_DISCARD_NEW`, `B.REQUEST_DISCARD_EXISTING` | 요청만 |
| 편집본을 폐기한다 | `B.DISCARD_NEW`, `B.DISCARD_EXISTING` | 저장 레슨 영향 없음 |
| 편집 화면에서 이탈한다 | `B.LEAVE_NEW_EDIT`, `B.LEAVE_EXISTING_EDIT` | 자동 폐기 아님 |
| 편집본 작업을 재개한다 | `B.CONTINUE_NEW_EDIT`, `B.CONTINUE_EXISTING_EDIT` | 열린 편집본 |
| 조건부 자동 조회 설정값을 전달한다 | `B.SET_MONITOR_TARGET`, `B.SET_MONITOR_FIELDS`, `B.SET_MONITOR_START`, `B.SET_MONITOR_END`, `B.SET_MONITOR_INTERVAL`, `B.SET_MONITOR_ALERT_RULE`, `B.SET_MONITOR_CHANNEL`, `B.SET_MONITOR_METHOD` | 8개 정확 슬롯, 기본 범위 미채택 |

## 6. 검증 결과
| 검사 | 결과 |
|---|---|
| object_concepts | 155 |
| object_legacy | 341 |
| action_concepts | 228 |
| action_contracts | 1123 |
| action_legacy | 1124 |
| action_groups | 11 |
| action_group_members | 28 |
| action_count_if_only_grouped | 211 |
| state_concepts | 60 |
| existing_contexts | 8 |
| additional_context_candidates | 7 |
| relations | 9 |
| fields | 70 |
| values | 404 |
| enums | 39 |
| external_native_candidates | 25 |
| missing_objects | 0 |
| missing_actions | 0 |
| duplicate_new_object_ids | 0 |
| duplicate_contracts | 0 |
| unclassified_actions | 0 |
| unknown_types | 0 |
| unknown_field_types | 0 |
| unmapped_units | 0 |
| duplicate_unit_class | 0 |
| external_execution | 0 |

### 계약 플래그 (중복 가능)
| 항목 | 수 |
|---|---:|
| TARGET_ROLE_UNSPECIFIED | 6 |
| COMPOUND_ACTION | 12 |
| MULTIPLE_OPERANDS_ROLE_UNCONFIRMED | 64 |
| TARGET_CORRELATION_GAP | 8 |
| EXTERNAL_BOUNDARY | 99 |
| PROJECTION_WRITE_REVIEW | 6 |
| EXACT_PARENT_REQUIRED | 33 |
| SOURCE_BINDING_PENDING | 320 |
| ABSENT_CANDIDATE_TARGET | 70 |

## 7. 잔여 사항
- 155개 후보의 주 분류 및 표현 정규화 권장안; 98개 OBJECT 분류도 독립 보유/최소성·필드 계약을 확정한 수량이 아님. V1.0의 14개 유형화 제안은 subtype 보존 참조로만 유지.
- 1,123개 동작 계약 입력/결과 타입·기존 대상 후보·슬롯 전수 연결. 효과 분류는 후보이며 특히 prefix 기반 분류에 대해 실제 의미 검토 필요. 정확 대상 역할·권한·guard·오류·전이·도달 가능성·기획 근거 전수 검증 미완료.
- 처리 단계와 종료 결과의 정확 분리, 관계 끝점/카디널리티, 원래 2,185개 슬롯의 새 경로, 불변 기록의 보유 필요성과 최소 보존 기간은 G3/G4 검토 대상.
- 25개 외부 대상의 공식 identity·실체/관계/값 구분·상태·허용 동작·규격·권한은 근거 미확정. 외부 수행 허용 0.
- 기존 V0.7 도메인/동작 blob 불일치 대조 및 기획 V1.2/스토리 V3.1-R4 전수 추적 미완료.
- 기존 정본·DB·구현 변경 없음; 조건부 모니터링·인증 유지·작업 공간 등 신규 채택 없음.
