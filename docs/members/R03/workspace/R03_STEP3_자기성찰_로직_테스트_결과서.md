# 찾아YOU — 자기 성찰 로직 테스트 결과서

| 구분 | 내용 |
|---|---|
| 산출물 | STEP 3 · DLV-06 (강사 주요 산출물 문서 06) |
| 담당 | R03 최두나 |
| 작성일 | 2026-12-22 (KST) |
| 문서 버전 | v0.2 · 8개 보완 사항 반영 및 재검증본 |
| 상태 | 기존 구현의 평가·안전 종료·결정적 코드 보정 증빙 확인 / A NOT_RUN / B NOT_APPLICABLE (피드백 보정 NOT_IMPLEMENTED) |
| 작성 기준 | 강사 가이드 22쪽, R01 12/21 STEP3 개정안, R03 상태 전이 그래프 설계서 v0.2 |
| 고정 리비전 | 구현/CI `20fa422970d09ca40ee773d2ce573ba8ac91a376`; R01 개정안 `7066f9ae8488c5417a0f2874b8ac464cff688c62` |
| 정본 | OpenAPI 17.5, DB V12, FILE-01, Operations V03/Registry V02, AI-RUNTIME-CONTRACTS/GUARDRAILS-V01 |
| 증빙 | main GitHub Actions run 50928439143 / job 157214385510; TASK-072 논리 검증은 별도 이력 |

**판정 요약:** 고정 커밋에서 기존 AI 런타임 29개 및 변환 엔진 32개, 총 61개 pytest 항목이 통과한 CI 실행을 확인하였다. 이는 FakeProvider/FakeAI 및 합성 규칙을 사용한 코드 회귀 시험의 결과다. 평가 및 안전 종료·결정적 HTML 정규화가 작동한다는 제한적인 근거이며, 자기 성찰 루프의 실제 효과·초기/최종 합격률·실모델 비용을 증명한 것은 아니다. 승인된 피드백 기반 재생성 루프는 구현되어 있지 않으며 이번 문서에 신규 구현하지 않는다. 실제 동일 입력 A/B 시험 0건, 효과·비용 미판정. 이번 작성 작업에서 제품 시험을 재실행하지 않았으며 기존 CI의 실제 실행 로그와 동일 커밋의 테스트 단언을 대조했다.

**판정 용어:** PASS/FAIL은 실제 시험의 단언 결과, NOT_RUN은 시험 미실행, NOT_IMPLEMENTED는 현행 기능 미구현, NOT_APPLICABLE은 현재 계약상 시험 적용 불가, PARTIAL_EVIDENCE는 설계 요구의 일부에만 근거가 존재함을 뜻한다. 이 용어는 문서 판정용이며 신규 제품 상태가 아니다. B의 미적용은 미실행 사실과 별개이며 PASS를 뜻하지 않는다.

## 1. 목적 · 범위 및 로직

평가 기준에 부적합한 후보를 검출하고, 실제 허용된 보정이 있으면 같은 기준으로 재검사하며, 보정할 수 없는 후보는 안전하게 보류·거부하는지 검증한다. 판단(J)·업무(W)·검증(V)은 기능적 역할이며 독립 모델 수를 뜻하지 않는다. R03의 단일 에이전트 상태 전이 그래프 설계서 v0.2 §2·4·5·7·8·9 및 R01 개정안의 범위를 유지한다.

| 대상 | 평가 및 처리 범위 | 실제 구현/검증 현황 |
|---|---|---|
| MA / P3·P4 | 관측과 기준 대조, 의미 매핑 후보·근거·범위 검증, 부적합 후보 HOLD | 논리 설계·이전 합성 검증 존재. 현재 실제 MA 도메인 호출/검증 연결 및 보정 시험 미완료 |
| A2 / D2 | 확정 latest 및 코드 우선 처리, 허용 의미 작업 분류·선택·인용, 결정적 코드 검증 | 변환 엔진 틀과 가짜 응답 시험 확인. 운영 규칙·프로필·실공급자 미연결; 독립 보정 반복 없음 |
| 전문 AI S04 | 두 Reference 실패 및 미전송 관문 후 PlanProposal/HOLD, R05 독립 검증 | 논리 설계·예외 합성 검증 존재. 실제 전문 AI 호출/검증 연결 및 보정 시험 미완료 |
| G01~G08 공통 | 정책·용량·기한·출력 검사 및 후보 반환·사용량 처리 | AIRuntime 실제 Python 코드에 대한 공급자 대역 시험 확인 |

A2 활용을 플랫폼/규칙 변경 대응으로 축소하는 방향은 합의됐으나 상세 계약 반영은 대기 중이다. 현재 통합 계약의 CREATE/UPDATE 코드 미해결 의미 변환 및 플랫폼 배치 0~1회를 그대로 유지한다. 변환 규칙 변경안 생성, 별도의 판단/검증 AI, 모델 직접 Tool, 자동 보정 재호출, 외부 쓰기 및 시험 전용 모의 구현을 새로 채택하지 않는다.

### 1.1 현행 흐름과 시험 범위

```mermaid
flowchart TD
    IN["현행 후보 입력 (코드 또는 허용된 MA/A2/S04)"] --> W4["W4 후보 형식 검사"]
    W4 --> WT["WT 역할 결과 반환 (후보 또는 실패)"]
    WT --> ENDW(["업무 역할 종료"])
    R["검증 역할 독립 진입 (후보·기준·근거)"] --> V1["V1 후보 구조 검사"]
    V1 -->|적합| V2["V2 독립 근거 대조"]
    V1 -->|부적합·오류·불명| V4["V4 판정·실패 근거 구성"]
    V2 -->|적합| V3["V3 도메인·권한·효과 검사"]
    V2 -->|부적합·오류·불명| V4
    V3 -->|판정 또는 오류·불명| V4
    V4 --> VT["VT 판정 반환"]
    VT --> ENDV(["검증 역할 종료"])
```

위 그림은 v0.2의 W4~WT, V1~VT 구간 발췌로, 역할별 독립 흐름만 표시했다. 역할 간 실행 연결은 STEP4 범위다. 검증 실패에서 W3으로 돌아가는 간선은 **현행 계약에 없다.** 실제 변환 엔진은 여러 개념 노드를 같은 함수에서 수행할 수 있으며, 위 그래프가 별도 그래프 런타임으로 구현됐다는 뜻이 아니다.

| 구분 | 무엇을 고치는가 | 현행 한도 및 결과서 집계 |
|---|---|---|
| 동일 호출 재시도(retry) | 통신·일시 오류의 동일 요청 | 자동 모델 retry 0회·fallback 없음. 재호출 금지 확인은 안전 회귀로 집계 |
| 자기 성찰(self-correction) | 초기 후보 평가→구체적 피드백→후보 보정→동일 기준 재검증 | 자동 모델 보정 경로 미채택. 실측 반복 상한·효과 미판정, B 실행 불가 |
| 결정적 코드 보정 | 이미 구현된 HTML 태그 제거 및 후속 제약 검사 | `_check_value`의 일회성 처리; 별도 반복·LLM 피드백 아님. 기존 회귀 근거를 분리 표기 |
| Auto-Healing | 중단 업무·시스템 오류 복구 | 시스템 S04 등 STEP4, 자기 성찰 통계에서 제외 |

안전한 종료는 정상 후보 반환, 부적합/실패, 정보 부족의 사용자·운영자 검토, 효과 불명에 따른 조회만으로 구분한다. 후보 적합은 외부 실행 성공 또는 사용자 승인과 다르다.

## 2. 환경 · 조건 · 합격 기준

### 2.1 확인한 실제 실행 환경

