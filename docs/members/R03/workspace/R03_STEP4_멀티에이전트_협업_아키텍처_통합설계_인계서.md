# 찾아YOU — STEP 4 멀티 에이전트 협업 아키텍처 설계 입력서 (R03 → R01)

| 항목 | 내용 |
|---|---|
| 작성자 | R03 최두나 |
| 작성일 | 2026-12-22 (KST) |
| 문서 버전 | v0.1 · DLV-07 통합 설계용 담당 영역 인계 |
| 대상 | TASK-072 논리 설계, TASK-076 내부 구현, STEP3 DLV-05/06 v0.2 |
| 구현/CI 기준 | main `20fa422970d09ca40ee773d2ce573ba8ac91a376` |
| 문서 브랜치 | `r03/implementation-20261221` @ `ee88e59c7bf4e2a9785eeb51b3ca92047abccac8` (main 대비 STEP3 문서 2건 추가) |
| 적용 정본 | IMPLEMENTATION-BASELINE: OpenAPI 17.5, DB V12, FILE-01, Operations V03 / Registry V02, 모듈 계약 및 AI-RUNTIME-CONTRACTS/GUARDRAILS |
| 범위 | R03의 설계·구현·검증 사실 제공. R01이 전체 DLV-07 통합 작성. R05의 DLV-08/09나 R04 설계·구현 완료 판정을 대행하지 않음 |

## 1. 협업 목표와 시스템 경계

레슨 강사가 한 번 확정한 레슨 정보를 여러 플랫폼에 활용할 때, 플랫폼 규격 변경으로 잘못된 입력이나 대행 실행이 발생하지 않도록 **기준 관리·후보 생성·검증·승인·실행·결과 확인을 구분**한다.

R03의 AI 책임은 MA(Reference 의미 매핑) 및 전문 AI S04(예외 대응 계획 후보)와 공통 AIRuntime이다. A2의 의미 변환 정책은 R04 담당이며 R03은 백엔드 D2 변환 경로 및 공통 호출 틀의 구현을 담당한다. R05는 외부 대행 실행·독립 검증 권한을 담당하고 R01은 공통 계약과 조정 흐름을 통합한다.

- 판단(J), 업무(W), 검증(V)은 STEP3의 기능 관점이지 각각 다른 LLM이나 프로세스가 아니다.
- MA/A2/S04 세 계약은 논리적 AI 역할이다. 이들이 한 요청에서 반드시 순차 호출되거나 3개의 독립 모델로 동작하는 것은 아니다. 현재 멀티 에이전트 종단 실행의 구현·효과는 미입증이다.
- 코드 우선, 허용된 모델 호출만 선택, 후보는 권한 아님, 외부 쓰기는 승인된 코드만. 독립 검증은 코드로 수행한다.
- 본 문서를 이유로 Supervisor LLM, 별도 검증 LLM, 자동 성찰 반복, 신규 Tool, DB 컬럼 또는 API를 추가하지 않는다.

## 2. 역할 카드 (강사 가이드 7쪽의 4요소)

