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

## 5A. 핵심 처리 상세 설계 대조 — 기존 계약 재사용 (2026-12-24)

**이번 작업의 범위:** 새로운 사용자/API 흐름을 만들지 않고 기존 흐름 W01~W04·I01, S01~S05와 하위 처리 책임을 대조한다. 아래에서 **기준 확정**은 기존 설계에 이미 합의된 의미, **설계 반영**은 그 의미의 7개 모듈 배치, **추가 검증**은 데이터·구현 증거 부족을 뜻한다. 새 공개 API/DB/운영 활성화는 허용하지 않는다.

### A. 대행 업무의 7개 결정 항목

| 검토 항목 | 기존 계약에서 확정된 처리 | 실제 모듈·데이터 경계 | 남은 검증 |
|---|---|---|---|
| 1. 실행 단위 | REQUEST/RESPONSE와 대표 TASK 및 순서 있는 목표, 목표별 TASK/END; W02/W03/I01 202 접수와 W04 조회 분리 | 대행 업무가 목표·수락 및 Operations 소유, 계정은 주체, 플랫폼/레슨은 기준 제공 | 대표·목표·시도 record_refs/goal_index 실물 DDL 정합, EMPTY W02 금지 |
| 2. 실행 순서·동시성 | 커밋된 수락 이후 dispatch, 대상 TASK 이후 외부 시도, 동일 외부 계정·플랫폼·정확 대상 변경 직렬화, CREATE는 레슨·플랫폼 범위 후보 | 대행 업무가 목표별 처리 상태·잠금·중복 실행을 제어; 외부 연동은 승인·소유권·기한 및 처리 상태를 매 명령 확인 | 실제 worker/transaction lock·crash·재시작 순서, 비충돌 대상 병렬 허용 조건. 병렬 필수 가정 없음 |
| 3. 승인 전·직전 검증 | W01 기준 고정·유효 기간·변환·효과 제시, W03 동일 준비/선택 기존 접수 재사용, 신규 시 승인·파일 pin·reference 세대·영향 확인, 직전 현재 외부 대상과 승인 효과 비교 | W01/W03 대행 업무가 approval fence 소유; 레슨 최신본·플랫폼 기준·파일 pin 조회, 외부 연동이 실제 관측 증거 반환 | 비교 가능 필드/화면 위치·최초 autosave 효과 이전 검증; 불명·충돌 때 신규 승인, 기존 준비 자동 재사용 불가 |
| 4. 브라우저 제어 | 격리 자원 획득→접근·외부 계정/권한 관측→필요 시 W04 제한 Viewer grant→사용자 직접 인증→실제 권한 재관측→읽기/쓰기→반환 | 대행 업무는 목적·승인·lease, 외부 연동은 브라우저/관측/Viewer 상태; Viewer 프론트↔백엔드 중계 WSS | Viewer grant 일회성·유효기간·재연결·서버 재시작·profile 세대 격리 시험 |
| 5. 결과 증거 | 실행 명령 반환과 독립된 후속 관측, confirmed/failed/not_reached/unknown 구분; 미달 입증 시 not_reached, 불발 입증 시 failed | 외부 연동은 원문 관측·정확 대상 신원과 증거; 대행 업무는 승인 효과에 대한 판정과 시도 END | 실제 각 플랫폼에서 변경·삭제의 독립 확인 경로/정확한 결과 URL/불명 증거 |
| 6. 내부 반영 | 외부 confirmed만 레슨 applied·materials 변경 가능; 관련 목표 END와 원자 커밋; 결과는 external_effect와 applied_update 별도 | 레슨 소유자가 저장·반영, 대행 업무가 원래 goal/attempt와 결합, Operations는 공유 저장 대상 | 레슨 적용본 마지막 삭제로 snapshot 0개 시 논리 폐기, 동시 레슨 저장·외부 작업 경합, commit 불명 재조회 |
| 7. 복구·재시도 | S04는 수락·TASK·claim·END를 재구성; 이미 확인된 효과의 내부 반영만 복구; 외부 효과 불명 재전송 금지; 기존 END 불변 | 대행 업무 복구, 외부 연동의 권한 있는 읽기 증거, 각 소유자 자원 정리 S03·알림 S05 | **사용자 결정: 최초 1회 + 재시도 최대 1회(총 2회)**. 재시도는 외부 변경 미발생이 입증되고 새 시도가 기존 승인 범위·현재 기준·동시성 관문을 통과할 때만 가능. 현재 DB/claim 제약이 이를 지원하는지 검증하고 필요 시 별도 DDL 변경을 제안하되, 반영 전 구현에서는 기존 1회 제약을 우회하지 않음 |

**W01→W03→W04→레슨 연결의 분리된 네 증거:** (1) **준비/사용자 승인 사실**(preparation_id, normalized targets, effects, pins), (2) **수락 사실**(REQUEST/RESPONSE/대표 TASK, work_id), (3) **외부 시도 및 독립 확인 사실**(claim TASK/END, 관측), (4) **내부 반영 사실**(applied, goal END 및 representative END). 어느 한 단계가 확인되지 않았는데 다음 단계의 성공으로 추론하지 않는다. W04는 읽기/조건부 Viewer grant만 제공하고 작업을 재실행하거나 S04를 호출하지 않는다.

**실행 흐름 관문**

```mermaid
flowchart TD
  P[W01 기준 수집·정방향 변환] --> A[사용자 검토·승인]
  A --> E[W03 기존 수락 조회·최신 승인 재검증]
  E -->|기준 변경| STOP[실행 거절·새 준비/승인]
  E -->|검증 가능| D[REQUEST/RESPONSE/대표 TASK 원자 커밋]
  D -->|확정| T[목표 TASK·처리 상태/잠금·외부 접근]
  T --> OBS[외부 대상 현재 상태 관측·승인 영향 비교]
  OBS -->|안전 미입증| STOP
  OBS -->|안전 입증| CLAIM[외부 변경 claim TASK 영속 확정]
  CLAIM -->|미확정·기존 claim| REC[S04 읽기 증거 회수]
  CLAIM -->|신규 claim 확정| EFFECT[허용된 외부 변경 시도]
  EFFECT --> VERIFY[별도 관측으로 효과 분류]
  VERIFY -->|confirmed| APPLY[레슨 적용본 + 목표 END 원자 확정]
  VERIFY -->|failed/not_reached/unknown| HOLD[해당 사실 기록·불명 재쓰기 금지]
  APPLY --> CLOSE[목표·대표 종료 검증]
  HOLD --> CLOSE
  REC --> CLOSE
  CLOSE --> R[W04 상태 조회]
```

### B. 레슨 변환·역변환 처리의 실제 연결

| 기능 경계 | 입력과 기준 | 출력 및 사용처 | 상태/다음 검증 |
|---|---|---|---|
| W01 정방향 입력 | 계정 소유 레슨 latest/materials 및 해당 목표에 필요한 applied, 플랫폼 pinned reference와 지원/incident | 플랫폼별 필드 후보 + 필수 누락·오류 + 효과/변경·삭제 영향의 PreparationTarget; 승인 가능한 PlanItem/pin과 전체 검토 투영 분리 | **기준 확정**; 규칙별 의미·타입·필드 매핑은 미검증 |
| 코드 우선 변환 | 플랫폼 reference INPUT, 변환 규칙/lesson paths, 목적 CREATE/UPDATE | 검증된 입력 또는 정확한 미충족 필드. DELETE는 변환 입력보다 삭제 영향·외부 대상 동일성 | **기준 확정**; 중복/조건부·복합 필드 실제 정합 검증 |
| 조건부 AI 후보 | 규칙으로 미해결인 **허용된** 변환 문제, 마스킹한 최소 범위·출력 schema·사용량 한도 | 아직 실행 불가능한 후보; 코드가 타입/제약/의미/효과 범위를 독립 검증 후 반영 또는 HOLD | **기준 확정**; 모델 출력이 곧 PlanItem/승인이 되지 않음 |
| W03 실행 자료 | 승인된 PlanItem, 최종 검증된 파일 pin, 독립 사전 관측 | 외부 연동의 특정 입력 행동·증거 | **기준 확정**; 파일/이미지·영상의 플랫폼 조건, 최초 효과 위치 검증 |
| I01 역변환 | W02의 확인된 출처/정확 URL·소유권, 재조회한 외부 상세/field evidence | Content/Materials 새 또는 기존 레슨 후보; 유효한 경우에만 goal END와 원자 저장 | **기준 확정**; 정방향 변환의 단순 역함수로 가정 금지. 현 소스 리뷰 기준 역투영은 title/description 중심 |

**현 소스 인벤토리 확인:** 기존 [05-conversion-reference-source-review.json](05-conversion-reference-source-review.json)은 7개 플랫폼 변환 규칙 후보를 집계하지만 필드명 일치가 실행 보증이 아님을 명시한다. Seed reference 파일이 확인된 플랫폼은 6개(kmong/soomgo/prompie/mule/hiphopplaya/hiphople), taling은 해당 조사에서 seed가 없음. 이것은 새 플랫폼 지원 폐기를 뜻하지 않으며 **실제 동작·필수 필드·전체 7개 플랫폼 범위를 검증해야 할 구현 격차**다. 자료 업로드 자체와 F01 서명 grant는 다른 사건이고 W03은 upload 완료/pin을 다시 검증한다.

### C. 플랫폼 레퍼런스 변경의 실제 연결

| 처리 단계 | 기존 기준과 책임 | 적용 전 관문 |
|---|---|---|
| 변경 관측 S01 | 플랫폼 관리가 허용된 공개/읽기 전용 범위 관측, coverage 및 정확 scope 증거 수집. 기존 기준과 의미 비교 | 부분 관측/접근 불명은 NO_CHANGE로 간주하지 않음 |
| 후보 생성 | 우선 코드로 비교·매핑, 구조적 미해결인 경우 허용된 AI 후보; 외부 연동은 증거만 제공 | AI가 platforms 또는 Operations에 직접 쓰지 않음 |
| 후보 독립 검증 | 페이지·필드 의미·locator·조건·동작·관측 가능성·허용 경로·version lineage | 필요한 범위 전체 입증 없으면 HOLD |
| 새 버전 확정 | 플랫폼 관리가 현재 세대 잠금/최대 버전·digest 비교 후 **새 세대** 기록, Operations 해당 기록 직접 책임 | commit 불명 재조회, 승인 없는 구 기준 덮어쓰기 금지 |
| 사건·차단 S02 | 구조/기준 오류는 해당 플랫폼·정확 scope에 incident. 현재·이전 기준을 같은 읽기 전용 범위에서 재현 | 확인된 이전 기준 사용 시도 **새 세대 복원**, 현재와 과거 모두 불명은 차단 |
| 사건 해제 | 최신 버전 **일반 경로**에서 새로 획득한 정상 증거 + lock/버전 재확인 | 단순 신규 버전 확정이나 AI 후보로 incident 해제 불가 |
| 기존 업무 영향 | W01 전 preview 및 W03 효과 직전에 incident/기준 세대 재검증 | 오래된 preparation/승인 자동 재사용 금지. 외부 효과 불명은 S04이며 S02로 쓰기 재실행 금지 |

