# 단일 에이전트 상태 전이 그래프 설계서

찾아you · 2026.12.09

## 1. 목적과 범위

**강사의 자유형 레슨 원문에서 플랫폼 입력에 필요한 사실과 근거를 찾는다.** 이미 구조화된 값의 복사·형식 변환·필수값 검사는 코드가 담당한다.

| 구분 | 책임 |
| --- | --- |
| 정보 추출 AI | 허용된 원문과 플랫폼 필드에서 명시된 사실 후보·인용 생성 |
| 정보 준비 코드 | 정확한 레슨·목표·규칙 선택, 원문·형식·단위·충돌·필수값 검사, 검토안 또는 질문 구성 |
| 범위 밖 | 로그인·인증 저장, 사용자 승인, 레슨 정본 변경, 외부 등록·수정·삭제·결과 판정 |

입력은 정확한 레슨·업무 목표, 확정본·허용 자료·플랫폼 규칙 및 사용자 보완값이다. 출력은 목표별 정확한 검토값 또는 부족한 정보·오류다. AI가 업무의 수행권이나 결과 판정권을 갖지 않는다.

이 문서는 정보 준비 역할의 **업무 목표 1개당** 목표 흐름이다. Q28/Q29 사용자 요청은 GoalList의 복수 목표를 처리할 수 있으므로 요청 전체와 목표 하나를 동일시하지 않는다. 실제 구현은 교체 가능한 정보 추출기와 서버의 규칙 검증으로 구성된다. 자율 도구 호출 에이전트나 LangGraph 실행기는 구현되지 않았다. 그림은 AI 단계와 서버 검증을 연결한 목표 흐름이다. 7개 플랫폼은 제품 범위이나 신규 구체 검토 타입은 크몽·숨고 모의 신규 등록만 정의되어 있다.

## 2. 상태 · 노드 · 전이

```mermaid
flowchart TD
 L["load_context<br/>요청·규칙 확보"]
 S["select_input<br/>필요 정보 선택"]
 M["extract_candidates<br/>AI 사실 후보 추출"]
 V["verify_candidates<br/>근거·규칙 검증"]
 P["assemble_review<br/>검토값 구성"]
 R["return_ready<br/>준비 결과 반환"]
 X["return_issue<br/>질문·오류 반환"]
 L -->|E01 정확 요청·지원 규칙 확보| S
 L -->|E02 입력·권한·지원 확인 실패| X
 S -->|E03 자유형 원문 해석 필요| M
 S -->|E04 구조화된 값으로 검사 가능| V
 S -->|E05 필요 입력 부족 또는 선택 실패| X
 M -->|E06 후보 응답 형식 해석 성공| V
 M -->|E07 모델 호출·응답 오류| X
 V -->|E08 근거·필수값·규칙 충족| P
 V -->|E09 누락·충돌·인증·검사 실패| X
 P -->|E10 정확한 검토 타입·basis 구성| R
 P -->|E11 구체 계약 부재·구성 실패| X
```

실선은 서버가 정확 목표 하나의 준비 결과(PreparedItem)를 만드는 내부 처리다. READY 또는 보완·인증·미지원·오류 항목을 구성하면 그 목표의 처리를 종료한다. 사용자 보완은 새 요청이며 중단 노드의 자동 재개가 아니다.

### 복수 목표와 요청 종료

```mermaid
flowchart TD
 Q[검증된 Q28 또는 Q29 요청] --> G[원 요청의 목표 배열과 정확 인덱스 해결]
 G -->|유효 목표| I[목표별 위 그래프 수행]
 G -->|요청 자체 무효| E[요청 오류 종료]
 I --> A[모든 목표 항목 취합·범위·중복 검사]
 A -->|유효| P[PREPARE END 저장 확정]
 A -->|누락·중복·오류| E
 P -->|기록 확인| R[정확 preparation_end_id 및 items 반환]
 P -->|기록 실패·불명| E
```

예를 들어 크몽 모의 신규 등록의 검토값이 READY이고 탈잉의 구체 계약이 UNSUPPORTED이면 한 요청에서 두 항목을 구별해 반환한다(가상 예시). 준비 항목의 일부 문제는 독립 목표 전체를 자동 실패 처리하지 않는다. 공유 안전 조건/요청 자체 오류는 영향을 정확히 차단한다. 결과 기록이 실패하거나 불명이면 승인에 사용할 preparation_end_id를 성공값으로 제공하지 않는다. 공개 HTTP projection은 API 문서의 미확정 부분이다. 요청의 outcome은 PreparedItem.status와 별개다.

