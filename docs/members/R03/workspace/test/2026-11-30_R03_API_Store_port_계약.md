# 레슨 저장·조회·삭제 API와 내부 계약

R03 개인 상세 설계. [OpenAPI](2026-11-30_R03_openapi.json)의 경로와 필드명은 신규 설계안이다. 기존 H1~H9는 [변경 영향표](2026-11-30_R03_FLO_API_변경영향표.md) 기준으로 병행 검토한다.

## 1. 확정 저장

예를 들어 인증 사용자가 L1의 초안 7을 확정하려면 `POST /v1/lessons/L1/revisions`에 `{"request_key":"save-27","base_revision":3,"draft_generation":7}`을 보낸다.

1. API는 인증 문맥에서 사용자 ID를 얻고, 명령 종류·키를 식별한다. 대상 L1과 기준 버전·세대 등 의미 입력을 서버에서 정규화해 digest를 만든다.
2. Store는 같은 키의 기록을 먼저 확인한다. 만료 키는 410, 다른 digest는 409, 같은 digest의 확정 영수증은 200, 진행 중인 예약은 202다. 최초 명령은 중복 예약되지 않도록 원자적으로 확보한다.
3. 예약 주체만 저장 트랜잭션에 들어간다. 소유권·예약 현재성·확정 버전과 초안 세대·필수 입력 및 자료 권리를 검사한다. 충돌한 필드를 모두 반환하고 사용자의 편집 입력을 보존한다. 확정 거절이면 명령 결과도 기록해 계속 reserved로 남지 않게 한다.
3-1. **같은 내용 확정(no-op, R02 비교 범위 수용)** — 기준 버전·초안 세대가 맞으면 열린 초안의 정규화 콘텐츠를 최신 확정본과 비교한다. 정규화는 객체 키 정렬·배열 순서 유지이고 자료 참조를 포함한다. 시각·`edit_id`·세대 같은 시스템 값은 콘텐츠에 넣지 않으므로 비교에서 빠진다. 첨부 순서처럼 게시 결과에 영향을 주는 값이 다르면 변경이다. 같으면 새 버전 없이 `422 VALIDATION_FAILED` + `reason=no_change`를 돌려주고, 초안은 열린 상태로 두며, 명령은 `rejected`로 기록한다(같은 키 재전송은 같은 422). 최초 확정은 비교하지 않는다.
4. 초안 내용과 첨부 참조로 레슨당 최신본 한 건을 교체하고 최신 참조 갱신·해당 초안 확정·영수증 기록을 함께 커밋한다. 최초 성공 응답은 `201 {"command_id":"C27","state":"committed","lesson_id":"L1","revision":4,"confirmed_at":"2026-11-30T05:20:00Z"}`다(`confirmed_at`은 R04 합의). 최초 확정은 기준 버전 0(DB는 NULL)에서 버전 1로 진행하고, 이때 OBJ.LESSON이 생긴다(B.SAVE_NEW).
5. 커밋 전 장애는 전체 롤백하며 사전 예약의 결과를 조회한다. 지연 커밋을 차단하고 미반영을 입증한 경우에만 no_commit_proven을 기록한다. 커밋 후 응답 유실은 같은 키로 영수증을 복구한다. 30일 이후의 처리와 중단 지점별 합격 조건은 [검증 사례](2026-11-30_R03_오류복구_검증사례.md)를 따른다.

## 2. 흐름별 Store·port 경계

### 신규·재사용 경계 (11/30 R02 회신으로 합의)

R02는 실제 코드 대조 결과를 수용해 재사용과 신규를 다음처럼 구분했다. 현행 `sources`는 불변 삽입 자료이며, 기존 설계 후보의 `sources.content/revision/draft`를 현행 제품 컬럼으로 보지 않는다.

| 구분 | 항목 |
|---|---|
| 기존 제품 코드 재사용 | `jobs`의 `(owner_ref, request_key)` 중복 방지와 `request_digest` 비교 패턴, `BEGIN IMMEDIATE` 트랜잭션 경계 |
| 신규 구현 | 최신본 테이블과 레슨당 한 행 제약, `draft_generation`, 영수증 만료·410 처리와 만료 키 최소 기록, 다중 필드 `conflicts` 응답 |

