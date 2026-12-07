# 평가 산출물

작업 담당자가 평가 대상과 실행 경로, 검사별 판정·근거를 JSON으로 저장한다. 새 평가에는 가능한 경우 `task_ref`와 `traceability`를 두어 TASK·Intent·Design Hypothesis·Requirement를 연결한다.

현행 서비스 가치·품질 기준과 판정 원칙은 [EVAL](../../../EVAL.md)을 먼저 확인한다. 평가 계획, 부분 모의 시험, 실제 사용자 가치 실측 및 전체 제품 수용을 구분한다. 이전 APP-A/C 평가 사례와 기록은 당시 이력이며 새 서비스의 합격선이 아니다. 실제 근거는 [검토 화면](../../review/README.md) 및 [CURRENT](../../../CURRENT.md#현행-작업-참조)를 확인한다.

[평가 템플릿](template.json) · [AI 산출물 목차](../README.md)

## 독립 검증 결과 (선택 경로)

[독립 검증 운영 경로](../../development/INDEPENDENT-VERIFICATION.md)를 사용한 결과는 기존 기준 평가와 구분한다. 대상/버전·기준 출처·판정/근거·개선 제안과 함께 실제 검증 환경(environment: 세션, 최초/자동 주입 및 참조 정보, 자료 분리, 파일/도구 접근, Hook·샌드박스 적용 및 관측 근거, 한계)을 원본에 보존한다. 대상 판정과 컨텍스트 독립성 확인을 구분하며 미적용과 미확인, 설정과 관측, 자체 보고와 실행 증거를 혼동하지 않는다. 미실행 또는 증거 미확보 시험을 pass로 기록하지 않는다. 탐색적 결과는 이 디렉터리의 independent/ 하위에 기존 일반 JSON 문서 형식(kind: document, subtype: independent_verification)으로 보존한다. 기존 평가 사례에 속하는 실행만 기존 run/evaluation 계약으로 연결하며, 탐색적 결과를 공식 평가 집계나 TASK 완료로 자동 승격하지 않는다. EVAL은 일반 평가의 진입점이지 독립 검증자의 자동 입력이 아니다.
