# 세부 용어 정의 2차 — 자료·권리·공개·근거

한글 용어 중심의 정의 후보. 신규 식별자·상태 전이·조건은 정본 확정 전이며 외부 실행 승인 아님. 관련 타입은 다른 세부 묶음과 동일 식별자로 연결. 전체 의미 검증 미완료.

### 자료 종류

식별자: `E.MATERIAL_KIND` · ENUM

자료 내용의 의미 및 표현 형식 분류. 별도 객체의 생명주기 아님.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 텍스트 | E.MATERIAL_KIND.TEXT | 사용자가 제공한 비정형 또는 구조화 문자열 자료 |
| 이미지 | E.MATERIAL_KIND.IMAGE | 이미지 파일 자료 |
| 영상 | E.MATERIAL_KIND.VIDEO | 영상 파일 자료 |
| 음원 | E.MATERIAL_KIND.AUDIO | 오디오 파일 자료 |
| 문서 | E.MATERIAL_KIND.DOCUMENT | 문서 파일 자료 |
| 링크 | E.MATERIAL_KIND.URL | 외부 주소 참조값; 원격 내용과 동일하지 않음 |

판정: PARTIAL

### 파일 내용값

식별자: `VAL.FILE_CONTENT` · COMPOSITE_VALUE

제공 파일의 정확 내용 및 형식 메타데이터. 자료 자체의 독립 동일성과 구별.

식별/귀속: 정확 자료의 내용 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 파일명 | F.FILE_CONTENT.name | 파일명 | 제공 파일 이름; 파일 동일성 자체 아님 (V.FILE_NAME) | 1 |
| 바이트 | F.FILE_CONTENT.bytes | 바이트 | 파일 내용 바이트 (V.BINARY) | 1 |
| 미디어 유형 | F.FILE_CONTENT.mime | 미디어 유형 | 파일 내용 미디어 형식 (V.MIME) | 1 |
| 바이트 수 | F.FILE_CONTENT.size | 바이트 수 | 파일 바이트 수 (V.BYTE_COUNT) | 1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 바이트 수와 내용 일치 검증
- 파일명·MIME만으로 실제 형식 확정 금지
- 허용 크기 및 종류는 규칙으로 별도 정의

판정: PARTIAL

### 근거 기록

식별자: `OBJ.EVIDENCE` · RECORD

특정 출처의 정확 위치와 시점에서 확인한 정보 또는 관측 근거를 고정한 참조 기록. 근거 기록 자체와 규칙 충족 판정은 별개.

식별/귀속: evidence_id + 출처/위치/시점; digest는 보조

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 정확 객체 식별값 | F.EVIDENCE.id | 정확 객체 식별값 | 근거 기록의 고유 식별값 (V.ID.EVIDENCE) | 1 |
| 근거 종류 | F.EVIDENCE.kind | 근거 종류 | 근거 유형 (E.EVIDENCE) | 1 |
| 자료 ID | F.EVIDENCE.source | 자료 ID | 근거 출처 식별값 (V.SOURCE_KEY) | 1 |
| 자료 참조 | F.EVIDENCE.locator | 자료 참조 | 검토 가능한 근거 위치; 비밀 제외 (V.LOCATOR) | 1 |
| 자료 내 위치 | F.EVIDENCE.position | 자료 내 위치 | 근거 자료 내 위치 (V.SOURCE_POSITION) | 0..1 |
| 확인 시각 | F.EVIDENCE.at | 확인 시각 | 시각 (V.TIME) | 1 |
| 내용 해시 | F.EVIDENCE.digest | 내용 해시 | 지정 알고리즘으로 계산한 내용 해시 (V.DIGEST) | 0..1 |
| 해시 알고리즘 | F.EVIDENCE.hash_algorithm | 해시 알고리즘 | 해시 알고리즘 이름 (V.HASH_ALGORITHM) | 0..1 |

상태: 기록 내용 자체는 불변; 현재 적용·권리·보존은 별도

