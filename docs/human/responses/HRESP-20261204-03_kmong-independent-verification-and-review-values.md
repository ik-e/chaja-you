# HRESP-20261204-03 · 크몽 독립 검증 정산 및 검토·승인·실행값 정합성

- target: STATE-001, PHASE-20261130-01, TASK-058/060/061/062/063/065, CD-02/05/06/07/08, KM-T02/05/06/10
- action: clarify
- authority: R01
- date: 2026-12-04
- drafted_by: AI (R01 권장안 진행 지시; 세부 표현은 적용 안내)

## 근거와 권위

R01: “푸시 했으니까 다시 확인해봐”, 독립 재현 결과 확인 및 정산·main 기록 반영·공통 설계 보완·후속 검증 권장안에 “그럼 권장대로 진행해”. 기존 작업 지시 [CD/KM-T](HRESP-20261203-03_kmong-first-registration-work-order.md), [입출력 명확화](HRESP-20261203-04_io-clarification-and-verification.md), [위임](HRESP-20261204-01_r03-temporary-kmong-integration.md), [조사/구현 분리](HRESP-20261204-02_r05-platform-transition-research.md) 유지. R02가 공유한 요금제 PlannedValue 변환, period 직접 표현 불가, 서버 준비값에서 표시 파생 및 자유 텍스트 삽입 지양 제안에 대한 정산. R02 제안은 직접 IF ACK 전원 완료 또는 정본 스키마 변경 승인 아님.