S01의 예약 관측은 설계에 포함되어도 **무인 활성화를 승인한 것은 아님**. S02와 S04는 서로를 대체하지 않으며 구조 실패와 외부 효과 불명이 함께 생길 수 있다.

### D. 기존 오류 분기와 AI 대응을 새 모듈에 연결

| 오류/차단 계열 | 감지 책임 | 코드 우선/AI 보조 범위 | 실패 후 불변식 |
|---|---|---|---|
| 입력·owner·동의·승인 만료 | 계정·각 자원 소유자·대행 업무 | 재검증·안전 거절; AI로 권한 우회 불가 | 외부 효과 전 중단, 필요 시 재승인 |
| 파일 미확정·해시/참조 불명 | 파일·레슨·대행 업무 | S3 실제 상태/pin 재확인; AI 보조 불필요 | 불명 객체를 외부 제출하지 않음 |
| 플랫폼 구조·reference 변경 | 플랫폼·외부 연동 관측 | S01/S02 코드 관측→허용된 후보 AI→독립 검증 | incident 범위 차단, 새 approval 조건 만족 전 쓰기 금지 |
| 변환 정보 부족·불완전 | 대행 업무 변환 + 레슨/플랫폼 기준 | 정해진 규칙 우선, 허용된 후보에 한해 AI | 미검증 입력 발명 금지, 대상 executable=false |
| 외부 인증·Viewer 대기·만료 | 외부 연동·계정 | 사용자 직접 로그인·실제 접근 재관측; 백그라운드는 중단 | 토큰/비밀 추출 금지; W04 GET 재실행 없음 |
| 외부 효과 불발·미달·불명 | 외부 연동 증거 → 대행 업무 결과 판정 | 정확 scope의 읽기 전용 증거 회수. AI는 구조/진단 후보만, 새로운 외부 쓰기 권한 없음 | confirmed/failed/not_reached/unknown 구분, unknown 자동 재전송 금지 |
| DB 수락/END 커밋 불명·경합 | 작업 또는 레슨/플랫폼 등 원래 소유 모듈 | 기존 기록/세대·중복 확인 후 계속/차단, AI 불필요 | REQUEST/END 불명 시 성공 표기·새 효과 금지 |
| 브라우저/파일/프로필 반환 실패 | 각 자원 소유 모듈 S03 | 정확 세대·보호 참조에 한한 안전한 정리 재시도 | 외부 효과 기록은 불변, 정리 의무 남김 |
| 운영 알림 실패 | 처리 소유자·운영 관측 S05 | 민감정보 제거·재전달 가능성 판단 | 안전 중단은 알림 성공에 종속되지 않음 |

기존 오류 분기 원본 142개는 [01-source-sequence-branches.json](01-source-sequence-branches.json)에 보존된다. 이 표는 **분기들의 처리 원칙을 연결한 것**이며 142개 하나하나의 조건식·경계값과 코드 작동을 검증 완료했다는 뜻이 아니다. AI Runtime 원본의 과거 운영 배제 문구는 최신 IMPLEMENTATION-BASELINE의 S01/S06/S07 적용 우선순위에 종속된다.

### E. 충돌 및 승인 필요 여부

‘실행권’은 별도 권한 객체나 신규 상태를 뜻하지 않는다. 기존 인증/승인/대상 소유권과 **업무 처리 상태·잠금·중복 실행 제어**로 충분하며, 별도 실행권 발급/회수 계층을 설계하지 않는다. 기존 문서에서 execution ownership/lease라 표시된 개념은 중복 작업 방지와 처리 만료를 위한 내부 제어로 해석한다.

| ID | 사실 | 이번 처리 판정 | 사용자 결정 |
|---|---|---|---|
| D-C01 | 구 공통 업무 계약은 W02 빈 집합 완료를 언급, OpenAPI V17.5 W02 requests.targets minItems=1 | **공개 API 우선, 빈 요청 거절**. 구 연산 추적 문구는 후속 동기화 대상 | **불필요** (정본 우선순위 적용) |
| D-C02 | 구 문서는 202 `work_ref`, 최신 공개 OpenAPI는 `work_id` | 내부 REQUEST identity와 공개 wire를 분리, HTTP는 `work_id` | **불필요** |
| D-C03 | **사용자 결정: 최초 시도 + 재시도 최대 1회(총 최대 2회)** | 외부 변경이 발생하지 않았다는 독립적 증거, 동일 승인 범위·최신 기준·잠금 재검증을 만족할 때만 두 번째 시도. 결과 unknown/변경 가능성 불명/최초 confirmed 시 재시도 금지. 기존 DB 목표당 1회 제약과 불일치 시 DDL·registry 정합 변경을 **적용 전 별도 검증** | **정책 결정 완료**. DB/구현 반영은 미완료·기존 제약 우회 금지 |
| D-C04 | 코드 변환 후보 및 플랫폼 seed는 플랫폼별 실제 동작 검증이 불완전 | 후보/기준/실행 가능을 분리하여 HOLD, 미확정 지원을 성공으로 표시하지 않음 | **당장 불필요**; 추가 실측·구현 근거로 해결 |
| D-C05 | S06/S07은 정본에 있으나 자동 모니터링 활성화 정책과 배포 release gate 별개 | 기존 활성화 제한 유지. 상세 설계가 자동 실행 권한을 부여하지 않음 | **현재 불필요**; 운영 활성화 결정 시 별도 승인 |

**이번 차수 판정:** 대행 업무 7개 항목의 **의미적 책임·주요 순서 확정**, 레슨 변환/역변환·레퍼런스 수정·AI/오류 대응의 **계약 연결 완료**. 실제 field-level 매핑·각 플랫폼 독립 관측/동시성·142개 예외 분기·구현 시험은 계속 미검증이다. 정본 우선순위로 해소 가능한 불일치를 이유로 새 사용자 정책 결정을 요청하지 않는다.

## 5B. 대행 업무의 내부 인터페이스 상세 계약 (2026-12-24)

**판정 범례:** [C] 기존 공개/영속 계약으로 확정 · [D] 기존 계약을 7개 모듈 처리에 배치한 논리 상세화 · [V] 코드/실측/DDL 검증 전까지 실행 가능 판정 보류. 아래 이름은 **역할 표기**이며 새 HTTP 엔드포인트·신규 테이블·독립 서비스 또는 함수 개수 강제가 아니다.

### 5B.1 API와 소유 모듈 사이 요청·반환 연결

| ID · 공개 입출력 [C] | 대행 업무 내부 입력 [D] | 처리 결과·다음 연결 [D] | 실패/불명 관문 |
|---|---|---|---|
| W01 POST /preparations · operation CREATE/UPDATE/DELETE, targets: Target[] (min 1) → 200 Preparation | 계정 검증 문맥, 소유 레슨 latest/materials/applied, 목적별 플랫폼 지원·레퍼런스 고정본, 파일 검증 메타 | 대상별 inputs/missing/errors/effects/changes/executable; 실행 가능 목표 존재 시에만 preparation_id 영속 → W03 승인 근거 | 필수 입력·변환·자료·incident 미확정 목표는 실행 불가. 다른 목표의 검토 결과는 유지 |
| W02 POST /external-targets/observe · targets(platform_id, lesson_id?)[] (min 1) → 202 work_id | account, 정확한 탐색 범위, 플랫폼 READ 지원, 이미 연결된 레슨/외부 대상 맥락(있는 경우) | 영속 접수→조회→목표별 ReadResult/ReadItem → W04. 미연결 URL은 I01 후보 | READ unknown은 기존 confirmed 관측 삭제 금지. 구 문서의 빈 집합 허용 문구는 공개 계약과 불일치하며 사용 금지 |
| W03 POST /executions · preparation_id + targets: Target[] (min 1) → 202 work_id | W01 준비 RESPONSE ID, 동일 사용자·승인 목표 집합, 고정 변환·파일/레퍼런스/영향 근거, 현재 계정·레슨/대상 상태 | 기존 동일 수락 재사용 또는 신규 REQUEST/RESPONSE/대표 TASK 원자 확정→대상별 실행 및 외부 효과 확인→반영 및 W04 | 승인/현재 대상 충돌, 만료, 소유권 불명은 새 외부 효과 금지; 기존 claim 효과 불명은 증거 회수만 |
| W04 GET /works/{work_id} → 200 Work oneOf | owner, REQUEST/대표 TASK/END/목표별 결과, 아직 유효한 연결 대기/처리 상태 | ended 우선, interaction_required/ running/accepted 파생. 필요한 경우만 한정 Viewer 연결 권한 투영 | GET은 수락·재개·S04 복구를 실행하지 않음. 유효 기록 불일치면 503, 임의 성공 표시 금지 |
| I01 POST /imports · source work_id + targets(platform_id,url,lesson_id nullable)[] (min 1) → 202 new/existing work_id | 완료된 소유 READ 결과와 정확 미연결 URL, 목적지 레슨 존재/충돌 여부, 외부 상세 조회 기준 | 기존 수락 확인 또는 원자 신규 접수→외부 상세 읽기→명시 역변환→레슨 저장+목표 END 원자 확정→W04 | 출처 evidence 부족/링크 충돌/역변환 불충분 시 저장·신규 외부 쓰기 없음 |

공통 입출력 구조는 **public DTO와 internal evidence를 분리**한다. HTTP는 OpenAPI V17.5의 정확한 필드만 반환한다. 내부 처리에는 DB에서 확인한 owner, reference generation/digest, 승인 기준, 목표 순서와 이미 기록된 TASK/END 참조, 증거 및 처리 기한을 전달할 수 있지만, 공개 스키마에 이를 임의로 추가하지 않는다. 인증 credential 원문은 모듈 간 전달하지 않는다.

### 5B.2 실행·결과 기록의 소유권과 상태 변화

