# 프론트 QA 독립 재현 및 수정 지점 (2026-12-29)

## 범위와 판정

목적: 프로젝트의 감독 부담을 줄이는 상위 의도에 맞춰 QA-06 및 플랫폼 로그인·준비 입력·결과 UI 현상을 배포 소스에서 로컬 합성 UI/API로 대조하고, 프론트 최소 수정과 W01/W02/W03/W04 계약 인계점을 정한다. 배포 기준은 `acdf410cc1db2abccd405c3567b98e41eeef00bd`이며 이 checkout의 HEAD와 일치한다. 외부 실사이트 접근 및 플랫폼 등록·수정·삭제는 하지 않았다.

이번 수정 후 재현은 로컬 Chrome 159 headless에서 실제 브라우저 UI 이벤트를 발생시키고 mock server를 연결했다. 샘플 레슨/플랫폼 데이터와 synthetic API 응답만 사용했다. 모의 서버는 HTTP response body/status를 call log에 남기지 않으므로 API 결과는 request count/body, 응답으로 갱신된 화면, mock DB 상태로 판정했다. 외부 실사이트 호출, 등록/수정/삭제, 배포는 없었다. 기준 HEAD는 작업 전 `acdf410cc1db2abccd405c3567b98e41eeef00bd`였다.

배포 QA-06은 숫자 입력 후 바로 클릭에서 저장이 유실된다고 보고했다. 이번 재현에서는 숫자 입력 후 포커스가 저장 버튼으로 이동하며 `pointerdown → change → blur → pointerup → click`을 관측했고, Save 버튼 DOM identity가 유지된 상태에서 save handler가 L03/L05를 각각 1회 호출하고 mock DB가 최종 가격을 보존했다. R02의 프람피 비교 요청은 A W02/W04 실제 응답 계약이 상세 폼 값을 전달하지 않는 한계 때문에 UI 비교/선택 적용을 완료할 수 없었다. R03의 W01 보완/로그인 단계 문제는 아래에서 실제 UI/API 및 계약 한계를 분리한다.

## 관측표

