# R03 TASK-072 v0.8 — 8개 기준 독립 설계 검증 보고서

- 검토일: 2026-12-18
- 담당: R03
- 대상: 플랫폼 Reference 모니터링·변경 감지·AI 판단·저장·복구·장애 관리·R04/R05 연계
- 검증 유형: **저장소 문서 및 코드 경로의 정적 독립 검토**. 이 보고서를 위한 원본 Python 테스트 재실행, 실제 PostgreSQL·API·플랫폼·LLM 실행은 하지 않았다.
- 종합: **조건부 PASS(정적 설계)** / **실행·통합 검증 HOLD**. 설계상 보완 후보 1건(F01), 계약·환경 확인 필요 2건(F02~F03), 실행 검증 공백 4건(H01~H04).

## 1. 검증 기준별 결과

| # | 검증 기준 | 판정 | 확인한 근거·한계 |
|---|---|---|---|
| 1 | 기존 요구사항·공통 정책 | PASS(설계) | 7개 플랫폼 read-only 관측, 매일 00:00 정기 run, 검증 후 신규 버전 INSERT, 이전 pages 복사 복구, 양쪽 실패 시 incident·운영자 알림·전문 AI 제안. 실제 플랫폼 운영 미확인 |
| 2 | 내부 처리 흐름·상태 전이 | 조건부 PASS | MV-01~35 전이 원장, MV-17 저장 확인과 MV-35 incident 종료 분리, MV-34 근거 부족 시 OPEN 유지. **F01** 결과 필드 경로별 불일치 가능 |
| 3 | 모듈 간 기능·입출력 | 조건부 PASS | R03 O2/O3/O4/O6, R05 실패 피드백 I2, R04/R05 incident 조회·사용 직전 버전 재확인 정의. **F02** API/전달·권한·operations 매핑의 물리 계약 미확정 |
| 4 | DB V11·플랫폼 Reference | 조건부 PASS | V11 정확한 homepage_url 그룹, reference.version 유일성, 최대 버전 사용, 기존 행 보존, 복구 신규 INSERT와 일치. 일부 플랫폼 필수 신호·프람피 FAQ DOM 근거 미완료 |
| 5 | AI 적절성·결과 검증 | 조건부 PASS | MA-MAP/REQ/CLS는 제안만; 근거 ID·유일성·V11 값 검증 후 코드 반영, UNKNOWN HOLD. 전문 AI 도구 실행 0개, R05 관문 적용. 실제 모델 B1-A 평가 HOLD |
| 6 | 정상·실패·부분 성공·불명확 | 조건부 PASS | NO_CHANGE, PARTIAL/UNKNOWN, STALE_BASE, SAVE_FAILED/UNKNOWN, RESTORED, BOTH_FAILED, MV-34/35 정의. F01로 외부 결과 필드 명료성 보완 필요 |
| 7 | 승인·인증·권한·보안 | 조건부 PASS | 허용 origin·승인 계정·읽기 전용 관측, CAPTCHA 우회 금지, AI DB/Tool 실행 금지, 마스킹·세션 비전송 원칙. **F03** 실제 저장 권한 및 로그/모델 입력 경계 실행 검증 미완료 |
| 8 | 기존 검증 방법·결과 타당성 | 부분 PASS / 실행 HOLD | v0.8 설계서의 31/31 전이, 10/10 V11 표현, 8/8 PG 저장, 5/5 재시작, 13/13 A안 시험 기록과 관련 시험 파일 확인. 이번 검토에서 독립 재실행하지 않았고 v0.7 통합 모의 18/18은 v0.8 전체 통합 증거가 아님 |

**PASS(설계)**는 명시적 설계 근거와 DB V11 정책의 문서상 정합성을 뜻하며 실제 시스템 동작 보증이 아니다. **조건부 PASS**는 검증 범위의 공백 또는 보완 후보가 남았음을 뜻한다.

## 2. 근거 문서

