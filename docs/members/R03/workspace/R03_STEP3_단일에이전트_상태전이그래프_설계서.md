# 찾아YOU — 단일 에이전트 상태 전이 그래프 설계서

| 구분 | 내용 |
|---|---|
| 산출물 | STEP 3 · DLV-05 |
| 작성 담당 | R03 최두나 |
| 작성일 | 2026-12-22 |
| 문서 상태 | 개정 v0.2 · 문서 보완 및 정적 재검증 · 실제 구현/시험 및 제출 확정 대기 |
| 현행 기준 | OpenAPI 17.5 · DB V12 · FILE-01 · Operations V03 / Registry V02 |
| 고정 소스 | R01 STEP3 개정안 `7066f9ae` · R03 구현 브랜치 `20fa4229` |

> 이 문서는 강사 가이드의 9개 필수 항목과 R01의 12월 21일 개정안에 따라 작성한다. 개념 노드와 실제 함수의 대응을 구분하며, 기존 구현 계약을 변경하거나 신규 기능을 채택하지 않는다. 공식 제출·실서비스 수용·실모델 검증·외부 쓰기 또는 운영 활성화 완료를 의미하지 않는다.

## 1. 목적과 범위

찾아YOU는 레슨 강사가 하나의 확정 정보를 바탕으로 플랫폼별 입력을 준비하고, 승인된 외부 업무를 수행하며 그 결과를 확인하도록 지원한다. 플랫폼 규격 변화, 데이터 의미 차이, 외부 작업 예외처럼 코드만으로 판정하기 어려운 경우에 한해 AI가 구조화된 대응 후보를 제안한다.

단일 에이전트의 내부 흐름은 R01 개정안의 **판단(J), 업무(W), 검증(V)** 관점으로 나누어 설명한다. 이 세 역할은 문서상의 기능적 관점이며 각각 독립 LLM 또는 프로세스로 구현되어 있다는 뜻이 아니다. 역할 간 전체 협업 배치·라우팅은 STEP 4 통합 문서의 범위다.

| 역할 | 수행하는 일 | 입력 | 출력 및 반환 대상 | 하지 않는 일 |
|---|---|---|---|---|
| 판단(J) | 기존 기준과 관측·오류 대조, 영향 범위 및 코드 미해결 항목 식별 | 정확한 기준/버전, 관측·실패 근거, 업무 범위 | 대응 필요성, 미해결 항목, 근거 → 업무 제어기 | 근거 없는 변경 확정, 별도 판단 모델 호출 강제 |
| 업무(W) | 코드 우선 처리, 필요한 경우 MA/A2/S04 후보 생성 | 확정 입력, 미해결 항목, 허용 범위, 선행 조건 | 형식 적합 후보 또는 보류·실패 사유 → 검증 제어기 | 외부 제출, 사용자 승인 대행, 모델 직접 Tool·DB 쓰기 |
| 검증(V) | 후보의 형식·출처·제약·권한·효과 대조 | 후보, 독립 검증 기준, 원본/관측 근거 | 적합·거부·불명 및 실패 근거 → 업무 제어기 | 검증을 위한 신규 AI 호출, 승인 범위 확장, 외부 효과 확정의 대행 |

### 대응 대상별 계약

| 대응 대상 | 해당 계약 | AI 개입 조건 | AI 산출물 | 적용 권한 |
|---|---|---|---|---|
| 플랫폼 Reference 변경 | P3 / MA | 코드로 관측 요소의 의미 매핑이 해결되지 않을 때 | 의미 매핑 및 변경 후보 | P4 코드가 구조·규격·근거 검사 후 저장/복구; 사용 시 재검증 |
| 레슨 데이터 변환 | D2 / A2 | CREATE/UPDATE, 확정 latest 및 지원 판정 후 코드 미해결 의미 작업 | 분류·선택·원문 인용 결과 | D2의 코드 검증·준비 결과; 외부 실행은 별도 승인과 실행 관문 |
| 외부 대행 예외 | 전문 AI S04 | 동일 범위에서 현재 및 이전 사용 가능 Reference 모두 실패; 쓰기 복구는 미전송 입증 | PlanProposal 또는 HOLD | R05 독립 검증·운영자 허용·승인 범위 재확인 후 코드만 실행 |

전문 AI S04는 **시스템 중단 작업 복구 시퀀스 S04와 별도 ID 공간**이다. S06 정기 등록물 관측, S07 세션 유지 및 I01 명시적 역변환은 코드 경로이며 새로운 AI 역할을 만들지 않는다.

## 2. 상태·노드·전이

아래 세 그래프는 각 역할의 내부 개념 흐름이다. ID는 8절 전이표와 동일하며, 실제 구현 함수의 이름은 8절에서 별도로 대조한다. 예외 출구는 각 그래프에 포함한다. 현재 채택된 업무 계약에는 자동 모델 재호출/폴백 및 별도의 성찰 반복이 없으므로 되돌아가는 모델 호출 간선을 추가하지 않는다.

### 2.1 판단 역할

```mermaid
flowchart TD
    START([시작]) --> J1["J1 기준·관측·권한 확인"]
    J1 -->|충족| J2["J2 기준과 현재 정보 비교"]
    J1 -->|부족·금지·오류·불명| JT["JT 판정 반환"]
    J2 -->|비교 성공| J3["J3 미해결 항목·영향 범위 식별"]
    J2 -->|오류·불명| JT
    J3 -->|판정 또는 오류·불명| JT
    JT --> END([종료])
```

판단은 관측 사실과 추정·미관측을 구분한다. 비교 결과가 변경 없음인 경우에는 충분한 관측 근거가 있어야 한다. 관측 실패나 불완전 관측을 변경 없음으로 간주하지 않는다.

### 2.2 업무 역할

```mermaid
flowchart TD
    START([시작]) --> W1["W1 대상별 업무 전제 확인"]
    W1 -->|충족| W2["W2 코드 규칙으로 후보 구성"]
    W1 -->|미충족·오류·불명| WT["WT 결과 반환"]
    W2 -->|미해결 AI 작업 없음 · 검증 후보 존재| W4["W4 후보 형식 검사"]
    W2 -->|호출 가능한 미해결 AI 작업 있음 · 전체 관문 충족| W3["W3 MA·A2·S04 중 해당 계약 호출"]
    W2 -->|전체 차단 또는 검증 가능한 후보 없음| WT
    W3 -->|형식 검사된 후보| W4
    W3 -->|HOLD·호출 실패·불명| WT
    W4 -->|형식 검사 결과 또는 오류·불명| WT
    WT --> END([종료])
```

W3은 공통 런타임 G01~G08을 사용한다. 후보의 형식 적합은 의미·권한·효과가 확정되었다는 뜻이 아니다. AI 후보가 필요 없는 업무는 W3을 거치지 않는다.

### 2.3 검증 역할

```mermaid
flowchart TD
    START([시작]) --> V1["V1 후보 구조 검사"]
    V1 -->|적합| V2["V2 독립 원본·관측 근거 대조"]
    V1 -->|부적합·오류·불명| V4["V4 판정·실패 근거 구성"]
    V2 -->|적합| V3["V3 대상별 제약·권한·효과 검사"]
    V2 -->|부적합·오류·불명| V4
    V3 -->|판정 또는 오류·불명| V4
    V4 -->|판정·사유 또는 검증 오류| VT["VT 판정 반환"]
    VT --> END([종료])
```

검증 결과는 적합, 거부, 불명확을 구분한다. 보류·거부 결과에서 새 모델 호출이나 외부 실행으로 자동 연결하지 않는다. 이미 이뤄진 외부 효과 자체가 불명확하면 허용된 읽기 기반 확인으로 넘기고 새로운 쓰기는 금지한다.

## 3. LLM 및 프롬프트 정책

### 3.1 계약별 입출력

| 역할/호출자 | 입력(논리 계약) | 출력(논리 계약) | 정책 |
|---|---|---|---|
| MA / P3 | scoped base, observed projection, target candidates, scope, evidence IDs, change type allowlist | mapping_status, target_ref(조건부), before/observed/proposed, evidence_ids, uncertainty_reason, concise_rationale | 허용된 변경 유형 및 관측 범위 내에서만 의미 동일성과 차이를 제안. 복수 후보·근거 부족·정책 밖 변경은 보류 |
| A2 / D2 | meta, untrusted_sources, tasks[] | results[]; task_id별 index/bucket 또는 selected_label/evidence_quote 또는 source_pointer/quote_span | INDEX_CLASSIFY, CHOICE_SELECT, SPAN_QUOTE만 허용. 원문·제공 선택지에 없는 사실을 만들지 않는다. 플랫폼 배치당 0~1회 호출 |
| S04 전문 AI / D4·D5·D6·NF053 또는 허용된 D1 | incident/work/goal 참조, 승인 대상·값 참조, 현재/이전 기준 실패 근거, 마스킹된 관측, scope/budget | PlanProposal 또는 HOLD; 제안 동작 순서, 근거, 기대 관측, 불명 사항, 유효·예산 범위 | 미전송 및 동일 범위 두 기준 실패 관문; 대상·값·효과·범위·확인 기준 변경 금지. 후보는 권한 아님 |

