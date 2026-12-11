# DB 재설계 V03 · 물리 DDL V02 독립 검증

2026-12-11 · R05

**판정은 보완 필요입니다.** V02 DDL은 PostgreSQL 14.25에서 초기 스키마로 생성됐고, 두 세션이 같은 START의 END를 동시에 쓰려 했을 때 하나만 성공했습니다. V03에는 같은 수락 항목의 중복 호출이 새 END를 요구하는 경로와, 시작에 필요한 값이 확보되기 전에 거절되면 유효한 START를 쓸 수 없는 경로가 있습니다. 최초 응답이 유실된 뒤 원래 저장 요청을 조회하는 계약도 보완이 필요합니다.

V02 실행 결과, V03 문서의 판단, 검증자가 별도 테이블에 만든 실험을 구분했습니다. 플랫폼별 실제 폼·허용값·완료 조건과 외부 플랫폼 실행은 검증 범위에서 제외했습니다. [DB 설계 V03](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json) · [물리 DDL V02](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql)

## 검증 범위와 환경

- 요청 분류 43개, 이벤트 정의 75개(REQUEST 29, START 23, END 23), 노드 108개, 분기 376개를 정적으로 검사했습니다. JSON Schema 메타스키마, 로컬 스키마 참조 304회, 이벤트 참조 179회, 의미 가드 연결 46회, 그래프 도달성을 확인했습니다. 실제 작업 코드 대신 스키마와 그래프의 표현을 검증한 범위입니다.
- PostgreSQL 14.25 새 인스턴스에서 V02 제약·권한 시나리오 21개, V03 스키마·계약 재현 10개, 별도 인덱스와 잠금 실험 3개를 기록했습니다. 결과의 예상 일치에는 정상 기능과 결함 재현이 모두 포함됩니다. [재현 안내와 결과](reproduce/README.md) · [시험별 결과표](reproduce/RESULTS.md)
- 자체 기준은 시작과 종료의 양립 가능성, 식별값의 보존 가능성, 재호출과 응답 유실에서의 인과 추적입니다. 검증 중 버전별 제약과 오류 목록의 일관성을 별도 기준으로 추가했습니다.
- 실행 입력 폴더에는 고정 원본 두 파일만 복사했고 DB도 별도 루프백 인스턴스를 사용했습니다. 다른 검증자 결론과 이전 플랫폼 조사 결론을 검증 근거로 사용하지 않았습니다. 대화 자체와 파일 접근은 기술적으로 격리되지 않아 환경 독립성은 제한으로 분류했습니다.

## 공통 기준별 판정

| 기준 | 판정 | 실제 관측과 남은 범위 |
| --- | --- | --- |
| 서비스 동작과 작업 정의의 충분성 | 부분 충족 | 43개 요청이 분류돼 있고 정확 조회의 기본 방향이 있다. 최초 응답 유실 시 원래 저장 시도를 찾는 계약이 남았다. F03 |
| 물리 테이블과 필드의 필요성 | 부분 충족 | 5개 테이블과 33개 열의 역할과 물리 존재를 확인했다. 새 테이블 없이 해결할 수 있는 제약부터 제안하며, 삭제 정책과 운영 인덱스 비용은 미확인이다. SQL01, F07 |
| 데이터 형식·제약의 정확성 | 미충족 | 스키마 메타 형식과 V02의 기본 SQL 제약은 작동했다. 업무 식별값과 저장값의 길이가 다르고 현재 반영본의 논리 키 유일성이 보장되지 않는다. S04–S05, S08–S09, F04·F06 |
| 동작 순서·분기·입출력·상태 변화 | 미충족 | 108개 노드와 376개 분기는 형식상 연결됐다. 중복 호출과 준비 실패의 일부 상태에서 기록 계약이 충돌한다. S01–S03, F01·F02 |
| 작업 간 참조와 의미적 정합성 | 미충족 | 179개 이벤트 참조와 END의 정확한 START 연결은 정적 검사로 확인했다. 반영 대상 타입 및 공통 오류 카탈로그는 보완이 필요하다. F04·F05 |
| 오류 대응·동시성·복구 가능성 | 미충족 | 두 세션의 END 중복 차단을 재현했다. 중복 요청 분기와 응답 유실 시 조회 기준이 불충분하며 실제 수행권의 장애 복구는 미검증이다. SQL19–SQL21, PGX01–PGX03, F01·F03·F07 |
| 정보 중복 및 불필요한 보존 | 부분 충족 | 편집본·등록 대상·반영값과 승인 스냅샷의 목적을 구분할 수 있다. 동일 필드의 현재 값 중복과 보존·삭제 정책은 남아 있다. F06, H04 |
| 실제 구현 및 검증 가능성 | 부분 충족 | V02 원본은 PostgreSQL 14.25에서 실행됐다. V03 writer·권한·시드·마이그레이션 및 장애 시험은 대상에 포함되지 않았다. SQL01–SQL21, PGX01–PGX03 |

