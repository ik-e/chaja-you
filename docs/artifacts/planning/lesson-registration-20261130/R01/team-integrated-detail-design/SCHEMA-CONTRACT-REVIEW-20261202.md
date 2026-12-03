# SC — 활성 v0.3 스키마·전체 API 구조 검토 (R01)

2026-12-02 / 검토 시작 c86d4e0824b57cf3d79991b8c33ad1a446a4cfd2. LC-01~05, 공통 정책 유지.

## 발견 및 보완
| ID | 결함 | 보완 |
|---|---|---|
| SC-01 | A28/A31/A33/A34가 공통 ImpactView 사용: 다른 삭제/해제 영향 종류도 응답으로 허용 | 경로별 정확 operation discriminator. A26은 기존 LessonDeletionView 유지. 필드/경로 변경 없음. |
| SC-02 | GoalSummary의 완료 플래그와 terminal_count/verdict_counts의 0/nonzero 조건 미흡 | 기존 U12 조건 중 JSON Schema로 표현 가능한 부분 강제. 전체 모집단, 합계 산술/고유성은 AC07 gateway의 실제 검증 대상. |
| SC-03 | Store_receipt.selection_change_no의 범위가 wire와 다르고 REJECTED reason_code 누락 허용 | wire와 동일 nonnegative safe integer 및 REJECTED reason_code 필수. 기존 per-kind/row consistency는 gateway. dictionary 조건 동기화. |

## 실행한 검사
- 시작 기준 305 정의, 5,329 object schema node, 836 local refs, 40 routes; 깨진 ref/path 0. 기존 15 JSON 샘플 통과, 2개 SQL NULL 분리. 샘플은 필드별이며 완성된 실제 row를 증명하지 않는다.
- 보완 후보 전체 309 정의, 5377 object schema node, 840 local refs, 40 routes에서 사용 키워드 형태, refs, bounds, URI placeholder/required, route reference 오류 0.
- 보완 후보 집중 instance 39/39 통과 (4×5 영향 종류, A26 6, 집계 8, 저장 영수증 5); JSON sample 15/15, SQL NULL 2 분리. 실제 사용 키워드를 대상으로 작성한 JS 평가기; 공식 validator 라이브러리 전체 실행으로 주장하지 않음.

## 공식 검증 재현
`python validate-v03.py` — jsonschema Draft202012Validator.check_schema, FormatChecker, 모든 정의와 참조/경로, 데이터 사전 필드 예시 및 schema-regression-v03.json. 실제 저장소 원문을 컨테이너로 직접 내려받을 수 없음(DNS/connector와 로컬 파일 환경 분리), 공식 라이브러리의 전체 GitHub 원문 실행 NOT_RUN. 이 스크립트는 별도 실행 필요; CI/제품 의존성/실행 환경 추가 없음.
기존 9 관계/97 컬럼, 40 API, 7 TX, 11 AC 유지. 실제 PG/HTTP/browser/gateway, IF ACK 및 외부 HOLD 별도. main/제품 코드 미변경.