- 근거 기록은 후속 검증 결과를 암묵적으로 확정하지 않음
- 비밀이 포함된 locator 또는 세션 토큰 저장 금지
- digest가 존재할 때 알고리즘도 필요

판정: PARTIAL

### 자료 보유 상태

식별자: `ST.MATERIAL_RETENTION` · STATE_AXIS

사용 관계 존재/권리/보존 제한과 별개. REMOVED는 외부 공개물 삭제를 의미하지 않음; 실제 폐기 근거 필요. 삭제 이력 영구 보존을 강제하지 않음.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 보유 중 | ST.MATERIAL_RETENTION.RETAINED | 서비스 내 자료 관리·보존 중 |
| 제거됨 | ST.MATERIAL_RETENTION.REMOVED | 정확 자료의 내부 제거가 확인됨 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| RETAINED | REMOVED | 자료 제거 조건·관계·권리·보존 근거 해소 및 정확 제거 확인 |

- 사용 관계 존재/권리/보존 제한과 별개. REMOVED는 외부 공개물 삭제를 의미하지 않음; 실제 폐기 근거 필요. 삭제 이력 영구 보존을 강제하지 않음.

판정: PARTIAL

### 제공 자료

식별자: `OBJ.MATERIAL` · ENTITY

사용자가 제공한 하나의 자료. 여러 레슨/버전에서 사용 가능하며 자료 내용, 사용 관계, 권리 진술 및 공개 결정과 구별.

식별/귀속: 소유 계정+자료 종류+자료 식별값

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 자료 식별값 | F.MATERIAL.id | 동일 자료의 식별 | 자료 식별값 (V.MATERIAL_ID) | 1 |
| 소유 계정 | F.MATERIAL.owner | 내부 자료 관리의 귀속 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 자료 종류 | F.MATERIAL.kind | 자료 내용의 분기 | 자료 종류 (E.MATERIAL_KIND) | 1 |
| 텍스트 내용 | F.MATERIAL.text | 텍스트 자료 내용 | 일반 문자열 (V.TEXT) | 0..1 / TEXT에만 1 |
| 파일 내용값 | F.MATERIAL.file | 이미지·영상·음원·문서 파일 | 파일 내용값 (VAL.FILE_CONTENT) | 0..1 / IMAGE/VIDEO/AUDIO/DOCUMENT에만 1 |
| 링크 주소 | F.MATERIAL.url | 링크 자료의 정확 주소 | 웹 자원 주소 (V.URL) | 0..1 / URL에만 1 |
| 제공 시각 | F.MATERIAL.provided_at | 제공 발생 시각 | 시각 (V.TIME) | 1 |
| 제공 근거 | F.MATERIAL.source | 제공 출처의 정확 근거 | 근거 기록 (OBJ.EVIDENCE) | 1 |
| 자료 보유 상태 | F.MATERIAL.state | 내부 보유/제거 구분 | 자료 보유 상태 (ST.MATERIAL_RETENTION) | 1 |

상태: 자료 보유 상태 (ST.MATERIAL_RETENTION)

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 소유 | OBJ.ACCOUNT | 한 계정에 귀속 | 1 |
| 권리 진술 | OBJ.MATERIAL_RIGHT_DECLARATION | 정확 자료의 사용 권리 진술 | 0..n |
| 공개 결정 | OBJ.MATERIAL_DISCLOSURE_DECISION | 정확 자료 공개 범위 결정 | 0..n |
| 사용 관계 | REL.MATERIAL_USE | 각 사용은 정확 부모 버전에 귀속 | 0..n |

| 연결 동작 후보 | 효과 |
| --- | --- |
| OP.CREATE | 정확 자료 수신 및 생성 |
| OP.READ | 허용 권한과 범위에서 내용 조회 |
| OP.REMOVE | 관계·보존·권리 제한 확인 후 실제 자료 제거 |

- 자료 종류에 맞는 내용 슬롯 하나만 존재
- 사용 관계 해제와 자료 제거 및 외부 삭제 구별
- 자료 내용이 변경되는 경우 정확 출처/버전의 동일성 계약 미확정