R02는 커밋 전후 원자성 합격 기준과 "실제 충돌한 항목만 담는 `conflicts`" 계약으로 진행한다. R02가 확인을 요청한 세 항목에 대해 R03은 아래와 같이 결정했다.

### R03 결정 — 명령 기록과 레슨 버전의 물리 구조

**상태: R02 합의 완료 (11/30 3차 회신).** R02는 아래 항목을 모두 DB 설계와 검증 시나리오에 반영하기로 했다. 물리 테이블명과 초안 보관 위치는 R02 설계안을 받은 뒤 OpenAPI 필드명과 맞춘다.

- **만료 키 최소 기록은 `jobs`가 아니라 신규 `commands` 테이블에 둔다.** `jobs`는 PK가 `registration_id`인 등록 수락 전용 행이라 저장·삭제 등 다른 명령 종류를 담을 수 없다. `commands`는 `(owner_ref, kind, request_key)`에 유일 제약을 둔다.
- **`commands` 필드**는 `command_id`(PK), `owner_ref`, `kind`, `request_key`, `request_digest`, `state`(`reserved`·`committed`·`rejected`·`expired`), `receipt_ref`, `created_at`, `confirmed_at`, `expires_at`(= `confirmed_at` + 30일)이다.
- **만료 판정은 시간 기준이다.** `expires_at`이 지나면 정리 작업의 실행 여부와 관계없이 조회·재전송 모두 410을 반환하고 추가 쓰기는 0회다. 정리 작업은 같은 행을 삭제하지 않고 `state='expired'`로 바꾸며 `receipt_ref`·`request_digest`를 비운다. 그래서 정리와 재전송이 겹쳐도 키가 신규로 보이는 순간이 없다. 남는 최소 기록은 `command_id`, `owner_ref`, `kind`, `request_key`, `state`, `expires_at`이다. `reserved` 행은 정리 대상이 아니며 지연 커밋 가능성이 해소될 때까지 유지한다. 미해소 권리·감사 참조는 그 보존 의무에 따른다.
- **최소 행의 삭제 조건**: 그 주체가 해당 키를 다시 제출할 수 있는 동안 유지한다. 주체가 영구 폐기돼 같은 식별자로 복구·재사용·지연 처리될 수 없고 관련 참조가 해소된 경우에만 삭제한다. 단순 로그아웃·비활성화·레슨 삭제는 삭제 조건이 아니다.
- **레슨 버전은 기존 `sources`와 분리한 신규 테이블로 둔다.** `lessons`는 안정된 `lesson_id`, 최신 확정 버전 포인터, 마지막 편집 세대를 가진다. ADR-004에 따라 `lesson_revisions`는 lesson_id가 기본 키이고 확정할 때마다 revision을 증가시키며 한 행을 교체한다. 업무 기준 식별에 필요한, 원문은 기존 불변 `sources`의 `source_id`를 참조할 수 있다. 레슨당 현재 초안 한 건은 기준 버전·`draft_generation`·내용과 함께 보관한다. 수락한 업무의 첨부 참조는 승인 범위에 고정한다. 최초 확정 전 최신 포인터는 비어 있다. 편집 세대는 초안 정리 뒤에도 재사용하지 않는다. 테이블명과 초안 보관 위치(별도 테이블 또는 `lessons` 컬럼)는 R02 물리 설계 범위다.
- **원자성 합격 기준은 R02 제시안 그대로 확정한다.** 커밋 전 실패하면 최신본 3, 초안 복구 가능, 버전 4·확정 영수증 각 0개다. 커밋 후 응답만 유실되면 같은 키 조회에서 버전 4 영수증을 반환하고, 버전 4·영수증은 각 1개다.
- **`conflicts`**: DB가 실제 불일치 항목의 `field/expected/current`를 반환하면 API 변환에 충분하다. 두 축이 모두 어긋나면 두 항목을 함께 담는다.
- 명령 예약은 선행 커밋한다. 확정 트랜잭션은 예약 소유·현재성 및 버전·세대를 재검사한 뒤 최신본 교체, 최신 참조 변경, 해당 초안 정리, 영수증 확정을 함께 커밋한다. 기존 SQLite의 BEGIN IMMEDIATE 경계를 재사용할 수 있다. 커밋 전 실패 시 이 네 변경은 모두 롤백되고 선행 예약은 복구 대상으로 남는다.

