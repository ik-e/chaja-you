# R01 독립 외부 연동 설계 v0.1 (2026-12-01)
상태: 독립 논리 계약/선택 모의 검증 후보. 실제 외부 실행 및 통합 승인 아님. 기준 1058c964d0753863b4f4643c6898f1ab9b92ac9a. [서비스 처리 v0.2](R03-INDEPENDENT-SERVICE-PROCESS-DETAIL.md) · [데이터 계약 v0.5](R02-DATA-CONTRACT-V05.md). R05 최신 독립 상세안을 대체·채택하지 않고 공통 기준선 J06/J16·최신 overlay·기존 I1~I5/H6/H8에서 도출. 실제 플랫폼 약관/권한/경로 재조사 및 R05 대조는 별도.

## 1. 플랫폼별 대상 및 업무 목표
| 플랫폼 | 대상 | 정확 식별/범위 후보 | 별개 효과 | 금지 추정 |
|---|---|---|---|---|
| PL01 크몽 | PRODUCT | 관리 상품 ID와 공개 ID의 검증된 대응; 제출안 ID/접수 식별 별도 | 상품 생성·저장·심사 제출·실제 공개는 별개의 효과 | 상품이 존재하거나 승인 전/임시저장 표시만으로 이번 제출 확정 금지 |
| PL02 탈잉 | CLASS | 클래스 ID와 튜터/센터 관리 관계; 일정은 별도 자식 범위 | 클래스 생성·심사 제출·일정·공개/신청 독립 | 클래스/일정/튜터 프로필 삭제 혼동 금지 |
| PL03 숨고 | SERVICE_RELATION | 정확 고수 프로필+서비스 식별 관계; 공유 프로필 범위 별도 | 서비스 추가와 설정 저장 구별; 대표 서비스는 별도 효과 | 프로필 전체/다른 서비스 변경 금지; 공개/요청 수신 추정 금지 |
| PL04 프람피 | FIELD_RELATION | 정확 전문가 프로필+레슨 분야 식별 관계 | 분야 추가와 소개·가격·커리큘럼 저장 구별 | 분야 제거 기능 자체 미확인; 프로필 삭제로 대체 금지 |
| PL05 뮬 | POST | 정확 게시판+게시물 ID 및 작성 계정; 목록/상세 대응 | 신규 게시·수정·동일 게시물 갱신 구별; 갱신 한도/비용 검증 | 끌어올리기 효과 실제 미검증; 재게시/신규 생성으로 대체 금지 |
| PL06 힙합플레이야 | POST | 정확 게시판+게시물 ID 및 작성자/관리 권한 | 게시 및 공개 확인; 수정/삭제 기능 미확인 | 공개 목록 조회만으로 관리 권한 추정 금지 |
| PL07 힙합LE | POST | 정확 레슨 분류+게시물 ID 및 작성자/관리 권한 | 게시 및 공개 확인; 수정/삭제 기능 미확인 | 공개 정보만으로 대행 허용/관리 권한/접수 추정 금지 |

기존 공통의 7×4=28 업무 행(23 기능 근거, 5 미확인)과 34 세부 목표를 그대로 보전. 기능 조사 근거는 실제 지원·허용·실행·완료 확인과 별개다. 모든 실제 실행 HOLD. 필드 243행의 기존 매핑 참조는 유지하며 native schema/selector 검증을 주장하지 않는다.