판정: PARTIAL · 미정의 참조: OP.CREATE, OP.READ, OP.REMOVE

### 텍스트 자료

식별자: `OBJ.MATERIAL/TEXT` · VARIANT

텍스트 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.TEXT

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 이미지 자료

식별자: `OBJ.MATERIAL/IMAGE` · VARIANT

이미지 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.IMAGE

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 영상 자료

식별자: `OBJ.MATERIAL/VIDEO` · VARIANT

영상 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.VIDEO

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 음원 자료

식별자: `OBJ.MATERIAL/AUDIO` · VARIANT

음원 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.AUDIO

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 문서 자료

식별자: `OBJ.MATERIAL/DOCUMENT` · VARIANT

문서 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.DOCUMENT

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 링크 자료

식별자: `OBJ.MATERIAL/URL` · VARIANT

링크 종류의 제공 자료. 독립적인 새 객체 종류가 아니라 제공 자료의 종류 분기.

식별/귀속: OBJ.MATERIAL의 동일성 상속

상위 유형: 제공 자료 (`OBJ.MATERIAL`); 구분: E.MATERIAL_KIND.URL

상태: 부모 자료의 보유 상태를 사용

- 자료 종류와 내용 타입 일치

판정: PARTIAL

### 자료 사용 범위값

식별자: `VAL.MATERIAL_USE_SCOPE` · COMPOSITE_VALUE

자료의 사용 목적과 필요한 공개 범위를 정확 대상·버전에서 구분하기 위한 값.

식별/귀속: 소속 진술/결정/관계 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 사용 목적 | F.MATERIAL_USE_SCOPE.purpose | 자료 이용 목적 | 자료 이용 목적 (E.PURPOSE) | 1 |
| 대상 플랫폼 | F.MATERIAL_USE_SCOPE.platform | 특정 플랫폼 범위가 명시된 경우 | 외부 플랫폼 (E.PLATFORM) | 0..1 |
| 대상 외부 필드 | F.MATERIAL_USE_SCOPE.field | 특정 외부 필드 범위가 명시된 경우 | 플랫폼 내 공식 필드 식별값 후보 (V.NATIVE_FIELD_KEY) | 0..1 / 필드 제한은 정확 플랫폼과 부모를 함께 확인 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 필드 식별값만으로 외부 권한·공개 범위 추정 금지
- 구체 범위 조합 및 전역 공개의 의미는 규칙에서 결정

판정: PARTIAL

### 자료 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION` · RECORD

특정 주체가 정확 자료의 목적과 범위에 대해 사용 권리를 진술한 고정 기록. 법적 권리의 독립 검증이나 공개 동의와 구별.

식별/귀속: 진술 식별값+자료·진술 주체·목적·시점

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 권리 진술 식별값 | F.MATERIAL_RIGHT_DECLARATION.id | 정확 고정 진술 | 권리 진술 식별값 (V.MATERIAL_RIGHT_ID) | 1 |
| 진술 대상 자료 | F.MATERIAL_RIGHT_DECLARATION.material | 정확 자료 | 제공 자료 (OBJ.MATERIAL) | 1 |
| 진술 주체 | F.MATERIAL_RIGHT_DECLARATION.declarant | 권리를 진술한 실제 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 사용 범위 | F.MATERIAL_RIGHT_DECLARATION.scope | 목적과 범위 | 자료 사용 범위값 (VAL.MATERIAL_USE_SCOPE) | 1 |
| 권리 진술값 | F.MATERIAL_RIGHT_DECLARATION.statement | 진술 내용; 실제 권리 확인 아님 | 자료 권리 진술 (E.RIGHTS) | 1 |
| 진술 시각 | F.MATERIAL_RIGHT_DECLARATION.at | 해당 진술 시각 | 시각 (V.TIME) | 1 |

상태: 기록 내용 자체는 불변; 현재 적용·권리·보존은 별도

- 진술자의 권한 및 현재 적용 여부는 별도 검증
- 권리 진술과 공개 범위 결정은 서로 독립

판정: PARTIAL

