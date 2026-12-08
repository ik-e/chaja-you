# 기존 설계 + 재설계 통합 (R01, 격리 후보)

## 작업 기준 변경 (2026-12-08, 사용자 승인)
개별 발견 사항에 대한 패치 우선 접근을 중단한다. 전체 서비스 동작과 변경 영향 범위를 먼저 닫고, 기존 설계의 충분한 부분을 유지한 단일 통합 기준을 구성한다. 검증은 작성한 계약의 자기 일관성뿐 아니라 기존 사용자 시나리오·요구·불변 조건 및 독립 반례에서 출발한다.

## 고정 기준
- main: 0e3439b453241360a8516194bb6888f1f00f8054
- 기존 상세 계약 RB03: d81081486b7f14b277c367d5b1fdac882022b247
- 재설계: ef66e77ba8a3834793092a747cdff7a187a95605
- 기존 구현 후보: 153db7c1e26e49228531491ad189c858dfbb1eb8
- 이번 접근 변경 직전 후보: f523a78e858fb35e6ad0c5f539f485b03865cd29

## 현재 사용 구분
- coverage-inventory.json: 전체 원본 목록과 직접 참조 검증. 의미적 완결성 아님.
- integration-policy-v01.json: 사용자 SI-01/SI-02 및 공통 PG14 기준과 R05 처분 근거.
- effective-policy-v01.json, request-route-crosswalk-v01.json, responsibility-crosswalk-v01.json: 대조 자료.
- acceptance-contract-v01.json, auth-transfer-disposal-contract-v01.json, id-record-guard-contract-v01.json, integrated-schema-v01/v02.json, io-binding-v01/v02.json: 이전 부분 보완 후보. 단일 채택 정본이 아니며 참조 자료로 동결. 특히 기존 per-kind 멱등 키 변경은 자동 채택하지 않는다.
- validation-reference-v01.json, policy-counterexamples-v01.json, validation-acceptance-auth-v01.json: 실제 수행한 제한 검증의 근거. 공식 JSON Schema, PG14, 제품/브라우저 검증은 미실행.

## 순서와 종료 조건
1. 변경 범위: 사용자 방향, 유지할 기존 보호 조건, 물리 구조/구현 후보를 구분. 선택적 변경은 명확한 필요와 근거 없으면 기존 유지.
2. 전체 동작: 349 actions, 176 flows, 99 legacy work, 39 Q/55 W/257 branches를 대상으로 각 의미의 유지/변경/신규/HOLD/제외/미확인 처분을 작성. 직접 연결 220개도 효과 일치 증명은 아니며 나머지 129개를 폐기하지 않는다. 기존 41 불변조건, 62 전이와 오류 정책 누락 검사. 모든 의미적 공백에 처분 또는 차단 근거 필요.
3. 영향 범위: 변경 정책 → 동작/상태/권한/증거/입출력 → 기존 API/DB/구현 영향. 모든 관련 행위에 공통 조건 적용. 세부 필드 및 새 테이블은 이 이후 도출.
4. 단일 기준: 기존 의미·경로 재사용 우선. 통합 정본에서 모든 참조 일원화; 이전 후보는 이력으로만 유지. 팀 채택 및 실제 활성화는 별도.
5. 검증: 사용자 요구에서 도출한 독립 시나리오, 미변경 기능 회귀 및 변경 반례, 공식 스키마, 공통 PG14/locked dependency, 실제 허용된 MOCK 실행. 미실행은 미실행으로 기록. 모듈 소비자/제공자 ACK 필요 부분은 직접 합의.
6. 이후 기존 구현 비교 및 최소 수정. main, 원본 및 제품은 현 단계에서 변경하지 않는다.

## 활성 제한
기존 HOLD, 외부 실제 실행/자동 모니터링 제한 유지. 설계 통합 브랜치에서 작업하고 제품/팀 기준은 채택 전 변경하지 않는다.
