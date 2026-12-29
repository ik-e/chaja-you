# R03 TASK-072 — Reference 모니터링·갱신·복구 및 전문 AI 예외 대응 통합 설계서 v0.8

- 작성일: 2026-12-18 / 작성: R03
- 기준: DB V11(`origin/r01/db-reference-minimal-20261216` @ `6837c4ed`, 2026-12-18 확정 무결성 규칙), R01 12/17 회신(게시 상태 미저장·최대 버전 = 활성본·복구 = 신규 버전), R01 12/18 "Reference 저장 및 사용 정책 변경", R04 TASK-073 v0.7, R05 TASK-074 v1.0·AI 예외 대응 설계. 적용 근거와 공통 기준 포인터 차이는 [최종 검증 보고서 §1](./TASK-072_final-closeout-20261218.md#1-검증-기준)을 참조한다.
- 대체 관계: **v0.7 통합 설계서를 대체한다.** v0.7에서 바뀌지 않은 상세 기준(7개 플랫폼 관측 프로파일, 크몽 사례, 보안 가드레일 등)은 v0.7 해당 절을 그대로 참조한다(10절 표). v0.7의 generation·활성 포인터·admission 게이트·롤백 포인터 개념은 **폐기**한다(11절).
- 상태: 논리 설계. 플랫폼·모델 호출 NOT_RUN. 검증: 라우팅 합성 시험 31/31, V11 표현 검사 10/10, **실제 PostgreSQL 14 + V11 schema.sql 저장 절차 시험 8/8**(8칸).

## 상세 문서 지도

| 주제 | 문서 |
|---|---|
| 모듈 책임·외부 입출력 계약(통합 설계 입력) | `TASK-072_R03-module-contract-summary-20261218.md` |
| V11 저장·사용 시점 실패·복구 절차 | `TASK-072_V11-reference-save-use-restore-v0.8-draft-20261217.md`(0절 우선) |
| 저장·복구 전이 원장·합성 시험 | `TASK-072_v0.8-save-restore-transition-ledger-20261218.md`, `…-tests-20261218.py` |
| AI 판단 범위(A안: 의미 매핑·필수/선택·신규 항목 분류) | `TASK-072_AI-judgment-scope-expansion-A-v0.8-draft-20261217.md` |
| AI 프롬프트(MA-MAP·MA-REQ·MA-CLS) | `TASK-072_MA-prompt-draft-v0.2-20261217.md` |
| 전문 AI 대체 경로(R05 연계) | `TASK-072_specialist-ai-alternative-path-proposal-20261218.md` |
| R04·R05 계약 대조 | `TASK-072_R04-R05-contract-crosscheck-20261218.md` |
| V11 규칙 검토·R01 회신 | `TASK-072_DB-V11-reference-version-rules-review-20261217.md` |
| 프람피 FAQ 고정 문항 관측 | `TASK-072_prompie-faq-fixed-questions-observation-20261218.md` |
| 최종 검증·완료 기준·후속 검증 | [최종 검증 보고서](./TASK-072_final-closeout-20261218.md) |
| 전체 검토(개정 근거) | `TASK-072_design-set-review-20261218.md` |

## 1칸. 목적과 범위

### 목표

7개 플랫폼의 등록·수정·삭제·조회 화면 규격을 read-only로 관측하고, 활성 Reference와 비교해 변경이 확인되면 **구조·규격·관측 근거를 검증한 신규 버전**을 저장한다. 실제 동작은 R04 변환·R05 대행의 **사용 시점**에 검증되며, 사용 실패 시 이전 버전으로 복구하거나 해당 범위를 중단하고 운영자에게 알린다. 정상 코드 경로로 처리할 수 없는 구조 변경에만 전문 AI가 진단·대체 경로를 제안한다.

### 구조

| 구성 | 역할 | 권한 경계 |
|---|---|---|
| 코드 제어기 | 실행 트리거, 범위, 라우팅, 카운터, 검증, 저장, 통지, 종료 | 모든 판정·저장의 주체 |
| 7개 관측 어댑터 | 허용된 화면 read-only 관측, 근거 수집 | Reference 구조 변경 권한 없음 |
| 일반 LLM(MA) | 코드 규칙으로 정해지지 않는 의미 매핑·필수/선택·신규 항목 분류를 **제안** | 저장·확정·Tool 실행 권한 없음 |
| R03 저장 모듈 | V11 규칙대로 신규 버전 INSERT(동시성 처리 포함) | `platforms` INSERT만(R01 쓰기 권한 등록 필요) |
| 전문 AI | 구조 변경으로 막힌 단계의 대체 후보 1개 선택 또는 진단 | 직접 도구 0개, 실행은 R05 관문만 |
| R04 / R05 | 사용 시점 검증, 실패 피드백, 변환·대행 실행 | R03 Reference를 바꾸지 않음 |

### 실행 트리거

| 트리거 | 범위 |
|---|---|
| 정기 run(활성화 보류) | 설계 후보는 **매일 00:00 1회**, 7개 플랫폼 Reference read-only 관측. 이전 run이 끝나지 않았으면 새 run 없이 보고. 스케줄러 활성화와 시간대는 R01 통합 범위 |
| 대상 범위 즉시 관측 run | R04·R05 사용 시점 실패 피드백 또는 전문 AI 성공 후보가 생기면 해당 page 범위만 즉시 관측(R01 12/18 "업무 실행 중 변경 감지 시 신규 Reference 생성") |
| incident 재검증 run | 갱신·복구 저장 또는 운영자 재개 요청 뒤 원래 실패 범위를 현재 최대 버전의 일반 경로로 확인 |

## 2칸. 노드·전이 개요

### 정상 모니터링·갱신

| 노드 | 업무 | 담당 |
|---|---|---|
| M01 | 활성본(같은 `homepage_url`의 최대 `reference.version`) 조회, 범위 확정 | 코드 |
| M02 | read-only 관측, 근거 수집 | 어댑터 |
| M03 | 관측값 추출·변환(V11 Reference 형식 projection) | 코드 |
| MA | 조건부 AI 제안(MA-MAP / MA-REQ / MA-CLS) | LLM 제안 → 코드 검증 |
| M04 | 결정적 비교, 변경 분류 | 코드 |
| M05 | 확정 변경을 활성본 pages에 병합 → `{version: base+1, pages}` | 코드 |
| M06 | 의미 검증(G1~G7) | 코드 |
| M07V | **저장 시점 검증**: 구조(V11 Schema·SQL 규칙)·규격·변경 항목별 관측 근거 | 코드 |
| M07A~C | 기준 최신성 확인 → INSERT → 불명 시 조회 | R03 저장 모듈 |
| M08C | 저장 확인(readback digest, 최대 버전 여부) | 코드 |
| MR | 결과 기록, 최대 버전 변경 통지 | 코드 |

### 사용 시점 실패·복구·중단

| 노드 | 업무 |
|---|---|
| M09 | R04(I9)·R05(I2) 사용 실패 피드백 접수·검증 |
| M08E | R03 관측 어댑터가 같은 실패 범위를 읽고 R03 코드가 직전 버전 사용 가능 여부를 판정 |
| M08D | 직전 pages 복사 복구 버전 저장 |
| MI | 해당 범위 정상 실행 중단, incident 기록, 운영자 긴급 알림, 전문 AI 인계 |
| SCOPED_RUN | 대상 범위 즉시 관측에서 변경을 확인하면 M03~M07V로 신규 버전 저장. 별도 재검증에서 원래 실패 범위의 최신 버전 해소를 확인하면 incident 종료 |

### 전문 AI (S01~S08 유지, 진입·입출력 갱신)

실행 중 진입(R05가 목표 수행 중 구조 변경 발견, 미전송 입증)과 모니터링 진입(양쪽 불가, 진단 전용) 두 경로. 상세는 전문 AI 제안 문서 1절.

```mermaid
flowchart TD
    T["00:00 정기 run / 즉시 관측 run / 운영자 재개"] --> M01["M01 최대 버전 조회"]
    M01 --> M02["M02 read-only 관측"] --> M03["M03 추출·변환"]
    M03 -.->|코드로 결정 불가 + 근거 충분| MA["MA AI 제안"]
    MA -->|코드 검증 통과| M04
    MA -->|미검증| MR
    M03 --> M04["M04 비교"]
    M04 -->|변경 없음| MR
    M04 -->|변경| M05["M05 병합"] --> M06["M06 의미 검증"] --> M07V["M07V 저장 시점 검증"]
    M07V -->|통과| SAVE["M07A~C 저장(최대+1)"]
    M07V -->|실패·근거 부족| MR
    SAVE --> M08C["M08C 저장 확인"] --> MR["MR 기록·통지(UPDATE/RESTORE)"]
    U["R04·R05 사용 시점 실패"] --> M09["M09 피드백 접수"] --> M08E["M08E 직전 버전 확인"]
    M08E -->|사용 가능| M08D["M08D 복구 버전 저장"] --> M08C
    M08E -->|불가·없음| MI["MI 범위 중단 + 운영자 알림 + 전문 AI"]
    MI --> SR["대상 범위 즉시 관측 run"] --> M03
    M08C -.->|열린 incident 재검증| RECHECK["현재 최대 버전으로 원래 실패 범위 재검증"]
    RECHECK -->|해소 근거 확인| CLOSE["incident 종료 기록"]
    RECHECK -->|실패·불명확·범위/버전 불일치| HOLD["incident 유지"]
```

정확한 전이(MV-01~35)와 한도는 8칸.

## 3칸. LLM 및 프롬프트 정책

| 모듈 | 호출 조건 | 출력 | 통제 |
|---|---|---|---|
| MA-MAP 의미 매핑 | 관측 요소와 기존 항목의 대응을 코드로 유일하게 정할 수 없고 근거 충분 | `mapping_status`, `matched_reference_target`, `proposed_change_type`, before/observed/proposed, `evidence_ids` | 코드가 유일성·관측값·근거 확인, 불충분 HOLD |
| MA-REQ 필수/선택 | 신규·변경 INPUT 항목의 필수 여부를 플랫폼 신호 규칙으로 정할 수 없음 | `requiredness`(REQUIRED/OPTIONAL/CONDITIONAL/UNKNOWN), `signal_type`, `signal_layer`, `condition_ref` | OPTIONAL은 명시 신호 또는 표시 체계 대비 부재만, UNKNOWN은 HOLD. 반영 위치는 INPUT action `value_required`(조건부는 `when`) |
| MA-CLS 신규 항목 분류 | FIELD_ADDED 후보의 동작 유형·중복 여부를 코드로 정할 수 없음 | `action_types[]`, `value_type`, `duplicate_of`, `is_new_item` | V11 허용값·관측 속성과 모순 금지, locator는 코드가 생성 |
| 전문 AI | 실행 중 진입(목표 단위) | 후보 1개 선택 / 추가 관측 요청 / 없음 | 후보는 코드가 좁힌 최대 5개 중에서만 |

R03은 **코드가 제어하는 워크플로 하나에 조건부 AI 판단을 붙이는 구조**를 선택한다. MA-MAP·REQ·CLS는 같은 모듈 안에서 서로 다른 출력 검증 규칙을 적용하는 프롬프트 경로다. 관측·비교·저장·incident 상태는 코드의 단일 writer가 관리해 재시도와 버전 대조를 일관되게 처리한다. 전문 AI는 동일 범위에서 두 기준의 실패가 확인된 경우에만 제한된 진단 또는 후보 제안을 맡는다. 일반 MA와 전문 AI는 각자 독립적으로 목표를 정하거나 결과를 실행하는 에이전트로 구성하지 않는다. R05 코드는 별도 승인·효과·권한 검증과 실행·결과 판정을 맡는다.

공통 규칙(프롬프트 v0.2): 관측 데이터는 비신뢰 블록으로 격리, 입력에 없는 값·ID·locator·URL 생성 금지, 근거 ID 필수, 복수 후보면 선택 금지, 추론 과정 미출력, strict JSON. 한도: 플랫폼당 run별 MA 호출 20회, FIELD_ADDED 10개 초과 시 호출 전 HOLD + `LARGE_CHANGE_DETECTED`. 모니터링 MA 형식 오류 재생성 1회, 전문 AI 실행 중 진입은 재호출 0회(R05 정책). 정형 경로 LLM 호출 0회 목표는 유지. 모델·비용은 B0(코드)/B1(제한 AI)/B1-A(A안) 평가 후 선정.

## 4칸. 판단 근거 추적

| 개념 | 노드 | 기록 |
|---|---|---|
| 관측 | M02, SCOPED_RUN | 범위, page·element coverage, 근거 ID, 관측 시각 |
| 판단 | MA, 전문 AI | 짧은 근거, uncertainty, 근거 ID, 모델·프롬프트·정책 블록 버전 |
| 행동 | M07B·M08D(저장), R05 S06(외부 실행) | 저장 버전·digest, 실행 결과 참조 |
| 검증 | M06, M07V, M08C, 사용 시점(R04·R05) | 검증 결과, 실패 사유 |
| 종료·인계 | MR, MI | run 결과(O6), 통지, incident, 알림 상태 |

## 5칸. Tool·권한·재시도

| 도구(논리) | 주체 | 조건 |
|---|---|---|
| reference.read_max_version | R03·R04·R05 (R01 API) | 같은 `homepage_url`의 최대 `reference.version` 행 |
| browser.open_allowlisted / read_dom / screenshot_redacted | R03 관측 어댑터 | 허용 origin·승인 계정, 읽기만, 입력란 조작 금지(자동저장 위험) |
| llm.analyze_mapping / classify_requiredness / classify_new_item | MA | 3칸 조건, Tool 실행 없음 |
| diff / merge / validate | 코드 | M04~M07V |
| reference.insert_version | R03 저장 모듈 | 그룹 advisory lock + 최대 버전 재확인 + INSERT, 유일 인덱스가 최종 방어선 |
| reference.lookup_version | R03 저장 모듈 | `(homepage_url, version)` 조회, 저장 불명 확인 |
| incident.record / close, alert.send, notice.max_version_changed | 코드 | 중복 방지, 전달 상태 기록 |
| 직전 버전 관측·진단용 추가 읽기 | R03 관측 어댑터 | 실패 범위에서 읽기만 수행. 전문 AI 직접 도구 0개 |
| 승인된 업무의 화면 실행·결과 확인 | R05 로컬 코드 | R05 실행 관문 및 결과 확인 규칙 적용 |
| DB 직접 쓰기·임의 SQL/JS/HTTP·스키마 변경 | LLM 금지 | 제공하지 않음 |

| 반복 | 상한 | 초과 시 |
|---|---|---|
| M02 일시적 읽기 실패 | 재시도 1회 | PARTIAL/UNKNOWN. 접근 거부·CAPTCHA 우회 금지 |
| STALE 재비교 | 1회 | STALE_BASE |
| 저장 불명 → 미저장 확인 후 재INSERT | 1회 | SAVE_UNKNOWN, 운영자, 재저장 금지 |
| incident 중 범위당 R03 저장(복구·갱신) | 1회 | INCIDENT_SAVE_LIMIT, 운영자 |
| MA 형식 오류 | 1회(모니터링) / 0회(실행 중 진입) | NEEDS_REVIEW / HOLD |
| 전문 AI | 목표당 호출 1회, 후보 1개, 추가 읽기 1회(사실 2개), 총 30초 | 진단 결과로 종료 |

## 6칸. 기록·중단 복구

| 유형 | 내용 | 위치 |
|---|---|---|
| Reference 버전 | `platforms` 행(버전마다 1행, 수정·삭제 불가) | DB V11 |
| run 결과 | outcome, result_code, 버전, 오류 | operations(O6, 매핑은 R01 API 설계) |
| incident | 실패 버전 행, 범위, 상태, 해소 확인 버전·근거 | 논리 계약 A8 및 R03 계약 정리 0.1절. 기록 형식은 통합 설계에서 결정 |
| 후보·검증 결과(미저장) | 저장하지 않은 후보 JSON, M07V 결과 | 런타임 실행 기록 |
| 근거 | 마스킹 artifact·hash, 관측 조건 | 보존 기간 미정, 비밀 원문 금지 |

중단 후 재개: 저장 중 프로세스가 끝나면 다음 실행에서 `(homepage_url, base+1)`를 먼저 조회해 저장 여부를 확정한다(M07C 규칙). 읽기 단계는 새 run으로 다시 시작한다. 별도 장기 기억·벡터 DB는 쓰지 않는다.

## 7칸. State 필드 (v0.7 대비 변경)

| 필드 | 변경 |
|---|---|
| `base` | `{reference_row_id, reference_version, reference_digest, homepage_url, pages_ref}` (revision_id·generation 삭제) |
| `persistence` | `{base_version, target_version, reference_digest, save_status, saved_row_id}` (attempt_id 대신 `(homepage_url, target_version)`로 식별) |
| `activation` | **삭제**(저장 = 활성) |
| `save_check` | 신규. `{readback_digest_ok, is_max_version}` |
| `use_failure` | 신규. `{source(R04/R05), feedback_ref, failed_scope, previous_check}` |
| `incident` | `{incident_ref, scope_key, failed_row_id, opened_at, r03_saves_in_scope}` |
| `notice` | `{change_kind, reference_version, previous_version, restored_from_version}` |
| `health_review` | `use_failure`로 대체 |

나머지 필드(correlation_id, run_id, scope, observation, projection, diff, draft, validation, counters, errors, final_result, S 계열)는 v0.7 7칸과 같다. 단일 writer 원칙 유지.

## 8칸. 전이 원장과 시험

- 저장·사용 시점 실패·복구: **MV-01~MV-35**(v0.7 MT-22~52·60 대체). 원장·시나리오 29개·불변 조건(시나리오당 DB 쓰기 1회 이하, 원장 밖 전이 0, 미시험 전이 0)은 전이 원장 문서. 합성 시험 **31/31 통과**. 저장 확인(MV-17)과 incident 종료(MV-35)를 분리하고, 범위·버전·근거가 맞지 않으면 유지하는 경로(MV-34)를 확인했다.
- V11 표현 검사 `TASK-072_v0.8-v11-representation-check-20261218.py` **10/10**: 조건부 필수(`value_required.when`)·OPTIONAL·프람피 FAQ 템플릿이 V11 스키마를 통과하고, 순서 필드·item 종류·revision_id·V10 루트 배열은 거부됨. page_url 중복은 SQL 규칙만 거부하므로 M07V는 JSON Schema와 SQL 규칙을 모두 적용한다.
- 실제 DB 시험 `TASK-072_v0.8-v11-postgres-save-tests-20261218.py` **8/8**(PostgreSQL 14 일회용 클러스터, V11 schema.sql): 정상 저장·name/is_supported 복사, advisory lock 동시 저장(두 번째는 대기 후 STALE), 잠금 없이도 유일 인덱스가 중복 차단, 저장 불명 후 재시도 차단, 복구 = 새 버전·digest 동일, 복구 경합 시 ALREADY_RESTORED 판정, 저장본 수정·삭제 거부, SQL 규칙의 중복 page_url·추가 키 거부.
- 관측·변환(MT-01~21), MA(MT-09~13, A안 MT-09a·11a 추가), 전문 AI(ST-01~25)는 v0.7 8칸을 유지한다. A안 FIELD_ADDED 합성 시험 **13/13 통과**. MT-15·09a·11a·12·13 전이를 모두 실행했고 코드 검증에 통과한 항목만 M05에 진입했다. [시험 코드](./TASK-072_v0.8-a-plan-validation-tests-20261218.py)
- v0.8 재시작 복구 시험 **5/5 통과**(Windows, 일회용 PostgreSQL 14.24, V11 DDL). 일반 저장과 M08D 복구 저장에서 커밋 전후에 저장 프로세스를 각각 강제 종료했다. 새 연결에서 커밋 전은 `NOT_FOUND` 뒤 1회 재저장, 커밋 후는 `FOUND_SAME_DIGEST`와 같은 기준 버전 재요청 시 `STALE`을 확인했다. 잠금 대기 중인 다른 저장도 종료 후 완료됐다. v0.7 활성화 게이트 시험은 이력으로 보존한다. [시험 코드](./TASK-072_v0.8-v11-postgres-restart-tests-20261218.py)

## 9칸. 종료 상태

| 워크플로 | 종료 상태 | 의미 |
|---|---|---|
| M | NO_CHANGE | 변경 없음, 쓰기 없음 |
| M | INVALID / INSUFFICIENT_EVIDENCE / PARTIAL / NEEDS_REVIEW | 저장 안 함, 활성본 유지 |
| M | STALE_BASE | 다른 작업이 먼저 저장, 다음 run에서 새 기준 비교 |
| M | SAVE_FAILED / SAVE_UNKNOWN / READBACK_MISMATCH | 활성본 유지 또는 운영자 확인, 재저장 금지 |
| M | NEW_ACTIVE / SUPERSEDED | 신규 버전 저장(최대 버전) / 더 큰 버전이 이미 있음 |
| M | RESTORED / ALREADY_RESTORED | 복구 버전 저장 / 다른 작업이 이미 복구 |
| M | SCOPE_STOPPED | 양쪽 불가로 MI에서 범위 중단 및 incident 개방을 기록하는 시점의 상태 |
| M | INCIDENT_REMAINS_OPEN | 열린 incident의 재검증(MV-34)이 실패·불명확하거나 해소 근거가 맞지 않음. 진입 경로에 관계없이 MR에서 같은 결과 반환 |
| M | INCIDENT_CLOSED_NO_SAVE | 같은 범위의 현재 최대 버전 정상 경로에서 해소를 입증해 종료(MV-35). 이 검증 run의 Reference 쓰기·변경 통지 0회 |
| M | INCIDENT_SAVE_LIMIT / PREVIOUS_UNKNOWN / RECOVERY_* | 운영자 확인 필요 |
| S | v0.7 9칸 S 계열 유지 | R05 결과 판정 기준 |
| incident | CLOSED | 현재 최대 버전의 일반 경로에서 원래 실패 범위의 해소 근거 확인. 저장 성공·운영자 재개 요청 후에는 재검증 |

## 10칸. v0.7에서 그대로 참조하는 부분

| v0.7 절 | 내용 | v0.8 적용 시 주의 |
|---|---|---|
| A2 | 7개 플랫폼 관측 프로파일·URL | 그대로 |
| A4 | 공통 관찰 데이터·근거·관측 상태(PRESENT·ABSENT_CONFIRMED·HIDDEN 등) | 그대로 |
| A5 | 추출·변환 규칙 | **루트는 V11 `{version, pages}`**. A5의 "JSON root는 배열"은 `pages`로 읽는다. 필수/선택은 INPUT action `value_required`(조건부는 `when`) |
| A5.1 | 크몽 카테고리 관측→변환 사례 | 그대로(F02~F04 HOLD 유지) |
| A6 | 비교 알고리즘·변경 분류 | 그대로. FIELD_ADDED는 A안 MA-CLS·MA-REQ 적용 |
| A7 | 병합·검증 게이트 G1~G7 | M05 출력은 `{version: base+1, pages}`. G1~G7 뒤에 M07V |
| 부록 C | 전문 AI 계약 | 용어를 V11로 바꾸고 전문 AI 제안 문서 4절 입출력이 우선 |
| 부록 E | 보안 가드레일 | 그대로 |

## 11칸. 폐기·대체 목록

| v0.7 개념 | v0.8 |
|---|---|
| 비활성 저장 → 활성화 CAS(M08A·M08B) | 저장 = 활성. 저장 전 M07V |
| 활성 포인터, `active_revision_id`, `activation_generation` | 최대 `reference.version` |
| `revision_id`, `generation`, `hash` | `platforms.id`(`reference_row_id`), `reference.version`, `reference_digest`(pages만, RFC 8785 → SHA-256, 런타임 계산) |
| admission 게이트(OPEN/CHECKING/BLOCKED), 채택 상태 | 저장 = 채택. 외부 실행 허용은 최대 버전 행 `is_supported`(A7 제안). 범위 중단은 열린 incident(A8 제안) |
| `ReferenceChangeNotice` phase(SAVED_INACTIVE, ACTIVE_CONFIRMED, ROLLBACK_CONFIRMED 등), `ReferenceRead` | 최대 버전 변경 통지(`change_kind` UPDATE/RESTORE), R01 API 직접 조회 |
| 롤백(포인터 되돌리기) | 직전 pages 복사 신규 버전 |
| 저장 전 사용 가능성 검증(R04·R05 dry-run 필수) | 저장 시점 구조·규격·근거 검증, 사용 검증은 R04·R05 사용 시점, dry-run 보조 |
| 형식 오류 재생성 1회(전 경로) | 모니터링 MA만 1회, 전문 AI 실행 중 진입 0회 |
| 이전본·활성본 보존 기간 미정 | 영구 보존(V11 삭제 금지 트리거) |

## 12칸. 모듈 간 계약 상태

| ID | 내용 | 상태 |
|---|---|---|
| A1 | 실행 게이트 폐기, R05는 전송 직전 고정 버전 = 최대 버전 확인 | R03 제안, R01·R05 공유함 |
| A2 | 저장 전 사용 가능성 기준 | R01 12/18 정책으로 대체 |
| A3 | 최대 버전 변경 통지. 수신 여부와 별도로 사용 직전 최대 버전 확인 | R01 통합 범위 확인. 물리 전달 방식은 통합 설계에서 결정 |
| A5 | 양쪽 불가 시 중단 + 운영자 + 전문 AI | R01 12/18 정책과 일치 |
| A6 | pins `platform_id` = 버전 행 | R04 v0.6 반영으로 해소 |
| A7 | 채택 = 저장, 실행 허용 = `is_supported`, operation_scope = `effect.operation` | R04 v0.7 및 R01 후보 D2와 논리 일치. R05 최종 관문과 계약 통합 확인 필요 |
| A8 | 열린 incident 조회. 같은 범위의 현재 최대 버전에서 원래 실패 해소를 확인한 뒤 종료 | R01 통합 범위 확인 및 종료 조건 재검토 요청 반영. R04·R05의 재검증 적용 확인 대기 |
| 전문 AI | 대체 경로 탐색·구성, R03↔R05 입출력 | R03 제안, R05 공유함 |
| Q-R03-6 | 프람피 FAQ 고정 문항 | R04 공유 완료 |

R01이 통합 범위를 확인한 네 기능의 시점·조건, 입출력, 실패 처리 및 재검토 근거는 [R03 계약 정리 0.1절](./TASK-072_R03-module-contract-summary-20261218.md#01-r01-후속-회신-대조-및-통합-설계-입력)에 있다.

## 13칸. 미확정·추가 검증

| 항목 | 담당 |
|---|---|
| incident 조회, 최대 버전 변경 통지, R03 저장 권한, run 결과 기록의 통합 계약 및 운영 PostgreSQL 버전 확인 | R01 |
| I2 실패 JSON → 복구·보류 합성 연결 10/10 재검증. 전송 규격과 R03 어댑터의 같은 화면 재현 확인 | R03·R05 |
| R04 v0.7의 A7·A8·통지 논리는 대조 완료. I8·I9 필드 왕복과 통지/직접 조회 연동 확인 | R01·R03·R04 |
| 플랫폼별 필수 표시 신호의 DOM 판정 방법, 숨고·프람피 신호 재관측 | R03 |
| A안 합성 시험 13/13 완료. 실제 모델의 MA-REQ/MA-CLS 정확도·호출 비용·지연(B1-A) 평가 미실시 | R03 |
| ~~실제 PostgreSQL 동시 저장·복구 경합~~ → 8칸 시험 8/8 완료(PostgreSQL 14). 저장 프로세스 종료 모의 5/5 완료(8칸). 운영 PostgreSQL 버전 및 실제 모듈 재기동 미검증 | R03 |
| B0/B1/B1-A 모델 평가, 비용 단가 | R03 |
| 프람피 FAQ 저장·삭제 모달 DOM 식별자, 15자 미만 저장 동작 | R03 |
