# G1·G2 R3 의미 필요성 검토 — R01 TASK-058

2026-11-30 · PR #69 · 검토 후보. R2 원장과 원본 ID/범위 보존. 정본 채택, DB 변경, 정책 변경, 팀 합의, 구현 또는 실제 외부 실행 승인 아님.

## 1. 결론
- 구조화 직접 입력 → 정확 슬롯에 제공 → 검증 → 편집 반영. 정보 추출은 생략한다.
- 비정형 자료를 단순 첨부하는 경우도 추출할 이유가 없다.
- 비정형 자료에서 특정 의미 필드값이 필요하며 권리·자료 접근·원문·대상 슬롯이 확인된 경우에만 추출한다. 후보의 선택과 반영·확정 저장은 별도.
- 확정 레슨의 플랫폼별 입력값 준비는 매핑/복사/변환/계산이다. 비정형 정보 추출을 일반 단계로 강제하지 않는다.
- 검사와 검증은 한국어 용어 **검증**으로 통일한다. 기존 CHECK/VERIFY ID는 추적을 위해 유지; 후보 ID는 적용 전 검토. 조회·관측·비교·변환은 별도.
- 외부 결과값/권한 불명은 실패 또는 성공으로 단정하지 않는다. 미채택/P2 및 공식 근거 미확인 범위 유지.

## 2. 검토용 용어
| 용어 | 정의 | 입력 → 출력 | 경계 |
|---|---|---|---|
| 정보 제공 | 사용자가 정확 슬롯의 값 또는 자료를 전달 | 구조화 값 또는 자료 참조 | 저장/추출/검증과 별개 |
| 정보 추출 | 비정형 원문에서 지정 의미 필드의 값 후보 도출 | 정확 자료 원문/버전/위치+목표 LF+편집/세대 → 값 후보 및 근거 | 구조화 입력·첨부만 하는 자료에는 생략 |
| 조회 | 이미 존재하는 정확 값/기록을 읽음 | 정확 참조/권한 → 기존 값 또는 부재/불명 | 새 판정·외부 상태 확보 아님 |
| 관측 | 외부 대상의 정보를 근거와 함께 새로 확보 | exact target/time/read context → observed values/evidence | 실제 상태·효과 판정과 별개 |
| 비교 | 둘 이상의 정확 값의 차이를 도출 | typed operands+comparison → diff | 규칙 충족 판정 아님 |
| 변환 | 기존 의미값을 목표 표현·단위·구조로 변환 | source value+mapping/versioned rule → target candidate | 필요 없는 변환은 참조/복사; 원문 추출 아님 |
| 검증 | 정확 값/대상/상황이 버전 있는 규칙을 충족하는지 판정 | exact scope + rule + operands/evidence → typed validation result | 검사와 통일; 조회/관측/비교/수정/승인 아님 |
| 결정 | 사용자 또는 지정 책임자가 정확 대안/범위의 선택값 확정 | exact candidate/scope/version → decision value | 선택과 반영/저장/실행 구별 |
| 반영 | 결정 및 검증된 값을 정확 가변 편집 슬롯에 변경 | exact edit/slot/revision/value → edit change | 확정 저장 별도 |
| 확정 저장 | 정확 승인 가능한 편집 내용과 관련 참조를 원자적으로 확정 | edit+expected revision+command key → confirmed revision/result | 기존 D02 및 명령 계약 유지 |
| 효과 판정 | 실제 수행의 독립 관측 근거를 목표 효과 규칙으로 판단 | exact goal/observations/rule → confirmed/failed/unknown effect | 외부 실행/조회/관측과 별개 |

## 3. 실제 흐름

```mermaid
flowchart TD
 A[사용자 정보 제공] --> B{구조화 값인가}
 B -->|예| V[정확 편집 슬롯의 값 검증]
 B -->|아니오| C{특정 값 도출 필요}
 C -->|아니오| M[자료 연결]
 C -->|예| X[조건부 추출]
 X --> Q[후보와 출처 근거]
 Q --> D[사용자 사용 여부 결정]
 D -->|사용| V
 D -->|거절 또는 보류| H[편집값 유지 또는 보완]
 V -->|충족| E[편집에 반영]
 V -->|미충족 또는 불명| H
 M --> E2[자료 사용 관계 반영]
 E --> S[확정 저장]
 E2 --> S
 S --> P[정확 원본 버전 참조]
 P --> F[플랫폼 목표별 매핑 및 필요시 변환]
 F --> K[플랫폼 규칙 검증]
 K -->|미충족 또는 불명| J[해당 항목 보완 또는 영향 범위 보류]
 K -->|충족| R[입력안 정보 승인]
 R --> Z[실행 승인 및 별도 수락]
```