| 흐름과 공통 업무 | API → 내부 계약의 입력 | 출력·원자성·실패 조건 |
|---|---|---|
| FLO-01 · SW-01,02,04~07,35 | 초안 저장은 owner·lesson·기준 버전·편집 세대·내용·키, 확정 저장은 같은 초안 식별값과 키 | 반복 자동저장은 세대로 동시성을 검사한다. 명시적 임시저장에 영수증을 적용하는 범위는 IF-02 협의 중이다. 최신 확정본은 확정 명령만 갱신한다. 조회는 소유자 범위 내 현재 초안 또는 최신 확정본을 반환한다. |
| FLO-02 · SW-03,06~08,35,36 | 내부 삭제 영향 조회 → 영향 참조·기준 버전·명시 승인과 관리 종료 요청 | Store가 권리·보존·진행 업무·연결을 다시 확인한다. 영향이 달라지면 409 후 재검토한다. 내부 상태와 명령 영수증만 원자 갱신한다. ADR-004에 따라 일반 과거 본문 열람은 현행 범위에서 제외한다. |
| FLO-03 · SW-09~29,34 | I2에 목표·입력 버전·준비 세대·규칙 버전을 전달한다. I3 인증 후 승인 대상을 고정하고 I4에 수락된 목표와 실행 범위를 전달한다. | 오래된 준비 결과를 무시한다. 수락 시 정확한 목표와 승인값을 고정하고 실행 전 효과 범위를 원자 예약한다. 목표별 실행 종료와 효과 판정을 따로 기록한다. |
| FLO-04 · SW-09,10,17,21~24,28,29,34 | 삭제 대상의 계정·객체·영향 참조·승인 digest를 대조한 뒤 mock 삭제 접수 | Store가 승인·접수·키를 결합하고 효과 예약 후 I4를 호출한다. 독립 관측 근거로 판정한다. 404 단독 또는 불명 상태에서는 재삭제하지 않는다. |
| FLO-05 · SW-03,17,28~32,34,35 | 저장된 결과 조회와 새 읽기 요청을 구별한다. effect 조회는 해당 목표의 정확한 effect_id가 필수다. | 읽기 권한·목적을 검사하고 조회 시도와 관측을 연결한다. 최신 조회 실패를 따로 기록하고 마지막 정상 관측을 보존한다. |

## 3. I3·I4 재사용과 R05 확인 사항

### 11월 30일 독립 모의 검증 기록

임시 SQLite DB에서 [계약 모형](r03_store_contract_probe.py)을 실행했다. 버전 삽입·최신 참조 변경·초안 정리·영수증 작성 직후 각각 예외를 발생시켰고, 별도 연결에서 네 경우 모두 최신 3·초안 7·버전 4 없음·예약 유지가 관측됐다. 커밋 직후 응답을 버리고 같은 키를 재전송하자 200과 버전 4가 반환됐고 버전 4 행은 1개였다. 고정된 정수 일수 기준 만료 경계(30일) 및 영수증 정리 뒤(31일)에 각각 410이며 버전 추가는 없었다.

OpenAPI 본문 스키마 예시 6개로 효과 조회의 effect_id 필수 조건, STALE_REVISION의 비어 있지 않은 conflicts, 410의 고정 오류 코드를 확인했다. 추가로 만료 경계에서 연결 두 개로 정리 선점과 재전송 선점을 각각 시험했다. 두 경우 모두 첫 트랜잭션 커밋 전 두 번째 연결의 쓰기 잠금 시도는 SQLITE_BUSY였고, 커밋 뒤 잠금 재획득에 성공했다. 재전송 판정은 모두 410, 최종 명령 행 1개(만료·영수증 없음), 버전 4 행 1개였다. 이 결과는 즉시 잠금 실패 후 재획득하는 독립 SQLite 모형에 해당한다. 제품 Store의 잠금 대기·오류 처리, 실제 HTTP 및 R05 연동은 미검증이다.

