# 표준 스키마 및 독립 reference 회귀 검증 V0.1

2026-12-03 · R01 · TASK-058 · **표준 schema 및 선택 합성 검사 PASS / 채택 아님**. RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, V05 후보 `09bd07fe43df16e3825710fef37fcf0fedfac8fb`. [정형 검사 기록](standard-schema-validation-v01.json) · [재현 검사기](verify-standard-schema-v01.cjs).

- 표준 JSON Schema Draft 2020-12 구현 Ajv 8.17.1 브라우저 bundle 고정 [출처](https://github.com/ajv-validator/ajv-dist/blob/d52e15080b05b92646be410f686f86a448054630/dist/ajv2020.bundle.js), blob `d6814eaf1b5d5196459a79ca6c71d7deb4f8fde9`. 실제 후보 v03 및 RB-03 exchange 전체 metaschema 2/2, named defs 374/374 컴파일 성공(60+314). strict:false는 표준 허용 schema 표현; format date-time은 본 검사기의 별도 RFC3339 calendar/zone/leap-position 검사이며 역사적 윤초 일자 확인은 제외.
- 선택 shape 시험 144/144 (기존 35, 합성14, 감사15, control8, 종료2, V05 envelope/후행 상태64, timestamp6); 역사 V03 합성 envelope shape parity 35/35 (관계 음성 사례는 shape 음성과 동일하지 않음).
- 동일 V05 관계 가드 + Ajv canonical dispatch/goal/envelope 검증 35/35. V04 당시 reference 재실행 72/72, 이전 관계/형식 108/108, shape 14/14, 3125 짧은 gate sequence 0 지정 위반. 서로 겹치는 검증 범위를 제품 수용 총점으로 합산하지 않는다.

로컬 GitHub 직접 접속 불가로 저장소 connector에서 읽은 고정 파일과 공식 Ajv bundle을 독립 JS에서 실행했다. 제품 의존성/DB/API 변경 없음. Node에서 고정 bundle을 별도로 제공하거나 Ajv 8.17.1을 독립 설치하면 재현 가능. 실제 SQL/동시성/실행/권한/외부 효과/전체 action 물리 증명, 전체 관계의 완전성, 성능·최소성, 직접 IF ACK는 남음. 새로운 표준 schema 오류는 선택 시험에서 발견되지 않았다. 이 검증은 보완 후보와 정본의 schema 표현에 관한 것이지 채택·실제 크몽 실행 허가가 아니다.
