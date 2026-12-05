# DB 설계·AI 판단 및 검증 실패 사례 — 2026-12-05

- 기록 ID: R01-DB-DESIGN-VALIDATION-AUDIT-20261205
- 상태: **기록 전용 / 프로젝트 적용 미결정 (RECORD_ONLY, NOT_ADOPTED)**
- 적용 범위: 현재 프로젝트에서 발생한 사례를 보존하되, 향후 개인의 판단·검증 방식 개선에 참고할 수 있음. 현재 팀의 공통 기준·요구사항·물리 설계·구현·TASK·일정에 반영하지 않음.
- 판단 주체 및 맥락: 2026-12-05 멘토링에서 문제를 제기한 멘토, 검증 신뢰성을 재질문하고 기록만 하도록 결정한 R01 사용자, GitHub 기록을 대조해 1차 감사 및 개선 후보를 정리한 AI. 아래 감사 판단은 AI의 분석이며 팀 합의나 사용자에 의한 개별 설계 판단 승인이 아님.
- 사용자 결정: 발견된 오류는 보존할 가치가 있음. 프로젝트 적용 방식은 아직 모르는 상태이므로 기록만 한다. 별도 개선 과제, 설계 채택 또는 실행 승인을 추정하지 않는다.
- 조회 기준: 저장소 main `12171c6b0b1851e2dc125bd0dca6bd88aee07a88`의 과거 설계·검증 문서. 조회 당시의 문서와 시험 결과를 보존하며 이 기록 자체는 새 시험 결과가 아니다.

## 계기와 문제 정의

멘토링 요약본(사용자 제공, `5일 멘토링_transcript 요약본.pdf`, 17쪽)에는 ID·공통 시각 컬럼, 계정/세션 구분, 설정의 필요성, 레슨 저장본 물리 구조, 실제 7개 플랫폼 입력 샘플과 제약, 플랫폼 메타데이터, 자료 및 외부 등록 관계, access_contexts/command_records 필요성, API 및 독립 검증에 관한 지적이 있다(특히 PDF 1~7, 9~11, 14~17쪽). 사용자는 요약에 충분히 표현되지 않았을 수 있는 멘토 발언으로 "계정·레슨·히스토리·플랫폼 4개로 충분할 수도 있다"는 취지를 별도로 전달했다. 이 발언은 사용자 전달 내용이며 원본 녹취에서 직접 확인한 것은 아니다. 4개 테이블이 충분하거나 9개가 잘못됐다는 결론은 아직 없다.

사용자는 이미 독립 설계, 교차 검토, 반례 검증, 구조의 필요성 및 입출력 계약 검증 등을 요청해 왔음에도 근본적 설계 대안과 데이터 검증 부족이 멘토링에서 제기된 점 때문에 AI 검증 방식의 신뢰성과 자신의 판단 기준을 재고하게 되었다. AI의 첫 멘토링 분석도 기존 설계 유지와 보완을 우선하면서 이 문제의 심각성을 축소해 해석했다. 이후 사용자 재질문으로 감사 범위를 판단 과정과 검증 자체로 확대하였다.

## 근거 원장