- [R01 로컬 원본 결과](https://github.com/ik-e/chaja-you/blob/9ee8d8945ca8fb2c1275ea3ee88798d899ba673c/docs/artifacts/tasks/TASK-065.json) 및 [정산된 TASK-065](../../artifacts/tasks/TASK-065.json), [R03 고정 증거](https://github.com/ik-e/chaja-you/blob/17f64a4d6db4c8deda934b1bfd2c008c1faecc67/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md).
- 12/4 R01 로컬 독립 재현: R03 증거 커밋 17f64a4d(코드 bac27477) 고정, PG 20/20 모듈·381/381, kmong 63/63, remote 37/37, 정상 브라우저 E2E 16/16, 추가 시나리오 12 PASS·1 GAP·0 FAIL 보고. 합성 접수 1건 및 독립 확인, 준비 비이미지 값(선택 null 지역 제외)·이미지 digest 일치. R01 독립 재현 작업 완료, L3/CD-08 보류.
- L3 차단: T02b 제목 콜론 MOCK/실제 근거 충돌, 승인 전 review.values 빈 배열·입력 요약만으로 승인 가능(T05 전체 검토값 미검증), 영향 IF-03/07·IF-01/06 직접 ACK 미확인. 명시 거절 reason_code 표시와 예외 메시지 민감정보 누출 가능성은 CD-02/05/06 및 KM-T10 해당 시험으로 추가 확인. 실제 크몽 허용·실행 승인/운영 환경은 별도 L4·배포 조건.
- PG 시험의 초기 9개 setup 오류는 shallow checkout에서 고정 설계 객체 d810814가 없었기 때문으로 보고됨. 정확한 객체 fetch 후 9개 통과. 원로그 GitHub 보존 미확인. 기존 SQLite 328/600 응답 불일치, 중복 개정/명령 없음: 기존 경로의 별도 문제. R03 원본 시험/보고와 R05 원본 브랜치 보존.
- TASK-065는 R01의 이미 완료된 독립 재현 하위 증거로 TASK-058에 연결한다. 신규 활성 TASK, 추가 배정, 제품 코드 병합 없음. CD-08 보류는 L4 권한 미확인 때문이 아니다.

## 기존 승인·검토 계약 적용 명확화 (모든 플랫폼)

현행 [RB-03 교환 계약](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json)의 ReviewView, PlannedValue, ReviewBasis, AcceptGoal, Store_accepted_input 및 PreparationOrigins 의미를 유지한다. 이 안내는 기존 CD/KM-T의 의미를 구현에 연결하는 것이며 새로운 wire/DB 정본이나 신규 API를 채택하지 않는다.

1. 정확한 서버 준비값과 적용 대상·규칙·버전이 검토/승인/실행의 단일 기준이다. 기존 공통 의미/타입으로 표현 가능한 값(제목, 설명, 카테고리, 진행, 위치, 자료, 요금제 등)은 정확한 의미·경로·출처와 함께 기존 PlannedValue를 사용한다. 요금제 배열 순서, 가격 기준/세금/횟수/기간/시간/설명, 첨부 식별·역할·순서 보존. 단순 구조 일치가 의미 검증을 대체하지 않음.
2. 기존 표현으로 손실되는 값(period 등)은 비고/자유 텍스트/무관한 필드에 끼워 넣거나 추정하지 않는다. 누락 값, 의미/타입, 출처, 적용 범위, 변환의 가역성 또는 정확 대조 방법을 관련 owner가 정리한다. 사용자가 확인할 수 있는 구조화된 표시를 동일 준비값에서 파생. 별도 수정 가능한 미리보기 원본을 만들지 않는다. ReviewView는 추가 속성을 허용하지 않으므로 wire 확장이 필요한 경우 아래 최소 변경안 협의 절차 사용.
3. 실제 적용 범위·값·사용자에게 중요한 효과 및 첨부를 승인 전에 확인할 수 있어야 한다. 화면에 모두 펼쳐 표시할 필요는 없고 상세 확인 경로 허용. 기존 미리보기 생략 설정은 별도 화면만 생략하며 정확한 승인 범위/정보 확인을 생략하지 않는다. 내부 token·비밀·인증정보·불필요한 원본·내부 진단 데이터는 노출하지 않는다. 첨부 동일성 검증은 내부 digest/식별로 수행하며 사용자에게 원문 digest 표시를 강제하지 않는다. EXPECTED는 실제 공식 미리보기와 구분하되 정확한 준비값의 표시와 별개.
4. 승인 전 표시와 실제 준비값은 동일한 최신 적격 basis(info_digest, prep_token, scope_digest 및 관련 rule/target/source)에 결합한다. 정보 또는 승인 대상/범위가 바뀌면 새 검토·승인이 필요한 경우 기존 live basis를 무효화한다. 사용자가 확인하지 못한 필수/적용값 또는 의미가 손실된 표시로 승인 완료하지 않는다. 수락된 기록은 불변이며 수락 이후 변경이 기존 실행값을 덮어쓰지 않는다. 실제 Adapter는 수락된 원래 준비값/첨부만 사용하고 독립 관측으로 확인한다.
5. R02/R03/R04는 기존 계약으로 가능한 매핑과 구현·직접 IF 합의는 자율 진행. 표현 불가 항목만 (a) 기존 필드 의미에 부합하는 정확한 표현, (b) profile/version 및 기존 basis에 묶인 제한된 typed 추가 projection 등 최소 대안으로 제안한다. 임의 free-form object/원본 통째 노출·새 카탈로그·중복 저장 지양. 영향 API/Store/Adapter/UI·검증기·7개 플랫폼 확장성 및 정상/누락/변경/권한/보안 대표 사례를 대조하고 해당 제공자 및 모든 영향 소비자가 exact revision에 직접 ACK 후 R01이 공통 계약 변경을 채택·pin 동기화. 현재 RB-03 고정 기준 불변; 구체 형식 및 채택은 미확정.

## 기존 시험 적용 (추가 TASK 없음)

| 기존 기준 | 확인할 결과 |
| --- | --- |
| CD-02 / KM-T02 | 준비/실행 규격 및 의미·타입·경로·출처·단위 일치; 제목 콜론은 [R05 조사](https://github.com/ik-e/chaja-you/blob/0b28fdecdf4974c0b2a49d35c678d102eb851431/docs/artifacts/planning/lesson-registration-20261126/R05/task-063-kmong-handoff-20261204.md)의 실제 표시 근거와 MOCK 충돌을 분리. 현재 카테고리/안내 효력 미확인, 근거 없이 실제 차단 규칙으로 승격하지 않음. PR #91은 R05 조사 PR. |
| CD-05/06 / KM-T05 | 동일 goal/rule/basis에서 실제 적용값 전체(선택/조건부 값과 첨부 포함)의 서버 준비→검토 표시→명시 승인→수락 고정→Adapter 입력→독립 관측을 대조. 누락/불일치/변경 시 잘못 승인되지 않음. 배열 순서·명시 CLEAR/미입력·가격/기간/이미지 역할 등 의미 확인. |
| CD-05 / KM-T04/10 | 합성 비밀을 포함하는 예외·접속권/세션 등 로그/저장/화면 누출 없음, 정리·권한·origin 검증. 200자 절단만으로 안전 증명 아님. |
| CD-06 / KM-T06/07 | 정확 상태/사유(reason_code) 및 불명·접수/승인/공개 구분. 독립 조회와 제출 횟수 근거 보존. |
| CD-07/08 | 정확 코드/환경/시험/출력·후상태·근거, GAP 및 미실행과 실패 구분, 영향 IF 직접 ACK, 필수 시험 모두 충족 후 R01 판정. 기존 L4/배포 조건은 별개. |

## 담당 및 진행

R02 TASK-060: 기존 계약 의미·매핑 및 미표현 값 식별, R03/R05와 제목 규격 대조. R03 TASK-061: 기존 후보 보존, 준비/검토/승인/실행 정합성 및 로그 안전성·명시 거절 보완, 영향 IF 검증 및 후속 정확 후보 인계. R04 TASK-062: 서버 검토/추가 표시·reason_code·정확 상태 및 IF-01/06 검증; UI/UX 재설계 불필요. R05 TASK-063: 조사 계속, 실제 규격 차이 즉시 인계; 현재 통합 코드는 R03만 수정. R01 TASK-058: 공통 변경안 최소 범위 검토, 후속 후보 독립 검증·CD-08 판정. 기존 로컬 환경 재사용, GitHub Actions 반복 재현은 보조. Linux에서는 PostgreSQL .exe 래퍼 생존 범위 내 브라우저 시험, d810814 고정 객체 확보, GAP가 남아도 종료 코드 0일 수 있음에 주의. 새 CI 실행 없음. 팀원 직접 수신/착수/ACK 및 실제 외부 실행 승인 별도. R05 위임 종료/소유권 변경 없음.

## R03 후속 공유 및 확인 (12/4)

12/4 후속: R01이 R03에 완료분 커밋·푸시, 요금제 외 실제 제출 정보 전체/미표현 값 처리의 R02·R04 확인, R02·R05 제목 규격 협의 및 KM-T02b 재검증, 공통 변경만 제안하도록 전달 완료했다고 보고했다. 수신·직접 IF ACK는 별도. R03 후속 후보 3a305ad7 푸시 확인. R03 보고: 요금제 준비 연동 18개·실행 23개 PG 시험, KM-T01 정상 등록과 KM-T05/T10 통과, T02b GAP 유지. 코드 대조: 서버 요금제 projection/출처 및 승인 기록 고정, 가격 변경 시 기존 basis 거절 시험, 제공자 예외 문자열 대신 목표 ID·예외 타입만 기록 및 합성 민감값 예외 시험. UI 코드 미변경, period는 준비 원본에만 보존, 전체 제출값·실제 화면·이미지 참조 정합성 및 reason_code 표시·직접 IF ACK 미완료/미확인. 해당 신규 시험은 R03 보고이며 R01 독립 재현 아님. CD-08 보류; 후속 정확 후보를 로컬/CI에서 재검증.

[R03 고정 후속 증거](https://github.com/ik-e/chaja-you/blob/3a305ad7b7d187e14959af7bcc191520bd2c4c0d/product/lesson-registration/tests/modules/app/KM-T-EVIDENCE.md). 기존 후보의 R01 독립 시험 수치와 신규 후보의 R03 보고를 합산하거나 동일 후보 판정으로 사용하지 않는다. 팀원 추가 작업/권한 변경 없음. 실제 외부 실행 금지 유지.
