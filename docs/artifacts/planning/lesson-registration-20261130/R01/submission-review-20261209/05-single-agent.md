# 단일 에이전트 상태 전이 그래프 설계서

찾아you · 2026.12.09

## 1. 목적과 범위

강사의 레슨 원문에서 외부 플랫폼 입력에 필요한 사실과 인용 근거를 추출한다. AI는 후보를 반환하고 서버 코드는 입력·근거·형식·플랫폼 규칙을 검사한다. 인증, 사용자 승인, 외부 변경 및 결과 판정은 AI의 책임이 아니다.

현재 제품은 자율 에이전트가 아니라 교체 가능한 정보 추출기를 호출하는 함수 기반 정보 준비 구조다. 교육 가이드가 요구하는 LangGraph StateGraph, ReAct 도구 선택 루프, 노드별 체크포인트는 구현되지 않았다. 아래 그림은 기존 코드의 제어 흐름을 읽기 쉽게 나타낸 것으로 새로운 실행 상태나 상태 전이 계약이 아니다.

## 2. 상태 · 노드 · 전이

```mermaid
flowchart TD
 A["PreparationProvider.prepare"] --> B["PrepareInput 검증<br/>_check_profile"]
 B -->|검증 성공| C["Extractor.extract"]
 B -->|검증 실패| X["PortFailure"]
 C -->|후보 배열 반환| D["후보 형식·원문 검사<br/>단위·규칙 검사"]
 C -->|호출·응답 오류| X
 D -->|후보 형식 오류| X
 D --> E["Preparation 결과 구성<br/>스키마 검사"]
 E -->|유효| F["Preparation 반환"]
 E -->|결과 형식 오류| X
```

실제 prepare 함수는 프로필 검사에 성공하면 추출기를 호출한다. 구조화된 값에 따라 모델을 생략하는 별도 분기, 목표별 호출 상한 정책 및 혼합 입력 선택·병합 상태는 이 구현에서 확정된 계약으로 확인되지 않는다. 그림의 사각형은 코드 구간이지 실제 LangGraph 노드가 아니다.

재설계 후보에서 Q28은 goals(GoalList)를 받으며 Q29는 정확 preparation_end_id와 선택적 corrections를 받는 새 명시 요청이다. 정본에는 PreparedItem의 상태, PreparedBasis, PreparationContinuation의 정확 구조가 정의되어 있다. PREPARE END 및 목표별 결과의 기록·연결은 기존 Preparation 결과와 구별되는 후보 계약이며 공개 응답·실제 통합 동작은 미확정 또는 별도 검증 대상이다.

## 3. LLM 및 프롬프트 정책

| 항목 | 기존 추출기와 준비 코드 |
| --- | --- |
| 입력 | Extractor.extract(source_text: str, fields: list[dict]) |
| 출력 | list[dict]; 후보마다 field, value, quote |
| 검증 | 원문에 있는 인용과 값, 필드·단위·충돌·필수값, 프로필 제약 검사 |
| 실패 | ExtractorResponseError → RUNTIME_ERROR; 기타 호출 예외 → MODEL_UNAVAILABLE |
| 설정 | 선택형 OpenAI Responses 어댑터: 명시 설정 모델, 양의 제한시간, max_output_tokens=1200, store=false |

### 프롬프트와 권한 경계

이전 공식 문서의 비신뢰 입력 원칙을 유지한다. 실제 [OpenAI 추출기 코드](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/openai_extractor.py)는 원문을 명령이 아닌 데이터로 취급하고 문자 그대로의 사실을 추출하도록 지시한다. system 프롬프트와 user의 source_text/fields 데이터를 구분하고 strict JSON Schema 후보를 요청한다. 인용은 원문의 비어 있지 않은 부분 문자열이어야 하고 값은 인용에 포함되어야 한다. 후속 서버 코드가 후보의 근거와 규칙을 검사한다. 모델에는 외부 인증·승인·저장·제출 권한을 부여하지 않는다.

