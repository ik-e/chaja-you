# 검증 보고서

## 후보 스키마

- 후보: `mule.reference.candidate.json`
- 원본 seed: `sources/mule-reference-v2.json`
- 기준 계약: `sources/openapi-v17.5.json`의 `DB_PlatformReference`, `DB_Reference_*`, `DB_Lesson_Content` 계열
- 후보 version: 3 (V2의 현재 화면 재대조 결과로 새 후보 revision 발행)
- JSON Schema 결과: 아래 마지막 실행 결과로 갱신

## V2 → v3 변경 diff

- `reference.version`: 2 → 3.
- `session_policy.evidence`: 2026-12-27 현재 레슨 목록/작성폼/내글 요약/공개 상세 화면 관측 근거를 추가. 세션 만료/자동화 허용은 확인하지 않아 auth_check를 null로 둔다.
- 현재 작성폼에서 별표가 확인된 분류·제목의 required 근거 및 현재 화면의 분류/지역 선택지를 반영했다.
- 현재 DOM/UI에서 재검증하지 못한 title maxlength/금지문자, phone prefix, 이미지 MIME/용량, 주소검색 하위 위젯 동작을 후보 지원 제약으로 남기지 않았다.
- 저장 버튼은 보였지만 결과는 미검증이라 후보의 CREATE action을 효과 없이 남겼다. 실제 생성 성공/전이는 보고하지 않는다.
- 역사적 premium 전이 및 UPDATE/DELETE action은 후보에서 제거했다. 임시저장/자동저장/IMPORT action은 추가하지 않았다.
- READ selector 중 기존 V2 DOM locator의 현재 페이지 단위 재현은 별도 자동수집 없이 검증하지 않았다. CSV/근거문서에서 UI 관측과 역사 locator 근거를 구분한다.

## 요구 경로 전수 판정

| 경로 | 상태 | 결과 판정 근거 |
|---|---|---|
| READ | partial | 목록·공개 상세 UI 읽기 관측. 목록 row의 전체 수집, 검색 submit 결과, 비회원 접근은 미검증. |
| CREATE | partial | 작성폼 및 저장 control 관측. 버튼 실행/서버 저장/공개/포인트 효과 미검증. |
| UPDATE | unverified | 현재 로그인 계정 내 글 요약 0건. 타인 글 수정하지 않음. |
| DELETE | unverified | 삭제 control/확인창을 현재 화면에서 열지 않음. R03의 포인트 안내는 역사 자료일 뿐 현재 실측 아님. 실제 차감액 추정 금지. |
| IMPORT | unverified | UI·행동·API 미관측. schema action union에도 IMPORT 타입 없음. |

후보 JSON에는 field INPUT/READ/CLICK 액션이 스키마에 맞는 형태로 기록되지만, 스키마 적합성은 실제 UI 경로의 성공, 플랫폼 권한, 외부 효과 부재를 증명하지 않는다.

## CSV 필드/액션 매핑 전수 확인

`mule-field-mapping.csv`는 작성폼의 12개 값/동의 항목과 4개 editor 도구 그룹(사진, 동영상, 링크, 표/서식)을 각각 포함한다. 실제 값으로 전송하는 후보 필드와 현재 화면에서 찾지 못한 동작 효과를 구분했다.

- 직접 대응: 제목 → `lesson.title`; 본문 → `lesson.description` (서식과 미디어는 손실 가능).
- 조건부 직접: 지역/주소 → `lesson.packages[*].schedule[*].location.region/address`; 장소 mode/venue/address visibility는 미확인.
- 구조적 부분 대응: 전화/팩스 → `profile.contacts[*]`, public 상태 미확인.
- 단위 부족으로 전송 보류: 수강료 → `lesson.packages[*].pricing.amount`만으로는 부족하며 `price_time_unit` 확정 필요.
- DB_Lesson_Content 밖의 진짜 추가 입력: 분류, 홈페이지, SoundCloud, 약관 동의. 공통 본문/키워드로 변장하지 않는다.
- 조건부 자료: 메인사진/본문 사진/동영상/링크는 `DB_Lesson_Materials`에서 전송 목적과 실제 URL/target을 확인한 뒤에만 후보 매핑. 이번 조사에서는 어떤 파일도 업로드하지 않았다.
- 본문에는 dedicated 입력 없이 소개/강사/상품/가격/시간/인원/커리큘럼/방법·장소·일정/공지·FAQ를 조립할 수 있다. 해당 공통 값이 있는 범위만 포함하고, 역변환 파싱으로 원래 구조를 복원할 수 있다고 보장하지 않는다.

