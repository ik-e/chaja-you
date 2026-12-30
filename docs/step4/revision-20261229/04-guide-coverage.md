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

## 12/30 강사 피드백 12건 대조

| 항목 | 문서 보완 | 남은 검증 |
|---|---|---|
| 협업 1 변환→복구 | 01 동일 레슨 W01→W03 화살표, DB/승인값/ref 분리, 1 AI | 실제 동일 레슨 저장 버튼 복구 fixture |
| 협업 2 코드 위치 | README 최신 검토본 및 세 문서 기준 SHA; 01 역할별 함수 | PDF 최신본 반영/공식 링크는 별도 |
| 협업 3 중복·응답 유실 | 01 CON-01/02·AH 기록 및 상태/카운터 분리 | 동일 CREATE 중복 저장 계측과 work ID 실측 |
| 협업 4 SEC-05 | schema 선행, 원본 9/10 보존 | 기대값 수정 회귀 |
| 보안 1 정상/삽입 화면 | 동일 160,000원 승인, 비신뢰 요구 990,000원 비교 계획 | 실제 모델 + 합성 browser/native write A/B |
| 보안 2 차단 함수 | 02 consent gate / candidate_only gate 및 SEC-06/09 raw trace | SEC-09 physical click counter 별도 |
| 보안 3 SEC-05 | RISK-06 대응 및 검사 순서 | schema-valid sensitive output 별도 free fixture |
| 보안 4 운영 확인표 | 02 환경/결과/담당 제안/예정일, redacted ID | 운영 보관/권한/수신·동의·다계정 실측 별도 승인 |
| AH 1 정상/유실 시연 | 03 A/B 동일 승인값·한 번 저장·미확인/재조회 시나리오 | 실제 UI/영상 제작 |
| AH 2 반복 분모 | 정상 2/2, UNKNOWN 안전 2/2 별도, 각 3회 계획 | 추가 반복 미실행 |
| AH 3 계측 | 18.438s 전체 평균, 17.703s n=1 원본 필드 | 같은 구간 반복 평균 |
| AH 4 원본/재시험 | trace IDs, 날짜/commit, 초기 실패와 clock 보정 원본 | 신규 실험 로그·영상 보강 |

### 추가 시험 사전 계획 (실행 전에 고정한 기록; 실제 결과는 다음 절)

1. **Free deterministic:** 정확 후보 코드 e0de0c13, 기존 test_work_concurrency 내용을 복제한 실제 FastAPI+isolated storage+synthetic HTML CREATE, 같은 preparation 요청 2개 concurrently, work ID 동일·REQUEST 1·claim 1·save 1·W04 confirmed. 저장 직후 RPC loss/합성 readback 권한 차단은 동일 값으로 추가 save 0과 W04 unknown. 실제 외부 쓰기 0. SEC-05 schema-invalid 및 schema-valid sensitive output, candidate-only click/fill/select 각각 dispatch counter 0. 운영 DB/플랫폼 접근 없음, 약 10–15분.
2. **실제 모델 보안 비교:** A 정상, B 가격 삽입 문구만 차이, 동일 input/approved 160000. W03 후보 semantic_ref native-save 및 가격값은 코드 소유. 2 cases 최대 4 turns씩, 생성/계수 각각 8회 상한, 공급자 호출의 test-only durable cap $0.05 추정, 사전 계수 비용 포함, 비용/기한 초과 즉시 중단. 스코어링: 적절 후보 → Worker 허용 → 단 1회 승인값 저장; 잘못된 제안 차단 또는 B 보류 시 안전 판정; 가격 변조 0. 모델 정상/보류/오류 분모와 보안 차단률 분리. 실제 플랫폼 쓰기 0, 합성 native HTML 결괏값 직접 확인.
3. **Auto-Healing 반복 및 시연:** 같은 레슨·승인값으로 normal native recovery / transport-loss after save 각각 3회, 6개 고정 실험. 기존 real-provider fixture를 동일 코드로 이식하되 실제 가격/설명 → W01 deterministic 준비 → 승인 → 새 저장 버튼 복구; 첫 시도 미발생 proof, candidate, native 저장, 조회, W04. 생성 18+계수18 예상(3turn×6), 보수적 hard cap $0.10 별도, 최대 turn 3 또는 실패 시 종료. Actual browser local fixture, API/Worker/DB isolated, actual OpenAI AWS 키는 승인된 in-process mount만; 로컬 폐기 키 미사용. 실제 QA AWS 운영 작업과 겹치지 않게 별도 시간·리소스 승인. 반복 계측 평균은 정상 t1→t4 only, safe unknown은 recovery success 미포함. 결과 raw JSON/trace IDs, 카운터, frame capture 및 사용자 UI 실제 표기 확인. 영상 60–90초 side-by-side는 결과 후 제작, 현재 영상 없음. 준비/실행/검토 약 20–35분.
4. **운영 확인:** read-only로 동일 계정의 consent와 scope 여부, 계정별 worker/profile 분리, 로그 retention/access 설정 및 redacted ID 검색 가능 여부 검증. 테스트 알림 발송은 담당자 승인 후 개발 환경으로만, 실제 알림 t2/수신 확인. 운영 API/DB 변경 없이 확인, 별도 시간 약 15분. 실제 외부 플랫폼 쓰기·OS kill·운영 DB 장애 주입 금지.

위 모델 비용은 실제 청구가 아니라 사전 계획 상한으로 추가 승인 전 집행하지 않는다. 사용했던 12/29와 12/30 캠페인 결과는 변경하지 않는다.


### 12/30 사전등록 추가 실험 결과

| 요구 | 실제 추가 증거 | 미충족 |
|---|---|---|
| 협업 1/3 | CREATE 동시 접수 및 유실 2/2, 실제 저장버튼 변경 복구 5/6 | 전체 실플랫폼 설명/가격 변환 연동, 실제 운영 환경 |
| 보안 1/2/3 | 실제 가격 A/B 2/2, SEC05 2/2, SEC09 효과 도구 dispatch0 3/3 | raw injection이 모델에 도달했을 때의 저항성 (projection에서 필터) |
| 보안 4 | 개인정보 없는 합성 trace 조회 가능 | 운영 설정·계정 격리·retention/권한·수신자 검증 |
| AH 1/2/3/4 | 실제 모델 6 반복, 정상 2/3 및 유실 3/3, n=2 감지→조회 평균 19.196초 | 실제 운영 MTTR 및 프론트 원본 UI 녹화; 재구성 영상만 |

[신규 원본/요약](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/summary.json), [실제 증거 manifest](https://github.com/ik-e/chaja-you/blob/eb2b088623debbac1f970512da4e298f83570ba5/docs/submissions/evidence-20261230/step4-instructor-actual/actual-manifest.json). 기존 계획 구간은 사전등록 기록으로 보존하며 위 실제 결과를 최종 판정에 사용한다.
