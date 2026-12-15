> **2026-12-16 현행 R01 설계 기준:** [설계 연결 기준](DESIGN-BASELINE-20261216.md) · [DB V10 확정](db-integration-20261212/db-review-v10/freeze-20261216.json). 아래 본문은 이전 검토 이력이며 충돌하는 DB/인증/operations 후보는 현행 기준에 우선하지 않는다.

> **2026-12-12 최신 DB 통합 검토본:** [4테이블/33컬럼, 플랫폼 V04 및 레슨 공통 콘텐츠·검증](db-integration-20261212/README.md). 작업기록 V16 및 이전 결정은 이 통합본에서 명시한 범위 외 유지. 기존 본문은 이전 통합 및 판단 이력이며 운영 적용 없음.

# 통합 설계 검토본 — 무상태성 우선 (R01)
2026-12-08 · **R01_DIRECTION_APPROVED / 설계 후보 · 팀 채택·제품 변경 전**

## 1. 의도와 적용 경계
상태를 최대한 줄여 복잡성과 상태 사이 결합을 낮추고 안정성·복구 가능성을 높인다. 요청은 이전 서버 실행 문맥 없이 처리할 수 있게 하며 반드시 필요한 업무 데이터·인증·효과 보호·복구 근거만 유지한다. 사용자 입력/승인 시점에서 개별 작업을 실제 종료한다. 이 원칙은 API, 논리 책임, 데이터, 실행환경, 오류 대응 전체에 적용한다.