## 4. 객체·값·상태 변경 후보 (집중 검토 22개)
| 원본 ID | 제안 구분 | 의미 |
|---|---|---|
| OBJ.SNAPSHOT | RECORD_NECESSITY_HOLD | 승인/실행의 정확 값 고정 참조; 레슨 revision과 별도 객체/복제 필요성은 범위·digest·재현 반례로 판단. |
| OBJ.TARGET_OBSERVATION | RECORD_NECESSITY_HOLD | 외부 식별 근거의 특정 관측. 공식 native ID 미확정. |
| OBJ.INPUT_PLAN | RECORD_NECESSITY_HOLD | 정확 목표·원본 버전·규칙·입력안 버전. 변경 가능한 준비값과 승인 고정본 구별; 불변 승인 참조 필요성은 유지하되 전체 중간본 보존 결정하지 않음. |
| OBJ.INPUT_EDIT | OCCURRENCE_HOLD | 정확 입력안 기반 편집 발생. 레슨 편집과 별도 범위; SAVED의 원자 효과와 편집 저장 계약 HOLD. |
| OBJ.INPUT_CHECK | VALUE_ALIAS | 필드 검증 결과값. host=exact plan revision/field/parent/rule/check kind; 후보가 없을 수 있음. 독립 가변 상태 없음. |
| OBJ.QUESTION | COMPONENT | 부재/미확정/규칙 충돌과 정확 보완값을 연결하는 질문. 검증 결과 자체와 구별. |
| OBJ.ACCESS_CHECK | VALUE_ALIAS | 내부 접근 권한 검증 결과값. 세션/계정/규칙/시점 일치; 별도 가변 상태 없음. |
| OBJ.EXT_PERMISSION | VALUE_ALIAS | 외부 권한 검증 결과값. 공식 근거 및 exact account/target/scope HOLD. |
| OBJ.PREREQUISITE | VALUE_ALIAS | 요건 검증 결과값. 규칙과 관측 근거 분리. |
| OBJ.INFO_APPROVAL | RECORD_NECESSITY_HOLD | 사용자 정보 승인 결정값과 이후 실행 승인에서 참조하는 불변 기록을 구별. 독립 테이블 결정 아님. |
| OBJ.EXEC_APPROVAL | RECORD_NECESSITY_HOLD | 실행 승인 결정값 및 exact scope/version 참조 기록. 철회/유효성은 현재 판정이나 별도 사건; 기록 변경 금지. |
| OBJ.EXEC_CHECK | VALUE_ALIAS | 실행 조건 검증 결과값. 세부 predicate와 gate 판정 분리. 실제 실행 권한 확정 아님. |
| OBJ.OBSERVATION | RECORD_NECESSITY_HOLD | 외부 관측 시점/대상/근거 값, 후속 독립 비교/판정용 기록. 실제 외부 상태와 동일시 금지. |
| OBJ.DIRECT_DRAFT | COMPONENT_HOLD | 입력안에서 파생하는 직접 수행용 값/작성안. 서비스 내 값 준비와 사용자 외부 실행의 효과 구별. |
| OBJ.INPUT | COMPONENT | 정확 플랫폼 입력안/버전/필드/반복 부모에 귀속된 입력 후보값. 후보 존재, 자료 출처, 검증 결과 구별. |
| OBJ.EXTRACT | CONDITIONAL_COMPONENT | 비정형 자료→정확 LF 후보. 부모=정확 추출 발생·편집 세대·자료/버전; 선택값과 후보 실제 반영 분리. 정형 입력에는 후보 없음. |
| OBJ.CONFLICT | COMPONENT | 정확 비교/검증 근거와 연결된 충돌 정보. 비교 자체·판정·사용자 해소 선택·저장 구별. |
| OBJ.ALTERNATIVE | COMPONENT | 정확 질문/버전/필드의 대안값 후보. 사용 결정/반영 분리. |
| OBJ.LESSON_REVISION | RECORD_NECESSITY_HOLD | 최신 확정 레슨 내용과 정확 과거 참조를 구별. 모든 과거 원본 무조건 보존 결정 아님; D02/R02 계약 유지. |
| CTX.INTERNAL_COMMAND | OCCURRENCE | 내부 처리 발생 ID/멱등 키/세대와 요청·응답 값 분리. 처리 수명과 사용자가 결과를 알았는지 분리. |
| CTX.RESULT_CHECK | OCCURRENCE_NECESSITY_HOLD | 독립 조회 시도/상관 ID가 필요한 경우에만 유지. 단순 조회, 외부 관측, 규칙 검증, 현재 결과 인지 판정을 구별. |
| CTX.EXTRACTION_RUN | CONDITIONAL_OCCURRENCE | 비정형 자료로부터 후보를 도출할 독립 실행 필요 시에만 생성. 정형 입력/단순 변환에는 발생 및 상태 없음; 독립 수명 필요성 R02/R03 확인. |