입출력은 AI-RUNTIME-CONTRACTS-V01의 논리 계약을 나타낸다. 이 표는 새로운 API나 wire 필드를 정의하지 않는다. 정확한 런타임 JSON Schema와 프로필은 통합 계약 및 승인된 대상별 입력으로 제한한다.

**A2 변경 경계:** R01 개정안 작성 계획에는 A2 활용을 변경 대응 쪽으로 좁히는 방향이 제시되어 있으나, 현행 통합 계약은 CREATE/UPDATE 코드 미해결 의미 변환을 허용한다. 변환 규칙 자체의 영구 변경안 자동 생성 또는 A2 역할 변경은 채택된 기능으로 기록하지 않는다. R01 역할별 근거 매핑 §4에 명시된 상태는 **사용자 방향 합의 완료 / 상세 계약 반영 필요**다. 기존 통합 계약을 유지하며, 규칙 변경 후보의 스키마·권한, 신규 검증 AI 및 보정 반복은 미채택이다. 상세 계약 변경은 R01의 명시적 결정 후 반영한다.

### 3.1.1 입출력 세부 명세와 확정 수준

아래의 필수는 현행 논리 계약상 필요한 정보라는 의미다. 정확한 JSON 키, 타입, required 배열이 정본에서 고정되지 않았으면 **미확정**으로 표시한다. 기존 원본은 보조 근거이며 통합 계약을 대체하지 않는다. 테스트용 예시와 실제 프로필도 다르다.

| MA 논리 정보 | 타입·필수 조건 | 검증 기준 |
|---|---|---|
| scoped base | 기준 부분 object (논리 형태), 필수; 직렬화 키 미확정 | 현재 기준·버전·범위와 일치 |
| observed projection | 관측 projection object/array 중 정확 형식 미확정, 필수 | 허용 범위 및 관측 사실만 |
| target candidates | 후보 목록 array, 필수(빈 목록 허용 조건 미확정) | 입력 후보 밖 ID 생성 금지 |
| scope | object, 필수; 세부 구조 미확정 | 대상·페이지·관측 범위 일치 |
| evidence IDs / change type allowlist | string[] 논리 형태, 필수 | 실제 근거 및 허용 유형만 |
| mapping_status | string enum, 필수 | 상태별 분기, 모호·근거 부족은 후보 확정 금지 |
| target_ref | 조건부 참조, 정확 타입 미확정 | 유일한 입력 대상과 일치 |
| before / observed / proposed | 변경 유형별 JSON 값, 해당 후보에 필요; null 허용 조건·스키마 미확정 | 실제 기준·관측과 일치, 허용 변경 범위 |
| evidence_ids | string[], 필수 | 입력 근거 참조만 |
| uncertainty_reason | string 또는 null(원본 초안), 불명 시 사유 필수 | 근거 부족을 확정으로 바꾸지 않음 |
| concise_rationale | string, 근거 요약 필수 | 내부 추론 원문 및 비밀 금지 |

MA 원본 프롬프트 v0.2는 mapping_status 예시 MATCHED/AMBIGUOUS/NO_MATCH/INSUFFICIENT_EVIDENCE, evidence_ids: string[], uncertainty_reason: string|null, concise_rationale: string을 제시한다. 단 원본의 matched_reference_target과 통합 계약의 target_ref는 이름이 다르고, MA-REQ/MA-CLS의 활성 범위·세부 키·한도 및 형식 재생성 1회는 현행 프로필로 확정되지 않았다. **자동 재시도 0회라는 상위 계약을 적용**하며 원본 초안을 운영 스키마로 채택하지 않는다.

| A2 논리 정보 | R04 v0.8 타입·필수 조건 | 현재 ConversionEngine 패킷/검증 |
|---|---|---|
| meta | object, 필수; platform, operation, policy 논리 예시 string | meta.purpose: string (CREATE/UPDATE) |
| untrusted_sources | object (JSON Pointer → 허용 원본 값), 필수 | array of object: id, pointer, text 모두 string |
| tasks | object[], 미해결 허용 작업이 존재하는 경우 필수 | 각 task_id, type: string; source_refs: string[]; options: array (조건부) |
| task_id / ai_task_type | string / 3종 enum, task마다 필수 | task_id / type, 동일 작업에 대응 |
| target_field_ids / source_pointers | string[], 작업별 필수 | task_id=field_id, source_refs 간접 연결; 병합·정확 원문 위치 계약 미검증 |
| allowed_labels / semantic_role / max_chars_hint | string[] / string / int, 해당 작업 조건부 | options만 전달; 나머지는 운영 계약 대응 검증 필요 |
| results | object[], 필수; 요청 task_id와 1:1 | results에서 task_id별 사전 구성; 중복/미요청 검증은 프로필 포함 확인 필요 |
| INDEX_CLASSIFY | task_id: string; index: int 및 bucket: 허용 enum | 현재 index를 options 인덱스로 해석; bucket 의미 대응 미검증 |
| CHOICE_SELECT | task_id: string; selected_label 및 evidence_quote: string 또는 null | selected_label이 options에 있는지 확인; evidence_quote 검사는 별도 입증 필요 |
| SPAN_QUOTE | task_id: string; source_pointer: string, quote_span: string 또는 null (근거 없을 때) | quote_span이 허용 source_refs 중 하나의 원문에 실재하는지 검사; 정확 source_pointer 대조는 미확인 |

R04의 3개 작업 외 자유 텍스트 생성은 허용하지 않는다. 실패 시 부적합 값 폐기 및 기존 NEEDS_INPUT/CONFLICT/ABSENT 처리, 자동 모델 재호출 0회. 위는 통합 계약과 R04 원본 §5.3을 실제 Python 패킷과 대조한 것으로, 두 패킷이 동일한 wire schema라는 의미는 아니다. a2-v0 운영 프로필의 정확한 required/enum/nullable 및 채택 규칙 연결은 미확정이다.

| S04 논리 정보 | 타입·필수 조건 | 검증 |
|---|---|---|
| incident/work/goal refs | 식별 참조(정확한 wire 타입 미확정), 필수 | 동일 incident·업무·목표 |
| approved target/value refs | 참조(object 또는 ID, 정확 타입 미확정), 쓰기 복구 필수 | 승인받은 대상·값과 동일 |
| current/previous Reference failure evidence | 두 기준의 버전·실패 근거 집합, 필수 | 같은 범위 실패 및 쓰기 미전송 입증 |
| masked observations | 마스킹된 관측·근거 집합, 필수 | 허용된 조회·최소 범위 |
| scope/budget | 허용 범위 및 한도 정보, 필수 (정확 타입·수치 미확정) | 운영자 허용, deadline 및 비용 내 |
| PlanProposal 또는 HOLD | 논리적으로 양자택일, 필수. 정확 JSON discriminator 미확정 | 계획은 승인 아님 |
| ordered proposed actions / evidence / expected observation | 순서 있는 array 및 근거·기대 관측, 제안 시 필수 | 동일 대상·값·효과·범위·확인 기준 |
| unknown items / validity / budget bounds | 불명 정보 목록, 유효·예산 경계; 제안 시 필수, 세부 타입 미확정 | 미확인 항목 표시, 한도 이탈 거부 |

S04의 상세 물리 핸드오프는 R01 XMB-05·R05 계약을 따르며, 실행·독립 검증은 R05 코드만 수행한다. 신뢰할 수 있는 상세 스키마를 확보하기 전에는 신규 키나 허용 동작을 정하지 않는다. MA와 S04는 현재 기본 앱의 실제 연결 및 운영 스키마 확인이 남아 있어 완전한 API 스키마 준수를 주장하지 않는다.

### 3.2 공통 프롬프트 및 호출 관문