| 목표 | 플랫폼 | 정확 목적 | 효과 의미 | 완료 조건 | 근거 수준/미확인 |
|---|---|---|---|---|---|
| PL01-R01 | 크몽 | 전문가의 신규 상품 생성 및 해당 입력안의 심사 제출까지. 실제 심사 승인·판매·공개는 별도 목표. | CREATE+SAVE+SUBMIT | P01+P02+P03+P04+P05 + 신규 인과 추가 근거 | observed_related_ui_and_report; 새 작업의 실제 접수·영구 상품 ID·공개 확인 및 권한 |
| PL01-U01 | 크몽 | 재심사가 요구되는 변경안의 저장 및 해당 변경안 심사 제출; 공개 갱신은 별도 목표. | SAVE+SUBMIT | P01+P02+P03+P04+P05 | documented_and_reported; 심사 중 편집 가능 범위·수정 이후 노출·갱신 전용 절차 |
| PL01-U02 | 크몽 | 사용자가 요구한 정확 관리/공개 범위에서 변경값 반영. 공개 목표인 경우 P06도 별도 필수. | SAVE | P01+P02+P03+P04 (+P06 공개 목표) | documented_and_reported; 심사 중 편집 가능 범위·수정 이후 노출·갱신 전용 절차 |
| PL01-U03 | 크몽 | 승인된 공개 대상 항목의 실제 공개 반영. | SAVE | P01+P02+P03+P04+P06 | documented_and_reported; 심사 중 편집 가능 범위·수정 이후 노출·갱신 전용 절차 |
| PL01-D01 | 크몽 | 정확 상품의 삭제. 판매 중지와 별개. | DELETE | P01+P02+P07 | observed_control; 상태별 허용·삭제 성공 및 재개/복구 조건 |
| PL01-Q01 | 크몽 | 요청한 상품 관리 정보 또는 공개 상세 및 해당 범위 상태. | READ | P01+P02+P08+P09 | observed; 관리 대상 및 공개 ID의 대응, 접근 범위와 정확한 현재 상태 |
| PL02-R01 | 탈잉 | 신규 클래스 생성 및 해당 클래스 심사 제출. 오픈·일정 등록·신청 가능은 별도 목표. | CREATE+SAVE+SUBMIT | P01+P02+P03+P04+P05 + 신규 인과 추가 근거 | observed_related_ui_and_documented; 실제 제출·심사·오픈/일정의 결과 |
| PL02-U01 | 탈잉 | 동일 클래스에서 허용되는 내용 변경 및 재심사 제출. | SAVE+SUBMIT | P01+P02+P03+P04+P05 | documented_and_reported; 상태별 수정 범위·오픈/재심사 노출·별도 갱신 |
| PL02-U02 | 탈잉 | 승인된 클래스 관리 정보 변경. 실제 공개가 목표이면 공개 정보 갱신 변형 선택. | SAVE | P01+P02+P03+P04 | documented_and_reported; 상태별 수정 범위·오픈/재심사 노출·별도 갱신 |
| PL02-U03 | 탈잉 | 승인된 클래스 공개 항목의 실제 변경. | SAVE | P01+P02+P03+P04+P06 | documented_and_reported; 상태별 수정 범위·오픈/재심사 노출·별도 갱신 |
| PL02-D01 | 탈잉 | 정확 클래스 삭제. 튜터 프로필/공유 이력 삭제 및 운영 중지와 구별. | DELETE | P01+P02+P07 | observed_control; 삭제 허용 상태·실제 결과와 연결 일정의 효과 |
| PL02-Q01 | 탈잉 | 요청된 클래스 상세·심사·운영·공개/일정 정보 범위. | READ | P01+P02+P08+P09 | observed; 정확 ID·권한 및 공개 상태/노출 대응 |
| PL03-R01 | 숨고 | 정확 고수 프로필 아래 승인한 제공 서비스 추가 및 해당 서비스의 필요한 설정 저장. 공통 프로필 정보는 승인 범위에 포함될 때만. | ADD_RELATION+SAVE | P01+P02+P03+P04 + 신규 인과 추가 근거 | documented_and_observed_control; 최초 프로필 등록·실제 서비스 추가 성공 및 고유 식별 |
| PL03-U01 | 숨고 | 정확 제공 서비스 또는 명시 승인된 프로필 정보 수정. | SAVE | P01+P02+P03+P04 | observed_control_and_documented; 저장 결과, 공유 필드 변경 영향, 세부 설정 허용 |
| PL03-D01 | 숨고 | 해당 프로필과 정확 제공 서비스의 연결 제거. 프로필 전체나 다른 제공 서비스 삭제 아님. | DELETE | P01+P02+P07 | documented_and_observed_control; 삭제 후 공개/요청 수신·대표 서비스·채팅 영향 및 실제 성공 |
| PL03-Q01 | 숨고 | 제공 서비스 목록·개별 서비스 설정·프로필 정보 중 요청된 범위. | READ | P01+P02+P08+P09 | observed; 비로그인 공개/검색 노출과 관리 상태, ID/권한 대응 |
| PL04-R01 | 프람피 | 기존 전문가 프로필 아래 해당 레슨 분야 추가 및 소개·커리큘럼·시간/비용 등 승인한 정보 저장. 최초 프로필 생성은 별도 선행 목표 후보. | ADD_RELATION+SAVE | P01+P02+P03+P04 + 신규 인과 추가 근거 | observed_control_and_reported; 최초 등록 및 분야 추가의 실제 저장·권한·반환 |
| PL04-U01 | 프람피 | 정확 분야의 정보 또는 명시 승인된 공유 프로필 정보 변경. | SAVE | P01+P02+P03+P04 | observed_control; 실제 저장·공개 효과 및 별도 갱신 기능 |
| PL04-D01 | 프람피 | 정확 레슨 분야 제거. 대상 삭제 기능 자체가 미확인인 조건부 정의. | DELETE | P01+P02+P07 | unknown_at_lesson_target; 레슨 분야 제거·프로필 숨김/삭제의 경로, 조건, 결과 |
| PL04-Q01 | 프람피 | 전문가 프로필·분야별 레슨 정보 중 요청 범위. | READ | P01+P02+P08+P09 | observed_existing_profile_by_R02; 정확 분야 ID·권한·공개/관리 정보 대응 |
| PL05-R01 | 뮬 | 개인레슨 신규 게시물 생성 및 승인된 공개 범위에서 게시. | PUBLISH | P01+P02+P03+P04+P06 + 신규 인과 추가 근거 | observed_control_and_reported; 실제 저장·게시 ID/공개 확인, 동일 글 신규 등록 정책 |
| PL05-U01 | 뮬 | 동일 게시물의 승인된 수정 정보 저장. | SAVE | P01+P02+P03+P04 | documented_observed_control_and_reported; 갱신 간격·횟수/비용·전후 ID·작성일 및 실제 성공 |
| PL05-U02 | 뮬 | 동일 게시물에 대해 승인된 끌어올리기 효과. | BUMP | P01+P02+P03+P10 | documented_observed_control_and_reported; 갱신 간격·횟수/비용·전후 ID·작성일 및 실제 성공 |
| PL05-U03 | 뮬 | 동일 게시물 공개 항목 변경. | SAVE | P01+P02+P03+P04+P06 | documented_observed_control_and_reported; 갱신 간격·횟수/비용·전후 ID·작성일 및 실제 성공 |
| PL05-D01 | 뮬 | 정확 개인레슨 게시물 삭제. | DELETE | P01+P02+P07 | observed_control; 삭제 결과·권한·복원 조건; 악기장터 규칙의 레슨 적용 여부 미확인 |
| PL05-Q01 | 뮬 | 개인레슨 게시물 목록/상세 중 요청한 범위. | READ | P01+P02+P08+P09 | observed; 목록 번호-상세 주소 대응, 관리 권한·실제 최신 상태 |
| PL06-R01 | 힙합플레이야 | 홍보 게시판 신규 레슨 게시물 생성 및 승인 공개 범위에 게시. | PUBLISH | P01+P02+P03+P04+P06 + 신규 인과 추가 근거 | observed_control_and_reported; 실제 저장·현재 게시/가입 제한, 동일글 재등록 허용 |
| PL06-U01 | 힙합플레이야 | 동일 기존 게시물의 정보 변경. 해당 기능 자체가 미확인인 조건부 목표. | SAVE | P01+P02+P03+P04 | unknown; 수정·갱신 기능, 정책 및 결과 |
| PL06-D01 | 힙합플레이야 | 정확 홍보 게시물 삭제. 경로 및 허용 미확인. | DELETE | P01+P02+P07 | unknown; 삭제 UI·권한·결과 |
| PL06-Q01 | 힙합플레이야 | 홍보 게시판 공개 목록/상세 또는 확인된 관리 범위. | READ | P01+P02+P08+P09 | observed_public; 본인 관리 목록·작성자 권한·정확한 ID/조회 지원 |
| PL07-R01 | 힙합LE | 레슨 분류 신규 게시물 생성 및 승인 공개 범위에 게시. | PUBLISH | P01+P02+P03+P04+P06 + 신규 인과 추가 근거 | observed_control_and_reported; 실제 접수/게시·가입 제한·기산점/유사 판정 |
| PL07-U01 | 힙합LE | 동일 레슨 게시물의 승인된 정보 변경. 기능 미확인인 조건부 목표. | SAVE | P01+P02+P03+P04 | unknown; 수정·갱신 기능 및 결과 |
| PL07-D01 | 힙합LE | 정확 레슨 게시물 삭제. 기능 미확인인 조건부 정의. | DELETE | P01+P02+P07 | unknown; 삭제 UI·권한·결과 |
| PL07-Q01 | 힙합LE | 레슨 게시물 공개 목록/상세 또는 확인된 본인 관리 범위. | READ | P01+P02+P08+P09 | observed_public; 본인 관리 상세·작성자 권한·안정 ID 대응 |