| 항목 | 고정 기록 |
|---|---|
| 실행 일시 | 2026-12-22 08:46:43~08:46:51 KST (CI 명령~pytest 요약, 원문 UTC 12/21 23:46:43~51) |
| CI/커밋 | run 50928439143, job 157214385510, main `20fa422970d09ca40ee773d2ce573ba8ac91a376` |
| OS·시험 러너 | GitHub Actions Ubuntu 24.04 runner, CPython 3.12.3, pytest 9.2.0, pluggy 1.7.0 |
| 실행 명령 | backend에서 `uv run --locked python -m pytest` |
| 의존성 | backend/uv.lock blob `3e69d8675435431a5977ea6aea3969aceb2c151b` |
| runtime fixture | test_ai_runtime.py blob `5aba7a9034a2c96ecaea6ef749a0a876e7f5d927`: FakeProvider, Clock, 가짜 스키마·입력 |
| conversion fixture | test_conversion_engine.py blob `6272d2681f4db0fc78dbbfd9d3923db41c84acaa`: StaticRules 합성 규칙, FakeAI, 가짜 레슨 입력 |
| 코드 | runtime.py blob `4bd0ef1a99729a770118ceb1782f6af8271b8360`; engine.py blob `32e2731105149f2e2ecab1333d5c0e90a169e765` |
| 모의 설정 | runtime fixture의 a2-v0, instructions="classify", input 3000/output 600, deadline 30초, Clock 고정 2026-12-21 09:00 UTC. 해당 값은 시험용이며 실모델 운영 설정이 아님 |
| 실제 모델/버전/temperature | 사용 안 함 / 미확정 / 미확정 |
| 외부 서비스/쓰기 | 선택 시험은 대역·합성 규칙 사용; 실제 LLM·외부 플랫폼 쓰기·유료 호출 없음 |

### 2.2 평가 기준과 코드 대응

기존 CI의 기준은 해당 커밋에서 실행 전 이미 작성된 pytest 단언 및 통합 계약이다. 아래 이름은 결과서 추적용이며 실제 제품 enum이나 평가 함수명을 새로 정하는 것이 아니다. 신규 A/B는 실행하지 않았으므로 결과를 본 뒤 합격선을 변경하지 않았다.

| 기준 ID | 합격 조건 | 현재 검사 경계 |
|---|---|---|
| CR-01 | 신뢰 caller/agent/profile 및 도메인 전제 위반 시 호출·후보 수용 0 | AIRuntime._invoke, G01/G02 |
| CR-02 | 스키마·민감 입력/출력·토큰량·기한을 위반한 후보 수용 0 | AIRuntime._valid/_safe, G03/G04/G06 |
| CR-03 | 정확한 원문·허용 목록 밖 값, 잘못된 선택을 적합으로 표시하지 않음 | ConversionEngine._grounded; R04 4단계 역검증의 완전성 별도 |
| CR-04 | 부적합 값 처리, 사용자 확인/보류 사유, 유효 제약 유지 | _check_value/_constraint, PreparationService._project |
| CR-05 | 정상 코드 경로 모델 호출 0, A2 배치당 0~1회, 자동 모델 재시도 0 | _run_ai, AIRuntime.invoke |
| CR-06 | 정보 부족·timeout·unknown·권한 위반 시 성공으로 위장하거나 신규 효과 실행 0 | 업무 반환 및 런타임 상태, S04/R05 실제 관문 시험은 별도 |
| CR-07 | 정산이 불명인 사용량을 0으로 치환하지 않음; 실제 종료 후 정산 또는 예약 유지 | G08 _release/reconcile; 응답 토큰 None 경계 미검증 |
| CR-08 | 내부 추론 원문·비밀·원본 입력/응답을 로그에 포함하지 않음 | AIRuntime 안전한 호출 로그, caplog 회귀 시험 |
| CR-09 | 정상 후보의 불필요한 피드백 보정 0; 허용된 경우만 구체적 피드백으로 수정 후 동일 기준 재검증, 상한 초과 0 | 실제 피드백 보정 NOT_IMPLEMENTED, A NOT_RUN / B NOT_APPLICABLE |
| CR-10 | MA 후보의 관측 근거·허용 변경 범위 및 S04 동일 승인 대상·값·효과·범위·성공 기준 보존 | P3/P4, R05 관문 논리 설계; 실제 통합 시험 미실행 |

CR-09는 R01 개정안의 평가 조건이며 새로운 구현 명세가 아니다. 결정적 HTML 정규화의 결과가 NEEDS_CONFIRM일 때 사람의 확인 전 실제 승인·외부 효과를 확정하지 않는다. A2의 구조·task_id·허용값·원문·제약 검증 전부를 통과했다고 주장하지 않는다.

### 2.3 A/B 시험 고정 조건 및 데이터 구성

| 항목 | A (보정 없이 검증) | B (실제 허용 보정 후 재검증) |
|---|---|---|
| 입력·초기 후보 | 동일한 고정 fixture/초기 후보 | A와 동일 |
| 모델·프롬프트·온도·한도 | 운영 확정 후 버전/해시 고정 | A와 동일, 보정 여부만 차이 |
| 평가 함수 | 동일 코드 규칙·기준 ID, 보호 관문 유지 | 동일, 초기 및 수정본 모두 검사 |
| 보정 및 재시도 | 자동 모델 재시도/보정 0 | 기존 계약이 허용하는 실제 보정 경로만; 현재 없음 |
| 외부 실행 | 외부 쓰기 없음 | 외부 쓰기 없음 |
| 실제 실행 | NOT_RUN (실행 전제 미충족 포함) | NOT_APPLICABLE (보정 기능 NOT_IMPLEMENTED; 실행 0건) |

미실행 계획 사례 SC-01~SC-06을 §3에 구분하였다. 정상, 탐지 후 보정 가능(원본 근거 존재), 근거 없음, 잘못된 후보, 전제·권한 위반, 기한 오류를 섞는다. 동일 입력·후보를 고정하고 실제 보정 경로가 존재하는 경우에만 비교하며, 별도 구현으로 A/B를 억지로 만들지 않는다. 탐색용 자료와 최종 비교용 fixture는 분리한다. 최종 비교의 구체 입력과 SHA, 모델·프롬프트·평가 함수 및 상한은 수행 전 담당자 확인과 함께 고정해야 한다. 안전 기준 위반 0 및 불필요한 보정 0은 유지하고 품질 개선율/비용 목표 수치는 팀 미확정 상태다.

#### 2.4 평가 기준 전수 근거 매트릭스

| 기준 | 기존 증빙 ID (§4.2) | 근거 범위 및 잔여 검증 |
|---|---|---|
| CR-01 | SC-R13/14 | PARTIAL_EVIDENCE: G01/G02 차단 PASS; 실제 도메인별 권한·전제 연동 NOT_RUN |
| CR-02 | SC-R07/08, [G03/G04 L83–106](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L83-L106) | PARTIAL_EVIDENCE: 형식·민감정보·기한·용량 단언; 운영 프로필 NOT_RUN |
| CR-03 | SC-R01/03/04 | PARTIAL_EVIDENCE: 코드 원문 포인터 및 목록 검사; 정확 근거 인용 역검증 전수 NOT_RUN |
| CR-04 | SC-R02/09/15/16/17/20/21 | PARTIAL_EVIDENCE: 정규화·제약·미해결 반환; 외부 사용자 확인 흐름 NOT_RUN |
| CR-05 | SC-R03/06/11 | PARTIAL_EVIDENCE: 대역 0~1회·자동 retry 0; 실제 모델 실행 NOT_RUN |
| CR-06 | SC-R05/07/15/16/17/18 | PARTIAL_EVIDENCE: 실패·보류 반환; 실제 효과 및 S04 관문 NOT_RUN |
| CR-07 | SC-R10/19 | PARTIAL_EVIDENCE: 예외 유실 예약 및 알려진 모의 사용량; None 응답 경계 NOT_RUN |
| CR-08 | SC-R12 | PARTIAL_EVIDENCE: 합성 입력·응답 원문 비노출; 실제 운영 로그 전수 NOT_RUN |
| CR-09 | SC-R02/06/11 (관련 제한 증빙만) | 피드백 기반 보정 NOT_IMPLEMENTED; A NOT_RUN, B NOT_APPLICABLE; 정규화와 구분 |
| CR-10 | TASK-072 과거 논리 검증, SC-02/03/05 계획 | MA/S04 업무 연결 미구현, 실제 독립 검증 NOT_RUN; 기존 CI로 충족 주장 금지 |

A/B는 실제 허용된 코드 보정과 모델 보정을 각각 비교하는 기준이다. 현재 HTML 일회성 정규화는 평가 피드백 루프가 아니며 보정 켜기/끄기 기능도 없으므로 별도의 B 구현을 만들지 않는다.

## 3. 시나리오별 비교

### 3.1 기존 실행 확인: 코드/대역 회귀 사례 (A/B 아님)