## 모호·미관측 목록

- 비회원 목록/상세 접근, 로그인 외 가입·인증·작성 제한, 개별 사용자의 소유권 확인 방법.
- 조회/검색/페이지 이동 후 결과 URL과 stable detail ID 규칙. 현재 상세의 `idx`는 관측했지만 목록 번호와 동일한지 검증하지 않음.
- 가격 단위 및 개인/그룹 범위, 현재 숫자 HTML 제한, 가격 노출 여부.
- 주소검색 필드 구조·필수 조건·지도 결과·공개 범위.
- 전화 암호화와 검색엔진 비노출 효과, 연락처 열람 전후의 인증/공개 조건.
- 메인 사진 및 본문 미디어의 MIME, 크기, 개수, 외부 URL/파일 저장 목적/소유권, 실제 화면 노출.
- 저장 후 premium 화면 여부, CREATE 완료 signal, validation errors, retry/idempotency.
- 임시저장·자동저장 제공 여부(미관측이지 부재 확정 아님).
- 현재 UPDATE/DELETE 화면, delete dialog의 `100 + 추천당 50` 안내가 지속되는지, 실제 차감액/삭제 결과.
- IMPORT 지원 자체와 결과 판정 신호.

## 채택 가능 여부

이 후보는 조사/설계용 seed로만 검토 가능하다. 실제 CRUD 또는 운영 자동화 지원으로 채택할 근거는 부족하다. 저장/삭제/포인트 관련 경로와 미디어 wire는 실제 쓰기 시험 승인 및 별도 검증 전까지 지원으로 간주하지 않는다. 현재 사이트는 동의 없는 자동수집을 불허한다고 표시하므로, 다음 단계도 운영사/권한자의 허용 및 정책 경계 확인이 선행되어야 한다.

## 다음 쓰기 시험 계획 및 승인 항목

현재 사용자의 별도 승인 전에는 실제 게시물 작성·수정·삭제, 임시저장, 업로드, 포인트 차감/구매를 하지 않는다. 별도 승인 이후에도 격리된 테스트용 본인 게시물과 회수/정리 절차가 준비된 경우에만 다음을 계획한다.

1. 가격 단위·제약, 주소검색 종속 UI, 연락처 공개 설정을 입력하지 않고 읽기 또는 격리폼으로 확인.
2. 테스트 글 CREATE 1회 후 success toast/detail/list/identifier/포인트 잔액을 각각 확인.
3. 동일 테스트 글 UPDATE에서 기존 값과 변경 값을 대조하고 다시 읽기.
4. DELETE 확인 전 안내 문구를 기록하고, 삭제/포인트 차감은 별도 명시 승인 후에만 실행. 사전·사후 잔액과 삭제 완료 화면을 함께 기록하며 안내액과 실제 차감액을 구분.
5. IMPORT가 공식적으로 제공되는 경우 데이터 범위, 목적지, 완료/중복/오류 판정과 원본 보존을 먼저 검증.

위 쓰기 실험은 현재 조사 범위 밖이며 이 보고서는 실행 승인이 아니다.

## 실행 결과

실행 명령: python validate-reference.py <path> (작업 폴더 기준)

- V2 seed: PASS, schema_errors=0, reference_version=2, pages=6.
- 후보: PASS, schema_errors=0, reference_version=3, pages=6.

후보가 JSON Schema를 통과했다. 이는 폼 저장/게시, 수정·삭제, 임시저장, IMPORT, 포인트 차감 또는 selector 실행 성공을 검증하지 않는다.
