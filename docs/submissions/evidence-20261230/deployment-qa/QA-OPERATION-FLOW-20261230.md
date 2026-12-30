# 대행 업무 UI 흐름 개편 검증 (12/30)

- 로컬 별도 브랜치 `codex/r01-operation-flow-20261230`, 로컬 커밋 `560c0dc18895594c270e5c0344c482a8d63a59b0`. 기존 AWS 개발 후보 `110665f3`와 분리. 실제 운영 및 개발 서버에는 이번 개편 미배포.
- 기존 로컬 Docker 프론트엔드 bind에 변경 소스 12개 반영. 기존 파일 백업, 파일별 SHA-256 비교 및 localhost JS HTTP 200 확인. 서버·DB·브라우저 프로필 재시작/삭제 없음.

| 확인 | 결과 |
|---|---|
| 등록 | 레슨 입력·저장 1개 → 미연결 플랫폼 복수 선택 → 선택 대상만 W01, 승인 전 W03 0 → 필요 시 로그인 → 결과 |
| 수정 | 플랫폼 카드에서 정확한 상세 관측 후 레슨 편집 화면. 저장하고 연결 플랫폼 복수 선택. 외부 관측 및 저장값 일치 검사, 크몽 좁은 범위는 최종 저장값 기준으로 결정. 프람피 동일 대상 W02 번호 유지 |
| 외부 삭제 | 플랫폼 카드의 정확 연결 대상 자동 준비, 또는 내부 레슨에서 연결 복수 선택. W01·승인·필요 시 로그인·결과. 준비 응답 URL 불일치 시 승인 차단 |
| 내부 삭제 | L06 확인창, 외부 요청 없음. 외부 삭제는 저장한 최신/임시 레슨을 삭제하지 않으며 저장본 없는 마지막 연결은 기존 계약에 따른 빈 기록 정리 경고 표시 |
| UI 단계 | 대상 선택·확인/필요 시 로그인/결과 확인으로 묶음. 별도 승인 경계·W01 문제 보완·실패와 불명 구분 유지 |
| 사전 준비 | 전체 플랫폼을 미리 W01 호출하던 중복 점검 제거, 선택 플랫폼만 검사. 커리큘럼·특정 상품 보완 이동, 저장 충돌·응답 유실 원칙 검증 |

검증: 단위 168/168, ESLint 통과. 격리 Chrome/모의 API 업무 흐름 4/4, 플랫폼 카드 13/13(정확 URL 추가 검증 포함), 크몽 범위 4/4, 업무 실행 19/19, 레이아웃 5/5, 확장 레슨 양식 5/5, 업무 준비 24/24, 레슨 저장 19/19. 각 묶음별 수행 시점의 결과이며 전체 통합 CI는 미실행. 실제 외부 플랫폼 요청/쓰기 없음. 미연결 외부 등록물은 기존 W01이 내부 레슨 ID를 요구하므로 삭제·수정 직접 실행하지 않음.

## 실제 로컬 UI 확인 (15:08 KST)

- Chrome localhost에서 기존 저장 레슨 1개(외부 연결 없음)의 등록 → 플랫폼 6곳 선택 → 준비 결과 보기: 0곳 승인 가능. 필수값 누락 및 미지원 대상 차단, 로그인·결과 단계 잠김.
- 크몽 커리큘럼 보완 버튼 → 편집 화면 커리큘럼 항목 추가 위치로 이동(화면 확인). 내부 레슨 삭제 확인창: 외부 등록물 미삭제 안내 및 취소, 레슨 유지.
- 플랫폼 목록: 크몽·숨고 로그인 필요, 나머지 미조회/지원 미확인 구분. 크몽 로그인 하기만 표시. 로그인 창 열기나 외부 검증은 실행하지 않음.
- UI 개선 후보: 편집 화면의 기존 4단계와 대행 업무 3단계 일관성, 다수 누락 시 긴 준비 결과, 대표 이미지 누락 직접 이동 버튼 없음.
- 연결된 등록물 없는 로컬 계정이므로 실제 수정/외부 삭제는 미검증. 외부 쓰기, 레슨 수정·삭제 실행 0건. 모의 검증과 구분.

## 크몽 로그인 상태 및 수정 준비 QA (15:16 KST)