### 자료 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION` · RECORD

권한 있는 주체의 정확 자료·목적·범위에 대한 공개 선택을 고정한 기록. 실제 플랫폼 게시와 구별.

식별/귀속: 결정 식별값+자료·결정 주체·범위·시점

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 공개 결정 식별값 | F.MATERIAL_DISCLOSURE_DECISION.id | 정확 고정 결정 | 공개 결정 식별값 (V.MATERIAL_DISCLOSURE_ID) | 1 |
| 결정 대상 자료 | F.MATERIAL_DISCLOSURE_DECISION.material | 정확 자료 | 제공 자료 (OBJ.MATERIAL) | 1 |
| 결정 주체 | F.MATERIAL_DISCLOSURE_DECISION.decider | 공개를 결정한 실제 주체 | 수행 주체 참조값 (V.ACTOR_REF) | 1 |
| 사용 범위 | F.MATERIAL_DISCLOSURE_DECISION.scope | 공개 목적 및 정확 범위 | 자료 사용 범위값 (VAL.MATERIAL_USE_SCOPE) | 1 |
| 공개 결정값 | F.MATERIAL_DISCLOSURE_DECISION.disclosure | 선택한 공개 범위 | 자료 공개 범위 (E.DISCLOSURE) | 1 |
| 결정 시각 | F.MATERIAL_DISCLOSURE_DECISION.at | 결정 시각 | 시각 (V.TIME) | 1 |

상태: 기록 내용 자체는 불변; 현재 적용·권리·보존은 별도

- 공개 결정이 실제 외부 전송 또는 법적 허용을 뜻하지 않음
- 이전 결정의 내용을 변경하지 않고 새 결정/철회 근거로 현재 적용 판정

판정: PARTIAL

### 자료 사용 관계

식별자: `REL.MATERIAL_USE` · RELATION

정확 부모 내용·버전에 하나의 자료를 특정 목적과 순서로 사용하는 연결 사실. 자료 자체의 보유 상태와 구별.

식별/귀속: 부모 내용 주소+자료 종류+사용 ID; 자료·목적·순번은 내용

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 자료 사용 식별값 | F.MATERIAL_USE.id | 정확 부모 안의 사용 관계 | 자료 사용 식별값 (V.MATERIAL_USE_ID) | 1 |
| 부모 내용 참조 | F.MATERIAL_USE.parent | 귀속 부모와 버전/항목 | 부모 내용 참조값 (V.PARENT_CONTENT_REF) | 1 |
| 사용 자료 | F.MATERIAL_USE.material | 정확 자료 참조 | 제공 자료 (OBJ.MATERIAL) | 1 |
| 사용 목적 | F.MATERIAL_USE.purpose | 해당 사용의 목적 | 자료 이용 목적 (E.PURPOSE) | 1 |
| 표시 순번 | F.MATERIAL_USE.position | 부모 안 표시 순서; 식별값 아님 | 목록 내 순번 (V.POSITION) | 1 |
| 권리 진술 참조 | F.MATERIAL_USE.right | 해당 이용의 정확 진술 근거 | 자료 사용 권리 진술 기록 (OBJ.MATERIAL_RIGHT_DECLARATION) | 0..1 |
| 공개 결정 참조 | F.MATERIAL_USE.disclosure | 해당 공개의 정확 결정 근거 | 자료 공개 결정 기록 (OBJ.MATERIAL_DISCLOSURE_DECISION) | 0..1 |

상태: 정확 부모 버전의 연결 존재 여부로 표현; 독립 가변 축 없음

| 관계 | 연결 대상 | 의미 | 수량 |
| --- | --- | --- | --- |
| 부모 내용 | VAL.LESSON_CONTENT | 확정 내용에 속할 수 있음 | 0..1 |
| 편집 내용 | VAL.LESSON_EDIT_CONTENT | 편집 내용에 속할 수 있음 | 0..1 |

