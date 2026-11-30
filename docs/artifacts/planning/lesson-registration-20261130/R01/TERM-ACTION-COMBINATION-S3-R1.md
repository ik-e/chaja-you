# 단계 3 — 구체 동작 계약 전수 후보 검토 및 참조 결함 재검증 R1

> R01 작업 후보. 1,123개 원본 행의 후보 대조를 완료했으나 개별 의미 검증, 상태 전이 연결, 제품 시험 및 V01~V18 최종 PASS 아님. main/DB/팀 IF/구현/정책/실제 외부 실행 변경 없음.

기준선 `301c1d76f712f805db1a6589903a7c7f7cd066c8` · [S2](TERM-STATE-RELATION-COMPLETENESS-S2.md) · [S3 원장 1](term-action-combination-s3-rows-1.json) · [2](term-action-combination-s3-rows-2.json) · [3](term-action-combination-s3-rows-3.json) · [4](term-action-combination-s3-rows-4.json) · [검사·결함 원장](term-action-combination-s3-audit-r1.json)

| 항목 | 결과 |
|---|---:|
| 기존 + 이번 후보 | 600 + 523 = 1123 |
| 플랫폼 입력값 조회 | 53 |
| 정보 조건별 검증 | 280 (70×4) |
| 편집 주소/충돌/대체값 선택 | 120 |
| 권리/업무/자료 관련 | 70 |
| 신규 정의 후보 | 8 |
| 새 행 직접 참조/쓰기 슬롯 결함 | 0/0 |
| 구조/국소 규칙 검사 | 20 PASS / 0 FAIL |
| 최종 의미 PASS | 0 |

## 의미 교정
- 조회: 값 없는 정확 주소도 조회 가능. 조회 응답과 존재·값·빈 목록/NULL/0/false·거절·불명 구별. 신규 결과 타입 후보는 이전 17개 조회에도 적용 필요.
- 검증: OP.VALIDATE 하나; REQUIRED→PRESENCE, FORMAT→FORMAT_RANGE, SOURCE→SOURCE, CONFLICT→CONSISTENCY. 개별 조건은 VAL.VALIDATION_CONDITION_RESULT 반환; 종합 판정 별도. 필수 부재 MISSING; 의미 조건·공식 규칙·적용/집계는 후속.
- 편집 주소: V.FIELD_KEY 대신 정확 주소. 기존 원소의 안정 식별과 삽입 위치 구체화 필요.
- 충돌/대체값: 결정과 실제 적용·저장 분리. 보류는 해결 아님.
- 권리/업무: 요청과 수신·기록·수락·실행/효과 구별. 권리 종류는 UA 원문 확인 전 번호로 추정하지 않음. 외부 범위 차단 유지.
- 자료: 제공/수신/생성/사용 관계/권리 진술/공개 결정 구별. 6개 수신/생성 분리와 24개 관계 쓰기 후보. 하위 부모 경로/원자 경계는 검증 필요.

## 이전 600행 재검사에서 발견한 결함
원장 1~2의 unresolved_types/write=0은 정규화된 입력·출력·쓰기 문자열 전수 참조 검사 결과가 아니었다. S2 정의/필드/코드 집합과 직접 대조한 영향 행 219개(중복 참조 가능).

| 참조 | 영향 행 | 조치 |
|---|---:|---|
| `VAL.TARGET_LOOKUP_SCOPE` | 2 | 정의 또는 정확 필드 연결 필요 |
| `VAL.TARGET_LOOKUP_RESULT` | 1 | 정의 또는 정확 필드 연결 필요 |
| `VAL.FIELD_EDIT_REQUEST` | 160 | 정의 또는 정확 필드 연결 필요 |
| `CTX.EXTRACTION_RUN.outcome` | 40 | 정의 또는 정확 필드 연결 필요 |
| `VAL.FIELD_READ_RESULT` | 17 | 이번 정의 후보 추가; 기존 행 재연결 전 미완료 |

기존 원장 1~2를 수정하지 않았고, 새 8개 값도 S2에 통합하지 않았다. 후보 포함 새 행 검사와 S2 기준 검사를 구별한다. 전체 미해결 0이나 최종 PASS로 승격 금지.

## 검사
- PASS — 전체 1123개 ID 유일 및 새 523개
- PASS — 원본 ID·범위·동작·출처 보존
- PASS — 8개 새 후보 ID 충돌 없음
- PASS — 새 후보 구성 타입 참조
- PASS — 새 행 직접 참조
- PASS — 새 행 write-set 참조
- PASS — 조회 53개 정확 주소 및 후보 부재 허용
- PASS — 70필드×4 조건 검증
- PASS — 독립 조건 결과 및 코드 참조
- PASS — 필수값 후보 부재 허용
- PASS — 요청/선택/제공/조회/검증 직접 상태 변경 금지
- PASS — 24개 관계 효과 컬렉션/세대 쓰기 후보
- PASS — 6개 수신과 생성 분리 후보
- PASS — 의미 PASS 승격 없음
- PASS — 필수값 부재 MISSING
- PASS — 0/false 존재
- PASS — 거절과 부재 구별
- PASS — 응답·부재·빈 목록·NULL·불명 분리
- PASS — NULL/빈 목록 규칙 미확정
- PASS — 선택값 부재·비적용·불명 구별

고정 JSON에 적용한 코드 기반 구조/국소 조건 검사이며 제품 시험·실제 외부 효과·전체 의미 검증이 아니다.

## 다음 작업
- **S3-H01**: 이전 600행의 정규화 타입/필드 참조 결함 교정; FIELD_EDIT_REQUEST, TARGET_LOOKUP_SCOPE, TARGET_LOOKUP_RESULT, CTX.EXTRACTION_RUN.outcome 확인 및 FIELD_READ_RESULT 후보 재연결
- **S3-H02**: 새 8개 값의 독립 필요성/기존 값 중복 여부 검증, 개별 1123 계약의 의미/권한/정확 오류·재시도 전수 검증
- **S3-H03**: 280개 조건별 검증의 정확 위치/규칙/요청 귀속 및 종합 판정, SEMANTIC 적용 여부와 공식 근거; 전체 조건 집합 누락 점검
- **S3-H04**: 정확 기존 목록 원소 ID, 신규 삽입 위치, 하위 부모/세대 및 실제 CRUD 허용 범위
- **S3-H05**: 요청/선택→시스템 수신/기록/효과 연결; 자료 수신→생성/ENDED, 24개 관계 변경 원자 효과 및 경로 검증
- **S3-H06**: 52개 기존 상태 전이 write-set/guard/오류 매핑; 입력안 SAVED 미연결, P2/workspace 비활성 유지
- **S3-H07**: 공식 외부 필드/허용 경로, D06 오류·권리 처리/보존 등 기존 근거 및 신규 정책 분리

우선 참조 결함을 교정하고 개별 조건 결과 귀속·의미 계약을 검증한다. 기존 정책 근거로 해결되지 않는 경우만 R01 사용자 결정 요청. 최종 사전 검토 단계로 승격하지 않는다.