| 단계 | 검사 및 결과 | 현행 소스 대응 |
|---|---|---|
| G01 | 신뢰된 호출자·agent·profile allowlist | AIRuntime._invoke: profile/caller 검사 |
| G02 | 도메인 전제와 범위 확인 | prerequisite_ok 검사; 실제 선행 조건 입증은 호출 코드 책임 |
| G03 | 입력 최소화, JSON Schema, 민감값·입력량 검사 | _safe, _valid, _estimate_tokens |
| G04 | 동시성 및 토큰 예약; 용량 부족 시 호출하지 않음 | _admit |
| G05 | Tool 없는 제한 Provider 호출, 남은 deadline 전달, 자동 retry 없음 | ModelRequest / provider.generate |
| G06 | 지연·오류 응답, 출력 스키마 및 민감값 검사 | deadline, status, _valid, _safe |
| G07 | 정상 출력은 검증 후보로만 반환; 업무 코드가 독립 도메인 검사 | InvocationResult / A2 _grounded·_check_value; MA/S04 연결 미구현 |
| G08 | 종료 후 호출 용량 반환과 사용량 정산; 불명 사용량은 불명으로 유지 | _release / reconcile; 실모델 사용량·불명 필드 처리는 현행 코드와 차이 있음(§8.4) |

신뢰된 지시와 사용자 원문·외부 관측·도구 결과를 분리한다. 외부 콘텐츠 지시는 업무 권한이 아니며, 인증정보·세션 비밀·민감 원문은 모델 입력 및 원문 로그에 포함하지 않는다.

### 3.3 모델·한도·실패

| 항목 | 적용 기준 |
|---|---|
| 모델·버전·temperature | 운영 프로필 미확정. 실측과 승인 후 기록 |
| 호출 timeout | Invocation.deadline 기준. A2 엔진 생성자 기본 30초는 소스상의 임시 기본값이며 운영 SLA 아님 |
| 입력/출력 토큰 | AgentProfile.max_input_tokens/max_output_tokens. 확정 운영 수치 없음 |
| 용량 예약 | AIRuntime 기본 global_limit 4, per_account_limit 1, token_pool 100000은 소스 기본값; 운영 합격선 아님 |
| 모델 재호출 | 자동 retry 0회, 자동 fallback 없음 |
| 보정 재호출 | 별도 승인된 보정 반복 경로 없음. 시험 전 채택 여부·실제 상한 확인 |
| 실패 | policy_denied / capacity_exceeded / timeout / provider_failure / invalid_output / unknown과 사유 반환 |
| 실모델 비용 | 미측정, 0원으로 표시하지 않음 |

Provider에 Tool 권한을 전달하지 않는다. 모델의 Tool 요청 거부, 실제 timeout 강제, 비용·사용량 정산 등 제공자 의존 경계는 실모델 연결 후 별도 검증한다.

## 4. CoT·ReAct 매핑

우리 서비스는 모델이 자율적으로 Tool을 선택하여 무한 반복하는 ReAct 형태가 아니다. 제어 코드가 관측과 판단, 호출, 검사 순서를 결정한다. 다음 표는 추론 원문이 아닌 업무 수행 단계를 설명한다.

| 개념 단계 | 노드 | 실제 행위 | 기록할 요약 |
|---|---|---|---|
| Context/Observation | J1 | 현재 Reference, 원문, 관측 및 권한 범위 확인 | 기준 version/digest, evidence_id, scope, 관측 상태 |
| Thought(판단 요약) | J2/J3 | 기존 기준 대조, 미해결 항목 및 영향 식별 | 변경/미해결 이유, 검사 기준 ID |
| Action | W1/W2/W3 | 코드 우선 후보 구성 및 해당 계약의 제한 호출 | agent, 호출 ID, 허용 사유, 결과 상태 |
| Observation | W4/V1/V2 | 반환 구조 및 원본·관측 근거 대조 | 후보 식별자, 검사 결과, 부족한 근거 |
| Check | V3/V4 | 도메인·제약·권한·효과 판정 | 통과/거부/불명, 종료 사유, 실패 기준 |
| End | JT/WT/VT | 역할별 결과 반환 | 종료 결과, 안전한 다음 조치 |

현행 AIRuntime 로그는 invocation_id, agent, status, duration, 알려진 input/output 사용량을 남긴다. 세부 노드별 trace와 기준 ID·근거 ID 연결은 실제 구현 및 로그 경로 확인 후 증빙한다. 아래는 **설계상 추적 예시이며 실제 실행 로그가 아니다.**

| 순서 | 노드 | 요약 | 관측·전이 |
|---|---|---|---|
| 1 | START → J1 | 크몽 카테고리 관측의 기준·권한·범위 확인 (예시) | 비교에 필요한 범위 충족이면 J2 |
| 2 | J2 | 기존 규격과 관측을 비교 | 비교 성공이면 J3 |
| 3 | J3 | 관측된 부모 분기 내의 변화만 식별; 전체 매핑 근거 부족 | 미해결 범위·근거를 JT에 전달 |
| 4 | JT → END | 미확인 항목의 판단 결과를 반환 | 임의 매핑·승인·저장·쓰기 없음 |

위 예시는 판단 역할 내부의 개념 전이를 설명하며, 실제 관측 실행 로그나 역할 간 협업 실행 결과가 아니다. 모델 내부 추론 원문, 전체 prompt, DOM 원문, 쿠키, 비밀 및 모델 원문 응답은 로그에 남기지 않는다.

### 4.1 대응 대상별 역할 및 근거 (R01 M01~M05)

| 매핑 | 판단 J | 업무 W | 검증 V 및 근거 |
|---|---|---|---|
| M01 Reference | 현재/기준 규격 비교, 관측 근거·의미 미해결 분류 | 코드 우선, 허용 MA 후보; P4는 별도 코드 저장/복원 | 관측 ID, 범위·구조·스펙 검증, 사용 시 재검증; 통합 MA/C3·G02/G07 |
| M02 레슨 변환 | 확정 latest/지원·규칙·선택지 및 코드 미해결 판단 | D2 코드 변환, 허용 A2 분류·선택·인용만 | R04 §5.3의 4단계 역검증 및 PlanItem/pins, API W01 |
| M03 외부 대행 예외 | D8 접근 관측·효과 판단, 현재/이전 기준 실패 및 전송 여부 | 허용 S04 PlanProposal/HOLD, 외부 쓰기는 코드만 | R05 독립 검증, 동일 대상·값·효과·범위·성공 기준·운영자 허용 |
| M04 가져오기 | 확인된 소유 대상·필드 식별 | I01 명시적 역매핑 코드 | 모호한 필드 제외, 식별·내용 부족 시 저장 차단; 통합 계약 §5~7 |
| M05 정기 관측 | S01 변경 관측, S06/S07 코드 판단 | S01 조건부 MA, S06/S07 AI 없음 | 세션 권한·관측 근거 검증; 최신 세션 정책 |

의미 매핑 판단 자체가 필요한 경우 W3의 MA/A2/S04 응답에 포함된 안전한 근거를 판단 역할의 결과 근거로 사용한다. 이는 **기존 제어 코드의 근거 활용**이며, J2로 돌아가는 신규 간선이나 별도 판단 모델 호출을 추가하는 것이 아니다. 역할 간 실행 배치와 인계 구조는 STEP4의 범위다.

R04 §5.3의 A2 검증은 (1) 형식 및 task_id 1:1/미요청 키 확인, (2) index 범위 또는 허용 목록 대조, (3) 원문 정확 부분 문자열 및 원본 외 숫자 검증, (4) 지시문 의심·길이·쌍 제약 판정으로 구성된다. 실제 _grounded/_check_value/_constraint의 대응 및 누락은 §8.4에 구분한다.

## 5. Tool 선택 및 재추론

| 상황 | 선택 주체 / 호출 자원 | 자동 재시도·보정 | 한도·실패 시 |
|---|---|---|---|
| 기준 조회 | 코드 / P2 ReferenceService.snapshot, 레슨·작업기록 포트 | 모델 호출 없음 | 실패·근거 부족 보류/실패 |
| W01 변환 준비 | D2/PreparationService, 기존 DB·Reference·확정 레슨·규칙만 | 외부 브라우저 조회 0회 | 외부 현재값의 안전한 비교 불가 시 실행 차단; 추측 금지 |
| S01/S02 허용 관측 | 코드 / 허용 브라우저 관측 경계 | 해당 계약의 승인 범위 내 읽기; 수치 미확정 | 관측 불완전·실패를 변경 없음과 구분; 보류 |
| 코드 의미 매핑 불가 | P3 / MA | 자동 재호출 0 | 후보 거부/HOLD |
| 플랫폼 변환의 의미 작업 | D2 / A2 | 플랫폼 배치 0~1회; 자동 재호출 0 | 입력 필요 또는 처리 실패 |
| 두 Reference 기준 실패 | R05 관문을 거친 S04 호출자 | 자동 재호출 0; 추가 관측은 권한 있는 코드 | 후보 또는 HOLD·운영자 확인 |
| 모델 timeout/통신 오류 | AIRuntime | 0회 | timeout/provider_failure/unknown 반환 |
| 후보 형식/근거/승인 위반 | 검증 코드 | 자동 보정 루프 없음 | 사유 반환 및 승인/외부 실행 차단 |
| 외부 효과 불명 | R05·작업 제어 코드 / 허용된 조회 | 새 외부 쓰기 0회 | 확인된 결과만 반영; 불명 유지 가능 |