### 관련 추가 업무
- SX01 최초 프로필 생성: 정확 필요한 플랫폼 프로필; 레슨 등록의 선행일 때만 별도 명시 요청/승인. actual support/permission/identity and exact prerequisites HOLD.
- SX02 기존 외부 미제출 초안 제출: 기존 정확 외부 target+submission; 생성/저장 강제 금지, 승인된 외부 초안 일치 검증. H06; exact submission support/readback HOLD.
- SX03 심사 철회: 정확 외부 submission_ref; 자체 실행 취소·삭제 아님. H06; verified submit state and actual allowed withdrawal HOLD.
- SX04 대표 서비스 지정: 정확 서비스와 공유 프로필 영향; W05-Q02. actual route+permission+shared scope HOLD.
- SX05 운영 활성화: 정확 제공/신청/판매 범위; W05-Q03; P12. actual effect+prerequisites HOLD.
- SX06 기존 대상 공개 개시: 정확 기존 대상/공개 범위; W05-Q04; P06, P04 when applicable. actual effect+permission+readback HOLD.
- SX07 외부 초안 저장: 외부 미제출 상태의 정확 정보와 승인 범위; 내부 DRAFT와 독립. actual native save route+proof HOLD.
- SX08 레슨 등록 관련 일정·자식 항목: 정확 parent/child 및 업무 필요성 확인; 수업 운영 범위 확대 금지. actual support/goal/permission HOLD.
위 후보는 US35 및 C01/H06의 정확 의미를 추적하는 것이지 34개 목표를 일방적으로 확대하지 않는다. P11/P12는 별도 목표, 기존 제출 결과를 소급 변경하지 않는다. 뮬 PL05-U02는 OV01에 따라 갱신 상위 분류의 연구 후보, 별도 지원 경로 확정 금지.