| 연결 동작 후보 | 효과 |
| --- | --- |
| OP.CREATE | 정확 편집 부모에 사용 관계 생성 |
| OP.CHANGE | 가변 편집 관계의 목적/순서 변경 |
| OP.REMOVE | 가변 편집에서 사용 관계 제거; 자료 제거 아님 |

- 정확 부모 하나에 귀속
- 참조 권리/공개 기록은 동일 자료·목적에 일치해야 함
- 고정 확정 버전의 관계를 직접 변경하지 않음

판정: PARTIAL · 미정의 참조: OP.CREATE, OP.CHANGE, OP.REMOVE

### 텍스트 사용 관계

식별자: `REL.MATERIAL_USE/TEXT` · VARIANT

텍스트 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.TEXT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/TEXT

판정: PARTIAL

### 텍스트 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/TEXT` · VARIANT

텍스트 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.TEXT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/TEXT

판정: PARTIAL

### 텍스트 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/TEXT` · VARIANT

텍스트 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.TEXT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/TEXT

판정: PARTIAL

### 이미지 사용 관계

식별자: `REL.MATERIAL_USE/IMAGE` · VARIANT

이미지 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.IMAGE

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/IMAGE

판정: PARTIAL

### 이미지 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/IMAGE` · VARIANT

이미지 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.IMAGE

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/IMAGE

판정: PARTIAL

### 이미지 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/IMAGE` · VARIANT

이미지 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.IMAGE

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/IMAGE

판정: PARTIAL

### 영상 사용 관계

식별자: `REL.MATERIAL_USE/VIDEO` · VARIANT

영상 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.VIDEO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/VIDEO

판정: PARTIAL

### 영상 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/VIDEO` · VARIANT

영상 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.VIDEO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/VIDEO

판정: PARTIAL

### 영상 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/VIDEO` · VARIANT

영상 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.VIDEO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/VIDEO

판정: PARTIAL

### 음원 사용 관계

식별자: `REL.MATERIAL_USE/AUDIO` · VARIANT

음원 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.AUDIO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/AUDIO

판정: PARTIAL

### 음원 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/AUDIO` · VARIANT

음원 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.AUDIO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/AUDIO

판정: PARTIAL

### 음원 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/AUDIO` · VARIANT

음원 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.AUDIO

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/AUDIO

판정: PARTIAL

### 문서 사용 관계

식별자: `REL.MATERIAL_USE/DOCUMENT` · VARIANT

문서 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.DOCUMENT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/DOCUMENT

판정: PARTIAL

### 문서 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/DOCUMENT` · VARIANT

문서 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.DOCUMENT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/DOCUMENT

판정: PARTIAL

### 문서 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/DOCUMENT` · VARIANT

문서 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.DOCUMENT

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/DOCUMENT

판정: PARTIAL

### 링크 사용 관계

식별자: `REL.MATERIAL_USE/URL` · VARIANT

링크 자료에 한정된 사용 관계. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: REL.MATERIAL_USE의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 관계 (`REL.MATERIAL_USE`); 구분: E.MATERIAL_KIND.URL

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/URL

판정: PARTIAL

### 링크 사용 권리 진술 기록

식별자: `OBJ.MATERIAL_RIGHT_DECLARATION/URL` · VARIANT

링크 자료에 한정된 사용 권리 진술 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_RIGHT_DECLARATION의 동일성 및 정확 자료 종류

상위 유형: 자료 사용 권리 진술 기록 (`OBJ.MATERIAL_RIGHT_DECLARATION`); 구분: E.MATERIAL_KIND.URL

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/URL

판정: PARTIAL

### 링크 공개 결정 기록

식별자: `OBJ.MATERIAL_DISCLOSURE_DECISION/URL` · VARIANT

링크 자료에 한정된 공개 결정 기록. 공통 구성과 식별 규칙을 상속한다.

식별/귀속: OBJ.MATERIAL_DISCLOSURE_DECISION의 동일성 및 정확 자료 종류

상위 유형: 자료 공개 결정 기록 (`OBJ.MATERIAL_DISCLOSURE_DECISION`); 구분: E.MATERIAL_KIND.URL

상태: 부모 유형의 상태/불변성 규칙을 상속