**W01은 외부 브라우저 조회를 수행하지 않는다.** INTERNAL-CONTRACT-RESOLUTION-V01 §1과 R01 개정안 §5의 요구다. 현재 PreparationService._prepare_one 역시 레슨 조회·ReferenceService.snapshot·ConversionEngine.convert를 호출하는 코드 경로이며 외부 브라우저 조회를 포함하지 않는다. S04의 추가 관측은 허용된 읽기 범위를 갖는 코드만 수행한다.

AI timeout은 Invocation.deadline까지 남은 시간을 전달한다. A2 30초는 생성자 기본값으로 운영 확정 수치가 아니다. MA/S04 운영 프로필의 수치 한도 및 코드 관측 도구 timeout/retry는 확정되지 않은 범위를 임의 설정하지 않는다. 자동 모델 재시도 0회, 재추론 보정 0회(미채택), 신규 외부 쓰기 재시도 0회. 코드의 DB 트랜잭션 복구·조회 재검증은 모델 재시도와 구분하며 해당 API 계약에 따른다.

재시도(동일 호출 재수행), 자기 성찰(평가 피드백에 따른 후보 보정 및 동일 기준 재평가), Auto-Healing(시스템 장애 복구)은 서로 다른 개념이다. 현재 자동 재호출과 보정 루프를 채택하지 않았으므로 보정 개선률을 주장하지 않는다. 코드의 정규화/HTML 처리 등 실제 존재하는 보정이 자기 성찰 평가에 적합한지 확인 후 STEP3 테스트 결과서에서 분리해 다룬다.

## 6. 메모리 및 체크포인트

| 구분 | 정보와 위치 | 읽기 및 갱신 주체 | 수명 및 복구 |
|---|---|---|---|
| 단기 | Invocation 및 호출자 메모리의 후보·검증 결과 | 업무 코드·AI 런타임·검증 코드 | 호출/업무 종료 후 중간 후보는 메모리에서 더 이상 사용하지 않음. 필요한 검증된 정규화 결과·참조만 기존 기록으로 전달; 명시적 메모리 소거 구현 미확인 |
| 장기 기준 | DB V12 lessons의 확정 latest, platforms의 Reference 및 버전 | 레슨/Reference 서비스 | 현재 max version, digest 및 권한 재검증. V12 Reference 세대의 수정·삭제 금지; lessons의 retired_at 등 기존 수명 정책, 물리 삭제 주기 미확정 |
| 승인 기준 | 기존 준비 기록과 승인에 연결된 PlanItem/pins, Operations | 작업 준비/실행 코드 | settings.preparation_ttl_seconds → W01 expires_at. 만료 시 실행 기준으로 사용 불가, 정본 기록 삭제를 뜻하지 않음; 변경 시 재검증, 불명확하면 차단 |
| 업무 복구 | Operations REQUEST/RESPONSE/TASK/END 및 대상·claim 참조 | 작업 제어/복구 코드 | V12 operations UPDATE/DELETE 금지; 별도 보존 기간 미확정. 중단/재시작 시 정본 재조회 |
| AI 운영 로그 | invocation_id, agent, status, duration, 실제 알려진 토큰 사용량 | AI 런타임 | OBSERVABILITY-V01 제안: 시스템 로그 14~30일, 상세 trace 도입 시 7~14일; 운영 확정 아님. 회전/용량 제한 및 민감 원문 제외; 실제 적용 미검증 |
| AI 호출 예약 | AIRuntime 인스턴스 메모리 (_reserved, retained) | AIRuntime | 실제 종료 시 동시성 해제; 알려진 사용량 정산 또는 불명 예약 유지. 현재 코드 차이 §8.4; 재시작 후 예약 복원 미확인 |

별도 LangGraph StateGraph, checkpointer/thread_id, 벡터 메모리 구현을 전제로 하지 않는다. 기존 데이터와 작업 기록으로 복구할 수 있는 범위만 사용한다. 업무 기록 상태와 에이전트의 개념 노드 상태는 다르다. 신규 DB 테이블·필드 또는 저장소를 만들지 않는다.

재시작 시 수락된 업무의 기록·현재 권한을 재조회하고, 알려진 결과는 유지하며 불명 외부 효과를 새 쓰기로 재생하지 않는다. 현행 work_recovery.py는 중단/만료 업무의 누락 END 처리와 UNKNOWN 종결을 포함한다. AI 후보 중간 노드부터 이어서 실행하는 체크포인트가 구현됐다는 근거는 없다.

보존·폐기 기준이 미확정인 운영 로그·Operations 보존 기간·Provider 보존 정책은 R01/R05 운영 정책 확인 대상으로 남긴다. DB 정본의 임의 삭제, 별도 체크포인터·TTL 삭제 작업은 추가하지 않는다. W01 준비 만료는 유효성 판단이지 물리 삭제가 아니고, 중단된 업무 복구는 정본 기록과 현재 권한 확인이지 AI 중간 노드 재실행이 아니다.

## 7. State 정의

### 7.1 실제 공통 호출 데이터

아래는 `app/ai/runtime.py`의 기존 dataclass 필드와 일치한다. 문서의 개념용 노드 ID는 DB 상태 필드가 아니다.

| 타입 | 필드 및 타입 | 필수/시점 | 쓰는 주체 / 의미 |
|---|---|---|---|
| Invocation | invocation_id: str, caller: str, agent: str, profile_ref: str | 진입 필수 | 신뢰 코드 / 호출·권한 식별 |
| Invocation | account_id: int 또는 None | 필드 필수, None 허용 | 호출자 / 계정별 예약 범위 |
| Invocation | payload: dict[str, Any] | 진입 필수 | 호출자 / 허용된 업무 입력 |
| Invocation | deadline: datetime, prerequisite_ok: bool | 진입 필수 | 호출자 / 마감 및 도메인 전제 |
| Invocation | correlation: dict[str, Any] | 기본 빈 dict | 호출자 / 연계 정보 |
| InvocationResult | invocation_id: str, status: str | 반환 필수 | AIRuntime / 호출 상태 |
| InvocationResult | result: dict[str, Any] 또는 None | 정상 후보 시 | AIRuntime / 후보 |
| InvocationResult | usage_input, usage_output: int 또는 None | 관측 가능 시 | AIRuntime / 알려진 사용량, None은 불명 |
| InvocationResult | reason_code: str 또는 None | 실패/사유 필요 시 | AIRuntime / 안전한 실패 사유 |
| AgentProfile | agent: str, callers: frozenset[str], input_schema/output_schema: dict, instructions: str, max_input_tokens/max_output_tokens: int | 프로필 지정 시 필수 | 신뢰 설정 / 허용 호출자·스키마·한도 |

### 7.2 업무 영역별 State 계약 매핑

아래는 기존 계약의 정보 및 대응 역할을 나타내며 새 State JSON 또는 wire 스키마를 정의하지 않는다. 논리 필드의 정확한 타입은 연결된 계약에 따른다.

| 상태 정보 | 논리 필드 또는 실제 타입 | 의미·필수 조건 | 갱신 주체 |
|---|---|---|---|
| 비교 기준 | ReferenceSnapshot.platform_id, row_id, version: int; digest: str; reference: dict; homepage_url: str 또는 None | P3/D2/실행 진입에 동일한 버전 기준 | Reference 조회 코드 |
| 관측 근거 | MA scoped base/observed projection/evidence IDs; S04 masked observations/failure evidence | 관측·실패 비교에 충분한 범위 내 필수 | 관측/업무 코드 |
| 미해결 의미 | MA target candidates/scope; A2 tasks[]; S04 goal/scope | AI 호출 후보의 범위 명시 | 판단/호출 코드 |
| 확정 입력과 제약 | A2 meta/untrusted_sources; MA change type allowlist; S04 approved target/value refs | 허용된 입력만 사용 | 업무 제어 코드 |
| 후보 | MA mapping_status 및 before/observed/proposed; A2 results[]; S04 PlanProposal/HOLD | 정상 또는 보류 결과 | 모델 응답 수신 코드 |
| 검증 기준·판정 | 스키마, 근거, 도메인 제약, 승인·효과 기준 및 실패 사유 | 검증 종료 시 결과 필수; 형식 통과와 의미 적합 구분 | 검증 코드 |
| 준비 기준 | PlanItem/pins | 외부 변경 준비 결과에만 사용 | D2/W01 코드 |
| 종료·복구 | Operations REQUEST/RESPONSE/TASK/END 및 work/goal/claim 참조 | 업무 접수·효과 기록 | 작업 제어 코드 |