## 2. 외부 연동 책임 및 인터페이스
| ID | 처리/기존 포트 | 입력 | 출력 | 책임 | 실패 경계 |
|---|---|---|---|---|---|
| EX01 | 프로필 해석 및 규칙 (I1 / KNOW) | platform selector; object kind/goal context when existing profile contract requires | immutable ProfileRef + value contract + manifest + support/permission evidence classification | registry resolves once; all consumers pin same digest; no guessed selectors/remote URL | unsupported, blocked, unverified, profile mismatch → no execution |
| EX02 | 목표별 정보 준비 (I2 / PREP) | owner-scoped SourceView; exact pinned profile; approved/requested field scope; resolved answers when necessary | exact existing Preparation.values/facts/provenance/issues/ready + store basis | validate source/unit/media/right; deterministic transformations only when meaning preserved; no secrets/external mutation | blocking Issue; stale preparation ignored; no invented value |
| EX03 | 인증·정확 계정 및 접근 권한 (I3 / H6 / runtime) | authenticated owner; registration/goal; pinned profile; current expected revision/generation; target intent; auth command | existing AuthOutput/Grant only open or refresh; verified identity and ConnectionBinding; separate permission/access/cleanup evidence | direct human authentication; exact account/target and generation; permission not inferred; viewer grant opaque memory-only, same-origin, lease, expiry, single-use; no URL/log; external secrets disposed after use | mismatch/unknown/expiry/denial → block affected effect; no reauth/SNS activation without approval; H02 |
| EX04 | 고정 목표 수락·효과 계획 (CO / Store / H7) | accepted goal, pinned basis and exact approved effect/target scope or explicit read request, immutable required semantic effects, canonical claims | accepted scope, goal admission + evidence, stable registration/job refs, lease/fence basis | atomic exact admission; immutable after acceptance; verify target/parent/shared effects and conflict; independent goal acceptance; no direct adapter state mutation | no external effects for unaccepted; stale/unknown/conflict → existing receipt/hold |
| EX05 | 외부 실행 게이트 및 어댑터 (I4 / EXEC / RT-01~03) | accepted immutable scope, exact current binding and permission, registered operation/effect plan, exclusive lease, one-shot permit | existing ExecutionReport; exact attempt/request/response/observation evidence refs and effect uncertainty; typed errors | durable fence before any possible mutation; short DB transaction, call outside DB; registered operations only; adapter not authority for terminal state; no generic arbitrary commands/URLs; direct route and system route mutually exclusive per effect | error, crash, response loss, lease or auth loss → fence exact effect, stop future writes; zero automatic redispatch; unknown until proof |
| EX06 | 독립 관측 (I4 readback / RT-04) | exact target/parent/submission, query purpose, requested fact paths, allowed route, current permission if required | typed query outcome, applicability/presence, observed exact values, order and evidence refs; source/environment | real readback, not copied approval/input; management/public/official preview distinguished; support read separate from accepted READ; later read no reopen; H8 GET does not cause external query | read error/not applicable/not reached/unknown/absence separated; no new mutation; retain confirmed facts |
| EX07 | 완료 판정·반영 (I5 / RESULT / CO) | same pinned profile, accepted goal, independently qualified exact proof graph and report | effect assessment, goal ST03, exact confirmed field changes, next_action, evidence refs | P01~P10 + supplemental evidence per goal; P02 exact causal link; per-field APPLIED only on qualified active binding; CO atomically commits; no full applied update on receipt alone | unqualified → UNKNOWN; proven tried+missed → FAILED; proven not reached and no partial effects → NOT_REACHED; partial effects retained; ENDED late result only |
| EX08 | 접근 차단·정리·사용자 결과 (H6 close/prestart, runtime cleanup, H8) | exact session/access/goal and terminal or security/retirement condition; stored evidence | access_block + actual cleanup evidence; stored view/progress and typed next_action | invalidate permits on block; actual secret disposal separate from UI detach; H8 progress existing fields; no background authenticated monitoring, no automatic notification | cleanup uncertain → UNUSABLE/PENDING, failure reason recorded; no false disposal; direct guidance not completed external effect |