- **I3 인증** — 기존 H6의 open/refresh/finish/close와 세대 검사를 재사용한다(실제 코드로 확인). 신규 객체의 계정·대상 검증도 그대로 쓴다. 기존 객체를 고르는 인증과 삭제 대상 검증은 신규다. Viewer grant는 서버가 `AuthResponse.grant`로 반환하고, 동일 출처 메모리 보관은 R04·R05 쪽에서 확인한다. 만료·세대 교체·종료 시 런타임 통지와 정리 증거는 IF-06 검토 항목이다.
- **I4 실행** — H7 커밋 후 디스패치, I4 1회 호출, 효과 키 예약, 한 번만 쓰는 permit, `EFFECT_UNKNOWN` 펜스, 시작 시 재개 금지를 재사용한다(실제 코드로 확인). 외부 호출은 Store 트랜잭션 밖에서 수행한다. **목표별 부분 성공은 목표 1개 = 등록 1건으로 매핑한다(R03 결정).** 신규로 만들 것은 레슨 단위 상위 묶음 조회와 외부 삭제 동작이다. 실행 보고서의 필드와 실패 후 관측 가능 범위는 IF-05 검토 항목이다. `remote/`는 아직 비어 있어 R05 구현체는 검증하지 못했다. 근거: [실제 코드 대조 §5](2026-11-30_R03_실제코드_대조.md)
- R02는 물리 저장·키 보존과 준비 결과, R04는 UI 응답, R05는 mock 실행·인증 인계를 대조한다. 이 문서의 API와 port는 구현 전 초안이며 공식 인계 경로와 적용 TASK는 별도 확인 상태다.

## 4. R05 협의 결정 — 완료 증거·불명 처리·접근 상태 (IF-05·06·08, 12/01)

R05의 7개 플랫폼 통합 검토 요청에 대해 R03이 먼저 정한 구조다. R05·R04·R01의 ACK 전이며 플랫폼별 신호 값은 R05가 채운다. 필드는 [OpenAPI](2026-11-30_R03_openapi.json)의 `Snapshot`·`EvidenceBinding`·`AccessState`에 반영했다.

**처리 순서:** 계정 일치 → 작업 권한 → 외부 쓰기 → effect 판정 → 종료 시 접근 차단 → 세션 폐기.

### 4-1. 완료 증거 (IF-05·08)
- 목표별로 `effect_kind`(`submitted`·`saved`·`published`·`added`·`refreshed`)를 구분한다. `added`는 기존 프로필·목록에 대상이 새로 생긴 것(숨고 서비스, 프람피 분야), `refreshed`는 기존 게시물의 노출 갱신(뮬 최신글 올리기)이다. 접수 `confirmed`가 승인·공개를 뜻하지 않고 추가가 설정 저장을 뜻하지 않는다. 반영본은 `confirmed`인 필드만 갱신한다.
- R05 답변(12/01)의 플랫폼별 증거 후보는 `EvidenceBinding.source`로 담는다: 크몽·탈잉은 접수 알림·심사 이력, 숨고는 등록 목록 전후 대조(설정 저장은 별도), 프람피는 저장값 재확인, 뮬·힙합플레이야는 새 게시물 ID와 상세 화면, 힙합LE는 직접 제출이며 게시 증거가 있을 때만 확인한다. 7곳 모두 `work_permission=granted`의 독립 근거는 아직 없어 외부 쓰기는 직접 제출 안내로 전환된다. 조회 기한·횟수는 미정이며, 미정인 동안에도 `none_confirmed` 자동 승격 없이 직접 확인 안내를 유지한다.
- `confirmed`는 검증된 외부 계정 참조, 정확한 대상 ID, 이번 시도와의 연결(`attempt_linked`)을 모두 가진 독립 관측이 있을 때만 가능하다. 목록 표시·임시저장 표시·기존 유사 글·이전 심사 이력·같은 이름의 행은 관측으로 남기되 `attempt_linked=false`이고 판정은 `unknown`이다.
- `none_confirmed`는 허용된 조회에서 미발생을 입증했을 때만 쓴다. 근거 없이 `unknown`을 바꾸지 않는다.
- 차자유 내부의 수락 불명(명령 영수증 202·410)과 외부 플랫폼 효과 불명(`effect`)은 별개의 필드다.
- R05에 요청: 플랫폼별로 "이번 시도와의 연결 근거"로 인정할 관측 종류(크몽 접수 알림, 숨고 추가 전후 목록 대조 등).

