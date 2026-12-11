# DB 테이블 가이드 · 설계 V03

DB 재설계 V03 검토안의 5개 테이블과 33개 필드를 정리했습니다. 필드의 타입, 제약, 기본값, 용도를 한곳에서 볼 수 있습니다. [V03 물리 테이블 원본](https://github.com/ik-e/chaja-you/blob/a4bbf5f36a7072dd6e7e6ddc109a9ef55abced5f/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-operations-review-v03.json#L7)

필드 검색이 필요한 경우 [HTML 가이드](./db-table-guide-v03.html)를 내려받아 브라우저에서 열어 주세요.

## 테이블 한눈에 보기

| 테이블 | 역할 | 필드 수 |
| --- | --- | ---: |
| [accounts](#accounts) | 내부 사용자 식별과 인증 보관 설정, 계정의 논리 종료를 관리합니다. | 6 |
| [lessons](#lessons) | 편집본, 등록 대상, 외부에서 확인한 반영본과 첨부 자료를 연결합니다. | 9 |
| [platforms](#platforms) | 플랫폼 목록과 지원 표시, 확인된 업무 규격의 참조를 관리합니다. | 7 |
| [operations](#operations) | 요청·시작·종료 기록의 형식과 시작 이벤트의 동작 순서를 버전별로 정합니다. | 5 |
| [operation_records](#operation_records) | 어느 계정이 어떤 정의로 작업했는지와 선행 기록, 실제 기록값을 보존합니다. | 6 |

## 테이블 간 연결

- lessons.account_id → accounts.id. 한 계정이 가진 레슨을 찾습니다.
- operation_records.account_id → accounts.id. 한 계정의 업무 기록을 찾습니다.
- operation_records.ops_id → operations.id. 기록에 적용된 정확한 버전의 정의를 찾습니다.
- record_refs는 이전 업무 기록의 ID를, lessons.applied는 연결된 플랫폼·외부 대상·근거를 담습니다. 이 두 연결은 외래 키 열과 구분합니다.

## accounts

**계정** · 내부 사용자 식별과 인증 보관 설정, 계정의 논리 종료를 관리합니다.

| 필드 | 타입 | 제약과 기본값 | 용도 |
| --- | --- | --- | --- |
| `id` | `bigint` | 기본 키(PK). DB에서 자동 생성합니다. 범위는 1~9,007,199,254,740,991입니다. | 서비스 내부 사용자 번호입니다. 레슨과 업무 기록의 소유자를 확인합니다. |
| `google_sub` | `text` | 필수·중복 불가·빈 문자열 불가. | Google 로그인에서 검증한 사용자의 고유 식별값입니다. |
| `settings` | `jsonb` | 필수. 기본값은 {"auth_storage":"SERVER","auth_discard_at":null,"auth_storage_ref":null}입니다. 정해진 키와 조합을 사용합니다. | 외부 인증 보관 위치, 폐기 예정 시각, 비밀값이 아닌 보관 참조를 담습니다. |
| `created_at` | `timestamptz` | 필수. 기본값 clock_timestamp()입니다. | 계정을 처음 만든 시각입니다. |
| `updated_at` | `timestamptz` | 필수. created_at 이상입니다. | 실제 계정 데이터가 바뀐 시각입니다. 조회만 하면 갱신하지 않습니다. |
| `retired_at` | `timestamptz` | NULL 또는 created_at 이상입니다. | 계정을 논리적으로 종료한 시각입니다. 실제 데이터 폐기 시각은 별도로 판단합니다. |

### settings 안에 들어가는 키

- auth_storage — LOCAL 또는 SERVER입니다.
- auth_discard_at — 폐기 예정 시각입니다. 시각이 있으면 시간대를 포함한 date-time 형식입니다.
- auth_storage_ref — 비밀을 포함하지 않는 서버 보관 참조입니다. 값이 있으면 1~256자입니다.
- LOCAL에서는 예정 시각과 참조가 모두 null입니다. SERVER에서 예정 시각이 null이면 참조도 null입니다.

## lessons

**레슨** · 편집본, 등록 대상, 외부에서 확인한 반영본과 첨부 자료를 연결합니다.

| 필드 | 타입 | 제약과 기본값 | 용도 |
| --- | --- | --- | --- |
| `id` | `uuid` | 기본 키(PK). | 처음 유효하게 저장할 때 생성한 레슨 식별자를 유지합니다. |
| `account_id` | `bigint` | 필수. accounts.id를 참조하는 외래 키(FK)입니다. | 이 레슨의 소유 계정입니다. |
| `draft` | `jsonb` | NULL 또는 JSON 객체입니다. | 작성 중인 편집본입니다. 임시 저장, 불러오기, 명시적인 삭제에 쓰입니다. |
| `latest` | `jsonb` | NULL 또는 JSON 객체입니다. | 사용자가 확정한 등록 대상입니다. 외부 등록을 준비할 때 기준으로 삼습니다. |
| `applied` | `jsonb` | NULL 또는 요소가 1개 이상인 JSON 배열입니다. | 연결된 외부 등록물, 확인한 필드 값, 관측 근거를 보존합니다. |
| `materials` | `jsonb` | 필수. 기본값은 []입니다. 저장소가 관리하는 중복 없는 불변 HTTPS URL 배열입니다. | 레슨에 귀속된 자료의 URL입니다. 파일 실물과 메타데이터는 격리 저장소에 둡니다. |
| `created_at` | `timestamptz` | 필수. 기본값 clock_timestamp()입니다. | 레슨을 처음 유효하게 저장한 시각입니다. |
| `updated_at` | `timestamptz` | 필수. created_at 이상입니다. | 저장본, 관계, 자료가 실제로 바뀐 시각입니다. |
| `retired_at` | `timestamptz` | NULL 또는 created_at 이상입니다. | 레슨을 논리적으로 종료한 시각입니다. 종료된 레슨은 일반 조회와 수정 대상에서 제외됩니다. |

### draft, latest, applied의 차이

- draft — 작성 중인 편집본입니다.
- latest — 사용자가 확정한 등록 대상입니다.
- applied — 외부 등록물에 대해 실제로 확인한 관계와 값을 기록합니다.
- draft와 latest의 구체적인 공통 입력 필드와 필수값은 V03에서 보류되어 있습니다.

### applied와 materials 안의 구조

- applied의 관계 항목에는 platform_id, 대상(target.type 및 target.id), 연결 근거(record_id), 관측 내용(content)이 들어갑니다.
- content가 있는 경우 각 항목에 필드명(field), 값(value), 관측 시각(observed_at), 근거 기록(record_id)을 둡니다.
- materials는 저장소가 관리하는 중복 없는 불변 HTTPS URL 목록입니다. 자료 내용은 별도 저장소에 둡니다.

## platforms

**플랫폼** · 플랫폼 목록과 지원 표시, 확인된 업무 규격의 참조를 관리합니다.

| 필드 | 타입 | 제약과 기본값 | 용도 |
| --- | --- | --- | --- |
| `id` | `text` | 기본 키(PK). 빈 문자열 불가. | 서비스 내부에서 플랫폼을 가리키는 식별값입니다. |
| `name` | `text` | 필수. 빈 문자열 불가. | 사용자에게 표시할 플랫폼 이름입니다. |
| `is_supported` | `boolean` | 필수. 참 또는 거짓을 기록합니다. | 지원 목록에 표시할지를 정합니다. 개별 업무의 허용 여부는 해당 규칙에서 확인합니다. |
| `homepage_url` | `text` | 필수. http:// 또는 https://로 시작합니다. | 플랫폼 홈페이지 주소입니다. 업무별 화면 주소와 구분합니다. |
| `reference` | `jsonb` | NULL 또는 키가 1개 이상인 JSON 객체입니다. SQL NULL은 규격 미정입니다. | 검증된 플랫폼 업무·입력·관측 규격입니다. 실제 규격 내용은 조사 후 정합니다. |
| `created_at` | `timestamptz` | 필수. | 카탈로그 항목이 생성된 시각입니다. |
| `updated_at` | `timestamptz` | 필수. created_at 이상입니다. | 카탈로그 항목이 실제로 변경된 시각입니다. |

### reference가 NULL인 경우

- SQL NULL은 검증된 플랫폼 규격이 아직 정의되지 않았음을 뜻합니다.
- 검증된 규격을 보존할 자리이며, V03에서는 플랫폼별 실제 입력 형식과 조건을 보류합니다.

## operations

**업무 기록 정의** · 요청·시작·종료 기록의 형식과 시작 이벤트의 동작 순서를 버전별로 정합니다.

| 필드 | 타입 | 제약과 기본값 | 용도 |
| --- | --- | --- | --- |
| `id` | `text` | 기본 키(PK). 버전이 포함된 정의 ID이며 발행 후 불변입니다. 예를 들어 SAVE_LESSON@1.START입니다. | 기록을 해석할 때 어느 버전의 정의를 사용하는지 정합니다. |
| `type` | `text` | 필수. REQUEST, START, END 중 하나이며 id의 마지막 구분과 일치합니다. | 요청 기록, 실제 처리 시작, 처리 종료 중 어느 정의인지 알려줍니다. |
| `actions` | `jsonb` | START에만 동작 그래프를 둡니다. REQUEST와 END는 SQL NULL입니다. | 어떤 작업을 수행하고 결과에 따라 어디로 분기하는지 설명합니다. |
| `data_schema` | `jsonb` | 필수. JSON Schema 2020-12로 데이터 구조와 내부 참조, 오류 규칙을 정의합니다. | 해당 정의로 기록할 수 있는 데이터의 구조를 정합니다. |
| `ref_rules` | `jsonb` | 필수. 참조 개수와 참조별 역할의 제약을 정의합니다. | 어떤 이전 기록을 몇 개, 어떤 의미로 가리켜야 하는지 정합니다. |

### REQUEST, START, END의 의미

- REQUEST — 구조상 유효한 요청을 받았다는 기록의 정의입니다.
- START — 시스템이 실제 처리를 시작했다는 기록의 정의입니다. 동작 그래프가 연결됩니다.
- END — 특정 START에서 시작한 작업이 끝났다는 기록의 정의입니다. 성공 여부는 결과 데이터에서 구분합니다.

## operation_records

**실제 업무 기록** · 어느 계정이 어떤 정의로 작업했는지와 선행 기록, 실제 기록값을 보존합니다.

| 필드 | 타입 | 제약과 기본값 | 용도 |
| --- | --- | --- | --- |
| `id` | `bigint` | 기본 키(PK). DB에서 자동 생성합니다. 범위는 1~9,007,199,254,740,991입니다. | 실제로 남은 한 건의 업무 기록을 가리킵니다. |
| `account_id` | `bigint` | 필수. accounts.id를 참조하는 외래 키(FK)입니다. | 이 기록에 귀속되는 계정입니다. |
| `ops_id` | `text` | 필수. operations.id를 참조하는 외래 키(FK)입니다. 참조된 정의 삭제를 제한합니다. | 이 기록의 형식과 의미를 정하는 정확한 버전의 이벤트 정의입니다. |
| `record_refs` | `bigint[]` | 필수. 기본값은 []입니다. 값이 있으면 하한이 1인 일차원 배열입니다. 같은 소유자의 선행 기록을 지정하며 중복을 허용하지 않습니다. END는 하나를 참조합니다. | 이전에 남은 요청·시작 등 인과관계가 있는 기록의 ID를 담습니다. |
| `data` | `jsonb` | 필수. 해당 ops_id의 스키마와 일치하는 JSON 객체입니다. 새 사실이 없으면 {}입니다. | 해당 단계에서 실제로 확인하거나 기록한 데이터입니다. |
| `created_at` | `timestamptz` | 필수. 기본값 clock_timestamp()입니다. | 이 기록을 DB에 남긴 시각입니다. |

### record_refs와 data를 확인하는 방법

- 계정과 이벤트 정의는 외래 키로 연결됩니다.
- record_refs는 정수 배열입니다. 배열 요소마다 적용되는 외래 키는 없으며, 선행 기록인지와 계정·역할 일치는 저장 코드에서 확인합니다.
- END는 정확한 START 하나를 가리키며, START 하나에 대응하는 END는 최대 하나입니다.
- data의 구조는 operations.data_schema에서 확인합니다.