EX는 논리 책임이며 신규 포트/서비스 개수 아님. I1~I5 wire, H6 open/refresh/finish/close, H7 수락, H8 stored view 및 progress(current_step/completed_steps/total_steps) 보전. 기존 I2 native values/facts/provenance/issues/ready/정확 profile 및 store basis 유지. R02/R03/R04/R05 IF 직접 합의 전 변경 금지.

```mermaid
flowchart TD
  A[목표 및 정확 범위 선택] --> B[I1 규칙 해석 / I2 필요한 준비]
  B --> C{기능 및 허용 경로 확인}
  C -->|미확인/불가| D[정확 보류 또는 확인된 직접 안내]
  C -->|확인된 경로 후보| E[I3 필요한 사용자 직접 인증 및 대상 권한]
  E --> F{정확 계정/권한/효과 범위}
  F -->|불충족| D
  F -->|충족| G[필요 승인 또는 명시 조회 / H7 목표 수락]
  G --> H[직전 재검증 / 효과 보호 기록]
  H --> I[I4 허용 실행 또는 정확 사용자 직접 효과]
  I --> J[독립 관측 / RT-04]
  J --> K[I5 판정 / CO 저장]
  K --> L[접근 차단 및 실제 폐기 확인]
  K --> M[H8 저장 결과 제공]
  M --> N[불명 시 허용 새 조회만; 실행 재개 없음]
```

