# 단계 3-2-2 R3 — 오류 축·실제 효과·원자 경계 검증 후보

> R01 후보. 기준선 `9082d20a212315b195b342a830b457d29d0e5b1e`. [R2](TERM-ACTION-COMBINATION-S3-R2.md). 원본 및 R2 후보 보존. D06의 상세 정책은 사용자 스토리·IF 확인 후 확정. 제품/DB/팀 IF/main/외부 실행·범위 변경 없음.

[오류 축·검증 원장](term-action-combination-s3-r3-audit.json) · [1123개 오류 연결](term-action-combination-s3-r3-error-bindings.json) · [효과 교정 후보](term-action-combination-s3-r3-effects.json)

| 항목 | 결과 |
|---|---:|
| 전체 계약 오류 분류/회복 후보 대조 | 1123/1123 |
| 원본 오류 토큰 발생 수 | 4303 |
| 미분류 토큰 | 0 |
| 조건부/복합 분류의 추가 근거 필요 행 | 1044 |
| 기존 효과 미확정 / 선언 누락 | 42 / 31 |
| 위 두 집합 합집합의 구체 분류 후보 | 42/42 |
| 신규 효과 보완/검토 행(추가 SET·관계 포함) | 156 |
| 기존 TERM-DELTA 초안 ACT 재연결 후보 | 4 |
| 신규 값 정의 후보 | 9 |
| 구조/국소 반례 검사 | 25 PASS / 0 FAIL |
| 최종 의미 PASS | 0 |

## 오류의 독립 표현
- 원인: 확인된 근거와 실제 원인만. E.ERROR는 기존 응답 코드 호환 표현; E.ERROR.OUTCOME_UNKNOWN은 원인 아님. 인증 부재/인증 불일치/권한 거절/만료와 키·값·세대 충돌을 별개로 해석. 다중 원인을 보존.
- 위치: 동작 조건 확인·전달·수신·처리·커밋·외부 개시·응답·조회·정리. 현재 상태축과 구별. 단계 후보는 실제 오류 발동 증거 아님.
- 전달/수신: 발신 성공≠수신≠실제 처리. 수신 실패/불명과 명령 결과·효과 판정 별개.
- 결과: 내부 확정 결과는 기존 VAL.COMMAND_RESULT_DATA의 권위 있는 확정 코드로만 기록; 외부 효과는 기존 OBJ.EFFECT_RESULT/E.EFFECT; 개별 검증/조회/추출 결과는 해당 기존 타입. 거절/미실행/불명/값 부재는 서로 다름.
- 인지: 기존 E.RESULT_KNOWLEDGE 재사용. 조회 실패·응답 유실·UI 대기 종료로 과거 결과를 변경하지 않음.
- 회복: 같은 요청/키·내용 결과 조회가 우선. 외부 효과 확인/불명인 범위는 재쓰기 금지. 미발생 및 지연 반영 불가 근거와 현재 조건·새 의도·새 승인 뒤에만 새 업무 검토; 자동 재실행 아님.

### 명령 처리 정본 vs 영수증
현재 ST.COMMAND_COMMIT은 진행과 확정 판정을 혼합한다. HRESP-20261130-04 R03-05에 따라 **ST.COMMAND_PROCESSING**(RECEIVED/PROCESSING/ENDED) 분리 후보, 기존 결과 슬롯의 확정 코드(COMMITTED/REJECTED/NO_COMMIT_PROVEN), 영수증 확보 가능 판정, 조회 결과 및 호출자 인지를 독립 표현한다. 실제 상태 전이/필드 타입 교체는 G4 검증 대상이다. reserved는 미확정, expired는 보존 만료이며 과거 반영 결과가 아니다. 410·30일·최소 키 보존 정책은 조건부 수용 근거만 있으며 확정 정책으로 승격하지 않았다.

## 효과 후보
| 분류 | 행 |
|---|---:|
| SCOPED_EDIT_CHANGE | 80 |
| CREATE_EXACT_OBJECT | 18 |
| CREATE_SCOPED_MATERIAL_USE | 12 |
| REMOVE_SCOPED_MATERIAL_USE | 12 |
| INTERACTION_CONTEXT_ONLY | 8 |
| RECEIPT_NOT_CREATION | 6 |
| RECEIVE_RESERVATION | 4 |
| NO_ADOPTED_SERVICE_EFFECT | 3 |
| CHANGE_EDIT_LIFECYCLE | 2 |
| CHANGE_GOAL_DISPOSITION | 2 |
| CHANGE_INTERNAL_MANAGEMENT | 1 |
| CHANGE_INPUT_EDIT_LIFECYCLE | 1 |
| REMOVE_EXACT_RELATION | 1 |
| DERIVED_VALUE_OPERATION_REVIEW | 1 |
| RESOURCE_REMOVAL_SCOPE_HOLD | 1 |
| ATOMIC_FIRST_COMMIT | 1 |
| ATOMIC_NEXT_COMMIT | 1 |
| ATOMIC_LINK_COMMIT | 1 |
| ATOMIC_ACCEPTANCE | 1 |
- CREATE는 생성할 정확 타입과 부모 귀속, 신규 필드 초기화와 기존 객체 변경을 구별.
- AT-01 최초/기존 확정 저장: 불변 버전 생성, 최신 참조 갱신, 편집 SAVED 및 정확 명령 결과를 원자적으로 확정. 최초 임시저장 예약 ID는 레슨 객체 아님. 저장 실패와 명령 예약 존속 분리.
- 80개 SET: 정확 가변 위치/내용 세대 변경과 동일값 무변경 결과를 구별. 명시 허용되지 않은 INSERTION_SLOT/삭제/가격 컨테이너 생성은 보류. VAL.FIELD_EDIT_RESULT 후보.
- 자료 사용 관계 24개: 정확 루트 또는 하위 부모 하나의 관계/세대만 변경. 자료 자체/다른 관계/확정본 삭제 금지. 6개 수신은 자료 생성과 분리.
- 8개 화면 이탈/복귀는 도메인 쓰기 없음. CREATE_FOLLOWUP의 합성값 생성은 OP.DERIVE 검토 후보; 현재 op를 강제로 변경하지 않음. 세션 자원 폐기는 정확 자원 식별/근거 보류.
- AT-02 수락은 승인 범위 고정 및 명령 결과이고 실제 외부 쓰기 아님. AT-04 예약/펜스는 내부 경쟁 제어 경계; 실제 외부 호출과 DB를 분산 원자화했다고 주장하지 않음.
- TERM-DELTA 기존 CD_REQUEST_INTERNAL_DRAFT_SAVE/PERSIST/REQUEST_READ/READ 4개 ID를 재사용하며 중복 ACT 생성하지 않음.

