# r03-app 상세 설계 및 구현 계획 — TASK-050 (R03)

- 작성일: 2026-11-25 · 작성: R03
- TASK: [TASK-050](../../../../../docs/artifacts/tasks/TASK-050.json) "공통 앱·API·저장·결과 판정 구현" · 상태: R01 배정, 착수 준비
- Phase: [PHASE-20261125-01](../../../../../docs/human/phase-intents/PHASE-20261125-01.md) 공통 계약 기반 mock 제품 개발
- 패키지: `r03-app` · 브랜치: `r03/product-app` · 기준 commit: `98b446c` (bootstrap), 배정 `65aed37`, **공통 기준 `c4742a1`** (main 병합, `check-changes --base`)
- 담당 경로: `src/lesson_registration/app/`, `tests/modules/app/`
- 근거 설계: CS-01·02·03·05·06 ([공통 설계 V1](../../../../../docs/artifacts/design/lesson-registration-20261124/COMMON-INTEGRATION-V1.md), common-integration-v1.json, data-schema-v4.1.json, platform-profiles-v2.json)

> 이 문서의 결정은 r03-app 내부의 국소 결정이다. 공통 계약·의존성·다른 담당 영역에 영향을 주는 항목은 §7에 따로 모아 R01에게 제안한다.

## 1. 목적과 범위

공통 서버(H1~H9)와 CO·KNOW·STORE·RESULT를 구현한다. PREP(I2, R02)와 인증·실행 facade(I3/I4, R05)는 주입받아 크몽·숨고 모의 등록이 원본 입력부터 결과 판정까지 일관되게 처리되게 한다.

| 포함 | 제외 |
|---|---|
| H1~H9 API, 오류 코드·status 통일, 소유권·revision 검사 | 브라우저 runtime·viewer (R05) |
| CO: 흐름 조정·업무 상태 전이 단독 소유 | PREP/AI 내부 (R02) |
| KNOW: I1 프로필 registry 직접 구현 | 플랫폼 adapter operation (R04 숨고, R05 크몽) |
| STORE: 영속 저장, 원자 accept/admit/observe/fence | UI (R04) |
| RESULT: I5 증거 기반 판정 직접 구현 | 공통 계약·stub·fixture·composition (R01) |

**관련 요구사항(TASK-050):** REQ-01·02·03·05·06·07·08·10
**mock-only:** 실제 플랫폼 접속·계정·자격증명 취급 금지

## 2. 지킬 규칙 (공통 계약에서)

1. 원본 사실은 불변이다. 변경되면 새 Source 버전, 플랫폼별 선택은 등록 요청에만 저장한다(CS-02).
2. 서버가 현재 질문 → field → answer_id를 확정해 PREP에 전달하고 다시 검사한다. 강사가 확인하지 않은 가격·조건은 생성하지 않는다.
3. 원본·준비·인증은 요청 안에서 끝내거나 명시적 오류/준비 이슈로 반환한다. H7만 durable accept 직후 202를 반환한다(CS-03).
4. 승인 스냅샷과 실제 operation이 일치해야 하고, runtime gateway에 등록된 operation만 admission한다(CS-05).
5. 같은 key는 기존 작업을 재조회하고, 다른 key로 같은 효과를 재발급하는 것은 차단한다. unknown은 자동 재제출하지 않는다.
6. 오류에만 `stopping → stopped`로 전이하고 이후 새 admission을 금지한다. 사용자 취소·재개·rollback은 없다.
7. 관측 근거가 없으면 성공 판정을 금지한다. 실행기 완료와 등록 성공은 다르다(CS-06).

## 3. 상세 설계 결정

### 3.1 모듈 구성

```
src/lesson_registration/app/
  api/          H1~H9 라우팅·입력 검증·오류 매핑·소유자 식별
  coordinator/  CO: 유스케이스(create_source, create_registration, edit, authenticate, start, get, list)
  knowledge/    KNOW: 버전 고정 profile registry, profile hash
  store/        STORE: 스키마·트랜잭션·원자 연산
  result/       RESULT: 판정 규칙
  ports.py      공통 contracts/interfaces.py 타입 재노출 + 앱 전용 Clock (Protocol 복제 없음)
```

| 결정 | 선택 | 대안 | 근거 |
|---|---|---|---|
| D1 계층 | HTTP 계층과 CO 유스케이스 분리. 테스트는 CO를 직접 호출 | API 핸들러에 로직 작성 | 프레임워크가 미정이어도 핵심 로직·시험 진행 가능. R04는 replay 서버로 선행 |
| D2 저장소 | 표준 라이브러리 `sqlite3`, `BEGIN IMMEDIATE` 트랜잭션, 파일은 테스트 임시 경로/`.local/` | 인메모리 dict, ORM | 신규 의존성 없이 원자성·영속성 시험 가능. 공통 DB가 바뀌면 store 모듈만 교체 |
| D3 원자 연산 | 각 연산을 단일 트랜잭션 + 조건부 UPDATE(기대 상태·revision 일치 시만)로 구현 | 앱 레벨 lock | 프로세스 재시작·다중 worker에서도 중복 방지 유지 |
| D4 멱등성 | `(owner, registration_id, request_key)` 유일 제약. 같은 key+같은 payload digest는 기존 작업 반환, 다른 payload는 409 | key만 비교 | DV-01 "same key/conflicting payload" 요구 |
| D5 효과 중복 차단 | CS-05 stable logical effect key `(environment, platform, external_account_ref, object_kind, slot_ref, logical_operation_id=step_id)`를 효과 유일성 기준으로 사용. 요청 멱등 key·승인 digest는 별도 가드(H7) | `(registration, operation, approval_digest)` (R01 검토: 새 등록·승인 변경 시 같은 외부 효과를 못 막음) | 새 등록·다른 key·revision/worker 변경·unknown 모두 같은 효과 재예약 차단 (test_s3 DUPLICATE_RISK, test_s4 DuplicateIntent·AdmissionGuards) |
| D6 포트 주입 | 공통 `contracts/interfaces.py`의 Providers/Protocol을 그대로 사용, `Coordinator(providers=...)` 명시 주입(IB-05) | 로컬 Protocol 정본 | R01 검토: 별도 Protocol 정본 복제 금지 |
| D7 HTTP 프레임워크 | FastAPI 0.128.2 (R01 채택·공통 `app` 그룹 반영 완료) | 표준 `http.server` | multipart·검증·OpenAPI 필요 |
| D8 검증·digest | 공통 `contracts.validation.SchemaCatalog`(jsonschema 4.25.1)와 `contracts/canonical.py` 사용. review digest = 내부 Scope digest, profile digest = 자기 digest 제외 Profile, payload = values, asset = 업로드 순서 목록 | 앱 내장 검사기·자체 digest | R01 권고: 검증 기준 이원화 방지, data-contract-v4 canonical 규칙 |

### 3.2 데이터

| 엔터티 | 주요 필드 | 규칙 |
|---|---|---|
| Source | id, owner, version, content, assets(바이트 hash·MIME·크기) | 불변, 수정 시 새 버전 |
| Profile | platform, version, profile_hash, 필드·절차·목표 정의 | 버전 고정 조회만 |
| Registration | id, owner, source_ref(버전 고정), profile_hash, preparation, answers, revision | 승인 전 H5로만 변경, revision 증가 |
| AuthGrant | registration, binding(내부), 공개 표시 정보 | binding은 응답에 노출하지 않음(CS-04) |
| Approval | registration, revision, snapshot_digest | H7 시점의 정확한 범위만 |
| Job | registration, request_key, payload_digest, state | `null → active → done` / `active → stopping → stopped` |
| Effect | job, operation, admission 시각, outcome(absent/confirmed/unknown) | unknown 보존 |
| Evidence | job, 관측값·readback·digest | EXEC가 기록, RESULT가 판정 |

### 3.3 STORE 원자 연산

| 연산 | 전제 조건(트랜잭션 안 검사) | 결과 |
|---|---|---|
| `accept` | 현재 revision·승인 digest 일치, 인증 grant 유효, 같은 등록에 활성 job 없음 | Job `active` 생성 또는 같은 key 기존 job 반환 |
| `admit` | Job `active`, operation이 승인 범위·등록 목록에 있음, 같은 효과 미예약, fence 없음 | Effect 예약 |
| `observe` | 예약된 Effect | 관측·증거 기록(`stopped` 이후도 근거 추가 가능, 상태 불변) |
| `fence` | Job `active` | `stopping`, 이후 admit 거부 |
| `finalize` | 진행 중 효과 정리 | `done` 또는 `stopped` 확정 |

R05 remote가 admission·fence를 호출하므로, 이 연산을 노출하는 인터페이스 형식은 R05·R01과 맞춘다(§7).

### 3.4 결과 판정(RESULT, I5)

- EvidenceRecord를 승인 스냅샷과 대조한다: profile goal·method·target·payload·asset digest
- 크몽·숨고 mock은 독립 readback(접수 ID·저장값 재조회)이 있어야 confirmed
- 판정: pinned GoalVerdict `confirmed / not_reached / unknown`. 확실한 미도달(대상·값·첨부 불일치)은 not_reached, 증거 부족·결과 미확인은 unknown이며 어느 쪽도 성공으로 표시하지 않는다.

## 4. 구현 순서

각 단계마다 시험을 먼저 쓰고 `dev.py test r03-app`로 확인한다.

| 단계 | 내용 | 완료 확인 |
|---|---|---|
| S0 | 계약 타입·replay 사례(I1, I2, I2-missing, I3, I4, I5) 정독, ports.py | replay 대체 구현으로 포트 호출 통과 |
| S1 | STORE 스키마, Source/Registration 저장, 소유권 | T5-11 일부 |
| S2 | KNOW(I1)·CO 준비 흐름(H1~H5), revision 검사 | H1~H5 정상·누락 |
| S3 | 인증(H6)·승인·accept(H7) | T5-01 |
| S4 | admit/observe/fence/finalize, 중복·경쟁·응답 유실 | T5-12, DV-01 |
| S5 | RESULT(I5), H8/H9 조회 | AC3, T5-05 |
| S6 | 첨부 검증(MIME·크기·hash·multipart) | T6-01 |
| S7 | 한 원본·두 플랫폼 독립성 | T5-06 |
| S8 | HTTP 계층 연결(프레임워크 결정 후), R04·R05·R02 통합 지원 | replay 대신 실제 API로 smoke |

## 5. 시험과 완료 조건

### 5.1 수용 조건

| ID | 기대 결과 | 확인 시험 |
|---|---|---|
| r03-app-AC1 | H1~H9, I1/I5 구현, I2/I3/I4 주입, 소유권·revision 검사 | T5-01, T5-05, T5-11 |
| r03-app-AC2 | 영속 저장 원자 accept/admit/fence, 중복·경쟁·응답 유실 | T5-12, DV-01 |
| r03-app-AC3 | 관측 근거 없으면 성공 금지, 오류 중단 및 조회 복구 | DV-01, T5-05 |

### 5.2 제품 시험(통합 수용 계약)

| 시험 | 시나리오 | 기대 결과 |
|---|---|---|
| T5-01 | 누락·오래된·위조 digest/profile | 현재 검토 범위만 1회 수락, 나머지 효과 0 |
| T5-05 | UI 재접속, 소유자/비소유자 조회, active/terminal | 작업 유지, 비소유자 404, GET 무변경 |
| T5-06 | 한 원본 → 두 플랫폼, 플랫폼별 수정·새 원본 버전 | 값·대상·승인·결과 독립, 과거 원본 불변 |
| T5-11 | 원본 생성/재사용, path/body 주입, 타 소유자 | 식별 보존, 서버 측 검토만, 무효·타인 거부 |
| T5-12 | 중복 operation, 잘못된 binding, 미등록 action, old lease, fence 경쟁 | 등록된 bound action만, 원자 admission, stale·postfence 거부, unknown 보존 |
| T6-01 | 이미지 권리·MIME/크기 불일치, 외부 참조, multipart 누락/추가 | 유효 첨부만 저장, hash 일치, 거부 시 효과 없음 |
| DV-01 | 첨부 실패, 효과 전후 응답 유실, worker crash, 같은 key/다른 payload/다른 key 같은 의도 | 오류에만 정지, 이후 효과 없음, absent/confirmed/unknown 구분 |

### 5.3 기록과 완료 판정

- 결과마다 명령·commit·입력·기대·관측·pass/fail/incomplete를 기록한다.
- bootstrap replay 통과는 제품 통과가 아니다. 미실행·실패·unknown은 완료가 아니다.
- 22개 제품 수용 시험은 R01이 같은 후보·계약·fixture·환경에서 판정한다.

## 6. 공수 추정과 일정 (검토용)

R03 작성자 추정이며, 가용시간 확인 후 R01과 확정한다.

| 항목 | 추정(인일) |
|---|---:|
| 설계 정독·PLAN·포트 정의 (S0) | 1 |
| STORE·원자 연산·멱등성 (S1, S4) | 2.5 |
| KNOW·CO·상태 전이 (S2, S3) | 1.5 |
| RESULT·조회 (S5) | 1 |
| H1~H9 HTTP·오류 매핑·첨부 검증 (S6, S8) | 2 |
| 제품 시험 작성(경쟁·응답 유실 포함) | 2 |
| 통합 연결 지원(R02·R04·R05) | 1 |
| **합계** | **약 11** |

- 목표: 12/8 mock MVP, 1/4 최종(일정은 미확정).
- 위험: 11/26~12/8은 9근무일이라 MVP 전 전체 완료가 빠듯하다. 12/8 전에는 크몽 정상 경로 + 원자 수락/중복 방지 + readback 판정(S0~S5, T5-01·T5-12·DV-01)을 우선하고, T5-06·T6-01 세부와 H2/H9 목록 기능은 MVP 이후로 미루는 순서를 제안한다.
- WBS V0.5 기준으로 이후 W10(URL registry)·W16(최종 결함 수정)과 R02 PREP 인계 후 유지보수가 추가될 수 있다. TASK-050 범위 밖이므로 별도 배정 시 다시 산정한다.
- R01 검토(11/25): 위 우선순위는 WBS 후보에 반영됐지만 H2/H9·T5-06·T6-01 등 필수 계약·시험의 연기를 승인한 것은 아니다. 22개 gate 미충족이면 MVP 미완료/부분 시연으로 보고한다. (H2/H9·T5-06·T6-01은 이미 구현·시험 완료)