| 역할·담당 | 책임 / 하지 않는 일 | 입출력 계약 (논리) | 허용 Tool·권한 | 종료 조건·한도 |
|---|---|---|---|---|
| P1/P2 Reference 조회 코드 · R03 | 플랫폼 및 동일 세대 snapshot 반환; 변경 확정·외부 쓰기 안 함 | 플랫폼·목적·대상 → ReferenceSnapshot 및 지원 상태 | 신뢰된 Reference 저장소 조회 | 조회 성공/기준 없음/실패; 불명 시 사용 차단 |
| P3/MA · R03 | 관측-기준 비교, 코드 미해결 의미 매핑 및 변경 후보 제안; AI가 병합·저장·실행하지 않음 | MA 입력/출력 §3.1 | 모델 Tool 0; 관측은 권한 있는 읽기 코드 | 후보 또는 HOLD/실패/불명. 모델 retry 0; 운영 호출 수·예산 프로필 미확정 |
| P4 · R03 | 구조·규격·관측 근거 검사, 신규 버전 저장/복구; 동작 성공을 저장으로 확정하지 않음 | candidate/evidence/basis → ReferenceSnapshot 또는 오류 | 신뢰 코드의 DB 조회/신규 INSERT | 검증·저장 후 digest/최대 버전 재조회; 불명은 확인, 확정 실패는 보고 |
| D2/A2 · R04 정책, R03 백엔드 구현 | 확정 latest로 코드 우선 변환, 미해결 의미 처리 및 근거 검사; 승인/모델 자유 생성/외부 쓰기 안 함 | §3.2, full review projection 및 서버 보관 PreparedInput | A2 모델 Tool 0; 준비 코드는 승인된 DB/규칙/Reference 사용; W01 외부 브라우저 0 | 플랫폼 배치 0~1 모델 호출; COMPLETED/NEEDS_USER/FAILED 등 결과·readiness 분리, 부적합 보류 |
| 전문 AI S04 · R03 | 두 기준 실패 시 허용 범위의 PlanProposal/HOLD 제안; 실행·승인·독립 검증 권한 없음 | §3.3 | 모델 Tool 0; 추가 관측은 승인된 읽기 코드 | 후보/HOLD/실패/불명; 자동 retry 0, 운영 호출 상한·예산 미확정 |
| AIRuntime · R03 | G01~G08 공통 관문 및 Provider 호출, 결과/사용량 안전 반환; 모델에 DB/브라우저 권한 부여 안 함 | Invocation & AgentProfile → InvocationResult (§4) | 허용된 Provider 1회 제한 요청; 직접 Tool 없음 | ok 또는 policy_denied/capacity_exceeded/timeout/provider_failure/invalid_output/unknown |
| D3·업무 제어 · R01 통합 및 담당 코드 | 확정 준비안·정확 승인 연결, 순서·상태·권한 관리; 후보를 승인으로 취급하지 않음 | PreparedInput/target/pins/사용자 확인 → ApprovalScope | 기존 승인·작업기록 계약만 | 승인/재준비/재승인/보류 |
| D4~D7/D8 · R05와 통합 코드 | 접근 확인, 승인 범위 실행, 독립 효과 확인, 오류 피드백; 불명 효과의 재쓰기 금지 | ApprovalScope/PreparedInput/Reference/접근·실행 근거 → AttemptEvidence/VerifiedEffect 또는 실패 | 승인된 제한 실행 및 읽기 코드 | 성공/실패/불명; 검증 전 성공 단정 금지 |

위 표는 통합 설계용 역할 책임이다. MA/S04 도메인 프로필과 전체 연동 스키마는 실제로 확인된 구현이 아니다. 공통 Python dataclass와 JSON Schema의 실제 경계와 강사 예시 Pydantic 스키마를 혼동하지 않는다. 기존 채택 스키마를 재사용하고 미확정 형식은 R01이 정본대로 확인한다.

## 3. 핵심 인계 계약 및 협업 구조

### 3.1 MA / Reference 관리 (R03)

| 계약 | 입력 / 출력·소비자 | 통제 및 예외 |
|---|---|---|
| P2 | platform_id, purpose, 조건부 target → ReferenceSnapshot (D2/D3/D1/P3) | 기존 최대 Reference 버전, anchor와 세대 행 구분, 목적별 지원 및 권한 검사 별도 |
| P3 → MA | scoped base, observed projection, target candidates, scope, evidence IDs, 허용 change types | 코드로 의미 매핑 불가할 때만; 관측 부족은 HOLD. AI가 입력 밖 근거/대상 생성 금지 |
| MA → P3/P4 | mapping_status, 조건부 target_ref, before/observed/proposed, evidence_ids, uncertainty_reason, concise_rationale | 코드 diff/merge, 구조·규격·근거 검증; 정확 wire/enum은 프로필 확인 필요 |
| P4 → Reference 저장소 | context, platform_id, candidate, evidence, basis → 저장·조회 snapshot | homepage_url 그룹 직렬화 및 최대 버전 재확인, max+1 INSERT, readback digest/최대 일치. AI 직접 쓰기 없음 |
| R03 → R04/R05 | 기존 O2 변경 통지 및 O3 binding 영향(논리 계약) | 이전/신규 버전·row·digest·변경 영역·근거/필수성. 통지는 신호일 뿐 사용 허가 아님 |
| R04 → R03 | I8 익명 보완 신호, I9 Reference 사용 실패 | 적용 버전·필드·binding·오류·근거; 사용자 ID/레슨 원문 제외. 신호만으로 기준 수정 금지 |

