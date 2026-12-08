# 통합 설계 검토본 — 기존 구현 재사용형
2026-12-08 · R01 · **REVIEW_CANDIDATE / 채택·제품 변경 전**

이 문서는 기존 RB-03 전체를 다시 쓰지 않고 고정 원본의 유효한 계약을 상속하며, 아래 명시 변경만 덮어쓰는 단일 통합 검토 기준이다. 원본의 구체 자료형/기능/보호 조건은 명시 대체되지 않으면 유지한다. 이전 부분 후보 파일은 판단/시험 이력이며 별도 활성 정본이 아니다. 현재 검토는 논리 설계와 변경 경계를 대상으로 하고, DB29 물리 채택, 실제 신규 경로 활성화 및 API 호환성 검증은 아래 gate에 따른다.

## 1. 고정 기준과 적용 순서
| 기준 | 고정 ref |
|---|---|
| main | `0e3439b453241360a8516194bb6888f1f00f8054` |
| RB-03 기존 상세 설계 | `d81081486b7f14b277c367d5b1fdac882022b247` |
| 재설계 | `ef66e77ba8a3834793092a747cdff7a187a95605` |
| 기존 제품 통합 후보 | `153db7c1e26e49228531491ad189c858dfbb1eb8` |
| 이전 부분 통합 | `f523a78e858fb35e6ad0c5f539f485b03865cd29` |
| 접근 변경 직전 | `68c38620e0daf8378c921e9abb2531e5d1a7e5ca` |