위 흐름은 논리 설계. 실제 activation HOLD를 우회하지 않는다. 인증과 정보 준비의 순서는 플랫폼 필요에 따라 상호 선행 가능하나 수락/외부 효과 전 gate 충족은 필수. 공개 무인증 허용 조회는 I3 생략 가능. 사전 지원 조회는 새 사용자 목표 수락을 강제하지 않으며, H8 자체는 외부 조회/효과를 유발하지 않는다. 직접 안내는 사전 단계(미수락)와 수락된 동일 효과의 허용 직접 경로를 구별.

## 3. 정확 효과와 중복 방지
- 정규 식별자는 env + 플랫폼 + native account namespace/key + 대상 종류/namespace/native key + 필요한 parent/scope. 표시 제목/후보 ID/유사 목록으로 anchor 성립 금지. NEW는 사전 확정된 목표 슬롯/상위 범위, 생성 관측 후 exact canonical alias와 증거 결합; 모호하면 claim 유지. 공유 프로필의 변경 영향은 레슨 단위 독립 관리와 별개 검증.
- effect ID(수락 실행 단위)와 logical effect key(같은 의미의 효과 구별), 그리고 충돌 claim(domain/parent/field/NEW/quota)을 분리. 같은 요청 키 여부로 외부 효과 동일성을 결정하지 않는다. CREATE/ADD_RELATION의 신규 슬롯·parent, SUBMIT의 정확 제출안/승인 범위, SAVE의 정확 필드+적용 의도 및 선행 확인 기준, DELETE의 대상/관계 incarnation, PUBLISH/ACTIVATE/SET_PRIMARY의 정확 목적/범위, BUMP의 독립 요청 의미와 verified quota/interval을 각각 사용. native 식별/alias/시간 규칙 미검증 → HOLD. 이후 정당한 다른 업무를 단순 같은 대상이라는 이유로 영구 차단하지 않는다. 동일 효과와 독립 새 효과의 구분은 검증된 의미 키/인과·선행 상태/정책에 근거, 임의 새 UUID 발급으로 우회 금지.
- required effects + 선행 관계는 pinned goal template에서 도출. 하나의 실제 호출이 여러 의미 효과를 증명할 수 있어 의미 행별 브라우저 호출 강제 없음. 업로드는 실제 필요 자료에만, 제출/게시 성공과 첨부 확정 분리. 기존 외부 초안 제출은 정확 SUBMIT만; 신규 CREATE/SAVE 금지.
- 수락 후 scope 고정. TX03A의 짧은 transaction에서 정확 claim/lease/generation 및 one-shot permit metadata, unresolved fence를 내구 기록한다. runtime의 실제 capability는 비밀이며 DB/URL/log 비노출. 실제 외부 호출은 transaction 밖에서, 등록된 operation 및 frozen args만. 호출 직전 현재 접근/권한/lease/permit 재검증. 접근 상실 즉시 영향 범위 차단, lease 갱신·강제 종료가 이미 발생한 외부 효과를 되돌린다는 가정 금지.
- crash/응답 유실/timeout/불명 이후 동일 효과 재실행 0회. confirmed 및 unknown/disputed는 해당 logical effect 재예약 금지; proven absent + 지연 효과 불가의 충분한 정확 근거 + 새 명시 준비/필요 승인/수락 후에만 새 실행 후보. 미발생과 권한 부족/조회 실패 혼동 금지. 일괄 계속은 독립성 및 공통 정책 상세 확인 전 비활성, 무관한 성공 결과 보호.
- DB/worker의 actual atomic lock order, 전역 scope overlap, NEW alias/parent/quota 충돌, expiry 중 외부 호출, real lease fencing은 후속 PG/런타임 검증 필요. 이 설계는 모든 동시성 문제 해결을 주장하지 않는다.