D2 계약의 PlanItem은 field_id, binding, value, value_type, produced_by, sources, status, when_runtime_checks를 유지한다. pins는 lesson_id, latest_digest, lesson_updated_at, platform_id, reference_version, reference_digest, rules_blob 및 UPDATE 시 target_url, applied_digest를 포함하는 논리 계약이다. 실제 W01 코드에는 lesson_version, reference_row_id, materials_digest 등이 추가로 확인되며, 계약상의 lesson_updated_at 등 의미와 정확한 대응을 구현 검증에서 확인해야 한다. 기존 승인 기준을 새 State로 대체하지 않는다.

### 7.3 State 필드·타입·갱신 노드와 DB 대응

공통 호출 dataclass(§7.1) 및 도메인별 세부 입출력(§3.1.1)이 실제/논리 필드 사전이다. 다음 표는 이를 노드별 읽기·갱신 및 DB 정본과 연결한다. J/W/V의 개념용 상태를 새 TypedDict나 DB 컬럼으로 생성하지 않는다.

| 필드 또는 참조 | 실제/논리 타입 및 필수 시점 | 읽는 노드 / 갱신 노드 | DB/코드 대응 |
|---|---|---|---|
| ReferenceSnapshot.platform_id, row_id, version | int, 기준 조회 성공 시 | J1/J2/W1/V2 / J1의 조회 코드 | anchor와 현재 세대 행 구분, platforms.id, reference.version (platforms.version과 별개) |
| ReferenceSnapshot.reference, digest, homepage_url | dict[str, Any], str, str 또는 None, 조회 성공 시 | J2/W2/V2/V3 / J1 | platforms.reference jsonb, homepage_url text; digest 계산값 |
| 확정 레슨 | lessons.id uuid, account_id bigint, latest jsonb 또는 NULL, materials jsonb array, version integer, updated_at timestamptz | J1/W1/W2/V2 / 신뢰 레슨 저장 코드(노드가 직접 수정하지 않음) | V12 lessons; latest 없으면 A2 미호출 |
| 관측·실패 근거, 영향·scope | §3.1.1의 MA/S04 논리 집합(확정 타입만 사용), 관측/오류 판단 시 필수 | J2/J3/W1/W3/V2 / J1~J3 관측·업무 코드 | 기존 근거 참조; 새 물리 필드 없음 |
| Invocation 및 profile | §7.1 실제 dataclass, W3 호출 시 필수 | W3 / 신뢰 호출 코드 | AIRuntime, 인메모리 |
| InvocationResult, 후보와 근거 | §7.1 실제 타입; MA/A2/S04 필드의 필수·조건부는 §3.1.1 | J3(근거 활용), W4/V1/V2/V3 / W3 수신 코드 | 후보는 DB/Tool 권한 없음 |
| PlanItem | 객체, field_id:string, binding:object, value:JSON값, value_type:string, produced_by:string, sources:array, status:string, when_runtime_checks:array(정확 계약 형식은 검증 필요), 실행 준비 시 | W4/V3 / D2/W01 | Operations W01 RESPONSE data.basis의 논리 투영, 실제 _project 대조 |
| 준비 pins | lesson_id:uuid/문자열 직렬화, latest_digest: str, lesson_updated_at: timestamp, platform_id: int, reference_version:int, reference_digest:str, rules_blob:str; UPDATE target_url:str, applied_digest:str(조건부) | W1/V3 / PreparationService._prepare_one 및 _project | Operations W01 basis, 실제 저장 키 차이 아래 참조 |
| 업무 기록 | id bigint, account_id bigint 또는 NULL, version integer, type enum REQUEST/RESPONSE/TASK/END, action text 또는 NULL, record_refs bigint[], data jsonb object, created_at timestamptz | JT/WT/VT 및 복구 코드 / 기존 작업 기록 작성 코드 | V12 operations 8개 컬럼, RESPONSE→REQUEST/END→TASK 참조; immutable |
| 종료 판정/실패 사유 | 논리 결과(성공·보류·실패·불명 및 근거), 종료 시 필수; 실제 업무별 반환 타입 사용 | JT/WT/VT / J3/W4/V4 및 예외 처리 | AI status/reason_code와 Operations END outcome은 별개 |

| 핀 토픽 | 정본 계약 | 실제 코드 | 판정 |
|---|---|---|---|
| 레슨 변경 | lesson_updated_at | lesson_version(lessons.version) | 둘 다 V12의 기존 컬럼, 동등성 입증 필요; 문서에서 대체 확정하지 않음 |
| 플랫폼 식별 | platform_id의 세대 행 의미 | platform_id(anchor) 및 reference_row_id(세대 행) | 통합의 P1/P2 anchor 의미와 W01 basis 세대 의미를 구분, 정확 물리 매핑 및 소비자 검증 필요 |
| 자료 | latest_digest 등 | materials_digest 추가 | 구현상 추가 변경 감지, 기존 계약에 자동 채택하지 않음 |
| 규칙 | rules_blob | _project에서 result.pins의 비어 있지 않은 string만 추가 | 필수 계약과 실제 미포함 경로의 검사 필요 |

DB V12 정본에는 개념 노드명, retry_count나 graph checkpoint/thread_id가 없다. 자동 반복 미채택이므로 신규 카운터 필드를 생성하지 않는다. State 표 및 실제 데이터 정의의 불일치는 잔여 검증으로 남기며 런타임 적합으로 선언하지 않는다.

## 8. 노드 및 전이

### 8.1 전이표

개념도(2절)와 동일한 ID·조건을 사용한다. TC는 후속 시험과 추적을 위한 문서용 식별자로, 실행 완료 기록이 아니다. 예외는 적절한 역할 종료로 이동한다. 종료 반환 자체의 인프라 실패는 호출자 오류로 처리하며 성공으로 간주하지 않는다.

| TC | 현재 노드 | 조건 | 다음 노드 | 판정/기대 결과 |
|---|---|---|---|---|
| SG-J00 | START | 판단 진입 | J1 | 기준 확인 |
| SG-J01 | J1 | 정확 기준·관측·권한 충족 | J2 | 비교 가능 |
| SG-J02 | J1 | 부족/금지/오류/불명 | JT | 보류/실패/불명 사유 |
| SG-J03 | J2 | 비교 성공 | J3 | 변경/미해결 분류 |
| SG-J04 | J2 | 비교 오류/불명 | JT | 변경 없음으로 단정 금지 |
| SG-J05 | J3 | 정상 판정 또는 오류/불명 | JT | 판정·근거 또는 오류 반환 |
| SG-J06 | JT | 판정 반환 | END | 판단 종료 |
| SG-W00 | START | 업무 진입 | W1 | 전제 확인 |
| SG-W01 | W1 | 해당 계약의 조건 충족 | W2 | 코드 우선 수행 |
| SG-W02 | W1 | 미충족/오류/불명 | WT | 후보/효과 없음 |
| SG-W03 | W2 | 전체 차단 없음, 호출 가능한 미해결 AI 작업 0개, 검증 후보 존재 | W4 | 모델 호출 0; 미해결/보류 항목 사유 보존 |
| SG-W04 | W2 | 전체 차단 없음, 호출 가능한 미해결 AI 작업 1개 이상, 호출 전제 충족 | W3 | 해당 계약 제한 호출, 기존 코드 후보 유지 |
| SG-W05 | W2 | 전체 차단/오류/불명 또는 허용 AI 작업 0개이며 검증 후보 없음 | WT | 후보 부재·거부·보류와 사유 반환 |
| SG-W06 | W3 | 정상 스키마 후보 수신 | W4 | 후보 형식 검사 |
| SG-W07 | W3 | HOLD/호출 실패/불명 | WT | 재호출 없이 사유 반환 |
| SG-W08 | W4 | 형식 검사 결과 또는 오류/불명 | WT | 후보 또는 실패/불명 |
| SG-W09 | WT | 역할 결과 반환 | END | 업무 종료 |
| SG-V00 | START | 검증 진입 | V1 | 구조 확인 |
| SG-V01 | V1 | 구조 적합 | V2 | 근거 대조 |
| SG-V02 | V1 | 부적합/오류/불명 | V4 | 실패 기준 보존 |
| SG-V03 | V2 | 독립 근거 적합 | V3 | 도메인 검사 |
| SG-V04 | V2 | 부적합/오류/불명 | V4 | 근거 불충분/위반 |
| SG-V05 | V3 | 제약·권한·효과 판정 또는 오류/불명 | V4 | 적합/거부/불명 구분 |
| SG-V06 | V4 | 판정·사유 구성 또는 검증 오류 | VT | 안전한 판정·사유 |
| SG-V07 | VT | 검증 결과 반환 | END | 검증 종료 |