## 검증
- PASS — 전체 1123행의 R2 입력 및 기존 ID·범위 보존
- PASS — 전체 원본 오류 분류 토큰 보존 및 축 후보 연결
- PASS — 오류 분류/단계 참조 존재(후보 포함)
- PASS — 새 정의 ID 충돌 및 구성 참조
- PASS — 기존 32개 ER 실제 정의 인용
- PASS — 42개 효과 미확정 및 31개 선언 누락 진단의 구체 후보 분류
- PASS — 새 효과 생성/쓰기/제거 경로 직접 참조
- PASS — 80개 SET의 정확 가변 쓰기 및 결과 후보
- PASS — 24개 관계 변경에서 정확 하나의 부모 후보 및 세대
- PASS — 8개 화면 이동에 도메인 쓰기 없음
- PASS — 6개 수신의 자료 생성 분리
- PASS — 3개 직접/미채택 동작 OP 미승격
- PASS — TERM-DELTA 기존 내부 임시저장 4개 ID 재사용
- PASS — 저장 응답 유실은 새 저장 아닌 동일 키 확인
- PASS — 다른 digest 및 타 owner 재쓰기 차단
- PASS — 영수증 만료는 미반영 아님·동일 키 차단
- PASS — 미반영 입증·이전 지연 차단·새 의도·현재 조건 모두 필요
- PASS — 확인·불명 외부 효과 재쓰기 금지 및 미발생 새 승인 조건
- PASS — 공식 허용 불명 또는 미채택이면 외부 효과 차단
- PASS — AT-01 원자 모형: 4개 커밋 전 실패에서 저장본·초안·영수증 보존
- PASS — AT-01 원자 모형: 커밋 후 응답 유실 시 버전·영수증 1회
- PASS — 예약 레슨 ID만으로 목록 노출 금지
- PASS — 조회 실패/낡은 관측/동일성 불명은 마지막 정상 관측 보존
- PASS — 부분 성공/미수락/종료 별도 집계
- PASS — 새 정책/범위/최종 의미 PASS 승격 없음

이 검사는 고정 원장 직접 참조·범위 검사 및 작은 실행 가능한 반례/트랜잭션 모형을 적용한 국소 검사이다. R03 SQLite 모형 시험은 고정 문서의 보고 근거를 대조했으며 직접 재실행하거나 제품 HTTP 시험을 실행하지 않았다. ER-01~32 연결은 조건부 후보이고 실제 발생/도달·최종 오류 정책 PASS가 아니다. 누락 ER 연결: 없음(후보 연결 기준).

## 남은 작업
- **R3-H01** D06 상세 오류/복구: 32개 ER은 사례 후보이며 행별 실제 발동 근거/입출력/오류 응답/복구 연결·다중 원인 실제 우선순위는 G4/팀 IF 및 사용자 스토리 검증 후 확정. 분류 매핑 후보는 1123행, 의미 완료 아님.
- **R3-H02** 명령 처리/판정/영수증/인지 분리: 기존 ST.COMMAND_COMMIT의 후보 교체와 정확 상태 전이, 예약의 지연 커밋 차단 근거, 410/30일/최소 기록 보존의 권리 정책 및 R02/R03/R04 합의. 결과 만료로 과거 판정을 덮지 않음.
- **R3-H03** 변경/삭제/생성: 80 SET 결과 타입 및 no-op·실제 가변 세대 CAS; 24 자료 관계의 정확 부모 위치/목적·권리·공개 근거; 편집 이탈 8건 상호작용 주소; 자료 수신/생성 및 실제 자원 폐기; 생성 슬롯/초기 필드·부모 귀속의 원자성.
- **R3-H04** 기존 TERM-DELTA 내부 초안 4개 ACT 연결; 예약 ID 후보 및 first-save, draft_revision/content_generation의 실제 API/DB/UI 합의 확인. 신규 중복 ACT 생성 금지.
- **R3-H05** 52개 기존 전이·S2 53개 활성 후보 간 정확 write-set/초기값/guard/error 연결; 입력안 SAVED 및 P2/workspace 보류 유지. 새 후보는 G4 검증 후에만 정본 반영.
- **R3-H06** R2 280 조건 결과·210 native binding·70 직접 바인딩/변환·70 입력안 편집 소비자 및 그 외 남은 의미 HOLD 유지. 외부 공식 경로/실제 제품 검증 및 범위 승격 없음.

다음은 52개 기존 상태 전이를 실제 동작 계약의 정확 쓰기/생성/제거·초기값·guard와 대조하고 명령 축 교정 후보 및 누락 상태/전이를 검증하는 작업이다. 상기 HOLD 및 R2의 조건별·native·주소 검증을 보존한다. 새 정책 채택 필요 시에만 R01 판단 요청.