- 참조 대상은 OBJ.MATERIAL/URL

판정: PARTIAL

### 자료 수신 단계

식별자: `ST.MATERIAL_RECEIVE_PHASE` · STATE_AXIS

부분 수신/응답 유실을 생성 확정으로 간주하지 않음. R2 단계와 결과 분리.

식별/귀속: 정확 귀속 인스턴스당 하나의 상태축

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 수신 중 | ST.MATERIAL_RECEIVE_PHASE.RECEIVING | 정확 요청 항목의 자료 수신·검증 진행 |
| 수신 처리 종료 | ST.MATERIAL_RECEIVE_PHASE.ENDED | 수신 시도의 실행이 종료됨; 자료 생성 성공과 실패는 결과값으로 구분 |

**전이 후보**

| 현재 상태 | 다음 상태 | 조건 |
| --- | --- | --- |
| RECEIVING | ENDED | 정확 처리 종료; 성공·미생성·불명 결과를 구별 |

- 부분 수신/응답 유실을 생성 확정으로 간주하지 않음. R2 단계와 결과 분리.

판정: PARTIAL

### 자료 수신 결과 구분

식별자: `E.MATERIAL_RECEIVE_OUTCOME` · ENUM

수신 처리 종료와 자료 생성 효과를 구별.

식별/귀속: 정확 슬롯의 열거값

| 용어 | 식별자 | 의미 |
| --- | --- | --- |
| 자료 생성 확인 | E.MATERIAL_RECEIVE_OUTCOME.CREATED | 정확 요청 항목의 자료 생성이 확인됨 |
| 자료 미생성 확인 | E.MATERIAL_RECEIVE_OUTCOME.NOT_CREATED | 해당 요청으로 자료가 생성되지 않았음이 확인됨 |
| 생성 여부 불명 | E.MATERIAL_RECEIVE_OUTCOME.UNKNOWN | 근거 부족으로 자료 생성 여부 미확정 |

판정: PARTIAL

### 자료 수신 결과값

식별자: `VAL.MATERIAL_RECEIVE_RESULT` · COMPOSITE_VALUE

정확 자료 수신 발생에서 확인된 자료 생성 결과.

식별/귀속: 해당 수신 발생/항목/세대의 결과 슬롯

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 자료 수신 결과 구분 | F.MATERIAL_RECEIVE_RESULT.outcome | 자료 생성 효과 판정 | 자료 수신 결과 구분 (E.MATERIAL_RECEIVE_OUTCOME) | 1 |
| 생성 자료 참조 | F.MATERIAL_RECEIVE_RESULT.material | 확인된 생성 자료 | 제공 자료 (OBJ.MATERIAL) | 0..1 / CREATED에만 1 |
| 결과 근거 | F.MATERIAL_RECEIVE_RESULT.evidence | 정확 결과 확인 근거 | 근거 기록 (OBJ.EVIDENCE) | 0..n |
| 결과 사유 | F.MATERIAL_RECEIVE_RESULT.reason | 실패 또는 불명 등 사유 | 정확 요청·결정 사유 (V.REASON) | 0..1 |

상태: 정확 소속 슬롯의 정보값; 독립 가변 상태 없음

- 불명에서 새 자료 생성 재시도 자동 허용 금지

판정: PARTIAL

### 자료 수신 발생

식별자: `CTX.MATERIAL_RECEIVE` · OCCURRENCE

정확 편집 발생에 전달된 자료 항목의 수신·확인 처리를 식별하는 한 발생. 제공 행위·자료 실체와 별개.

식별/귀속: owner+request key+item slot+generation

**구성 정보**