주기 관측은 Reference만 매일 00:00, 이전 run 미완료 시 겹치는 run 시작 금지. R04/R05 사용 시점 실패는 동일 범위 재관측의 별도 트리거이며 사용자 등록물의 정기 관측을 이 계약에 추가하지 않는다. 저장은 활성화(max version)이며 비활성본/활성 pointer/CAS generation을 도입하지 않는다. 저장 전 구조·규격·근거 검사와 사용 시점 실제 동작 검증은 다르다. R04/R05 dry-run은 보조로만 사용한다.

### 3.2 D2/A2 → R05 정상 인계

- 전제: 사용자 확정 latest, CREATE/UPDATE, 정확 snapshot/support, 대상 및 업무 권한, 규칙 고정. 정상 경로 전 열린 겹침 incident를 조회(O2)하여 OPEN 또는 조회·범위 판정 불명 시 PREVIEW_ONLY.
- A2 입력: meta / untrusted_sources / tasks[]. 허용 작업 INDEX_CLASSIFY, CHOICE_SELECT, SPAN_QUOTE만. 결과: task_id별 index/bucket, selected_label/evidence_quote, source_pointer/quote_span. 코드의 4단계 역검증 후 PlanItem 구성.
- D2 출력: run_status, readiness, 대상/후보, full items[], full unresolved[](사유/owner/impact), 내부 pins 및 reference_signals/use_failure_feedback, error. 사용자 검토 투영과 서버 보관 PreparedInput은 구분한다.
- D2 → D3/D4/D5: PlanItem(field_id, binding, value, value_type, produced_by, sources, status, when_runtime_checks), pins(lesson_id, latest_digest, lesson_updated_at, platform_id, reference_version, reference_digest, rules_blob; UPDATE의 target_url, applied_digest). 물리 계약은 R01 XMB/Operations 정본 사용.
- COMPLETED + READY_FOR_APPROVAL은 승인 가능 상태이지 승인 자체가 아니다. D3에서 정확한 준비안과 사용자 확인을 연결한 후 R05가 전송 직전 현재 기준·대상·값·효과·범위·성공 기준을 재검사한다. 기존 승인 유지 여부는 동일성이 입증될 때만 인정, 불명/차이는 재준비·재승인/보류.
- 실제 코드의 lesson_version vs 정본 lesson_updated_at, anchor vs 세대 행, materials_digest 추가, rules_blob 누락 경로 가능성은 §7에서 명시한다.

A2의 변경 대응 중심 축소 방향은 상세 계약 반영 대기 중이다. 현행 D2 의미 변환을 기준으로 하며 영구 규칙 변경 후보 생성 기능을 임의 추가하지 않는다.

### 3.3 R05 실패 피드백 ↔ R03 전문 AI S04

| 인계 | 입력·출력 | 검증/권한 |
|---|---|---|
| R05 → P3 (기존 I2) | goal/scope, 실제 Reference row/version/digest, 실패 단계, 기대·관측 결과, 관측 시각·마스킹 근거, 전송 상태 및 근거 | 정확한 동일 범위 재관측; 전체 DOM/인증정보·session_handle/승인값 원문 미전달 |
| P3/P4 복구 | 직전 기준의 동일 범위 사용 가능 근거 → 직전 pages 복제 신규 버전 | 두 기준 실패/관측 불명 시 정상 범위 차단·운영자 보고; 저장 실패 결과 불명은 재조회 |
| O4 incident 인계 → S04/R05/운영자 | incident, 플랫폼/영향 범위, 현재·이전 Reference 실패 근거, 가린 evidence refs | 현재/이전 사용 가능 Reference 모두 동일 범위 실패, 쓰기 복구는 NOT_SENT 입증; 미입증이면 실행 금지 |
| 전문 AI S04 | incident/work/goal refs, 승인 대상·값 참조, 실패 증거, 마스킹 관측, 범위·예산 → PlanProposal 또는 HOLD | ordered actions/evidence/expected observations/unknowns/유효·예산 정보. 정확 물리 매핑은 XMB-05 및 R05 계약 |
| O5 → R05 | 후보·근거 참조, 동일 대상 확인 기준, 유효기간·예산 | 운영자 허용 + R05 독립 검증 + 지원 업무/권한 + 동일 승인 대상·값·효과·범위·성공 기준 일치 + 미전송 입증. 후보=권한 아님 |
| R05 → R03 | 결과·근거·전송 상태 (기존 I6 논리 계약) | 대체 경로 성공은 재관측 신호. 새 버전 저장이나 대체 성공만으로 incident를 닫지 않음; 최대 버전 일반 경로의 원래 실패 해소 확인과 종료 근거 필요 |