CTX.EXTRACTION_RUN은 필요할 때만 발생. RECEIVED/RUNNING/ENDED; COMPLETED/FAILED 결과값 별도. 정형 입력에서 SKIPPED라는 가짜 발생·상태를 만들지 않음. 검증 결과값에는 독립 가변 상태 축 없음. 현재 판정은 exact 규칙과 근거로 파생. 승인과 명령의 동작, 결정/요청/응답 값, 필요한 기록/발생 구별 유지.

## 5. 구체 결함 및 수정
| 원본 | 문제 | 후보 |
|---|---|---|
| 40 EXTRACT_VALUE | 기존 입력에 이미 도출해야 할 값 요구, 원문/편집 세대 binding 미확정 | 실제 원문 자료+정확 위치/목표 LF/편집 세대 → 값 후보. 원본 슬롯 삭제 금지, G4 역할 재결합 |
| 40 DECIDE_EXTRACT_VALUE | 선택과 실제 반영 혼동 가능 | 사용/거절/보류 결정값만; 검증된 값의 편집 반영 별도 |
| 70 CHECK_REQUIRED | 없는 후보를 대상으로 후보 ID 필수 입력 | 정확 selector+applicability+presence+rule; 후보가 없어도 MISSING 판정 |
| 70 CHECK_FORMAT | 필수값 부재 및 형식 검증 혼동 | 값이 존재할 때만 형식 검사 수행, 규칙 불명은 UNKNOWN |
| 70 CHECK_SOURCE | 출처 확인과 추출 혼동 | 정확 값·출처·변환 규칙의 정합성 검증 |
| 70 CHECK_CONFLICT | 비교와 판정, 전체 목표 보류 혼동 | 정확 비교값과 규칙 및 실제 영향 범위; 다른 목표 일괄 보류 금지 |
| 70 BUILD_PLATFORM_VALUE | 추출·변환·바인딩 구별 부족 | 정확 목표/필드/규칙에 맞춰 직접 바인딩 또는 변환; 외부 쓰기 없음 |
| READ_INPUT_CHECK | 조회와 검증 혼동 | 기존 결과값 조회; 새 판정 아님 |
| CHECK_EXECUTION / VERIFY_RIGHT_SCOPE | 복합 판정과 상태 전이 결합 | 개별 규칙 검증과 수락/전이 분리, G4 HOLD |

## 6. 검증
SV01·SV08 기존 문구 확인; SV02~07 원문 전문은 복원되지 않아 이전 합의 순서 및 TN/V 기준을 따르는 실행용 재구성으로 기록한다. 전체 의미 PASS로 간주 금지.
| ID | 기준 | 판정 |
|---|---|---|
| SV01 | 존재 필요성: 해당 개념이 서비스에 실제로 필요한가? 직접 입력은 추출 없이 가능, 비정형에서만 조건부 도출. | PARTIAL |
| SV02 | 의미 중복: 같은 대상·입력·효과인지 비교. 검사/검증 통일, 조회/관측/비교/변환 분리. | PARTIAL |
| SV03 | 입출력·정보 역할: 값/구조/출처/목적 구분. 추출 입력에 결과값 요구 금지; source trace 유지. | PARTIAL |
| SV04 | 식별 필요성: 독립 식별/참조/수명 반례 검토. 후보·결과값·발생 구별. | PARTIAL |
| SV05 | 상태 귀속: 구조화 입력에는 추출 발생/상태 없음; 판정값과 생명주기 분리. | PARTIAL |
| SV06 | 상황과 동작 원자성: 정확 owner/version/selector/rule/근거, 단일 의미 효과. 복합 gate 분리 HOLD. | PARTIAL |
| SV07 | 기획·설계 추적 및 반례: R2 및 기존 1123 동작·70 LF·delta 연결 유지; SW/UA/IF 전체 의미 검증 미완료. | PARTIAL |
| SV08 | 용어 정확성: 용어가 실제 의미를 정확하게 전달하는가? 한국어 표준명과 legacy ID 분리. | PARTIAL |