- 기존 서비스 범위·정책: [common baseline](https://github.com/ik-e/chaja-you/blob/0e3439b453241360a8516194bb6888f1f00f8054/docs/artifacts/planning/lesson-registration-20261126/integrated/planning-first-20261130/common-design-baseline.json); CP01~17, EP01~12, H01~07. 기존 [RB-03 contract](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/contract-v03.json), [exchange](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/exchange-v03.json), [lifecycle](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/lifecycle-v03.json), [semantics](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/semantics-v03.json), [trace](https://github.com/ik-e/chaja-you/blob/d81081486b7f14b277c367d5b1fdac882022b247/docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/trace-v03.json), dictionary 및 native schema의 유효 의미를 상속.
- 변경 기준: [D01~19](https://github.com/ik-e/chaja-you/blob/ef66e77ba8a3834793092a747cdff7a187a95605/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/redesign-record-v01.json), [A6](https://github.com/ik-e/chaja-you/blob/ef66e77ba8a3834793092a747cdff7a187a95605/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/a6-effective-contract-review-v02.json), [AE01~09](https://github.com/ik-e/chaja-you/blob/ef66e77ba8a3834793092a747cdff7a187a95605/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/external-auth-execution-policy-v01.json), [OR01~08](https://github.com/ik-e/chaja-you/blob/ef66e77ba8a3834793092a747cdff7a187a95605/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/operation-record-progress-policy-v01.json), [SI-01/02 및 R05 처분](integration-policy-v01.json).
- 정책 우선순위: 실제 사용자가 명시한 방향 > 해당 범위의 D13/D19/A6/SI-01/02 > 기존 유효 계약. 단, 신규 권한/실행 활성화, API wire, 물리 구조는 자동 채택하지 않음. 기존 CP/EP/HOLD 및 LC01~05 보호 조건을 임의 삭제하지 않는다.
- 이전 [정책 대조](effective-policy-v01.json), [API 대조](request-route-crosswalk-v01.json), [책임 대조](responsibility-crosswalk-v01.json), [전체 목록](coverage-inventory.json), [F03](acceptance-contract-v01.json), [F04/05](auth-transfer-disposal-contract-v01.json), [F06/G01](id-record-guard-contract-v01.json), [통합 스키마 v02](integrated-schema-v02.json), [IO v02](io-binding-v02.json)는 참고/검증 이력. v02는 145개 정의의 후보이지 RB03 wire를 대체하는 최종 validator가 아니다. 이 문서의 충돌 해결과 gate가 우선한다.

## 2. 변경 범위 (유지 우선)
| ID | 변경하는 것 | 유지하는 것 |
|---|---|---|
| DLT01 | 자체 인증 Google SSO 방향, 서비스 계정/세션/재인증 결합 | 소유자, 활성 계정, 정확 세션/권한·종료 확인. 최초 이용/삭제 후 재가입/복구 세부는 HOLD |
| DLT02 | 접근·보존·전달·변경 승인 독립, 조건부 인증 재사용 | 직접 인증, 비밀 비노출, 정확 외부 계정, 기존 H6/H7/H8 viewer, 권한 상실 즉시 차단 |
| DLT03 | 안전·지원 충족 시 로컬 우선, 원격 임시/예외 보존 경로 후보 | 기존 원격 Runtime/Adapter/격리/실행 증거, 실제 외부 및 신규 경로 HOLD |
| DLT04 | 4개 핵심 데이터 대상, REQUEST/START/END 사실 중심 기록, 현재 상태는 소유자가 계산·확인 | 정확 명령 receipt, 승인 입력, 수락·시도·효과·판정/반영, 보호 참조, 경합/장애 근거 및 독립 상태 의미. 4/29 물리 수 강제 금지 |
| DLT05 | 동일 레슨의 정상 내부 저장 서버 접수 순서; 오래된 편집 기준 자체로 거부하지 않음 | 정확 대상/권한/활성/자료/선택 저장본, 명령 멱등, 내외부 불명 보호, 고정 승인 basis, 독립 3본 |
| DLT06 | R05 계약 공백: 목표별 미수락 사유, 정확 인증 전달/폐기 근거, 정수 경계 | 기존 W04 exact partition, RB03 정확 binding/target/approval/receipt, 오류 분류. 필요한 조건만 적용 |
| KEEP | 플랫폼 규칙/지원, 준비/변환, 미리보기, 명시 승인·고정, 외부 실행/독립 확인, 상태·결과 제공, 오류·종료 처리 | 기존 코드/typed port/검증 근거 최대 재사용. 단 변경 영향과 기존 구현 결함은 회귀 검증 |

## 3. 시스템 구조와 처리 계약
논리 책임과 물리 서비스 분리는 별개. 기존 AC01~11 및 ports I1~I5를 유지 가능한 구현 경계로 사용한다. A6 W01~55는 RB03 API W01~06과 다른 namespace.

| 책임 | 입력 | 소유 상태·허용 효과 | 출력/실패 | 구현 재사용 |
|---|---|---|---|---|
| I1/I2 계정·서비스 인증 | 검증된 provider subject, 정확 결정/세션 | I.account/I.session; 검증 후 계정 및 자체 세션 발급/종료 | 정확 소유 및 세션/권한 또는 거부/불명. 공급자 응답 유실≠성공/실패 단정 | HTTP/auth/service |
| I3/I4 외부 인증·권한 | 정확 외부 계정/대상, 현재 조건, 사용자 결정, 경로 | I.access/I.grant; 승인 조건·검증·정확 영향 차단, 보존/전달은 별도 허용 | 접근 상태, 결정/현재 권한, 정리 결과 각각. 비밀 일반 출력 금지 | pg_auth, remote viewer/runtime/ports |
| L1/L2/L3 레슨 | owner/lesson/copy/검증 내용·자료, 정확 binding, 적격 관측 | L.content/L.binding/L.applied; 해당 본만 저장, 명시 연결/해제 및 정확 사실 반영 | 현재 본/원래 receipt/관측/후보 별도. 불명은 기존 값 보존 | pg_lessons, pg_retire, lessons UI, preparation |
| T0~T4 요청·작업 | USER_REQUEST/DECISION/OWNER_RESULT/AUTHORIZED_EVENT, 현재 소유자 결과 | T.command/goal/attempt/verdict/record; 해석→중복/수락→진행→판정/기록. 실제 효과 전 durable guard | CALL/WAIT_USER/WAIT_RESULT/DELIVER/NO_NEW_EFFECT. 수락≠시도, END≠성공, 현재 runtime 확인 별도 | coordinator, pg_works/pg_exec/pg_result/pg_worker, command gateway |
| P1~P4 실행환경 | 지원 규칙, 정확 scope·준비 입력·고정 승인·현재 permit | P.rules/prepared/context/runtime; 규칙·검토·실행/조회·자원 제어 | 근거/지원/준비/관측/실행·자원 상태 구별. 실제 지원 없는 경로 차단 | catalog, knowledge, r02_adapter, preparation, remote, platforms |
| F 의견 | 별도 범위·payload 미정 | F.feedback | HOLD | 미활성 |

17개 하위 계약/25개 IF/17 상태 소유의 정확 원본은 A6에 유지. T0가 모든 내부 호출을 중앙 강제하지 않는다. I/L/P 소유자가 실제 안전 상실 시 먼저 차단하고 T에 통지. 기존 물리 구조를 임의 분할하지 않는다.

### 사용자 전체 흐름
- Q01~05, Q07~09: 자체 인증/계정/외부 연결/종료. 사용자 직접 Google 인증 → 검증 subject → 기존 활성 계정 또는 적용 최초 이용 조건 → 세션 발급. 계정 없는 인증/거부를 성공 계정 사건으로 위조하지 않음. Q06 설정 수정은 payload 미정 HOLD.
- Q10~21: 레슨 작성/저장/조회/연결/삭제/가져오기. DRAFT/LATEST/APPLIED 독립, 최초 저장만 안정 lesson ID 생성, 현재 정확 권리·자료·소유·저장 순서 확인. 가져오기는 후보, 명시 저장 전 본 변경 금지. 연결/해제와 외부 삭제 독립.
- Q22~27: 외부 직접 인증·종료 및 접근/보존/전달/변경 결정. 각 결정의 의미 독립. 실제 환경·계정·업무·사용 범위와 만료/철회 검증. 승인 조건 제시만으로 실행권 없음.
- Q28~30: 플랫폼 지원/정보 준비/재준비. 필요한 경우 명시 확정 LATEST, 규칙 pinned ref, typed work-only 보완과 자료 권리; 기존 미리보기/검증/준비 상태 보존. AI 제안은 사실/권한 정본 아님.
- Q31~35: 정확 외부 조회/결과 확인/생성·수정·삭제. 읽기와 변경 승인 구별. 변경은 전체 중요 적용값·효과·공유 영향 명시 승인, 정확 목표별 수락, 현재 진입 안전조건, 독립 관측. 실제 활성은 기존 MOCK 범위 한정.
- Q36~38: 원래 요청 receipt, 현재 진행, 결과/증거, 안전 안내 및 명시 후속 요청. 오류·미수락·미시도·실제 효과 불명/부분 효과 구분. 종료 작업 재개·자동 재실행 없음. Q39 의견 HOLD.

원본 349 actions/176 flows/99 legacy work 및 39 Q/55 W/257 branches는 기본 의미를 상속. 직접 W 참조 220개/나머지 129개는 삭제 목록이 아니다. 기존 UI/사용자/외부 사실과 held 동작도 유지; 6개 unlinked work(승인 철회/내부 재시도/모니터링)는 기존 HOLD. 별도 전수 재설계는 하지 않고 변경 영향에 집중한다. 개별 의미 동일성 349개 검증 완료를 주장하지 않음.

## 4. 핵심 변경 계약
### A. 자체 SSO 및 외부 인증
- Google OIDC 검증된 issuer+subject를 서비스 계정에 결합(단일 provider issuer 고정이면 subject 단독 저장 가능). 검증되지 않은 email/name으로 병합 금지. state/nonce/redirect/issuer/audience/expiry 및 세션·재인증 보호. 서비스 로그아웃과 외부 권한/업무 취소 구별. 기존 계정의 이관·최초 이용 조건·삭제 후 재사용은 별도 gate. 없는 계정의 로그인/동의 이벤트를 NOT NULL account FK로 강제하지 않는다. 신규 계정 생성과 해당 계정의 필요한 성공 사실은 원자화; 생성 전 상태는 격리된 일시 인증 문맥, 비계정 실패는 비민감 필요 근거만.
- 외부 접근/보존/전달/변경 승인 독립. 사용자 직접 외부 로그인. LOCAL 우선은 실제 안전·권한·지원 충족 조건부; REMOTE_TEMP_LOCAL, REMOTE_TEMP_DIRECT, REMOTE_RETAINED는 순차 후보이며 자동 전환/재실행 아님. 서버 영속 보존은 로컬 공급 어려움·필요·별도 승인·허용·안전 입증 시만. 기존 임시 remote viewer 기본 유지.
- 전달 승인 참조는 정확 owner/platform/account/connection/work/source·destination instance/resource incarnation/use/expiry와 동일해야 함. 새 인스턴스/범위는 새 결정. 비밀은 격리 저장, 일반 DB/로그/프론트에는 비밀 아닌 ref만. 철회·만료·안전 상실 시 실제 영향 접근/추가 효과 차단. 임시본 폐기와 승인된 보존본 수명 분리. 로컬 오프라인/불명은 PENDING/UNKNOWN; CONFIRMED는 정확 전 대상 실제 정리 증거. 계정 삭제 포함 7개 폐기 결과에 동일 의미. 별도 정리 확인은 결과 불명으로 종료 가능하지만 폐기 완료로 표시 금지. [F04/05 후보](auth-transfer-disposal-contract-v01.json), [v02 계정 삭제 보완](integrated-schema-v02.json) 참고. 새 경로 모두 HOLD.

### B. 레슨 저장·요청/기록
- 서버 수신된 유효 저장에 순서를 부여하고 같은 레슨/정확 본에 순서대로 반영한다. 서버 관측 가능한 접수 경계는 인증·정확 대상/키 확인과 저장 요청 직렬화 등록이 끝나는 지점으로 정의하는 후보; 클라이언트 시각/네트워크/worker 완료/DB lock 획득 순서만으로 먼저 들어온 저장을 증명하지 않음. 접수 순서 확립·장애 시 선행 미확정 쓰기 해결·실제 커밋 순서에 대한 PG14 시험 필요. 정상 뒤늦은 편집값은 stale basis만으로 거절하지 않음. 동일 의미 무변경 receipt 계약 재사용; 최신본/반영본/고정 승인 변경 없음. 편집 revision/generation 기반 거부는 일반 저장에서 제거 후보이나 외부 승인·관측/인증 갱신의 basis는 제거하지 않는다.
- Q10/11/14/15 full request(Content/선택 upload_refs) 먼저 검증, 최소 REQUEST는 정확 command kind/key/owner와 의미 digest(신규), 기존은 lesson ID 포함; START/END/receipt는 필요 결과만. 서버 digest의 정규화·자료 식별·명시 제거/누락 의미는 wire 경계 확정 후 시험. digest는 입력 복원/자동 재실행 근거 아님. 해당 저장본+자료 참조+필요 기록/receipt 원자 처리.
- 기존 멱등 namespace (owner, command kind, request_key) 유지. 기존 21 command kind와 정확 입력 의미 비교, 특히 Q10/Q14→DRAFT_SAVE, Q11/Q15→LATEST_COMMIT; 서로 다른 명령 종류의 동일 키는 기존 동작 유지, 동일 종류 같은 키 다른 내용은 충돌. 이전 DB29 owner-only unique와 id-record-guard의 강화 후보는 이 범위에서 채택하지 않는다. 새 종류만 필요에 따라 정의. 구체 DB 표현(고정 definition→kind mapping 포함) 검증. 동일 키 replay는 원래 receipt, 현재 본은 별도 projection. 미확정 동일 쓰기 차단; 새로운 명시 유효 쓰기만 새 순서.

### C. 준비·수락·실행·결과
- RB03 ReviewView/ReviewBasis, exact typed prepared values, provenance, material rights, scope/effect/consent, 기존 WORK_CREATE/EDIT·W04 및 A15 의미 재사용. 사용자에게 보인 모든 중요 실행값=승인값=고정 실행값. 기존 구현 독립 F01~03 (전체 설명/요금제 period·주소 공개·이미지 preview, title validation) 별도 회귀/보완 gate; R05 설계 F01~06과 혼동 금지. 중요 값 projection 불가 시 승인 차단; 실제 정책 미확인 값을 자동 채움 금지.
- 정확 요청 목표 집합에 대해 기존 RB03 AcceptanceResult/NotAcceptedGoal의 disjoint exhaustive partition을 유지. F03 후보 ordered goal_index 및 approval_record/item 참조는 새 기록 표현 후보; 외부 API에서 기존 goal_id를 무조건 바꾸지 않음. 0/부분/전체 수락, 이유 정확 귀속, 미수락 목표 결과 없음; 원래 receipt immutable. 수락/commit 불명은 별도 확인, 추정 결과 생성 금지.
- 외부 실행 직전 exact frozen goal, owner/계정/환경/대상/권한/지원/lease/fence 확인. durable reservation 및 one-use consume-before-send, 실제 performer 독점. DB tx 동안 provider I/O 금지; handoff 이후 불명은 동일 효과 금지. 실제 시도/전송/효과/목표 결과/관측/정리 독립. 기존 G01 보호는 제한 writer·서비스 typed reference 검증 및 actual entry gate로 구현 검증한다.
- 접수/승인/공개/삭제 별도. CONFIRMED는 충분한 정확 근거, FAILED/NOT_REACHED/UNKNOWN 및 부분 효과 구분. 원래 목표 ENDED 유지, UNKNOWN-only 목표 재판정, 확정된 목표의 미해결 효과는 별도 보완 가능; 늦은 관측으로 오래된 APPLIED 덮기 금지. 새 허용 조회/안전 정리와 외부 재실행 다름. 재시도 0, 모니터링 HOLD. 오류 정확 영향만 차단하고 계속은 독립성과 정책 조건 검증 시만.

## 5. 데이터 계약 및 DB 전환 후보
**4개 핵심 관리 대상은 유지하되 4개 물리 테이블·29개 컬럼에 억지로 맞추지 않는다.** 현재 구현의 DB/UUID/API wire는 전환 실증 전 보존한다. DB29 [DDL](https://github.com/ik-e/chaja-you/blob/ef66e77ba8a3834793092a747cdff7a187a95605/docs/artifacts/planning/lesson-registration-20261130/R01/db-redesign-20261206/db29-integrated-schema-v04.sql)은 물리 검증 출발 후보, 실행 대상 아님.

| 핵심 대상 | 물리 후보 | 반드시 표현할 의미 |
|---|---|---|
| accounts | id, google_sub, settings, created_at, updated_at, retired_at (6) | 계정 고유성·생애주기·실제 외부 계정 연결 권한. settings.connections는 편의 projection, 위치만으로 verified identity/권한 단정 금지 |
| lessons | id, account_id, draft, latest, applied, materials, created_at, updated_at, retired_at (9) | 정확 소유·독립 3본·자료/권리·외부 binding과 확인 사실. 연결만 확인되면 APPLIED content NULL 가능 |
| platforms | id, name, is_supported, homepage_url, created_at, updated_at (6) | 플랫폼 지원과 실제 허용/가용 분리; pinned profile/제약은 기존 registry, PL02 ID 충돌 해소 필요 |
| operations | id, account_id, type, operation, record_refs, request_key, result, created_at (8) | 필요한 REQUEST/START/END 불변 사실, 정확 causal refs, 승인·시도·effect 보호·receipt·판정과 근거, current control 별도 책임 |

**공통 보호 데이터 (물리 표현 변경으로 소실 금지):**
- 정확 외부 identity key = owner + environment + platform + verified external account + object kind + native ID + 필요한 parent/scope namespace. 활성 관리 binding은 lesson + 정확 identity + 관계 incarnation/token, exclusive/shared scope 및 권리 증거. APPLIED는 해당 binding/field/관측 anchor·시점/순서/확인값. DRAFT/LATEST에 외부 connection 복제 금지. DB29 ExternalTarget(platform_id,object_kind,external_id)만으로는 부족; 기존 RB03 exact target/binding 계약을 상속하여 그 정보를 보존하는 JSON/참조 구조 후보로 검증한다.
- 계정의 외부 연결은 실제 검증된 계정/환경/플랫폼/연결 수명 및 필요 승인 근거를 정확 참조. 단순 LOCAL/REMOTE는 보존 위치 표시일 뿐. 권한·현재 유효성은 현재 조건과 정확 기록/실행 환경에서 판단.
- 자료는 레슨 소속, immutable asset identity/content digest, media/bytes/dimensions, private locator, rights 및 보호 참조. approved material reference는 정확 incarnation 보호, raw bytes는 격리 storage. DB29 Material(id/location/filename/media_type/size_bytes)만으로 기존 rights/immutability를 대체하지 않는다.
- 준비 상태와 작업 선택/고정 입력/기록은 서로 다름. 재접속·사용자 승인 대기에 필요한 준비 후보/조건 및 정확 basis/receipt는 지속돼야 한다. 수락된 적용값은 한 번만 정본 보존; 요청 digest 또는 일반 START 존재로 대체 금지. 기록에서 진행 계산은 가능하나 실제 runtime 생존/권한과 독립.
- 명령 키, 예약/claim, actual entry/attempt, 정확 outcome/evidence, 별도 reflection과 cleanup을 표현하는 타입·인과·동시성 및 장애 복구의 충분성 검증 필요. DB29 20 START variant의 전체 END/참조/키 의미 계약 및 준비/자료의 최소 지속성 공백은 DB/API gate. 충분하지 않으면 기존 구조 재사용 또는 필요한 최소 물리 구조만 추가; table count를 검증 기준으로 삼지 않음.
- F06 내부 새 정수 ID는 1..9007199254740991 후보, index 0..max; numeric safe validation at raw JSON/API/DB boundaries, bigint seq/check. 기존 UUID/외부 provider opaque IDs는 유지하며 실제 이관 시 명시 대응 및 참조 보존. 전면 UUID→integer migration은 자동 채택하지 않음.
- 운영 기록 REQUEST/START/END 필요 사실만 append. 모든 ref는 정확 owner/type/definition/scope/cause; END→정확 START, 하나만; 명령/결정 mutation에 필요한 key. runtime owner 분리, SELECT/INSERT 제한 gateway, 임의 UPDATE/DELETE/TRUNCATE 금지. 보존·파기 정당 목적/참조/법적 의무 별도. 기존 권한·자료/불명 효과 보호 및 LC01~05 유지; 30일 일괄 삭제 금지.

### 기존 7개 transaction 의미의 유지/변경
| TX | 통합 계약 |
|---|---|
| TX01A | 검증 SSO identity/계정 및 정확 세션/receipt, provider IO 별도 |
| TX01B | 서버 접수 순서, 3본/자료/권리/receipt 원자성; 일반 stale edit 거부만 대체 |
| TX02A | 기존 준비·선택·검증된 rule/자료, 정확 review basis/receipt 유지 |
| TX02B | 원래 목표 exact partition·고정 승인·수락 원자성; 부분 및 0 수락 유지 |
| TX03A | 현재 접근·권한/정확 entry fence·claim/시도, 로컬/원격 위임; 실제 IO 밖 |
| TX04A | 독립 관측·정확 인과/순서, 결과 판정/반영 각각, late proof append |
| TX05A | 논리 종료·정확 참조/경합·권한 상실/실제 cleanup 분리, 원래 효과/근거 보존 |

## 6. 기존 API 및 구현 유지/변경 범위
RB03 40 route ID 전체를 아래 네 범주로 분류한다. 기존 endpoint/wire를 유지 가능한 한 재사용하며 실제 API 변경을 확정한 것은 아니다.
| 처분 | RB03 route IDs | 의미 |
|---|---|---|
| KEEP (14) | A04 A05 A07 A09 A14 A16 A22 A26 A28 A31 A32 A33 A34 A35 | 기존 로그아웃/조회/자료/발견/영향/구조화 목적·계약 재사용; ID/storage adapter 영향 시험 |
| REPLACE (3) | A01 A02 A03 | 자체 가입/로그인/복구를 Google 기반 흐름으로 변경; 정확 신규 path/redirect 계약·이관 별도 |
| HOLD (1) | A06 | Q06 신규 설정 mutation payload 미정; 지원 범위 확인 없이 활성화/기존 동작 확대 금지 |
| AMEND (22) | A10 A11 A12 A13 A15 A17 A18 A19 A20 A21 A23 A24 A25 A27 A29 A30 W01 W02 W03 W04 W05 W06 | 일반 저장 기준, 명령/조회 projection, exact identity/binding, 접근/정리, 승인/진입/기록; 기존 wire 의미 보호 |

현재 실제 제품 파일은 `product/lesson-registration/` 아래 기준:
- `src/lesson_registration/app/store/pg_lessons.py`: 기존 UUID, safe integer, DRAFT base/edit·receipt; DLT04/05 변경 집중. 동일 본/다른 본/receipt 의미 그대로.
- `app/store/pg_auth.py` 및 `remote/{access_bindings,bindings,browser,gateway,pg_auth_port,runtime,transport,viewer}.py`: 기존 MOCK remote W03/H6 viewer 보존, 신규 SSO/실행경로 별도.
- `app/store/{postgres,pg_works,pg_exec,pg_result,pg_retire,pg_worker}.py`, `app/{coordinator,ports,result,service,gateway}.py`: 기존 tx/receipt/claim/goal/readback/retirement 처리 재사용, DB projection과 guard 영향.
- `app/{catalog,knowledge,r02_adapter,rule_evaluator}.py`, `preparation/*`, `platforms/{kmong,soomgo}/*`, `web/js/{write,review,review-values,works,progress,result,viewer-host,auth,login,api,lessons}.js`: 플랫폼 제약/입력/검토/표시/adapter 재사용. 변경된 계약에만 대응, 기존 미확인 구현 F01~03 별도 보완.
파일 목록은 고정 제품 tree에서 확인. 모든 함수의 세부 호환/DB 교체 비용 검증은 미완료.

## 7. 집중 검증 및 검토 gate
| 판정 | 독립 근거/실행 |
|---|---|
| PASS (구조) | 이전 coverage inventory: 349 actions/176 flows/99 work/55 W, 220 direct source, 129 기타. 7/7 참조 검사. |
| PASS (구조) | RB03 40 route ID exact partition, 중복·누락 0; 기존 21 command/7 TX/41 invariant, A6 17 subcontracts/25 interfaces/17 state/55 W/39 Q/257 branch, Q06/Q39 HOLD 확인. |
| PASS (제한 모델) | [참조 10/10](validation-reference-v01.json), [상위 정책 11/11](policy-counterexamples-v01.json), [F03~05 36/36](validation-acceptance-auth-v01.json). 이력의 스냅샷 한정; 통합 전체 또는 실제 제품 PASS 아님. |
| FOUND / 설계 반영 | DB29 target identity 축소, settings 위치만 보유, 자료 권리/불변 정보 축소, per-kind key와 owner-only UNIQUE 충돌, 계정 없는 요청과 FK. 기존 정확 의미를 본문에서 유지. 구체 schema/SQL 변경 및 migration gate. |
| OPEN | PG14 실제 4/29 충분성, key/refs/writer, save admission ordering/commit/crash, effect fence, missing prepared/material/target state and payload coverage, DB/API projection. |
| OPEN | 공식 Draft2020-12 validation 및 profile/7-platform field mapping, 실제 UI critical values/F01~03 회귀, 신규 Google/local/retained auth 경로 보안. |

**사용자 요구에서 출발한 수용 기준** (공식 시험 미실행; 기존 시험의 재사용 조건):
V1 로그인/소유/재인증 및 기존 로그아웃·타 계정 차단.  
V2 순서 A→B, B가 stale edit여도 정상 저장, A replay 후 B 유지, 다른 본/고정 승인 보존, 종료 이후 부활 차단, 동일 키 다른 의미 충돌.  
V3 작성→정보 준비→전체 중요 값 미리보기→명시 승인→수락→직접 로그인/원격 MOCK→정확 접수 1건→재조회/receipt. 기존 정상 시나리오 및 입력 오류/응답 유실/부분 효과/두 계정 동일 외부 ID/다른 binding 반례.  
V4 로컬/원격 경로별 동일 exact effect, 승인 없는 전달/환경 변경/권한 상실/만료/불명 차단. 정상 종료는 필요한 임시본만 정리, 오프라인 폐기 미확인.  
V5 다른 owner/ref/type, same-key/other-kind, 잘못된 START/END/중복, ordered save 및 불명 commit, DB role 및 실제 effect fence.  
V6 DB/HTTP migration: 기존 자료/연결/승인/receipt/진행/관측/정확 APPLIED 보호, no truncation, ID/reference exact.  
V7 기존 22 product gate, common PG14 Python3.12 locked psycopg3.2.10/jsonschema4.25.1 및 기존 영향 test 재사용. 각 항목 실제 환경/스냅샷 표시. 새 경로/실제 외부/자동 모니터링 활성화 금지.

**실제 검증 근거의 한계:** 제품 기준 [PRODUCT-GATE](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/PRODUCT-GATE.md) 문서는 전체 수용 case 0/22로 명시. 별도 [독립 구현 검증](https://github.com/ik-e/chaja-you/blob/57fc468aeeca2384f1357a79a3887d4f6fff22c8/docs/artifacts/evaluations/independent/IV-IMPLEMENTATION-20261207-CODEX-20261208-09DC8D6.json) 10 pass/3 fail/1 not_run, [후보 수정](https://github.com/ik-e/chaja-you/blob/153db7c1e26e49228531491ad189c858dfbb1eb8/product/lesson-registration/evidence/R01-INTEGRATION-FIX-20261208-01.json) NOT_RUN. 기존 R05 검증 PG17은 호환성 근거, PG14 baseline 아님. 현재 connector에서 full checkout/PG14/browser 실행하지 않음. 재설계의 논리/구조 검토와 제품 검증을 혼동하지 않음.

## 8. 사용자 검토 기준 및 이후 적용
검토할 결정은 ① DLT01~06 변경 범위, ② 기존 3본·동작/권한·명령/정확 target 보존, ③ 4개 핵심 DB 대상과 최소 물리 구조 도출, ④ 기존 wire/UUID 및 per-kind key 불필요 변경 금지, ⑤ 실제 신규 경로 HOLD 유지이다. 사용자 방향과 다른 주요 변경은 이 검토 없이 확정하지 않는다.
**검토본 논리 방향은 통합되었으나 DB/API 실행 가능 상태를 확정한 것은 아니다.** 이 검토 후 실제 기존 코드와 DB/API의 최소 변경분 및 공통 PG14/MOCK 시험을 진행; 결과가 불충분한 부분만 보완. 제공자/영향 소비자의 직접 ACK와 공통 채택 전 main/공용 pin/제품은 불변.