## 4. 관측·완료·반영의 근거
| predicate | 의미 | 증거 자격 조건 |
|---|---|---|
| P01 | 정확 대상·범위 확인 | 승인된 플랫폼·계정(필요한 경우)·대상 종류·대상 식별자/신규 생성 범위 및 공유 영향을 정확히 연결. 조회는 승인/요청된 조회 범위. 제목이나 유사 내용만으로 식별 금지. |
| P02 | 업무와 결과의 대응 | 실행/조회 시도와 해당 업무의 결과가 정확한 대상, 목표, 시간 및 처리 범위에 대응함을 확인. 실제 수행형 목표는 ATTEMPTED 필요. 단순 현재 상태, 이미 존재하는 값, 시간 근접만으로 업무 효과를 추정하지 않음. |
| P03 | 대상 존재 확인 | 정확한 관리 대상의 존재가 확인되어야 함. 신규 등록은 해당 요청으로 새 대상/새 관계가 형성됨을 P02로 별도 확인. |
| P04 | 승인 적용값 일치 | 승인된 필수 적용 범위 전부의 실제 저장/제출/공개 값이 목표가 지정한 관측 범위에서 의미상 일치. 파일·단위·명시적 삭제도 포함. 원문과 변환값 비교 기준은 데이터 사전으로 정의. 목표 범위 밖 정보·표시 불가능한 정보는 임의 성공 처리 금지. |
| P05 | 해당 제출 접수 확인 | 정확한 작성/변경안의 제출이 접수된 것을 확인. 해당 상품의 이전 심사 상태나 임시저장 상태는 이번 제출 증거 아님. |
| P06 | 목표 노출 범위 공개 확인 | 정확 대상이 승인된 공개 범위에서 실제 노출됨. 공개 상세, 검색 목록, 고객 미리보기는 각각 독립 범위. 등록/갱신의 공개 목표는 P04의 공개 관측값 일치도 요구. |
| P07 | 정확 삭제·관계 제거 확인 | 삭제 목표가 가리키는 정확 대상 또는 관계의 부재를 충분한 근거로 확인하고 업무 효과와 대응. 이전 존재 확인 필요. 중지·숨김·권한 변경·검색 누락과 구별. 공유 프로필 전체 삭제로 확대 금지. |
| P08 | 조회 응답 확보 | 정확 요청 범위에 대해 해석 가능한 조회 응답을 확보. |
| P09 | 요청된 조회 사실 확인 | 요청한 적용 가능한 사실을 모두 확인(PRESENT/ABSENT). 적용 안 됨은 근거 확인 후 명시. 일부 미확인·조회 범위 외는 전체 성공으로 합치지 않음. 공개 조회는 소유·편집 권한 검증 대체 불가. |
| P10 | 동일 게시물의 갱신 효과 확인 | 승인된 동일 대상의 최신글 올리기 효과를 해당 업무와 연결하여 확인. 플랫폼이 갱신 의미로 정의한 값 또는 공식 갱신 결과를 사용. 작성일·조회수·목록 위치를 검증 없이 갱신 증거로 사용하지 않음. |
| P11 | 심사 승인 확인(추가 목표) | 정확한 제출/심사 건에 대응하는 승인 확인. 기존 승인된 상품 상태만으로 이번 변경안 승인 추정 금지. |
| P12 | 신청/판매/제공 활성 확인(추가 목표) | 요청한 운영 범위에서 실제 신청/판매/제공이 활성임을 확인. 공개/심사 승인과 별개; 필요한 일정/설정 등 실제 조건의 충족도 확인. |