| 항목 | 이번 확인 / 요청·응답 | 원인 위치 및 확정도 | 최소 수정 / 회귀 |
|---|---|---|---|
| QA-06 숫자 저장 | 완전한 기존 최신 레슨에서 50,000 → 51,000 입력 후 저장 버튼을 실제 pointer로 한 번 클릭. 입력 `input` 다음 `pointerdown → change → blur → pointerup → click`이 관측됨. 같은 Save node가 계속 연결되어 있었고 footer child-list mutation 0, L03 1회 → L05 1회, 저장된 `pricing.amount=51000`. 연속 52,000 → 53,000 입력도 L03/L05 각 1회이며 DB=53000. | 확정: `fields.js`의 input/change가 `refresh`를 불렀고 `edit-view.js`가 매 refresh 때 footer children을 replace하여 Save가 detach/reinsert됐다. 정적 footer는 실제 입력 중 유지되지 않았다. 수정 후 instrumented browser에서 동일 경로 정상 완료. | [edit-view.js](../../../../product/lesson-registration-next/frontend/src/ui/lesson/edit-view.js)에서 footer static action을 editor identity가 유지되는 동안 다시 붙이지 않도록 최소 수정. 추가 회귀로 단일·반복 금액과 직접 클릭 sequence/DOM identity/API count/DB 저장값을 검사했다. 일반 편집/자료/충돌/저장 후 플랫폼 선택은 기존 e2e를 함께 회귀할 예정. |
| 플랫폼 로그인: 정상 전이 | 현재 코드 계약 흐름: 플랫폼 화면에서 W02 POST 202 `{work_id}` → W04 GET status. `accepted/running`은 처리 중, `interaction_required`/login phase는 interaction URL·expires 제공. 사용자 명시 클릭의 `createLogin.button → show → openLogin`에서만 iframe GET; 새 창도 같은 클릭 handler. W04 재조회가 login/auth success를 확인하면 닫힘; expiry는 countdown. `닫기`는 viewer만 닫고 W02를 취소하지 않으며, 읽기 업무의 별도 `로그인 취소`는 W02_CANCEL 요청 후 W04 확인. | `platforms.js:150-178,192-223`, `overlays/login.js:10-18,29-43`, backend `api/works.py:44-64,67-78`. 실제 이번 세션에서 이 synthetic response 전이를 실행하지 않음. 아래는 contract-derived 전이표. | 상태를 API 상태와 viewer 연결 상태로 분리 표시. 회귀 합성응답: 조회 202/accepted, running, interaction_required, 로그인 후 ended/인증 성공, 만료, cancel_requested/ended, W04 5xx/연결 끊김. 비밀번호/코드 입력은 합성 화면에서만. |
| 로그인 UI: 조회 실패/미지원/인증 필요 | 합성 W02 `EXTERNAL_AUTH_REQUIRED` 오류는 실패 상태로 표시하고 `다시 조회`를 제공한다. 재조회 버튼은 W02 1회 호출. 플랫폼을 바꿨다 돌아와도 과거 확인값과 실패 상태를 분리한다. `interaction_required`를 받은 업무는 상단에서 viewer를 자동 생성하지 않으며, 사용자가 `플랫폼 로그인 열기`를 눌렀을 때만 iframe을 연다. | 확정: 실패 카드의 “로그인 요청”은 viewer open이 아니라 W02 재조회였다. 수정: `showFailure`와 저장된 auth-required/실패 화면을 “다시 조회”로 표기. viewer open은 유효 interaction이 있을 때만 노출. 미지원 READ는 화면에서 잠금. 실제 W02/W04 합성 UI 회귀를 실행했다. |
| 뷰어 미발급 vs GET 실패 | W04가 interaction을 주지 않으면 iframe 0개. interaction 유효 시 사용자 클릭 후 iframe 1개. 과거 발급 후 HTTP 200 fixture에서 iframe load 및 모의 로그인 문구를 확인. 만료 interaction은 disabled `로그인 시간 만료`로 표시하고 viewer를 열지 않는다. iframe `error`는 발급 후 브라우저 연결 실패 안내를 낸다. | 확정: 발급 전 실패와 발급 후 viewer 연결 단계는 UI에서 분리됐다. **제한:** cross-origin iframe에서 HTTP 4xx/5xx와 정상 document load를 클라이언트만으로 안정적으로 구분할 수 없다. 따라서 현재 load는 HTTP 성공/플랫폼 로그인 성공 증거가 아니며 W04 성공만 인증 근거다. 외부 오류 상태가 별도 API 응답에 없는 점은 A에 인계. |
| W03 단계 표시 | synthetic W04 결과 조합 confirmed/failed/unknown을 혼합 실행했다. 대상 표는 실제 W04 result별 “플랫폼 반영 확인 / 실패 / 여부 미확인”으로 분리됐다. W03가 끝났다는 이유만으로 로그인 단계는 now/done이 되지 않고 “인증 상태는 플랫폼별 결과에서 확인” 상태로 남는다. | 수정 확정: ended 업무와 서버 인증/외부효과를 분리. 합성 UI 회귀 통과. 뮬/힙합LE 별도 실사이트 접근 실패는 외부 호출 없이 재생하지 않았으며, 동일 error code fixture는 W04 결과 UI에서 분리된다. |
| 준비 입력: 크몽 | W01 합성 응답이 `KMONG-P07-F02/F03/F04`와 `value_choices`를 반환하자 UI는 응답 선택지만 각각 select로 렌더했고, 고른 문자열 3개를 2차 W01 `targets[].supplement`에 그대로 보냈다. 정적/추측 카테고리는 추가하지 않았다. 지역·주소·공개 범위는 기존 editor의 region/address/visibility controls와 canonical saved snapshot을 사용한다. | 확정: 보완 선택지 및 전송은 실제 W01 response 기반. 요청 전후 `contractErrors=[]`. 주소 validation의 public range contract는 W01 response에서 받은 field path/issue를 기준으로 처리하며, 실제 고정 A fixture에 해당 response가 없으면 unobserved로 남긴다. |
| 준비 입력: 프람피 | 기존 저장 입력에 수강 목적/수준, 패키지 참여 인원, 가격 등이 있지만 모집 형태·회당 금액 의미는 직접 입력되는 전용 필드가 아니다. F06 모집형태는 package participants 범위에서 파생하며 현재 지원 범위는 1:1 또는 2~4명. F08 회당 가격은 package pricing.amount의 실제 저장값을 사용하고 1:1인지와 회당 금액을 독립 안내한다. W01은 저장된 snapshot을 읽는다. | frontend 안내/field focus는 연결했으나 W01 실제 runtime에서 F06/F08 issue를 반환하는 A fixture가 없어 원인 코드는 미확인. W01이 현재 저장값만으로 판정해야 하는지, 추가 보완값이 계약상 필요한지 A가 확인해야 한다. 임의 기본값 없음. |
| 조회·결과 및 프람피 상세 | W02 목록 결과와 개별 연결 상세는 별도 요청이다. 상세 성공 안내에 저장 레슨 전체 동일성/변경 판정이 아님을 명시했다. 현재 A W02/W04 결과는 `items[].title/lesson_id/observation`만 전달한다. `prompie_form` 상세 raw values는 API output에서 제외되어 프람피 가격·커리큘럼 비교가 불가능하다. | `backend/app/services/external.py`의 `_field_body`는 `empty_observation()`의 status key만 투영하고, reader가 만든 `prompie_form` 값은 제거한다. 이에 따라 외부 62,500원과 최신 65,000원 차이, per-stage contents, 선택 적용은 계약 근거 없이는 구현할 수 없다. 숨고 공개 프로필 활동명은 `SOOMGO-P06.1-F01`에서 온 W02 item title이며 synthetic title로 카드 표시를 검증했다. 프로필과 레슨/견적은 현재 W02 응답 의미대로 분리한다. | A 인계 표에 프람피 상세 compare 응답 경로를 올린다. API를 임의 추가/변경하지 않았다. 목록/상세 타깃 분리와 이전 확인 시각, 카드 공개/편집 URL은 기존 tests/e2e/platforms 테스트에서 회귀한다. |
| 기존 QA UX | 이 checkout은 배포 commit과 같음. UI source에 “저장 전 확인”, curriculum item/stage/class 그룹과 association, 재료의 업로드/이름/연결 위치, side screen guide, draft source chooser/이어쓰기 및 unsaved guard가 존재. 이번 AX 화면에서도 저장 전 확인·파일명 자료 1·화면 guide·“이어 작성하기”를 확인. | 해당 화면 기능 존재는 실제 UI에서 확인. curriculum 이동 affordance는 코드 검색에서 이동 제어를 확인하지 못해 기존 요구 충족으로 판정 보류. R03 기존 개선 항목의 각각 기준 문구와 exact acceptance test가 제공되지 않아 “이미 완전 정상”을 확정하지 않음. | 이미 관측된 항목은 수정 목록에서 제외. curriculum 이동은 기존 개선 요구 acceptance criterion과 화면 동작을 추가 대조한 뒤 필요할 때만 최소 변경. |