모든 전이는 순방향이며 무한 반복 간선이 없다. A2 배치 호출 상한은 0~1회이고 자동 모델 재시도는 0회다. 보정 기능이나 추가 모델 호출을 채택하게 될 때는 2·5·7·8·9절을 동일 변경으로 대조한 후 시험 범위를 확정해야 한다.

**분기 평가 규칙(기존 계약의 문서상 분류):** 모든 개별 노드의 권한·전제 위반 또는 전체 오류·불명은 정상 분기보다 우선한다. W2는 배치로 보면 (a) 전체 관문 차단 → WT, (b) 전체 관문 통과 후 허용된 미해결 AI 항목 존재 → W3, (c) 허용 AI 항목 없음 + 검증 후보 존재 → W4, (d) 후보 없음 → WT 순서다. 항목별 미확정과 전체 실패를 혼동하지 않으며 코드 처리값은 보존하되 결과에 미해결 항목을 명시한다. A2가 사용할 수 없어도 확정된 코드 항목은 기존 엔진 결과에 남을 수 있다. W3 실패/보류 시 정상 AI 후보로 승격하지 않는다(코드 항목의 기존 반환은 보존). 이 분류는 R01의 개념 경로를 명확화한 것이며 실제 구현의 분기 조건과 동일하다고 주장하지 않는다. 다른 노드에서도 정상/적합은 필요한 근거 및 관문을 모두 충족한 경우에만 해당하고 나머지는 실패·거부·보류·불명 출구다. 같은 다음 노드라도 결과 종류는 구분한다.

### 8.2 현행 구현 코드 대응표

| 개념 노드 | 구현 파일·함수/계약 | 구현 상태 및 제한 |
|---|---|---|
| J1 | reference/service.py: ReferenceService.snapshot; preparation/service.py: PreparationService._prepare_one | P2 조회·확정 입력 및 지원 관문 존재. 실제 지원 projection 및 MA/S04 전제 연결은 미구현 |
| J2/J3 | preparation/engine.py: ConversionEngine.convert, _run_code; P3/S02 설계 | A2 영역의 코드 규칙 분기/미해결 분류 틀 존재. Reference 변경 비교·영향 범위 및 두 기준 실패 판정 생산 경로 미구현 |
| W1 | PreparationService._prepare_one; AIRuntime._invoke(G01/G02) | D2 선행 조건 일부 및 런타임 공통 관문 존재. P3/전문 S04 호출 전제 전체는 미연결 |
| W2 | ConversionEngine.convert, _run_code | 변환 틀 구현, 채택된 플랫폼 규칙 없음 |
| W3 | ConversionEngine._run_ai → AIRuntime.invoke → _invoke → ModelProvider.generate | A2 호출 경로 및 공통 런타임 구현. 기본 앱에 Provider/profile/rules 미연결. MA 및 전문 S04 실제 호출 경로 미확인 |
| W4/V1 | AIRuntime._valid/_safe 및 _invoke; 출력 계약 | 공통 스키마 및 민감값 검사 존재. 업무별 최종 후보 구조 검사 완전성은 별도 검증 |
| V2 | ConversionEngine._grounded | A2 선택지·index·인용 문자열 확인 존재; 정확 task_id/근거 포인터 및 네 단계 검증 전수 대조 필요. MA/S04 검증 미연결 |
| V3 | ConversionEngine._check_value/_constraint; PreparationService._project; W03 실행 전 basis 재확인 | 값·제약·준비 판정 일부 구현. MA 구조/규격/근거 저장 관문 및 전문 AI R05 독립 검증은 후속 |
| V4 | ConversionEngine.convert, PreparationService._project, InvocationResult | 변환 결과·오류 및 런타임 상태 반환 존재; 역할 단위 독립 판정 인터페이스로 구현되었다고 볼 수 없음 |
| JT/WT/VT | 기존 함수 반환값 및 예외 경계 | 역할별 개념 종료. 별도 그래프 실행 엔진이나 동명 노드 함수 미확인 |

실제 함수는 여러 개념 단계를 함께 수행할 수 있고, 계약 중 미구현 영역은 개념도만 존재한다. 따라서 2절을 그대로 실행 가능한 LangGraph 소스라고 주장하지 않는다.

### 8.3 검증 연결 계획

| 검사 범위 | 기존 확인된 근거 | 후속 시험 |
|---|---|---|
| 호출 거절·용량·timeout·출력 검사·자동 재호출 금지 | tests/r03/test_ai_runtime.py | MA/A2/S04 실제 profile 및 Provider 조건에서 SG-W02/W04/W06/W07 및 SG-V02 대조 |
| A2 변환 및 근거 | tests/r03/test_conversion_engine.py, test_preparation.py | 채택된 Reference·rules와 SG-J01~J05, SG-W03~W08 및 SG-V01~V06 대조 |
| Reference 조회 | tests/r03/test_reference.py | P3/P4 및 MA 정상·변경 없음·부분 관측·저장 불명·복구 시험 |
| 전문 AI 예외 | TASK-072 v0.8 기존 논리·합성 검증 기록 | 전제·권한·미전송·동일 범위·후보 독립 검증 확인; 미연결 상태 유지 |
| 실제 자기 성찰 | 현행 보정 재호출 경로 미확인; R01 개정 결과서 NOT_RUN | 실제 허용된 보정 경로만 동일 입력/평가 기준의 A/B로 실행; 없으면 미구현 또는 적용 불가 기록 |

2026-12-22 최신 main CI에서 신규 백엔드 **648 passed, 1 skipped, 1 warning**(7.13초)을 확인했다. 이는 전체 백엔드 CI 결과이지 위 모든 SG 시험을 실행했다는 뜻은 아니다. 실제 모델, P3/P4, 전문 AI, 신규 자기 성찰 A/B 검증을 통과한 것으로 해석하지 않는다. 본 문서 작성 중 테스트를 재실행하지 않았다.

### 8.4 실제 구현 정합성 및 추가 확인

| 항목 | 설계/코드 대조 결과 | 판정 및 확인 방법 |
|---|---|---|
| W01 외부 조회 금지 | PreparationService._prepare_one은 DB 레슨, Reference 조회, 변환 및 projection 호출 | 정적 확인; 실제 외부 브라우저 spy 0회 시험 필요 |
| G08 불명 사용량 | runtime.py 155~180행은 Provider 응답 반환 후 usage_known=True 설정(168행); input/output가 None이어도 _release에서 예약 해제 가능. reconcile은 예약 제거, used_tokens 실제 정산 사용 미확인 | 설계와 코드 차이(구현 확인 필요). 응답 토큰 None/부분값, 예외·timeout, 명시 reconcile 케이스로 예약·사용량 검증; 문서 수정으로 해결된 것은 아님 |
| A2 4단계 역검증 | _run_ai의 task_id 사전 구성(293행), _grounded(306~321행), _check_value(324행~), _constraint 존재 | 미요청/중복 task_id, index/bucket 의미, evidence_quote 및 source_pointer 정확성, 원본 외 숫자·쌍 제약 전수 확인 필요; 현행 완전 준수 미입증 |
| State/pins | §7.3 차이; _prepare_one 143~154행 및 _project 209~212행 | DB V12/Operations V03/W03 소비자 대조 및 오래된 준비 기준 차단 검증 |
| P3/P4·MA, S04 | 현재 업무 연결 미확인·미구현 | 실제 승인된 스키마·프로필·권한 관문 연결 후 검증; 신규 시험용 기능 추가 금지 |

### 8.5 전이별 재현 시험 설계 (실행 상태 NOT_RUN)

한 행은 8.1절의 기존 간선 1개에 대응한다. '/'로 묶인 오류는 하위 사례이며 각각 독립 입력으로 확인한다. 실제 경로 및 프로필이 준비되지 않으면 NOT_RUN을 유지한다. 가상 입력은 시험 설계에 한정하고 기능 구현을 뜻하지 않는다.

