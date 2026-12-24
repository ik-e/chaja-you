# API 중심 백엔드 통합 상세 설계 V01

- **구분:** 상위 설계와 분리된 *하위 상세 설계 문서*. 기존 H-architecture.md를 바꾸지 않는다.
- **상태:** 구현 목표 후보. 공개 API/DB 변경 제안 아님. 모듈 분리와 핵심 원자성 규칙은 채택된 상위 계약을 상속하며, 세부 필드/예외별 의미 검증은 진행 중이다.
- **기준:** [상위 구조](H-architecture.md), [상태·흐름](H-state-and-flows.md), [모듈 계약 V01](H-api-centered-module-interfaces-v01.md) + [V02](H-api-centered-module-interfaces-v02.md), OpenAPI V17.5, corrected DB V12, Operations V03/registry V02, V07 배포 보안 경계.
- **구조:** API 라우팅 / 계정 / 레슨 / 플랫폼 / 대행 업무 / 파일 / 외부 연동 **7개 논리 모듈**. 여기의 처리 단위는 물리 파일·함수 개수와 동일하지 않다.

## 1. 엔드투엔드 처리 개요

```mermaid
flowchart TD
 FE[프론트엔드] --> R[API 라우팅]
 R --> A[계정: 인증·세션]
 A -->|인증 실패| R
 A -->|검증된 주체·범위| W[대행 업무]
 R --> L[레슨]
 R --> P[플랫폼]
 R --> F[파일]
 R --> A
 W <--> L
 W <--> P
 W <--> F
 W <-->|제한된 명령·검증 증거| X[외부 연동]
 X <--> EXT[외부 플랫폼]
 W -->|확인된 효과/불러오기| L
 A & L & P & W <-->|소유 범위 기록| DB[(4개 테이블: Operations 공통)]
 FE <-->|서명 URL HTTPS| S[(S3 파일 저장소)]
 F <--> S
 FE <-->|same-origin WSS| V[백엔드 Viewer 인증·중계]
 V <--> X
 W -.->|허용된 후보 생성| AI[AI]
 W --> R
 L --> R
 P --> R
 F --> R
 R --> FE
```

직접 파일 전송(S3)과 인증 상호작용(Viewer)은 별개의 경로다. 모든 업무 요청에서 API 라우팅은 요청 파싱·응답만 담당하며 **업무 의미·권한 판정은 소유 모듈**이 수행한다. A01 로그인 및 만료 세션의 A04 정리는 일반 보호 API 인증과 다른 절차다.

## 2. 실제 처리 책임·데이터 변경

| 모듈 | 내부 기능 | 주 입력 → 출력 | 변경 권한 / 협력 경계 |
|---|---|---|---|
| API 라우팅 | HTTP 요청 분류, schema/CSRF 전달, 결과/상태 코드 반환 | HTTP 요청 → validated request 또는 오류, HTTP 응답 | 비즈니스 판단·외부 쓰기 없음 |
| 계정 | Google 증거 검증, 세션/계정 조회, 설정/동의 변경, 폐기·효과 차단 | credential/session/account scope → 검증된 account_id, 계정/설정/정리 의무 | accounts + 자신의 Operations; A03에서는 레슨 변경 협력 원자화 |
| 레슨 | owner 확인, draft/latest/applied 조회·저장·삭제, 관측 조합, 확인 효과 반영 | lesson_id/Content/Materials/verified effect → snapshot/result | lessons + 자신의 Operations; 반영+목표 END는 단일 DB 트랜잭션 |
| 플랫폼 | 지원·레퍼런스 조회, 후보 검증/새 세대, 동일 범위 오류 사건·복구 | platform_id/generation/observation → reference/support/incident decision | platforms + 자신의 Operations; 외부 읽기는 외부 연동으로 의뢰 |
| 대행 업무 | 준비/변환, 승인, 영속 수락, 목표 실행 조정, 증거 판정/종료, 조회/복구 | targets/preparation/work_id/evidence → Preparation/Work/results | 자신의 Operations; 확인된 레슨 반영은 레슨과 원자 조정 |
| 파일 | staged grant, 소유 참조·체크섬·크기 검증, 확정/pin, 임시 실행 파일, 정리 | file metadata/ref/target → grant/verified object/cleanup result | S3와 소유 범위; 타 모듈 트랜잭션을 독점하지 않음 |
| 외부 연동 | 격리 접근, 제한된 관측·쓰기, 후속 확인, Viewer/프로필/브라우저 수명 | authorized bounded command + exact scope/lease → AccessDecision/evidence | 브라우저 격리; DB·AWS·AI 자격 증명 및 직접 DB mutation 없음 |