## API 계약과 A 인계

| 중요도 | A가 확인/응답할 계약점 | 요청할 구체 근거 |
|---|---|---|
| 필수 | W01 category, Kmong address fields, Prompie recruitment type/per-class fee | W01은 lesson snapshot을 대상으로 하는 `{operation, targets}` 검사 요청. 각 field ID/accepted values, 누락 issue code/path, `targets[].executable`의 실제 응답을 synthetic response로 제공. category가 기존 lesson schema에 없으면 W01 adapter가 요구하는지, 또는 UI에서 채울 필요가 있는지 결정. |
| 필수 | interaction issuance vs viewer GET availability/failure | W04 interaction object가 의미하는 발급 완료 조건, viewer URL GET의 HTTP/transport 오류 전달 경로, expires_at 이후 상태. 미발급과 발급 후 연결 실패를 계약상 구분할 수 있는지 확인. |
| 필수 | W03 ended와 인증/외부 접근 실패 표현 | W04 `ended` 및 각 target result error (특히 `EXTERNAL_EFFECT_NOT_REACHED`, `EXTERNAL_AUTH_REQUIRED`, unknown)의 계약 의미. frontend stage completion과 auth state를 나눠 표시할 정본 상태값 확인. |
| 관찰 | W02 failed/no interaction 뒤 “로그인 요청” | 현재 UI 동작은 새 W02 조회. 별도 login-interaction 발급 API가 존재/허용되는지, 아니면 label을 재조회로 바꿔야 하는지 확인. 기존 W02가 login-required로 끝났을 때는 받은 interaction을 viewer에 연결해야 함. |
| 확인 | result list/card | `items`, `error`, omitted/partial, observation state, edit URL origin 제공 조건. 이전 카드와 신규 조회 응답을 묶지 않도록 테스트 response fixture 제공. 게시글형 I01/IMPORT unsupported는 unsupported로 유지되는지 확인. |
| 필수 (R02) | W02/W04 상세 폼 값 compare contract | 현행 `backend/app/services/external.py::_field_body`는 `empty_observation()` status key만 반환한다. `prompie_form`의 `F08/F11/F12` observed value/evidence는 W04 `items[].observation`으로 투영되지 않는다. 62,500 vs 65,000 가격 및 단계별 커리큘럼 비교에 필요한 허용 response schema/증거 참조/관측 시각과 W02 부분 실패 표현을 A가 정본으로 확인해 달라. 이 작업에서는 API를 확장하거나 응답을 합성하지 않았다. |
| 확인 | 취소 범위 | 실제 W02_CANCEL은 `work_id` 단위이다. 현재 다중 target에서 특정 플랫폼 하나만 취소하는 요청은 계약에 없다. 목표별 취소 UX를 추가하지 않았다. A가 목표별 취소를 지원할 계약으로 확정할 경우 별도 IF 변경 필요. |