### 6.1 진행 현황과 잔여 공수 (2026-11-25 갱신)

| 구분 | 상태 | 잔여 추정(인일) |
|---|---|---:|
| S0~S7 (STORE·KNOW·H1~H7 유스케이스·H8/H9·원자 연산·RESULT·첨부·두 플랫폼) | 완료, `dev.py test r03-app` 177 통과 | 0 |
| 공통 계약 정렬 (IB-01~05, 공통 validator·canonical digest) | 완료 | 0 |
| S8 FastAPI HTTP 계층 (multipart, 오류 매핑, worker·lifespan·recover) | 서버 구현·독립 HTTP 시험 14개 통과, 실제 UI 연결 미확인 | 0 |
| R05 STORE·lease·operation 연동 (R05 착수 후) | 임시안 구현, 협의 대기 | 1 |
| R04 API·viewer 연결 | 미착수 | 0.5 |
| R02 I2 실제 bridge·timeout | 미착수 | 0.5 |
| 22개 gate 대비 결함 수정·통합 지원 | — | 1 |
| **잔여 합계** | 통합에서 발견되는 결함에 따라 재산정 | **약 3** |

## 7. R01 결정 반영 (2026-11-25 회신)

| 항목 | R01 결정 | 반영 |
|---|---|---|
| HTTP 프레임워크 | FastAPI 채택, 공통 의존성(app 그룹) 반영 | S8 진행. 추가 의존성 필요 시 이 PLAN에 요구를 적고 R01이 lock 반영 |
| jsonschema | 제품 의존성 반영, 공통 표준 검증기 사용 권장 | 앱 내장 검사기 제거, `contracts.validation.SchemaCatalog` 사용 (D8) |
| REQ-08 | 최신 CS-05/06 적용. 중단 후 읽기 근거 추가만, 재개 없음 | 구현 그대로 (SPEC §10) |
| 종료 연산 | `finalize` | 그대로 |
| digest | 공통 `contracts/canonical.py`·`fixtures/shared/canonical-vectors.json` 반영. binding 대상·operation 규칙은 R05와 협의, 공통 replay 변경은 R01 | canonical 적용·golden vector 시험 추가 (D8). binding은 §7.1 |
| 범위 | TASK-050 집중. W10·W16·PREP 유지보수는 확정 배정 아님 | §6 잔여 공수에서 제외 |

### 7.1 공통 접점 협의 (INTERFACE-REVIEW 반환 형식)

2026-11-25 후속: main `094e4d2` / R03 `4a240ee` 위에서 구현한
[runtime 연결 결정 및 사용 예제](RUNTIME-INTEGRATION.md)를 적용한다.
Source 계보 slot, 승인 바이트 reader, 로컬 HTTP/WS 세션 조립, opt-in D01 binding.v1,
durable Permit consume을 추가했다. R05 context 전달/consume 호출 및 실제 dispatch-fence
직렬화 wrapper를 R03에서 구현했다. R05 실제 dispatch 연결과 R04 UI 조립은 후속이며
기존 3인일 추정은 공동 E2E 후 재산정한다. 앱 201개 전체 통과(75.271초), doctor,
check-changes(base 094e4d2), diff 검사 통과. 상세 근거: runtime-integration-evidence.json.

공통 기준 SHA: `c4742a1`. 아래 "임시안"은 r03 독립 구현이며 상대 담당과 합의 완료가 아니다.

| 접점 | 상대 | 유지/변경 서명·예제 | 이유 | 정상·실패·unknown 시험 | 남은 확인 |
|---|---|---|---|---|---|
| CoordinatorStore | (R03 내부) | `accept(owner, registration_id, start, scope) -> RegistrationView`, `fence(registration_id, error)`, `finalize(registration_id, result) -> "done"\|"stopped"` 유지. 내부적으로 `accept_with_status`로 202/200 구분 | 공통 Protocol 그대로 | test_s3 Start·StartRace, test_s4 | 없음 |
| GatewayStore | R05 | `admit(context, operation) -> Permit`, `record_observation(context, observation, evidence[]) -> Observation`, `fence(registration_id, error)` 유지. **추가 helper 제안**: `acquire_context(registration_id) -> WorkerContext{registration_id, lease}`(RT-01 안에서 호출해 lease를 STORE에 등록), `expected_operations(context) -> Operation[]` | STORE가 현재 worker를 알아야 admission에서 old lease를 거부할 수 있음 (CS-05). context/permit은 runtime이 불투명하게 보관 (IB-03) | 정상: test_s4 HappyPath. 실패: forged lease·미등록 step·binding 변조·효과 class 위조·중복 효과. unknown: 효과 후 응답 유실, worker crash→recover | R05: lease 등록 방식 수용 여부, helper 2개 유지 여부, timeout 수치 |
| Operation·binding digest | R05 | 임시안: `binding_digest = json_digest({step_id, bound: step.bindings의 승인 values, asset_digests(첨부 단계, 업로드 순서), target, profile_digest})`, logical_operation_id = step_id | 공통은 "exact immutable bound values"만 고정, 계산 대상은 R05와 협의 (R01 회신) | AdmissionGuards binding 변조 거부 | R05 manifest·slot 규칙과 대조 |
| goal readback 증거 | R05 | goal EvidenceRecord를 마지막 read 단계 observation과 함께 `record_observation`으로 기록, payload = `json_digest(scope.values)`, asset = 업로드 순서 목록 | GatewayStore에 별도 goal 메서드 없음, data-contract-v4 canonical | test_s5 EvaluateRules, test_s4 LostResponses | R05 normalize 매핑 |
| H1~H9 API | R04 | 공통 routes 9개 그대로, 오류 status는 http.status_codes, H6 open/finish/close/refresh 모두 revision +1, 시작 후 review 생략, H9 최신순 | 공통 계약·replay와 동일 | S8 실제 loopback HTTP 시험 14개 통과 | R04 UI 재조회·목록 순서 확인 |
| Viewer | R04·R05 | R03은 H6 응답에 AuthGrant(open/refresh)만 전달, grant는 저장하지 않음, finish 이후 human 입력 차단은 runtime 책임 | IB-04, CS-04 | test_s3 grant 비저장·세대 교체 | endpoint/message 타입은 R04·R05 결정 후 S8에 연결 |
| I2 | R02 | `PreparationPort.prepare` 동기 호출, PortFailure `MODEL_UNAVAILABLE`→저장되는 준비 이슈, 기타 허용 코드만 전달, ready=true면 profile value schema 통과 필수, 방금 수정한 field의 blocking conflict → FACT_CONFLICT | 계약 H4/H5, 단일 검증 기준 | test_s2, test_contract_alignment | R02 timeout·실제 모델 bridge, conflict 이슈 기준 |

## 8. 로컬 환경 확인

2026-11-25 실행 기록:

```sh
cd product/lesson-registration
uv sync --locked --python 3.12
uv run --locked --python 3.12 python dev.py doctor          # passed: source pins, ownership, synthetic image
uv run --locked --python 3.12 python dev.py test r03-app    # independent bootstrap replay passed
```

이 결과는 경로·fixture 연결만 확인한 것이며 기능 검증이 아니다. 변경 범위 검사: `python dev.py check-changes r03-app --base c4742a1` (공통 기준 갱신 시 이 SHA도 갱신)

### S8 독립 검증 (2026-11-25)