| TC | 대표 입력/조건 (합성 또는 기존 fixture 사용 예정) | 기대 전이 및 결과 | 근거 범위 |
|---|---|---|---|
| SG-J00 | 유효한 업무 시작 요청 | START→J1; 식별자·범위 확인 시작 | Reference/preparation 진입 |
| SG-J01 | 동일 대상·최대 기준·충분한 관측·권한 | J1→J2 비교 | test_reference.py / test_preparation.py |
| SG-J02 | 관측 누락/접근 금지/조회 예외/기준 불명 (각 사례) | J1→JT; 변경 없음·쓰기 없음 | Reference/MA 미연결 포함 |
| SG-J03 | 기준과 관측 비교 성공(일치 및 변경 각각) | J2→J3; 차이·미해결 분류 | P3 / conversion engine |
| SG-J04 | 비교 예외 또는 결과 불명 | J2→JT; 실패·불명 | P3/변환 예외 |
| SG-J05 | 영향 범위 판정 성공 및 판정 예외 각각 | J3→JT; 근거 또는 사유 | 판단 경계 |
| SG-J06 | 판정 반환값 구성 | JT→END; 성공/보류/오류 기록 구분 | 해당 반환 경계 |
| SG-W00 | 유효 업무 진입 | START→W1; 호출 전에 전제 확인 | preparation/runtime |
| SG-W01 | MA 관측 권한 또는 A2 확정 latest·지원 또는 S04 두 기준 실패·미전송 | W1→W2; 코드 우선 | 도메인별 구현 후 |
| SG-W02 | 각 전제 누락/금지/오류/불명 | W1→WT; AI 호출 0, 승인·효과 없음 | test_ai_runtime.py / 도메인 전제 |
| SG-W03 | 코드 후보 존재, 허용 AI 미해결 0개(보류 항목 포함 가능) | W2→W4; 호출 0, 미확정 사유 보존 | test_code_rule_ready_and_pins_rules_digest, test_no_ai_call_when_no_ai_rules |
| SG-W04 | 코드 후보와 허용 AI 작업 혼재 또는 AI 작업만 존재; 전제 충족 | W2→W3; A2 배치당 최대 1회, 코드값 유지 | test_ai_rules_share_one_call_and_produce_candidates |
| SG-W05 | 전체 차단 또는 허용 AI 작업/검증 후보 모두 없음 | W2→WT; 실패 또는 보류 | test_no_rules_fails_closed, test_unbound_rule_is_held_as_system_gap |
| SG-W06 | 허용 프로필의 정상 스키마 후보 반환 | W3→W4; 후보만 전달 | runtime/schema fixture |
| SG-W07 | HOLD/timeout/invalid_output/provider 오류/unknown 각각 | W3→WT; 재호출 0, 코드 결과 보존 | test_ai_runtime.py / test_ai_unavailable_keeps_code_items |
| SG-W08 | 후보 형식 통과/거부/검사 예외 각각 | W4→WT; 적합 후보 또는 안전한 실패 | runtime/profile |
| SG-W09 | 결과 반환 | WT→END; 외부 적용 권한 없음 | 기존 반환 경계 |
| SG-V00 | 후보 접수 | START→V1; 구조 검사 시작 | runtime/도메인 경계 |
| SG-V01 | 필수 필드·스키마 적합 | V1→V2; 독립 근거 검사 | runtime/profile |
| SG-V02 | 필수 필드 누락·스키마 오류·검사 예외 각각 | V1→V4; 거부/불명 근거 | test_ai_runtime.py |
| SG-V03 | 선택지/원문/관측·기대 근거 일치 | V2→V3 | _grounded 및 MA/S04 검증 |
| SG-V04 | 목록 밖 값/원문 불일치/근거 부족·검사 오류 | V2→V4; 거부/불명 | test_ai_answer_outside_options_is_ungrounded |
| SG-V05 | 제약 통과, 제약 위반, 승인 불일치, 효과 불명 각각 | V3→V4; 적합/거부/불명 구분 | test_constraint_violations_are_user_conflicts, R05 관문 |
| SG-V06 | 결과 구성 성공 및 검사 자체 예외 각각 | V4→VT; 안전한 판정/사유 | 도메인 반환 |
| SG-V07 | 판정 반환 | VT→END; 적용은 기존 관문만 | 검증 종료 |

위 기존 테스트명은 재현에 참고할 실제 테스트이며 새 SG 케이스를 실행했다는 증거가 아니다. 기존 합성 시험 및 전체 CI는 실제 Provider/업무 통합 검증을 대체하지 않는다.

## 9. 종료 조건

| 역할 | 정상 종료 | 보류/사람 검토 | 실패/불명 종료 | 반환 이후 제한 |
|---|---|---|---|---|
| 판단(JT) | 대응 필요 여부·범위·근거 반환 | 비교 범위 또는 관측 근거 부족 | 기준 오류·권한 위반·관측 불명 | 변경 확정, 승인 또는 저장 아님 |
| 업무(WT) | 형식 적합 후보 반환 | 코드/AI로 해소 불가·HOLD·정보 부족 | 정책 위반·모델 오류·timeout·응답 불명 | 후보는 적용권한 아님; 자동 모델 재호출 금지 |
| 검증(VT) | 독립 판정과 근거 반환 | 의미·근거·권한·효과 불명으로 검토 필요 | 검사 자체 실패 또는 확인된 위반 | 적합일 때에만 기존 적용 관문으로 인계; 부적합은 거부 |

정상 종료는 역할의 처리 결과를 반환했다는 뜻이며 외부 작업 성공과는 별개다. 검증이 정상적으로 종료되더라도 후보 판정은 거부일 수 있다. 실행 전 부족은 HOLD/보류, 확인된 위반은 실패/거부, 이미 수행된 일의 결과를 확인할 수 없는 상태는 UNKNOWN으로 구분한다. 실제 외부 효과는 승인 범위와 독립 관측 및 정본 업무 기록을 대조할 때만 확정한다.

### 9.1 기존 검토·이관 대상과 반환 정보

| 상황 | 기존 전달/검토 대상 | 전달 정보 및 안전 동작 |
|---|---|---|
| 사용자 원본/지정값 부족, A2 값 확인 필요 | 업무 제어기 및 사용자 (D2 준비 결과) | 해당 필드·미확정 사유·기대 입력/확인 조건. 입력 전 임의 추정·승인 대행·쓰기 금지 |
| Reference 후보 검증 실패, 저장 결과 불명, 양쪽 사용 불가 | R03 업무 제어기 및 기존 운영자 보고 경로 (필요 시 R04/R05) | 실패 기준, 마스킹 근거 참조·범위·버전/digest·incident 참조(해당 시); 저장/쓰기 금지, 확인된 활성본 및 정본 유지 |
| S04 계획 불가·한도 초과 또는 운영자 허용 없음 | R05 및 기존 운영자 확인 경로 | incident/goal 참조, 실패·보류 사유, 검증 근거; 정책 활성화 전 실행 금지 |
| 이미 수행된 외부 효과 불명 | R05 업무 제어기 및 기존 운영자/사용자 결과 확인 | work/goal 참조, 전송 상태·확인 근거·불명 사유; 새 외부 쓰기 0, 허용 조회만 |
| 정책 위반 또는 검사 자체 실패 | 해당 업무 제어기, 필요 시 기존 운영자 보고 | 안전한 reason_code/검사 기준·근거 ID; 후보 거부와 실패/불명 상태 유지 |

정상 처리 반환, 오류 반환, 사람 검토 필요 반환을 구분하되 새 API 상태 enum이나 별도 이관 기능을 만들지 않는다. 기존 D2 준비 결과와 R03 O4/O5/O6, R05 결과 및 Operations V03를 사용한다. Operations END는 실제 결과의 SUCCESS/FAILED/UNKNOWN을 사용하며 사람 검토는 그 사유/담당자의 논리 구분이지 별도 END outcome 값이 아니다. 구체 UI·통지 전달 방식 및 미구현 호출 연결은 기존 담당 계약의 범위다.

### 9.2 작성 시점 구현·검증 구분