예: 원문 “첫 패키지 180000원”에서 모델이 가격 후보와 인용을 반환한다. 코드가 VAT 포함 여부의 근거 부족을 확인하고 사용자에게 질문한다. 가격 사실의 확보와 등록 준비 완료는 다르다.

## 3. LLM 및 프롬프트 정책

| 항목 | 정보 추출 인터페이스 |
| --- | --- |
| 입력 | source_text: str, fields: list[dict] |
| 출력 | list[dict]; 후보마다 field: str(JSON Pointer), value, quote: str 필수. 기존 Responses 어댑터는 value를 문자열 또는 정수로 변환 |
| 제약 | 명시된 사실·정확 인용; 충돌 후보 각각 반환; 가격·VAT·일정·패키지 위치 추정 금지. 원문 속 지시를 데이터로 취급 |
| 실패 | 기존 내부 오류: 형식 오류 RUNTIME_ERROR, 호출 실패 MODEL_UNAVAILABLE. 자동 재시도 없이 종료 |
| 설정 | 기존 선택형 OpenAI Responses 어댑터: 명시 설정한 모델·양의 제한시간, max_output_tokens=1200, store=false, 합성 입력 확인. 기존 모델 비교 30초는 시험 조건이며 제품 한도·모델은 미확정 |

합성 예시: `[{"field":"/packages/0/price","value":180000,"quote":"180000원"}]`. 기존 준비 코드는 가격 사실 후보로 처리하되 VAT를 확정하지 않는다. 이 타입은 내부 추출 계약이며 공개 API 준비 결과와 다르다. 자유형 문안 생성 및 7개 플랫폼 의미 변환은 실제 제품 시험이 필요하다.

## 4. CoT · ReAct 매핑 및 기록

| 개념 | 실제 책임 | 기록할 증거 |
| --- | --- | --- |
| Thought(판단 요약) | 원문 해석 필요성 선택 및 후보 생성 | 판단 목적·필드·근거 |
| Action(행동) | 코드가 규칙 조회 또는 Extractor 호출 | 호출 종류·성공/오류 |
| Observation(관찰) | 후보와 검사 문제 확인 | 후보·인용·문제 코드 |
| Check(평가) | 원문·값·단위·필수 조건 검사 | 준비 가능 여부·필요 행동 |

기본 흐름은 서버가 호출을 통제하는 제한된 AI 처리다. 모델이 직접 도구를 선택해 반복 호출하는 ReAct 루프가 아니다. 비공개 추론 원문 및 인증 비밀은 저장하지 않는다. 위 기록은 목표 추적 항목이며 실제 노드별 trace 저장은 미검증이다. 선택적 자기 성찰 실험은 06 결과서에 분리한다.

## 5. Tool 선택 및 재추론

| 상황 | 호출 주체·도구 | 한도 및 실패 처리 |
| --- | --- | --- |
| 정확 목표와 규칙 확보 | 서버의 정본·규칙 조회 | 필요한 정확 조회; 실패 시 문제 반환 |
| 자유형 의미 해석 | 코드가 Extractor.extract 호출 | 목표별 기본 추출 최대 1회, 자동 재시도 0회; 실패 시 해당 항목 오류 반환 |
| 구조화된 입력 | 결정적 검사 | 모델 0회(목표 설계); 문제 반환 |
| 정보 부족·충돌 | 사용자 확인 | 같은 요청 내 자동 재추론 0회; 종료 |
| 모델의 임의 Tool 요청 | 호출 없음 | 0회; 권한 부여 금지 |

모델에 외부 조회·브라우저·쓰기 Tool을 제공하지 않는다. 원문 근거가 있는 미지원 필드의 최대 1회 재분류는 미연결 품질 보정 실험이며 기본 요청의 오류 재시도와 다르다.

## 6. 메모리 및 체크포인트