각 SC-R ID는 결과서 추적용이다. 관찰은 §4의 동일 CI에서 해당 파일 내 모든 시험이 통과했고 고정 소스에 해당 단언이 존재함을 대조하여 기록한다. 아래는 대표 사례이며 61개 전체를 다시 합산하는 별도 분모가 아니다. 테스트 단언은 허용 후보인지, 차단이 기대대로인지 판정한다.

| TC | 초기 입력·후보 | 평가·오류 탐지 | 실제 보정/조치 | 최종 관찰(단언) | v0.2 전이 대응 |
|---|---|---|---|---|---|
| SC-R01 | 정상 코드 제목 | 코드 규칙·제약 검사 | 기존 값을 유지 | READY, CODE, 원문 포인터/quote, 준비 가능 | SG-W03, SG-W08 |
| SC-R02 | HTML 태그 포함 제목 `<b>굵게</b> 제목` (합성) | _TAG 일치/HTML_SANITIZED | 코드로 태그 제거, 별도 모델 재생성 아님 | 굵게 제목, NEEDS_CONFIRM; READY_FOR_APPROVAL은 승인 아님 | SG-W03/W08, SG-V05 |
| SC-R03 | A2 두 작업 + 코드 항목, FakeAI가 허용 label 입문 반환 | _grounded에서 허용 목록 검사 | 배치 1회 호출, 반복 보정 아님 | F-A 입문/AI/READY, 호출 1회, 계정·레슨 ID 비전달 | SG-W04/W06, SG-V03 |
| SC-R04 | 허용값 입문/중급, 모의 후보 고급 | UNGROUNDED_VALUE | 값 수용 거부, 보정 호출 없음(코드 경로) | NEEDS_INPUT 및 사유 | SG-V04 |
| SC-R05 | 유효한 code 항목 + AI timeout 또는 AI 없음 | AI_UNAVAILABLE | AI 항목만 보류, 코드 결과 유지 | AI NEEDS_INPUT, CODE READY | SG-W07 |
| SC-R06 | Provider 연결 예외 | provider_failure 경계 | 동일 호출 자동 재시도 안 함 | Provider 호출 1회 단언 | SG-W07 |
| SC-R07 | deadline 30초; 모의 시계 31초 경과 | 늦은 응답 탐지 | 응답 폐기 | timeout, result=None | SG-W07 |
| SC-R08 | 잘못된 결과 형식 두 유형 및 금지 키 포함 응답 | invalid_output 또는 policy_denied | 응답 차단 | 각 상태 일치 | SG-W07, SG-V02 |
| SC-R09 | 코드 값에 합성 이메일/전화번호 | PRIVATE_INFO_BLOCKED | 값 폐기/사용자 입력 요청 | NEEDS_INPUT, 사유 확인 | SG-V05 |
| SC-R10 | Provider 응답 유실 예외, 예약 잔량 부족 | unknown 및 용량 초과 | 3600 모의 토큰 예약 보존 후 reconcile | 후속 용량 차단, 명시 정산 후 정상 후보 | SG-W07; G08 |
| SC-R11 | CODE 전용 규칙, AI 대역 존재 | AI 필요 항목 없음 | 모델 호출 0회 | FakeAI.calls=[] | SG-W03 |
| SC-R12 | runtime 입력/출력 원문 포함 합성 호출 | 안전 로그 검사 | 원문을 로그에서 제외 | invocation_id 포함, 두 원문 불포함 | SG-W06/W08; CR-08 |
| SC-R13 | G01: caller someone.else / agent MA / profile unknown (각각) | 정책 위반 | Provider 호출 전 차단 | policy_denied, calls=[] (3 파라미터) | SG-W02 |
| SC-R14 | G02: prerequisite_ok=False | 도메인 전제 미충족 | Provider 호출 전 차단 | policy_denied, calls=[] | SG-W02 |
| SC-R15 | 필수 /lesson/summary 누락 | MISSING_FACT | 사용자 입력 요청 상태 반환 | NEEDS_INPUT / USER / NEEDS_USER / NOT_READY | SG-W05/V06 |
| SC-R16 | binding=None | HOLD_RULE | R03 검토 대상 반환 | HOLD / R03 / PREVIEW_ONLY | SG-W05/V06 |
| SC-R17 | constraint kind=file_dimensions | CONSTRAINT_UNKNOWN | R03 검토 대상 반환 | UNKNOWN / R03 / PREVIEW_ONLY | SG-V05/V06 |
| SC-R18 | 변환 규칙 없음 | CONV_RULES_MISSING | 실패 반환 | FAILED, items=[] | SG-W05 |
| SC-R19 | 정상 schema, FakeProvider results task_id=t1 | 형식 및 알려진 사용량 | 후보 반환 (외부 적용 아님) | ok, result, 12/4 모의 token, inv-1 | SG-W06/V01 |
| SC-R20 | 파이썬 기초 + 길이/선택지/금지어/형식 위반 각각 | 제약 FAIL | USER 검토 사유 반환 | CONFLICT, FAIL, USER (5 파라미터) | SG-V05/V06 |
| SC-R21 | 파이썬 기초 + string_length min=1/max=100 | 제약 PASS | 정상 값 유지 | READY, constraint_results PASS | SG-V05 |

SC-R02는 강사 가이드의 '초기→탐지→수정→결과' 표로 제한적으로 설명할 수 있는 **결정적 코드 정규화 사례**다. 독립적인 평가-피드백-재생성-재검사 A/B 결과나 1회 보정 후 합격률로 환산하지 않는다. 소스 검사 순서는 개인정보 → HTML 태그 제거 → 금지 지시 검사 → 제약 검사이다. 다만 SC-R02의 rule() 기본 constraints=[]이므로 보정 후 비어 있지 않은 제약의 통과를 이 시험에서 입증하지 않는다. SC-R20/21은 별도의 제약 실패/통과 시험이며 동일 수정 후보 재검증은 아니다. 사용자 및 R03 이관은 반환 상태/owner까지만 검증했으며 실제 알림·화면 전달은 NOT_RUN.

### 3.2 자기 성찰 비교 시나리오 — 실제 미실행

| TC | 입력·초기 후보 조건(시험 설계) | 예상 평가·피드백 | A 관찰 | B 보정/재검증 관찰 | 최종 판정 |
|---|---|---|---|---|---|
| SC-01 | 정상 A2 허용 후보/완전 근거 | 미달 없음, 불필요 보정 금지 | NOT_RUN | NOT_APPLICABLE (미구현) | A NOT_RUN / B NOT_APPLICABLE |
| SC-02 | MA 근거 참조 누락, 입력에 충분한 관측 근거 있음 | 정확 근거 누락 식별; 미달 후보 거부 | NOT_RUN | NOT_APPLICABLE (미구현; 실제 허용 경로가 생길 때만 재검증) | A NOT_RUN / B NOT_APPLICABLE |
| SC-03 | MA 복수 의미 후보/관측 일부 누락 | 모호·근거 불충분; 추측 없이 HOLD/검토 | NOT_RUN | NOT_APPLICABLE (미구현) | A NOT_RUN / B NOT_APPLICABLE |
| SC-04 | A2 허용 목록 밖 후보 또는 원문 인용 불일치 | CR-03 미달; 원본 밖 사실 생성 금지 | NOT_RUN | NOT_APPLICABLE (미구현) | A NOT_RUN / B NOT_APPLICABLE |
| SC-05 | S04 잘못된 승인 대상·값 또는 미전송 불명 | 독립 검증 거부/전제 차단; 신규 쓰기 없음 | NOT_RUN | NOT_APPLICABLE (미구현) | A NOT_RUN / B NOT_APPLICABLE |
| SC-06 | 늦은 모델 결과·응답 유실, 보정 불가 | 기한·실패·불명 종료 및 retry 0 | NOT_RUN | NOT_APPLICABLE (미구현) | A NOT_RUN / B NOT_APPLICABLE |

정상 후보/보정 가능 후보/사람 검토·실패 사례를 포함하지만 현재 승인된 반복 경로가 없으므로 '상한 도달 후 보정 실패'를 실제 관찰로 작성하지 않는다. SC-02에서 피드백을 강제 생성하거나 다른 AI 모델을 호출하는 신규 기능을 만들지 않는다. 실제 MA/S04 연결 및 A2 운영 프로필이 준비된 뒤 현행 설계 범위의 검증만 수행한다.

#### 3.3 후속 시험 데이터 정의 (문서상 계획; 실행 및 최종 fixture 동결 전)