| ID | 원본 | 확인 내용 |
|---|---|---|
| E01 | [R02 결정 원장](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r02-decision-register.json) | D01 논리/물리 구분, D04-2 자료 테이블 선결정 금지, D06 규칙 설정/코드 후보, D07 준비 영속 저장 필요성 확인, D08 최소 업무 데이터, D10 변경 식별값 최소화, D12 단일 레슨 행과 copies JSONB 채택(그 외 테이블 수 미확정). |
| E02 | [R02 최소성 검토](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/R02-MINIMALITY-REVIEW.md) / [비교 코드](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r02-minimality-replay.js) | 12/10/9 및 조건부 8 관계 후보, 분리/중첩 각각 18/18 및 결함 대안 6/6. 동일 추상 전이, 이상적 직렬 트랜잭션. 실제 PG 및 물리 성능 미검증. |
| E03 | [R01 최소성 판단 원장](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r01-independent-minimality-v01.json) / [288 검사 결과](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r01-independent-minimality-results-v01.json) | 9/10/11 관계 비교는 주로 호환성·참조 구조; 테이블 유지/제거 근거. command_records의 history 통합 가능성을 인식했지만 추가 검증 근거 부재로 유지. 선택 합성·참조 검사로 전역 최소성 미입증. |
| E04 | [PHY01~07 및 PWL01~05](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/R02-PHYSICAL-DESIGN-CRITERIA.md) | 물리 메타데이터, 타입/제약/샘플, 무결성, 변경·부하·대안, 정합성, 실제 시험 분리 기준. 실측 요구는 있었으나 당시 결과는 아님. |
| E05 | [R02 9관계 최종 검토](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/R02-NINE-FINAL-REVIEW.md) / [검증 코드](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r02-nine-validation.js) | 9관계/100컬럼의 당시 후보, 합성 행 19개, 691/691 선택 검사(거부 기대 35개 포함). PHY04~06 PARTIAL, 실제 PG/권한/경합/성능/이관 NOT_RUN. |
| E06 | [플랫폼 조사 그룹 매핑](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r02-platform-field-coverage.json) / [9관계 플랫폼 추적](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r02-nine-platform-trace.json) | 7개 플랫폼, 출처 그룹 243개(중복 포함)의 매핑. 실제 개별 입력 컨트롤·구체 payload·native 규칙 및 실제 지원 검증 미완. |
| E07 | [R01 독립 최종 검증](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/archive/design-history-20261202/independent-detail-design/r01-independent-final-validation-v11.json) | 1286/1286 선택 정적/참조/일부 스키마 검사. 초기 실패 25개는 검사기 조건 결함으로 분류하여 수정; 별도 CLI 재현 미실행. 실제 DB/HTTP/브라우저/외부 서비스 시험 아님. |
| E08 | [통합 종합 검토](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/OVERALL-INTEGRATION-REVIEW-20261202.md) / [API·DATA·TX 검토](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/API-DATA-TX-REVIEW-20261202.md) / [통합 DDL](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql) | 9관계/97컬럼 후보, 정적 검사 20/20, 실제 PG·물리 최소성·제품 수용 미입증. AT07은 JSONB와 부하 실측 요구. |
| E09 | [독립 설계 U01/U02](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/independent-detail-design/r01-independent-purpose-first-v11.json) | 자체 인증 provider가 credential/session을 책임진다는 조건부 논리 구조; 실제 provider 선택·구현 미확정. 외부 인증 access_contexts와 자체 세션은 별개. |
| E10 | [통합 후보 README](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/README.md) / [통합 계약](https://github.com/ik-e/chaja-you/blob/12171c6b0b1851e2dc125bd0dca6bd88aee07a88/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json) | 설계 후보 및 팀 ACK/실제 수용 미완, minimum_proven=false. 기록이 명시한 한계는 유지. |

## 1차 감사 — 판단 오류 및 위험

판정 의미: CONFIRMED_LIMIT은 문서에서 확인한 검토 범위·근거의 제한 또는 판단상 비약; HYPOTHESIS는 원인·과잉 설계에 관한 추가 검증 필요 해석. 어느 것도 테이블 삭제 승인이나 설계 전체 실패 확정이 아니다.

| ID | 기존 판단 또는 검증의 문제 | 근거 | 판정 / 남은 확인 |
|---|---|---|---|
| J01 | 최소성 대안 탐색이 기존 분리 구조의 통합·호환성 대안에 집중. 핵심 업무 영속 데이터만으로 시작하는 다른 모델이 해당 검토에 나타나지 않음. | E02/E03 | CONFIRMED_LIMIT; 전체 이력에서 다른 대안을 검토했는지는 미확인. |
| J02 | 유지안은 의미상 역할을 근거로 남겨 두고 통합안은 추가 안전성 증거를 요구한 사례(command_records). 기존안·대안에 동등한 실증 기준이 적용됐는지 의문. | E03 | CONFIRMED_LIMIT(해당 사례); 기존 제약의 정당성 및 양 대안 실증은 미검증. |
| J03 | 독립 생애주기·책임을 독립 물리 관계의 필요성으로 이어 붙이는 경향. 영속 데이터/임시 런타임/파생값/외부 정본을 다시 구분할 여지. | E01/E03/E08 | HYPOTHESIS; 각각의 무결성·조회·변경 요구로 실제 물리 분리 필요를 검증해야 함. |
| J04 | 대안을 너무 좁게 기술한 사례. materials를 레슨에 포함할 때 bytes 중복 또는 참조 손실이 불가피하다고 볼 수 없으며, 외부 파일 식별자 공유 방식도 가능. | E03 | CONFIRMED_LIMIT(대안 비교의 제한); 실제 파일 참조·권한·삭제 안전성은 미입증. |
| J05 | 자체 인증 provider 미확정 상태에서 issuer/subject 및 인증·재확인 구조까지 상세화. 조건부 설계라는 점은 명시됐지만 현재 범위에 필요한 복잡성인지 확인 부족. | E09/E08 | CONFIRMED_LIMIT(미확정 조건); 과잉 여부 HYPOTHESIS. |
| J06 | 사용자 승인 원칙(D01/D04-2/D07/D08/D10 등)과 후속 물리 결정의 적용 간극 가능성. | E01/E03/E08 | HYPOTHESIS; 사용자 승인 원문·변경 경로와 구체 대안 전수 감사 필요. D12 copies JSONB는 당시 명시 채택 방향, D06 코드/설정 관리 후보도 사실이므로 곧바로 설계 결함으로 판정 금지. |
| V01 | 정적 참조·정의·계약 정합성 중심으로 검사 수가 커짐. 요구사항 타당성, 실제 데이터, 대안 자체의 적절성 시험과 별개. | E07/E08 | CONFIRMED_LIMIT; 실제 요구사항 검증의 전체 범위는 추가 감사 대상. |
| V02 | 최소성 비교는 동일한 추상 모델의 분리·중첩 표현 비교/목록·영향 합성 검사. 전역 최소성, 실제 물리 비용, 전체 업무 타당성 입증 불가. | E02/E03 | CONFIRMED_LIMIT; 기존 문서도 최소성 미입증 명시. |
| V03 | 243개 조사 그룹의 매핑을 개별 실제 입력 데이터의 완전성/타입/조건/변환 및 저장 검증으로 사용할 수 없음. | E05/E06 | CONFIRMED_LIMIT; 실제 플랫폼별 구체 샘플·조건 검증 미완. |
| V04 | PHY04~06 PARTIAL 및 실제 PG/대안 성능 NOT_RUN 상태에서도 후보가 구체화됨. 후보 작성 자체는 허용되지만 필수 검증 미완료 상태에서 다음 단계의 신뢰/채택 경계를 충분히 체감하도록 보고했는지 의문. | E04/E05/E08/E10 | HYPOTHESIS; 이미 승인/제품 적용 HOLD는 명시되어 있었으므로 게이트 위반으로 단정 금지. |
| V05 | 1286/1286 등 선택 검증 수치가 전체 설계 품질이나 실제 검증 강도를 나타내지 않음. AI 보고에서 한계보다 PASS 숫자가 신뢰의 근거처럼 전달될 위험. | E07/E08 | CONFIRMED_LIMIT; 검증 수치 조작을 의미하지 않음. |
| V06 | 초기 검사 실패 25개를 검사기 결함으로 분류해 수정. 작성·검증 모델 분리 외에 검사기/기대 결과의 독립성도 확인해야 함. | E07 | HYPOTHESIS; 수정이 부당했다는 증거 없음, 초기 코드·수정 diff·실제 재실행 감사 미수행. |

## 이후 재사용할 판단 질문 후보 (아직 적용하지 않음)

다음은 이번 사례로부터 도출한 검토 질문이지 신규 팀 규칙이나 자동화 지시가 아니다.

- 가정의 정당성: 원래 사용자 요구인가, 설계 과정에서 AI가 추가한 전제인가? 어떤 근거로 필요하다고 판단했는가?
- 영속성 및 표현 독립성: 프로세스 종료 후 남아야 할 정보인가? 의미상 구분이 물리적 분리를 요구하는가?
- 대안·입증 책임: 기존안과 근본적으로 다른 단순 모델을 함께 비교했는가? 유지·제거·통합 모두 동일한 요구 및 증거 수준으로 평가했는가?
- 실제 데이터: 출처 매핑과 실 입력값·타입·제약·변환·저장/조회 실증을 구별했는가?
- 검증 타당성: 검사한 명제가 주장하려는 결론과 일치하는가? 통과 수보다 무엇을 증명하고 무엇을 증명하지 못하는지 설명할 수 있는가?
- 검증 독립성: 검증 기준·기대 결과·검사기·전제도 검증 가능한가? 작성자와 검토자가 같은 전제를 공유해 오류를 놓칠 가능성이 있는가?
- 적용 경계와 비용: 미검증인 사항을 완료·채택으로 오해시키지 않는가? 복잡성의 가치가 개발·이해·유지 비용을 정당화하는가?

## 미결 및 재검토 조건

- 4개 테이블 모델 및 다른 대안의 실제 요구 충족 여부, 기존 모델의 과잉/누락 여부는 미검증.
- 사용자 승인 원문(당시 명시 경로는 조회 실패), 멘토링 원본 녹취, 전체 커밋 및 검사기 변경 이력은 전수 감사하지 않음. 이번 감사는 문서·코드 읽기이며 테스트 재실행, 실제 PostgreSQL 또는 플랫폼 시험을 수행하지 않음.
- 기존 테스트의 명시적인 통과 범위·한계와 기존 결정 자체를 수정/폐기하지 않음.
- 재사용 또는 프로젝트 적용은 별도 판단이 있을 때만 검토. 그때 원래 맥락, 근거, 현재 적용 적합성을 다시 확인하고 설계/검증의 변경 여부를 결정.
- 이 기록은 개인 학습·회고에 참고 가능한 프로젝트 사례이며, 별도 개인 저장소나 새 기록 체계를 요구하지 않음.