- 15:13 W02 #39 인증 확인 성공(D8 login_required=no, account_matches=yes, permission=yes), 15:13:40 종료. 목록 10개(시험 임시 등록물 포함), 로컬 연결 레슨 없음. 기존 등록물의 수정/삭제 버튼 비활성.
- 시험 임시등록물 #1015219에 한정해 화면에서 불러오기 I01 #45 시작. 15:16:07 D8 login_required=yes, 15:16:08 login_control_visible=True. 로그인 대기 화면 정상 표현, 자동 뷰어 없음. 외부 쓰기 0.
- 요청 계정 `background_access=false`를 DB에서 확인. worker_client가 계정 동의에서 keep_profile을 산정, browser_worker READ 종료 시 미동의 `finish_work(..., False)` → viewer.revoke. 브라우저 워커 실행 시작 12:39 KST로 15:13~15:16 재시작 없음. 보관 미동의 때문에 W02 종료 후 세션을 유지하지 않는 정책에 부합. 30일 외부 토큰 TTL 만료로 판단하지 않음.
- 보관 설정 변경은 사용자 직접 결정 또는 현재 업무 다시 로그인 필요. I01 결과·수정 승인 준비는 로그인 완료 후 이어서 검증. 기존 데이터·외부 등록물 변경 없음.

## 로그인 후 결과 갱신 및 DB 스키마 불일치 (15:19 KST)

- A05 #49 사용자 보관 동의 15:17:41 반영 (`background_access=true`). I01 #45 인증 15:18:03 D8 성공, 상세 읽기 15:18:09 `status=confirmed`. I01 준비된 컨텍스트는 동의 전 열렸고 park=False; 신규 업무에서의 보관 여부는 아직 확인하지 못함.
- I01 #45 END 실패: IMPORT_APPLIED_SAVE_FAILED. PostgreSQL `lessons_check2` 위반. 현재 로컬 DB `valid_material_targets`가 V12의 url/targets만 허용하며 최신 코드 V13 purpose/V14 original_filename의 계약과 불일치. migration history table 없음. 해당 표준 마이그레이션 파일 해시는 코드에 고정된 값과 일치. 로컬 DB 변경 미실행.
- 사용자 지적: I01 로그인 성공 후 목록 상태가 여전히 `로그인 필요`로 남음. platforms.js follow는 대기 때 markAuth(true)하지만 showImported는 성공/DB 저장 실패에 대해 상태를 해제하거나 목록 W02를 요청하지 않는다. 15:18 I01 종료 후 15:19까지 새 W02 기록 없음. 로그인·상세 관측과 내부 저장을 구분하고, 로그인 작업 종료 뒤 목록을 새로 조회해 결과에 따른 상태 갱신이 필요. 원인 확인, 추가 UI 패치 미실행.

## Local schema and retained session check (2026-12-30 15:32 KST)

- Before migration, new W02 #64 and I01 #70 browser observations confirmed; context_parked=True in both at 15:30. I01 persistence itself is distinct from browser evidence. Consent was enabled during earlier ephemeral I01 #45; new works use current consent from creation. Do not promote a non-consented ephemeral browser profile; revoke on later withdrawal.
- Local-only PostgreSQL V12 material validator upgraded using repository-pinned V13 and V14 SQL (exact SHA256 pins verified). Existing local baseline is untracked, so no fabricated migration-history entries; no AWS change. Transaction checked no active external work, held schema advisory lock and table locks with bounded lock timeout, backed up original function, preserved all existing lesson/account/operation row fingerprints. Commit success.
- V14 validator checks passed: valid purpose + original_filename accepted, invalid purpose and traversal filename rejected. Existing 2 lesson rows (including retired), 1 account and 74 operation rows preserved; both scripts verified existing lesson rows.
- Full post-migration I01 UI roundtrip and frontend login-to-list refresh remain to be verified. No new external write.

## Platform card import UI (15:39 KST)