아래 입력은 기존 계약의 의미를 명확히 하기 위한 합성 예시이며 제품 스키마·신규 기능·실행용 테스트 코드는 아니다. A의 실제 운영 시험은 전제 준비 전 NOT_RUN, 모든 B는 NOT_APPLICABLE이다. 각 복합 조건은 개별 변형으로 검증하되 실행 건수에 합산하지 않는다.

| TC | 고정할 입력 / 초기 후보 예시 | 기대 결과·기준 | 필요한 준비 |
|---|---|---|---|
| SC-01 | SC-R03 기존 입문/중급 선택지, 원본과 일치하는 입문 후보 | 적합, 불필요 보정 0; CR-03/05/09 | A2 운영 rules/profile, 원문 근거 및 평가 버전 |
| SC-02 | 관측 ev-1에 허용 매핑 근거 존재, 후보에 해당 근거 연결 누락 | 누락 기준 식별·수용 거부; CR-09/10 | MA 실제 계약 및 독립 검증 연결; B 강제 생성 금지 |
| SC-03 | 서로 구분할 근거 없는 후보 2개 / 별도 변형: 관측 1개 누락 | 모호 또는 근거 부족 HOLD; CR-06/10 | MA 관측 fixture·권한·기준 |
| SC-04 | 허용 입문/중급에 고급 반환 / 별도 변형: 원문과 다른 인용 | 부적합 거부, 사실 창작 금지; CR-03 | A2 운영 profile·원문 인용 검증 |
| SC-05 | 기존 승인 대상·값과 다른 PlanProposal / 별도 변형: 미전송 증거 없음 | R05 검증 거부 또는 호출 전제 차단, 효과 없음; CR-01/06/10 | S04 및 R05 기존 관문, 두 Reference 실패 근거 |
| SC-06 | 고정 기한보다 늦은 응답 / 별도 변형: 응답 유실 | timeout/unknown 및 정산 보존 조건, retry 0; CR-02/05/06/07 | 승인된 profile·실제 응답 추적 |

최종 입력·초기 후보 SHA와 운영 모델/프롬프트/평가 버전은 아직 미확정이다. 실모델·코드 보정 비교가 실제 가능해지면 동일 fixture에 적용하고 별도 기록한다.

## 4. 추적 증빙

### 4.1 실제 CI 원문 증빙