- [R03 v0.8 통합 설계](./TASK-072_reference-monitoring-integrated-design-v0.8-20261218.md): 1칸 범위, 3~6칸 AI·Tool·기록, 8~9칸 전이·종료, 12~13칸 계약·미확정.
- [R03 모듈 계약](./TASK-072_R03-module-contract-summary-20261218.md): 0.1절 R01 회신, 2절 입출력, 2.4절 R05 실패 피드백, 3~5절 요청·오류·미확정.
- [V11 저장·사용·복구](./TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md): 최신 버전, advisory lock, 저장 불명, 복구, 통지.
- [MV 전이 원장](./TASK-072_v0.8-save-restore-transition-ledger-20261218.md) 및 [원본 합성 시험](./TASK-072_v0.8-save-restore-transition-tests-20261218.py).
- [A안 AI 판단](./TASK-072_AI-judgment-scope-expansion-A-v0.8-draft-20261217.md), [전문 AI 대체 경로 제안](./TASK-072_specialist-ai-alternative-path-proposal-20261218.md).
- [기존 R03/R04/R05 통합 모의 보고](./TASK-072_reference-handoff-integration-report-v0.1-20261217.md): **v0.7 기반**, 18/18은 문서에 기록된 당시 결과.
- R01 DB V11 (검토 기준 브랜치 `r01/db-reference-minimal-20261216`): `docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/db-integration-20261212/db-review-v11/{schema.sql,json-values.schema.json,integrity-rules-20261217.md}`.
- R05 설계(검토 기준 브랜치 `r05/design-20261216`): `docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md`.
- [선행 MV-34 부분 검증](./TASK-072_MV34-independent-verification-20261218.md): 독립 실행 증빙 없는 반례는 코드 경로 검토로 구분.

## 3. 확인된 보완 후보와 계약 공백

### F01 — MV-34의 `final` 결과값 경로별 불일치 가능 (R03, 보완 후보)

원본 합성 실행기 `route(run, "SCOPED_RUN")`의 정상 해소 분기는 MV-35, `incident_open=False`, `final="INCIDENT_CLOSED_NO_SAVE"`를 설정한다. 반면 미해소 분기는 MV-34를 추가하고 MR로 이동하지만 `final`을 직접 설정하지 않는다. 직접 진입 시 `None`, 이전 MI 경유 시 선행 상태가 남을 수 있다. **incident를 잘못 닫는 오류로 판정하지 않음.** 외부 소비자가 `final`만 보는 경우 재개 불가 결과가 불명확해질 수 있으므로 반환 계약과 회귀 시험을 보완한다.

### F02 — incident 조회·통지·INSERT 권한·operations 매핑의 물리 계약 미확정 (R01/R03/R05, 통합 HOLD)

R03 논리 계약은 시점·필드·실패 시 보류를 정의하지만 실제 API 명세, 전달 보장·중복 처리, 권한 주체 등록, 기록 저장 구조는 R01 통합 확인이 남아 있다. 정의 부족을 곧바로 실행 결함으로 단정하지 않는다.

### F03 — 보안 가드레일의 실제 강제 검증 공백 (R01/R03, 실행 HOLD)

허용 origin, read-only, 인증정보·세션 비전송, AI 직접 Tool 금지는 설계에 있다. 실제 서비스 계정의 최소 INSERT 권한, 로그·AI 요청 마스킹, 오류 상황의 정보 유출 방지는 실행 검증이 필요하다. **확인된 유출이나 권한 위반이 아니다.**

## 4. 실행 검증 HOLD 목록

| ID | 독립 또는 통합 후속 작업 | 완료 증거 |
|---|---|---|
| H01 | 원본 MV 전이 시험 재실행, `SCOPED_RUN` 직접 시작과 MI 경유 시 `final`·incident 비교 | 실행 명령, 종료 코드, stdout, 기대/실제 |
| H02 | MA-REQ/CLS 실제 모델 정확도·오판정·HOLD·비용·지연(B0/B1/B1-A) 평가 | 모델/프롬프트 버전, 데이터셋, 재현 가능한 평가 결과 |
| H03 | 운영 DB·API의 저장/복구, 열린 incident 조회, 통지, 최소 권한, operations 기록 | API 계약·DB 로그·통합 시험 |
| H04 | 플랫폼별 최신 DOM·필수 신호·프람피 FAQ 저장/삭제 등 Reference 근거 보강 | 관측 시각·URL·증거 ID·검증 상태 |

## 5. 결론과 변경 범위

- **정적 설계 조건부 통과**: 버전·복구·장애 중단·AI 역할 분리·보안 제한의 핵심 정책은 검토한 문서에서 대체로 일치한다.
- **실제 통합 완료 아님**: F01 결과 계약 보완과 F02/F03 물리 계약·권한 검증, H01~H04 실행 증거 확보가 필요하다.
- 기존 v0.8 설계·테스트·DB 스키마는 이 보고서 작성으로 수정하지 않는다.
- 본 문서의 PASS/조건부 PASS는 **이번에 독립 실행한 테스트 통과 건수**가 아니다.