**단일 유효 검토 기준:** 이 README + [SS01~11 정책 및 39 Q/55 W 대조](stateless-design-v01.json) + [공통 정책 v04](effective-policy-v04.json) + [구현 순서 및 남은 작업](implementation-order-v01.json) + [IO v04](io-binding-v04.json) + [schema v04](integrated-schema-v04.json) + [DB28 물리 후보 v02](db28-candidate-v02.sql). [이전 통합 검토본](https://github.com/ik-e/chaja-you/blob/a7c730698212716a0069e37b7930313954e7204c/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md)의 고정 main/RB03/A6/제품 및 보호 조건은 명시 대체 범위 외 유지. 이전 v01/v02 정책·schema·guard·crosswalk·검증 파일은 판단/시험 이력; SS01~11, 구현 순서, LR01~05 보완 결정과 충돌하면 새 기준 우선. 별도 활성 기준 아님. 기존 main, 공용 기준, 실제 제품, 실행 권한은 변경하지 않는다.

| 변경 | 현재 방향 |
|---|---|
| DLT01~03 | Google SSO, 외부 인증 별도, 서버 인증 보존·재사용 우선 구현. 기존 서버 임시 인증 유지, 로컬 실행/전달 후순위. 이전 보호/활성 HOLD 유지 |
| DLT04/05 | 필요한 REQUEST/START/END, 3본, 서버 접수 순서 일반 저장. 범용 키 필수 폐기 후보 |
| DLT06 | 정확 목표 partition, 인증 전달/폐기, 안전 정수/기록 guard 유지. 범용 키 조건만 대체 |
| DLT07 | SS01~11: 독립 작업 종료, 상태 최소화, 필요한 기존 식별자/선택 참조, 논리 작업 처리 및 현재 상태 기반 외부 목표 확인 |
| DLT08 | LR01~05: 마지막 저장본 명시 삭제는 레슨 만료, 기존 lesson UUID, 준비 END/후속 요청, 정확 writer/인증 저장 계약 보완 |

### 구현 우선순위 변경 (R01)

- 새로운 외부 인증/실행 경로 중 **서버 직접 인증 후 승인된 인증 상태 보존·재사용(REMOTE_RETAINED)을 먼저 구현**한다. 기존 서버 임시 인증(MOCK)은 기준 및 미보존 선택지로 유지한다. 로컬 실행과 로컬 인증 정보 전달은 구조적 지원 가능성을 유지하되 구현 후순위. 초기 서버 경로의 구현/검증에는 로컬 불가 입증을 요구하지 않는다. 실제 활성은 별도 검증·승인 전 HOLD.
- 인증 비밀은 별도 격리 저장, 계정 설정은 필요한 비밀 아닌 참조. 작업 시 브라우저 생성·인증 복원·현재 정확 계정/권한 검증, 종료 시 실행 자원만 정리. 승인된 인증 정보와 브라우저/작업 수명 분리. 실제 보존 기간·보안 저장 기술·플랫폼별 가능성/허용은 검증 대상. 보존 승인과 외부 변경 승인은 독립.
- 무상태성 SS01~11 및 기존 안전·오류·실제 폐기 확인 조건 유지. 로컬 전송·자동 경로 전환·자동 재실행·실제 외부 사용을 승인하지 않는다. [세부 우선순위/6개 남은 작업 단위](implementation-order-v01.json).

## 2. 논리 아키텍처 / 사용자 흐름
기존 AC01~11, ports I1~I5, A6의 17 하위 계약·25 IF·17 상태 소유는 명시 변경 외 상속. 별도 서비스 강제 없음.

- I: 계정·자체 인증·외부 인증·권한. Google 검증 전 계정 없는 일시 인증 문맥, 생성 후 서비스 계정. 외부 인증 실제 저장/접근과 일반 DB 분리. 직접 로그인 필요 시 현재 안내 작업 종료, 인증 런타임은 필요한 별도 수명.
- L: 레슨 독립 DRAFT/LATEST/APPLIED, 자료, 확인된 외부 연결과 시점별 필요한 사실. 신규/기존 ID 구분, 일반 저장 서버 접수 순서, 현재 권리 및 정확 지정 본.
- T0 요청 처리: 독립 요청 조합, 현재 결과/다음 조건 제공. T1 중복·충돌: 기존 대상/기록/선택적 참조와 정확 의미/현재 조건 검증(범용 key 저장소 아님). T2 작업 처리: 순서·동시 실행·부하·외부 효과 진입 보호. T3 현재 진행/결과 판정. T4 필요 사실 기록. 외부/도메인 안전 상실은 소유 모듈 자체 차단. 큐는 논리 처리의 선택적 구현; 기존 pg_worker/pg_exec 먼저 재사용 검토.
- P: 규칙, 준비·검증, 외부 조회/변경, 실행환경. 필요한 시점 현재 정보 확인. F 의견 HOLD.

```mermaid
flowchart TD
 U[사용자 요청 + 기존 식별/입력] --> T[요청 해석 및 현재 조건 검증]
 T --> W[독립 작업 수행]
 W --> C{사용자 행동 필요?}
 C -->|필요| E[조건과 결과 반환 · 작업 종료]
 E -->|새 요청| U
 C -->|불필요| X[실행 가능한 목표 처리]
 X --> R[결과 확인 · 필요 기록 · 종료]
 X -. 필요한 경우 .-> Q[순서 / 용량 / 수행권 제어]
```

보완/승인/로그인 안내의 종료와 최종 등록 목표 완료는 다르다. WAIT record type 또는 사용자 응답 대기 큐 없음. 후속 입력/승인은 새 요청이며, 필요한 경우 정확한 준비/조건 ref 및 자료를 전달·검증한다. 실제 인증 challenge/브라우저 자원과 수락된 비동기 작업은 필요한 수명만 유지. 처리량 제한은 사용자/기능/전체/플랫폼 비용과 실제 근거로 정의, 단일 수치 강제 없음.

### R1 보완 (사용자 승인 반영)

[판단 근거·F01~F08 처분](repair-decisions-v01.json) · [writer/트랜잭션 계약](writer-contract-v01.json) · [서버 인증 저장 계약](retained-auth-contract-v01.json) · [40 route 변경 후보](api-transition-v02.json). 이전 [R1 검증](r1-verification-v01.json)은 고정 실패 이력이며 덮어쓰지 않는다.

- 레슨 행에는 적어도 하나의 본이 존재해야 한다. 명시 삭제가 마지막 본을 제거하는 경우 본 데이터는 물리적으로 남기고 기존 retired_at만 갱신한다. 다른 본이 있으면 지정 본/관계만 제거. 활성 조회·수정에서 만료 레슨 제외, 후행 저장으로 부활 금지. 마지막 본 만료 결과는 사용자에게 명시, 실제 영향/보호 참조 확인. 외부 삭제나 조회 실패 자체는 자동 레슨 만료가 아님.
- 레슨 식별은 기존 UUID 재사용. 별도 creation_ref 제거. 사용자 신규 작성 화면이 UUID를 보유하되 첫 유효 저장 이전 DB 행 없음. CREATE는 기존 레슨 덮어쓰기 금지; UPDATE 명시.
- 준비 결과 한 번 보존하고 후속 요청과 승인에는 해당 END ID/선택 항목만 전달. 사용자 대기 실행 상태 없음. 구체 입력/프리뷰/자료/권한 재검증. 외부 인증은 private store 참조, 실제 보존/복원/폐기 증거 구별.

## 3. 데이터 / 물리 후보
4개 관리 대상 유지. 물리 4/28은 검증 후보이지 목표 수 아님. [DB28 SQL v02](db28-candidate-v02.sql) 미실행, 기존 제품 UUID/DB/HTTP wire는 호환 검증 전 유지.

| 대상 | 컬럼 후보 | 의미 |
|---|---|---|
| accounts (6) | id, google_sub, settings, created_at, updated_at, retired_at | verified Google subject 및 설정. 외부 인증은 별도 저장, settings에는 필요한 정확 비밀 아닌 위치 ref. 공개 view는 위치 범주 등 최소 projection |
| lessons (9) | id, account_id, draft, latest, applied, materials, created_at, updated_at, retired_at | 독립 3본, 자료 ID/location/filename/media_type/size_bytes 우선; 필요한 범위만, 승인 자료 동일성 보호. APPLIED 확인 시점의 target/content/record, 실제 현재 식별은 인증 및 재확인 |
| platforms (6) | id, name, is_supported, homepage_url, created_at, updated_at | 기존 지원/규칙 분리 |
| operations (7) | id, account_id, type, operation, record_refs, result, created_at | REQUEST/START/END, 필요 사실 및 참조, 요청·승인·작업·결과. request_key 제거 후보. 별도 생성 참조 없이 lesson UUID 활용 |

- operations.account_id NOT NULL. 계정 생성 전 인증은 자체 인증 문맥; 비계정 오류 별도 비민감 로그 가능. 참조로 원 요청을 추적, 사용자에게 전체 내부 참조 불필요. 정확 owner/type/definition/scope/cause 및 END→START 1:1, append-only writer; 실제 role 및 DB guard 검증 필요.
- 레슨은 기존 UUID 유지(작성 화면에서 생성, 최초 유효 저장에만 행 생성). accounts/operations 신규 정수 ID 범위 1..9007199254740991 후보; 기존 UUID/provider IDs 및 이관 보호. DB/API migration gate.
- 새로운 저장 상태 추가 전 기존 데이터/현재 확인/요청 입력/일시 문맥으로 해결 가능한지 판단. 비결정적 준비값 및 승인 snapshot은 재현 불가할 때 필요한 만큼 한 번 저장. 영속 수락 유실 방지, 실제 외부 효과 전 최소 durable 보호는 제거 금지.

## 4. 요청/입출력/중복 보호
[IO v04](io-binding-v04.json) 및 [schema v04](integrated-schema-v04.json): 37 입력 후보 및 Q06/Q39 HOLD. 기존 유효 의미 상속, lesson UUID, 저장/공개 인증 위치 분리, PREPARE END/typed correction/approval ref 및 START/END dispatch 후보. 최종 wire/전체 JSON Schema 검증 아님.

| 기능 | 식별·처리 |
|---|---|
| 계정 CRUD | verified subject/계정·연결 ID, 현재 상태 |
| 신규 레슨 | 클라이언트 생성 lesson UUID. 같은 owner/UUID와 현재 지정 본·내용 일치 시 무변경, 다르거나 만료면 CREATE 충돌; 명시 UPDATE만. 서로 다른 UUID는 동일 내용이어도 별개. |
| 기존 저장 | lesson ID+본, 유효 요청의 서버 접수 순서, 동일 현재 내용 무변경 가능. 기존 기록 조회는 새 저장 아님. 오래된 편집 기준 자체로 거절하지 않음 |
| 준비/결정 | Q28 PREPARE END의 정확 필요한 결과 1회 보존; Q29 이전 END ID + typed corrections, Q27 정확 READY item indices와 결정, 승인값/권한/자료 현재 검증. |
| 외부 변경 | 정확 승인/목표, 외부 현재 상태 확인. 이미 달성 시 무변경; 명확 미충족+권한/지원/이전 효과 안전 확인 시만 실행. 애매한 대상/심사중/결과 불명 추가 쓰기 차단 |
| 조회 | 기존 ID/필요 관측으로 반복 허용, 용량 제한 적용 |

실제 수행 전 동일 충돌 범위 직렬화·단일 실행권, 정확 수락/START 보호를 durable commit하고 DB tx 밖 I/O. 실행 도중 장애 또는 응답 유실로 효과 가능성이 남으면 신규 동일 효과 금지. 과거 결과와 현재 외부 상태·실제 인과 구별. 정확 대상 이미 삭제인지 검증 불가 시 성공 단정 금지. 자동 재시도 0, 자동 모니터링 HOLD. 범용 key/receipt replay store 강제 없음, 필요 기록과 기능별 식별 보호는 유지. 기존 wire compatibility adapter는 전환 검증 전 보존.

## 5. API와 구현 적용 경계
기존 RB03 40 route 처분은 [이전 통합 §6](https://github.com/ik-e/chaja-you/blob/a7c730698212716a0069e37b7930313954e7204c/docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/README.md#6-기존-api-및-구현-유지변경-범위)에서 상속하되, 공통 mutation key/receipt 요구와 대기 상태 wire는 새 원칙에 따라 영향을 받는 route별 재평가. 기존 A15/W05/W06은 기록·현재 결과 조회 의미 유지 후보, 기존 per-kind key wire는 호환 어댑터/전환 결정 전 제거하지 않음. W01/W02 준비/보완·W03 인증·W04 수락의 실제 독립 종료 및 continuation 확인 필요. 구현 변경·새 endpoint·migration 확정 아님. 기존 349 actions/176 flows/99 legacy work의 유효 의미 유지(명시 변경만 대체). 구체 API 후보는 api-transition-v02.json; 최종 HTTP DTO/공용 wire 채택은 미완료.

## 6. 검증과 다음 gate
[SS 검증/분류](stateless-design-v01.json)에서 39 Q 및 55 W ID 전수 1차 분류, 중복/누락 검사, DDL 컬럼 6/9/6/7, schema local ref 확인. S01~S16 원래 반례 시험 계획; LR01~05 수정 후 별도 재검증. 실제 PG14 수행 아님. 기존 257 분기·349 action 전체 의미 검증, PG14 SQL/transaction/권한/접수순서/실행 fence, 전체 JSON Schema/7플랫폼 매핑, 기존 HTTP migration, 기존 22 product gate 및 UI/브라우저 회귀는 OPEN. 이전 합성 PASS는 이전 snapshot 한정. 제품/신규 Google·local·retained/실제 외부 실행 미활성 경계 유지. 정책 및 구현 순서는 R01 방향 승인, 구체 UUID·stored location/continuation·큐 구현은 작성자 후보이며 실제 검증 후 채택.

## 2026-12-11 플랫폼 조사 비의존 DB 보완 후보

[DB 독립 영역 보완 검토](db-independent-refinement-20261211.json): 기존 DB28 v02(4/28) 및 schema v04 기준, 12/5·9 멘토링의 JSON 세부 구조/계정·인증/3본·자료/작업 결과를 대조하고 CRUD·참조·결과 판정 조건을 구체화했다. 플랫폼별 레슨 필드/외부 식별·완료·제약은 팀 조사 합의 후 보완한다. 새 물리 컬럼·테이블·제품 변경 없음. 정적 검사 결과는 원본 참조, 실제 PG/제품 시험 및 팀 채택 미완료. 현행 이전 후보와 승인 범위는 유지한다.

### 2026-12-11 R01 필드별 검토 합의 (후속 판단 기준)

[합의 원장 `r01_agreements`](db-independent-refinement-20261211.json)는 플랫폼 조사 비의존 영역의 R01 잠정/명시 합의와 근거, 미결·후속 검증을 보존한다. 이전 후보의 settings/connections, 자료 객체 및 ID/location 설명은 해당 합의 범위에서 과거 비교 기준이며 새 검토에 그대로 적용하지 않는다.

| 범위 | 합의 / 상태 |
|---|---|
| accounts.settings | 계정 공통 `auth_storage` (LOCAL/SERVER), `auth_discard_at` (절대 폐기 시각 또는 null), `auth_storage_ref` (계정 단위 서버 보안 저장소 참조 또는 null). 로컬은 통신 확인, 서버 임시본은 실행환경에서 관리, 인증 유효성과 보존 수명 분리. 기본값·전환/폐기·기존 권한 계약 미검증. |
| accounts / lessons | 기존 6 / 9 물리 컬럼 유지 방향; 세 저장본 독립, 내부/외부 삭제 독립. |
| lessons.materials | 중복 없는 안정 URL 문자열 배열, 실물/메타데이터는 파일 저장소. 자료 사용 위치는 콘텐츠 및 보호 작업에서 URL 참조로 조회, 별도 역참조 저장 없음. 동일 URL 내용 불변 및 소유/폐기 보호 전제. |
| platforms | 기존 6개 필드 유지 + `reference` JSONB 추가 방향(7개). `homepage_url`은 대표 웹 페이지, `is_supported`는 시스템 전체 지원 여부이며 개별 업무 지원/허용과 구별. `reference` 세부 구조는 조사 후. |
| 다음 검토 | operations → 데이터 간 상호작용. 레슨 상세 콘텐츠/applied 외부 식별/플랫폼 입력 규칙은 조사 합의 후. |

이번 기록은 설계 검토 중 결정 보존이며 기존 DDL/스키마/IO/API/구현은 변경하지 않았다. 15개 이전 정적 검사 결과는 이전 후보에만 해당한다. 팀 채택/PG·제품 검증/실제 외부 실행 승인 없음. 12/9 멘토링 전사에서 확인한 URL/입력 규격/요청 종료/result.data 피드백의 처리 상태도 원장에 포함한다.