Operations는 **대행 업무 전용이 아닌 공통 영속 근거**이다. 계정 A05, 플랫폼 S01/S02, 레슨 반영, 대행 업무 수락/종료 등 각각의 처리 소유 모듈이 기록을 책임진다. DB write 함수와 record serialization을 공통 함수로 재사용할 수 있으나 독립 8번째 모듈, 중앙 통과 계층 또는 대행 업무를 통한 기록 경로를 요구하지 않는다. 자원 정리 또한 해당 자원의 소유 모듈이 처리한다.

## 3. 모듈 사이 내부 전송 계약 (후보)

| 호출 | 필수 입력 | 반환 | 정상 선행조건 / 실패 차단 |
|---|---|---|---|
| 라우팅 → 계정.authenticate | cookie/CSRF/Origin/action/scope; A01 Google proof | AuthorizedContext(account_id, action, scope) / AuthError | 서비스 증거 검증, 계정 active; A01·A04 별도 예외 |
| 라우팅 → 소유 모듈 | AuthorizedContext + 공개 요청 body/path | 공개 DTO 또는 안전한 Error | 대상 id는 클라이언트가 owner를 정할 수 없음 |
| 대행 업무 → 레슨.read_basis | account_id, lesson_id, purpose | content snapshots, materials, version/digest, applied | owner·retired 확인; 승인 중 stale은 실패 |
| 대행 업무 → 플랫폼.read_basis | platform_id, operation, exact scope | support decision, reference generation/version/digest | 미지원·blocked·unknown 시 효과 금지 |
| 레슨/대행 업무 → 파일.verify_pin | owner, file_id, expected size/hash, target | verified immutable storage identity 또는 오류 | S3 upload grant만으로 성공 아님; pin mismatch 중단 |
| 대행 업무 → 외부 연동.access | account/work/goal, platform, lease deadline, consent generation | available / interaction_required / denied / unknown | 격리·기한·신원·정책 및 이전 profile purge 검증 |
| 대행 업무 → 외부 연동.observe | exact target, read-only scope, authorization/lease | identity-bound evidence, observed_at, field state | 확정 증거 없으면 기존 확정값 유지 |
| 대행 업무 → 외부 연동.write | approved bounded command, exact target, claim, lease | execution evidence; 독립 재조회 결과 | claim 영속 확정 후 호출, 외부 효과 불명 재쓰기 금지 |
| 대행 업무 → 레슨.apply_verified | owner, lesson, verified effect/reverse candidate, evidence refs | 적용 상태 + goal END 참조 | 레슨 변경과 goal END 하나의 트랜잭션; 과거 END 불변 |
| 플랫폼 → 외부 연동.observe_structure | platform/scope/reference generation, read-only command | structure evidence/candidate input | 성공 후보 검증 후에만 새 reference generation |
| 계정 → 자원 소유 처리 | account_id, consent/retirement generation, exact obligations | blocked/released/pending + evidence refs | 변경/정리 의무 DB 커밋 후 physical cleanup |
| 프론트엔드 → Viewer relay | scoped single-use grant / same-origin WSS | 제어된 연결 또는 닫힘 | owner/work/platform/browser/expiry binding; W04 조회 자체는 복구 금지 |
| 대행 업무/플랫폼 → AI candidate | 최소화된 입력, 허용 출력 schema, budget, deadline | 미검증 후보 또는 오류 | 호출자 허용·코드 검증 없이는 실행·반영 금지 |