## 로컬 수정 및 회귀 결과

- 기준 작업: branch `codex/r01-qa-frontend-20261229`, 시작 commit `a32d5e46943563b8dc128f686f9d1f41464318d8`; 배포 기준 `acdf410cc1db2abccd405c3567b98e41eeef00bd`는 기존 작업 이력에 기록돼 있다. 제품 코드는 앞선 수정 그대로 유지했다. 이번 보완은 frontend E2E harness와 회귀 검증 기록에 한정한다.
- 의존성 복원: `npm ci` 성공, lockfile 변경 없음. ESLint 실행 파일이 복원되어 `npm run lint` 성공했다.
- 단위 시험: `node --test --test-concurrency=1 tests/unit/*.test.mjs` 158/158 통과.
- E2E 전체: `node --test --test-concurrency=1 tests/e2e/*.test.mjs` 247/247 통과(31 suites, 622.1초). 앞서 전체 실행에서 드러난 원인은 아래와 같이 시험 전제/fixture였다. I5 visual gates 8개는 제거된 예전 preview UI를 조회하던 scene을 현행 화면 조작으로 고쳐 통과했다. lesson-form-v2의 subsection 수, login 정책 링크, material 안내 disclosure, theme 설정 카드 기대값을 현재 UI에 맞췄다. work-setup은 비어 있는 결과에서 존재하지 않는 `.listing`을 기다리던 selector를 실제 `레슨 등록` 버튼으로 교체했다. kmong-price-only는 중첩 관측값 fixture를 깊은 복사하고, 응답에서 선택 필드가 없는 경우를 `undefined` 속성으로 표현해 스키마 오류(HTTP 500)를 만들던 전제를 선택 필드 생략 응답으로 고쳤다.
- QA-06 저장 회귀: 실제 Chrome UI 입력 및 CDP 포인터 클릭으로 시간·인원·텍스트·체크박스·선택값·자료 추가/삭제 각각 직후 저장. 매 케이스에서 클릭 후 L05 HTTP 200 완료 응답, L03 재조회 및 UI/합성 DB 저장값을 확인한다. 숫자 바로 클릭의 pointerdown/change/blur/pointerup/click sequence, save handler 1회 및 DOM identity 보존은 기존 instrumented regression에 유지한다.
- 플랫폼 상태 회귀: 합성 W02/W04로 auth-needed, 발급 전 재조회 실패, 발급된 interaction, 클릭 전 viewer 미생성, 사용자 클릭 후 viewer, 만료, 취소, 일부 성공/실패/미확인, 실패 후 정상 빈 결과를 시험한다. 로그인 성공은 실제 서버의 인증 확인 결과에서만 렌더링한다. 목록 재조회 전환 시험은 route 화면 로딩 완료를 기다리도록 수정해 오래된 DOM을 누르지 않는다.
- 기존 E2E 실패 분류: I5, lesson-form-v2, login, material-uses, theme, work-setup은 stale selector/expected UI로 분류하고 test harness만 조정했다. Kmong price-only는 aliasing/optional response fixture 문제로 분류하고 contract-valid mock fixture를 썼다. 현재 배포 소스의 동작 변경 근거가 확인된 실패는 없으며 제품 로직 수정은 없다.
- 프람피/상세 비교 및 취소 계약: 비교 UI는 A가 확정한 W02/W04 상세 응답에 실제 금액·커리큘럼 필드와 evidence/time/source를 제공한 뒤에만 연결할 수 있다. 현 계약 응답만으로 62,500원과 65,000원을 비교하거나 import 선택을 구현하지 않았다. 목표별 취소 계약도 현재 W02_CANCEL의 work 단위 계약과 다르므로 별도 A 확정 전에는 추가하지 않았다.
- 실사이트 호출·등록/수정/삭제, 제품 API 변경, 원격 push, 배포는 없었다.
## 후속 브라우저 회귀 시험 계획

