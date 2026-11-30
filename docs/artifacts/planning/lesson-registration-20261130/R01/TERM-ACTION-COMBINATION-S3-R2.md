# 단계 3-2 R2 — 참조 결함 교정 후보와 개별 동작 계약 진단

> R01 검토 후보. 기준선 `812b1a0068d7547c8326632642f6fa260854e8d2`. S2와 R1 원장 보존. 이 문서와 패치의 정의는 통합 후보이며 main/팀 IF/DB/구현/정책 변경 없음. 전체 의미 PASS 0.

[R1](TERM-ACTION-COMBINATION-S3-R1.md) · [정의·검증·진단 원장](term-action-combination-s3-r2-audit.json) · [동작 변경 후보](term-action-combination-s3-r2-patches.json)

| 항목 | 결과 |
|---|---:|
| 전체 개별 계약 진단 | 1123/1123 |
| 기존 참조 결함 영향행 | 219 |
| 후보 패치 적용 후 기존 잔여 | 0 |
| 전체 타입/필드 참조 잔여(후보 포함) | 0 |
| R1 신규 용어 개별 검토 | 8/8 |
| 추가 포함 합성값 정의 후보 | 13 |
| 동작 계약 정규화 수정 후보 | 697 |
| 출력 타입 형태 보류 | 0 |
| 구조/국소 반례 검사 | 19 PASS / 0 FAIL |
| 최종 의미 PASS | 0 |

## 정의 최소성 검토
| 식별자 | 용어 | 기존 정의와 구별 및 최소성 |
|---|---|---|
| `VAL.FIELD_READ_RESULT` | 정보 항목 조회 결과 | 기존 VAL.FIELD_VALUE에는 조회 응답·주소·요청 상관이 없음. 중복 presence 제거. |
| `VAL.CONFLICT_DECISION` | 편집 충돌 해결 의사 | VAL.CANDIDATE_DECISION의 USE/REJECT/DEFER와 저장값 유지/편집값 사용은 다름. 주소 중복 제거. |
| `VAL.RIGHT_REQUEST_INTENT` | 개인정보 권리 행사 요청값 | OBJ.RIGHT_REQUEST는 수신한 불변 기록. 권리 요청 의사와 수신·이행 구별. |
| `VAL.WORK_KIND_DECISION` | 레슨 플랫폼 업무 종류 선택값 | CTX.SELECTION은 관리 발생. 지원 규칙과 중복하는 플랫폼/종류 필드 제거. |
| `VAL.MATERIAL_PROVISION` | 자료 제공 요청값 | VAL.FILE_CONTENT만으로 텍스트/URL 및 요청 상관 표현 불가. CTX.MATERIAL_RECEIVE는 수신 발생. owner 중복 제거. |
| `VAL.MATERIAL_RIGHT_INTENT` | 자료 사용 권리 진술값 | OBJ.MATERIAL_RIGHT_DECLARATION은 불변 기록. 진술값은 기록 생성 전에도 존재; 권리 독립 검증 아님. |
| `VAL.MATERIAL_DISCLOSURE_INTENT` | 자료 공개 선택값 | OBJ.MATERIAL_DISCLOSURE_DECISION은 시스템 기록. 사용자 선택 및 실제 외부 공개 구별. |
| `VAL.MATERIAL_PURPOSE_DECISION` | 자료 이용 목적 선택값 | VAL.MATERIAL_USE_SCOPE만으로 실제 선택 주체·자료·편집 세대 없음. 관계 생성과 구별. |
| `VAL.FIELD_EDIT_REQUEST` | 정보 항목 편집값 전달 | VAL.SCOPED_FIELD_VALUE에 주체·상관 없음. 확정 명령 VAL.COMMAND_REQUEST_DATA와 구별. |
| `VAL.TARGET_LOOKUP_SCOPE` | 외부 대상 탐색 범위 | VAL.EXTERNAL_TARGET_REF 및 VAL.OBS_LOCATION은 식별된 정확 대상 참조. 미식별 탐색 필요. |
| `VAL.TARGET_LOOKUP_MATCH` | 외부 대상 탐색 후보 관측값 | OBJ.TARGET_OBSERVATION은 고정 기록, VAL.EXTERNAL_TARGET_REF는 정확 참조. 원시 후보에 새 기록 ID 강제 금지. |
| `VAL.TARGET_LOOKUP_RESULT` | 외부 대상 탐색 결과 | 확정 필드 주소 없는 대상 후보 집합이며 VAL.FIELD_READ_RESULT와 다름. 기존 조회 결과 코드 재사용. |
| `VAL.FIELD_EXTRACTION_RESULT` | 정보 항목별 추출 결과 | 전체 run 결과를 필드별 반환값으로 쓰면 독립 완료/실패 손실. 기존 후보/결과 코드 재사용. |

모두 합성값 후보이며 독립 관리 객체/테이블을 새로 도입하지 않는다. 조회 존재·충돌 주소·업무 종류/플랫폼·자료 owner의 중복 정본을 제거했다. 정확 범위·권한 및 전체 사전 중복 확인은 후속.

