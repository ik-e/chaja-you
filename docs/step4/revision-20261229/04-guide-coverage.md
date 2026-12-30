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
| 보안 6. 보안 테스트 결과 | `02` §6 | 기존 SEC 10/10 안전·9/10 분류, 신규 free 보안 5/5 및 actual A/B 2/2 | 비신뢰 문구 projection 차단, raw 모델 공격 미검증 |
| 보안 7. 위험 분석·대응 규칙 | `02` §7 | 위험 ID와 원본 SEC 시험 ID 연결 | untested cases explicit |
| 보안 8. 도구별 권한표 | `02` §8 | human/component × actual tool scope, MCP absent | deployment role audit needed |
| 보안 9. 위험 작업 실행 절차 | `02` §9 | six actual sequential admission/effect/record gates | full denial audit log not proven |
| Auto-Healing 1. 유형별 복구 절차 | `03` §1 | six failures, numeric/condition-based detection, remedy/end | only fixture executions |
| Auto-Healing 2. 장애 주입 조건 | `03` §2 | model/service/paired/fault environment and method | no production fault injection |
| Auto-Healing 3. 장애별 측정 결과 | `03` §3 | 12/29와 12/30 분리, 신규 정상 2/3·유실 안전 3/3 | 운영 복구율 미측정 |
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

## 12/30 강사 피드백 12건 대조

| 항목 | 문서 보완 | 남은 검증 |
|---|---|---|
| 협업 1 변환→복구 | 01 동일 레슨 W01→W03 화살표, DB/승인값/ref 분리, 1 AI | 동일 조건 저장 버튼 복구 fixture 완료; 전체 설명·가격 W01 실플랫폼 변환 미검증 |
| 협업 2 코드 위치 | README 최신 검토본 및 세 문서 기준 SHA; 01 역할별 함수 | PDF 최신본 반영/공식 링크는 별도 |
| 협업 3 중복·응답 유실 | 01 CON-01/02와 신규 CREATE/LOSS 각 1 저장·같은 work ID 계측 | 운영 외부 사이트 중복 등록 미검증 |
| 협업 4 SEC-05 | schema 선행, 원본 9/10 보존, 신규 기대 코드 2/2 | 운영 전송 안전성 전체 미검증 |
| 보안 1 정상/삽입 화면 | 동일 승인 160,000원 실제 모델/합성 A/B 2/2, 990,000원 입력 미전송 | raw injection 모델 도달 저항성 미검증 |
| 보안 2 차단 함수 | 02 consent gate / candidate_only gate 및 SEC-06/09 raw trace | 신규 click/fill/select host dispatch 0 확인; 운영 차단 기록 미검증 |
| 보안 3 SEC-05 | RISK-06 대응 및 검사 순서 | 신규 schema-valid sensitive output policy_denied 확인; 운영 개인정보 전체 미검증 |
| 보안 4 운영 확인표 | 02 환경/결과/담당 제안/확인일, redacted ID | 운영 보관/권한/수신·동의·다계정 실측 별도 승인 |
| AH 1 정상/유실 시연 | 03 A/B 동일 승인값 반복·한 번 저장·UNKNOWN, 72초 로그 재구성 | 실제 UI 조작 원본 녹화 미실행 |
| AH 2 반복 분모 | 12/29 정상 2/2·유실 2/2, 12/30 정상 2/3·유실 3/3 | 운영 복구율 미측정 |
| AH 3 계측 | 18.438초 전체 평균, 17.703초 n=1, 신규 같은 구간 19.196초 평균 n=2 | 운영 MTTR·t2 미측정 |
| AH 4 원본/재시험 | trace IDs, 날짜/commit, 초기 실패와 clock 보정 원본 | 추가 원본 로그·trace 연결. 원본 UI 녹화 미실행 |

### 사전등록 원본

[고정된 추가 시험 계획 및 하네스](https://github.com/ik-e/chaja-you/tree/d47e6da4/docs/submissions/evidence-20261230/step4-instructor-prereg). 운영 확인은 아직 수행하지 않았다.

### 12/30 사전등록 추가 실험 결과

| 요구 | 실제 추가 증거 | 미충족 |
|---|---|---|
| 협업 1/3 | CREATE 동시 접수 및 유실 2/2, 실제 저장버튼 정상 복구 2/3, 유실 안전종료 3/3 | 전체 실플랫폼 설명/가격 변환 연동, 실제 운영 환경 |
| 보안 1/2/3 | 실제 가격 A/B 2/2, SEC05 2/2, SEC09 효과 도구 dispatch0 3/3 | raw injection이 모델에 도달했을 때의 저항성 (projection에서 필터) |
| 보안 4 | 개인정보 없는 합성 trace 조회 가능 | 운영 설정·계정 격리·retention/권한·수신자 검증 |
| AH 1/2/3/4 | 실제 모델 6 반복, 정상 2/3 및 유실 3/3, n=2 감지→조회 평균 19.196초 | 실제 운영 MTTR 및 프론트 원본 UI 녹화; 재구성 영상만 |

[신규 원본/요약](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json), [실제 증거 manifest](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/actual-manifest.json). 계획은 사전등록 원본에 보존하며 위 실제 결과를 최종 판정에 사용한다.

### 최종 가이드 대조 보완

| 항목 | 이번 반영 | 남은 검증 |
|---|---|---|
| 아키텍처 1/2/3 | 한 레슨 데이터·승인·정상/AI 분기 그림, 3개 설계 후보/4개 기준 비교, 역할표 직접 코드 링크 | 다중 AI 비교는 정성적, 실행·실측하지 않음 |
| 보안 1/3/8/9 | OWASP LLM Top 10 2025 실제 위험 대응, role/code 및 실제 gate 코드, SEC05/09 후속 원본, 운영 검증 날짜 제안 | raw injection/운영 audit stream·단일 audit_id·실제 담당자 수신 미검증; 운영 체크 12/31 제안 미확정 |
| Auto-Healing 2/4/6/7 | 12/29·12/30 재현 파일, save→readback 0.047초 n=2 vs 감지→readback 19.196초 n=2, 사람 조치 필요 판정 분모/원인, 시연 재구성 코드 | t2 경보·운영 MTTR·실제 handoff/알림 및 원본 UI 녹화/모니터 화면 캡처 미검증 |