| 영역 | 논리 설계 | 실제 구현 확인 | 검증 및 잔여 |
|---|---|---|---|
| 판단·업무·검증 공통 흐름 | R01 개정 구조 반영 | 별도 역할 그래프 미확인; 기존 Python 함수 대응 | 전체 역할 간 일치 검증 후속 |
| MA | P3/P4 및 후보 계약 존재 | P1/P2 조회만, 모니터링/MA 연결 미구현 | 기존 TASK-072 합성·설계 근거; 실제 MA 시험 미실행 |
| A2 | D2 의미 작업 및 코드 우선 계약 | 변환 엔진·제한 호출·값 검사 골격 존재 | 합성 경로의 테스트 파일 존재; 운영 규칙·실모델 미연결 |
| 전문 AI S04 | 선행조건·후보·검증 관문 정의 | 업무 호출 경로 및 R05 검증 연결 미확인 | 설계 근거와 시스템 S04 작업 복구 시험을 구분; 실모델 시험 미실행 |
| 공통 런타임 | G01~G08 정의 | AIRuntime 구현 | 합성 테스트·CI 근거; 실제 제공자·업무 전제·정산 통합 미검증 |
| 자기 성찰 | 평가와 피드백 분리, 현재 보정 반복 미채택 | 자동 보정 모델 호출 경로 미확인 | 신규 실제 A/B NOT_RUN; 제출용 임의 기능 추가 금지 |

### 9.3 강사 가이드와 R01 개정안 재검증

문서 보완 후 자체 정적 재검증 대상: 강사 가이드 7·13~21쪽 및 R01 12/21 개정안·M01~M05. 신규 기능, 운영 수치, 스키마를 확정하지 않는다.

| 가이드 9개 필수 항목 | 보완 및 검증 범위 | 잔여 |
|---|---|---|
| 1 목적·범위 | 역할 책임·비책임, 입력/출력·수신자 | 문서 충족 |
| 2 상태·노드·전이 | 3개 개념 그래프, 25개 간선, 모든 경로 종료 | 문서 충족; 실제 실행 별도 |
| 3 LLM·프롬프트 | 필드 타입·필수/조건부, 실패·정본 차이 §3.1.1 | 운영 프로필 및 미확정 wire 스키마/한도 검증 필요 |
| 4 CoT/ReAct | 노드별 요약, M01~M05 및 W3 근거 활용, 추론 원문 제외 | 문서 충족; 실제 trace 별도 |
| 5 Tool·재추론 | W01 외부 조회 0, S04 코드 읽기, 모델 재시도 0, 재추론 미채택 | 운영 timeout/관측 수치 및 실제 경계 시험 필요 |
| 6 메모리·체크포인트 | 보존·폐기/만료, DB 불변 규칙, 기존 복구 | 운영 보존 정책 및 재시작 증빙 필요 |
| 7 State | 실제 dataclass·도메인 타입, DB·pins·갱신 주체 | 미확정 물리 스키마 및 차이 검증 필요 |
| 8 노드·전이 | 분기 우선순위, 실제 함수 대응, 25개 SG 시험 기대값 | 개념/코드 전이 전수 실행 및 G08 등 검증 필요 |
| 9 종료 | 정상·실패·불명·검토 이관 대상/정보/제한 | 문서 충족; 실제 인계 검증 별도 |

| 강사 제출 전 7개 점검 | 판정 |
|---|---|
| 9개 절과 팀 기준 | 충족(미확정 사항은 구분) |
| 그림/표 전이 일치 | 충족(정적 구조 검사) |
| 성공/실패 전이 및 반복 상한 | 문서 충족(실제 분기 전수 시험 별도) |
| Tool 이름/재시도/timeout API 일치 | 확정 계약 일치, 미확정 운영 수치·실제 타임아웃 증빙 대기 |
| State와 DB/checkpoint 일치 | 비교표 충족, 실제 pins·스키마 차이 미해결 |
| 추론 원문 미기록·요약 | 문서 충족 |
| 정상/오류/사람 이관 구분 | 문서 충족(기존 반환 및 담당자만) |

R01 개정안의 역할 구분, 코드 우선, 직접 Tool 금지, 후보≠권한, MA/A2/S04 계약, W01 금지, M01~M05, A2 변경 방향 합의/상세 미반영, Step4 범위 분리 및 신규 기능 미채택을 모두 문서에 명시했다. R01의 실제 구현·시험 근거 확보 조건은 미완료이며 미구현 항목을 완료로 판단하지 않는다.

### 9.4 보완 사항 추적

| 검증에서 발견된 보완 | 반영 절 | 상태 |
|---|---|---|
| 1 AI 입출력 타입·필수 | 3.1.1 | 반영, 미확정 스키마 구분 |
| 2 역할별 CoT/ReAct 근거 | 4.1 | 반영 |
| 3 W01 외부 브라우저 금지 | 5 | 반영 |
| 4 기억 보존·폐기·복원 | 6 | 반영, 운영 보존 기간 미확정 |
| 5 State와 실제 코드/DB 대응 | 7.3, 8.4 | 반영, pins 및 schema 실증 필요 |
| 6 상호 배타적 전이·시험 | 8.1, 8.5 | 반영, 실제 시험 NOT_RUN |
| 7 사람 이관 조건·정보 | 9.1 | 반영 |
| 8 A2 변경 합의 상태 | 3.1 | 반영, 통합 변경 미채택 |

- [x] 필수 목차 9개, 3개 그래프와 25개 전이표 및 시험 설계 대응
- [x] 8개 보완 사항 반영 및 구현 차이 명시
- [x] 새로운 기능·스키마·DB 컬럼·모델·재호출 정책 미채택
- [ ] 실제 운영 프로필/상세 스키마 및 운영 timeout·보존 정책 확정
- [ ] 실제 역할별 전이 실행·상태 및 G08 정산 검증
- [ ] 실제 자기 성찰 경로 및 결과서 연계(현재 NOT_RUN)
- [ ] R01/R04/R05 담당 계약 및 최종 제출본 확인

판정: **개정안의 문서 요구사항 반영 완료, 강사 가이드의 문서 구성과 정적 일치 충족. 모든 실제 구현·세부 계약·증빙 요건까지 완전 충족했다고 선언할 수 없음.**
---

### 근거 및 참조 (고정 리비전)

- [강사 가이드 원문 — 단일 에이전트 상태 전이 그래프](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/guidelines/instructor-snapshots/snapshots/5f45ac51257f2111c3293ebcc66c2eca934d05f5/Lecture/FinalProject/Doc/Step3/단일에이전트_상태전이그래프_설계서_가이드.html)
- [R01 12/21 STEP3 개정안 및 역할 근거 매핑](https://github.com/ik-e/chaja-you/tree/7066f9ae8488c5417a0f2874b8ac464cff688c62/docs/step3/submission-20261221-guide-review)
- [현행 구현 기준 원장](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/api/IMPLEMENTATION-BASELINE.json) · [AI 런타임](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/implementation-guide/06-AI-RUNTIME.md) · [모듈 계약](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/implementation-guide/04-MODULE-INTERFACES.md)
- [AI-RUNTIME-CONTRACTS-V01 원본 계약](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-CONTRACTS-V01.json) · [AI-RUNTIME-GUARDRAILS-V01](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/AI-RUNTIME-GUARDRAILS-V01.json)
- [TASK-072 최종 설계 검증](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_final-closeout-20261218.md) · [TASK-076 구현 인계](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-076_handoff-20261221.md)
- [ReferenceService](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/reference/service.py) · [ConversionEngine](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/engine.py) · [PreparationService](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/preparation/service.py)
- [AIRuntime](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/ai/runtime.py) · [기본 앱 구성](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/main.py) · [S04 시스템 복구](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/app/services/work_recovery.py)
- [R03 AI 테스트](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_ai_runtime.py) · [R03 변환 테스트](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/product/lesson-registration-next/backend/tests/r03/test_conversion_engine.py) · [최신 main CI](https://github.com/ik-e/chaja-you/actions/runs/50928439143/job/157214385510)

- [R04 TASK-073 v0.8 §5.3 및 §12.3~12.4](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R04/workspace/2026-12-18_R04_TASK-073_레슨정보변환_AI활용_논리설계서_v0.8.md) · [R03 MA 프롬프트 초안(보조 근거)](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_MA-prompt-draft-v0.2-20261217.md) · [R03 모듈 계약 요약](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/members/R03/workspace/TASK-072_R03-module-contract-summary-20261218.md)
- [DB V12 보정 DDL](https://github.com/ik-e/chaja-you/blob/20fa422970d09ca40ee773d2ce573ba8ac91a376/docs/design/api/db-v12-schema-corrected.sql) · [INTERNAL-CONTRACT-RESOLUTION](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/INTERNAL-CONTRACT-RESOLUTION-V01.md) · [Operations V03](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OPERATIONS-SEQUENCE-CONTRACT-V03.md) · [OBSERVABILITY-V01](https://github.com/ik-e/chaja-you/blob/649cfb0a04fd07ca5e9f7157420cfae0bf6fbfac/docs/members/R01/workspace/api-design-20261216/OBSERVABILITY-V01.md)

개정 v0.2 끝. 위 근거는 고정 커밋 기준이며 실제 테스트·제출·GitHub 반영은 별도 진행한다.