## 발견 사항과 개선 제안

### F01 · 높음 · 동일 수락 항목의 중복 호출이 새 END를 요구함

V03 내부 충돌. X22의 DUPLICATE는 RECORD_END다. G15는 동일 수락 END와 item_index에 START를 한 건만 허용하고, 종료 기록은 정확한 START를 참조하며 START당 하나다. 이미 정상 END가 있으면 중복 호출용 START와 END 모두 새로 만들 수 없다. 원래 실행 중에 중복 응답을 대신 END로 쓰면 원래 결과를 선점한다. [EXECUTE_EXTERNAL X22](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L75) · [END의 START 참조](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L76) · [G15](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L91) · [END 유일성](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql#L74)

- **재현 근거.** S03에서 분기와 참조 구조를 대조했다. SQL03·SQL20은 두 번째 END를 23505로 거절했다. PGX01에서는 제안된 수락 항목 인덱스가 버전이 다른 두 번째 START도 23505로 거절했다.
- **개선 제안.** 같은 수락 항목의 재호출은 START 생성 전에 기존 처리 상태 또는 기존 END를 반환한다. 다른 수락 항목과 동일 외부 범위가 충돌하는 경우는 별도 분기로 둔다.

### F02 · 높음 · 필수 값이 확보되기 전에 종료하면 유효한 START를 만들 수 없음

V03 내부 충돌. SAVE_MATERIAL M02에서 자료 URL 예약 없이 입력 오류로 끝나는 경우 END에는 URL이 없어도 되지만 START에는 reserved_url이 필수다. READ_EXTERNAL X02도 실제 고정할 규칙이 없는 RULE_UNKNOWN 경로에서 RECORD_END를 선택하면서 START에 rule을 필수로 둔다. [SAVE_MATERIAL M02 및 START](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L51) · [SAVE_MATERIAL END](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L52) · [READ_EXTERNAL X02 및 START](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L69)

- **재현 근거.** S01에서 URL 없는 실패 END는 유효했고 START의 URL 누락과 null은 모두 거절됐다. S02에서 rule이 없거나 null인 START는 거절됐고 합성 규칙을 넣으면 통과했다.
- **개선 제안.** 실행 준비 전 거절은 START 없이 진단으로 반환하거나, 검증 단계와 효과 수행 단계의 입력 형식을 구분한다. 거절 분기별로 실제 발생 가능한 시작·종료 입력 쌍을 시험한다.

### F03 · 높음 · 최초 응답 유실 후 원래 저장 결과를 조회할 단서가 부족함

V03 복구 계약 공백. Q14의 영속 요청은 레슨 ID와 선택적 자료 참조만 보존한다. 최초 응답에서 기록 ID를 받기 전에 연결이 끊긴 뒤 같은 레슨의 저장이 두 번 이상 있었다면, 현재 값이나 본문이 같은 요청으로 원래 END를 특정할 수 없다. Q36은 정확한 조회로 분류되지만 이 두 입력 문서에서는 호출자가 식별자를 잃은 경우의 조회 계약을 찾지 못했다. [Q14 데이터](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L23) · [SAVE_LESSON 커밋 불명](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L45) · [Q36 조회 분류](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L85) · [SS05](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L87)

- **재현 근거.** S06에서 서로 다른 저장에 대응할 수 있는 두 Q14 기록이 동일한 유효 데이터임을 확인했다. 실제 애플리케이션에서 응답을 유실시키는 시험과는 구분한다.
- **개선 제안.** 저장 요청에 한해 클라이언트가 알고 있는 시도 식별자나 변경 전에 확보한 수신 참조를 사용한다. 계정과 활성화 세대로 검증하고, 두 저장 사이에 응답이 유실되는 경우를 시험한다. 레슨 본문을 추가 저장할 필요는 없다.

### F04 · 중간 · 업무 입력과 저장 대상의 식별값 길이 제한이 다름

V03 타입 불일치 및 V02 대비 차이. ExternalTarget의 external_id와 object_kind에는 상한이 없고 lessons.applied.target의 id와 type은 각각 256자 이하다. 공통 PlatformId는 128자까지 허용하지만 V02 플랫폼 테이블의 id는 비공백만 검사한다. [업무 ExternalTarget](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L69) · [테이블 및 APPLIED 계약](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L7) · [platforms.id](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql#L49)

- **재현 근거.** S04에서 257자 external_id는 조회 입력을 통과했으나 같은 값을 옮긴 APPLIED는 거절됐고 256자는 통과했다. S05에서 129자 플랫폼 ID는 V02에서 저장되지만 업무 스키마에서 거절됐다.
- **개선 제안.** 공통 식별 형식과 writer의 제약을 한 곳에서 정의하고 128/129 및 256/257 경계를 검사한다. 실제 플랫폼별 식별값의 길이는 조사에서 정하되 저장 시 자르거나 임의 치환하지 않는다.

### F05 · 중간 · 공통 오류 카탈로그에서 계정 관련 5개 코드가 빠짐

V03 오류 목록 불일치. 9개 분기가 공통 목록에 없는 CONSENT_REQUIRED, TERMS_VERSION_MISMATCH, SETTING_CONFLICT, REAUTH_REQUIRED, RESTORE_CONFLICT를 사용한다. 가입의 두 코드에는 로컬 진단 정의가 있고, 영속 분기의 코드들은 각 END 스키마로 표현할 수 있다. 공통 오류 조회의 해석 범위가 명시돼야 한다. [공통 error_catalog](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L88) · [가입](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L10) · [설정 변경](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L13) · [삭제](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L16) · [복원](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L19)

- **재현 근거.** 정적 검사와 S07에서 9개 분기와 5개 코드를 대조했다. 개별 END의 허용 outcome·오류는 별도로 검사했다.
- **개선 제안.** 카탈로그를 통합하거나 작업별 카탈로그의 우선순위와 적용 범위를 명시한다. 각 분기 오류의 설명, 응답 의미와 허용 outcome의 일치 여부를 자동 검사한다.

### F06 · 중간 · 현재 반영본에서 같은 필드의 상충값 두 개를 허용함

V03 필드 유일성 보완. APPLIED content의 uniqueItems는 전체 객체가 같은지를 비교한다. 같은 연결에서 필드·시각은 같고 값과 근거 ID가 다른 두 항목이 스키마상 유효하다. V12에 충돌 분기가 있으므로 현재 반영값의 필드별 유일성과 동시각 비교 규칙을 구체화할 수 있다. [lessons_applied.content](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L7) · [REFLECT_EXTERNAL V12](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L79)

- **재현 근거.** S08에서 필드·시각이 같고 값과 근거가 다른 두 항목이 모두 통과했다. 운영 writer가 이 반례를 커밋하는지는 시험하지 않았다.
- **개선 제안.** 현재 반영값은 연결 안에서 정규화된 필드 키당 한 개로 검증한다. 관측 시각이 같고 값이 충돌하면 기존 값을 유지하고 충돌 근거를 별도 기록한다.

### F07 · 높음 · 수락 항목 유일성과 실제 수행권 보호를 각각 검증해야 함

V02 기준선과 V03 구현 인수 조건. V02는 END 중복을 막지만 수락 항목의 중복 START는 허용했다. 수락 항목을 유일하게 하는 인덱스를 별도 실험에 적용해도 다른 수락이 같은 범위를 가질 수 있었다. 트랜잭션 잠금은 커밋 때 해제된다. 원본 V03은 별도 수행권을 요구하며 구현과 권한 설정은 대상에 없다. [물리·트랜잭션 요구](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L7) · [V02 END 인덱스](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql#L74) · [V02 불변 트리거](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql#L93)

- **재현 근거.** SQL19·20 및 PGX01~03을 두 세션에서 실행했다. SQL14~18에서 V02가 JSON 정밀 형식, 소유자 변경, 인과 참조 일부를 강제하지 않는 것도 관측했다. SQL21은 제한된 역할을 직접 부여한 별도 환경에서 권한을 조회했다.
- **개선 제안.** V03 대응 DDL과 writer 검증표를 함께 준비한다. 같은 수락 항목, 교차 계정의 동일 범위, 전달 직전·직후 장애, 수행권 상실 및 복구를 가짜 실행기로 시험하고 운영 역할과 마이그레이션 역할을 분리한다.

### F08 · 낮음 · V02의 계정 설정 기본값은 V03과 일치함

버전 비교 문구 정정. V03 공유 설명에는 기존 SQL이 이전 기본값을 사용한다고 되어 있다. 고정 V02의 기본값은 이미 SERVER와 두 null 필드로 V03과 같다. [계정 설정 설명](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L87) · [설정 기본값](https://github.com/ik-e/chaja-you/blob/98c3bb826e03b1f5cadf974bdab3211657a90350/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-physical-review-v02.sql#L30)

- **재현 근거.** S10에서 원본 SQL의 설정 기본값을 파싱해 일치를 확인했다.
- **개선 제안.** 기본값은 일치로 기록한다. 달력 유효성 검사와 writer 적용 여부는 별도로 검증한다.

## 테이블별 필요성과 보존

| 테이블 | 검증 판단 |
| --- | --- |
| accounts · 6열 | 로그인 주체와 내부 소유자 식별, 설정, 생성·변경·논리 종료 시각의 용도가 구분된다. 보존 참조와 인증 실물의 실제 수명·복원·폐기 정책은 별도 계약이 필요하다. |
| lessons · 9열 | 소유자와 편집본·등록 대상·반영본, 자료 관계, 생명주기 시각의 사용 목적이 다르다. 반영본의 현재 값은 필드당 하나를 유지하고 과거 관측은 근거 기록으로 추적하는 방향이 적절하다. |
| platforms · 7열 | 내부 식별·표시 정보와 홈페이지, 지원 여부, 업무 규격의 역할은 다르다. 개별 플랫폼 규격의 내용은 범위 밖이며 공통 식별 형식은 F04에 해당한다. |
| operations · 5열 | 버전이 고정된 정의는 기록을 해석하는 데 필요하다. START만 그래프를 갖고 사건별 스키마와 참조 역할을 갖는 기본 구조는 일관적이다. 정의 출판과 레지스트리 복원은 미검증이다. |
| operation_records · 6열 | 계정, 정확한 정의, 선행 기록, 실제 데이터, DB 기록 시각을 통해 인과를 추적할 수 있다. 기록 시각과 행 ID는 접수 순서나 실제 효과의 대용으로 쓸 수 없다. |

승인 당시 고정된 정보와 현재 반영된 정보는 수명이 달라 각각 보존할 근거가 있습니다. 승인값·근거를 다른 정본에서 참조할 수 있는 곳은 원문 복사를 줄일 수 있습니다. 현재 문서만으로 보존 기간과 백업·물리 파기 범위의 적정성을 판단하기는 어렵습니다.

## 정적 범위에 포함한 23개 작업

- 계정 — CREATE_ACCOUNT, UPDATE_SETTINGS, DELETE_ACCOUNT, RESTORE_ACCOUNT
- 레슨·자료 — SAVE_LESSON, DELETE_LESSON, SET_EXTERNAL_BINDING, SAVE_MATERIAL, REMOVE_MATERIAL, DISPOSE_MATERIAL, CONVERT_LESSON
- 인증·권한 — VERIFY_AUTH, ACCEPT_AUTH_DECISION, PRESERVE_AUTH, RESTORE_AUTH, TERMINATE_AUTHORITY, DISPOSE_AUTH
- 업무 준비·결과 — READ_EXTERNAL, PREPARE, ACCEPT_EXTERNAL, EXECUTE_EXTERNAL, VERIFY_EXTERNAL, REFLECT_EXTERNAL

## 미확인 사항

- 플랫폼별 필드·허용값·실제 완료 조건·가용 경로는 검증 범위에서 제외했다.
- V03 최신 대응 DDL, 실제 writer·권한·시드·마이그레이션, 자료 저장소 및 동시 실행기 차단 구현은 확인하지 않았다.
- 실제 응답 유실, 실행기 장애 이후 격리, 계정 삭제·복원과 기존 효과의 경합, 저장소와 DB 사이의 실패는 후속 환경에서 시험해야 한다.
- H04 보존 기간과 물리 파기, 장기 데이터에서 조회 비용, 백업 복원은 확인할 구현·정책·부하 근거가 필요하다.

**다음 검증 순서.** F01~F03의 분기·참조·복구 계약을 먼저 맞추고, V03 대응 DDL과 writer의 검증 근거를 연결하는 것을 제안합니다.