R05가 전송 여부/효과를 알 수 없거나 이미 전송했다면 허용된 결과 조회만 수행하며 새로운 쓰기는 금지한다. **전문 AI S04는 시스템 중단 작업 복구 시퀀스 S04와 별개 ID 공간이다.** R03은 AI의 계획 제안까지, R05는 실행/효과 검증 및 Auto-Healing 결과를 담당한다.

※ TASK-072의 I/O 번호는 담당 영역 논리 인계 식별자다. 공통 모듈 O1(기록)/O2(조회) ID와 이름이 겹칠 수 있으므로 R01은 namespace 및 정본에 맞춰 구분한다. 위 계약표가 추가 API 정의를 뜻하지 않는다.

## 4. 협업 패턴 및 공통 실행 제어

| 패턴 | 채택 근거 / 제한 |
|---|---|
| Sequential | D2 준비→사용자 승인→R05 제한 실행→독립 확인. 정확한 선행 상태를 코드로 통제 |
| Router(코드) | P3 관측/변경, D2 CREATE/UPDATE 미해결 작업, 외부 업무 예외 S04에 각 계약별 조건으로 라우팅. LLM 임의 라우팅 아님 |
| Handoff | Reference 변경 영향·사용 실패·incident·PlanProposal·근거 인계. 출력 검증 및 권한은 각 소비 코드가 재확인 |
| Fail Fast | 권한·필수값·동일 기준·전송 여부 불명, 검증 불가 시 승인/쓰기 차단 |
| Required/Optional·부분 결과 | D2에서 AI 실패 시 기존 CODE 항목을 보존하고 AI 항목 보류. 실행 가능성은 필수 조건에 따라 별도 판정; 부분 결과를 성공으로 위장하지 않음 |

Parallel+Join 또는 Supervisor–Worker LLM 구조는 채택/구현 근거를 확인하지 못했다. 병렬 모델 실행을 제출 목적으로 추가하지 않는다.

공통 AIRuntime 진입은 신뢰된 caller/agent/profile(G01), 도메인 전제(G02), 입력 최소화·schema·민감정보·입력량(G03), concurrency/token reserve(G04), 제한 Provider 호출(G05), deadline/출력검사(G06), 후보만 반환 및 코드 도메인 검사(G07), 종료 사용량 정산(G08) 순서다. Invocation/AgentProfile/InvocationResult는 실제 Python dataclass; agent별 JSON Schema 검사는 공통으로 지원하나 운영 MA/A2/S04 스키마·Provider 연결은 미완료. 자동 모델 retry 0, fallback 및 별도 피드백 재생성 루프 미채택. 소스 기본 한도(global 4, 계정 1, pool 100000, A2 30초)는 운영 확정값이 아니다.

### 4.1 협업 구조도 (논리 설계)

```mermaid
flowchart TD
    C["R01 통합 제어 흐름 (코드)"]
    REF["R03 P1/P2 기준 조회"]
    P3["R03 P3 관측·비교 (코드)"]
    MA["R03 MA 의미 매핑 (후보)"]
    P4["R03 P4 검증·저장 (코드)"]
    D2["D2 준비·변환 (R04 규칙 / R03 구현)"]
    A2["R04 A2 의미 작업 (후보)"]
    V["D2 코드 검증·준비 결과"]
    AP["D3 사용자 승인"]
    EX["R05 실행 관문·업무 D4~D6"]
    VR["R05 독립 관측/효과 검증 D7"]
    S["R03 전문 AI S04 (후보/HOLD)"]
    F["보류·실패·사람 검토 / 불명 시 읽기만"]
    DB[("최대 Reference 버전 및 기존 업무 기록")]
    C --> REF --> D2
    REF --> P3
    P3 -->|의미 미해결만| MA -->|검증 후보| P4
    P3 -->|검증 후보| P4 --> DB
    DB -->|기준 조회| REF
    D2 -->|미해결 허용 작업만| A2 --> V
    D2 -->|코드 우선| V
    V -->|준비 가능| AP --> EX --> VR
    P3 -->|관측 부족/실패| F
    V -->|부적합/미해결| F
    EX -->|Reference 실패 근거| P3
    P3 -->|두 기준 동일 범위 실패 + 선행조건| S
    S -->|후보, 독립 검증 전에는 실행 불가| EX
    S -->|HOLD/거부| F
    EX -->|권한/검증 실패 또는 전송 불명| F
    VR -->|효과 불명| F
```