### 4-2. UNKNOWN 유지와 자동 재실행 차단 (IF-05·08)
- **외부 쓰기 전에 `unknown`과 펜스를 먼저 커밋한다.** 그 뒤 외부를 호출하므로 호출 직전·직후·응답 유실 어느 시점에 죽어도 같은 효과 키의 외부 쓰기는 다시 일어나지 않는다. 서버 재시작·재개·네트워크 재시도·같은 `request_key` 재전송은 현재 상태만 반환한다.
- 펜스 중에는 읽기 전용 조회만 허용한다. 펜스는 `confirmed`(늦은 증거) 또는 `none_confirmed`(미발생 입증)로 판정이 바뀔 때만 풀린다. 이미 종료된 실행에도 결과만 보완하고 종료 상태는 바꾸지 않는다.
- `none_confirmed`가 돼도 같은 요청과 같은 수락 작업은 재실행하지 않는다. 강사가 새로 승인해 수락된 새 작업으로만 다시 실행한다(제품은 같은 대상·단계의 효과 키를 새 수락 작업에서 다시 예약한다. 12/01 코드 대조). `unknown`인 동안 "다시 시도"는 막고 확인 가능한 경로를 안내한다.
- 일괄 작업에서 A `confirmed`·B `unknown`이면 B만 펜스·조회한다. 계정 한도·공유 프로필·권한이 겹치면 독립성이 입증될 때까지 A의 후속 쓰기도 보류한다.
- 조회 기한이 지나도 `none_confirmed`로 자동 승격하지 않고 강사 직접 확인 안내로 전환한다. 기한과 조회 횟수는 R05, 안내 문구는 R04와 맞춘다.
- 알려진 보수성: 외부 호출 전에 죽으면 실제 쓰기가 0회여도 `unknown`으로 남고, 읽기 조회로 `none_confirmed`를 입증해야 새 키로 진행할 수 있다.

### 4-3. 계정·권한, 접근 차단·세션 폐기 (IF-06)
- `account_check`(`matched`·`mismatched`·`unverified`)와 `work_permission`(`granted`·`denied`·`unverified`·`not_applicable`)은 서로 암시하지 않는다. 로그인이나 작성 화면 접근만으로 `granted`가 되지 않는다. `mismatched`이면 권한은 `not_applicable`이고 효과는 `not_attempted`다.
- 권한이 `granted`가 아니면 외부 쓰기를 시작하지 않고 "추가 조치 필요"와 직접 제출 안내를 전달한다. 판정은 세션 세대(`session_generation`)에 묶여 세대가 바뀌면 무효다.
- `access_block`(`blocked`·`not_blocked`)과 `session_revoke`(`confirmed`·`pending`·`failed`·`not_started`)는 따로 전달한다. 폐기 진행(`confirmed`·`pending`·`failed`)은 `blocked`일 때만 가능하다. 차단되면 남은 permit도 무효이고 새 쓰기를 막는다. `pending`은 "접근 차단됨, 정리 확인 대기", `failed`는 폐기 재시도와 직접 로그아웃 안내다.
- 플랫폼 자체의 로그아웃 신호와 섞지 않는다. 비밀값은 앱 저장·로그·URL에 두지 않고 상태 코드와 ID만 전달한다.
- R05에 요청: 플랫폼별 `work_permission=granted` 근거. R04(원민님)에 요청: SEQ-002에 권한 신호 추가, "차단됨·정리 대기" 분기 추가.