내부 타입 AuthorizedContext / PreparationBasis / AcceptedWork / ExecutionLease / AttemptEvidence / VerifiedEffect / ObservationEvidence / FilePin / CleanupObligation 등은 기존 카탈로그 후보의 **의미 단위**를 참조한다. 정확한 필드/nullable/enum은 OpenAPI·DB 및 해당 운영 계약을 기준으로 검증해야 하고, 이 표가 새 공개 필드나 새 테이블을 추가하는 것은 아니다.

## 4. 사용자 흐름별 처리 (공개 20개)

| 흐름 | 주 모듈 | 공개 입력 | 처리 및 영속 결과 |
|---|---|---|---|
| A01 | 계정 | form credential, g_csrf_token | Google proof/CSRF 검증 → accounts 생성·조회 → 24h session / 303 |
| A02 | 계정 | session | active 계정/설정 조회 → 200 |
| A03 | 계정 | owner session | 신규 효과 차단 → account·lessons retire 및 영속 정리 의무 원자 확정 → 쿠키 제거 / 200 |
| A04 | 계정 | session, Origin, CSRF | 허용된 만료 세션 정리 포함 → 쿠키 제거·Viewer 연결 중단 / 200 |
| A05 | 계정 | background_access | consent/settings/증거/정리 의무 원자 기록 → 200; 철회 시 새 외부 효과 차단 |
| L01 | 레슨 | Create | owner/Content/파일 pin 검사 → 최소 하나 snapshot 보장 → lessons 저장 / 201 |
| L02 | 레슨 | session | owner lesson 목록 + Operations 확인 관측 결합(읽기 전용) / 200 |
| L03 | 레슨 | lesson_id | owner lesson 상세 + 확정 관측 투영(읽기 전용) / 200 |
| L04 | 레슨 | lesson_id, Save | draft 검증·파일 확정·snapshot 동시 변경 / 200 |
| L05 | 레슨 | lesson_id, LatestSave | latest 검증·파일 확정·snapshot 동시 변경 / 200 |
| L06 | 레슨 | lesson_id | 논리 폐기; 외부 게시물 삭제와 별개 / 200 |
| L07 | 레슨 | lesson_id | draft 제거; 나머지 snapshot 불변식 유지 / 200 |
| P01 | 플랫폼 | session | support/reference 조회, 단순 지원 목록 결과 / 200 |
| F01 | 파일 | size_bytes, media_type, sha256(base64) | 조건 검증 → 단기 presigned POST grant / 201. 업로드 완료 아님 |
| F02 | 파일 | file_id | owner·보호 참조 검사 → 단기 읽기 Location / 303 |
| W01 | 대행 업무 | operation CREATE/UPDATE/DELETE, targets | lesson/reference/file 기준 수집→변환·영향→실행 가능 목표 있을 때만 PreparationBasis 영속 기록→200 |
| W02 | 대행 업무 | targets(platform_id; lesson_id optional) | scope 고정→REQUEST/RESPONSE/대표 TASK 커밋→202→외부 읽기·확정 필드 기록→goal/representative END |
| W03 | 대행 업무 | preparation_id, targets | 승인 기준 재검증→원자 접수/202→직전 외부 비교·claim→쓰기·독립 확인→필요 시 lesson 반영+goal END |
| W04 | 대행 업무 | work_id | 영속 사실·유효 live 상태 조회→Work accepted/running/interaction_required/ended / 200; 조회만으로 재실행 금지 |
| I01 | 대행 업무 | work_id, targets(platform_id,url,lesson_id nullable) | 출처 증거/owner 검증→원자 접수/202→읽기·역변환→lesson 반영+goal END→대표 END |

공개 응답 상태·오류와 필드 타입은 OpenAPI V17.5가 우선한다. 예를 들어 W01은 실행 가능 목표가 없으면 `preparation_id`가 없을 수 있고, W03/I01 202는 완료가 아닌 접수 증거다. W04의 `Work`는 oneOf 상태·operation 조합이며 임의의 recovery_required enum을 추가하지 않는다.

## 5. 핵심 쓰기 업무 W03 — 단계별 전제/사후조건