| 경계 | 처리 책임/입력 → 출력 | 상태 변화와 안전 조건 |
|---|---|---|
| 준비 | 대행 업무가 레슨·플랫폼·파일의 소유 범위 읽기 → Preparation 후보 | 실행 가능 대상이 있을 때만 준비 RESPONSE 영속. Preparation이 외부 등록 완료를 뜻하지 않음 |
| 수락 | 대행 업무가 승인·동일 수락 확인 → REQUEST/RESPONSE/대표 TASK + 고정 목표 | 동일 DB 트랜잭션 커밋 확인 전 202 또는 외부 dispatch 불가; 커밋 불명은 기존 사실 재조회 |
| 목표 실행 | 대행 업무가 목표 TASK·처리 상태/잠금 확보 → 외부 연동에 한정된 명령/관측 요청 | 동일 외부 계정·플랫폼·정확 대상의 변경 직렬화; CREATE는 레슨·플랫폼 범위 충돌 판정. 브라우저 worker는 DB 직접 쓰지 않음 |
| 변경 직전 | 외부 연동 read-only 현재 관측 → 대행 업무의 승인 효과 비교 결과 | 예상치 못한 현재 대상 변경이나 판단 불명이면 새 효과 차단. 최초 autosave도 효과가 될 수 있으므로 **첫 효과 가능 동작 이전**에 검사 |
| 변경 시도 | 대행 업무가 요청/목표/시도번호에 연결된 claim TASK 영속 → 외부 연동 단 한 번의 승인 효과 | claim 커밋/중복이 불명하면 외부 전송 불가. 각 시도의 END는 confirmed/failed/not_reached/unknown 증거와 연결 |
| 효과 확정 | 외부 연동의 독립 후속 관측 → 대행 업무의 external_effect 판정 | 명령 반환 자체를 confirmed로 취급 금지. not_reached는 효과 가능 동작 미도달 증거; failed는 효과 불발 증거; unknown은 재쓰기 금지 |
| 레슨 반영 | 확인된 외부 결과 + 레슨 관리의 snapshot/파일 검증 → applied/materials 변경 및 해당 목표 END | 한 DB 트랜잭션으로 원자 확정. 외부 효과 confirmed이나 내부 반영 실패는 두 결과를 분리해 보존하고 외부 재쓰기 금지 |
| 종료 | 대행 업무가 전체 목표 END, claim END, 정리 의무/진행 중 작업 유무 확인 → 대표 END | 누락 목표·진행 중 변경·불명 DB 기록을 완료로 간주하지 않음. W04는 대표 END가 유효할 때만 ended |
| 복구 | S04가 수락·claim·goal END 및 결과 증거 재조회 → 내부 기록/레슨 반영 보완 | 외부 재전송 없이 *확정된* 누락 내부 상태만 복구. 기확정 END는 불변. 자원 정리는 S03 소유자, 알림은 S05 |

**권한 모델 단순화:** '실행권'을 별도 발급/저장/회수 객체로 설계하지 않는다. 기존 사용자 승인·계정/대상 소유권·처리 중 잠금·deadline 및 업무 기록으로 충분하다. 오래된 문서의 execution ownership/lease는 **현재 작업을 어느 프로세스가 처리하는가와 만료/중복 제어에 필요한 내부 상태**로 해석한다. 별도 모듈이 아님.

### 5B.3 최초 + 1회 재시도: 승인된 정책과 현재 물리 제약 분리