1. Chromium/Edge에서 direct numeric save와 Tab-before-save를 각각 실행하며 capture listener로 `pointerdown → input/change → focusout/blur → pointerup → click`의 실제 순서, Save node object identity/`isConnected`, click handler 진입을 기록한다. 각 시나리오 전후 L03 GET, L05 PUT request/response/status, server state를 함께 수집한다.
2. 한 숫자 입력을 연속 두 번 수정, 회당 시간 및 인원수 numeric, text/textarea/checkbox/select, 첨부 파일 완료 직후 저장을 반복한다. 성공은 저장된 값 재조회로 판정한다.
3. W02/W04 synthetic 응답 조합(lookup fail, unsupported, auth required without interaction, interaction issued, viewer 200/4xx/network fail, login success, expiry, cancel, W04 unavailable)을 사용한다. 버튼을 누르기 전 viewer GET 0회, 사용자 클릭 뒤만 1회, “다시 조회”는 W02 1회, “로그인 열기”는 W02 0회인지 검증한다.
4. W03 ended 결과를 success/auth-required/external-not-reached/unknown/mixed로 나누고 단계 라벨과 카드 상태를 비교한다.
5. 저장 snapshot 값을 바꾸지 않는 synthetic W01 검사로 Kmong/Prompie 요청 field path와 response issue path를 대조한다. 신규 입력이 필요하다고 판정된 경우에만 A 계약 변경 후보로 분리한다.
6. 이전 등록 목록과 새 조회 success/partial/failed/unknown을 각각 구성하고, card URL/link target 및 unsupported board import 안내를 확인한다.

## 근거

- 배포 QA: https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/QA-CLOUD-20261229.md
- R03 재시험: https://github.com/ik-e/chaja-you/blob/b0516e1b/docs/members/R03/workspace/TEST-20261229-retest/TEST-20261229-retest.md
- 배포 source: `acdf410cc1db2abccd405c3567b98e41eeef00bd`
- 로컬 synthetic browser capture: QA fixture lesson 00000000-0000-4000-8000-000000000001; no external platform requests.