1. **인증·소유권:** session→account_id, 정확한 preparation/targets, 계정·레슨 활성 상태; 실패 시 접수·효과 없음.
2. **기존 접수 조회:** 동일한 선택이 영속 확인되면 기존 work_id 반환, 내용/승인 불일치는 거절. DB 조회 불명은 신규 실행 금지.
3. **승인 기준 재검증:** latest/applied, reference generation+digest, 파일 pin, approval expiry, 플랫폼 지원, 변경/삭제 영향 비교. 불일치면 새 준비·승인 필요.
4. **영속 접수:** 한 트랜잭션의 REQUEST + RESPONSE + 대표 TASK 및 owner/ordered goals 확정. 커밋 확인 후에만 202/dispatch. 커밋 불명은 원본 조건으로 재조회.
5. **실행 준비:** 목표 단위 TASK/lease, 계정 동의·폐기·대상 잠금·브라우저 세대 재검증; Viewer는 제한 grant에만 사용.
6. **외부 실행 직전:** 외부 연동 read-only 관측→대행 업무가 승인된 효과와 대상 현재 상태 비교. *일치 또는 승인 외 변경을 보존한다는 증거가 있는 비충돌*만 진행. 충돌·불명은 중단/재승인.
7. **외부 변경 시도 전 기록:** 중복/attempt fence 아래 외부 변경 TASK(claim) 영속 확정. 존재·커밋 불명 claim의 효과를 재전송하지 않는다.
8. **제한된 외부 효과:** 외부 연동은 승인된 bounded command만 실행. AI 후보는 검증 전 쓰기 권한 없음.
9. **독립 결과 확인:** 원래 명령 반환과 다른 외부 관측 근거로 confirmed / failed / not_reached / unknown 판정; evidence와 attempt END 기록. 확인 불충분은 unknown.
10. **확인 효과 반영:** confirmed이고 내부 반영이 허용된 경우, lesson/materials/applied 변경과 goal END를 같은 DB 트랜잭션으로 확정. 반영 실패 시 외부 효과를 다시 쓰지 않고 S04 내부 복구.
11. **자원 정리·업무 종료:** viewer/browser/temp 정확 세대 정리, 미완료 의무 기록. 각 goal END 또는 입증된 미시작을 맞춘 후 대표 END 확정. 정리/증거 누락은 성공으로 가장하지 않는다.
12. **W04 투영:** END 증거 우선. 실행·대기·접수 상태만 정확히 파생, 기존 END 불변. 사용자 후속 W02 조회는 신규 관측이며 과거 END 결과를 수정하지 않는다.

```mermaid
flowchart TD
 A[승인된 기준] --> B[영속 접수 및 dispatch]
 B --> C[접근·소유권 확인]
 C --> D[외부 현재 관측]
 D --> E{승인 효과를 안전하게 적용?}
 E -->|아니오/불명| STOP[중단·안전 기록]
 E -->|예| F[시도 TASK 영속 확정]
 F --> G[외부 변경 실행]
 G --> H[독립 관측·효과 판정]
 H -->|confirmed| I[lesson 반영 + goal END 원자 확정]
 H -->|failed/not_reached/unknown| J[증거·시도 END 보존]
 I --> K[목표·대표 종료 검증]
 J --> K
 STOP --> K
 K --> L[W04 결과 투영]
```

## 6. 읽기·불러오기·복구의 다른 경로

- **W02 READ:** 영속 접수→대상 조회→identity-bound 관측과 정확한 field `observed_at` 저장→기존 confirmed 값과 비교. unknown은 이전 확인값을 지우지 않는다. 조회 중 외부 쓰기 없음.
- **I01 IMPORT:** 확인된 출처(work_id와 외부 상세 URL 및 범위)를 바탕으로 읽기→기존 참조 규칙에 맞춰 역변환. unmapped/unknown 입력을 추측해 채우지 않고 차단하거나 명시한다. 성공 시 lesson 내용/파일과 goal END 원자 변경.
- **S04 복구:** 수락, claim/TASK, 목표별 END, 반영 증거를 영속 재구성. 필요하면 *읽기 전용* 외부 확인으로 불명 처리. 확인된 효과의 누락된 내부 레슨 반영·기록만 복구하며 외부 재쓰기 금지. 이미 확정된 END 수정 금지.
- **S06 정기 조회:** 동의·지원·기한·수동 업무 우선·중복 수락 검증 후 읽기 전용 관측. review/student_requests의 비교 가능한 확정 관측 차이에서 사용자 알림을 파생하며 background_access 기본 false. 실패 시 이전값 보존.
- **S07 인증 유지:** 동의·플랫폼 정책·기한 검증 후 허용된 비대화형 **읽기 활동만** 수행. 인증 자격 연장 사실이 없으면 유지 성공으로 표시 금지. 폐기 이전 프로필 세대와 새 세대 활성화 충돌 금지.

