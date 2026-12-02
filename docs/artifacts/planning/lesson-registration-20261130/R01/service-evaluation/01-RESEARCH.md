# 01 · 평가 근거 조사

- 상태: **v0.1 검토 후보 · R01 승인 전**
- 정본: [research.json](research.json) · TASK-058 · 2026-11-30
- 이 문서는 위 JSON에서 작성한 사람 검토용 투영이며 승인·실측·구현 지시가 아니다.

2026-11-30 공개 공식 페이지/연구기관 원문 페이지 조회; ISO는 초록, HEART는 공개 초록, 나머지는 관련 공개 본문. 출처를 해석하여 적용·제외를 기록. 실제 차자유 수요/성능 실증 아님.

## 내부 근거

| ID | 자료 | 활용·한계 |
| --- | --- | --- |
| SRC-01 | [기획 V1.2 §§2–7,9–12](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/planning/lesson-registration-20261123/proposal-v1.2.json) | 현재 단계의 기획 설계 입력; 후속 D01~06 우선. P01~03/C01~03, F01~29/E01~05, 가치/비교/가설. |
| SRC-02 | [R02 실제 사용자 업무 조사](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/members/R02/workspace/2026-11-23_lesson-pain-priority.md) | 직접 사용자 1명, 동료 2명의 간접 진술; 크몽 최초 1~2시간·반려 5~10분·뮬 2~3분은 회상 추정. 3개 플랫폼 20~30분은 희망, 실측/목표 확정 아님. |
| SRC-03 | [TASK-031 및 R03 비교 설계](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/members/R03/workspace/2026-11-23_lesson-requirements-validation.md) | 직접/범용 AI/전용 서비스 동일 입력·시작·종료 비교, 안전 보류 구분. |
| SRC-04 | [TASK-047 설계 추적 검증](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/tasks/TASK-047.json) | 추적 및 결함 주입 재사용; 제품 실행/가치 검증과 독립. |
| SRC-05 | [공통 설계 변경 후보 D/I/IF](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/planning/lesson-registration-20261130/R01/integrated-design.json) | 회의 결정 D01~06, 7개 플랫폼/크몽 mock 목표, I01~16 공동 확인 후보; 신규 세부 정책·용어는 잠정. |
| SRC-06 | [기존 수용시험 GATE 22개 및 FINAL AT-07~10](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/design/lesson-registration-20261124/common-integration-v1.json) | 기존 시험 ID와 실행 종류 재사용; T5-08 실제 모델 필요, AT-09 동일 업무 비교; 이번 재실행 없음. |
| SRC-07 | [TASK-058 및 활성 Phase](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/tasks/TASK-058.json) | R01 공통/통합 검증; 기존 담당자 소유 유지. 평가 작업은 독립 설계 후보. |
| SRC-08 | [PHASE-20261130-01](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/human/phase-intents/PHASE-20261130-01.md) | 12/2 구현 필수 설계 검토, 12/3 승인 구간 mock 재개 별도. 실제 외부 접근/인증/쓰기 금지, P2 비활성. |
| SRC-09 | [장기 의도 INTENT-DESIGN-003](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/human/INTENT.md) | 타깃→문제→원인→피처→가치·BM; 하위 반증의 상위 환류. |
| SRC-10 | [제출 원장](https://github.com/ik-e/chaja-you/blob/c6ee49eed55f3c4f26253b9082465a3ffb33295f/docs/artifacts/planning/lesson-registration-20261126/submission-review-source.json) | 2트랙 근거 참조 후보. 제출 또는 시연 승인 아님. |

## 외부 근거

| ID | 출처 | 핵심 원칙 | 적용 | 제외·한계 |
| --- | --- | --- | --- | --- |
| EXT-01 | [Rodden, Hutchinson, Fu (CHI 2010), HEART](https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/) | 제품 목표를 관찰 지표에 연결하는 사용자 중심 평가 | 가치→신호→지표; 만족/이용/과제 성공을 목적별 선택 | 대규모 이용률을 초기 소표본의 성공 기준으로 강제하지 않음. 이 자료는 논문 공개 초록 확인. |
| EXT-02 | [ISO 9241-11:2018](https://www.iso.org/standard/63500.html) | 사용 맥락에서 사용성 결과를 평가하는 틀 | 정확한 목표 달성, 부담·시간, 만족/이해를 함께 확인 | 공개 초록 확인; 특정 평가 방법·인증/표준 준수 주장 금지. |
| EXT-03 | [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html) | 제품 품질 특성의 요구·측정·수용 기준 | 기능·신뢰성·보안·유지보수 등 제품 품질을 가치와 별도 평가 | 공개 초록 확인; 9개 특성의 전체 조문이나 완전 매핑 미검증. |
| EXT-04 | [ISO/IEC 25019:2023](https://www.iso.org/standard/78177.html) | 품질-in-use는 특정 사용 맥락을 전제로 함 | 강사 업무 상황과 플랫폼, 최초/반복 조건 분리 | 공개 초록 확인; ISO 적합성 평가 아님. |
| EXT-05 | [HM Treasury, Magenta Book (2026 갱신)](https://www.gov.uk/government/publications/the-magenta-book/magenta-book-central-government-guidance-on-evaluation-html) | 과정·영향·비용 대비 효과 및 변화 이론; 대안 설명과 교차 근거 | 사용자 가치 가설, 반증, 정량/정성 상충, 비교군, 인과 주장 범위 | 공공정책 평가 원리를 제품에 맞게 축소 적용. 소표본 실험으로 모집 증가 인과 주장 금지. |
| EXT-06 | [GOV.UK Service Standard point 10](https://www.gov.uk/service-manual/service-standard/point-10-define-success-publish-performance-data) | 성공 정의, 사용자 조사와 성과 자료 결합, 지표 반복 개선 | 기준을 개발 전 정의하고 운영 결과로 개선 | 공공 서비스 의무 KPI 공개 규정 자체는 차자유에 적용하지 않음. |
| EXT-07 | [GOV.UK How to set performance metrics](https://www.gov.uk/service-manual/measuring-success/how-to-set-performance-metrics-for-your-service) | 서비스 목적→가설→지표→자료→해석→개선 | 지표별 데이터 출처/기준선/판정/운영 대응 | 고정 대시보드 개발이나 일률적 지표 강제 없음. |
| EXT-08 | [Google SRE Workbook: Implementing SLOs](https://sre.google/workbook/implementing-slos/) | SLI·SLO·오류 예산 및 승인된 대응 정책 | 운영 지표의 분모/기간/목표/책임, 목표 미달 대응 | 보안·승인 위반에는 오류 예산 없음; 실측 전 SLO/기간/허용량 미확정. |
| EXT-09 | [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/) | 영향과 시간창에 따른 알림, 저빈도 서비스 고려 | 즉시 위험 알림과 추세 조사 분리; 표본과 관측 가능성 고려 | 대규모 서비스의 숫자·burn rate를 그대로 적용하지 않음. |
| EXT-10 | [NIST AI RMF 1.0 / Measure](https://airc.nist.gov/airmf-resources/playbook/measure/) | AI 측정·감사·인간 감독·위험 평가 | 사실 임의 변경/모델 변경, 사람 감독·권한·증거 확인 | 법적 인증/규제 준수 주장 아님; 실제 provider 시험은 별도 승인. |
| EXT-11 | [NIST AI RMF 1.0 / Manage](https://airc.nist.gov/airmf-resources/playbook/manage/) | 배포 후 위험 모니터링, 대응·복구·변경 관리 | 기준 위반 격리·근거 보존·복구 검증 | 모니터링은 내부 서비스 신호만; 외부 계정 상시 접근을 의미하지 않음. |
| EXT-12 | [CDC Program Evaluation Framework (2024)](https://www.cdc.gov/evaluation/php/evaluation-framework/index.html) | 맥락, 평가 질문, 신뢰 가능한 근거, 결론, 개선; 엄밀성·독립성·윤리 | 정성 코딩 기준, 평가자 독립 검토 및 반대 근거, 근거 수준 | 공중보건 특화 절차 전체 채택 아님. |

## 남은 근거

- 외부 방법론은 평가 설계를 지지하며 차자유의 효과나 적정 SLO/가격을 입증하지 않는다.
- 실제 타깃 사용자 인터뷰와 업무 실측, 비교 대안별 실제 환경은 별도.
- 정성 평가의 코드북/질문은 파일 protocol에 정의하고 pilot 결과로 개정.