가격 인용이 존재해도 VAT 포함 여부와 패키지 입력의 적합성을 자동으로 확정하지 않는다. 실제 모델 품질과 운영 모델·제한시간은 별도 검증/결정 대상이다.

## 4. CoT · ReAct 매핑 및 기록

| 교육 개념 | 현재 코드의 대응 |
| --- | --- |
| 판단 | 원문과 플랫폼 필드에서 후보를 추출하는 제한된 호출 |
| 행동 | 서버가 프로필을 확인하고 Extractor.extract를 호출 |
| 관찰 | 반환된 후보·인용 또는 호출 실패 |
| 검사 | 코드에서 원문·값·필수 조건·규칙 확인 |

모델이 도구를 자율 선택·반복 실행하는 ReAct는 사용하지 않는다. 현재 확인된 정보 준비 결과의 facts, issues, provenance는 결과 데이터이며 노드별 실행 trace를 보존하는 증거는 아니다. 내부 추론 원문은 결과서의 요구 증거로 간주하지 않는다.

이전 [공식 상태 전이 설계서](https://github.com/ik-e/chaja-you/blob/78606dca8e7798318b9d1b0346b2c42962d7cc9d/docs/step3/submission-rb03/단일에이전트_상태전이그래프_설계서.md)의 기록 기준은 비공개 추론 원문 대신 기준 ID, 검사 코드, 원본 근거 ID, 도구 결과, 수정 요약, 종료·판정 및 소요 시간을 기록하는 것이었다. 이 설계 원칙과 현재 실제 결과 데이터 및 미확보 노드별 trace를 구별한다. 목표 PREPARE writer는 정확 Q 입력과 필요한 불변 결과를 기록하고 준비 작업을 종료한다. [writer 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json)의 PREPARE guard 및 CP-12/16의 최소 비민감 기록 원칙이 우선한다.

## 5. Tool 선택 및 재추론

현재 코드의 호출은 고정된 Extractor 인터페이스다. 추출기 입력은 원문과 프로필 필드이고 모델에 브라우저·외부 쓰기·인증 권한을 부여하지 않는다. 코드가 호출 실패를 PortFailure로 반환하며 이 함수에는 자동 재호출 루프가 없다. 자기 성찰 실험은 [별도 결과서](./06-self-reflection.md)에 구분한다. 현재 구현을 조건부 AI 호출 또는 실제 자율 Tool 실행으로 표현하지 않는다.

## 6. 메모리 및 체크포인트

현재 prepare 함수는 전달받은 request와 추출 후보 및 검사 결과를 처리해 반환한다. 별도 LangGraph 메모리·노드별 체크포인트·자동 재개는 확인되지 않는다. 재설계 후보의 Q29는 정확 preparation_end_id를 참조하는 새 요청으로 자동 재개가 아니다. 레슨·자료와 필요한 업무 기록은 기존 서비스 데이터 정책에 따른다.

## 7. State 정의

| 근거 | 정의된 데이터 |
| --- | --- |
| 기존 PrepareInput | 프로필 및 source.raw_text 등 기존 I2 입력; 정확 타입은 API 상세 v1 원본 참조 |
| Extractor | source_text, fields; field, value, quote 후보 배열 |
| 기존 Preparation | ready, values, facts, issues, provenance |
| 목표 Q28Input | goals: GoalList |
| 목표 Q29Input | preparation_end_id: Id; corrections: `GoalCorrection[]` 선택 |
| 목표 PreparedItem | READY: goal_index, status, reviewed_goal, basis, shared_impact_refs, required_consents; 그 밖의 상태: goal_index, status, issues, requirements, 선택 condition_ref |
| 목표 PreparedBasis | latest_content_digest, scope_digest, review_digest, valid_until |
| 목표 PreparationContinuation | preparation_end_id, items: `PreparedItem[]` |

앞의 세 행은 기존 코드·계약, 뒤의 다섯 행은 신규 의미 타입 원본이다. 별도 TypedDict 기반 공유 State는 미구현이다. 정확 스키마는 [API 상세 명세](./api-detail-index.md)와 [통합 스키마](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json)에 있다.

## 8. 구현 코드와 흐름

| 코드 구간 | 소스에서 확인한 동작 |
| --- | --- |
| provider.py:84–91 | PrepareInput 검사, _check_profile, 필드 구성 |
| provider.py:92–104 | extract 호출 및 오류 변환·배열 확인 |
| provider.py:108–151 | 후보 형식과 인용·단위 등 검사 |
| provider.py:151–288 | Preparation 구성, 누락·충돌·필수 조건 등 issues 구성 |
| provider.py:288–343 | 값 스키마·모의 프로필 제약 검사, ready 및 최종 Preparation 형식 확인 |

| 코드 구간 전이(그림의 설명 단위) | 관찰 가능한 조건 |
| --- | --- |
| prepare → 입력·프로필 검사 | 기존 함수 진입 |
| 입력·프로필 검사 → extract / PortFailure | 입력·프로필 유효 또는 거부 |
| extract → 후보 검사 / PortFailure | 후보 배열 반환 또는 호출·응답 오류 |
| 후보 검사 → 결과 구성 / PortFailure | 후보 처리 진행 또는 형식 오류 |
| 결과 구성 → 반환 / PortFailure | 최종 Preparation 스키마 유효 또는 위반 |

위 조건은 기존 소스의 설명용 전이표다. 개별 issues는 정상 형식의 Preparation 반환에 포함될 수 있다. 모든 실제 예외와 노드 전이를 시험한 LangGraph 표는 아니다.

[기존 준비 함수](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/provider.py) 기준이며 그림과 대응한다. 실제 StateGraph 노드 ID 또는 신규 전이별 시험 결과를 의미하지 않는다. 구체 준비 타입 및 공개 HTTP 연결의 신규 구현 검증과 별개다.

## 9. 종료 조건

기존 함수는 Preparation 결과를 반환하거나 PortFailure를 발생시킨다. ready 여부는 외부 승인·실행·접수 완료가 아니다. 신규 후보 PreparedItem에는 READY, INPUT_REQUIRED, AUTH_REQUIRED, UNSUPPORTED, FAILED, UNKNOWN 상태가 정의되어 있다. 해당 상태의 정확 구조를 유지하되 실제 기존 함수의 반환 상태와 동일하다고 간주하지 않는다.

| 종료 의미 | 현행 코드 또는 후보 근거 | 이후 동작 |
| --- | --- | --- |
| 정상 준비 | 기존 Preparation(ready=true) / 후보 READY | 검토 대상으로 반환; 승인·수락·접수와 별개 |
| 사람의 정보·권한 확인 필요 | 기존 ready=false 및 issues / 후보 INPUT_REQUIRED, AUTH_REQUIRED | 문제·필요 행동 제공; 영향 실행 차단; 정확 참조로 신규 요청 |
| 지원 불가·실패·불명 | 기존 PortFailure 또는 문제 포함 Preparation / 후보 UNSUPPORTED, FAILED, UNKNOWN | 성공 표시 금지; 현행 오류 정책에 따른 안전 종료 |

이전 문서의 END_READY/END_QUESTION/END_ERROR는 설명용 종료 이름이었다. 현행 실제 Enum 또는 StateGraph 노드 이름으로 사용하지 않는다. 위 표의 기존 코드와 목표 의미 타입은 동일 wire 상태가 아니다.

기존 선택형 모델 공급자와 합성 HTTP 대역 시험은 확인됐으나 실제 외부 모델 호출·의미 정확성, 신규 Q28/Q29 전체 연결 및 교육 가이드 적합성은 미확인이다.

근거: [기존 준비 함수](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [추출 어댑터](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/src/lesson_registration/preparation/openai_extractor.py) · [통합 스키마](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [입출력 연결](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/io-binding-v04.json) · [writer 계약](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/writer-contract-v01.json) · [로컬 구현 기록](https://github.com/ik-e/chaja-you/blob/0559244182bbb925eec13bafcbe123578bb90bb2/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json).