## 7. 시스템 사건 S01–S07

| 사건 | 트리거/주 모듈 | 필요 연결 및 상태 변경 | 실패·불명 처리 |
|---|---|---|---|
| S01 구조 관측 | 허용된 관측 사건 / 플랫폼 | 관측 실행 소유권→외부 read-only→구조 후보 검증→조건부 새 platforms reference 세대 + 자신의 Operations | 구조 불완전·근거 부족이면 자동 전환 금지, 오류/알림 |
| S02 기준 복구 | 기준 실패 증거 / 플랫폼 | 해당 scope 사건 분류→같은 범위 읽기 재현→이전 확인본을 **새 세대**로 복원 또는 차단 사건→일반 경로 최신 증거로만 사건 해제 | 현재/과거 모두 불명 시 차단·이력·알림; 과거 세대 강제 활성화 금지 |
| S03 자원 정리 | 확정된 정리 의무 / 각 자원 소유 모듈 | exact resource generation/owner/fence→Viewer·브라우저/프로필·S3 객체 보호 참조 재확인→delete→자신의 Operations 증거 | 실패 시 영속 pending, 임의 삭제/성공 표기 금지 |
| S04 복구 | 미종료·효과 불명 / 대행 업무 | durable acceptance→읽기 전용 증거→누락 기록·반영 복구→종료 가능 시 END | unknown 재쓰기 금지, 기존 END 불변 |
| S05 운영 관측 | 운영 조건 / 각 모듈 내부 공통 | 비밀 제거한 event/correlation→metric/log→운영자 알림 | 알림 실패가 효과 실행을 허용하지 않음 |
| S06 주기 조회 | 명시 동의 및 gate / 대행 업무 | occurrence claim→읽기 전용 외부 관측→확정 필드별 projection/END | 활성화 gate 미통과 시 미실행; 동의 철회는 정리 |
| S07 인증 유지 | 명시 동의·정책 / 외부 연동 | 프로필 세대·시점 검증→허용 읽기→정확한 활동 증거/정리 | 활성화 gate 미통과·정책 불명 시 실행 금지 |

S01/S06/S07은 **설계 흐름에 포함**되지만 배포·무인 운영 활성화 승인이 아니다.

## 8. 원자성·상태·오류 불변식

| 경계 | 반드시 같은 DB 트랜잭션 | 외부 I/O·자원 |
|---|---|---|
| A03/A05 | 계정 폐기/동의 및 관련 증거·정리 의무, 필요한 레슨 폐기 | 커밋 이후 정리 실행; 실행 전 신규 효과 차단 |
| L01/L04/L05 | 레슨 snapshot·검증된 파일 참조·필요한 Operations | 객체 존재·checksum은 트랜잭션 *전* 검증; 실패 시 별도 정리 의무 |
| W02/W03/I01 | 접수 REQUEST + RESPONSE + 대표 TASK/목표 정의 | 커밋 후 실행, 중복 접수 시 재실행 금지 |
| W03 | 외부 효과 이전 claim TASK 확정 | 외부 플랫폼 I/O는 DB transaction 안에 넣지 않음 |
| W03/I01/S04 | 검증된 lesson/applied 반영 + 관련 goal END | 외부 효과 확정 증거 없으면 반영 불가 |
| S01/S02 | 플랫폼 기준/사건의 변경과 해당 기록의 일관된 확정 | 새 세대는 검증 후 활성. 사건 해제는 독립 증거 |
| S03 | 영속 정리 의무 상태 갱신·완료 증거 | 외부 객체 삭제 자체와 DB 원자성은 없음; 불명 시 재확인 |

