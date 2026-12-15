# V10 통합 DB 검토 후보 — 2026-12-16

4개 테이블·32개 컬럼(계정 6, 레슨 10, 플랫폼 8, 로그 8). settings 제거, 외부 인증은 작업 중 임시 사용 후 폐기. Lesson V09 유지. operations 상세는 API 설계 이후, 기존 SQL 잠정 보존. Reference V06.2는 7개 부분 후보(탈잉 클래스명만), 51 INPUT, 56 actions. 전체 CRUD/실제 실행 허용 아님.

## 레슨-레퍼런스 변환 검증

- 기존 185개 의미 규칙 검토 후 프람피 신규 P18 11개/인라인 P19.4 3개 원자 입력 규칙 추가: 199개, INPUT locator 연결 44→51. 148개 미연결/범위 HOLD.
- 공개 링크와 소유 파일 분리, 크몽 관측된 fixed false 토글, 프람피 FAQ source ID 차이, 공지/공유 프로필, 가격 단위·인당/그룹·세금 의미 및 반복 행 결합 검토.
- V09 source path 해석/51 input one-to-one 및 경계 fixtures 통과. 실행 결과는 conversion-validation-20261216.json, 재현 스크립트 verify-conversion.mjs. 이 스크립트는 review fixture이며 실제 adapter/DB/브라우저/CI 검증 아님. 전체 운영 규격, 실제 외부 효과 및 대상 식별, 반복 scope, 별도 일정 범위, 표준 스키마/DB, 독립 검증과 API/writer는 남음.

Reference 근거: ../reference-v05-six-platform-review/v06.2-source-recheck/source-recheck.json. V09/V06.1/V06.2 및 이전 통합 후보 이력 보존. 실제 배포·병합·DB migration 없음.

## 계정·레슨·플랫폼 통합 상세 검토

[물리 및 JSONB 상세](core-design-review-20261216.md), [정적 검사](core-static-validation-20261216.json). 4/32 유지. 실제 엔진 검증은 별도 증거 확인 전까지 보류. operations 상세는 API 이후.

## Reference V06.3 조건·결과 검토

[설계/검증](../reference-v05-six-platform-review/v06.3-condition-review/README.md) · [근거 및 검사](../reference-v05-six-platform-review/v06.3-condition-review/semantic-validation.json). 선택 op(수량 조건 lt/gte, 변화 delta) 하나 보완. 51 INPUT/199 규칙/51 binding 유지, 무조건 크몽 로고 CLICK 보류(55 actions). V09 및 물리 DDL 변경 없음. 실제 행 scope/alert/쓰기·결과/접근 조건 전체 검증은 남음. 기존 core 검증 결과는 당시 V06.2 기준; 표준 엔진 및 PG 미실행.


## Core design freeze — 2026-12-16

R01 approved the current V10 core baseline. See [freeze record](freeze-20261216.json). Accounts, lessons and platforms are frozen at the verified baseline; operations remains provisional pending API design. Reference candidate completeness and execution admission are separate. No main merge is implied.