원본 141 항목과 1123 동작 전수 ID 대조, 집중 변경 후보 22 항목 및 842 동작. 미집중 항목은 기존 R2 검토 후보 상태 유지. 구조·논리 반례 23/23 PASS. 별도 모델 검증이며 실제 제품 실행/모든 조합 검증 아님.
| ID | 검증 | 결과 |
|---|---|---|
| R3-S01 | 원본 141 항목 유일 매핑 | PASS |
| R3-S02 | 원본 동작 1123 ID 유일 매핑 | PASS |
| R3-S03 | 추출·사용결정 각 40개 | PASS |
| R3-S04 | 4개 필드 검증 family 70개씩 | PASS |
| R3-S05 | 70 필드 정확 참조 | PASS |
| R3-S06 | 추출 원본과 사용자 선택 필드 집합 동일 | PASS |
| R3-S07 | 정상 구조화 입력은 추출 우회 | PASS |
| R3-S08 | 비정형 원문 후보 도출 필요시만 실행 | PASS |
| R3-S09 | 비정형 이미지 단순 첨부는 추출 불필요 | PASS |
| R3-N01 | 허용되지 않은 자료 추출 차단 | PASS |
| R3-N02 | 읽기 실패를 도출 성공 처리 금지 | PASS |
| R3-N03 | 필수 슬롯 부재 검증: 가짜 후보 불필요 | PASS |
| R3-S10 | 값 존재만으로 형식 통과는 아님 | PASS |
| R3-N04 | 부재 형식 검증 가짜 값 생성 금지 | PASS |
| R3-N05 | 공식 규칙 불명 시 PASS 금지 | PASS |
| R3-N06 | 상위/버전 불일치 시 필수 검증 성공 금지 | PASS |
| R3-N07 | 후보 선택 없이 반영 금지 | PASS |
| R3-N08 | 늦은 추출 결과 반영 금지 | PASS |
| R3-S11 | 선택 및 검증 이후에도 확정본 변경 아님 | PASS |
| R3-S12 | 읽기와 검증 별개 | PASS |
| R3-S13 | INVALIDATE를 검증 동작으로 오분류하지 않음 | PASS |
| R3-S14 | 검증 결과값 독립 상태 없음 | PASS |
| R3-S15 | 기존 scope와 activation 그대로 보존 | PASS |

## 7. 남은 검증과 책임
- SV02~07 정확 원문 복원 및 사용자 검토
- 기존 R2 13개 HOLD 유지; 모든 미집중 항목 의미 검증 필요
- R02: 비정형 지원 범위/정확 자료와 field mapping, 규칙·선택·보완 저장
- R03: extraction input/result, 조건부 occurrence 및 버전/멱등/저장·게이트 원자 계약, G3/G4
- R04: 구조화 직접 입력과 추출 후보 선택을 별도 경로로 표시; 필수 UI 강제 금지
- R05: 공식 외부 ID/규칙·readback·허용 범위; 외부 실행 및 P2 금지
- G5 330 UA/37 SW/7 FLO/65 platform/IF01~08 전수 대조 미완료
- 정책 및 DB 테이블/전체 버전 보존 여부는 기존 합의와 별도 결정

[기계 검토 원장](./term-semantic-necessity-r3.json) · [R2 검토](./TERM-STATE-NORMALIZATION-G1-G2-R2.md). 기존 CI 오류는 스키마 envelope만 보정했으며, 정식 CI 결과는 새 커밋에서 재확인 필요.
