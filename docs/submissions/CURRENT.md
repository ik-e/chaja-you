# 제출 문서 현재 기준 (2026-12-30)

대시보드 1팀의 각 산출물 행을 공식 제출 상태·Drive PDF 접근 기준으로 삼는다. 이 인덱스는 과거 생성 상태표와 구분되는 **현행 문서 탐색용**이며 별도의 제출 증명·제품 운영 보증이 아니다. PDF 바이너리는 기존 Drive에 한 번만 관리한다.

## Step1·2 — 12/09 제출본

| 대시보드 행 | 산출물 | 검증된 원고 | 상태 |
|---|---|---|---|
| 26 | 기획서 | [12/09 원고](https://github.com/ik-e/chaja-you/blob/10f22968ac903ef39c3927c815bb435d3b06c6f2/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/01-planning.md) | 보완완료 |
| 27 | WBS | [12/09 원고](https://github.com/ik-e/chaja-you/blob/10f22968ac903ef39c3927c815bb435d3b06c6f2/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/02-wbs.md) | 보완완료 |
| 28 | API 설계서 | [12/09 원고](https://github.com/ik-e/chaja-you/blob/10f22968ac903ef39c3927c815bb435d3b06c6f2/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/03-api.md) | 제출완료 |
| 29 | DB 스키마 설계서 | [12/09 원고](https://github.com/ik-e/chaja-you/blob/10f22968ac903ef39c3927c815bb435d3b06c6f2/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/04-db.md) | 제출완료 |

4종 PDF의 Drive SHA-256이 [12/09 제출 영수증](https://github.com/ik-e/chaja-you/blob/2d4a0a7131cb9209df6d04ed388bda36fa6a98de/docs/artifacts/planning/lesson-registration-20261130/R01/submission-review-20261209/submission-delivery-receipt-20261209.json)과 일치한다. 이후 구현 변경을 소급 반영한 문서가 아니며, 제출 상태를 임의 변경하지 않는다.

## Step3·4 — 12/30 최신본

| 대시보드 행 | 산출물 | 검증된 원고 | 상태 |
|---|---|---|---|
| 30 | 단일 에이전트 상태 전이 그래프 설계서 | [제출 원고](https://github.com/ik-e/chaja-you/blob/20ccceeb37893bc415ccce724b99363afc5df13f/docs/step3/revision-20261229/01-agent-design.md) | 제출완료 |
| 31 | 자기 성찰 테스트 결과서 | [제출 원고](https://github.com/ik-e/chaja-you/blob/20ccceeb37893bc415ccce724b99363afc5df13f/docs/step3/revision-20261229/02-reflection-test.md) | 제출완료 |
| 32 | 협업 아키텍처 설계서 | [제출 원고](https://github.com/ik-e/chaja-you/blob/20ccceeb37893bc415ccce724b99363afc5df13f/docs/step4/revision-20261229/01-multi-agent-architecture.md) | 작성중 |
| 33 | AI 보안 가드레일 설계 문서 | [제출 원고](https://github.com/ik-e/chaja-you/blob/20ccceeb37893bc415ccce724b99363afc5df13f/docs/step4/revision-20261229/02-ai-security-guardrails.md) | 작성중 |
| 34 | Auto-Healing 구현 결과서 | [제출 원고](https://github.com/ik-e/chaja-you/blob/20ccceeb37893bc415ccce724b99363afc5df13f/docs/step4/revision-20261229/03-auto-healing-result.md) | 작성중 |

문서 기준 [20ccceeb](https://github.com/ik-e/chaja-you/commit/20ccceeb37893bc415ccce724b99363afc5df13f), 구현 기준 `e0de0c13`. PDF 5종은 기존 대시보드 링크의 Drive 파일에서 최신 버전으로 교체하고 SHA-256 5/5 일치 및 수정일 12/30을 확인했다. 실제 자기성찰 개선율·운영 보안/복구와 실 UI 시연 등 미검증 사항은 각 문서에 구분되어 있다.

## Step5 — 진행 중

| 대시보드 행 | 산출물 | 원격 작업 원고 | 상태 |
|---|---|---|---|
| 35 | 대화형 AI 웹 애플리케이션 | [원격 작업 원고](https://github.com/ik-e/chaja-you/blob/79e1ef60f25cde51180118c9e42b6b5138ddc106/docs/step5/revision-20261229/01-web-application-features.md) | 작성중 |
| 36 | 통합 테스트 결과서 | [원격 작업 원고](https://github.com/ik-e/chaja-you/blob/79e1ef60f25cde51180118c9e42b6b5138ddc106/docs/step5/revision-20261229/02-integration-test-result.md) | 미착수 |
| 37 | 배포 아키텍처 설계도 | [원격 작업 원고](https://github.com/ik-e/chaja-you/blob/79e1ef60f25cde51180118c9e42b6b5138ddc106/docs/step5/revision-20261229/03-deployment-architecture.md) | 미착수 |

원격 문서 브랜치 `r01/step5-doc-sync-20261229`에는 검토 초안이 있으며, 로컬 추가 편집이 진행 중이다. 35~37행의 제출 링크는 아직 확정되지 않았다. 작업 원고를 최종 제출본으로 취급하지 않는다.

## 가이드 및 근거

- [최신 강사 가이드 보존본](https://github.com/ik-e/chaja-you/tree/e76fd914f8eaf67b0a14ffc3c475c6020b5dae12/docs/guidelines/instructor-snapshots/snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc)
- [12/29 AI 시험 원본](https://github.com/ik-e/chaja-you/tree/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229)
- [12/30 Step3/Step4/배포 QA 원본](https://github.com/ik-e/chaja-you/tree/50c779fce8e1d0ddb5141a82674240edf9459c82/docs/submissions/evidence-20261230) — 근거 브랜치 `codex/r01-step3-ab-evidence-20261230`.

## 보관 원칙

- 제출본 변경은 동일 Drive ID의 새 버전 및 날짜로 동기화하고, 기존 제출 상태·피드백을 보존한다.
- 원고는 정본 브랜치, PDF는 대시보드 연결 Drive, 증거는 고정 원본 링크에서 찾는다.
- 이전 산출물과 Git 작업 공간은 역사적 자료로 보존하며 현재 제출물로 연결하지 않는다.
- [기존 생성 상태표](README.md)는 그 생성 기준과 기록 시점을 나타내며 이 현행 인덱스와 혼용하지 않는다.