- 기준: `fa40128df3e652efc93948cc87a23d52b5662f2c` 위 미커밋 작업 트리. 공통 기준 `c4742a1`, 기존 공통 정렬 수정 보존.
- `uv run --locked --group app --group verification python dev.py test r03-app`: 191개 통과(기존 177 + HTTP 14), 49.350초. 실제 127.0.0.1 임시 포트·SQLite와 명시 주입한 SchemaPrep/GatewayRuntime 사용.
- `doctor`, common 5개, standard_schema 10개, integration 2개 통과. 제품 통합 성공을 의미하지 않는다.
- `check-changes --base c4742a1`는 기존 daily 두 파일 때문에 실패했다. TASK 결과/프로젝션은 별도 문서 갱신이며 패키지 소유 경로 검사 밖이다. 공유 lock·다른 담당 코드 수정 없음.
- [구조화 검증 정본](../../../../../docs/artifacts/runs/TASK-050-s8-http-20261125.json): 입력·기대/관측·명령·코드 SHA256·미확인 범위. [TASK 결과](../../../../../docs/artifacts/tasks/TASK-050.json)는 진행 중이며 완료로 표시하지 않는다.
- 진입점: `lesson_registration.app.http.create_app(coordinator, ...)`, `lesson_registration.app.service.serve(coordinator, ...)`. 세부 인증·multipart·수명/종료 제한은 SPEC S8 참조.
- [FastAPI lifespan 문서](https://fastapi.tiangolo.com/advanced/events/)의 시작/종료 수명 모델을 적용했다. UI/viewer·실제 provider·22개 gate는 후속 통합에서 확인한다.

### L1 레슨 초안 저장·조회 — 12/02 첫 구현 조각 (브랜치 `r03/lesson-draft-api`)

- 목적: R03 설계(12/02 계약서 5장)의 임시저장 규칙을 서비스/Store 계층에서 먼저 구현한다. 영수증 없이 초안 세대로 판정하고, 확정 저장·HTTP·요약 API는 다음 조각이다.
- 기준: `r03/product-app` `df007a9` 위 작업. H1~H9의 pinned 스키마(`schema.sql`)와 공통 `Error` 계약은 변경하지 않았다. 새 테이블 `lesson_drafts`는 `app/lessons.py`가 자체로 만든다. 새 테이블 구조는 R02 DB 확정 전 임시 SQLite 스키마다.
- 대안과 근거: HTTP까지 한 번에 하지 않은 이유는 닫힌 `Error` 계약에 `conflicts`·`has_open_draft`를 싣는 일이 공통 계약 변경이라 R01 영향 협의가 필요해서다. 서비스 계층은 `StaleDraft(AppError)`가 이 필드를 들고 있고, HTTP 매핑은 계약 협의 뒤에 붙인다.
- 구현: `LessonDrafts.save_draft/get_draft`. 같은 세대면 저장하고 세대+1, 세대+1이면서 정규화한 내용이 같으면 추가 쓰기 없이 현재 초안(응답 유실 재생), 그 밖은 `StaleDraft`(충돌 항목 `draft_generation`의 expected/current, `has_open_draft`). 다른 소유자와 없는 ID는 같은 `NOT_FOUND`.
- 시험: `tests/modules/app/test_l1_lesson_draft.py` 8건을 시험 먼저 작성해 실패를 확인한 뒤 구현했다(RED 확인: 모듈 없음, 행 갱신 없음, 22만 원 덮어쓰기, 존재 노출). 경합 시험(두 화면 동시 저장)과 재생 시험 중 일부는 기존 규칙으로 처음부터 통과했다. 경합 시험은 잠금을 약하게 바꾼 변이(`BEGIN DEFERRED`)에서 10회 중 3회 실패해 감지력을 확인했다.
- 결과: `uv run --locked --group app --group verification python dev.py test r03-app` 218건 통과(기존 210 + 신규 8), `check-changes r03-app --base df007a9` 통과. 합성 데이터와 임시 SQLite 기준이며 실제 제품 통합 성공이 아니다.
- 미구현·미확인: `base_revision` 충돌(확정 저장 조각 이후), `save_token` 영수증 구분 로직, HTTP 경로, 새 테이블의 R02 합의, 기존 `edit_id` 재생성 규칙.

### L2 레슨 확정 저장·명령 영수증 — 12/02 두 번째 구현 조각 (브랜치 `r03/lesson-draft-api`)

- 목적: R03 설계(계약서 1·4·5장)의 확정 저장을 서비스/Store 계층에서 구현한다. 레슨당 최신본 한 건 교체(ADR-004), 명령 영수증, 30일 만료, 원자 저장.
- 구현(`app/lessons.py`): `confirm`, `get_lesson`, `command_result`, `expire_receipts`. 새 테이블 `lesson_revisions`(레슨당 한 행), `commands`(`(owner, kind, request_key)` 유일, 상태·영수증·`expires_at` = 확정 시각 + 30일). `lesson_drafts.is_open`으로 확정 후 초안을 정리하되 생성한 세대는 재사용하지 않는다. 열린 초안이 없을 때 조회는 편집 기준(`edit_id`=null, 최신본 내용)을 돌려준다.
- 규칙: 같은 키·같은 요청은 기존 영수증, 같은 키 다른 요청은 `IDEMPOTENCY_CONFLICT`. 기준 버전·초안 세대가 어긋나면 어긋난 항목을 모두 담은 `StaleDraft`, 이때 쓰기 0회. 열린 초안 없음·최신본과 동일 내용은 `ConfirmRejected`(`VALIDATION_FAILED`, 후자는 `reason=no_change`). 만료 경계(30일 정각)부터 정리 전후 모두 `ReceiptExpired`(410, `lesson_id` 없음)이고 추가 쓰기 0회이며, 정리 뒤에도 사용한 키 행은 남는다.
- 시험: `tests/modules/app/test_l2_lesson_confirm.py` 12건을 시험 먼저 작성했다. 실제 결함 3건을 실패로 확인했다: 오래된 확정이 조용히 커밋됨, 닫힌 초안으로 확정이 한 번 더 통과해 버전 2 생성, 동일 내용 확정이 통과. 커밋 전 실패는 SQLite 트리거로 최신본 쓰기·초안 정리·영수증 쓰기 세 지점에서 각각 주입했고(코드에 시험용 훅 없음), 모두 롤백되고 같은 키 재시도가 성공한다. 이 원자성 시험은 트랜잭션을 제거한 변이에서 실패해 감지력을 확인했다. 원자성·동시 확정(같은 키 두 스레드) 시험은 기존 `BEGIN IMMEDIATE` 때문에 처음부터 통과했다.
- 결과: `dev.py test r03-app` 230건 통과(기존 210 + L1 8 + L2 12), `check-changes r03-app --base df007a9` 통과. 합성 데이터·임시 SQLite 기준이며 실제 제품 통합 성공이 아니다.
- 미구현·미확인: HTTP 경로와 `Error` 계약의 `conflicts` 전달, 영수증 만료 정리 작업의 주기, 새 테이블의 R02 합의. 아래 `202 reserved` 항을 참조.

#### L2-b `202 reserved` — 예약 선행 커밋과 임대 (12/02)

- `confirm`을 두 트랜잭션으로 나눴다. `reserve_confirm`이 명령 예약(상태 `reserved`, 임대 `lease_until` = 예약 시각 + 60초)을 먼저 커밋하고, `commit_confirm`이 예약·버전·초안 세대를 다시 검사한 뒤 최신본 교체·초안 정리·영수증 확정을 한 트랜잭션으로 커밋한다.
- **R03 임시 결정(설계에 없던 부분):** 같은 키가 임대 안에 다시 오면 `202 reserved`(진행 중), 임대가 끝나면 이어받아 확정한다. 늦게 커밋하는 이전 처리자는 이미 커밋된 영수증을 받고 두 번째 버전은 만들지 않는다. 임대 길이 60초는 임시값이며 R02·R05와 맞춘다.
- 확정 단계가 실패하면 자기 예약을 삭제하려 시도한다(결정적 거절·롤백 모두). 삭제까지 실패한 처리자는 예약이 남고 임대가 끝나면 같은 키가 이어받는다. 해결되지 않은 예약은 30일 영수증 만료와 정리 대상이 아니라 계속 보존하며 `410`을 주지 않는다.
- 시험(12건 추가·수정): 임대 중 `202`·쓰기 0회, 임대 후 이어받기, 늦은 처리자 같은 영수증, 예약된 키에 다른 요청은 `IDEMPOTENCY_CONFLICT`, 오래된 예약 보존, 예약 쓰기·영수증 쓰기 실패 주입, 예약 정리까지 실패. 임대를 0초로 바꾼 변이(2건 모두 실패)와 트랜잭션 제거 변이로 감지력을 확인했다. 5건은 `reserve_confirm`이 없어 실패하는 것을 먼저 확인했고, 나머지 두 건은 구현과 함께 통과했다.
- 결과: `dev.py test r03-app` 236건 통과(기존 210 + L1 8 + L2 18), `check-changes r03-app --base df007a9` 통과. 합성 데이터·임시 SQLite 기준이다.
- 미확인: 서로 다른 프로세스가 동시에 이어받는 경합 시험은 없다(같은 임대 갱신 UPDATE가 `BEGIN IMMEDIATE`로 직렬화되는 것에 의존). 실제 시계 차이와 임대 길이의 적정성은 미검증이다.

#### L1-b 회당 60분 보존 시험 (12/02, R02 #협의하자 요청 3번)

- `test_sixty_minutes_per_session_survives_save_reopen_and_confirm_unchanged`: 월 4회·회당 60분·총 20만 원 내용을 임시저장하고, 같은 파일을 새 서비스로 다시 열어 조회하고, 확정한 뒤 최신본 조회까지 60분이 그대로인지 확인한다. 처음부터 통과했다(저장 계층이 값을 바꾸지 않음). 저장 단계에서 60을 90으로 바꾸는 변이에서는 실패해 감지력을 확인했다.
- 범위 밖·미확인: 크몽 작성안 준비 단계에서 "회당 수업 시간"을 항목으로 짚어 알려주는 것은 R05 프로필·R02 준비 모듈 쪽이며 이 시험의 대상이 아니다. 현재 서버는 `/packages` 전체만 가리킨다.

### L3 반영본(applied copy) — 12/02 세 번째 구현 조각 (R02 #협의하자 안건 1 검증)

- 목적: 작성 중인 초안, 마지막 확정 최신본, 플랫폼에서 확인된 반영본이 서로 덮이지 않고 독립적으로 갱신되는지 검증한다(R02 안건 1: v0.11 채택 전 검증).
- 구현(`app/lessons.py`): `record_applied`, `get_applied`, 새 테이블 `lesson_applied`(레슨·플랫폼·대상 종류별 한 행). 확인된 필드만 병합하고(필드 단위), 기록하는 `lesson_revision`은 준비한 필드가 모두 확인된 경우(`complete=True`)에만 바뀐다. 부분 확인(예: 접수만 확인)이 이전의 미확인 값에 새 버전을 붙이지 않게 한 R03 결정이다.
- 시험 `tests/modules/app/test_l3_applied_copy.py` 4건: 확정 20만 원과 반영본 24만 원이 함께 보인다, 부분 확인은 확인된 필드만 바꾸고 반영 버전을 유지한다, 다른 소유자·없는 레슨은 같은 `NOT_FOUND`, 초안 저장 20회와 반영 갱신 20회를 동시에 돌려도 세 값이 각자 유지된다. 처음 두 시험은 기능이 없어 실패하는 것을 먼저 확인했다. 동시 갱신 시험은 저장 위치가 분리돼 있어 처음부터 통과했고, 반영 갱신이 초안을 덮는 변이와 확정이 반영본을 지우는 변이 두 가지에서 모두 실패해 감지력을 확인했다.
- 미구현·미확인: 반영본을 만드는 실제 관측·판정 연결(R05 증거, `EvidenceBinding` 검증)은 아직 없다. 지금은 확인된 값이 주어졌다고 가정하고 저장·병합만 한다. 중첩 필드는 최상위 키 단위로 교체한다. HTTP 경로, 삭제(`DELETING`) 게이트는 다음 조각이다.

### L4 레슨 HTTP 경로 — 12/02 네 번째 구현 조각 (옵션 B)

- 결정(R03): 새 레슨 API는 공통 `Error`(닫힌 계약)를 건드리지 않고 **별도 오류 모양 `Problem`**(`code`·`message`와 필요할 때만 `conflicts`·`has_open_draft`·`reason`·`kind`·`expires_at`)을 쓴다. H1~H9는 그대로 `Error`를 쓴다. 기존 210개 시험이 그대로 통과해야 이 약속이 지켜진 것이다.
- 구현: `app/http/lessons.py`, `create_app(..., lessons=None)`으로 선택 연결. 경로: `PUT·GET /v1/lessons/{id}/draft`, `GET /v1/lessons/{id}`, `POST /v1/lessons/{id}/revisions`(201 첫 성공·200 재전송·202 진행 중), `GET /v1/commands/lesson.commit/{key}`(200·202·410). 반영본 HTTP 경로와 삭제 경로는 없다.
- 명세 일치: 응답 본문을 R03 OpenAPI의 `Draft`·`Lesson`·`Receipt`·`Pending`·`Problem`·`ExpiredReceipt` 스키마로 판정하는 임시 점검(저장소 밖)에서 처음에 2곳이 어긋났다. `Receipt.confirmed_at`(재조회에도 최초 값)과 `ExpiredReceipt.kind`·`expires_at`이다. 구현을 명세에 맞췄고 12건이 모두 통과했다. 명령 종류는 `lesson.commit`으로 통일했다.
- 시험: `tests/modules/app/test_l4_lesson_http.py` 8건(실제 loopback HTTP). 확정 쪽 4건은 라우트가 없어 실패하는 것을 먼저 확인했고, 초안 쪽 4건은 한 번에 만든 구현이 이미 만족해 처음부터 통과했다. 감지력: 충돌 항목을 지우는 변이와 재전송을 201로 보고하는 변이가 모두 감지됐다.
- 미확인: 브라우저 화면, 실제 인증(`X-Mock-Owner`는 합성 개발용), 본문 크기·형식 오류의 세부 상태 코드, 반영본·삭제의 HTTP.
- 실행 기록(12/02): `dev.py test r03-app` 249건(기존 210 + L1 9 + L2 18 + L3 4 + L4 8) 연속 3회 통과, `check-changes r03-app --base df007a9` 통과. 이 구현 직후 첫 전체 실행은 한 번 실패했으나(실패한 시험 이름을 남기지 못함) 이후 3회 재실행에서 재현되지 않았다. 원인은 미확인이며, 같은 증상이 다시 나오면 실패 시험부터 기록한다.

### L5 삭제 요청과 `DELETING` 게이트 — 12/02 다섯 번째 구현 조각 (R02 안건 2 수용, 계약서 8장)

- 목적: 삭제 요청을 접수하면 새 작업은 즉시 막고, 이미 수락된 작업의 결과는 계속 확인·보완할 수 있게 하며, 30일 보존 뒤 정리한다.
- 구현(`app/lessons.py`): `deletion_impact`, `retire`, `close_retention_wait`, `purge_retired`. 새 테이블 `lesson_lifecycle`(없으면 ACTIVE, `DELETING`, `DELETED`). 영향 기준 `impact_ref`는 확정 버전·초안 세대·열린 초안·외부 게시 참조·진행 중 등록의 요약값이다.
- **R03 결정:** (1) 진행 중인 등록은 더 이상 삭제를 거절하는 사유(`blockers`)가 아니라 영향받는 대상(`affected_refs`)이다. 기존 OpenAPI `Impact` 설명("active_registration이 있으면 관리 종료 불가")은 이 결정과 충돌해 고친다. (2) 삭제를 접수하면 열린 초안은 닫히고 레슨 본문·초안 조회는 `NOT_FOUND`가 된다. 반영본·명령 조회·늦은 관측 기록은 계속 허용한다. (3) 새 저장·확정·예약된 확정의 커밋은 `INVALID_PHASE`로 막는다. 다른 소유자에게는 `INVALID_PHASE`가 아니라 항상 `NOT_FOUND`다(존재 비노출). (4) 30일은 `close_retention_wait`가 호출될 때부터 센다. 진행 중이거나 결과가 열려 있는 등록이 하나라도 있으면 시작하지 않는다. 정리(`purge_retired`)는 초안·최신본·반영본을 지우고 `DELETED`로 바꾸며, 사용한 키 기록은 남긴다.
- 시험 `tests/modules/app/test_l5_lesson_retire.py` 6건: 새 작업 차단과 결과 확인 유지, 재전송·충돌·30일 만료, 영향 변경·오래된 버전 거절, 예약된 확정의 커밋 차단, 다른 소유자, 보존 기간(1년 뒤에도 열린 결과가 있으면 유지, 30일 정각에 정리). 처음 시험에서 `retire`가 `base_revision`을 검사하지 않는 결함을 발견해 고쳤다. 변이 3가지(게이트 제거, 30일 무시, 영향 확인 생략)가 모두 감지됐다.
- 결과: `dev.py test r03-app` 255건 통과(기존 210 + L1 9 + L2 18 + L3 4 + L4 8 + L5 6), `check-changes r03-app --base df007a9` 통과. 합성 데이터·임시 SQLite 기준이다.
- 미구현·미확인: 레슨과 등록을 잇는 실제 연결이 제품에 없어 진행 중인 등록은 주입 가능한 훅(`active_registrations`)으로 받는다. 결과 미확인 업무가 "확인했거나 강사에게 직접 확인을 안내한 시점"을 훅이 어떻게 알려줄지는 통합 때 정한다. HTTP 경로(`GET deletion-impact`, `POST retirement`)와 정리 작업을 주기적으로 돌리는 스케줄러는 없다.

### L6 삭제 요청 HTTP 경로 — 12/02 여섯 번째 구현 조각
- 경로: `GET /v1/lessons/{id}/deletion-impact`(200), `POST /v1/lessons/{id}/retirement`(200, 재전송도 200, `approved`는 정확히 `true`), `GET /v1/commands/lesson.retire/{key}`. 오류는 L4와 같은 `Problem` 모양이다(409 `APPROVAL_INVALID`·`STALE_REVISION`·`INVALID_PHASE`, 410, 404). `blockers`는 항상 빈 배열이다.
- 시험 `tests/modules/app/test_l6_lesson_retire_http.py` 3건(실제 loopback HTTP): 진행 중 등록이 있어도 접수되고 새 저장이 막힘, 잘못된 본문 5종·영향 변경·오래된 버전 거절, 다른 소유자 404와 30일 뒤 `410`. 3건은 라우트가 없어 실패하는 것을 먼저 확인했다. 시험이 서비스의 `retire`에 만료 검사가 빠진 것을 드러내 고쳤다(만료 키가 영수증을 다시 돌려주던 결함). 이 검사를 빼는 변이에서 시험이 실패한다. 응답 본문은 R03 OpenAPI의 `Impact`·`Retired`·`Problem`·`ExpiredReceipt` 스키마로 판정해 모두 일치했다.
- 결과: `dev.py test r03-app` 258건 통과(기존 210 + L1 9 + L2 18 + L3 4 + L4 8 + L5 6 + L6 3), `check-changes r03-app --base df007a9` 통과.
- 미구현·미확인: 반영본 조회 HTTP, 정리 작업의 주기 실행, 레슨과 등록의 실제 연결, 브라우저·실제 인증.

### L7 R02 TASK-060 차이 3건 반영 — 12/02 (R02가 R03 임시 SQLite를 검증용으로 수용하며 통합 전에 맞출 것으로 기록한 항목)
- **저장 토큰:** 새로 저장할 때 `save_token`(1~64자)을 필수로 받는다(서비스 `INVALID_REQUEST`, HTTP `400`). 예전 초안(토큰 없음)은 그대로 읽히고 다음 저장이 성공할 때 채워진다.
- **닫힌 초안의 충돌 응답:** `has_open_draft`를 `true`로 고정해 둔 것은 결함이었다. 초안의 실제 열림 여부를 그대로 보낸다. 확정으로 닫힌 초안에 오래된 창이 저장하면 `has_open_draft=false`다.
- **같은 종류 상품이 둘:** 반영본을 `레슨·플랫폼·종류`가 아니라 정확한 상품(`target_id`)과 검증된 계정(`account_ref`)으로 구분한다. `target_id`·`account_ref`는 필수이고, 같은 상품이 다른 계정으로 오면 `ACCOUNT_MISMATCH`로 거절한다. 삭제 영향의 외부 게시 참조도 상품 단위(`플랫폼:종류:target_id`)가 됐다.
- 시험(6건 추가): 토큰 필수·경계(0, 65자, 숫자), 토큰 없는 예전 초안 조회와 다음 저장, 닫힌 초안의 충돌 응답(서비스·HTTP), 상품 둘의 값 분리, 다른 계정 거절·빈 상품/계정 거절. 시험을 먼저 고쳐 실패를 확인한 뒤 구현했다. 변이 3가지(`has_open_draft` 고정, 토큰 검사 제거, 상품 구분 제거)가 모두 감지됐다.
- 결과: `dev.py test r03-app` 264건 통과(기존 210 + 신규 54), `check-changes r03-app --base df007a9` 통과. 합성 데이터·임시 SQLite 기준이다.
- 미확인: 한 레슨에 연결된 상품 둘의 연결·해제(`targets` 경로) 자체는 아직 없고, 이 조각은 반영본 저장의 구분만 다룬다. R04 화면의 닫힌 초안 안내 표시는 R04 검증 대기다.

### L8 목표 묶음 요약 — 12/02 일곱 번째 구현 조각
- 구현: `LessonDrafts.registration_summary`와 `GET /v1/lessons/{id}/registration-summary`(`Problem` 오류 모양). 제품에는 레슨과 등록을 잇는 연결이 없어 목표 목록은 `registration_items` 훅(항목이 `LessonRegistrationItem` 모양)으로 주입받고, 요약 계산(수락·진행·종료·미수락 수, 판정 4종 집계, `all_accepted_terminal`)과 응답은 서비스가 맡는다. 어제 모형(`r03_goal_summary_probe.py`)의 규칙을 서비스로 옮겼다.
- 규칙: 수락된 목표가 하나도 없으면 종료로 보지 않는다. 종료된 수락 목표만 판정 수에 센다(`confirmed·unknown·not_reached·failed`). 미수락 목표는 진행·종료·판정 어디에도 넣지 않는다. 미수락 목표에 실행 상태·판정이 있거나, 종료됐는데 판정이 없거나, 수락됐는데 실행 상태가 없으면 잘못된 요약 대신 `RUNTIME_ERROR`(503)로 거절한다. 삭제 접수(`DELETING`) 뒤에도 결과 확인을 위해 요약이 보이고, 정리(`DELETED`) 뒤에는 `NOT_FOUND`다.
- 시험 9건: 서비스 6건(`test_l7_registration_summary.py`: 수락 0개, 일부 수락, 진행 중과 판정 4종, 불일치 5종 거절, 다른 소유자·없는 레슨, 삭제 접수와 정리 뒤) + HTTP 3건(`test_l8_summary_http.py`: 200·404·400·401, 서버 불일치 503). 시험을 먼저 쓰고 기능이 없어 실패하는 것을 확인했다(서비스 훅 없음, 라우트 없음). 서비스 6건 중 후반 3건은 같이 만든 구현이 이미 만족해 처음부터 통과했고, 변이 4가지(빈 묶음을 종료로 셈, `failed`를 `unknown`에 합침, 미수락을 수락에 셈, 판정 없는 종료 허용)가 모두 감지됐다. 응답 3종 시나리오(수락 0개, 일부 수락, 판정 4종)를 R03 OpenAPI의 `LessonRegistrationSummary` 스키마로 판정해 모두 일치했다.
- 결과: `dev.py test r03-app` 272건 통과(기존 210 + 신규 62), `check-changes r03-app --base df007a9` 통과.
- 미확인: 제품의 실제 등록 상태(`RegistrationView`)를 이 항목으로 옮기는 변환은 없다(연결이 생길 때 필요). 제품 `goal_verdict`는 `failed`가 없어 R01의 제품 계약 변경 승인 전에는 `failed` 목표가 제품에서 나올 수 없다. 페이지 나눔은 명세에 없다.

## 2026-12-02 신규 개발 로드맵 · 1단계 개발환경 준비

- 작업 목적: R01이 안내한 RB-20261202-03 및 DEV-BASELINE-20261202를 후속 기준으로 삼아, 실제 기능 수정 전에 R03 브랜치의 로컬 MOCK 개발환경과 기존 실행 가능 상태를 확인한다. CURRENT의 활성 Phase는 여전히 PHASE-20261126-01이고 새 구현 TASK는 이 checkout에 활성화되지 않았으므로 2단계 기능 코드는 시작하지 않는다.
- 브랜치: `r03/dev-baseline-20261202`를 `r03/lesson-draft-api`의 `1eaeba82`에서 생성. 공통 제품 기준 `61c99e845dde2aaa299dbdbe5577b478bc75c3e0`은 조상 커밋으로 포함. 기존 미추적 `R03-RB-20261202-03-validator.md`는 보존했다.
- 기준선 확인: RB-20261202-03의 설계 커밋 `d81081486b7f14b277c367d5b1fdac882022b247`과 191/191 PASS는 별도 검증 기록에 있다. 이번 1단계는 그 설계 검증을 재실행한 것이 아니다. DEV-BASELINE-20261202라는 이름의 별도 기준 파일은 현재 checkout에서 찾지 못했고, 제품 기준 SHA는 사용자 전달값으로 확인했다.
- 도구: Windows 11, Python 3.12.7, uv 0.13.1 확인. `uv sync --locked --python 3.12 --group app --group verification` 성공. 이 명령으로 현재 `.venv`에서 미선택 remote 그룹 의존성은 제거됐으므로 R05 remote 시험에는 해당 그룹을 다시 선택해야 한다.
- PostgreSQL: 로컬 `postgresql-x64-14` 서비스 실행, `psql 14.24`, `pg_isready -h localhost -p 5432`는 accepting connections. 인증 접속·전용 DB·스키마 9테이블/97컬럼 적용은 아직 수행하지 않았으며 2단계 검증 항목이다.
- 기존 실행: `dev.py doctor` 통과, `dev.py smoke`의 7개 bootstrap replay 통과, `dev.py test r03-app` 272건 통과. `dev.py serve api --port 8765` 기동 후 MOCK 헤더를 넣은 `GET /v1/sources`는 HTTP 200 및 합성 원본 1건을 반환했다. 서버는 확인 후 종료했다. 이는 제품 전체 수용 시험이나 외부 플랫폼 실험이 아니다.
- 다음 구현 순서(제안): 2단계에서 실제 PostgreSQL 접속/트랜잭션/공통 오류/영수증 기반을 먼저 만들고, 3단계에서 레슨 저장·조회·확정·폐기를 연결한다. 이후 R02 준비, 승인/수락, R05 MOCK 실행, 결과/복구, 관리 종료, R02·R04·R05 통합, R01 배포 인계 순서로 진행한다. 각 단계는 해당 활성 TASK와 담당 인터페이스를 확인하고 시작한다.
- 1단계 판정: 로컬 MOCK 개발환경 준비 및 기존 서버/시험 실행 확인 완료. PostgreSQL 제품 저장 기반과 신규 기능 구현은 미착수.

## 2026-12-02 · 2단계 PostgreSQL 저장 기반

사용자가 현재 지시로 R03 로컬 MOCK 구현 착수를 허용했다. 고정 설계는 RB-03 d81081486b7f14b277c367d5b1fdac882022b247이다.

- 구현 진입점은 app/store/postgres.py의 PostgresStore이다. 고정 DDL을 적용한 DB의 DSN을 전달한다. transaction()이 연결·commit/rollback·잠금 제한시간을 관리하고 DB 예외를 AppError로 변환한다.
- execute_command()는 신뢰된 인증 소유자·종류·원본 키·입력·대상 범위를 받는다. DB 전용 callback과 영수증을 같은 트랜잭션에 저장한다. 현재 권한 확인 후 과거 영수증을 먼저 찾고 새 명령에만 callback의 자원 상태 검사를 수행한다. callback의 commit과 외부 I/O는 금지한다.
- require_lesson()은 소유자 조건과 행 잠금을 적용한다. command_result()는 소유자별 영수증을 조회한다. 현재값은 별도 자원 조회로 받는다.
- psycopg[binary]==3.2.10을 R03 로컬 시험 의존성으로 선택하고 PostgreSQL 14.24에서 검증했다. 팀 공통 버전·driver 채택은 R02 협의 항목이다.
- 저장소 루트 재현 명령은 `uv run --no-project --python 3.12 --with 'psycopg[binary]==3.2.10' python product/lesson-registration/tests/modules/app/postgres/test_foundation.py -v`이다. PG_BIN으로 PostgreSQL bin 경로를 지정할 수 있다. 시험은 임시 DB와 임의 loopback 포트를 만들고 종료 시 정리한다.
- 실제 PostgreSQL 시험 9건 통과. 고정 DDL 9테이블/97컬럼, 데이터와 예약 rollback, 6개 동시 요청의 1회 반영, 과거 영수증/현재값 독립, 다른 입력 충돌, 소유권 격리, 원본 키 및 길이, 권한 철회, expired/reserved 재실행 차단을 확인했다.
- 3단계는 레슨 API에 PostgresStore를 연결하고 응답을 RB-03 exchange에 대조한다. 현재 반환값은 내부 저장 결과이며 HTTP 변환은 각 API에서 담당한다.

## 2026-12-02 · 3단계 레슨 관리 API (A07, A09~A13, A15)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 사용자 지시로 로컬 MOCK 구현을 이어 진행했다.

- 구현: `app/store/pg_lessons.py`(PgLessons: list_lessons, get_lesson, read_draft, save_draft, commit_latest, discard_draft, command_result), `app/http/lessons_v03.py`(7개 경로), `create_app(..., lessons_v03=PgLessons)`로만 연결한다. 기존 SQLite `lessons=` 경로와 함께 쓰면 오류다.
- `lessons.copies` 내부 형태는 R03 선택이다. DRAFT={edit_id, base_revision, content}, LATEST={content}이며 LATEST 번호는 `latest_change_no`다. DDL은 키 이름만 고정한다.
- `execute_command(stamp=True)`가 영수증에 command_id·kind·state·confirmed_at·evidence_id를 붙이고 expires_at(30일)을 설정한다. 거절은 전체 rollback이라 키를 소비하지 않는다.
- OG-D1: 재전송은 저장된 과거 영수증을 반환하고 현재 초안은 A10으로 따로 읽는다. 20만 원 저장 후 다른 창 22만 원 저장, 첫 요청 재전송 시 영수증(세대 1)과 현재 초안(22만 원)이 분리됨을 시험했다.
- OG-D2: 최신본 확정은 초안을 닫지 않고, 초안 폐기는 LATEST를 건드리지 않는다. 폐기 영수증 재전송은 새 편집을 지우지 않는다.
- 충돌은 DRAFT_BASIS_CONFLICT(has_open_draft·edit_id·draft_generation·current_latest_revision)로 반환한다. 기존 H1-H9 상태표(errors.STATUS)는 고정 시험 때문에 수정하지 않고 하위 클래스가 409를 가진다.
- 시험: PostgreSQL 14.24에서 서비스 11건, HTTP 3건 추가(스키마 `exchange-v03.json`의 DraftSaveResult·DraftRead·LatestCommitResult·DraftDiscardResult·CommandResult·LessonDetail·LessonListV10·DraftSaveError·Problem으로 응답 검증). 기존 `dev.py test r03-app` 272건 통과.
- 스키마 검증으로 목록 요약의 title 누락을 찾아 수정했다.
- 미완: LessonContent 카탈로그 의미 검증(필드별 자료 참조·소유 확인)은 서버에서 최상위 형태만 검사한다. A11 trigger(AUTO/EXPLICIT) 별도 효과 없음. 레슨 관리 종료(LESSON_RETIRE) 연동은 8단계. A15는 LATEST_COMMIT·DRAFT_SAVE·DRAFT_DISCARD만 지원한다. 실제 HTTP 프록시·브라우저 왕복과 R04 연동은 남아 있다.
- 재현: `uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python product/lesson-registration/tests/modules/app/postgres/test_http.py -v` 및 `test_lessons.py`(위와 같되 `--no-project`).

## 2026-12-02 · 4단계 업무 준비 (W01, W02, W05, W06)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 사용자 결정: 새 코드는 PostgreSQL만 사용하고, 기존 SQLite 코드는 삭제하지 않고 PostgreSQL 코드로 대체만 한다(타 담당자 시험 3건이 이 코드를 import한다).

- 구현: `app/store/pg_works.py`(PgWorks: create_work, edit_work, get_work, list_works), `http/lessons_v03.py`의 `register_work_routes`, `create_app(..., works_v03=PgWorks)`.
- R02 연결 지점은 주입 포트 두 개다. `registry.resolve(platform_id, goal_key, operation)`(I1, 미지원은 UNSUPPORTED_TARGET)와 `preparer.prepare({intent, rule, latest, answers, prep_token, alternative_ref})`(I2)이며 둘 다 외부 호출이 없다. 시험은 MOCK 구현을 쓴다. R02의 실제 모듈 연결은 R02와 포트 형태 합의가 필요하다.
- 준비 계산은 DB 잠금 밖에서 하고, 트랜잭션에서 LATEST 번호와 selection_change_no CAS를 다시 확인한다. 재전송은 준비를 다시 실행하지 않고 저장된 영수증을 반환한다.
- 원본 입력 보존: 사용자의 work-only 답변은 준비 결과와 따로 `works.selection`에 저장하고 후속 수정에서 병합한다. 명시한 inherit_fields만 제거한다(기존 코드에서 확인된 입력 제거 문제 대응).
- 정보가 필요한 목표에 LATEST가 없으면 요청 전체를 거절하지 않고 해당 목표에 LATEST_REQUIRED 차단 이슈를 둔다. 미지원 목표·없는 레슨·관리 종료 레슨은 아무것도 만들지 않는다.
- ENDED 목표는 재준비·수정할 수 없고 준비 토큰이 없다. 수락된 업무(accepted_at)는 이 단계에서 수정하지 않는다(5단계).
- 시험: PostgreSQL에서 서비스·HTTP 11건 추가, 응답은 WorkCommandView·WorkView·WorkPage·Problem 스키마로 검증. 기존 `dev.py test r03-app` 272건 중 1건(SQLite 동시 확정 시험)이 부하에서 한 번 실패했고 단독 3회 재실행은 통과했다. 이번 변경과 무관한 기존 코드의 타이밍 불안정으로 본다.
- 미완: ReviewView의 승인 기준(basis)·출처(provenance)는 R02 응답을 그대로 저장한다. 플랫폼·목표 목록 조회 전용 API는 계약의 40개 경로에 없어 만들지 않았다. 외부 계정·대상 소유권 검증은 존재·연결 상태·환경·플랫폼 일치만 확인하며 정확 대상(EXISTING target) 검증은 6단계(A19~A24)에서 한다.
- 재현: `uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema python product/lesson-registration/tests/modules/app/postgres/test_works.py -v`

## 2026-12-02 · 5단계 업무 승인 및 수락 (W04)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용한다.

- 구현: `PgWorks.accept_work`(`store/pg_works.py`), `POST /v1/works/{work_id}/acceptance`(200·202). 영수증 WORK_ACCEPT는 수락·미수락 목표와 사유를 정확히 나눠 저장한다(AcceptanceResult는 영수증 본문 그대로).
- 승인 기준(`review.basis`)은 서버가 계산한다. scope_digest는 업무·환경·목표·의도·규칙·효과·공유 영향·동의 요건의 정규 JSON sha256이고, 정보가 필요한 목표만 info_digest(최종 답변·계획 값·LATEST 번호)와 prep_token이 붙는다. R02가 반환한 review에 승인 기준을 덧붙이는 위치는 R03이다.
- 목표 단위 판정(사유 코드): GOAL_NOT_SELECTED, APPROVAL_KIND_MISMATCH, NOT_READY, NOT_ELIGIBLE, LATEST_CHANGED, ACCOUNT_UNAVAILABLE, NOT_APPROVABLE, REVIEW_CHANGED, CONSENT_MISMATCH. 한 목표의 사유가 다른 목표 수락을 막지 않는다. 0건 수락도 정상 커밋 영수증이며 accepted_at과 입력 고정은 일어나지 않고 업무는 계속 수정할 수 있다.
- 첫 수락이 있으면 accepted_at 설정, accepted_inputs(의도·규칙·답변·값·효과·동의·digest) 고정, current_state(효과 NOT_ATTEMPTED/UNDETERMINED 또는 READ NOT_ATTEMPTED/UNDETERMINED), 목표별 history ACCEPTANCE 기록, selection_change_no +1을 한 트랜잭션에서 한다. 수락된 업무는 확대·재수락·수정할 수 없고(INVALID_PHASE) 남은 목표는 NEW_WORK_REQUIRED이며 승인 기준과 prep_token이 없다.
- 잠금 순서(R02 IF 협의용): 계정 공유 잠금 → 명령 기록 행 → 외부 계정 공유 잠금 확인 → 레슨 행(FOR UPDATE) → 업무 행(FOR UPDATE). 4단계 W02도 같은 순서로 바꿨다(기존에는 업무 → 레슨). 관리 종료(8단계)도 레슨을 먼저 잠가야 한다.
- 시험(PostgreSQL 14.24): 전체·부분·0건 수락, 정보 목표의 info digest·LATEST 변경, READ_REQUEST와 종류 불일치, 요청 검증·소유자 격리·CAS, 같은 키 6개 동시 요청 1회 반영, 다른 키 4개 경합 시 1건만 수락, 레슨을 잠근 관리 종료가 커밋되기 전까지 수락이 대기하다 INVALID_PHASE로 거절됨, HTTP 왕복. 응답은 AcceptanceResult·WorkView·Problem 스키마로 검증. 기존 272건과 3단계·4단계 시험도 통과.
- 미완: 승인 후 실행 허가·인증 확인(권한, 접근 만료)은 6단계. A15가 WORK_ACCEPT를 조회하는 기능은 아직 없다(A15는 3단계 명령 3종만). 다음 단계에서 추가한다. 실제 승인 후 분리 승인 단계(H03)는 설계상 HOLD.

## 2026-12-02 · 6단계 업무 실행 및 인증 (W03, 실행기)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다. R05 실제 모듈은 아직 없어 MOCK 포트로 구현했다(`remote/README.md`: 구현 미배정).

- 인증: `store/pg_auth.py`(PgAuth), `POST /v1/access-contexts/authentication`(OPEN·FINISH·REFRESH·CLOSE·STATUS). `access_contexts`에 generation·phase(scope.auth_phase)·만료·차단·정리 상태를 저장한다. 세션 15분, 뷰어 grant 5분. grant는 OPEN·REFRESH 신규 성공에서만 한 번 반환하고 DB에는 SHA-256만 저장한다. 영수증·이력·재전송 응답에는 grant가 없다. STATUS는 저장값만 읽고 R05를 호출하지 않는다.
- R05 포트(I3, 주입): `runtime.open(request)`, `runtime.verify(request)`. 둘 다 DB 트랜잭션 밖에서 호출하고 트랜잭션에서는 정확한 access_id·generation에 결과만 기록한다. 인증 성공(VERIFIED)은 계정 일치와 권한을 따로 판정한다. 기대 계정이 다르면 BLOCKED(ACCOUNT_MISMATCH). 인증 전용(ACCOUNT_LINK) 접근은 항상 permission NOT_APPLICABLE이라 변경 실행 권한이 되지 않는다. READ 목표는 GRANTED 없이 NOT_APPLICABLE로 허용한다.
- 새 OPEN은 같은 컨텍스트의 이전 generation을 CLOSED로 차단하고 새 generation을 만든다. 차단·만료·닫힘 generation은 복구하지 않는다. 관리 종료(DELETING) 레슨은 새 OPEN·FINISH·REFRESH를 막고 CLOSE는 허용한다. 수락된 업무에는 WORK_GOAL 인증을 새로 열 수 없다.
- 접근 철회: `PgAuth.revoke(owner, access_id)` 즉시 BLOCKED. 대기 중인 다른 명령과 무관하다. 외부 철회 API(A31 등)는 8단계에서 연결한다.
- 실행: `store/pg_exec.py`(PgExecution.dispatch)는 내부 작업자 서비스이고 클라이언트 경로가 없다. 목표마다 (1) 별도 트랜잭션에서 접근·권한을 다시 확인하고 목표를 EXECUTING으로 선점(attempt UNKNOWN, claim_id)한 뒤 (2) 잠금 밖에서 실행기(I4, 주입 MOCK)를 호출하고 (3) 별도 트랜잭션에서 정확한 claim_id만 VERIFYING으로 기록한다. 선점은 목표당 한 번이라 동시 실행·재실행이 없다. 선점 뒤 실패나 예외는 attempt UNKNOWN으로 남고 다시 실행하지 않는다.
- 접근이 없거나 만료·철회됐거나 변경 권한이 DENIED면 목표를 소모하지 않고 ACCEPTED로 두며 held_reason(AUTH_REQUIRED, PERMISSION_DENIED)을 기록한다. 이후 새로 인증하면 같은 목표를 실행할 수 있다. 조회(READ)와 변경(EFFECT)은 요청 종류가 다르다.
- 잠금 순서는 5단계와 같다(계정 → 명령 → 레슨 → 업무 → 접근 행). 실행은 업무 행만 잠근다.
- 시험(PostgreSQL 14.24): 인증 7건, 실행 7건, HTTP 1건 추가(AuthResponse·WorkView·Problem 스키마 검증). 4개 동시 dispatch에서 실행기 호출 1회. 기존 272건과 앞 단계 시험 통과.
- 미완: 결과 판정(성공·실패·부분 효과·결과 불명), 오류 이력, 불명 상태 자동 재실행 차단 정책은 7단계. 선점 후 작업자 중단 시 EXECUTING 복구 정책(UNKNOWN 판정)은 7단계. 실행기 호출 직전 접근 재확인과 세션 만료 중간 처리는 R05 모듈 연결 때 정한다. A15의 AUTH_*·WORK_ACCEPT 조회는 아직 없다.

## 2026-12-02 · 7단계 결과 확인 및 복구 (A17, A18, A25, 판정)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다.

- 구현: `store/pg_result.py`(PgResult: judge, rejudge, recover_interrupted, work_summary, history, applied), `create_app(..., result_v03=PgResult)`의 `GET /v1/lessons/{id}/work-summary`(A17), `/applied`(A18), `GET /v1/works/{id}/history`(A25). 공용 이력 기록 함수 `write_history`(pg_works)로 5·6단계 기록도 A25 형태로 맞췄다(수락 이력에 source·acceptance_event 추가).
- 판정 포트(I5, 주입 MOCK): `evaluator.evaluate(...)`가 목표·효과별 판정과 반영값을 제안만 하고, R03이 효과별 판정에서 목표 결과를 다시 계산해 일치하지 않으면 거절한다(RUNTIME_ERROR, 아무것도 기록하지 않음). 규칙: 모든 효과를 정확히 한 번씩 다뤄야 한다. CONFIRMED·PROVEN_ABSENT·NOT_ATTEMPTED에는 근거(proof_refs)가 필요하다. UNKNOWN·DISPUTED에는 사유가 필요하다. NOT_REACHED는 실행기가 시도하지 않았다고 기록한 효과에만 허용한다(시도 불명이면 거절, 부재를 도달 불가로 추정하지 않는다). 시도하지 않은 효과를 실패로 판정할 수 없다.
- 결과 규칙: 효과가 하나라도 UNKNOWN이면 목표 UNKNOWN, 모두 CONFIRMED면 CONFIRMED, 모두 NOT_REACHED면 NOT_REACHED, 그 밖(일부만 이뤄진 부분 효과)은 FAILED이며 확정된 효과와 그 반영값은 유지한다. 부분 효과는 별도 목표로 세지 않는다.
- OG-D3 필드별 확인 근거: `lessons.copies.APPLIED.targets[target_id].facts[field_key]`에 값·anchor_ref·확인 시각·출처·업무·목표·레슨 번호를 필드마다 저장한다. 한 대상이나 한 필드의 확인은 다른 대상·필드를 덮지 않는다. CONFIRMED 효과의 값만 반영하고, 계정이 다른 대상·레슨에 연결되지 않은 대상(독점 또는 공유 링크)은 거절한다. 관리 종료(DELETING) 레슨에는 반영하지 않고(applied_skipped) 판정 기록은 남긴다. A18은 활성 레슨만 반환한다.
- 결과 불명: UNKNOWN으로 끝난 목표는 재실행되지 않는다(선점은 한 번). `rejudge`는 UNKNOWN 목표에만 허용되고 이전 판정은 이력에 남기며(prior_verdict) ended_at은 보존된다. 확정 결과는 다시 판정하지 않는다.
- 작업자 중단 복구: 선점 시각(claimed_at)이 기준 시간(기본 300초)보다 오래된 EXECUTING 목표를 `recover_interrupted`가 시도 불명(UNKNOWN) VERIFYING으로 바꾸고 ERROR 이력을 남긴다. 다시 실행하지 않는다.
- A17: 레슨·환경의 선언된 수락 목표 전체에서 running(수락·실행·검증 중)·terminal(확정·실패·불명·미도달)·not_accepted를 센다. accepted=terminal+running, all_accepted_terminal은 수락이 1건 이상이고 실행 중이 없을 때만 참이다. 미수락 목표는 결과가 아니다. 관리 종료·DELETING 레슨의 보존 결과도 읽을 수 있다. scope_ref는 전체 대상 목록의 해시이고 커서는 같은 범위에서만 유효하다.
- A25: 업무 범위의 저장된 이력만, `recorded_at DESC, record_id DESC` 정렬과 범위에 묶인 커서, coverage RETAINED_ONLY. 내부 선점 ID 등 내부 값은 노출하지 않는다.
- 시험(PostgreSQL 14.24): 신규 14건(확정·실패·미도달, 부분 효과, 모순 제안 5종 거절, 불명 재실행 차단과 UNKNOWN 전용 재판정, 중단 복구, 필드·대상별 반영 보존, 타 계정·미연결 대상 거절, 관리 종료 레슨, 집계·페이지·이력·소유자 격리, HTTP 3종). 응답은 WorkView·GoalSummary·AppliedProjectionV09·HistoryView 스키마로 검증했다. 기존 272건과 앞 단계 시험도 통과.
- 미완: A32(대상별 저장 관측 조회)와 A18의 locator·공유 주의사항 등 일부 선택 필드는 하지 않았다. A15의 AUTH_*·WORK_ACCEPT·WORK_* 영수증 조회도 아직 없다. 실제 R05·R02 판정 모듈 연결과 증거 자격(qualification) 검증 규칙은 합의가 필요하다. 같은 효과의 중복 요청 위험(DUPLICATE_RISK) 검사는 정확 대상 관리(A19~A24)와 함께 해야 한다.

## 2026-12-02 · 8단계 레슨 관리 종료 (A26, A27, A30)

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다.

- 구현: `store/pg_retire.py`(PgRetire: deletion_impact, retire, revoke, settle_lesson), `create_app(..., retire_v03=PgRetire)`의 `GET /v1/lessons/{id}/deletion-impact`(A26), `POST /v1/lessons/{id}/retirement`(A27), `POST /v1/access-contexts/{id}/revocations`(A30). A15는 WORK_CREATE·WORK_EDIT·WORK_ACCEPT·AUTH_*·LESSON_RETIRE·ACCESS_REVOKE 영수증도 조회한다(소유자+종류+원본 키).
- 논리 종료와 물리 파기 분리: 종료는 `lessons.lifecycle`만 바꾼다. 저장본·초안·반영값·연결 대상·수락 업무 증거·이력은 지우지 않고 외부 객체도 건드리지 않는다. 종료된 레슨은 일반 조회·저장·준비·수락·새 인증에서 막힌다. 물리 파기는 8단계 범위 밖이다.
- 상태 전이: 수락된 업무에 끝나지 않은 목표가 있으면 ACTIVE→DELETING, 없으면 바로 DELETED. DELETING은 마지막 수락 목표가 판정으로 끝나는 같은 트랜잭션에서 DELETED로 정리된다(`settle_lesson`, 판정 커밋에서 호출). 수락된 업무는 취소하지 않고 고정 범위와 현재 권한으로 계속 진행하며 결과·증거는 유지된다. 반영값은 비활성 레슨에 새로 쓰지 않는다.
- 미수락 준비는 종료 승인 시 끝난다: 준비 중 목표는 ENDED(PREPARATION_ENDED), 이 업무들의 미수락 인증은 차단(reason LESSON_RETIRED, 정리 PENDING).
- A26: ACTIVE 레슨은 impact_ref와 affected_refs(LATEST, DRAFT, APPLIED, WORK, GOAL, 미해결 EFFECT, 차단되지 않은 ACCESS, 독점 BINDING)를 반환하고 blockers는 비어 있다(수락 업무 자체는 blocker가 아니다). DELETING·DELETED 레슨은 최소 상태만 반환한다. 읽기 전용이며 예약·차단·외부 호출이 없다. impact_ref는 소유자·레슨·정확 참조 목록의 SHA-256으로, 승인 시 잠금 안에서 다시 계산해 다르면 APPROVAL_INVALID로 거절한다. 공유 대상(다른 레슨 연결)은 영향 목록에 들어가지 않고 다른 레슨은 그대로다.
- A27: 영수증 우선(같은 키 재전송은 원본 영수증), 다른 입력은 IDEMPOTENCY_CONFLICT. 레슨 행 FOR UPDATE에서 상태·base_revision·impact_ref를 검증한다. 수락(W04)과 같은 잠금(레슨 → 업무)을 쓰므로 동시에 오면 한쪽만 이긴다: 수락이 먼저면 종료는 APPROVAL_INVALID, 종료가 먼저면 수락은 INVALID_PHASE.
- A30: 안전 차단이라 레슨 잠금을 잡지 않는다. 접근 행만 잠가 즉시 BLOCKED, 세션 없음, 정리 PENDING. 영수증은 차단만 증명하고 정리·외부 로그아웃은 증명하지 않는다. 이후 실행은 AUTH_REQUIRED로 보류된다.
- 시험(PostgreSQL 14.24): 신규 11건(영향 목록, 즉시 종료·차단·영수증 재전송, 수락 업무 진행과 DELETING→DELETED 정리, DELETING 중 실행, 오래된 영향·잘못된 요청·소유자 격리, 공유·타 레슨 보호와 비삭제, 수락과 종료 경합, 레슨 잠금 중에도 완료되는 접근 차단, HTTP). 응답은 ImpactView·LessonDeletionView·LessonRetireResult·RevokeResult·CommandResult 스키마로 검증했다. 기존 272건과 앞 단계 시험도 통과.
- 미완: 계정 삭제(A28·A29), 대상 연결 해제(A31 영향·TARGET_UNLINK), 물리 파기, A32. 종료 시 자료 참조(MATERIAL) 정리는 자료(A14)가 아직 없어 하지 않았다. 일괄 30일 파기 정책 제거(OG-D4)는 새 PostgreSQL 경로에서 구조적으로 충족된다(만료 일정·일괄 삭제 없음). 기존 SQLite `lessons.py`의 30일 파기 코드는 유지한다.

## 2026-12-02 · 9단계 통합 시험

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다. 한 서버에 R03의 모든 PostgreSQL 경로(레슨 A07·A09~A13·A15, 업무 W01~W06, 인증 W03, 결과 A17·A18·A25, 종료 A26·A27·A30)를 묶고 실제 HTTP 요청으로 시험했다. 정보 준비(R02)·원격 실행·인증(R05)·결과 판정은 아직 MOCK 포트이고 R04 화면은 이 시험에 포함하지 않았다.

- 전체 사용자 흐름(HTTP): 레슨 초안 저장·재저장 → 최신본 확정 → 목록·상세 → 두 플랫폼 목표 업무 생성(정보 필요 목표는 필드 오류 이슈, 입력 보존) → 답변 수정 → 목표별 인증(OPEN·FINISH) → 승인·수락(정보 digest 포함) → 응답 유실 후 재요청(같은 영수증, 이중 수락 없음) → 실행(목표당 1회) → 한 건 확정·한 건 불명 판정과 집계·이력 → 불명 목표 재실행 차단과 UNKNOWN 전용 재판정 → 관리 종료(조회 가능·일반 사용 차단·삭제 없음) → 모든 명령 영수증 조회 → 다른 소유자 접근 404. 응답은 exchange-v03 스키마로 검증했다.
- A15 키: `..`, `.`, `a+b`, `100%`, 공백 포함·앞뒤 공백, 한글, `a/b`, `q?x=1&y=2`, `%2F`, 256자 키가 HTTP 쿼리로 정확히 왕복한다(자르기·정규화·대소문자 변환 없음, 근접 키는 별개). 반복·누락 파라미터는 400. 프록시를 거친 실제 왕복은 아직 검증하지 못했다(TestClient 기준).
- 동시성: 서로 다른 사용자 8명이 전체 흐름을 병렬 실행해 각자의 업무·집계만 보고 실행기 호출 8회·시도 ID 8개(교차 없음). 같은 레슨 초안에 8개 동시 저장 시 1건만 세대를 올리고 7건은 DRAFT_BASIS_CONFLICT.
- 장애: 작업 실패 시 데이터와 명령 예약이 함께 롤백되어 키가 다시 쓰인다. DB 접속 불가 시 API는 503 RUNTIME_ERROR(Problem)이며 접속 정보를 노출하지 않는다. 새 서버 인스턴스(재시작)가 같은 DB의 업무·영수증을 그대로 이어받는다.
- R05 IF-06 조건 중 지금 확인 가능한 것: 계정 일치+권한 미확인이면 접근이 사용 가능으로 표시되지 않고 실행기 호출 0건·목표 ACCEPTED 유지. 차단+정리 PENDING에서는 반복 dispatch도 접근을 복구하지 못하고 REFRESH도 거절. 실행 중(선점 뒤) 철회해도 시도는 UNKNOWN으로 남고 판정은 UNKNOWN이며, 시도가 시작된 효과를 NOT_ATTEMPTED(미도달)로 재판정할 수 없다.
- 회귀: PostgreSQL 시험 모듈 8개 전체와 기존 `dev.py test r03-app` 272건 통과. 기존 SQLite 동시 확정 시험(`test_l2_lesson_confirm`의 동시 확정)은 전체 실행 중 3회(4단계 1, 9단계 1 포함) 간헐 실패했고 단독 반복·전체 재실행에서는 통과한다. 이번 단계 코드가 SQLite 코드를 바꾸지 않았다.
- 미검증·남은 것: R02·R04·R05 실제 모듈 연동, 실제 프록시·브라우저 왕복, R05 정리 결과 기록(`DISPOSED`·cleanup_issue)과 전송 직전 접근 재확인 방식(R05와 합의), 선점 후 보류(직접 제출 안내)된 목표의 종료 경로, A28·A29·A31·A32·물리 파기.

## 2026-12-02 · R02 공동 검증 항목 대조(RB-03 이관 책임)

R02의 공동 검증 6개 항목 중 R03 PostgreSQL 시험으로 이미 확인된 것과 추가한 것: (1) 빈 DB 고정 DDL 적용(9테이블·97컬럼) 확인됨 — `test_foundation`. (2) 토큰 없는 기존 열린 초안 읽기와 다음 저장 — 추가(`test_lessons`): A10은 save_token=null과 실제 내용을 그대로 반환하고, 충돌·오래된 저장은 토큰을 만들지 않으며(DR-02), 첫 유효 저장은 내용이 같아도 changed=true·같은 edit_id·세대 +1로 실제 토큰을 만들고 이후 같은 저장은 no-change, 확정 저장은 열린 초안의 토큰을 만들거나 바꾸지 않는다. (3) 응답 유실 뒤 정확 키 재조회와 현재 초안 분리 — 확인됨(3단계, 9단계). (4) 두 세션 이상의 동시 변경에서 유실·중복 방지 — 확인됨(같은 키 6개, 다른 키 4개, 같은 초안 8개 동시 저장). (5) 다중 대상의 동일 잠금 순서 — 미확정: 현재 순서는 계정 → 명령 기록 → 외부 계정 → 레슨 → 업무이고 여러 대상을 한 번에 잠그는 경로(다중 레슨 수락 등)는 담당자 합의 전까지 만들지 않았다. (6) 관리 종료 후 보호 참조 유지 — 확인됨(8단계: 공유·타 레슨 대상, 연결 행, 저장본, 이력 유지).

## 2026-12-02 · R03 결정 사항(R05 IF-06, R02 IF-03/04/07 합의 항목)

합의가 필요하던 항목을 R03이 정하고 구현했다. 상대 담당자에게는 이 결정을 전달하며, 이견이 있을 때만 조정한다. 아래는 MOCK 포트 기준이고 R05·R02 실제 모듈 연동은 미검증이다.

1. 접근 정보는 네 축을 분리한다(새 상태를 만들지 않는다): 계정 확인(account_check), 작업 권한(permission), 접근 차단(access_block), 정리 상태(cleanup, cleanup_issue). 한 축의 값이 다른 축을 바꾸지 않는다.
2. 정리 결과 보고(R05→R03): `PgAuth.record_cleanup(owner, access_id, generation, outcome, evidence_id)`. outcome은 PENDING·FAILED·UNKNOWN·DISPOSED. DISPOSED는 근거 ID가 반드시 필요하고 최종이며(이후 변경 거절, 같은 근거의 재보고는 허용), 다른 결과에는 근거를 둘 수 없다. FAILED·UNKNOWN은 cleanup=PENDING과 cleanup_issue로 노출된다. 차단되지 않은 접근에는 기록할 수 없다. 정리 보고는 차단·만료를 풀지 못하며 새 인증(새 세대)만 접근을 다시 연다. R05 종료 응답은 {closed, cleanup: PENDING|DISPOSED|FAILED|UNKNOWN, evidence_id}를 담아야 한다.
3. 전송 직전 접근 확인: 실행기는 요청의 `permit_check()`를 실제 전송 직전에 호출한다. 통과하면 그 순간 접근이 사용 가능하고(변경은 권한 GRANTED 포함) 통과 뒤 철회는 전송 중 효과로 불명을 유지한다. 거절(AUTH_REQUIRED·PERMISSION_DENIED)되면 전송하지 않고 보고 {attempted:false, outcome:NOT_REACHED}를 반환해야 하며, 그러면 시도 기록은 NOT_ATTEMPTED가 되어 미도달 판정이 가능하다. 보고 없이 끝나거나 예외가 나면 시도 불명(UNKNOWN)이다. 직접 접근 점검용 `PgAuth.verify_permit(owner, access_id, generation, effect=)`도 있다.
4. 보류된 목표의 종료: 인증 없음·권한 거부로 보류(ACCEPTED)된 목표는 강사가 직접 제출을 택하거나 포기하면 `PgResult.end_held(owner, work_id, goal_id, reason)`(DIRECT_SUBMISSION_CHOSEN·USER_GAVE_UP)로 미도달(NOT_REACHED)로 끝낸다. 선점된 적이 없어야 하며 선택 기록(ACTION 이력)이 근거가 된다. 이미 실행이 시작됐거나 끝난 목표는 이렇게 끝낼 수 없다. 마지막 수락 목표를 이렇게 끝내면 DELETING 레슨이 DELETED로 정리된다. 직접 제출 안내 문구와 화면 단계(direct_step)는 R05·R04가 정하고 R03은 next_action(보류 사유 코드)만 노출한다. 클라이언트 경로는 계약에 없어 서비스 메서드로만 제공한다.
5. 잠금 순서(R02): 항상 계정(공유) → 명령 기록 → 외부 계정(id 오름차순) → 레슨(id 오름차순) → 업무(id 오름차순) → 접근 행(id 오름차순) → 외부 대상(id 오름차순). 같은 종류를 여러 개 잠그면 id 오름차순으로만 잠근다. 현재 다중 행 잠금 경로는 관리 종료의 미수락 업무 잠금(업무 id 순)뿐이다. 안전 차단(A30)은 접근 행만 잠가 레슨을 기다리지 않는다. 새 다중 대상 경로는 이 순서를 따라야 한다.
6. 마이그레이션: R02가 파일을 관리하고 R03은 고정 DDL을 수정 없이 Store에 적용한다. 파일 경로는 신규 TASK 배정 뒤 맞춘다. 공동 로컬 시험은 PostgreSQL 14.24·psycopg 3.2.10, 배포용 버전은 검증 뒤 R01과 확정한다.
- 시험: PostgreSQL 신규 10건(정리 보고 2, 전송 직전 확인 3, 보류 목표 종료 3, 중단 복구 이력 스키마, 반대 순서 동시 요청 교착 없음). 기존 272건과 앞 단계 시험 통과.
- 임시 값: 중단 복구 오류 이력의 policy_refs는 EP01로 두었다(R01의 오류 정책 매핑 확정 전).

## 2026-12-02 · R05 IF-06 추가 의견(화면 닫기와 접근 철회) 대응

R03 결정과 변경(MOCK 포트 기준, R05 실제 모듈 연동은 미검증):

- 화면 닫기와 접근 철회를 서버에서 분리한다. R03은 뷰어 연결 상태를 저장하지 않고 수락된 업무의 실행은 화면과 무관하게 서버가 진행한다. 화면이 닫혀도 진행 상태는 W05(phase·effects), A17(running), A25(이력)로 언제든 다시 볼 수 있다.
- 결함 수정: 인증 `CLOSE`가 수락된 목표의 접근에도 적용되어 접근을 차단하고 실행을 보류시킬 수 있었다(확인 시험으로 재현). 계약은 CLOSE를 시작 전 닫기로 한정하므로, 수락된 목표가 쓰는 접근에 대한 CLOSE는 INVALID_PHASE로 거절한다(접근 변화 없음). 수락 전 인증(준비 단계)의 CLOSE는 그대로 허용한다. 화면 닫기·뷰어 분리·grant 만료는 CLOSE로 연결하지 않는다. 중단하려면 A30 접근 철회만 쓴다.
- 접근 철회 시점: 철회가 커밋되는 즉시(레슨 잠금을 기다리지 않음) 이후 선점과 전송 직전 확인(`permit_check`)이 모두 거절된다. 같은 접근을 쓰는 다른 목표는 소모되지 않고 보류(AUTH_REQUIRED)되며, 다른 접근을 쓰는 목표는 계속 진행한다.
- 이미 전송된 외부 요청: 취소·롤백하지 않는다. 시도(attempt)와 결과는 R05 보고와 판정 증거로만 정해지며, 철회가 결과를 확정하거나 미도달로 바꾸지 않는다. 전송 직전에 거절돼 보내지 않은 경우만 미도달(시도 안 함 기록)이다.
- 세션 정리는 별도 상태(cleanup, cleanup_issue)로 보고·조회한다.
- 시험(PostgreSQL) 신규 3건: 수락된 목표의 CLOSE 거절·접근 유지·실행 중 진행 상태 조회, 수락 전 CLOSE 허용, 철회 뒤 다른 목표 보류와 이미 전송된 목표의 시도 유지. 기존 272건과 앞 단계 시험 통과.

## 2026-12-02 · 10단계 배포 인계

고정 설계 RB-03 d81081486b7f14b277c367d5b1fdac882022b247. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다. 실행·설정·R01 연결 점검표는 `DEPLOY-PG.md`에 있다.

- 실행 진입점: `app/pg_serve.py`(`python -m lesson_registration.app.pg_serve`). 환경 변수로만 설정하고 mock 환경·loopback 바인딩만 허용하며 연결 문자열을 출력하지 않는다. `/healthz`. 기존 H1-H9 경로는 404(SQLite 코드를 쓰지 않음).
- 작업자: `store/pg_worker.py`. 지금까지 시험에서만 호출하던 중단 복구·실행(dispatch)·판정(judge)을 서버가 주기적으로 자동 호출한다. 같은 선점·claim_id 규칙이라 여러 번·여러 서버가 호출해도 이중 실행이 없다. 한 업무의 실패가 다른 업무를 막지 않는다. 보류 사유는 바뀔 때만 기록해 반복 쓰기를 없앴다.
- MOCK 포트: `app/mock_ports.py`(정보 준비·인증·실행·판정의 결정적 MOCK). 실제 모듈은 `build_services(...)` 인자로 주입한다. 인증 확인 요청에 기대 계정 ID(expected_account_id)를 추가했다.
- 관리 도구: `app/pg_admin.py`(`check`, `apply-ddl`). 빈 DB에만 적용하고 기존 테이블이 있으면 아무것도 바꾸지 않는다. 9테이블·97컬럼을 확인한다. 마이그레이션 파일은 R02가 관리하고 R03이 적용한다.
- 시험: `postgres/test_deploy.py` 7건(실제 서버 프로세스·실제 소켓: 레슨 입력→업무→인증→수락→작업자 자동 실행·판정→집계·이력→재시작 뒤 상태 유지와 이중 실행 없음→관리 종료, 관리 도구 적용·거절, 안전하지 않은 설정 5종 거절과 비밀 비노출, 기존 경로 404, 작업자 반복 실행), `postgres/run_all.py`(11개 모듈 일괄). 11개 모듈 전체와 기존 272건 통과.
- 인증 한계: 운영용 인증이 없다(합성 헤더, loopback 전용). 다른 호스트·외부 공개는 소유자 확인 방식과 TLS 결정 뒤에 가능하다.
- 검증하지 못한 것: Docker 이미지·Compose(이 PC에 Docker 없음), SSH VM·AWS, 프록시를 거친 왕복, R04 화면, R02·R05 실제 모듈. 공유 `pyproject.toml`·`uv.lock`에는 psycopg를 넣지 않았다(R01·R02와 공통 채택 후 갱신).

## 2026-12-02 · R05 IF-06 통합 시험 조건(R05 모듈 연결 시)

R05가 R03 결정에 동의했다(R05 보고). R05는 `permit_check()` 거절 시 `attempted:false, outcome:NOT_REACHED` 보고, 정리 결과와 근거 ID의 별도 전달, 화면 닫기와 A30 철회 분리를 반영하기로 했다. 아래는 R05 모듈을 연결할 때 같은 기대 결과로 확인할 조건이다. "R03 MOCK" 열은 이미 통과한 `postgres/test_agreements.py`·`test_integration.py`의 시험이다.

| # | 조건 | R05 모듈 연결 시 기대 결과 | R03 MOCK 시험 |
|---|---|---|---|
| 1 | 화면 닫기·뷰어 분리(수락 후) | 수락된 작업이 계속 진행. 인증 CLOSE를 보내지 않으며 보내면 INVALID_PHASE로 거절되고 접근은 유지. 닫힌 동안에도 업무 상세에서 진행 단계·시도 상태를 읽을 수 있음 | `test_closing_the_screen_does_not_stop_accepted_work_but_revoking_does` |
| 2 | 시작 전 종료(수락 전 인증) | CLOSE가 접근을 닫고 정리 대기. 새 인증은 새 세대로만 열림 | `test_unaccepted_authentication_can_still_be_closed`, `test_close_then_new_generation_blocks_the_old_one` |
| 3 | 전송 전 철회 | 선점 뒤 철회되면 `permit_check()` 거절, R05는 전송 없이 `attempted:false, outcome:NOT_REACHED` 보고, 시도 기록 NOT_ATTEMPTED, 미도달 판정 가능 | `test_access_revoked_after_the_claim_but_before_sending_is_not_reached` |
| 4 | 전송 후 철회 | 이미 보낸 요청은 취소·롤백하지 않음. 시도 불명(UNKNOWN), 결과 미확정(UNDETERMINED), 근거가 있을 때만 확정. 시작된 효과를 미도달로 바꿀 수 없음 | `test_revocation_during_an_in_flight_effect_leaves_the_attempt_unknown`, `test_revocation_stops_further_goals_but_not_the_one_already_sent` |
| 5 | 철회 범위 | 철회한 접근을 쓰는 다른 목표는 소모되지 않고 보류(AUTH_REQUIRED), 다른 접근의 목표는 계속 진행 | `test_revocation_stops_further_goals_but_not_the_one_already_sent` |
| 6 | 계정 일치 + 권한 미확인 | account_check=MATCHED, permission=UNVERIFIED로 따로 표시, 실행기 호출 0건, 목표 ACCEPTED 보류 | `test_account_matched_but_permission_unverified_holds_without_calling_the_executor` |
| 7 | 보류된 목표의 직접 제출 | 직접 제출·포기를 택하면 선택 기록(ACTION)을 근거로 NOT_REACHED. 이미 선점된 목표는 INVALID_PHASE | `test_held_goal_ends_as_not_reached_when_the_instructor_submits_directly`, `test_a_claimed_goal_can_never_be_ended_as_not_reached` |
| 8 | 정리 결과 보고 | 대기·실패·불명·완료를 보고. 완료는 근거 ID 필수·최종. 어떤 정리 결과도 차단을 풀지 못함 | `test_cleanup_report_never_reopens_a_blocked_access`, `test_cleanup_report_validation_and_scope` |
| 9 | 전송 직전 확인 누락 | `permit_check()`를 호출하지 않거나 예외가 나면 시도 불명, 절대 미도달이 아님 | `test_executor_failure_leaves_unknown_and_is_never_retried`(test_exec) |

요청할 입력: 실행 보고 `{attempted, outcome: RETURNED|NOT_REACHED|ERROR|UNKNOWN, evidence_ref}`, 종료 응답 `{closed, cleanup: 대기|완료|실패|불명, evidence_id}`. R03에서 읽을 값: 업무 상세의 시도 상태·결과, 이력의 시도 기록, 접근 상태 네 축과 정리 이슈. 실제 모듈로 새로 확인할 것: MOCK의 `permit_check()`는 R03 함수를 직접 호출하므로, 실제 R05의 호출 주체·시점이 같은지 확인한다. 프록시를 거친 HTTP 왕복·실제 브라우저 세션 정리·R04 화면 표시는 R03 단독으로 시험할 수 없다.

## 2026-12-03 · 크몽 최초 등록 통합(R01 HRESP-20261203-03)에서 R03이 한 독립 작업

기준 커밋 `9df0bf03658281855d5cad093c50887fa4ad8c6f`. 새 코드는 PostgreSQL만 사용하고 기존 SQLite 코드는 건드리지 않는다. 모든 결과는 L1(MOCK 포트, 화면 없음)이며 직접 ACK된 연결(L2)과 통합 완료(L3)는 아직 없다. 상세 증거는 `KM-T-EVIDENCE.md`, R04 연결 방법은 `API-MAP-R04.md`(실제 실행으로 생성), 실행은 `DEPLOY-PG.md`.

- R02 어댑터 후보 `app/r02_adapter.py`: R02 `PreparationProvider`를 정보 준비 포트(I2) 뒤에 연결. R03→R02는 레슨 최신본을 줄 단위 텍스트(`source.raw_text`, 값을 만들지 않음)와 사용자 답변(`platform.<키>`→`/<키>`)으로 넘기고, R02→R03은 이슈의 `field`를 `field_path`로 그대로 전달한다. R02 값은 `prepared_values`로 목표에 보관해 승인 정보 digest에 묶고 수락 때 동결해 실행기 요청에 싣는다. 준비 요청에는 레슨 ID와 준비 세대(`prep_generation`)를 추가했고 `latest_basis`를 R03이 만든다. 이슈 형태에는 문구(message)가 없다(스키마가 닫혀 있음): 화면이 `(code, field_path)`로 문구를 정한다. 항목 키는 `/packages`만 매핑했고 나머지는 R02 대응표가 필요하다. R02 ACK 전.
- R02 PR #79(회당 시간 필드 경로) 제공자로 수동 확인: `field_path=/packages/0/minutes_per_session`, 입력값 60 보존, 준비 불가. 병합 전이라 시험 모음에는 넣지 않았다.
- 허용 출처: `LR_ALLOWED_ORIGINS`(정확한 출처, `*`·경로 포함·비 loopback http 거절). 허용 출처만 응답 헤더를 받고 다른 출처와 사전 요청은 403, 헤더 없는 요청은 그대로 동작한다.
- 시험: `postgres/test_r02_adapter.py` 신규, `test_deploy.py` 허용 출처 시험 추가. PostgreSQL 12개 모듈과 기존 272건 통과.
- 기존 SQLite 동시 확정 시험의 간헐 실패 원인은 시험 가정 오류(두 번째 동시 호출자가 예약 중 202를 받는 것은 정상)이며 약 1.2% 재현, 데이터는 항상 정합. 새 경로는 해당 없음. 상세는 `KM-T-EVIDENCE.md`.
- 미해결/대기: R02 IF-03 ACK와 항목 키 대응표, R04 IF-01 ACK와 화면 출처, R05 코드 위치와 IF-05/06/08 ACK(`observe` 형태), R01의 공통 PostgreSQL 버전·소유자 확인 방식.

### 12/3 R02 ACK 반영(IF-03 요금제 오류 전달 범위, 커밋 `46c731a7`)

R02가 IF-03의 요금제 오류 전달 범위를 ACK했다(R02 보고): `field_key=platform.packages`, `field_path`는 준비 모듈이 반환한 `/packages` 또는 `/packages/{번호}/minutes_per_session` 그대로, 60분 오류는 `blocking=true`·`gate=INFORMATION`, 강사 입력 유지. R02는 이 대응표를 HTTP로 먼저 검증하고, 원본·구조화 답변 변환 전체는 같은 합성 요청·결과로 대조한 뒤 합의하자고 제안했다.

- HTTP 검증: R02의 `46c731a7` 파일(`provider.py`, `test_provider.py`)을 R03 트리에 얹어 `test_r02_adapter.test_acked_pricing_error_scope_reaches_the_http_response`가 PASS(실제 HTTP, 응답 스키마 검증, 입력 60 보존). R02 자체 시험 40건 PASS. PR #79가 병합되기 전 트리에서는 이 시험이 건너뛰기로 표시되고 병합 뒤 자동으로 실행된다. 이 확인은 R02–R03 구간에 한정한 L2이고 R04 표시는 포함하지 않는다.
- 전체 변환 대조 자료: `postgres/make_if03_compare.py`가 같은 합성 입력(정상, 회당 60분, 요금제·지역 누락)에 대해 R03이 R02에 보내는 요청(`source.raw_text`, `answers`), R02의 원 결과(문구 포함), R03이 매핑한 출력을 `IF-03-COMPARE.json`에 생성한다. R02가 이 파일을 자기 기대와 대조하고 답하면 변환 전체를 합의한다. 지금 `region`처럼 `field_key`가 없는 항목은 R02 대응표를 기다린다.

### 12/3 크몽 회당 시간 실제 기준과 모의 프로필 불일치(제안 전달)

R03 사용자가 실제 크몽 화면에서 확인한 내용(사용자 직접 확인, R03 미검증, 확인 시각·캡처 미기록): "1회당 레슨시간"은 30분부터 540분까지 15분 간격의 드롭다운(35개 값)이며 요금제 등급과 무관하게 같다. 모의 프로필 `kmong.service_listing.mock.v2`의 허용 목록은 `[90, 180, 270]`(11/24 합성 값)이라 실제와 다르다. 따라서 어제부터 "60분 오류"로 시험하던 입력은 실제 기준으로는 정상 값이다. 지금까지의 60분 시험(R02 PR #79, T02, `IF-03-COMPARE.json`)은 **현재 모의 프로필 기준의 동작 검증**이고 실제 크몽 규칙의 검증이 아니다.

- 제안(R02·R05에 전달, 답변 대기): 허용 목록을 `30, 45, …, 540`으로 변경(데이터만 변경, R02 모듈 코드는 그대로), T02 오류 시험은 목록에 없는 값(20·50·555분 등)으로 재정의, 프로필 갱신은 채택 기준선이라 R01 승인 필요, 단일/다중 모드별 차이는 R05가 확인.
- R03 영향: 코드 변경 없음. 프로필이 바뀌면 증거표 T02와 `IF-03-COMPARE.json`을 다시 생성한다. 실제 등록 승인이 아니다.

## 2026-12-03 · R03 독립 보완(A16, 영수증 만료, 악성 입력)

- **정정:** 위 4단계 기록의 "플랫폼·목표 목록 조회 전용 API는 계약의 40개 경로에 없어 만들지 않았다"는 틀렸다. `A16 GET /v1/platforms`는 계약에 있다(`CapabilityList`). 구현된 경로는 계약 40개 중 19개였고 이번에 A16을 더해 20개다. 미구현: A01~A06(자체 계정·세션, 인증 제공자 정책 HOLD), A14, A19~A24, A28·A29, A31~A35.
- **A16** `app/catalog.py`, `GET /v1/platforms[?platform_id=]`: 레지스트리 포트의 `list_goals()`로 목표 목록을 만든다. 이 MOCK 환경에서는 모든 목표가 지원(SUPPORTED)이지만 허용(allowance)·권한(permission)은 HOLD, 기능 근거는 UNVERIFIED(reason `ACTUAL_EXECUTION_HOLD`)이며 확인되지 않은 안내는 싣지 않는다. 모의 레지스트리는 이제 플랫폼·작업 종류까지 확인한다(예: 크몽 목표를 PL02로 요청하면 UNSUPPORTED_TARGET).
- **영수증 만료:** 지금까지는 만료 시각을 저장만 하고 조회 때 비교하지 않아 30일이 지나도 영수증을 그대로 돌려줬다(계약 불일치, 발견 후 수정). 이제 만료는 정리 작업과 무관하게 시각으로 판정한다. A15는 만료 뒤 410 `{state: EXPIRED, code: COMMAND_RECEIPT_EXPIRED}`, 같은 키로 쓰기 요청을 다시 보내면 내용과 무관하게 410(`COMMAND_RECEIPT_EXPIRED`, 자원 id 없음)이고 아무것도 쓰지 않으며 새 예약도 만들지 않는다. 작업자가 매 주기 `expire_receipts()`로 만료된 영수증을 사용된 키만 남기는 최소 기록으로 줄인다(영수증·digest·대상 범위 삭제). 기존 foundation 시험 한 건은 만료 키 재실행이 410 예외가 되도록 기대를 고쳤다.
- **악성 입력 시험(`test_fuzz`):** 모든 경로에 깨진·거대·잘못된 입력(깊은 중첩 JSON, NUL·짝 없는 서로게이트, 잘못된 형식, 큰 본문, 중복 키, 잘못된 경로·질의·헤더)을 보내 5xx 없음, 항상 JSON, 내부 정보(스택·경로·연결 정보·SQL) 비노출, 거절된 요청이 DB에 아무것도 남기지 않음을 확인했다. **실제 오류 1건 발견·수정:** `POST /v1/lessons/{id}/latest`에서 `mode`가 목록·객체이면 500이었다(`dict.get`에 해시 불가 값). 이제 400 `INVALID_REQUEST`다. 17MB 본문은 400으로 즉시 거절한다.
- 시험: `test_catalog`, `test_expiry`, `test_fuzz` 신규(일괄 실행기에 추가). PostgreSQL 15개 모듈 전체와 기존 272건 통과.

### 12/3 결과 판정기와 새 상품 대상 등록(R03 몫)

R01 지시상 "결과 판정"은 R03의 책임인데 지금까지 판정기는 시험용 MOCK뿐이었고, 접수가 확정돼도 반영값을 붙일 대상(`external_targets`)을 만드는 경로가 없어 시험에서만 대상을 직접 넣었다. 이번에 둘 다 R03 코드로 구현했다. L1(관측은 가짜), R05의 관측 형태 ACK 전.

- **`app/rule_evaluator.py`(RuleEvaluator, I5):** 실행기의 보고는 증거가 아니다. 크몽 접수는 **독립 관측이 정확한 상품을 가리키고 `obs.submission=SUBMITTED` 사실이 근거와 함께 있을 때만** 확정(CONFIRMED)한다. 접수는 승인·심사·공개와 다르다(`obs.review` 등은 별개 사실). 관측이 없거나(예외·BLOCKED·ERROR) 근거 ID·사실 anchor가 없거나(`EVIDENCE_INSUFFICIENT`) 상품을 지목할 수 없거나(`TARGET_NOT_IDENTIFIED`) 접수 사실이 없으면 **불명**이다. 한 번의 조회에 접수가 안 보이는 것(`NOT_SUBMITTED`·누락)은 지연된 효과가 있을 수 있어 실패의 증거가 아니므로 불명(`NOT_OBSERVED`)으로 두고 자동 재제출하지 않는다. 승인한 제목과 관측 제목이 다르거나 상태가 철회 등이면 `DISPUTED`다. 실행기가 보내지 않았다고 기록한 목표는 관측하지 않고 실행기 자신의 시도 기록(ATTEMPT 이력 id)을 근거로 미도달(NOT_ATTEMPTED)이다. 조회(READ) 목표는 실행기의 조회 기록으로 판정한다. 효과가 여러 개면 관측 하나로 판정하지 않고 불명이다. 제안만 하며 목표 판정은 `PgResult`가 다시 계산한다. 불명은 새 독립 관측으로 UNKNOWN 전용 재판정만 가능하다.
- **관측 포트(R05가 제공, 읽기 전용, 제안):** `observer.observe({environment, platform_id, goal_key, operation, attempt_id, access, expected}) -> {query_outcome: RETURNED|BLOCKED|ERROR|UNKNOWN|NOT_REACHED, native_target: {kind, native_object_key, identity_namespace?}|None, facts: [{field_key: obs.*, path, verdict, value, anchor_ref, source}], evidence_refs: [uuid]}`. `MockObserver`(`mock_ports.py`)가 시험·로컬 서버에서 이를 흉내 낸다(기존 `MockEvaluator`는 제거, 서버 기본 판정기는 `RuleEvaluator(MockObserver())`).
- **새 상품 대상 등록(identity-only):** 확정된 효과에 `native_target`이 있으면 R03이 판정 커밋 안에서 `external_targets`에 **이 레슨 전용(LESSON_EXCLUSIVE)** 대상 행을 만든다(식별자·계정·근거만, 다른 레슨 연결·공유·반영값을 함의하지 않음). 같은 상품이 이미 이 레슨의 전용 대상이면 재사용하고(재관측·후속 업무에서 한 상품은 한 대상), 다른 레슨 등에 이미 묶여 있으면 **재결합하지 않고** 판정은 기록하되 반영값은 쓰지 않는다(`applied_skipped=TARGET_CONFLICT`). 계정이 없는 목표는 `NO_ACCOUNT`, 관리 종료 레슨은 `LESSON_NOT_ACTIVE`로 반영만 건너뛴다. 일부 항목이 건너뛰어도 이전에 만든 대상이 남지 않도록 savepoint 안에서 처리한다.
- 시험 `test_rule_evaluator`(13건): 확정 시 대상·사실 기록과 스키마 검증(WorkView, AppliedProjectionV09), 같은 상품 재사용과 필드별 갱신, 다른 상품 별도 대상, 관측 실패·NOT_SUBMITTED·누락·근거 없음·상품 미지목·값 불일치·철회가 모두 불명이며 대상·반영값이 없고 재실행이 없음, 불명의 사후 재판정, 보내지 않은 목표는 관측 없이 시도 기록을 근거로 미도달, 조회 판정, 다른 레슨에 묶인 상품 비재결합, 계정 없음, 종료 레슨.

- **회당 시간 확인 보정(12/3):** 사용자가 크몽에서 직접 확인한 범위는 **STANDARD·DELUXE·PREMIUM 세 패키지 모두** 30~540분, 15분 간격(35개)이 같다는 것이다. R02 모의 프로필도 패키지를 정확히 3개로 정의해 구조가 맞는다. R02 사용자 확인 기록도 같은 값이다. R05는 다중 패키지의 각 등급에 필수 드롭다운이 있음과 저장값 120분 표시까지 확인했다. 단일 STANDARD만 쓰는 별도 모드가 있는지와 그 목록은 확인하지 못했고 오늘 목표(처음 등록)에서 그 모드를 쓰지 않으면 영향이 없다. R05 MOCK은 아직 90·180·270분이며 R02가 기준을 확정하면 맞춘다. R05 MOCK에서 전송 직전 권한 거절(제출·접수 0건, `attempted:false, outcome:NOT_REACHED`)이 확인됐다는 R05 보고와 R03의 R05 대역 시험(시도 NOT_ATTEMPTED → 결과 NOT_REACHED)이 서로 맞는다. 실제 R05 모듈 공동 시험 전이라 L2가 아니다.

- **크몽 드롭다운 3종 비교(12/3, 사용자가 크몽 화면에서 직접 확인, 캡처 있음, R03 미검증):** 세 패키지에 같은 드롭다운이 있다. 회당 레슨시간 30~540분 15분 간격(35개), 작업 기간 1일부터 최대 90일 1일 간격, 수정 횟수 0회부터 최대 15회 1회 간격(두 목록 모두 스크롤을 맨 끝까지 내린 화면에서 90일, 15회가 마지막). 목록의 앞·뒤 구간만 직접 보았고 가운데는 연속으로 추정한 것이다. 모의 프로필(`fixture_rules`)은 회당 시간 `[90, 180, 270]`, 작업 기간 `[7, 14, 30]`, 수정 횟수 `[0, 1, 2]`, 횟수 `[4]`, 기간 `["month"]`라 세 항목 모두 실제보다 좁아 실제에서 정상인 값을 오류로 막는다. 횟수·기간 칸이 레슨시간 아래에 더 있는지와 그 선택지는 확인하지 못했다. R02에게 허용 목록 변경을 제안했고(프로필 갱신은 R01 승인), R03 코드 변경은 없다. 기준이 바뀌면 T02 증거와 `IF-03-COMPARE.json`을 다시 만든다.

### 12/3 R05 ACK와 R05 코드 확인

- **R05 ACK 수신(09:46, R05 보고):** IF-05/06/08을 ACK했다. R05 실행기가 외부 요청 직전에 `permit_check()`를 호출하고, 실행 보고 `{attempted, outcome, evidence_ref}`와 세션 정리 응답 `{closed, cleanup, evidence_id}`를 맞추며, R03의 읽기 전용 `observe` 제안에 동의했다(R05가 정확한 대상을 조회해 조회 성공 여부와 관측 사실을 전달하고 R03이 판정, 근거가 없으면 불명 유지·자동 재제출 없음). 코드 위치는 브랜치 `r05/product-remote`(원격 실행·인증)와 `r05/product-kmong`(크몽 어댑터). R05의 로컬 결합 MOCK은 40건 통과·건너뜀 0건(R05 보고, R03 재실행 아님). 실제 R05 모듈을 R03 PostgreSQL·HTTP에 연결한 공동 검증은 남아 있다.
- **R03이 코드를 읽어 확인한 것(읽기 전용):** 두 브랜치의 마지막 커밋은 11/25이고 이전 구조의 인터페이스를 쓴다(`RemoteRuntime.authenticate/execute`, 저장소를 받는 `ExecutionGateway`, `KmongAdapter` K1~K7, `observe_goal`). ACK한 `permit_check()`·`observe` 형태는 아직 코드에 없다. 따라서 R05가 R03 포트 위에 얇은 겉면(facade)을 얹어야 공동 시험이 가능하다. R03 쪽 연결 전 준비로 R05가 맞출 요청·응답을 실제 실행에서 기록해 `PORT-CONTRACT-R05.md`로 생성했다(`postgres/make_port_contract.py`). 이름 대응은 시그니처만 본 추정이다.
- **R03 보완:** 관측 요청의 `access`가 비어 있었다. 실제 R05가 크몽 관리 화면을 읽으려면 로그인된 접근이 필요하므로 선점 때 접근 정보(`access_id`, `generation`)를 목표 상태에 저장하고 관측에 전달하도록 고쳤다.

### 12/3 R02 회당 시간 합의(10:52, R02 보고)와 R03 준비

R02가 회당 시간 선택지를 30~540분(15분 간격)으로 맞추고 60분은 정상 입력, 50분은 회당 시간 칸을 안내하는 오류 입력으로 쓰는 안에 동의했다. 다만 R05 조사에서 다중 요금제 선택지 전체가 확인되지 않았다는 이유로 **적용 범위를 "단일 모의 시험"으로 제안**했고, R01이 기준 변경을 승인하면 R02가 프로필과 시험을 갱신해 커밋을 공유하겠으며 그전에는 현재 프로필로 공동 시험을 계속한다고 했다. 사용자(R03)는 STANDARD·DELUXE·PREMIUM 세 패키지 모두에서 같은 선택지를 크몽 화면(회당 시간, 작업 기간, 수정 횟수)에서 직접 확인했으므로 이 확인을 R02에 전달하면 범위 제한의 이유가 사라진다(`#협의하자` 10:52까지 그 확인은 올라가 있지 않았다).

- R03 준비(ACK 불필요): 프로필이 바뀌어도 R03 시험이 깨지지 않도록 실제 R02 모듈을 쓰는 시험(`test_r02_adapter`)과 대조 자료 생성기(`make_if03_compare.py`)가 "현재 프로필이 허용하지 않는 회당 시간"을 프로필에서 읽어 쓰게 했다(지금은 50 또는 그 밖의 값이 아니라 현재 프로필 기준으로 90·180·270이 아닌 값 중 50을 사용, 목록이 15분 간격으로 바뀌면 50도 허용 목록 밖이므로 그대로 오류 값). 대조 자료에는 60분 사례를 별도로 두어 프로필이 바뀐 뒤 `ready`가 바뀌는 것을 그대로 볼 수 있다.
- R02가 적용 커밋을 공유하면: 그 커밋을 R03 트리에 얹어 `test_acked_pricing_error_scope_reaches_the_http_response`를 실행하고(R02 병합 뒤에는 자동 실행), 60분 정상 흐름(준비 완료·승인·수락까지)과 50분 오류 흐름을 R03 HTTP로 확인해 증거표 T02를 새 기준으로 고친다.