상태는 session/account/lesson/preparation/work/attempt/browser/external_auth/reference/file의 10개 주제의 현재 V04/교차검토를 그대로 활용한다. 특히 `work recovery_required`는 내부 파생판정이지 공개 W04 status가 아니다. END의 confirmed/failed/not_reached/unknown은 외부 효과 근거의 확정 정도를 표시하며, 성공한 등록물에 후속 조회 실패가 발생해도 과거 성공을 소거하지 않는다.

**공통 오류 규칙:** owner/consent/reference/lease/file 중 하나라도 미입증이면 외부 효과 차단; 정확한 오류 코드·scope·증거만 기록; 안전한 자동 복구가 안 되면 멈춤·알림. 로그/메트릭에 credential/cookie/token/원본 개인정보 누출 금지. 계정 경계와 정확 파일 참조는 원격 I/O 전후에 재검증. 브라우저 worker는 AWS/DB/AI credential 및 IMDS 접근 불가.

## 9. 원본 27개 흐름 ↔ 내부 단계 색인

표의 연산 ID는 **근거 추적 ID**다. 실제 모듈의 함수 개수로 강제하지 않는다. 각 단계의 상세 input/output/condition/processing/error/state_change는 [내부 흐름 추적](H-api-centered-internal-flows-v01.json)에 보존한다.

| 흐름 | 주 책임 | 공개 경로 / 사건 | 내부 단계 ID | 정상 응답 |
|---|---|---|---|---|
| A01 | 계정 | `POST /auth/google` | A01-OP01, A01-OP02, A01-OP03, A01-OP04 | 303 |
| A02 | 계정 | `GET /account` | A02-OP01, A02-OP02 | 200 |
| A05 | 계정 | `PATCH /account/settings` | A05-OP01, A05-OP02, A05-OP03, A05-OP04 | 200 |
| A03 | 계정 | `DELETE /account` | A03-OP01, A03-OP02, A03-OP03 | 200 |
| A04 | 계정 | `DELETE /auth/session` | A04-OP01, A04-OP02, A04-OP03 | 200 |
| L01 | 레슨 | `POST /lessons` | L01-OP01, L01-OP02, L01-OP03, L01-OP04, L01-OP05 | 201 |
| L02 | 레슨 | `GET /lessons` | L02-OP01, L02-OP02, L02-OP03, L02-OP04 | 200 |
| L03 | 레슨 | `GET /lessons/{lesson_id}` | L03-OP01, L03-OP02, L03-OP03, L03-OP04 | 200 |
| L04 | 레슨 | `PUT /lessons/{lesson_id}/draft` | L04-OP01, L04-OP02, L04-OP03, L04-OP04, L04-OP05 | 200 |
| L05 | 레슨 | `PUT /lessons/{lesson_id}/latest` | L05-OP01, L05-OP02, L05-OP03, L05-OP04, L05-OP05 | 200 |
| L06 | 레슨 | `DELETE /lessons/{lesson_id}` | L06-OP01, L06-OP02, L06-OP03 | 200 |
| L07 | 레슨 | `DELETE /lessons/{lesson_id}/draft` | L07-OP01, L07-OP02, L07-OP03 | 200 |
| P01 | 플랫폼 | `GET /platforms` | P01-OP01, P01-OP02, P01-OP03 | 200 |
| F01 | 파일 | `POST /materials/uploads` | F01-OP01, F01-OP02, F01-OP03 | 201 |
| F02 | 파일 | `GET /materials/{file_id}` | F02-OP01, F02-OP02, F02-OP03 | 303 |
| W01 | 대행 업무 | `POST /preparations` | W01-OP01, W01-OP02, W01-OP03, W01-OP04, W01-OP05, W01-OP06 | 200 |
| W02 | 대행 업무 | `POST /external-targets/observe` | W02-OP01, W02-OP02, W02-OP03, W02-OP04, W02-OP05, W02-OP06, W02-OP07, W02-OP08, W02-OP09, W02-OP10 | 202 |
| W03 | 대행 업무 | `POST /executions` | W03-OP01, W03-OP02, W03-OP03, W03-OP04, W03-OP05, W03-OP06, W03-OP07, W03-OP08, W03-OP09, W03-OP10, W03-OP11, W03-OP12, W03-OP13, W03-OP14, W03-OP15 | 202 |
| W04 | 대행 업무 | `GET /works/{work_id}` | W04-OP01, W04-OP02, W04-OP03 | 200 |
| I01 | 대행 업무 | `POST /imports` | I01-OP01, I01-OP02, I01-OP03, I01-OP04, I01-OP05, I01-OP06, I01-OP07, I01-OP08, I01-OP09, I01-OP10, I01-OP11, I01-OP12 | 202 |
| S01 | 플랫폼 | 시스템 사건 | S01-OP01, S01-OP02, S01-OP03, S01-OP04, S01-OP05, S01-OP06 | 내부 기록/상태 |
| S02 | 플랫폼 | 시스템 사건 | S02-OP01, S02-OP02, S02-OP03, S02-OP04, S02-OP05 | 내부 기록/상태 |
| S03 | 자원 소유 모듈 | 시스템 사건 | S03-OP01, S03-OP02, S03-OP03, S03-OP04, S03-OP05 | 내부 기록/상태 |
| S04 | 대행 업무 | 시스템 사건 | S04-OP01, S04-OP02, S04-OP03, S04-OP04, S04-OP05 | 내부 기록/상태 |
| S05 | 공통 운영 처리 | 시스템 사건 | S05-OP01, S05-OP02, S05-OP03 | 내부 기록/상태 |
| S06 | 대행 업무 | 시스템 사건 | S06-OP01, S06-OP02, S06-OP03, S06-OP04 | 내부 기록/상태 |
| S07 | 외부 연동 | 시스템 사건 | S07-OP01, S07-OP02, S07-OP03 | 내부 기록/상태 |