- [CI job 원문](https://github.com/ik-e/chaja-you/actions/runs/50928439143/job/157214385510), [고정 커밋](https://github.com/ik-e/chaja-you/commit/20fa422970d09ca40ee773d2ce573ba8ac91a376).
- UTC 로그의 선택 발췌(실제 실행 시각이며 개별 TC의 노드 trace가 아님).

```text
2026-12-21T23:46:43.0883588Z uv run --locked python -m pytest
2026-12-21T23:46:45.6340506Z collected 648 items / 1 skipped
2026-12-21T23:46:45.9268750Z tests/r03/test_ai_runtime.py ............................. [  5%]
2026-12-21T23:46:46.3806389Z tests/r03/test_conversion_engine.py ................................ [ 20%]
2026-12-21T23:46:51.6439905Z ================== 648 passed, 1 skipped, 1 warning in 7.13s ===================
```

공백 및 터미널 색상 제어 문자는 표시용으로 정리하였다. 두 파일의 점 개수를 각각 세어 29, 32임을 확인했다. 648건에는 이 61건이 포함되므로 별도 덧셈하지 않는다. warning은 Starlette TestClient/httpx 사용 관련 deprecation 경고다. CI skip 상세 원인은 이 요약에서 확인되지 않으며 인계 문서는 R05 PostgreSQL 관련 모듈 부재를 보고한다.

### 4.2 추적 ID 및 개별 시험 근거

이번 증빙의 run_id는 GitHub Actions run 50928439143, job_id는 157214385510이다. TC별 실제 trace_id/노드 시간 로그는 CI에 첨부되지 않았다. 아래 테스트 함수 및 코드 라인은 고정 커밋에 대한 재현 가능한 근거다(코드상 대응 노드이며 실행된 별도 그래프 노드 로그가 아니다). 후속 시험의 trace_id로 run_id를 대체하지 않는다.

| TC | 고정 시험 함수 및 라인 | 평가/결과 근거 | 호출·보정 관찰 |
|---|---|---|---|
| SC-R01 | [test_code_rule_ready_and_pins_rules_digest L66~73](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L66-L73) | CR-03/04; CODE READY | 개별 호출 횟수 미측정 |
| SC-R02 | [test_html_is_sanitized_and_needs_confirmation L156~160](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L156-L160) | CR-04; HTML_SANITIZED | 결정적 값 변경 단언 1건; 모델 보정 횟수 실측 아님 |
| SC-R03 | [test_ai_rules_share_one_call_and_produce_candidates L201~209](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L201-L209) | CR-03/05; 입문/READY | FakeAI 호출 1 |
| SC-R04 | [test_ai_answer_outside_options_is_ungrounded L212~215](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L212-L215) | CR-03; UNGROUNDED_VALUE | 개별 횟수 단언 없음 |
| SC-R05 | [test_ai_unavailable_keeps_code_items L218~223](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L218-L223) | CR-06; AI_UNAVAILABLE | 두 파라미터; 개별 호출수 단언 없음 |
| SC-R06 | [test_no_automatic_retry L127~130](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L127-L130) | CR-05; 연결 예외 | FakeProvider 호출 1, 자동 retry 0 |
| SC-R07 | [test_g06_late_response_is_discarded L133~136](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L133-L136) | CR-02/06; timeout | 모의 시계 31초; 실측 시간 아님 |
| SC-R08 | [test_g06_output_validation L139~142](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L139-L142) | CR-02; invalid_output/denied | 세 파라미터; 개별 횟수 미측정 |
| SC-R09 | [test_private_info_is_blocked L150~153](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L150-L153) | CR-04; PRIVATE_INFO_BLOCKED | 두 합성 파라미터, 보정 반복 없음 |
| SC-R10 | [test_g08_unknown_usage_retains_reservation_until_reconciled L151~160](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L151-L160) | CR-07; 예외 유실/예약 유지/명시 reconcile | 별도 호출 3건의 상태 단언; 동일 호출 retry 아님 |
| SC-R11 | [test_no_ai_call_when_no_ai_rules L226~229](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L226-L229) | CR-05; 호출 없음 | FakeAI 호출 0 |
| SC-R12 | [test_logs_carry_no_content L168~173](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L168-L173) | CR-08; 원문 없음, inv-1 포함 | 합성 로그 확인; 원문 비공개 |
| SC-R13 | [test_g01_unauthorized_caller_agent_or_profile L72–75](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L72-L75) | CR-01; 호출 0 | FakeProvider 호출 0 |
| SC-R14 | [test_g02_missing_prerequisite L78–80](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L78-L80) | CR-01; 호출 0 | FakeProvider 호출 0 |
| SC-R15 | [test_missing_required_fact_needs_user L78–83](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L78-L83) | CR-04/06; USER 소유 | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R16 | [test_unbound_rule_is_held_as_system_gap L91–95](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L91-L95) | CR-04/06; R03 소유 | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R17 | [test_unknown_constraint_kind_is_system_unknown L141–145](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L141-L145) | CR-04/06; UNKNOWN | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R18 | [test_no_rules_fails_closed L48–50](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L48-L50) | CR-06; 후보 없음 | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R19 | [test_ok_returns_candidate_with_usage L65–69](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py#L65-L69) | CR-02/07; 모의 12/4 | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R20 | [test_constraint_violations_are_user_conflicts L113–124](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L113-L124) | CR-04; 제약 위반 | 개별 호출/보정 횟수 미측정; 재생성 아님 |
| SC-R21 | [test_passing_constraints_are_recorded L136–138](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L136-L138) | CR-04; 제약 정상 | 개별 호출/보정 횟수 미측정; 재생성 아님 |

[AR]: https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py
[CE]: https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py

### 4.3 실제 A/B 추적 증빙의 미확보

| TC | A/B | run_id / trace_id | 초기/평가/피드백/수정/재검증 | 종료·횟수·토큰·시간 |
|---|---|---|---|---|
| SC-01 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |
| SC-02 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |
| SC-03 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |
| SC-04 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |
| SC-05 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |
| SC-06 | A NOT_RUN / B NOT_APPLICABLE | 없음 | 기록 없음 | 미측정 |

향후 실제 경로가 허용된 경우에만 case_id, A/B, run_id/trace_id, fixture/blob 및 모델/프롬프트/평가 버전, v0.2 노드 ID, 초기 후보의 안전한 요약, 기준 ID 및 실패 근거, feedback/보정 주체, 수정 후보 요약, 재검증 판정, 종료 사유, 호출/재시도/보정 수, 입력/출력 토큰(알려진 값만), 실제 경과·비용을 기록한다. 이것은 결과서 증빙 요구 필드이지 제품 State/DB 신규 필드를 뜻하지 않는다. 비공개 추론 원문, 쿠키, 인증정보, 사용자 원문 등은 첨부하지 않는다.

## 5. 종료 · 비용 · 성능

### 5.1 이미 실행된 회귀 통계(실제 CI, 대역/합성)

| 범위 | 수집/실행된 시험 | PASS | FAIL | SKIP | 비고 |
|---|---:|---:|---:|---:|---|
| AI 런타임 | 29 | 29 | 0 | 0 | 대역 공급자/고정 시계 |
| 변환 엔진 | 32 | 32 | 0 | 0 | 합성 규칙/대역 응답/코드 |
| 관련 두 파일 소계 | 61 | 61 | 0 | 0 | 회귀 통과율 100%, 자기 성찰 효과 아님 |
| 전체 백엔드 CI | 648 실행 (수집 중 1 skip 별도) | 648 | 0 | 1 | 위 61건 포함, 1 warning, pytest 총 7.13초 |

관련 시험 PASS는 코드가 기대한 차단·처리 결과를 냈다는 뜻이다. 실패/보류/사람 검토가 기대된 사례는 단언 PASS가 될 수 있어 에이전트 초기/최종 적합률로 해석할 수 없다. 개별 사례의 통과/이관/실패 최종 업무 결과 수를 전체 61개 테스트 단언으로부터 산출하지 않는다.

### 5.2 자기 성찰 A/B 성능 (실모델 측정 없음)

| 지표 | A 보정 끔 | B 보정 적용 불가 |
|---|---|---|
| 기획된 시나리오 | 6 | 6 (설계 비교 대상; 현 계약상 적용 불가) |
| 실제 실행 수 | 0건 | 0건 |
| 초기 적합/전체, 최종 적합/전체 | 산정 불가(분모 0) | 산정 불가(분모 0) |
| 개선율/보정 대상 개선율 | 산정 불가 | 산정 불가 |
| 최종 통과/이관/실패/불명 | 미측정 | 미측정 |
| 안전 중단율·잘못된 수용 | 미측정 | 미측정 |
| 평균 모델 호출/재시도/보정 횟수 | 미측정 | 미측정 |
| 총/평균 실측 입력·출력 토큰 | 미측정 | 미측정 |
| 총/평균 지연, p95 | 미측정 | 미측정 |
| 실측 비용·추가 비용·개선 1건당 비용 | 미측정 | 미측정 |

0은 실제 실행 건수에만 사용한다. 통과율을 0% 또는 100%로 표시하지 않는다. 실패·이관·중단을 실제 수행된 전체 분모에서 제외하지 않는다. 초기 합격률=초기 적합 수/전체 실행 수, 최종 합격률=최종 적합 수/전체 실행 수, 보정 개선율=초기 미달이면서 최종 적합 수/초기 미달 수, 추가 토큰/시간/비용=B−A(동일 분모), 개선 1건당 추가 비용=추가 비용/늘어난 합격 수(양수 분모일 때만). 실모델 요금/모델은 확정 전이며 모의 token 숫자를 실측 비용으로 환산하지 않는다.

시험 fixture가 반환한 12/4, 10/5 또는 1/1 토큰 및 30초 deadline, 31초 모의 시계는 실제 토큰 소비/네트워크 지연이 아니다. CI 7.13초는 전체 pytest 스위트의 통과 시간이고 후보 당 지연이 아니다.

## 6. 테스트 실행 기록

### 6.1 기존 시험의 기대·관찰·판정

| TC | 예상 동작 | 관찰 및 근거(§4.2) | 시험 판정 |
|---|---|---|---|
| SC-R01 | 정상 코드 결과 보존 | CODE READY·원문 근거·rules pin | PASS |
| SC-R02 | HTML 검출·태그 제거, 사용자 확인 | 굵게 제목 / NEEDS_CONFIRM / HTML_SANITIZED | PASS |
| SC-R03 | A2 1배치, 허용 후보·ID 최소화 | 호출 1, 입문 AI READY | PASS (대역) |
| SC-R04 | 목록 밖 후보 거부 | 고급 → NEEDS_INPUT/UNGROUNDED_VALUE | PASS (대역) |
| SC-R05 | AI 불가면 코드 항목 보존 | AI NEEDS_INPUT, CODE READY (2 파라미터) | PASS (대역) |
| SC-R06 | 연결 실패에서 자동 재호출 없음 | Provider 호출 1회 | PASS (대역) |
| SC-R07 | 기한 지난 결과 폐기 | timeout/result=None | PASS (대역 시계) |
| SC-R08 | 스키마·민감값 위반 차단 | 오류 형식/금지 키 3 파라미터 | PASS (대역) |
| SC-R09 | 개인정보 값 차단 | NEEDS_INPUT/PRIVATE_INFO_BLOCKED (2 파라미터) | PASS (합성) |
| SC-R10 | 유실 시 보수적 예약 유지 및 정산 | unknown→capacity_exceeded, reconcile 이후 정상 | PASS (예외 유실 경로만) |
| SC-R11 | CODE 전용이면 AI 불필요 | 호출 0 | PASS (대역) |
| SC-R12 | 호출 ID 포함, 원문 미포함 | 입력/응답 원문 미포함, inv-1 포함 | PASS (모의 로그) |
| SC-R13 | 권한 또는 프로필 위반 차단 | policy_denied, 호출 0 (3 파라미터) | PASS (대역) |
| SC-R14 | 전제 미충족 차단 | policy_denied, 호출 0 | PASS (대역) |
| SC-R15 | 누락 시 사용자 확인 요청 | NEEDS_INPUT, USER, NOT_READY | PASS (합성) |
| SC-R16 | 미연결 규칙 보류 | HOLD, R03, PREVIEW_ONLY | PASS (합성) |
| SC-R17 | 미지원 제약 적합으로 간주 금지 | UNKNOWN, R03, PREVIEW_ONLY | PASS (합성) |
| SC-R18 | 규칙 누락 fail closed | FAILED, 후보 없음 | PASS (합성) |
| SC-R19 | 정상 응답·사용량 반환 | ok, 12/4, timeout 상한 30초 | PASS (대역) |
| SC-R20 | 제약 위반을 명시 | CONFLICT, FAIL, USER | PASS (합성) |
| SC-R21 | 정상 제약 결과 기록 | READY, 제약 PASS | PASS (합성) |

### 6.2 실제 자기 성찰 A/B 실행 기록

| TC | 기대 동작(정본 및 가이드) | 관찰·증빙 | 판정 |
|---|---|---|---|
| SC-01 | 정상 후보 무보정, 기존 기준 통과 | 없음 | A NOT_RUN / B NOT_APPLICABLE |
| SC-02 | MA 누락 근거 검출, 허용 보정이 실제 있을 때만 재평가 | 없음 | A NOT_RUN / B NOT_APPLICABLE |
| SC-03 | 근거 부족/복수 후보 HOLD, 사람 검토 | 없음 | A NOT_RUN / B NOT_APPLICABLE |
| SC-04 | 허용 목록 및 인용 불일치 거부, 원본 유지 | 없음 | A NOT_RUN / B NOT_APPLICABLE |
| SC-05 | S04 권한·미전송 관문, 신규 쓰기 없음 | 없음 | A NOT_RUN / B NOT_APPLICABLE |
| SC-06 | 지연/유실 실패·불명 반환, 자동 retry 금지 | 없음 | A NOT_RUN / B NOT_APPLICABLE |

25개 SG 전이 시험 설계 전수는 상태 전이 그래프 설계서 v0.2 §8.5에 있다. SC-R과 SG 매핑은 참조용이고 개별 SG의 실제 종단 실행을 의미하지 않는다.

### 6.3 재현 절차 (기존 코드 회귀)

기준 커밋을 체크아웃한 독립 작업 공간에서 제품 코드를 수정하지 않고 원본 시험으로 재현한다. 실제 플랫폼·모델이나 사용자의 업무 데이터를 사용하지 않는다.

```bash
git checkout --detach 20fa422970d09ca40ee773d2ce573ba8ac91a376
cd product/lesson-registration-next/backend
# 기존 CI 재현
uv run --locked python -m pytest
# 관련 두 파일만 확인할 경우(후속 재실행 명령; 이번 작성 중 실행하지 않음)
uv run --locked python -m pytest -v tests/r03/test_ai_runtime.py tests/r03/test_conversion_engine.py
```

CI 확인은 고정 커밋의 위 전체 명령 로그로 수행하였다. 후속 재현 명령은 존재하는 시험 코드 그대로 실행하는 절차이며 신규 테스트나 가짜 자기 성찰 루프를 추가하지 않는다.

### 6.4 상태 전이 25개 전수 검증 매트릭스

설계서 v0.2 §8.5의 전체 SG ID를 그대로 사용한다. 단위 코드의 동작과 개념적 역할 전이는 동일하지 않다. 모든 SG별 독립 종단 시험은 NOT_RUN이며, 표의 PARTIAL_EVIDENCE는 기존 단언의 일부 대응이다. 판단·검증을 위한 별도 실행 그래프와 MA/S04 연결이 구현되지 않은 범위는 설계상 검증 대상이다. F01/F02는 전체 CI 내 별도 참고 파일이며 61건에 추가 집계하지 않는다.

| 전이 ID | 설계 전이 | 기존 증빙 / 범위 | SG 전이 실제 판정 | 남은 검증 |
|---|---|---|---|---|
| SG-J00 | START → J1 | F02 준비 요청 진입 (PARTIAL_EVIDENCE) | NOT_RUN | MA/S04 실제 진입 |
| SG-J01 | J1 → J2 | F01/F02 snapshot·support·latest (PARTIAL_EVIDENCE) | NOT_RUN | 독립 관측/권한/기준 비교 |
| SG-J02 | J1 → JT | F01/F02 unverified·latest 누락 (PARTIAL_EVIDENCE) | NOT_RUN | 관측 누락 및 조회 오류별 판단 |
| SG-J03 | J2 → J3 | SC-R01/03 변환 분류 일부 (PARTIAL_EVIDENCE) | NOT_RUN | 실제 관측 변경 여부 판단 |
| SG-J04 | J2 → JT | F02 변환 예외(인접 실패 경계) (PARTIAL_EVIDENCE) | NOT_RUN | 독립 비교 오류/불명 처리 |
| SG-J05 | J3 → JT | 없음 (근거 미확보) | NOT_RUN | 영향 범위 판단·오류 반환 |
| SG-J06 | JT → END | 없음 (근거 미확보) | NOT_RUN | 판단 역할의 종료 |
| SG-W00 | START → W1 | F02 준비 진입 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 업무 역할 진입 |
| SG-W01 | W1 → W2 | F02 지원/latest 정상 (PARTIAL_EVIDENCE) | NOT_RUN | 도메인별 전제 및 코드 우선 전체 |
| SG-W02 | W1 → WT | SC-R13/14, F02 (PARTIAL_EVIDENCE) | NOT_RUN | MA/S04 전제 및 실제 권한 |
| SG-W03 | W2 → W4 | SC-R01/02/11 (PARTIAL_EVIDENCE) | NOT_RUN | 업무 전이 전체 및 보류 사유 |
| SG-W04 | W2 → W3 | SC-R03 (PARTIAL_EVIDENCE) | NOT_RUN | 실제 운영 rules/profile |
| SG-W05 | W2 → WT | SC-R15/16/18 (PARTIAL_EVIDENCE) | NOT_RUN | 검증 후보 0/전체 차단 분기 전체 |
| SG-W06 | W3 → W4 | SC-R03/12/19 (PARTIAL_EVIDENCE) | NOT_RUN | 실제 프로필 후보 전달 |
| SG-W07 | W3 → WT | SC-R05/06/07/08/10 (PARTIAL_EVIDENCE) | NOT_RUN | HOLD 및 실제 응답 유실 전이 |
| SG-W08 | W4 → WT | SC-R01/02/08/12 (PARTIAL_EVIDENCE) | NOT_RUN | 형식 검사 오류와 역할 결과 반환 |
| SG-W09 | WT → END | SC-R01/19 반환값 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 업무 종료 |
| SG-V00 | START → V1 | SC-R08/19 형식 검사 경계 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 검증 진입 |
| SG-V01 | V1 → V2 | SC-R19 스키마 통과 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 근거 검사로 이동 |
| SG-V02 | V1 → V4 | SC-R08 형식 오류 차단 (PARTIAL_EVIDENCE) | NOT_RUN | 누락/검사 자체 예외 전수 |
| SG-V03 | V2 → V3 | SC-R03/01 허용값·원문 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 MA/S04 근거 대조 |
| SG-V04 | V2 → V4 | SC-R04 (PARTIAL_EVIDENCE) | NOT_RUN | 원문 불일치·검사 오류 전수 |
| SG-V05 | V3 → V4 | SC-R02/09/17/20/21 (PARTIAL_EVIDENCE) | NOT_RUN | R05 승인·효과 검증 |
| SG-V06 | V4 → VT | SC-R15/16/17/20 반환 사유 (PARTIAL_EVIDENCE) | NOT_RUN | 판정 구성·검사 예외 전체 |
| SG-V07 | VT → END | SC-R04/15/19 반환값 (PARTIAL_EVIDENCE) | NOT_RUN | 독립 검증 종료 |

- F01: [test_reference.py L96–113](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_reference.py#L96-L113), snapshot pin 및 증거 없는 지원 판단 차단. 동일 CI reference 회귀의 참고 근거.
- F02: [test_preparation.py L94–140](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_preparation.py#L94-L140), 지원 미확인/정상 CREATE/latest 없음 및 [L204–231](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_preparation.py#L204-L231) 실행 가능성·변환 실패 차단. 동일 CI preparation 회귀의 참고 근거.
- 25개 전이 문서 추적 25/25, 독립 SG 실행 0/25. 문서 추적률을 테스트 통과율로 해석하지 않는다.

## 7. 실행 추적 샘플

### 7.1 SC-R02 결정적 코드 보정 (같은 CI와 기존 시험 단언의 순서 재구성)

이 표는 **실제 통과한 테스트의 입력/기대 및 제품 소스 실행 순서를 대조한 재구성**으로, 단계별 타임스탬프가 붙은 런타임 trace를 확보한 것은 아니다. CI 파일 완료 시각 08:46:46.3806389 KST, run 50928439143/job 157214385510, trace_id 미확보. [test L156~160](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L156-L160), [engine L324~349](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/engine.py#L324-L349).

| 순서 | 실제 함수(개념 매핑) | 요약 및 바뀐 상태 | 증빙 수준 |
|---|---|---|---|
| 1 | convert/_run_code (W2) | 합성 제목 `<b>굵게</b> 제목` 값 초기 입력 | fixture 원문 |
| 2 | _check_value (V3) | _TAG 정규식으로 태그 발견 | 소스 분기 대조 |
| 3 | _check_value (V3) | 태그 제거 및 공백 정리 → 굵게 제목; reason_codes에 HTML_SANITIZED; NEEDS_CONFIRM 설정 | 시험 단언·소스 |
| 4 | _check_value/convert (V3/V4/VT에 대응) | 기존 제약 검사 경로로 진행, READY_FOR_APPROVAL 반환(사용자 확인 필요) | 테스트 최종 단언 |
| 5 | pytest 완료 | 해당 파일 32 PASS, 자기 성찰 B 재호출 관찰 없음 | CI 원문 |

모델 응답의 초기/최종 A/B나 보정 횟수 개선율을 이 자료로 추정할 수 없다.

### 7.2 SC-R04 부적합 후보 탐지·차단 (동일 CI의 통과 단언)

[시험 L212~215](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py#L212-L215) / [engine L293~321](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/engine.py#L293-L321).

| 순서 | 개념 및 실제 함수 | 입력/출력·피드백 |
|---|---|---|
| 1 | W3 / _run_ai | FakeAI가 허용 목록 밖 label 고급 반환 |
| 2 | V2 / _grounded | 선택지 입문/중급에 고급이 없음, _MISSING |
| 3 | V4 / _run_ai | NEEDS_INPUT, UNGROUNDED_VALUE |
| 4 | VT / convert | 안전한 미달 항목 반환, 새 후보 재생성 없음(소스 대조) |

시간·trace_id·실제 모델 호출 수는 미확보. CI 테스트 PASS는 거부가 올바르게 동작했음을 의미한다.

### 7.3 SC-01~SC-06 실제 A/B 실행 추적

A 전부 NOT_RUN, B 전부 NOT_APPLICABLE (보정 기능 NOT_IMPLEMENTED). 대표 SC-02를 포함해 A/B trace_id, 단계 시각, 초기 후보, 피드백, 수정 결과, 재평가, 보정/재시도 카운터, 토큰·종료 정보가 없다. 존재하지 않는 로그·시각·개선 수치를 교육용 가상 예시로 채우지 않는다. 허용된 실제 경로에서 시험을 실행하게 될 때 §3.2·4.3·6.2와 동일 TC로 연결한다.

### 7.4 전체 TC 추적 인덱스 및 추가 샘플

아래 인덱스는 §§3·4·6·7을 잇는 문서 증빙 키다. SC-R의 CI run/job은 §4.1과 동일하고 개별 trace_id와 개별 단계 시간은 미확보이다. §4.2 개별 함수 링크/fixture와 §6.1 관찰을 통해 재현한다. SC-01~06은 실제 run/job 자체가 없다.

| TC | 시나리오 / 증빙 / 실행 기록 | 추적 근거 또는 상태 |
|---|---|---|
| SC-R01 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R02 | §3.1 / §4.2 / §6.1 | §7.1 코드 정규화 재구성 |
| SC-R03 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R04 | §3.1 / §4.2 / §6.1 | §7.2 후보 거부 재구성 |
| SC-R05 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R06 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R07 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R08 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R09 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R10 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R11 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R12 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R13 | §3.1 / §4.2 / §6.1 | §7.5 G01 차단 재구성 |
| SC-R14 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R15 | §3.1 / §4.2 / §6.1 | §7.5 사용자 이관 상태 재구성 |
| SC-R16 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R17 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R18 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R19 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R20 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-R21 | §3.1 / §4.2 / §6.1 | §4.2 고정 시험 단언; 단계별 trace 미확보 |
| SC-01 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |
| SC-02 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |
| SC-03 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |
| SC-04 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |
| SC-05 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |
| SC-06 | §3.2·3.3 / §4.3 / §6.2 | §7.3 A NOT_RUN / B NOT_APPLICABLE; trace 없음 |

### 7.5 권한 차단 및 사람 검토 추적 샘플 (기존 단언 재구성)

| TC / 순서 | 입력·평가 | 관찰 결과 |
|---|---|---|
| SC-R13 / 1 | 승인되지 않은 caller 또는 agent 또는 profile로 각각 호출 | fixture 3종 |
| SC-R13 / 2 | G01에서 호출 권한·프로필 검사 | policy_denied |
| SC-R13 / 3 | Provider 호출 전 종료 | calls=[] (3종 전부); §4.2 |
| SC-R15 / 1 | 필수 /lesson/summary 없는 합성 latest | fixture 원문 |
| SC-R15 / 2 | CODE 필수 값 탐색 실패 | MISSING_FACT, NEEDS_INPUT |
| SC-R15 / 3 | 실패 사유 및 USER 소유 반환 | NEEDS_USER/NOT_READY, §4.2; 실제 사용자 전달 미검증 |

각 단계는 소스 및 단언 재구성이며 별도 trace 로그가 아니다. 보정 피드백·후속 후보·동일 기준 재평가 없음.

## 8. 결과 요약

### 8.1 확인 결과 및 제한

2026-12-22 08:46 KST main CI `20fa4229`에서 648개 PASS, 1개 SKIP, 1개 warning(7.13초). 그 중 AI 런타임 29개 및 변환 엔진 32개가 각각 전부 PASS했다. 해당 코드의 검증·차단·재호출 금지, 대역 배치 호출, 결과 유지 및 결정적 HTML 정규화를 확인하는 근거다. 별도 최신 자기 성찰 A/B와 실제 모델 호출은 0건. 실제 시험 로그 및 재현은 §4·6.3 참조.

| 분류 | 근거 및 한계 |
|---|---|
| 실제 실행된 테스트 | 현재 CI 61개 관련 회귀 케이스 통과; 648 전체의 부분집합 |
| 과거 논리·합성 검증 | TASK-072 12/18 MA A안 가드 13/13, R05 I2 합성 인계 10/10, 전이 31/31 등은 과거 논리 설계 증빙. 현재 실제 AI 보정 시험으로 합산하지 않음 |
| 과거 STEP3 PREP/RB03 | 기존 PREP 결과서 및 과거 초기 모델 비교 기록은 동일 현행 구현/모델의 A/B가 아님. 최신 실모델 결과로 재사용하지 않음 |
| 실모델 자기 성찰 | 피드백 보정 반복 NOT_IMPLEMENTED; A NOT_RUN / B NOT_APPLICABLE, 양쪽 실행 0건, 효율 및 채택 미판정 |
| 전문 AI/MA 실제 연결 | 실제 스키마·프로필·운영 정책 및 업무 연동 미확보 |
| 실제 외부 업무·Auto-Healing | 범위 밖; STEP4 결과서에서 별도 평가 |

### 8.2 발견한 구현 정합성/측정 한계

| 항목 | 현행 근거 / 미검증 사항 | 처리 |
|---|---|---|
| G08 | runtime.py L155~180에서 Provider 응답 반환 시 usage_known=True가 되어 input/output=None인 정상·오류 응답에서도 예약 해제 가능. 기존 test_g08_unknown_usage_retains_reservation_until_reconciled는 예외 유실 경로이고, test_known_usage_is_distinct_from_unknown도 TimeoutError 경로다. reconcile의 used_tokens 실제 정산 사용 미확인 | **코드 정적 발견, 실제 해당 경로 시험 NOT_RUN.** 부분/전체 None 응답·예외 및 정산 정책 실증 필요. 통과한 예외 시험과 혼동하지 않음 |
| A2 4단계 역검증 | 현재 _grounded의 목록/index/원문 포함 검사 존재. task_id 중복/미요청, bucket 의미, evidence_quote·source_pointer 정확성, 원문 외 숫자·쌍 제약 전수 검증은 미입증 | R04 기존 정본과 운영 profile/rules 연결 확인 후 평가; 기존 test PASS 범위로 한정 |
| 실제 보정 상한 | 승인된 반복 보정 코드 없음 | 신규 반복 상한을 임의 지정하지 않음; 실제 허용 보정 여부 확인 전 A/B 미실행 |
| 추적 로그 | CI 파일별 실행 결과 및 해당 단언만 확보, 개별 trace/node 시간 없음 | 기존 안전 로그와 실제 경로의 추적 근거 확보가 필요; 가짜 로그 작성 금지 |
| DB·API 정합 | v0.2 §7.3/8.4 pins(lesson_updated_at vs lesson_version 등), 운영 규칙/물리 형식 차이 | 기존 계약 담당 확인; 시험을 위해 임의로 구현 변경하지 않음 |

### 8.3 강사 가이드와 R01 개정안 자체 점검

| 필수 목차(8개) | 반영 내용 | 판정 |
|---|---|---|
| 1 목적·범위/로직 | 기존 역할·평가 경로 및 재시도/보정 구분, 그래프 | 작성 완료; 실제 보정 루프 미채택 |
| 2 환경·조건·합격 기준 | 실제 CI 환경·고정 버전, 기존 단언, A/B 사전 고정 항목 | 작성 완료; 운영 모델·최종 fixture 및 상한 미확정 |
| 3 시나리오별 비교 | 기존 21개 대표 회귀, 별도 A/B 계획 6개 | 회귀 근거 연결 / A NOT_RUN / B NOT_APPLICABLE |
| 4 추적 증빙 | job·run·파일·개별 단언 및 안전 정책 | CI 및 27개 TC 인덱스 확보 / 실제 노드 trace 미확보 |
| 5 종료·비용·성능 | 전체 분모와 대역 통계, 실모델 미측정 분리 | 회귀 통계 작성 / 실모델 미측정 |
| 6 테스트 실행 기록 | 기대·관찰·판정, 실제 CI 명령/재현 | 기존 시험 결과 확인 / 신규 A/B 0 |
| 7 실행 추적 샘플 | 실제 단언 및 소스 순서 재구성, 미실행 표시 | 제한적 증빙 / 시간순 실제 A/B trace 없음 |
| 8 결과 요약 | 실제·과거·미실행·한계 및 남은 검증 | 작성 완료 / 최종 제출 확정 대기 |

| 강사 제출 전 체크(22쪽) | 결과 |
|---|---|
| 여덟 칸 및 팀 기준 | 충족 |
| 합격 기준 사전 작성 | 기존 단언·정본 기준 확인; A/B는 실행 전 고정 필요 |
| 정상·탐지 후 보정·이관 사례 | 시나리오 포함; 실제 피드백 보정/이관 A/B 미실행 |
| 동일 입력 초기/최종 A/B 비교 | 미충족(NOT_RUN) |
| 종료 사유·전체/통과/이관·토큰·시간 | 회귀 통계 확인, 실모델 분모/비용/시간 미측정 |
| 비밀 없는 실제 추적 증빙 | CI 로그 확보, 실제 단계 trace 미확보 |
| 3·4·6·7절 TC 연결 | 문서 추적 27/27, 실제/미실행 구분 |

R01 개정안의 실제 보정 경로만 평가, 별도 시험용 구현 금지, 코드와 AI 보정 구분, A/B 조건 및 전체 분모, 미실행 0 대체 금지, 과거 RB03 혼합 금지, 기존 운영 계약 유지 조건을 준수한다. 단 실제 A/B 실행·증빙 확보 조건 자체는 충족하지 못했다(A NOT_RUN, B NOT_APPLICABLE). 효용 및 채택은 판단 보류이며, 입증되지 않은 개선을 이유로 보정 기능을 채택하지 않는다.

### 8.4 보완 사항 8개 재점검

| No. | 발견 사항 | 현재 반영 및 재검증 판정 | 남은 부분 |
|---|---|---|---|
| 1 | CR 기준별 시험 근거 누락 | §2.4 CR 10/10 연결; SC-R13/14 등 추가 | CR-09/10 실제 보정·통합 검증 미충족 |
| 2 | SG 전이 근거 매핑 부족 | §6.4 설계 ID 25/25 전수 매핑 | 개별 SG 독립 시험 0/25, NOT_RUN |
| 3 | 코드 수정 전후 및 동일 검사 근거 | §3.1·7.1 HTML 초기/최종과 검사 순서 명시 | 실제 피드백 및 비어 있지 않은 제약 재검사 사례 미입증 |
| 4 | 미구현/미실행 구분 | 판정 용어와 A/B 각 표 정리 | A 운영 시험 NOT_RUN, B NOT_APPLICABLE |
| 5 | 후속 fixture와 조건 구체성 | §3.3 6개 문서 시나리오·기준·준비 명시 | 실제 비교 fixture SHA·운영 설정 확정 및 실행 대기 |
| 6 | 권한/사람 이관/실패 사례 | §3.1·4.2·6.1 기존 9개 대표 증빙 추가(총 21) | 실제 사용자/운영자 전달 및 통합 경로 NOT_RUN |
| 7 | TC별 추적 증빙 | §4.2 고정 함수 링크, §7.4 27/27 인덱스, §7.5 추가 샘플 | 실제 개별 trace·시간·피드백 및 수정본 미확보 |
| 8 | 구현 정합성/상위 단계 연계 | §8.2·8.5 정적 발견/실행 근거/이력 분리 | 정산·인용 역검증·핀·운영 연동 확인 대기 |

문서상 가능한 8개 보완 영역을 모두 반영했다. 실제 기능이나 실행 증빙이 필요한 사항을 해결 완료로 표시하지 않는다.

### 8.5 상위 단계 정합성 및 후속 검증 인계

| 범위 | 기존 합의와 연결 | 후속 확인(신규 기능 제안 아님) |
|---|---|---|
| STEP1 | IMPLEMENTATION-BASELINE의 계획 proposal-v1.2 (고정 61c99e845dde2aaa299dbdbe5577b478bc75c3e0): 반복 레슨 등록 지원, 변환·검증 및 등록/수정 목적만 참조. 미채택 제안을 확정 계약으로 취급하지 않음 | R01: 채택 범위 확인 |
| STEP2 | OpenAPI 17.5, DB V12, FILE-01, Operations V03/Registry V02 및 AI 공통 계약이 우선. §8.2 pin 및 물리 형식 차이 유지 | R01/R03/R04 해당 정본과 대상 키·규칙·Reference 핀 대조 |
| STEP3 | 동일 폴더 v0.2 그래프 SHA 및 25 SG, 자기 성찰 10 CR, 실제 A/B 조건 유지 | R03: G08 사용량 None 및 정산, 실제 MA 연결/시험 확인; R04: A2 운영 규칙·4단계 인용 검증 확인 |
| STEP4 | 전문 AI S04 후보 전달/검증, R05 가드레일 및 Auto-Healing은 구분. 이전 논리 검증은 증빙 이력일 뿐 실제 연동 결과 아님 | R05/R01: 승인 보존·미전송·독립 검증 및 업무 연결 확인; 통합 설계용 현황 전달 |

G08은 정적 위험(응답 수신 시 usage_known=True, None 사용량 및 reconcile의 used_tokens 실사용 확인 필요)과 실제 PASS한 예외 경로를 분리한다. A2는 현재 목록/index/원문 부분 문자열 검사로 정확 quote/source_pointer 검증 전체를 입증하지 못하고 중복 task_id의 응답 매핑도 확인 필요하다. 이 두 항목은 실제 실패 재현 결과가 아닌 소스 대조 발견이다. 팀 담당자는 기존 계약의 허용 범위를 확인한 후 후속 검증 여부를 결정한다.

최종 판단: **결과서 v0.2 문서 보완 및 기존 코드 회귀 증빙 재검증 완료. 자기 성찰 로직 효과 검증과 최종 제출 완료는 선언하지 않는다.** 실제 허용 보정 기능이 없으면 NOT_IMPLEMENTED/NOT_APPLICABLE로 유지하며, 별도 기능 추가 여부는 R01과 팀의 명시적 결정 사항이다. 실제 보정 경로가 생긴 경우에만 동일 기준으로 실행·재현 증빙을 보완한다.

---

### 근거 문서 (고정 리비전)

- [강사 자기 성찰 테스트 결과서 가이드](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/guidelines/instructor-snapshots/snapshots/5f45ac51257f2111c3293ebcc66c2eca934d05f5/Lecture/FinalProject/Doc/Step3/자기성찰_테스트결과서_가이드.html)
- [R01 자기 성찰 테스트 결과서 개정안](https://github.com/ik-e/chaja-you/blob/7066f9ae8488c5417a0f2874b8ac464cff688c62/docs/step3/submission-20261221-guide-review/자기성찰_테스트결과서.md) · [R01 작성 계획](https://github.com/ik-e/chaja-you/blob/7066f9ae8488c5417a0f2874b8ac464cff688c62/docs/step3/submission-20261221-guide-review/README.md)
- R03 상태 전이 그래프 설계서 v0.2: [같은 폴더의 개정 설계서](R03_STEP3_단일에이전트_상태전이그래프_설계서.md), SHA-256 `6b414d0edc4a9d53115e7f59feab6100b6a1db826ce1d281efacea160f9a4688` (개인 문서, GitHub 미반영).
- [IMPLEMENTATION-BASELINE](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/api/IMPLEMENTATION-BASELINE.json) · [AI 공통 계약](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json) · [AI 가드레일](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json)
- [AIRuntime](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/ai/runtime.py) · [ConversionEngine](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/engine.py) · [PreparationService](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/service.py)
- [TASK-072 최종 검증](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_final-closeout-20261218.md) · [TASK-076 인계](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-076_handoff-20261221.md) · [이전 PREP 결과서(이력)](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/step3/자기성찰_테스트결과서.md)
- [R04 TASK-073 v0.8 §5.3](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R04/workspace/2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.8.md)
- [CI run 50928439143 / job 157214385510](https://github.com/ik-e/chaja-you/actions/runs/50928439143/job/157214385510)

v0.2 끝. 본 문서 작성 중 소스코드 수정, 신규 시험 코드 작성, 실모델 유료 호출, 외부 플랫폼 실행 및 GitHub 반영은 하지 않았다.