### 4-4. 12/01 검증 기록
- OpenAPI `Snapshot` 예시 13개를 JSON Schema로 판정했다. 연결된 증거의 `confirmed`·사유와 펜스를 가진 `unknown`·계정 불일치 시 권한 `not_applicable`·차단 후 폐기 대기는 통과했고, 증거 없는 `confirmed`·목록 표시만 있는 `confirmed`·펜스 없는 `unknown`·사유가 있는 `confirmed`·불일치 계정의 권한 `granted`·효과 시도·차단 없는 폐기 대기는 거부됐다. 권한 `unverified`일 때 효과를 `not_attempted`로 강제하는 규칙은 세션 세대에 따라 달라 스키마가 아니라 실행 순서 규칙으로 둔다.
- [효과 펜스 모형](r03_effect_fence_probe.py)에서 호출 직전·직후 중단 후 재시작해 같은 키를 3회 재전송해도 외부 쓰기는 각각 0회·1회로 늘지 않았다. 늦은 증거 반영, `none_confirmed` 후 같은 키 재실행 금지와 새 키 실행, 권한 미확인 시 시작 안 함을 확인했다. 이는 독립 SQLite 모형이며 제품 Store·HTTP·실제 플랫폼 동작은 미검증이다.

## 5. 임시저장 응답이 끊긴 뒤의 동작 (R02 12/01 15:14 질문, R03 결정)

R02의 14:48 제안(자동저장과 명시적 임시저장은 같은 경로, 영수증 없음, 초안 세대로 판정, 확정 저장·관리 종료만 영수증 유지)을 기준으로 한다. 명시적 임시저장의 영수증 여부는 R02·R04 합의 전이며, 아래 규칙은 영수증 없이 성립한다.

**서버 규칙 (`PUT /v1/lessons/{id}/draft`)**
- 요청 세대가 현재 세대와 같으면 저장하고 세대를 1 올린다.
- 현재 세대가 요청 세대+1이고 정규화한 내용이 같으면 추가 쓰기 없이 현재 초안을 `200`으로 반환한다(저장은 됐고 응답만 유실된 경우).
- 그 밖에는 `409 STALE_REVISION`. `conflicts`는 `draft_generation`의 `expected`·`current`이고 서버 초안은 바뀌지 않는다.
- `save_token`은 영수증이 아니다. 초안에 마지막 값 하나만 남고, 재조회한 초안이 내 이전 저장인지 구분하는 데만 쓴다.

**재조회 판정 (R04 화면이 따르는 규칙)**
| 재조회 결과 | 판정 | 화면 |
|---|---|---|
| 서버 초안이 내가 보낸 값과 같음 | 저장됨 | '임시저장 완료'를 표시하고 그 요청의 로컬 사본만 정리 |
| 값은 다르지만 `save_token`이 내가 보낸 이전 저장 | 내 저장이 먼저 반영됨(그 뒤 입력이 더 있음) | 서버 세대를 기준으로 이어서 저장 |
| 값이 다르고 `save_token`도 모르는 값 | 다른 화면의 저장(충돌) | 로컬 입력 보존, 서버 초안과 비교해 사용자가 선택 |
| 재조회 실패 | 확인 불가 | '임시저장 완료'를 표시하지 않고 로컬 입력 보존, 나중에 재시도. 서버 변경 없음 |

**검증:** [독립 SQLite 모형](r03_draft_resume_probe.py) 5건 통과 — 응답 유실 후 같은 내용 재전송(쓰기 1회 유지), 유실 후 추가 입력(409 한 번 후 이어 쓰기), 다른 화면 선저장(서버 값 유지·로컬 보존), 재조회 실패(쓰기 0회 추가), 다른 화면의 동일 내용(추가 쓰기 없음). 제품 API·HTTP는 아직 없어 미검증이다.

## 6. 제품 코드 대조 — 외부 호출 전 효과 기록 순서 (12/01)

**결론: 제품은 외부 쓰기 전에 효과를 커밋하고, 중단 후 재개하지 않는다. 우리 규칙과 같은 방향이다.**