- **정책 [C]:** 대상별 외부 변경 시도는 최초 1회, **추가 재시도는 최대 1회**로 총 2회까지. 재시도 전 첫 시도로 **외부 변경이 발생하지 않았음**을 관측/기록으로 입증하고 동일 승인 범위·현재 reference·목표·계정/소유권·중복 방지 조건을 다시 확인해야 한다.
- **금지 [C]:** 첫 시도가 confirmed이거나 효과가 unknown, 단순 timeout, worker 유실, claim/commit 불명인 경우 추가 외부 전송 금지. 동일 승인에서 승인 내용을 바꾸는 후보/레퍼런스 변경도 자동 전송 금지.
- **물리 제약 [V]:** 현 corrected DB V12 \`uq_external_claim_goal\`은 \`record_refs[1], data.goal_index\`로 고유성을 검사하여 **목표별 실행 claim 두 개를 그대로 저장하는 방식을 허용하지 않는다**. 데이터 \`attempt\`를 별도 컬럼 없이 1 또는 2로 저장하고 조건부 unique index·값 범위를 적용하는 안은 이전 제안이 있으나, **DDL/registry/동시성/기존 레코드 호환 검증 전 코드에서 두 번째 시도를 구현하지 않는다**.
- **설계 결과:** 중복 방지 목적의 새 권한 모듈·별도 실행권·새 테이블을 만들지 않는다. 기존 Operations에 요청/목표/시도 관계를 보존하는 최소 제약 변경만 별도 검증하고 반영한다. 현재 구현을 정책상 총 2회 실행 가능하다고 표시하지 않는다.

### 5B.4 레슨 변환·레퍼런스의 구현 일치성 판정

| 경계 | 실제 코드/소스 관측 | 상세 설계 판정 |
|---|---|---|
| W01 code-first | \`backend/app/services/preparation/engine.py\`에 규칙/결과/상태/HOLD 및 AI 후보 검증 엔진 존재; \`platform_rules.py\`의 초기 결정적 필드 매핑은 **candidate**, 실제 실행 지원을 보장하지 않음 | [D] W01 승인 전 전체 플랫폼 필수 입력·조건부 필드의 정확 reference/locator/type 검사 책임은 대행 업무. [V] 모든 규칙 채택·실제 실행 검증 전에는 executable 확정 금지 |
| I01 역변환 | \`backend/app/services/import_projection.py\`는 제한적 deterministic 변환 경계이며 원본 주석상 전체 production mapping 미채택 | [D] 외부 관측 필드→역방향 명시 맵→Content/Materials 계약 검증. [V] title/description 외 전체 플랫폼 역맵은 이미 구현됐다고 볼 수 없음 |
| 플랫폼별 reference | \`05-conversion-reference-source-review.json\`은 7개 규칙 후보와 6개 seed 출처를 구분하며 taling seed는 해당 검토에서 없음 | [V] seed 존재 ≠ 실제 사이트 동작 입증. 의미, locator, 조건/입력, 결과 관측의 연결 검증 전 플랫폼 전체 성공 판정 불가 |
| AI 후보 | 기존 AI Runtime A2(허용 범위·한도·검증), S01 구조 후보, 필요한 오류 보조는 모두 호출 모듈의 판단·검증 대상 | [C] AI가 DB/브라우저/외부 효과를 직접 실행하지 않는다. [V] 구 모델 호출/사용량 실험이 실제 플랫폼 필드 검증을 대체하지 않음 |
| 구조 변경 | S01/S02의 read-only 구조 관측, 검증된 신규 reference generation, 동일 범위 incident | [D] 플랫폼 관리가 자신의 Operations 사건과 기준 업데이트 책임. 새 버전만으로 기존 업무 자동 실행·사건 자동 해제 금지 |

### 5B.5 다음 검증 항목 (사용자 결정 불필요)

1. W03의 승인 basis→external pre-effect 관측→claim TASK→post-effect 관측→레슨 applied + goal END를 **실제 record_refs와 DDL 제약에 맞춰** 필드/원자성 검증.
2. 총 2회 시도 정책을 지원하는 최소 DB 제약 변경안의 기존 레코드·동시성·미확정 효과 차단 시험 설계. **실제 DB 변경은 별도 검증 후**.
3. W01 정방향 플랫폼별 규칙 및 I01 역변환의 정확한 \`lesson_path\`→\`field_id\`→reference \`INPUT\`/observed field 대조. 플랫폼/필드별 verified·blocked·missing 표시.
4. S01/S02의 같은 scope/version/digest 사건 기록과 W01/W03 실행 전 gate 연결을 field-level로 확인.
5. 원본 142개 분기의 책임 모듈, 적용 오류 정책, AI 후보 허용 여부, 종료 증거를 1:1로 비교.

## 5C. Operations·원자성·조건부 두 번째 시도: DB 및 실제 코드 교차 검증 (2026-12-24)

**검증 결과:** 기록의 **현재 1회 시도 계약은 DB/코드에서 확인**, 사용자 결정인 **최대 2회 시도는 설계상 허용하되 구현/DB 변경 전까지 미지원**. 이 절은 5B에서 확정한 7개 모듈의 책임을 변경하지 않으며 새 실행권·별도 기록 모듈·새 테이블을 도입하지 않는다.

### 5C.1 원본 증거와 사실 판정

| 검증 대상 | 확인 근거 | 현재 사실 / 판정 |
|---|---|---|
| Operations 물리 필드 | \`docs/design/api/db-v12-schema-corrected.sql\` | \`id, account_id, version, type, action, record_refs, data, created_at\`의 **8개 필드**, 행 UPDATE/DELETE 불가. 시도 횟수 전용 컬럼 없음 |
| REQUEST/RESPONSE/대표 TASK | \`OPERATIONS-SEQUENCE-CONTRACT-V03.md\` §§수락·closure | 수락을 같은 트랜잭션에서 확정하고 실행하는 계약. \`work_id\`는 REQUEST ID, \`preparation_id\`는 W01 RESPONSE ID |
| 시도 claim | DDL \`uq_external_claim_goal\`; \`services/change_work.py\`·\`services/operations/writer.py\` | claim은 \`record_refs[1]=REQUEST ID, data.goal_index, data.execution_claim=true\`로 고유. 현 unique index는 같은 REQUEST/goal의 두 번째 claim **거절** |
| END 불변성 | DDL \`uq_operations_end_task\`, \`immutable_operations\` | **TASK별 END 하나만**. 첫 시도 END와 목표 END는 서로 다른 TASK를 참조해야 하며 이미 확정된 목표 END를 변경할 수 없음 |
| 실제 실행·복구 | \`services/change_work.py\`, \`services/work_recovery.py\` | 변경 코드에서 claim이 하나보다 많으면 불일치로 막고 기존 claim을 재사용/조회한다. 복구도 goal별 claim이 단일하다고 가정. **2회 구현에는 reader·writer·복구 모두 변경 필요** |
| 업무별 결과 투영 | OpenAPI V17.5 \`Work/WriteResult\`, Operations V03 | 공개 W04 결과는 목표당 단일 \`WriteResult\`; **내부 시도 1회/2회를 공개 응답 필드로 추가하지 않음** |

### 5C.2 목표별 상태 및 종료 판단

\`\`\`mermaid
flowchart TD
  A[accepted goal TASK 확정] --> B{시도 1 TASK claim 영속 확정?}
  B -->|아니오·불명| HOLD[신규 외부 전송 차단·기록 재조회]
  B -->|예| C[승인된 외부 효과 1회]
  C --> D[독립 관측·시도 1 END]
  D -->|confirmed| DONE[레슨 반영 및 목표 END 원자 확정]
  D -->|unknown| UNKNOWN[효과 불명: 재전송 금지]
  D -->|미발생 입증| E{조건부 재시도 허용?}
  E -->|아니오| FINAL[근거 있는 목표 END]
  E -->|예| F[최신 승인·reference·잠금·기간 재검증]
  F -->|불일치| FINAL
  F -->|일치| G[시도 2 claim TASK 영속 확정]
  G -->|확정| H[외부 효과 최대 1회 추가]
  G -->|불명| HOLD
  H --> I[독립 관측·시도 2 END]
  I -->|confirmed| DONE
  I -->|미발생 확인 또는 불명| FINAL2[목표 END 또는 UNKNOWN]
  DONE --> R[목표/대표 END 검증 및 W04]
  FINAL --> R
  FINAL2 --> R
  UNKNOWN --> R
\`\`\`

- **시도 END**: 각각의 claim TASK에 결합하는 영속 결과다. 첫 시도에서 효과가 미발생으로 확정되어도 정책상 두 번째 시도가 가능하면 **목표 END를 아직 쓰지 않는다**.
- **목표 END**: 목표에 더 이상 외부 변경 시도를 수행하지 않을 때 확정한다. confirmed 효과와 applied 변경이 있다면 같은 DB transaction에서 레슨 반영 및 목표 END를 묶는다. 미실행·실패·불명도 증거와 함께 목표를 종료하되 미해결 claim 또는 active writer를 성공/완료로 위장하지 않는다.
- **대표 END**: 목표의 정확한 결과 하나씩과 모든 claim END, 작업 진행·정리 의무 조건을 확인한 뒤 기록한다. W04는 대표 END 우선, 아직 미종료면 유효 상태만 파생한다.
- **불명과 재시도**: timeout·lost worker·DB commit unknown은 ‘변경 없음’의 증거가 아니다. 첫 claim/END의 기록 불명이나 외부 변화 여부가 불명확하면 추가 전송하지 않는다. 단지 *failed*라는 문자값만으로 재시도 허가하지 않고 **외부 효과 미발생의 독립 증거**가 필요하다.

### 5C.3 최소 물리 변경 후보 (아직 DDL 적용 금지)

**선호안:** 기존 Operations의 \`data.attempt\`에 **1 또는 2**를 명시하고, 과거 claim의 누락 attempt는 **1로 해석**한다. 데이터 타입은 숫자형 정수이며 모든 해당 claim은 반드시 1/2 중 하나로 평가되어야 한다.

- 기존 \`uq_external_claim_goal\`의 고유 키를 논리상 \`(record_refs[1], goal_index, normalized_attempt)\`로 확장한다. \`normalized_attempt = COALESCE(data.attempt,1)\`는 **누락만 기본 1**로 보정하며 null/문자/소수/0/3/음수는 CHECK/신뢰 writer에서 거절해야 한다. SQL에서 \`->>\` 문자열 변환은 CHECK의 JSON type 확인 없이 캐스팅하지 않는다.
- 같은 REQUEST + goal_index + attempt에 대한 중복 삽입은 유니크 제약으로 반드시 막는다. 이것은 **같은 외부 목표에 대한 별도 작업 충돌 제어**를 대신하지 않으므로 원래 계정/정확 외부 대상 잠금은 유지한다.
- **2번 시도 허가**는 SQL CHECK만으로 증명되지 않는다. 1번 claim TASK/END의 일관성, 진짜 외부 효과 미발생 증거, 동일 승인, 만료/owner/reference/incident, 잠금·현재 작업자 상태를 한 트랜잭션 안에서 재검증하고 claim 2를 insert해야 한다. 그 이후에만 효과 가능 명령을 시작한다.
- \`uq_operations_end_task\` 및 Operations 불변 트리거는 유지한다. 2번 시도를 위해 1번 기록을 수정하거나 END를 삭제하지 않는다.
- **이행 범위:** corrected DB V12 수정안과 이전 데이터 호환성 시험, Operations registry/semantic writer·claim reader, W03·W04·S04·동시성/복구 시험을 **함께** 변경해야 한다. 새 테이블·새 외부 API·새 권한 객체가 필요하다는 근거는 없다.

**원자성 검증 사례 (설계 시험 기준)**

| 사례 | 필수 기대 결과 |
|---|---|
| 1번 시도 confirmed | 레슨 반영+목표 END, claim 2 거절 |
| 1번 시도 미발생 입증·동일 기준 | claim 2 하나만 허용, 최초 claim/END 유지, 목표 END는 마지막에 확정 |
| 1번 시도 unknown 또는 claim commit 불명 | claim 2 생성·외부 전송 금지; S04 증거 확인 |
| 동시에 두 작업자가 2번 시도 요구 | 같은 목표의 두 번째 claim 정확히 하나, 다른 작업자는 기존 기록 조회·차단 |
| 1번 시도 종료 후 승인/레퍼런스/계정 변경 | 재시도 전 관문에서 차단·필요 시 재승인 |
| 2번 시도 실패·불명 | 3번 시도 금지, 정확 증거의 최종 목표 END |
| claim 2 저장 직후 프로세스 종료 | 외부 전송 재생 금지; 효과 여부 증거 회수·불명 보존 |
| 외부 confirmed 후 레슨 저장 실패 | 외부 효과는 보존, S04 내부 반영만 복구; 재시도 불가 |
| 첫 시도 목표 END 이미 확정 | 같은 목표/승인 하에 새로운 claim 불가; 기존 END 불변 |
| old data에 attempt 없음 | attempt 1로만 인식; 기존 유니크/END 관계 위반 없이 조회 |
| attempt=0/3/null/문자/소수 | DB 또는 신뢰 writer에서 거절, 두 번째 시도 우회 불가 |

### 5C.4 불일치 및 후속 작업 경계

1. **정본 API 유지:** 공개 W02/W03/I01은 202 \`work_id\`, W04 \`Work\`는 현재 스키마 사용. legacy 문서의 \`work_ref\`/빈 W02 대상 설명은 새 공개 계약으로 사용하지 않는다.
2. **현재 실제 구현은 시도 1회:** \`change_work.py\`와 \`work_recovery.py\`는 단일 claim이라는 전제이므로 설계만 2회로 확정했다고 운영 가능을 선언할 수 없다.
3. **최소 수정 기준:** (i) 기존 accepted REQUEST와 목표 TASK 소유권, (ii) 시도별 claim/END, (iii) 레슨 반영과 최종 목표 END의 원자성, (iv) 대표 END 완전성, (v) 독립 관측·원본 필드 보존을 검증한 뒤 변경 적용한다.
4. **기타 기능 연결:** W01 변환·S01/S02 레퍼런스 후보·AI 보조는 **새로운 외부 변경 시도 허가를 발급하지 않는다**. 검증된 후보라도 승인 범위나 현 대상 효과가 바뀌면 기존 승인으로 쓰기 금지.

**본 절의 판정:** 논리적 시도 1→최대 2 처리와 Operations 변화 지점까지는 확정 가능. DB amendment의 구체 SQL, 실제 동시성 시험, 구현 반영은 미완료. **사용자에게 새로운 선택을 요구할 사항은 없으며**, 기존 재시도 1회 추가 결정에 부합하는 최소 변경 방향으로 검증을 진행한다.

## 5D. 대행 업무 상세 설계 종료 기준 및 구현 인계 계약 (2026-12-24)

### 검증 판정
- **설계상 확정:** W01~W04/I01 공개 흐름, 작업/목표/시도 구분, 승인 효과 직전 검증, 외부 독립 관측, 레슨 반영과 종료의 DB 원자 경계, 최대 재시도 1회, 실패·불명 복구 원칙.
- **설계 보완 완료:** 기존 \`work_status._effect_claims\`, \`change_work.evidence/admit\`, \`work_recovery._reconcile\` 및 Operations unique index가 **목표당 한 claim**을 가정한다는 구조 충돌 확인. 수정 대상과 필수 불변식은 아래와 같다.
- **남은 설계 검증:** 실제 플랫폼 독립 결과 확인의 가용성, 승인 기반의 목표별 변환/레퍼런스 필드 검증, 원본 분기별 예외 계약 확인. 이를 대행 업무 **실행 경계**와 연결할 수는 있으나 플랫폼 검증이 끝나지 않은 목표는 실행 가능으로 판정하지 않는다.
- **구현/시험 미완료:** DB amendment·writers/readers·W03/W04/S04 코드 수정, 실제 PostgreSQL 17 동시성/중단 시험, end-to-end 브라우저 시험. **논리 상세 설계 완료와 실제 기능 완료는 서로 다른 판정**이다.

### 시도 컬렉션과 종료 규칙

| 입력 사실 | 읽기/판정 | 다음 안전 동작 |
|---|---|---|
| 해당 요청/목표에 claim 없음 | 목표 TASK만 존재하거나 미생성 | 승인·동시성/기한 관문 충족 시 최초 claim 1개만 생성 |
| attempt=1 claim만 존재, END 없음 | 외부 전송 여부가 미확정. 최초 시도가 진행 중일 수도 있음 | 추가 claim 금지. 실행 프로세스 상태·기존 전송 기록·허용된 외부 읽기 근거 회수 |
| attempt=1 END 확인, 효과 confirmed | 최초 변경이 이미 확인됨 | 추가 claim 금지. 기존 결과의 레슨 반영·목표 END 원자 완료 또는 내부 복구 |
| attempt=1 END 확인, 효과 unknown | 변경 발생 여부 불명 | 추가 claim 금지. 안전 중단·불명 목표 END·필요 시 S04 읽기 증거 회수 |
| attempt=1 END 확인, 효과 failed/not_reached | 상태 문자열만으로는 재시도 불충분. **독립 증거상 외부 변경 미발생** 확인 필요 | 최신 승인/기준/정확 대상/기한/잠금 관문 모두 통과하면 attempt=2 claim 영속 확정 |
| attempt=1 END 확인, 미발생 입증이 불충분 | 재시도 자격 미확정 | 재전송 없이 보수적 종료·불명 근거 보존. 임의로 not_reached를 만들어 재시도하지 않음 |
| attempt=2 claim 존재, END 없음 | 두 번째 시도 진행/불명 | 제3 시도 금지. 기존 claim 증거 회수만 |
| attempt=2 END 존재 | 최종 효과/내부 반영 상태 결정 | 목표 END 하나만 최종 확정. 두 END를 임의로 합치거나 이전 시도 기록을 변경하지 않음 |
| 목표 END가 이미 존재 | 목표 종료 불변 | 새 claim 모두 거절. 부족한 내부 기록은 별도의 S04 복구 기록으로만 보완 |
| 대표 END 존재 | 전체 업무 종료 불변 | W04는 기존 종료 투영. 새 수락/효과를 암묵적으로 시작하지 않음 |

**규칙:** 한 목표에 여러 claim이 있을 때 실행에 사용할 claim은 **가장 최근 번호이면서 유일하고 정당화된** 영속 기록 하나이며, 진실을 구성할 때는 최초~최종 모든 시도/END를 대조한다. 누락/중복/불연속 번호, claim 간 owner·REQUEST·goal_index·reference/approval 연결 불일치, END 누락·모순, 완료 목표에 새 claim이 있으면 정상 투영하지 않고 복구/503로 분기한다. 단순히 마지막 claim만 보고 과거 external_effect를 덮어쓰지 않는다.

### 코드 단위 수정 경계 (물리 파일 수 강제 아님)

| 기존 코드 | 필요 변경과 검증 관문 | 유지할 불변식 |
|---|---|---|
| \`db-v12-schema-corrected.sql\` | claim goal unique를 \`(accepted_request_id, goal_index, normalized_attempt)\`로; attempt JSON 정확히 1·2, 누락만 1로 간주; NULL·문자·0·3·소수 거부. 배포 시 기존/신규 제약 교체의 원자성 보장 | 동일 요청·목표·시도 중복 방지, 기존 record_refs/END 불변, 테이블/컬럼 증가 없음 |
| \`operations/writer.py\` | claim 삽입 전에 attempt 허용값·goal/owner·기존 시도 END·미발생 증거·처리 상태 확인, 두 번째 claim 안전 추가 | 외부 효과 전에 DB claim 커밋 확인, 커밋 불명 전송 금지 |
| \`change_work.py\` | 단일 claim 조회를 attempt별 정렬/검증으로 교체. attempt 1 미발생 종료→attempt 2 조건부 생성/실행. 각 시도 END와 최종 목표 END의 타이밍 구분 | 승인 변경/만료·기준 교체·동시 실행은 기존 관문; 자동 승인 확대 금지 |
| \`work_status.py\` | \`_effect_claims\` 목표→claim 1개 사전을 목표→검증된 시도열로 교체, 최종 END/레슨 버전 투영 검증 보완 | Work 공개 응답 필드는 변경하지 않음. 불완전 결과를 ended로 투영 금지 |
| \`work_recovery.py\` | 시도별 END 누락·완료, worker 상실, 기한 초과, 1회 미발생/2회 미확정 등 각각을 구분해 안전 종료. 완료된 첫 시도 END를 이상으로 무조건 판정하지 않음 | S04는 외부 쓰기 재실행이 아니라 증거 회수/기록 정합 복구; 새로운 시도는 정상 W03 처리 조건을 만족할 때만 |
| \`Operations\` repository/읽기 계층 | 목표·시도별 정렬 조회, unique 충돌 후 read-back, legacy attempt 누락 해석, 잘못된 record_refs 탐지 | 타 계정/다른 승인 claim 혼입 금지 |
| 관련 테스트 | 동일 claim 중복 경쟁, 2회 이상 방지, 중단 시점별 불명 처리, legacy 조회/복구, 적용본+END 원자성, 202 수락 후 복구 | 한쪽 쓰기/상태 이상으로 외부 효과를 다시 시도하지 않음 |

### 재시도 승인 범위를 유지하는 검증 조건

1. 최초 시도 **END가 확정**되어 있으며 외부 변경이 실제로 없었다는 증거가 있다. \`failed\`/ \`not_reached\`라는 라벨은 단독 증거가 아니다.
2. 재시도에서 변경할 **목적·외부 계정·정확 URL/대상·레슨 버전 및 승인된 필드/효과**가 기존 승인 범위를 벗어나지 않는다. 구조 변경 후보가 실행 계획/효과를 바꾸면 재승인 전 중단한다.
3. 계정·레슨 활성, 파일 pin, current reference/incident, deadline, 다른 업무와의 정확 대상 충돌을 실행 직전에 다시 확인한다.
4. attempt=2 insert가 영속 커밋된 사실을 확인한 후에만 외부 효과 가능 동작에 진입한다. 저장/조회 모순은 재시도하지 않는다.
5. 두 번째 효과 이후 독립 관측으로 결과를 분류하며, 다시 실패해도 세 번째 변경은 없다.

### 종료 체크리스트

| 문턱 | 상태 | 근거/조건 |
|---|---|---|
| 기존 API·상태·승인 흐름 재사용 | **설계 충족** | W01~W04/I01 공개 입출력과 S04 흐름 재사용 |
| 7개 모듈 책임·내부 I/O·원자 경계 | **설계 충족** | §5A~5D. Operations는 모듈 공통 기록, 별도 실행권 없음 |
| 사용자 합의한 조건부 재시도 최대 1회 | **논리 설계 충족** | §5C~5D. DDL 및 reader/writer 구현 아직 미반영 |
| 실제 7개 플랫폼 변환·필드·자료 연결 | **검증 미완료** | 레슨 변환과 플랫폼 reference 상세 설계·실측 검증에 의존 |
| 실제 외부 등록/수정/삭제 결과 확인 | **검증 미완료** | 각 플랫폼의 독립 결과 URL·계정/대상 재관측 근거 필요 |
| 실제 DB 동시성/장애·브라우저 테스트 | **구현 검증 미완료** | 실물 DB 변경 및 시험 후 판정 가능 |

**결론:** 대행 업무 **공통 논리 상세 설계의 처리 구조/입출력/원자성/재시도 원칙은 완료 후보로 정리**했다. 단, 플랫폼별 변환·레퍼런스와 외부 결과 증거 검증이 남아 있어 **대행 업무 전체 상세 설계·실제 구현을 최종 완료라고 판정하지 않는다**. 이후 재설계가 필요한 경우는 기존 계약과 구체적인 충돌이 검증될 때뿐이다.

## 5E. 레슨 변환·역변환 상세 설계: 7개 플랫폼 소스·코드 대조 (2026-12-24)

**적용 범위:** W01 CREATE/UPDATE의 정방향 데이터 변환, W03 실행 직전 적용 검증, I01 외부 상세→레슨 역변환. DELETE는 필드 변환 대신 정확한 대상·영향·자료 정리 확인이다. 기존 OpenAPI V17.5 / corrected DB V12 / Operations V03 / 레퍼런스 세대 및 승인 정책을 바꾸지 않는다.

**판정 기준:** [정본] 기존 사용자/API/DB 계약; [설계] 이를 구현 경계에 구체화한 규칙; [확인] 저장소 코드·seed 정적 일치; [보류] 현장 실측·정확 schema/type·전체 매핑·실행 확인이 없어 승인 실행 근거로 사용 불가.

### 5E.1 변환 입력·출력·단계별 데이터 계약

| 단계 | 입력 (소유자) | 처리 및 결과 (소유자) | 승인/차단 조건 |
|---|---|---|---|
| 소유·출처 확정 | account_id·lesson_id, 최신 레슨 \`latest\`·materials, UPDATE 정확 플랫폼 그룹의 \`applied\`; CREATE/UPDATE purpose, target_url, 고정 platform/reference row/version/digest, 지원 사실 | 레슨·파일·플랫폼 관리가 **검증된 스냅샷** 제공. 대행 업무가 \`ConversionRequest\` 구성 | draft를 자동으로 latest로 승격하지 않음. 삭제된 레슨·다른 계정/목표·미고정 reference면 거절 |
| 전체 필드 범위 결정 | 해당 operation에 실제 도달하는 플랫폼 화면·조건부 분기·INPUT·action·observed locator·사용자 입력 필요성 | 대행 업무 변환이 대상별 **필드 전수 목록과 각 필드 처리 책임** 도출 | 미포함 화면/입력은 '없다'가 아니라 HOLD. **실제 효과 가능한 모든 경로**를 전수 분류하지 않고 READY_FOR_APPROVAL 금지 |
| 정방향 규칙 | lesson JSON pointer/배열, 타입·범위, platform INPUT(page_url, fixed/pattern locator), required/when/choices, 소재 증거 | CODE 복사/조합/정규화/가격·시간·범주 규칙을 먼저 적용. 결과는 field_id·binding·value/value_type·provenance·constraint 결과 및 unresolved | source pointer 무효, required 누락, 조건부·복합/선택지 의미 불명, reference 불일치는 필드 HOLD/NOT_READY |
| USER/AI 입력 | 코드가 해결하지 못한 항목과 R04 규칙에 명시된 \`USER\`/\`AI_ASSIST\` 분류 | 사용자 선택은 별도 확인값, AI는 최소 마스킹 입력→후보→독립 타입/근거/제약 검증 후 \`NEEDS_CONFIRM\` | AI를 새 매핑이나 임의 사실 생성자로 사용 금지. USER 값을 AI로 대체하거나 미검증 AI 후보를 READY로 승격 금지 |
| 파일·영상 | F01 grant 이후 실제 업로드 완료·검증된 S3 자료 identity/pin, lesson.materials target, 플랫폼 file/file[] 제한 | 파일 모듈 검증→레슨 자료 출처→대행 업무 변환의 타입/MIME/크기/개수/정확 입력 위치 후보 | grant만 있는 파일, 매핑·제약 불명 자료는 해당 목표 HOLD. 사진/영상 때문에 **전체 레슨**을 일괄 차단하지 말고 플랫폼·대상별 지원 여부로 판정 |
| 대상별 준비 | 변환 \`ConversionResult\` (\`run_status\`, \`readiness\`, \`items\`, \`unresolved\`, \`pins\`), 정확 대상 current/applied 비교 | W01은 검토 투영과 **실행 가능한 승인 계획**을 분리, field/effect/source/version/pins 동결, W01 RESPONSE에 안전 보존 | 실행 가능 목표 없으면 \`preparation_id\` 없음. \`PREVIEW_ONLY\`/\`NOT_READY\`를 W03 실행 가능으로 바꾸지 않음 |
| 실행 직전 | 승인된 PlanItem·reference digest·lesson/material pin·현재 외부 대상 읽기 | W03 기존 승인 재검증→첫 autosave를 포함한 효과 가능 동작 이전의 검증→사용자 승인 범위의 action만 실행 | \`latest\`/대상/incident/reference/계정/파일이 바뀌면 재승인 또는 중단; AI 재산출을 승인된 값처럼 취급 금지 |
| 역변환 (I01) | 소유 READ의 확인된 미연결 정확 URL, 새 상세 관측의 field state/value/evidence_ref, 현재 reference snapshot | 명시된 \`ObservedField → Content\` 역방향 규칙으로 후보 생성→Content/materials 검증→레슨 applied + 해당 목표 END 원자 저장 | 정방향 규칙의 수학적 역함수로 가정 금지; 미관측/unknown/증거 부족·링크 충돌/자료 미확정이면 저장 안 함 |

**각 필드 처리 결과의 최소 불변식 [설계]:** source-path 검증→reference/조건 분류→데이터 처리 주체(CODE/USER/AI_ASSIST/외부맥락/비적용)→가공 값+근거→플랫폼 제약→승인 가능한 효과 여부를 모두 추적한다. 새 필드 DB 테이블을 만들 필요는 없으며 기존 W01의 안전한 basis/검토 투영과 운영 기록을 활용한다. \`source quote\`는 개인정보·비밀·프롬프트 원문을 보관하지 않는다.

### 5E.2 플랫폼별 실제 정적 매핑 감사

**서로 다른 집계의 범위:** 기존 \`05-conversion-reference-source-review.json\`의 **199개**는 7개 플랫폼 후보 규칙 인벤토리(실행 채택 아님)이고, 아래 숫자는 현재 \`platform_rules.py\`의 **초기 규칙 35개 CODE + 13개 USER**가 현재 저장소의 **6개 seed reference INPUT 135개**와 \`page_url + locator_kind + locator\`로 정확 일치하는지 독립 비교한 결과다. 이 둘을 합쳐 실행 지원률로 해석하지 않는다.

| 플랫폼 | 원본 후보 규칙 (199개 인벤토리) | seed의 INPUT 동작 | 초기 CODE + USER 위치 일치 | 이 코드에서 아직 연결되지 않은 INPUT | 판정 |
|---|---:|---:|---:|---:|---|
| 크몽 | 60 | 54 | 5 + 0 = 5 | 49 | 부분 위치 연결. 조건부 패키지·파일·가격/복합 필드 누락 해소 전 실행 보류 |
| 숨고 | 20 | 11 | 8 + 0 = 8 | 3 | 부분 위치 연결. 필수성·실제 효과 확인 별도 |
| 프람피 | 52 | 32 | 10 + 0 = 10 | 22 | 부분 위치 연결. 분류·가격/시간·자료 조건 별도 |
| 뮬 | 13 | 11 | 4 + 0 = 4 | 7 | 게시글형 입력/자료·선택지 의미 및 실제 효과 검증 필요 |
| 힙합플레이야 | 15 | 17 | 2 + 11 = 13 | 4 | 사용자 입력 11개도 **자동 변환 완료가 아님**. 입력 타입 null/조건 확인 |
| 힙합LE | 9 | 10 | 6 + 2 = 8 | 2 | USER 2개 및 값 종류/조건 확인 필요 |
| 탈잉 | 30 | **이 코드에서 seed 없음** | 0 | 미집계 | 30개 후보만 존재하며 현재 코드·reference 고정 연결 근거 없음 |
| **합계 (seed 6개)** | **169** (나머지 탈잉 30) | **135** | **35 CODE + 13 USER = 48** | **87** | **정확 위치 일치에 불과하며 실제 READY 개수는 0으로 단정하거나 48로 단정할 수 없음** |

**정적 대조 근거:** \`product/lesson-registration-next/backend/app/services/preparation/platform_rules.py\`의 \`_CANDIDATES\` 35개 및 \`_USER_INPUTS\` 13개와 \`backend/app/adapters/platform_seed/references/*.json\` 6개를 대조했다. 초기 규칙 48개의 **위치 식별자는 일치**하지만, \`value_type\`, required/when, 가능한 값, 실제 화면 접근, 모든 조건부 효과, 외부 실행을 검증한 결과는 아니다. 예를 들어 seed INPUT 135개 중 **5개는 value_type=null**(뮬 1, 힙합플레이야 2, 힙합LE 2)로 확인되어, 선택지·입력 종류 및 \`value_type\` 불명 처리 검증이 필요하다.

**중요한 코드 경계 [확인]:** \`preparation/engine.py\`는 이미 매핑된 후보의 page/locator/타입을 reference에 대조하며, 누락 INPUT에 \`UNMAPPED_INPUT\` HOLD를 만든다. 그러나 그 검사는 **규칙이 가리킨 \`form_pages\` 내의 INPUT**에 한정된다. 승인된 외부 업무가 새 화면·조건부 화면에도 도달한다면 그 화면은 규칙 목록에서 누락되었을 수 있다. 따라서 [설계] W01/플랫폼 reference 경계에서 **목적별 실제 방문 가능·효과 가능한 화면의 도달성 범위**를 먼저 고정하고, 그 범위의 모든 필수/조건부 INPUT 및 효과 action을 분류한 뒤 READY를 허용한다. 단순히 현재 코드의 READY 반환만으로 전수 커버리지 입증은 불가하다.

### 5E.3 세부 변환 경계와 오류·AI 사용 범위

| 유형 | 코드 우선 결정 | AI/사용자 적용 기준 | 차단·확인 증거 |
|---|---|---|---|
| 복사·정규화·텍스트 조합 | 명시된 source path·문자열 길이·금지 문자·HTML 처리 | AI 불필요, 원문 의미 손실 시 사용자 확인 | 결과 field value, source pointer, constraint PASS |
| 가격·시간·횟수·범위 | 플랫폼 계산식과 내부 단위의 양방향 명세, 변환 단위/반올림/복합 가격 분리 | 계산식·정책 불명은 AI로 추정하지 않고 HOLD | 실제 가격 UI·규칙/필수성 확인, 단위/총액 검산 |
| 분류·선택지 | reference value_choices/실제 option value와 내부 범주 대응 | 의미 해석이 허용된 AI 작업이라면 후보, 코드가 실제 options·근거 일치 검증 | label과 실제 제출 value 분리·검증, 선택지 변경 시 STALE |
| 조건부·반복 입력 | \`when\`·\`requires\`·반복 인덱스·보조 화면을 명시해 조건 계산 | 런타임에서만 확인 가능한 조건은 효과 전 read-only 검사; 불명은 HOLD | 각 분기에 필요한 INPUT/가시성·필수성 증거 |
| 사진·영상·파일 | 실제 업로드 완료/pin, MIME·용량·개수·순서, 레슨 자료 target과 외부 입력 대응 | 플랫폼의 영상 URL/첨부 제한 등 근거 없는 자동 채움 금지 | 실제 파일 identity와 플랫폼별 허용 자료 형태 |
| 외부 계정/프로필 맥락 | 가입·인증·기존 프로필 등 레슨과 다른 정보로 분리 | 사용자 직접 입력 또는 이미 허가된 외부 읽기; 로그인 비밀 AI 전달 금지 | 사용자 확인과 플랫폼 계정 실제 재관측 |
| 정방향 미해결 | 기존 R04 분류의 CODE→USER 또는 허용된 A2 후보만 | AI 호출은 플랫폼 단위 제한·마스킹·스키마·grounding·사용자 확인 | \`UNRESOLVED\`, \`NEEDS_CONFIRM\`, \`PREVIEW_ONLY\`은 **실행 가능 근거 아님** |
| 역변환 증거 부족 | READ/상세 관측에서 field state/identity/evidence_ref 검증 | 미관측 값을 AI로 복원하지 않음 | \`ImportProjection=None\` 또는 I01 미도달·실패 사실 |

**I01 실제 코드 [확인]:** \`services/import_projection.py\`의 \`VerifiedDetailImportProjector\`는 reference version/digest와 정확 URL을 확인하고, **title 필수 + description 선택**인 검증된 ObservedField만 \`Content.lesson\`으로 변환한다. \`import_work.py\`는 변환 결과가 관측된 field와 일치하는지 확인한다. 이 조합은 **전체 레슨 필드·사진/영상·7개 플랫폼 역변환 완성**을 입증하지 않는다. 그 범위를 확장할 때도 필드별 **명시 역규칙과 부분/불명 상태**를 유지한다.

### 5E.4 기존 구조에 반영할 논리 인터페이스 (함수 수 강제 아님)

| 기능 책임 | 주 소유 모듈 | 입력 → 출력 | 실패 시 |
|---|---|---|---|
| 목적별 필드 범위 수집 | 플랫폼 ↔ 대행 업무 | 고정 reference + operation/실행 경로 → reachable INPUT/action/condition coverage | 증거 없는 경로는 HOLD, 승인 효과 금지 |
| 원본·파일 스냅샷 | 레슨·파일 | lesson latest/applied/materials, pin → 검증된 immutable 변환 입력 | 변경/누락/미검증이면 목적별 목표 HOLD |
| 플랫폼 입력 변환 | 대행 업무 | \`ConversionRequest\` + 채택된 규칙 → \`ConversionResult\` items/unresolved/readiness/pins | CODE·USER·AI candidate/UNKNOWN 구분 |
| AI 후보 검증 | 대행 업무 내부 런타임 호출 | 허용 task·마스킹 출처 → grounding된 후보/실패 | 후보 원문을 바로 PlanItem/외부 효과로 승격 금지 |
| 실행 계획 고정 | 대행 업무 | 전수 검증된 field items + exact reference/effect/current compare → W01 preparation basis | 미확정 field/effect는 executable 제외 |
| 외부 effect 실행 | 외부 연동 | W03 승인된 plan/자료와 실행 전 관측 → 시도 증거/독립 결과 | 오류·구조 변경은 기존 S02/S04, 승인 확대 금지 |
| 역방향 변환 | 대행 업무 (레슨 저장 책임은 레슨 모듈) | 정확 owner READ + verified external detail + reverse mapping → Content/material 후보 | 필드 unknown/충돌이면 저장/END success 금지 |

### 5E.5 변환 상세 설계 종료 관문

1. **7개 플랫폼 모두** 현 레퍼런스 세대·허용 화면·INPUT/READ/효과 action 범위를 확정하고 SOURCE/TRANSFORM/USER/EXTERNAL_CONTEXT/비적용으로 분류.
2. 필드마다 최신 레슨 source path, 타입·제약, 플랫폼 page/locator, required/when, 포맷·가격·시간·자료, 실제 제출값을 대조. 정확히 입증되지 않은 후보는 명시 HOLD.
3. \`READY_FOR_APPROVAL\`은 해당 목표의 **실제로 도달 가능한 필수·조건부 경로 전체**에서 미해결이 없고, 자료와 effect/관측 가능성이 확보된 경우에만 허용.
4. CREATE/UPDATE의 입력과 DELETE의 삭제 영향은 W01 승인 basis→W03 직전 비교까지 검증. 승인 내용 변경은 새 준비 필요.
5. I01은 verified observed field→명시 reverse Content/material 변환→유효한 저장+END까지 경로 검증. 읽기 실패·미확정은 새 레슨을 임의 생성하지 않음.
6. 타입/필수·조건·분류·자료·AI 한도/grounding·구조 변경·외부 쓰기 효과 불명에 대한 **경계 시험**을 설계하고 실제 코드·플랫폼 증거로 검증.

**이번 차수 판정:** 정방향·역방향 **공통 논리 인터페이스와 실패 차단 원칙은 상세화 완료**. 여섯 seed의 위치 매칭은 48/135, 나머지 87 미연결이며 탈잉 seed가 없다. **7개 플랫폼별 변환 상세 규칙·실행 가능성·실제 역변환 범위의 최종 설계/시험은 미완료**. 자동 등록을 무리하게 진행하기보다 기존 검증 게이트를 유지한다. 새 사용자 의사결정 없이 다음 차수에 플랫폼별 미연결 필드와 최소 필요 범위를 추적할 수 있다.

## 5F. 12월 23일 팀원 실화면 재검증 및 레퍼런스 16개 공백 판정 (2026-12-24)

**정본 범위 구분:** §5E의 48/135는 **구현용 초기 후보 규칙과 6개 seed INPUT 위치 일치 수**이며, 팀의 실제 조사된 필드 수나 누락 조사 수가 아니다. 조사 원천은 R03의 [7플랫폼 3종 레퍼런스](../../../R03/workspace/2026-12-14_R03_7platform_reference_3types/README.md) (입력 정의 181·전이 240, 실행 완료 승인 아님), R05 \`r05/platform-review-20261223\`의 현장 검증(크몽·뮬), R03 \`r03/task-075-deploy-review-20261223\`의 실사이트 관측(힙합플레이야·힙합LE), R02 PR #161 \`r02/platform-seed-review-20261223\`(숨고·프람피·탈잉, **미병합**)이다. 세 팀의 후보는 제품 DB·seed에 자동 채택된 정본이 아니다.

### 5F.1 16개 공백의 실제 변경 영향

R05의 \`docs/members/R05/workspace/platform-review-20261223/SCHEMA-GAPS.md\` G-01~G-16을 OpenAPI V17.5 \`DB_PlatformReference\`의 실제 \`pages/items/actions/requires/changes/effect\`와 대조했다. **기존 표현만으로 안전하게 실행 가능하다고 주장할 수 없는 것**과 **새 DB/API가 꼭 필요한 것**은 다르다.

| 공백 | 현행 V17.5로의 처리 가능성·부족한 의미 | 우선 책임/후속 | 공개 API·테이블 변경 필요? |
|---|---|---|---|
| G-01 크몽 초안 공개 URL 404 | 404를 삭제 확정으로 취급 금지; 초안 상태별 목록/편집 조회가 필요. \`pages\`에 URL을 추가해도 \`read_roles\`의 상태별 판별은 별도 | 외부 연동 읽기 역할/상태 분기 + 플랫폼 기준 | **아니오**, 내부 읽기 계약 변경 후보 |
| G-02 크몽 임시저장 시 유효성 검사 생략 | \`constraints\`는 필드 제약이지 동작별 submit/draft 강제 수준이 아님. W01 승인 가능한 완성 입력은 별도 검증 | 변환·대행 업무의 effect별 gate | **아니오**, 내부 동작 정책 보완 |
| G-03 크몽 초안 전체 덮어쓰기 | \`effect.scope\` 문자열만으로 차이 반영 범위 입증 불가; W03 직전 전체 비교·덮어쓰기 영향 승인 필요 | 대행 업무 + 외부 연동 | **아니오**, 직전 읽기·approval 비교 |
| G-04 뮬 저장 후 분기 URL | \`to\`는 단일 URL. 여러 정상 도착을 표현하려면 확인된 분기 관측→행동/결과의 복수 후보 검증 | 플랫폼 reference 행동/변화·외부 연동 | **미확정**. 경로 검증 구조 변경 필요성 별도 검토 |
| G-05 크몽 등급별 가격 차등 | 단일 \`number_limits\`는 다른 필드와의 관계를 표현하지 않음. 승인 전에 등급 간 금액차 검산 | 변환 CODE 제약 + 플랫폼 정책 | **아니오**, 교차 필드 검사 |
| G-06 크몽 키워드 5개 | 실제 UI는 단일 칸 반복, \`array_count\`의 대상은 배열 입력. 목록 전체 수를 코드에서 계산·검사 | 변환 CODE 반복 규칙/동적 입력 | **아니오**, 반복 항목 검사 |
| G-07 뮬 자동 문자 삭제·잘림 | 현재 문자열 제약은 수용/거부와 조용한 변형을 구분 못함. 입력 전 정규화·후속 실제 저장값 비교 | 변환·외부 연동 관측 | **아니오**, transform+postcondition |
| G-08 뮬 원격 이미지 URL 거부 | \`string_format\` 등으로 출처 허용 규칙이 입증되지 않음. 에디터 콘텐츠의 외부 리소스 확인/필터 | 변환·자료/외부 연동 | **아니오**, 안전 검증 규칙 |
| G-09 뮬 신규 글 약관 동의 | \`requires\`는 일부 UI 조건 비교 가능하나 purpose(신규/수정) 및 약관 확인/동의는 별도 | 대행 업무·브라우저 사용자 직접 동의 | **아니오**, 사용자의 승인 범위 밖 동의 자동 생성 금지 |
| G-10 크몽 목록 대상 행 | \`locator.pattern\`은 있으나 정확 record ID 기반 동일 행 범위와 유일성 보증이 추가 필요 | 외부 연동 locator binding/대상 식별 | **아니오**, 정확 ID와 row scope 검증 |
| G-11 크몽 삭제 후 편집 URL 유지 | 화면 열림은 존재 확인이 아님; 목록·원래 ID·상태/독립 후속 관측 조합으로 판정 | 외부 연동 결과/READ | **아니오**, 독립 관측 정책 |
| G-12 크몽 자동 삭제 기한 | 현 reference 항목에 보존 기한 의미 없음. 화면의 기한 관측/사용자 정보 표시와 W03 영향 범위 구분 | 플랫폼·업무 상태 투영 | **미확정**, 기한 장기 저장은 지금 필수 가정 금지 |
| G-13 뮬 동적 포인트 확인창 | \`dialog=confirm\` locator만으로 브라우저 기본 다이얼로그 문구/금액·승인 범위 판단 불가 | 외부 연동 dialog handler + 금액 관측·승인 비교 | **아니오**, 불명 시 실행 중단 |
| G-14 뮬 기본 알림창 결과 | alert text만으로 외부 효과 confirmed 불가; 동일 대상 사후 읽기/목록 증거 필요 | 외부 연동 결과 검증 | **아니오**, 알림·독립 증거 구분 |
| G-15 뮬 내 글 목록 선행 클릭 | \`read_roles\`는 pre-read 클릭 시퀀스를 못 담음; reference actions의 관측 가능한 순서와 읽기 어댑터 연결 | 외부 연동 조회 절차 | **아니오**, read workflow 상세화 |
| G-16 뮬 혼합 게시판 목록 | 개인레슨 게시판·소유 계정·정확 글 ID 필터를 선행 조회에서 증명 | 외부 연동 읽기 필터 | **아니오**, 정확 대상 범위 제한 |

**판정:** 현 16개 공백 자체는 새 공개 API 경로나 다섯 번째 DB 테이블을 **반드시 추가해야 한다는 근거가 아니다**. 14개는 기존 내부 처리/검증 규칙의 보완 범위, **G-04/G-12는 reference/read-role 의미 확장 필요성을 검토할 후보**로 분리한다. 표현할 수 없다고 보고된 16개 사실이 모두 이 코드로 이미 해결되었다는 의미는 아니다. 새로운 API/DB 필드의 필요성은 실제 외부 결과·상태 보존 요구와 기존 내부 projection으로 대체 불가능함을 입증한 뒤 결정한다.

### 5F.2 팀원 조사에서 실행 설계에 바로 반영할 관측

| 담당·범위 | 직접 확인/근거 범위 | 변환·대행/레퍼런스 설계 반영 |
|---|---|---|
| R05 크몽 | 승인된 시험용 **초안** 생성·임시저장·조회·수정·삭제 후 원형 복구. 공개 출품 제출 시험은 **0건** | 초안 \`/gig/{id}\` 404는 삭제 증거 금지; 제목 변경도 초안 전체 저장할 수 있어 effect 직전 비교. 삭제는 ID가 같은 목록 행과 재조회로 확인 |
| R05 뮬 | 실제 글 쓰기·삭제 **0건**. 공개 스크립트/읽기 화면으로 동작 후보 확인 | 기본 확인창·포인트 안내·선행 목록 읽기는 **실행 검증 전 후보**. 포인트 차감의 실제 발생·범위 단정 금지 |
| R03 힙합플레이야·힙합LE | 로그인 화면·작성/수정/삭제 진입·사용자 생성 테스트 글의 사후 조회. headless/headed 403 차이 및 잘못된 \`AUTH_REQUIRED\` 확인 | 403/429=UNKNOWN, 로그인 표시와 열람 가능성 분리. 힙합LE 삭제 404는 정확한 전후 상태를 결합, 목록/URL 변화만으로 확정 금지. 작성량 제한은 미확정 정책으로 HOLD |
| R02 숨고·프람피 | 로그인 후 읽기 전용. 프람피 \`select.service-select\`는 일치 0, 관측 \`select#category_2\`는 1 | 프람피 카테고리 locator 교정 **후보**, 조건별 반복 selector 유일성·효과 별도 검증. 숨고 서비스 목록 관측 ≠ 등록/삭제 확인 |
| R02 탈잉 | 강사 Studio 목록·탭·클래스명 10–30자·썸네일 1–10장 10MB 등 **화면 안내** 확인 | 7번째 플랫폼 레퍼런스 입력 후보가 있음. 아직 안정적 locator·쓰기 효과·반복 탭 검증 없으므로 seed 미채택을 '미조사'로 오해 금지 |

**출처·분류:** R05 후보 \`r05/platform-review-20261223\` README/WRITE-TEST/SCHEMA-GAPS, R03 후보 \`r03/task-075-deploy-review-20261223\` README/followup, R02 PR #161 및 \`R02_PLATFORM_SEED_LIVE_REVIEW_20261223.json\`/\`R02_TALING_PLATFORM_SEED_CANDIDATE_20261223.json\`. R03의 12월 14~15일 7개 플랫폼 3종 원천에는 전체 페이지/필드/전이와 검증 공백 ID가 포함되어 있어 **현재 seed만으로 범위 완전성 판단 금지**.

### 5F.3 다음 판정 관문

1. **먼저 원천 병합 검증:** 각 후보의 관측 시각·scope·URL/locator·계정 상태·증거·저장/실행 여부를 구분하고 current DB reference generation과 대조한다. 레퍼런스 수정은 S01/S02 버전·incident·read-only 검증을 통해서만 채택한다.
2. **정방향 필드:** R03 181개 조사 정의↔현재 6 seed 135 INPUT↔초기 규칙 48 일치(나머지 후보 포함)를 서로 다른 단위로 추적하고 실제 목적별 reachable INPUT 범위를 고정한다.
3. **역변환/결과:** 독립 관측이 있는 title/description·category 등만 증거로 명시. 승인 전 초안 404/삭제 404의 상태별 구분을 각 사이트에 맞게 적용한다.
4. **기존 계약으로 우선 처리:** 새 공개 API·DB 컬럼·테이블 추가 없이 이미 정의된 플랫폼 reference/외부 연동/변환 코드 안에서 해결할 수 있는지 검증. **G-04/G-12나 추가 field 표현이 불가함이 입증되면 사용자에게 영향·대안을 제시**한다.

**이번 검토의 결과:** 팀원들의 최신 자료는 존재하며 실행 설계에 실질적인 수정 근거를 제공한다. 하지만 대부분은 조사·후보이고 현재 배포/DB 기준으로 승격되지 않았다. 이 절은 **소스별 확인 사실·미검증 사실과 설계 영향 분류**이지 실제 reference 적용, 코드 수정, 현장 재시험 완료가 아니다.

### 5F.4 R02 팀드라이브 사용자 테스트 묶음 확인 및 레퍼런스 반영 범위 (2026-12-24)

**원천:** 사용자가 제시한 Google Drive ZIP \`레슨_7개사이트_사용자테스트_실제공고입력반영.zip\`(7개 플랫폼별 \`입력순서_테스트.md\`·\`입력내용_복사본.md\`, 공통 레슨 기준/자료 목록, 일부 사진·MP4·링크). 팀드라이브의 기존 공고 내용과 원본 이미지/영상에는 개인정보·저작물·계정 맥락이 있을 수 있어 **공개 GitHub나 reference seed에 복사하지 않는다.**

- **자료 종류:** 로그인된 기존 공고의 \`[기존]\` 내용, 변경을 위해 사람이 작성한 \`[수정]\` 내용, 입력되지 않았던 \`[제안]\` 내용, 화면별 *미실행* 테스트 순서. 사이트에 실제 수정·저장·제출한 시험 기록이 아니며, 각 체크리스트의 결과칸은 비어 있다.
- **분리 정책:** 레슨의 실제 제목·소개·가격·사진·링크는 **레슨/자료 테스트 입력**이며, 레퍼런스의 플랫폼 공통 입력·제약·locator가 아니다. 화면에서 검증한 제한만 공통 reference 후보로 사용한다. 사진/영상의 로컬 파일 수는 플랫폼의 게시된 첨부 수 또는 서비스 지원 한도가 아니다.
- **공통 변환 시험 벡터:** 월 4회, 60분/150,000원(회당 37,500원), 90분/250,000원(회당 62,500원), 120분/350,000원(회당 87,500원). 플랫폼별 *실제 결제 단위·수수료·세금·회차 잠금*을 확인하기 전 입력 자동 변환/외부 쓰기 금지.
- **가격·회차 충돌:** 탈잉 기존 클래스는 4회·회당 60분·250,000원 고정으로 90분/250,000원 변경안과 충돌. 프람피 기존은 90분/65,000원으로 90분/250,000원 월 4회 후보의 회당 62,500원과 차이. 크몽 패키지 설명의 기존 1/2/3시간 문구도 새 60/90/120분 구성과 대조해야 한다. 이것은 **레슨 데이터·변환 테스트의 불일치**이지 플랫폼 reference value를 위 가격으로 고정할 근거가 아니다.
- **자료 시험:** 파일 pin·MIME/size/dimensions·사용자 업로드 원본 여부·사용 권한, 영상 URL/embed 지원 여부를 플랫폼별로 별도 검증. 원본/표시 사본이 다를 수 있으므로 단순 파일명으로 동일성 가정 금지.
- **레퍼런스 실제 수정:** R02의 로그인된 프람피 '제공 분야' 카테고리 selector 관측(기존 \`css=select.service-select\` 0건, \`select#category_2\` 1건)을 근거로 \`product/lesson-registration-next/backend/app/adapters/platform_seed/references/prompie.json\`의 관련 selector **한 곳만** \`css=select[id^="category_"]\` 후보로 교체하고 seed reference version **1→2**. 화면별 유일성·카테고리 선택 이후 효과/저장은 여전히 검증 필요. 저장된 DB 레퍼런스에 이 파일 수정이 자동 적용되는 것은 아니다.
- **기타 후보 판정:** R02 숨고 후보는 기존 seed와 동일; R03 힙합플레이야·힙합LE 후보의 reference items는 현재 통합 브랜치 version 2에 이미 반영된 상태; R05 뮬 후보도 현재 version 2와 내용 동일. R05 크몽 후보는 예전 version 1이므로 현재 version 2를 덮어쓰면 퇴행하며, 대상 행 범위 미확정 삭제 버튼 등 잔여 차이는 무조건 반영하지 않는다. 탈잉은 2개 읽기 페이지 후보뿐이므로 쓰기 seed/지원 활성화 금지.
- **채택 관문:** 각 후보를 최신 current version과 비교해 **관측 직접 확인 → 위치·타입·조건·실제 효과의 검증 수준 → 스키마 정적 검사 → 기존 규칙/읽기 역할과 정합 → 새 generation 저장/승인 기준 영향** 순으로 판정한다. 기존 DB에 적재된 플랫폼 세대는 S01/S02의 고유 세대 저장 절차를 통해서만 바꾼다.


## 5G. R02 7플랫폼 실제 공고 기반 정방향·역방향 테스트 대조 (2026-12-24)

### 입력 원천과 검증 경계
- 사용자 제공 ZIP \`레슨_7개사이트_사용자테스트_실제공고입력반영.zip\`: \`00_먼저읽기.md\`, \`00_공통자료/레슨_기준.md\`, **7개 사이트 각각의** \`입력순서_테스트.md\`·\`입력내용_복사본.md\`, \`자료목록.csv\`. **[기존]**은 관측된 본인 공고, **[수정]**은 계획한 내용, **[제안]**은 신규 문구다. 이 ZIP의 테스트 결과 칸은 비어 있고 외부 사이트 수정·저장·제출은 이 자료에서 **0회**이다.
- 자료 목록 CSV: 사진 **18개**, 영상 **3개**(사용자 원본, 크몽 폴더). 나머지 플랫폼 영상은 URL로 보존. 로컬 파일 개수·파일명은 외부 게시 총수나 첨부 한도 증거가 아니다. 실제 사용자 주소·연락·프로필·이미지·저작물을 공개 GitHub 시험 코드나 플랫폼 레퍼런스에 복사하지 않는다.
- 공통 기준: 1:1 월 4회, 60분·월 150,000원(회당 37,500원), 90분·월 250,000원(회당 62,500원), 120분·월 350,000원(회당 87,500원). **정수 환산은 정확**하나 플랫폼별 과금 단위/수수료·세금·기존 심사·자료 상태 검증은 별개다.

### 사이트별 교차 대조

| 플랫폼 | 변환 기대값과 기존 공고 충돌 | 현 reference/변환 코드 실측 | 실행 판정 |
|---|---|---|---|
| 크몽 | 3개 등급 60/90/120분·월 15/25/35만, 기존 패키지 설명 1/2/3시간 교체. 기존 사진 4/4, 영상 6/6 → 기존 항목 교체 승인 필요 | 초기 CODE 위치 바인딩 5개(제목·키워드·커리큘럼·패키지설정·FAQ). 필수 가격/지역/미디어와 초안 전체 저장 영향은 아직 전수 처리되지 않음 | **NOT_READY**. R05의 초안 시험을 제출 성공으로 해석 금지 |
| 탈잉 | 기존 4회·회당 **60분**·총 **250,000원** ≠ 계획 90분·총 250,000원. 영상 5/5, 심사 후 회차 제한 | 현재 탈잉 seed·정방향 후보 없음. R02는 읽기 화면·입력 안내만 관측 | **NOT_READY**. 기존 클래스 수정 가능성/별도 클래스 필요 확인 |
| 숨고 | 서비스 상세 설명에 3개 월 가격 표시, 기존 사진/영상·포트폴리오 분리 | 초기 8개 위치 바인딩은 활동명·요약·프로필 URL 위주. 가격·서비스·질문지·자료 전체 매핑 아님 | **NOT_READY** |
| 프람피 | 기존 회당 90분 **65,000원** vs 계획 90분 총 250,000원÷4 = **62,500원**. 기존 FAQ 월 250,000원도 구조화 가격과 충돌 | R02 관측 selector로 reference v2 한 곳 수정 후, **변환 규칙 동일 locator 동기화**. 초기 CODE 10개 위치 일치하지만 복수 가격 옵션/계산 규칙 검증 부족 | **NOT_READY**. 가격 단위·커리큘럼 구조 확인 |
| 뮬 | 단일 가격칸 150,000원은 월 4회 60분 최저 가격안, 본문 3개 옵션. 정확한 주소 공개/영상 URL 지원 범위 확인 필요 | 초기 CODE 4개(제목·전화번호·대표사진·분류). 단일 가격/본문·저장 효과/목록 읽기 미완성 | **NOT_READY** |
| 힙합LE | 단일 가격칸 150,000원 + 본문 3개 월 가격, 기존 본문 '120분/월 25만' 오류 수정 | 초기 6 CODE + 2 USER. \`hiphople_price\`는 **정확히 1개 package**를 요구해 3개 구조적 상품을 직접 변환하지 못함 | **NOT_READY** |
| 힙합플레이야 | 홍보글 본문 3개 월 가격·사진·영상 URL, 선택적 옵션 | 초기 2 CODE + 11 USER. 제목/분류 바인딩은 있으나 에디터·첨부/본문·조건부 옵션의 자동 변환 완성 아님 | **NOT_READY** |

**바인딩 집계 정정:** 현재 프람피 레퍼런스 v2 selector 수정과 변환 규칙 동기화 뒤 6개 seed **INPUT 135개**, 초기 규칙 **35 CODE + 13 USER = 48개**가 \`page_url+locator_kind+locator\`에 일치하며 **87개 입력은 초기 규칙 연결 없음**. 이것은 조사된 필드 수나 전체 지원률과 같지 않다. 기존 R03 7플랫폼 조사 필드와 비교할 때 화면·조건·동작 범위가 서로 다른 단위를 반드시 유지한다.

### 왕복 검증의 실제 지원 범위

| 관문 | 검증 대상 | 현재 판정 |
|---|---|---|
| A. 산술·조건 시험 | 세 월총액/4회 환산, 기존 공고 문구 및 구조화 가격 불일치, 단일 가격 입력의 의미 | **정적 검산 가능**, 가격을 레퍼런스 고정값으로 쓰지 않음 |
| B. W01 변환 | \`lesson_paths\`→\`field_id\`→\`page_url/locator/type\`·constraints·파일 pin, 모든 reachable 필수/조건부 입력 | **일부 코드만 연결**; 사용자/미확정 필드는 HOLD |
| C. 외부 실행/독립 확인 | 승인 후 실제 저장/등록·결과 재조회 | **R02 ZIP에서는 미실행**; 실측 완료로 간주 금지 |
| D. I01 역변환 | 실제 READ의 verified title 필수·description 선택을 \`Content.lesson\`으로 저장 | **제한적 구현** (\`import_projection.py\`), 가격·회차·분류·파일 역변환 없음 |
| E. 의미적 왕복 | 처음의 3개 패키지·자료·시간/가격 단위와 I01 재구성 결과 비교 | **현재 무손실 round-trip 불가능**. 없는 관측값/패키지 AI 복원 금지 |

**회귀 검사 코드:** \`backend/tests/test_backend_candidate_conversion.py\`에 \`test_every_initial_candidate_binding_matches_a_current_seed_input\` 추가. 레퍼런스 위치만 고쳐 변환 규칙이 낡는 문제를 검출한다. 실제 \`pytest\`·PostgreSQL·브라우저 외부 쓰기를 수행하지 않았으므로 통과 판정 아님.

**후속 우선순위:** (1) 현재 V17.5 reference의 목적별 전 화면/조건부 INPUT와 7개 플랫폼 조사 원천을 매핑, (2) 프람피 가격 단위·탈잉 시간 잠금·크몽 패키지/자료 교체·뮬/힙합LE 단일 가격 의미 먼저 해결, (3) 파일은 원본/권한/pin·MIME/용량·교체 수량 재검증, (4) 실제 read-only 상세 관측과 confirmed effect에만 I01 역변환을 적용, (5) 후보 레퍼런스는 최신 세대 대비 diff 후 S01/S02로 채택한다. API/DB 공개 계약, 별도 AI 모듈/실행권은 새로 만들지 않는다.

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