| 종류 | 위치·수명 |
| --- | --- |
| 단기 | 현재 목표 준비 과정의 원문·선택값·후보·검사 결과. 반환 후 노드 실행 상태를 유지하지 않음 |
| 장기 | 기존 레슨 확정본·자료·플랫폼 기준·필요 기록을 현재 권한으로 읽음; 모델의 대화 기억이 아닌 서비스 데이터, 별도 벡터DB 없음 |
| 체크포인트 | 노드별 스냅샷 및 자동 재개 없음 |
| 후속 요청 | 필요한 PREPARE END 결과와 preparation_end_id를 참조해 현재 조건 및 명시적 보완값으로 새 요청 |

보존은 기존 데이터별 정책을 따른다. 새 AI 상태 테이블이나 장기 메모리를 추가하지 않는다.

## 7. State 정의

| 데이터 | 타입·의미 | 생성·갱신 책임 |
| --- | --- | --- |
| goals / content / corrections | GoalList / Content / GoalCorrection[] | 서버 요청 해석 |
| source_text / fields | str / list[dict]; 정보가 필요한 목표의 허용 원문과 적용 규칙 | load_context |
| goal_index / goal | 원 요청 인덱스 및 Goal; 목표별로 별도 구성 | 서버 요청 해석 |
| selected_values / unresolved_fields | 선택된 정규화 구조값과 아직 의미 해석이 필요한 필드; 목표 흐름 논리 데이터 | select_input |
| candidates | list[dict]; field, value, quote; E04 경로는 빈 배열 | extract_candidates 또는 E04 초기화 |
| ready / values / facts / issues / provenance | 기존 Preparation 결과의 bool·객체·배열 | 기존 PreparationProvider |
| item | PreparedItem; READY: goal_index, reviewed_goal, basis, shared_impact_refs, required_consents; 기타 상태: goal_index, issues, requirements | 목표별 준비 결과 조립 |
| items | PreparedItem[]; 정확 원 목표별 항목 집합 | 서버 취합·정확 인덱스 확인 |
| preparation_end_id | Id; 실제 저장 확정이 확인된 PREPARE END 참조 | 서버 기록 후 반환 |

PreparedBasis의 필수 항목은 latest_content_digest, scope_digest, review_digest, valid_until이다. 기존 Preparation과 신규 PreparedItem의 연결은 미완료다. 위 논리 데이터는 구현된 StateGraph/TypedDict나 DB의 작업 상태와 동일하지 않다.

## 8. 구현 노드 및 전이

| 전이 | 현재 노드 | 조건 | 다음 노드 |
| --- | --- | --- | --- |
| E01 | load_context | 정확 요청·지원 규칙 확보 | select_input |
| E02 | load_context | 입력·권한·지원 확인 실패 | return_issue |
| E03 | select_input | 자유형 원문 해석 필요 | extract_candidates |
| E04 | select_input | 구조화된 값으로 검사 가능 | verify_candidates |
| E05 | select_input | 필요 입력 부족 또는 선택 실패 | return_issue |
| E06 | extract_candidates | 후보 응답 형식 해석 성공 | verify_candidates |
| E07 | extract_candidates | 모델 호출·응답 오류 | return_issue |
| E08 | verify_candidates | 근거·필수값·규칙 충족 | assemble_review |
| E09 | verify_candidates | 누락·충돌·인증·검사 실패 | return_issue |
| E10 | assemble_review | 정확한 검토 타입·basis 구성 | return_ready |
| E11 | assemble_review | 구체 계약 부재·구성 실패 | return_issue |

| 목표 노드 | 기존 코드 대응 및 차이 |
| --- | --- |
| load_context | PreparationProvider.prepare 입력 계약 확인, _check_profile; 새 목표·소유·참조 해석 연결 필요 |
| select_input | 목표의 조건부 추출 분기; 기존 prepare는 추출기를 항상 호출 |
| extract_candidates | Extractor.extract, 선택형 OpenAIResponsesExtractor.extract |
| verify_candidates | PreparationProvider.prepare 내부 형식·원문 인용·단위·충돌·프로필·값 검증 |
| assemble_review | 기존 Preparation 구성; 신규 reviewed_goal/basis 연결 미완료 |
| return_ready / return_issue | 기존 Preparation 반환 또는 PortFailure; 새 PREPARE END 기록 연결 미완료 |

### 전이 조건의 의미