## 10. 검증 기준과 미해결 이슈

| 검증 | 현재 판정 | 통과 조건 |
|---|---|---|
| 공개 20개 API | 경로·목적 매핑 | OpenAPI 스키마·상태 코드·보호 규칙 전수 대조 |
| 시스템 7개 | 연결 정의 | activation gate·경합·중단·정리 조건 재대조 |
| 기존 131 단계 | 참조 인덱스 131/131 | 기능·효과·예외 의미 검증 (기계적 개수 일치로 통과 불가) |
| 이전 142 분기 | 참조만 유지 | 성공/실패/불명/중복/동시성의 원본 조건별 결과·전이 대조 |
| 69개 전이 | 기존 교차검토를 참고 | 전이 조건·증거·DB representation 완전성 대조 |
| 트랜잭션 | 필수 경계 기술 | 실제 컬럼·제약 및 record_refs/TASK/END 연결 검증 |
| 파일·Viewer | 별도 경로 기술 | 실제 서명 업로드/다운로드·WSS·single-use grant 시험 |
| 구현 | 미검증 | 실제 코드 모듈·함수·작동·CI와 비교 |

**추가 확정이 필요한 사항**: (1) 내부 계약의 정확한 필드/nullable/enum, (2) A03/A05 정리 의무의 record_refs 및 동시성, (3) W01 PreparationBasis의 영속 필드, (4) W03 pre/post external compare의 확인 가능성과 effect claim/END 원자 경계, (5) W04 조건부 viewer grant 발급/연결 계약, (6) S01/S02 사건 scope/generation 전이, (7) material grant→actual upload→final pin→cleanup 상태, (8) S06 관측 필드별 projection과 알림 중복 방지, (9) S07 프로필 유지 증거/정책, (10) 실제 파일/함수 분할 및 기존 구현 차이.

검증 기준은 새 논리 구조·사용자 목적·API/DB·상태와 불변식이다. 이전 4분류/10책임 구조로 되돌려 맞추지 않는다. 문서의 상세 후보가 채택된 공개 계약과 충돌하면 공개 계약을 우선하고 충돌을 남긴다. 코드/DB/API/배포 설정 변경 없음.