마지막 S04→EX 간선은 기존 R05 별도 예외 관문으로 후보 인계하는 의미이며 기존 쓰기 재실행/성찰 반복을 뜻하지 않는다. 그림의 P3/P4·MA·S04 업무 연결은 설계 경로이고 실제 연결 완료를 나타내지 않는다.

### 4.2 정상 및 실패 인계 시퀀스 (논리 계약)

```mermaid
sequenceDiagram
    participant C as 업무 제어 코드
    participant R as R03 Reference
    participant D as D2/R04 규칙
    participant A as A2 공통 런타임
    participant U as 사용자 승인
    participant E as R05 실행·독립 검증
    C->>R: 정확 snapshot/support 조회
    R-->>C: row/version/digest 및 지원
    C->>D: 확정 latest + 기준 + 업무 범위
    alt 허용 미해결 의미 작업 존재
        D->>A: 제한 tasks (배치 0~1회)
        A-->>D: 후보/실패
    end
    D->>D: 코드 검증·핀·미해결 사유
    D-->>C: full review 결과
    alt COMPLETED 및 READY_FOR_APPROVAL
        C->>U: 정확한 준비안 확인
        U-->>C: 승인 또는 거절
        C->>E: 승인 범위·서버 보관 PlanItem/pins (승인 시만)
        E->>E: 최신 기준·incident·권한·효과 전제 검사
        alt 전제 충족
            E->>E: 승인된 코드 실행 및 독립 확인
            E-->>C: 결과/실패/불명
        else 전제 부족
            E-->>C: 보류·재준비/재승인 또는 읽기 확인
        end
    else 정보 부족 또는 검증 실패
        C-->>U: 사유 및 필요한 확인
    end
```

```mermaid
sequenceDiagram
    participant E as R05 실행/관측 코드
    participant R as R03 P3/P4
    participant S as R03 전문 AI S04
    participant O as 운영자 및 R05 관문
    E->>R: I2 가린 실패 근거·버전·scope·전송 상태
    R->>R: 동일 범위 재관측 및 직전 기준 사용 가능 확인
    alt 직전 기준 사용 가능
        R->>R: 검증 후 max+1 복구 저장, readback
        R-->>E: 변경 통지 (소비 직전 최신 직접 조회)
    else 두 기준 동일 범위 실패
        R->>R: incident·정상 경로 차단·운영자 보고
        alt 쓰기 복구의 NOT_SENT 입증 및 허용 전제
            R->>S: 제한 관측·승인 참조·실패 근거·scope/budget
            S-->>O: PlanProposal 또는 HOLD
            O->>O: 후보·권한·운영자 허용·동일성 독립 검증
            O-->>E: 허용된 후보만 기존 실행 관문으로 인계
        else 전송/효과 불명 또는 금지
            R-->>E: 보류, 결과 읽기만 가능
        end
    else 관측 불명
        R-->>E: UNKNOWN/보류, 확인 필요
    end
```

## 5. 상태 공유 및 기록

- ReferenceSnapshot: platform_id(anchor), row_id(세대 행), version(reference.version), digest, reference, homepage_url. homepage_url 그룹 최대 reference.version이 활성본이다.
- D2의 확정 latest와 준비 결과, PlanItem/pins 및 approval은 서버 신뢰 계약의 동일성 확인을 통해 전달하며 임의 교체 금지.
- incident/work/goal/실행/근거 참조는 기존 작업 기록·정본 계약을 사용한다. V12 operations의 REQUEST/RESPONSE/TASK/END, record_refs, data 등 기존 물리 구조를 유지한다. END 결과 SUCCESS/FAILED/UNKNOWN과 역할 단위 후보/보류 상태는 다르다.
- Step3 SG-J00~06, SG-W00~09, SG-V00~07은 내부 역할 노드 ID(총 25개). 동일 ID를 Step4 인계 경계에 대응한다. 실 실행 trace와 문서 TC를 혼동하지 않는다.
- 모델 로그는 호출 ID 및 안전한 사유·근거 참조만. 원문, 비밀, 세션 인증정보, 민감 식별값을 제외한다. CI run/job은 개별 업무 trace_id가 아니다.
- 별도 graph checkpoint/thread ID, 공유 에이전트 메모리, 실행 상태용 신규 DB 컬럼은 임의로 만들지 않는다. 휘발성 호출 상태와 정본 업무 기록은 분리한다.