- exact owner/env/platform/account/target/parent/binding/work/goal/effect/attempt/path/field scope 및 source/order/purpose/verification refs를 필요한 범위로 연결. 모든 근거가 모든 키를 가져야 한다는 의미 아님(공개 조회/공식 규칙/공통 내부 증거는 각 역할별 정확 범위). 실제 검증자는 자격 있는 source 및 원본을 확인해야 하고, boolean 선언만으로 인정 금지. I5는 평가하며 CO만 authoritative state 변경. MOCK 증거 ACTUAL 승격 금지.
- P02는 이번 행위 발생의 causal link 또는 정확 조회 응답과 요청의 대응. 단순 시각 근접/입력 복사/기존 유사 상품/현재 상태는 충분하지 않음. 신규 대상 대응(I-009 추가 근거) 보전. P04의 승인 의미·단위·값/명시 제거는 정확 field scope 전체, P05는 제출 건 접수, P06 공개, P07 정확 삭제/관계 제거와 이전 존재; 404 단독/검색 누락/숨김/권한 변경 불충분. P09 적용 사실·비적용·미확인 독립. P10 동일 게시물 갱신은 실제 의미 확인 전 HOLD.
- 성공 판단: 수락 목표만, 종료 시 all required predicates/effects/추가 근거 충분하고 미해결 효과 없을 때 CONFIRMED. 충분한 시도·미달성 근거 FAILED, 충분한 미도달/부분효과 없음 근거 NOT_REACHED, 불충분 UNKNOWN. 부분 효과 보전; 접수와 이후 승인/공개 별개. ENDED 후 새 허용 읽기로 UNKNOWN만 보완, 일반 재개 없음.
- I-021은 정확 현재 활성 관리 연결의 확인 필드만 APPLIED 갱신. 확인 당시 historical binding·독립 증거는 history 보전, 연결 종료 뒤 활성 반영본 부활 금지. 오래된/상충/불명 관측 보호. 혼합 반영본의 기존 단일 RegisteredTarget 버전/시각, FAILED wire는 v0.5 잔여 결정을 API에서 다룬다.

## 5. 인증·보안·직접 경로
- 사용자 직접 인증; 자체/외부 계정, 연결, 세션, 대상 관리 권한, 실행 승인 및 플랫폼 허용 독립. H6에서만 AuthGrant(open/refresh), same-origin owner/generation/expiry/single-use; viewer disconnect/dispose는 H6 close나 업무 취소 아님. finish 뒤 인간 제어 차단/정확 검증 및 runtime 제어권 이전; 업무 세션 폐기는 별도 확인. 로그인만으로 work_permission=granted 추정 금지.
- SNS 재사용은 exact 사용자/계정/플랫폼/목적/업무/기간 동의 + 플랫폼 허용·격리·보안·권한·별도 활성, H02 유지. 새 인증/위임 및 수락 후 계속 경로도 HOLD. 차단/폐기 판정 독립, 폐기 불명 시 UNUSABLE/PENDING. 인증 비밀 비저장, UI/운영 기록 비노출.
- 실제 지원/허용 미확인 시 실행 경로를 열지 않음. 확인된 직접 절차만 안내; 사용자 직접 외부 행동은 독립 결과 관측이 있어야 완료 판단. 시스템 대행과 사용자 직접 효과를 중복 배정하지 않음. 운영 알림·자동 모니터링·SV 실측 비활성.

## 6. 검증 결과와 한계
- 구조 검사 8/8, 7 플랫폼·28 상위 업무·34 목표·243 기존 필드 매핑 참조 수, I1~I5/H6~8 및 DC refs, 전체 실제 실행 HOLD.
- 선택 모의 처리/판정 검사 457/457. 34 목표별 충분/부족 조건, 미수락/진행, 각 필수 predicate 누락, 잘못된 대상/환경/시도, 미확인 효과/분쟁, 신규 대응 근거, 실제 경로 HOLD·중복·직접·접근 gate 등. 기존 검사와 합산 금지.
- 이 검사는 이미 자격을 평가한 MOCK proof 및 정제된 condition을 사용한다. 실제 플랫폼 조사 추가·약관 확인·native API/UI/selector 및 실제 독립 readback·자격 검증·DB/동시성/브라우저/외부·IF ACK 미수행. 243 필드 수 연결은 실제 규격 적합성 아님. 기존 운영 기록/제품/공통 기준선/TASK/PR/main 변경 없음.
- [정형 외부 계약](r05-independent-external-integration.json) · [검증 결과](r05-independent-external-integration-results.json) · [검증 코드](r05-independent-external-integration-check.cjs) (node 실행).

## 7. 다음 작업
API 독립 설계에서 EX01~08의 입력/응답·내부 port·상태/오류/조회 모델을 기존 I1~I5/H1~H9와 맞추고, v0.5의 혼합 반영본·FAILED·H4/H5 기준을 무손실 투영할 대안을 검토. 이후 R05 상세 설계·7개 실제 지원/허용/증거·정확 native mapping과 독립 대조 및 IF 직접 합의. 실제 동작 승인 전 외부 호출 금지.