| 규칙 | 제품 코드 | 판정 |
|---|---|---|
| 외부 호출 전에 효과를 먼저 커밋 | `admit`이 한 트랜잭션에서 효과 키를 `reserved`로 예약하고 한 번만 쓰는 permit을 발급한다. 외부 호출(`dispatch`)은 그 뒤에 permit을 소모하고 트랜잭션 밖에서 호출한다. | 일치 |
| 호출 중 중단·응답 유실 시 `unknown` 유지 | `dispatch`가 예외를 받으면 `EFFECT_UNKNOWN`으로 펜스한다. `reserved`와 `unknown`은 모두 미해결로 취급해 작업을 `done`이 아닌 `stopped`로 끝낸다. | 일치 |
| 재시작 시 재개 금지 | `recover`가 시작 시 실행 중이던 작업을 펜스하고 중지하며 재개하지 않는다. | 일치 |
| 같은 효과 재예약 차단 | `absent`가 아닌 상태(`reserved`·`unknown`·`confirmed`)에서 다시 예약하면 `DUPLICATE_RISK`로 거부한다. | 일치 |
| 늦은 증거로 보완 | 종료된 작업에도 읽기 증거로 효과 상태를 `confirmed`·`absent`로 갱신하고 작업을 다시 열지 않는다. | 일치 |

**차이 두 가지**
1. 상태 이름: 제품은 호출 전 `reserved`, 판정 불명이 되면 `unknown`이다. 우리 모형은 처음부터 `unknown`이다. 둘 다 미해결이고 최종 결과 코드는 `EFFECT_UNKNOWN`이라 동작은 같다. OpenAPI의 `unknown`은 `reserved`와 `unknown`을 합친 외부 표현으로 둔다.
2. 재실행 단위: 제품은 `absent` 이후 같은 대상·단계의 효과 키를 새 수락 작업에서 다시 예약한다. 우리 4-2는 "새 승인·새 작업"으로 표현을 맞췄다.

**실행 확인:** 기존 `r03-app` 시험 210건이 통과했다(코드 수정 없음). 관련 시험은 `test_lost_after_effect_keeps_unknown_and_never_redispatches`, `test_worker_crash_then_recover_stops_and_keeps_unknown`, `test_after_unknown_stop_no_new_effect_by_any_key`다. 제품에는 `AccessState`(계정·권한·차단·폐기)와 `EvidenceBinding` 필드가 아직 없다. 이 두 가지는 구현 차이로 남는다.

## 7. 독립 설계 v0.11 대조 반영 (12/02, R01 독립안 기준)

R01의 독립 설계 v0.11과 기준선 v1.0을 R03 설계와 대조했다. 아래는 독립안을 따라 반영한 것과 독립안도 조건부·보류로 둔 것의 구분이다. 독립안은 팀 합의 전 후보이고, 이 반영은 R03 설계 문서와 OpenAPI의 변경이다.

### 7-1. 목표 판정 `failed` 추가 (반영 완료)
- 공통 설계의 목표 달성 결과(ST03)는 `UNDETERMINED·CONFIRMED·FAILED·UNKNOWN·NOT_REACHED`다(W04 의미 보완 검토). R03의 `goal_verdict`·`verdict_counts`는 `FAILED`를 빠뜨리고 3종이었다. 공통 설계 값의 누락이므로 보완한다.
- `goal_verdict`는 `confirmed·unknown·not_reached·failed`이고, 종료 전(`UNDETERMINED`)은 `null`이다. `verdict_counts`에 `failed`를 추가했다.
- 판정 기준: `confirmed`는 필요한 증거 충족. `failed`는 시도했고 독립 관측으로 미달성이 입증됨. `not_reached`는 시도하지 않았거나 부분 효과도 없음이 입증됨. 근거가 부족하면 `unknown`이며 `failed`·`not_reached`로 승격하지 않는다. 실패를 불명이나 미도달로 합치지 않는다.
- 제품 계약의 `goal_verdict`는 아직 3종이라 제품 쪽 변경이 필요한 구현 차이다. R05가 `failed`의 증거가 될 관측을 제시하기 전에는 실제로 `failed`로 판정되는 경우가 거의 없다.
- 검증: [요약 모형](r03_goal_summary_probe.py) 10건 통과. 판정별 수가 종료된 수락 목표의 실제 판정과 같은지까지 확인하도록 불변식을 강화했고, `failed`를 `unknown`으로 집계한 요약은 거부된다.