## 동작 계약 교정
- 80 제공→80 반영: 정확 주소·값·주체·요청 상관 연결. 부재/불명은 삭제나 빈값 아님. NEW/EXISTING 분리; 가격 컨테이너·하위 부모 및 쓰기 원자성 보류.
- 40 추출: 개별 주소별 결과. 전체 F.EXTRACTION_RUN.outcome은 별도 종합/전이. 후보 기록 생성 별도.
- 70 조회: 응답 여부와 값 존재 분리, 존재 정본 하나.
- 외부 탐색: 미식별 범위/후보/결과 구별. 빈 결과는 실제 부재 아님; 외부 실행 차단.
- 280 조건 검증: 입력안·주소·요청 키·조건 결과 정확 연결. 70 충돌 검증은 주소별 조회 결과로 비교. 공식 규칙 미확정 시 가상 규칙 생성 금지. 실제 규칙·의미 조건·집계 계약 별도.
- 최초/기존 확정 저장 요청 2개를 기존 소비 타입과 연결. 실제 no-op, 원자 저장 및 팀 IF는 검증 필요.
- 설명형 출력을 타입/수량 조합 후보로 교정. 직접 바인딩/변환 분리, 승인 기록 생성 및 실제 결과 의미 후속.

## 1123개 진단 잔여(중복 가능)
| 진단 | 영향 행 |
|---|---:|
| ERROR_CATEGORY_RECOVERY_MAPPING_PENDING | 600 |
| RULE_APPLICABILITY_AGGREGATION_SEMANTIC_CONDITION_HOLD | 280 |
| OFFICIAL_NATIVE_BINDING_HOLD | 210 |
| SCOPE_OR_EXTERNAL_GATE_RETAINED | 172 |
| EXACT_ITEM_LOCATION_HOLD | 80 |
| EXACT_NO_CHANGE_AND_EFFECT_RESULT_HOLD | 80 |
| INPUT_EDIT_APPLY_AND_SAVE_CONSUMER_HOLD | 70 |
| DIRECT_BIND_VS_TRANSFORM_AND_EXACT_OUTCOME_HOLD | 70 |
| EXACT_COMPARISON_READ_AND_EFFECT_SCOPE_HOLD | 70 |
| REPEAT_PARENT_INSTANCE_BINDING_HOLD | 64 |
| PENDING_EXACT_EFFECT | 42 |
| EXTRACT_RECORD_CREATION_AND_RUN_AGGREGATION_HOLD | 40 |
| EXACT_CREATE_WRITE_REMOVE_EFFECT_NOT_DECLARED | 31 |
| MATERIAL_SCOPE_PARENT_VERSION_NATIVE_ID_AND_RECORD_HOLD | 18 |
| EXACT_REPEAT_PARENT_AND_IMMUTABLE_COPY_HOLD | 16 |
| OPTIONAL_PRICE_CONTAINER_CREATION_AND_ATOMICITY_HOLD | 12 |
| EXACT_COMMAND_DIGEST_ACCEPTANCE_HOLD | 5 |
| NO_ADOPTED_OPERATION | 3 |
| RIGHT_KIND_SOURCE_MAPPING_IDENTITY_EFFECT_HOLD | 3 |
| APPROVAL_RECORD_CREATE_CONSUMER_HOLD | 2 |
| VISIT_RECEIVE_CREATE_LINK_HOLD | 1 |
| OFFICIAL_LOOKUP_ROUTE_AND_RECEIPT_HOLD | 1 |
| OFFICIAL_LOOKUP_AND_RECORD_HOLD | 1 |

오류 원인/처리 단계/효과 인지/복구 정책과 실제 쓰기/생성/제거 경계는 아직 의미 검증 보류다. 참조 존재와 타입 형태가 권한/전이/효과의 증명은 아니다.

## 검사
- PASS — 1123행 고유 ID 및 범위/주체/동작 보존
- PASS — 219개 기존 결함 영향행 참조 해소 후보
- PASS — 후보 정의 및 구성 ID 충돌 없음
- PASS — 후보 구성 타입 참조 존재
- PASS — 전체 정규화 참조 재검사(후보 포함)
- PASS — 출력 타입/슬롯 형태 검사
- PASS — 80개 제공→80개 반영 타입과 동일 주소
- PASS — 40개 추출 결과 정확 필드 결과
- PASS — 70개 조회 일관 및 존재값 정본 하나
- PASS — 280개 조건结果에 정확 입력안/주소/요청
- PASS — 70개 충돌 비교의 주소별 조회 결과
- PASS — 확정 저장 요청→소비 타입 연결
- PASS — 범위 및 의미 PASS 승격 없음
- PASS — 부재·불명 SET 금지
- PASS — 명시 허용 NULL/빈 목록만 SET
- PASS — 조회 0/false·부재·거절·불명 구별
- PASS — 다른 주소/부모/세대/규칙/요청 혼합 금지
- PASS — 누락/중복/미평가 조건 임의 PASS 금지
- PASS — 명시 실패·비적용·통과 구별

고정 원장에 적용한 코드 기반 구조 검사와 국소 반례이며 제품 실행/실제 외부 효과 시험 아님. 종합 판정 예시는 반례 평가일 뿐 확정 정책 아님.

## 다음 작업
1. 오류/재시도·실제 쓰기/생성/제거 집합과 승인/저장/수신 원자 경계를 공통 계약 근거에 연결.
2. 조건별 생산/소비, 공식 규칙·의미 조건·집계, 기존 원소/삽입 슬롯·하위 부모의 실제 주소/동작을 검증.
3. 52개 상태 전이의 정확 guard/write-set 연결; 입력안 SAVED 및 P2/workspace 보류 유지.
4. 정상/오류 전체 흐름, 기획 범위, V01~V18 최종 검증 이후 통합 용어 사전 사용자 검토.

새 정책이 필요한 경우만 R01 결정 요청. 후보 정본 통합 전 검증 계속.
