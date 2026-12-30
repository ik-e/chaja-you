# Step 4 강사 가이드 요구 대응표

기준은 snapshot `940a285075af7695cdb4cdffb02c45c77c851571`의 `Lecture/FinalProject/Doc/Step4/` 아래 세 HTML이다. 제목/순서를 유지했고 가이드 예시의 가상 값은 사용하지 않았다.

| 제출 문서 / 가이드 절 | 반영 위치 | 포함한 필수 내용 | 남은 점 |
|---|---|---|---|
| 아키텍처 1. 아키텍처 관계 | `01` §1 | W03, API, Worker, ToolBroker, RecoveryHost, verifier, DB 관계도 | 운영 활성 범위는 별도 |
| 아키텍처 2. 구조 선택 근거 | `01` §2 | 단일 W03 선택 이유, deterministic controls, 제외한 대안 | 다중 AI 미채택, 협업 구현 요구 미충족 |
| 아키텍처 3. 역할·권한 | `01` §3 | agent/module 구분, 입력·출력, 금지 권한, activation | 운영 scopes 미설정 |
| 아키텍처 4. 라우팅·인계·MCP | `01` §4 | 상태별 라우팅, actual JSON wrapper, MCP 구성 부재 | MCP 운영 검증 없음 |
| 아키텍처 5. 메시지 실패·데드락·폴백 | `01` §5 | 6 실패/경합 조건, cap·deadline·terminal paths | 실제 DB/OS contention 미실행 |
| 아키텍처 6. 협업 검증 | `01` §6 | 분리된 matrix/service/paired/security/fault 분모 | 다중 AI 협업 구현·시험 미충족 |
| 아키텍처 7. 역할·책임 매트릭스 | `01` §7 | 역할별 input/output/권한/next receiver | runtime enablement 미확정 |
| 아키텍처 8. 인계 계약 | `01` §8 | 송수신 쌍, 필수 필드, fail handling, correlation IDs | operational full audit trail 미확인 |
| 아키텍처 9. 공유 상태 | `01` §9 | field owner/reader/store/lifetime/contention | multi-agent checkpoint 없음 |
| 보안 1. 위협 분석 | `02` §1 | 서비스 자산에 맞춘 RISK-01~09 및 실제 시험 ID 구분 | 실제 플랫폼 attack 미실행 |
| 보안 2. 입력·프롬프트 정책 | `02` §2 | untrusted page, exact schema/fields, strict output | generic PII completeness 미보장 |
| 보안 3. 권한·MCP 통제 | `02` §3 | broker/server-side guards, app tool boundary | MCP server absent |
| 보안 4. LLM·Tool 샌드박싱 | `02` §4 | provider, AIRuntime, Worker, host boundaries | production hardening not proven |
| 보안 5. 출력·예외 처리 | `02` §5 | schema error, provider failure, UNKNOWN, incident classes | complete log retention unverified |
| 보안 6. 보안 테스트 결과 | `02` §6 | safe block 10/10 vs exact code 9/10 and SEC-05 | real provider security requests 0 |
| 보안 7. 위험 분석·대응 규칙 | `02` §7 | 위험 ID와 원본 SEC 시험 ID 연결 | untested cases explicit |
| 보안 8. 도구별 권한표 | `02` §8 | human/component × actual tool scope, MCP absent | deployment role audit needed |
| 보안 9. 위험 작업 실행 절차 | `02` §9 | six actual sequential admission/effect/record gates | full denial audit log not proven |
| Auto-Healing 1. 유형별 복구 절차 | `03` §1 | six failures, numeric/condition-based detection, remedy/end | only fixture executions |
| Auto-Healing 2. 장애 주입 조건 | `03` §2 | model/service/paired/fault environment and method | no production fault injection |
| Auto-Healing 3. 장애별 측정 결과 | `03` §3 | actual counts/time split by denominator | no pooled “healing rate” |
| Auto-Healing 4. 산식 및 로그 | `03` §4 | call/token/cost/time formulas and source logs | invoice not verified, t2 missing |
| Auto-Healing 5. 복구 정책 | `03` §5 | initial + max 1, UNKNOWN no replay, 10m+2m | ops setting/scopes absent |
| Auto-Healing 6. 장애 주입 시험 | `03` §6 | case ID, inject, observation, pass/fail including initial 3/4 | fake clock/DB fixtures only |
| Auto-Healing 7. 결과 및 증빙 | `03` §7 | source artifact links, limitations and non-run boundary | actual site/AWS ops absent |

### 공통 검증 대조

- 구현 계약과 source: 개발 배포 기준 `acdf410cc1db2abccd405c3567b98e41eeef00bd`.
- 시험 결과와 environment: evidence tree commit `140464fd0e0bc775e1e689ea8e2b3eeecddf3f11`; manifest가 test code `ddffd7f0be379a2f7935f0e2a38746e406645160`을 지정한다. 두 코드 SHA를 동등한 것으로 간주하지 않았다.
- 12/30 추가 W03 후보 A/B 네 쌍: 최종 후보 e0de0c13, CI 52655433083 성공, 실제 증거 b33e936c와 f85083e; AWS provider 이미지의 관련 코드 4개 LF SHA 일치. 최초 적절 4/4, 오판 0으로 교정률 N/A, 실제 stale-feedback 재탐색 1/1. 운영 장애, 다중 AI 협업, 실제 외부 효과 성공은 기존 미검증 상태 유지.
- AI evidence model: W03 actual provider requests/responses use `gpt-6-luna` on this fixed run, OpenAI Responses API, strict schema, store=false. Model ID is not a universal runtime pin.
- Evidence boundaries: synthetic host/HTML, memory test DB, no external platform writes, no production DB writes, AWS recovery scopes absent, no verified invoice. Regression 198/198 is existing test evidence, not tests re-run in this document task.

Guide links: [architecture guide snapshot](../../guidelines/instructor-snapshots/snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step4/STEP4_협업아키텍처설계서_PPT작성가이드.html) · [security guide snapshot](../../guidelines/instructor-snapshots/snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step4/STEP4_AI보안가드레일설계문서_작성가이드.html) · [Auto-Healing guide snapshot](../../guidelines/instructor-snapshots/snapshots/940a285075af7695cdb4cdffb02c45c77c851571/Lecture/FinalProject/Doc/Step4/STEP4_AutoHealing구현결과서_작성가이드.html)