## 6. 구현 및 검증 근거 (고정 커밋)

| 영역 | 설계/구현 상태 | 확인된 근거 / 제한 |
|---|---|---|
| P1/P2 | 조회 및 snapshot 구현 | reference/service.py, test_reference.py; 최대 버전/지원 근거 일부 검증 |
| P3/P4, MA | 논리 설계 완료, 실제 모니터링·후보 저장/복구 및 MA 업무 연결 미구현/미확인 | TASK-072 과거 논리·합성 검증: MA A안 13/13, I2 합성 인계 10/10, 전이 31/31. 실제 모델/플랫폼 연동 시험 아님 |
| D2/A2 | PreparationService/ConversionEngine 및 호출 틀 구현 | preparation/service.py, preparation/engine.py; 합성 규칙·FakeAI. 채택된 플랫폼 rules와 운영 Provider/profile 미연결 |
| AIRuntime | 공통 Python 관문 구현 | app/ai/runtime.py, test_ai_runtime.py 29/29 PASS |
| 변환 코드 | 기존 합성 회귀 확인 | test_conversion_engine.py 32/32 PASS, G01/G02 차단·허용값 검사·정상 코드 경로·HTML 정규화·안전 반환 등 |
| 전문 AI S04 | 논리 계약 존재, 실제 호출 및 R05 독립 관문 연결 미구현/미확인 | TASK-072 합성 인계; work_recovery.py 시스템 S04와 구분 |
| 역할 간 종단 협업 | 개념 설계, 독립 종단 그래프 실행 미입증 | Step3 v0.2 SG 25/25 문서 추적, 실제 SG 독립 시험 0/25 |
| 자기 성찰 | 결정적 평가·HTML 정규화 일부 구현, 허용 피드백 반복 미구현 | DLV-06 CR 10/10, TC 27/27 문서 연결; 21 대표 회귀(61건 부분집합), A NOT_RUN / B NOT_APPLICABLE |

