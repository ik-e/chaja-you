# R01 독립 서비스 처리 상세 검증 v0.2 (2026-12-01)
상태: 독립 상세 추적·선택 MOCK 검증, 통합·실제 구현 미완료. 기준 77998cef58768b36dac10b20c75dbb29a26808fa. [v0.1](R03-INDEPENDENT-SERVICE-PROCESS.md) · [DB 후보](R02-NINE-FINAL-REVIEW.md) · [TC01~16](R02-NINE-TEAM-INTEGRATION-REVIEW.md).

## 동작·상태·저장 책임
- 342 원본 동작 + 7 의미 보완 특수화 = 349 검토 행을 주체/조건/읽기/변경/스토리/흐름/저장 위치 후보에 연결. 48개 논리 객체는 DB 관계·runtime·외부·설정·파생으로 구별. 349 API나 쓰기를 의미하지 않음.
- 정상과 HOLD 흐름이 공유하는 동작 9개를 전체 보류로 잘못 분류하는 첫 검사 실패를 수정. 정상 및 보류 흐름 참조를 별도로 유지. 조건 미확인 외부 실행은 그대로 HOLD. 사용자 의사와 외부 사실을 자체 DB 쓰기로 취급하지 않음.
- 62 상태 전이 중 58개는 직접 참조, 4개는 정확 초기화 경계:
- G-021|O48#ST02: AM03/GAP-03/J05: accepted goal only, create execution unit and NOT_ATTEMPTED atomically; no actual attempt inferred
- I-002|O37#ST04: AM01/J05: new query context UNDETERMINED, not overwriting previous query
- I-002|O38#ST05: J05: new fact applicability UNKNOWN, independent of query outcome
- I-002|O38#ST06: J05: new observation NOT_CHECKED, preserve confirmed prior fact
- J-017은 기존 ENDED 유지. B-023은 DRAFT 자동 삭제하지 않음. 별도 명시/합의된 정확 폐기만 허용; v0.1 TX01 정리 문구는 이 경계로 해석.
- 구조 검사 D01~D08 8/8. 모든 176 흐름의 도달성 및 349 자연어 guard 실행 증명은 아님.

## 트랜잭션 후보
| ID | 처리 | 관계 후보 | 원자 조건 | 남은 보완 |
|---|---|---|---|---|
| TX01A | 자체 계정 및 설정 | accounts, history | 정확 주체 및 자체 인증, 대상 세션/설정; 외부 비밀 저장 금지 | 자체 인증 제공자·세션 세부 |
| TX01B | 저장본·자료 참조·명령 | lessons, materials, command_records, history | 소유·생애주기·edit_id/CAS·정확 본/참조·영수증 원자성; B-023 자체로 DRAFT 자동 삭제 금지 | edit_id, 동시 참조/락, 영수증 투영 |
| TX02A | 준비·승인 | works, lessons, materials, history | 정확 적용값·대상·규칙/출처·권리·효과 승인; 순수 조회는 요청 범위, 변경 승인·LATEST 불필요 | I2 무손실, H4/H5 기존 계약 유지·대안 채택 HOLD |
| TX02B | 개별 목표 수락 | works, command_records, lessons, materials, history | 삭제 gate·정확 목표·승인/명시 조회·고정 입력·ST01/02/03 초기화·영수증; 일부 수락 지원 | 목표별 admission, legacy source/registration/job/revision/H8 |
| TX03A | 인증·효과 전 실행 보호 | external_accounts, external_targets, access_contexts, works, history | 정확 계정·권한·세대·범위·lease·durable fence·one-shot permit; 외부 호출 중 DB lock 금지 | scope proof·global claim·effect key·lease/permit; SNS/실제 외부 HOLD |
| TX04A | 관측·판정·반영 | works, lessons, external_targets, history | 정확 범위/환경/시점/귀속·독립 근거와 현재/역사 연결 구별; 종료 결과·phase 정합, ENDED 불변 | 증거 자격·역사 연결·활성 APPLIED, FAILED/NOT_REACHED 투영 |
| TX05A | 삭제·정리 | accounts, lessons, materials, access_contexts, external_accounts, external_targets, works, history | 영향 gate와 신규 수락 경합·기존 업무 안전 종료·참조 보호; 권한 상실 즉시 차단; 정리 전 DELETING | impact/affected refs/blockers·anchor·보존/백업·실제 파기 |

외부 호출과 DB commit은 원자화할 수 없음. 실행 전 보호 기록과 실행 후 관측·판정은 별도 짧은 transaction. 실제 lock, scope, concurrency, migration, native proof 검증 대기. 기존 9개 관계에 표현 가능성 검토하되 새로운 테이블 수/필드 확정 없음.

## 선택 합성 데이터 검사
별도 fixture 검증에서 기존 X01~X06 동일 변이 함수로 false acceptance 6/6 재현 및 신규 경계 검사 6/6 차단, 추가 정상 4개 및 거부 7개 기대값 확인. 기존 691/691 또는 v0.1 38/38과 합산하지 않는다. 기존 validator/DDL 수정 아님. 선택 MOCK 조회 fixture에서 ACTUAL, SNS 공유, 과거/공유 연결, 실제 쓰기 완료 증거 미확인 범위는 HOLD; 합법적 이력 및 검증된 사용자 제공 근거의 정책 변경 아님. 재현 코드와 상세 결과 별도 저장.

## 다음 게이트
- 정확 권한·증거·환경·관측/과거 연결/개별 수락의 typed representation, edit_id, I2 및 legacy WIRE/명령 투영 보완 후보.
- 필요한 것만 물리 변경 제안; 외부 실제 및 기존 HOLD 유지. 팀 원본/main/TASK/PR/제품 불변. 실제 PostgreSQL/동시성·HTTP/UI/외부·직접 ACK 미수행.

[정형 전수 추적](r03-independent-service-process-detail.json)