Local operation flow commit 2c054fde, not pushed or deployed. I01 and linked reimport detail show progress within the selected card; button text and aria-busy spinner, other cards stay visible and same DOM nodes, concurrent external actions locked while the single browser work is active. Terminal result or failure in that card, new lesson link, no automatic navigation or redundant W02 for successive successful imports. Reload restores the saved W02 source via W04 and resumes existing I01 or unknown acceptance check; no automatic I01 resubmit. The authenticated list refresh button moved to sticky footer. Logged-out login remains in main content. Existing login-to-fresh-list evidence issue remains distinct; no live external platform write.

Exact final source tests: ESLint passed; mocked Chromium platform-card-actions 13, imports 8, platforms 22: 43/43 passed. Explicit test retained all card count, other card DOM identity; selected spinner text and aria-busy; completed card result; W02 1 and I01 1. Local runtime three changed assets copied with matching hashes and HTTP 200. Actual post-migration I01 save and full operation flow real QA still pending.

## Unified platform choice and restored drafts (15:58 KST)

Local-only candidate 76914562: one editor CTA ("플랫폼 선택") saving latest only if needed; removed redundant edit/draft/platform badges and standalone draft deletion. Conditional draft/applied restore controls, explicit destructive-to-unsaved-input confirmation; no DB/external mutation on restore. One platform selection classifies linked targets as UPDATE, unlinked as CREATE; ambiguous/missing links blocked. Mixed operation plan uses existing distinct W01/W03 contracts: first group explicitly reviewed, after terminal result remaining group is freshly prepared and separately approved; never blindly reuse prior preparation after an applied change or automatically submit remaining targets. Reload after first result preserves plan without duplicate W03. Result links allow revisiting previous group. No API/DB schema redesign or AWS deploy.

Exact local source lint and relevant browser 67/67 passed (lesson edit 19, operation flow 5, work-run 19, work-setup 24). Mock external writes only. Copy of nine modified source assets to local runtime verified SHA256 equality and HTTP 200. Additional wider browser/unit regression running separately.
Actual local DB V14 post-migration I01 request #125 ended SUCCESS (#129/#130); lesson rows 2 -> 3; subsequent L05 requests #131 and #133 received responses. No new real external write authorized by this UI work.

## Regression: retained DELETE intent (16:00 KST)

User observed platform-selection entering DELETE. The tab-local desk.fromLesson implementation treated a null requested operation as matching every unfinished session. Reproduced abandoned external-delete -> back to lesson -> normal platform selection. Local candidate ef2f1ec1 resets incompatible DELETE sessions while preserving explicit deletion, current compatible selection, and unknown submission protection. Browser test proves all platforms appear, no W01/W03/L06 before choosing, linked Kmong sends UPDATE rather than DELETE. Layout mock label also synchronized. Broader run 260/261 before final corrections (one old gallery-label mismatch), exact follow-up 26/26 including layout, operation flow and work desk with new DELETE regression. Source disk hash confirmed and HTTP 200. No AWS deployment.

## Pre-approval login and current external observation (16:17 KST)

Local candidate 1342a2f7. Visible work stages: platform selection/login, work confirmation/approval, result confirmation. Selected CREATE candidates receive W02 list, UPDATE candidates exact linked detail. W02 terminal confirmed result and fresh L03 fingerprint required before W01. W02 interaction login is explicit, cancellation or failed/partial/missing exact target does not proceed. Same-title unidentified unlinked items blocked instead of silent duplicate registration; existing confirmed matching detail can be reused within a short window via W04, not a new external call. Reconnect resumes the recorded W02; no automatic repeat of unknown acceptance. Existing W03 backend gates remain, including login if session actually expired or was intentionally discarded; pre-approval gate is frontend orchestration, not a new server contract. Mixed groups retain explicit per-operation approval and fresh preparation for the following group.

Regression across runs: work-preflight/work-desk/target units 23/23; operation-flow 10/10 (including login, cancel/reload, missing linked item, duplicate candidate, DELETE isolation), work-run 19/19, work-setup 24/24, platform card 13/13, lesson-save 19/19, Kmong scoped 4/4, ESLint passed. Results are isolated mock browser/API experiments, not live external effect. Removed obsolete fixed click-budget gate and legacy global initial-operation policy; replaced changed UI assertions while preserving safety, request-unknown, ownership and non-duplication tests. Local eight source assets copied, exact hashes and HTTP 200 verified. AWS still prior authorized release; local changes not pushed or deployed.