main CI 2026-12-22 08:46 KST: **648 passed, 1 skipped, 1 warning, 7.13초**. 관련 61건은 전체의 부분집합이다. 실모델·실제 외부 플랫폼 쓰기·멀티 에이전트 종단 효과·자기 성찰 A/B는 미측정. 별도 제품 시험을 이번 인계 작성 중 재실행하지 않았다. [CI run 50928439143/job 157214385510](https://github.com/ik-e/chaja-you/actions/runs/50928439143/job/157214385510)

## 7. R01 통합 설계 반영 시 확인할 항목

| 항목 | 현행 차이·잔여 확인 | 담당 협의 및 판정 |
|---|---|---|
| MA/P3/P4 및 전문 S04 | 도메인 호출·schema·실제 검증 연결 미구현/미확인. R01 XMB와 소비자 정합 필요 | R03/R01/R05. 후속 연동 및 시험 NOT_RUN |
| A2 계약 | task_id 중복/미요청, bucket 의미, 정확 evidence_quote/source_pointer, 원문 외 숫자·쌍 제약 역검증 전수 미입증 | R04/R03. 승인된 운영 규칙/프로필 및 역검증 시험 |
| G08 | runtime.py 168행 Provider 응답에서 usage_known=True; token None 경계에서 예약 해제 가능. reconcile 실제 used_tokens 정산 미확인 | R03/R05. 정적 위험이며 해당 실패 재현 NOT_RUN; 예외 유실 시험 PASS와 구분 |
| pins/식별 | 정본 lesson_updated_at vs 코드 lesson_version, anchor vs reference_row_id, materials_digest 추가, rules_blob 필수성 | R01/R03/R04/R05 정본·D3/W03 소비자 확인 필요 |
| STALE/incident | 최신 기준 재조회, 겹침 incident, 승인 동일성, 미전송, 효과 불명 시 조회만 | R01/R05/R03 통합 경로 및 실제 시험 필요 |
| 운영 한도/종단 증빙 | 실제 profile·모델/version·시간·비용·trace 미확보, 역할 분리에 따른 추가 이득 미입증 | R01 통합 기록; 임의 모델/상한 결정 금지 |

위 항목은 기존 계약의 검증·정합 확인 사항이며 신규 기능 제안이 아니다. Pydantic 형식 예시는 강사 가이드에 있으나 현행 실제 dataclass·JSON Schema 경계를 사실대로 기술한다. 독립 보정 루프·추가 모델·직접 Tool·실행 권한 확대를 제출용으로 구현하지 않는다.

## 8. 강사 가이드 및 통합 문서 교차 연결

| 강사 협업 가이드 | 이 인계서 제공 정보 | 충족/제한 |
|---|---|---|
| 역할·하지 않는 일, 입출력, Tool 권한, 종료 (5~8쪽) | §2~4 | 논리 설계 제공; MA/S04 실제 운영 schema와 독립 흐름 미확인 |
| 분리 이유 (6쪽) | §1/4 권한·검증·추적 중심 | 병렬 실행 및 별도 supervisor 주장 없음 |
| 협업 패턴·실패 정책 (9~10쪽) | §3/4 및 구조·시퀀스 | 순차/코드 라우팅/인계, fail closed 및 부분 준비; 종단 미검증 |
| 성찰·복구·가드레일 구분 (11~22쪽) | §3~7, DLV-05/06 연계 | R05 DLV-08/09 별도; 실제 성찰 효과·복구율 미주장 |
| 시연·기록·점검 (24~26쪽) | §5~7 기존 CI 및 후속 시험 근거 | 실제 정상/오류/이관/위험 경계의 동일 run trace는 후속 |

R01은 11월 Step4 초안의 오래된 CO/KNOW/PREP·I1~I5 배치를 그대로 복사하지 않고 현재 정본의 기능과 역할로 갱신한다. 강사 가이드의 역할·인계·실패·기록 요소를 반영하되 모든 팀 영역의 최종 제출 충족을 이 인계서만으로 단정하지 않는다.

### 고정 근거 링크

- [R03 Step3 그래프 설계서 v0.2](https://github.com/ik-e/chaja-you/blob/ee88e59c7bf4e2a9785eeb51b3ca92047abccac8/docs/members/R03/workspace/R03_STEP3_단일에이전트_상태전이그래프_설계서.md) · [R03 자기 성찰 결과서 v0.2](https://github.com/ik-e/chaja-you/blob/ee88e59c7bf4e2a9785eeb51b3ca92047abccac8/docs/members/R03/workspace/R03_STEP3_자기성찰_로직_테스트_결과서.md)
- [강사 Step4 멀티 에이전트·Auto-Healing 적용 가이드 (기존 Step4 초안 연결본)](https://github.com/ik-e/chaja-you/blob/ec8917c63eb13a3d81d3234220bb346cb666028f/docs/guidelines/instructor-snapshots/snapshots/299a7016748aab57c2de9f03fd38a8b09df4c07e/Lecture/FinalProject/Doc/Step4/멀티에이전트_AutoHealing_적용가이드.html) · [기존 Step4 초안(이력)](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/step4/멀티에이전트_협업_아키텍처_설계서.md)
- [현행 기준 원장](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/api/IMPLEMENTATION-BASELINE.json) · [모듈 계약](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/implementation-guide/04-MODULE-INTERFACES.md) · [AI 활용 경계](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/implementation-guide/06-AI-RUNTIME.md)
- [AI 공통 논리 계약](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json) · [공통 가드레일](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json)
- [TASK-072 최종 검증](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_final-closeout-20261218.md) · [R03 모듈 계약(12/18 논리 자료, V11 이력)](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_R03-module-contract-summary-20261218.md) · [TASK-076 구현 인계](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-076_handoff-20261221.md)
- [구현 서비스/AI 코드](https://github.com/ik-e/chaja-you/tree/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app) · [R03 회귀 시험](https://github.com/ik-e/chaja-you/tree/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03)

**인계 판정:** R03 담당 영역의 통합 설계 입력 제공 완료. 전체 멀티 에이전트 협업 구현·검증·최종 제출 완료 선언은 하지 않는다. 본 문서 작성 과정에서 기존 소스코드 및 Step3 문서를 변경하거나 신규 시험을 실행하지 않았다.