| 용어 | 설계 식별자 | 의미 | 값 타입 | 수량·조건 |
| --- | --- | --- | --- | --- |
| 소유 계정 | F.MATERIAL_RECEIVE.owner | 정확 계정 범위 | 서비스 계정 (OBJ.ACCOUNT) | 1 |
| 요청 키 | F.MATERIAL_RECEIVE.request | 동일 수신 요청 상관 | 요청 키 (V.REQUEST_KEY) | 1 |
| 자료 항목 주소 | F.MATERIAL_RECEIVE.item | 해당 요청 안 항목 | 자료 항목 주소 (V.ITEM_SLOT) | 1 |
| 처리 세대 | F.MATERIAL_RECEIVE.generation | 정확 처리 세대 | 처리 세대 (V.GENERATION) | 1 |
| 귀속 편집 발생 | F.MATERIAL_RECEIVE.edit | 정확 자료 이용 편집 | 레슨 편집 발생 (OBJ.LESSON_EDIT) | 1 |
| 자료 종류 | F.MATERIAL_RECEIVE.kind | 수신 자료의 종류 | 자료 종류 (E.MATERIAL_KIND) | 1 |
| 자료 사용 범위 | F.MATERIAL_RECEIVE.rights_scope | 제공 시 진술/공개 범위 후보 | 자료 사용 범위값 (VAL.MATERIAL_USE_SCOPE) | 0..1 |
| 자료 수신 단계 | F.MATERIAL_RECEIVE.phase | 수신 수명 | 자료 수신 단계 (ST.MATERIAL_RECEIVE_PHASE) | 1 |
| 자료 수신 결과값 | F.MATERIAL_RECEIVE.result | 종료 시 결과 또는 불명 | 자료 수신 결과값 (VAL.MATERIAL_RECEIVE_RESULT) | 0..1 |

상태: 자료 수신 단계 (ST.MATERIAL_RECEIVE_PHASE)

- 자료 생성과 자료 사용 관계 생성은 별도 효과
- 사용 범위·수신 처리·저장 검증을 임의로 하나의 의미 동작으로 합치지 않음

판정: PARTIAL

## 하위 원자값

| 용어 | 식별자 | 의미 | 형식 | 규칙 |
| --- | --- | --- | --- | --- |
| 자료 식별값 | V.MATERIAL_ID | 정확 제공 자료의 동일성. 이름, 순서, 파일 해시와 구별. | opaque-id | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |
| 자료 사용 식별값 | V.MATERIAL_USE_ID | 정확 부모/버전 안의 자료 사용 관계를 식별; 표시 순번과 구별. | opaque-id | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |
| 권리 진술 식별값 | V.MATERIAL_RIGHT_ID | 정확 자료·주체·목적·범위의 고정 진술을 식별. | opaque-id | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |
| 공개 결정 식별값 | V.MATERIAL_DISCLOSURE_ID | 정확 자료 공개 결정의 고정 기록을 식별. | opaque-id | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |
| 수행 주체 참조값 | V.ACTOR_REF | 실제 행위자 유형과 관측 가능한 행위 문맥을 정확히 참조. 계정/세션을 자연인 ID로 간주하지 않음. | typed-reference | 주체 종류·문맥 및 근거 바인딩; 구체 타입 집합 후속 검증 |
| 부모 내용 참조값 | V.PARENT_CONTENT_REF | 정확 레슨 확정/편집 내용 또는 그 귀속 구성 요소의 부모 ID·버전/세대·항목 주소. | typed-reference | 정확 부모 유형/ID/버전/항목을 함께 확인; 구체 타입 계약 추가 검증 |
| 요청 키 | V.REQUEST_KEY | 동일 요청과 재시도를 상관시키는 정확 키. | opaque-id | 키 유일 범위·보존 기간은 정책/계약 검토 중; 다른 내용 같은 키는 충돌 |
| 처리 세대 | V.GENERATION | 동일 범위의 개별 실행을 구별하는 세대 번호 또는 불투명 식별값. | generation | 늦은 세대 결과를 현재 세대에 반영 금지 |
| 자료 항목 주소 | V.ITEM_SLOT | 정확 자료 수신 요청 내 개별 항목 주소. | typed-selector | 정확 소속 범위에서만 해석; 물리 저장 형식 확정 아님 |

## 관련 검증

공통 검증 및 남은 의존 항목은 [정형 원장](./term-closure-batch-02-04.json) 참조.