### 7-2. 공통 상태 축과 R03 필드 대응 (초안)
공통 설계의 상태 축(ST01~ST16, W04)과 R03 필드를 대조했다. 이름과 값 정의를 원문에서 확인한 대응이다.

| 공통 상태 축 | R03 필드 | 대응과 차이 |
|---|---|---|
| ST01 `work_phase` PREPARING·ACCEPTED·EXECUTING·VERIFYING·ENDED | `acceptance_state`·`job_state` | 미수락=PREPARING, `active`·`stopping`=EXECUTING, `done`·`stopped`=ENDED. ACCEPTED·VERIFYING은 R03에 별도 값이 없다. |
| ST02 `attempt_status` NOT_ATTEMPTED·ATTEMPTED·UNKNOWN | `Snapshot.effect` | `not_attempted`=NOT_ATTEMPTED. R03 `effect`는 시도 여부와 관측 결과를 한 값으로 합쳤다. |
| ST03 `goal_result` | `goal_verdict` | 7-1에서 일치시켰다. |
| ST04 `query_result` UNDETERMINED·RETURNED·BLOCKED·ERROR·UNKNOWN·NOT_REACHED | `unknown_reason=lookup_failed`, 관측 요청 Job | 조회 처리 결과를 별도 값으로 전달하지 않는다. BLOCKED·ERROR를 구분하지 못한다(차이). |
| ST05 `applicability` | 없음 | R03 `Snapshot`에 적용 가능성 값이 없다(차이). |
| ST06 `observation_status` NOT_CHECKED·PRESENT·ABSENT·UNKNOWN | `effect`의 `confirmed`·`none_confirmed`·`unknown` | `confirmed`≈PRESENT, `none_confirmed`≈ABSENT. |
| ST07 `external_submission` | `effect_kind=submitted` | 접수 효과. WITHDRAWN(철회)에 해당하는 값은 없다. |
| ST08 `external_review` PENDING·APPROVED·REJECTED | 없음 | 심사 결과를 효과로 전달하지 않는다(차이). R05는 승인·공개를 접수와 별도 결과로 본다. |
| ST09 `external_visibility` | `effect_kind=published` | 노출 효과. |
| ST10 `external_operation` ACTIVE·INACTIVE | 없음 | 활성 여부 값이 없다(차이). |
| ST15 `session_usability`·ST16 `session_disposal` | `access_block`·`session_revoke` | `blocked`=UNUSABLE. `session_revoke`의 `confirmed`·`pending`=DISPOSED·PENDING이고 R03은 `failed`·`not_started`를 더 가진다. |

`effect_kind`의 `added`·`refreshed`·`saved`에는 대응하는 공통 상태가 없어 R03이 추가한 구분이다. 차이 4건(ST04 BLOCKED·ERROR, ST05, ST08, ST10)은 R05·R04와 필요성을 확인한 뒤 보완 여부를 정한다. 독립안이 효과 판정에 둔 "분쟁"(상충 증거)도 R03은 별도 값이 없고 `unknown`으로 처리한다.

### 7-3. 독립안도 조건부·보류로 둔 항목 (변경하지 않음)
- **`edit_id`**: 독립안은 세대 번호가 단조 증가하면 재생성된 편집 문맥을 보호하고, 요청에 `edit_id`를 넣는 것은 필요할 때만 통합 후에 정한다고 했다. R03은 세대 번호를 재사용하지 않으므로 요청에 넣지 않는다. 서버가 발급하는 `Draft.edit_id`는 응답에 유지한다.
- **초안 폐기 API(독립안 A13)**: 독립안의 후보이며 R03 15개에 없다. R04 화면에 폐기 동작이 있을 때 둔다. 그 전까지 보류한다.
- **독립안 API 43개 중 R03 15개 외 나머지**(계정·세션·자료·외부 계정·연결·삭제 등): 독립안도 상당수를 provider·실제 계약 미확정으로 둔다. 필요성(기준선 V03)을 기능별로 따져 필수·보류·제외로 나누는 것은 별도 작업이다.