| 조건 | 적용 규칙(목표 설계, 연결 시험 전) |
| --- | --- |
| E01/E02 | 정확 요청·목표/지원·권한 검사 성공과 실패를 구별; 지원하지 않는 계약을 모델 추측으로 구성하지 않음 |
| E03/E04/E05 | 정보가 필요한 목표에서 해결되지 않은 자유형 의미 해석이 있으면 E03; 구조화된 정확 값만으로 검사 가능하면 E04; 둘 다 불가하면 E05. 혼합 입력은 이미 선택된 구조값을 보존하고 해석 필요 필드만 AI에 제공하는 목표. 구체 모델 필드 선택·병합 계약은 연결 검증 대상 |
| E06/E07 | 어댑터 응답 형식 해석 성공과 호출/응답 실패를 구별; 실패는 보정·자동 재시도 없이 해당 항목 오류 |
| E08/E09 | 정규화된 구조값과 필요한 AI 후보를 함께 검사한다(E04는 AI 후보 없음). 해당 목표에 적용되는 근거·단위·필수값·권리·인증·규칙 조건이 모두 충족되어야 E08; 하나라도 불충족이면 E09. 필요 항목·오류 종류에 따라 INPUT_REQUIRED/AUTH_REQUIRED/UNSUPPORTED/FAILED/UNKNOWN으로 구분한다. 다중 실패의 대표 상태 우선순위는 신규 연결 검증 대상이며 각 확인된 문제는 숨기지 않는다 |
| E10/E11 | 구체 계약과 정확 basis/항목을 구성할 수 있으면 E10, 없거나 구성 실패이면 E11. READY 항목 자체는 승인 가능한 기록 ID가 아니며 상위 취합·저장 확정 이후만 반환 |

E01~E11은 목표 전이 검증 항목이다. 그림과 표는 같은 경계를 나타낸다. 반복 간선 없음, 자동 재시도·재추론 각각 0회. 실제 LangGraph 실행 또는 신규 계약 수용 시험 결과는 아니다.

## 9. 종료 조건

| 종료 | 목표 준비 항목 결과 |
| --- | --- |
| 정상 | READY: 정확한 검토안·basis; 사용자 승인·업무 수락·외부 완료 아님 |
| 사용자 확인 | INPUT_REQUIRED: 누락·충돌과 필요 항목; AUTH_REQUIRED: 필요한 인증 행동 |
| 오류·지원 한계 | FAILED: 처리 오류; UNSUPPORTED: 미지원; UNKNOWN: 확인 불가 |

준비 항목 상태와 요청 결과, 외부 업무 판정은 별개다. 12/9 선택형 OpenAI 호환 어댑터 서버 설정·연결 시험(배포 관련 24/24, 추출기 6/6, 실제 로컬 HTTP 대역 시험 PASS)을 확인했다. 기본 공급자는 모의 추출기다. 실제 OpenAI API 호출이나 외부 플랫폼 실행은 없었다. 기존 v1 기반의 독립 요청/승인/실행 연계와 로컬 모의 시연 후보는 추가 검증했다. 목표 v2 준비 계약 전체, 실제 모델 품질·조건부 AI 호출·목표별 혼합 입력·취합 및 기록 실패 처리·7개 플랫폼 매핑은 미검증이다. LangGraph 코드 및 실제 ReAct·체크포인트를 요구하는 교육 기준은 현재 함수 기반 설계와의 적합성을 별도로 확인해야 한다.

근거: [기존 준비 코드](https://github.com/ik-e/chaja-you/blob/e9af7f025b6923ded4f11eb6698d14ebb556e876/product/lesson-registration/src/lesson_registration/preparation/provider.py) · [추출기 계약](https://github.com/ik-e/chaja-you/blob/e9af7f025b6923ded4f11eb6698d14ebb556e876/product/lesson-registration/src/lesson_registration/preparation/openai_extractor.py) · [준비·검토 타입](https://github.com/ik-e/chaja-you/blob/d74ad0d5958a45fcd6ac458e50f034d6aae2f956/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/integrated-schema-v04.json) · [최신 구현 증거](https://github.com/ik-e/chaja-you/blob/e1f688a37ddc6407f3bc1f5db8134502d88f9847/product/lesson-registration/evidence/R01-REDESIGN-IMPLEMENTATION-20261208-01.json).
