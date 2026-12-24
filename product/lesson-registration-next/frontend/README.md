# 차자유 레슨 화면 (R04)

프레임워크와 패키지 없이 표준 HTML, CSS, ES Modules로 만든다. 설계 기준은 R04 workspace의 `TASK-077 UIUX 구현 및 독립검증 계획안 v0.8`, API는 OpenAPI 17.5다.

## 지금 있는 것 (I0~I5, I7)

| 위치 | 내용 |
| :--- | :--- |
| `index.html` → `src/main.js` | 로그인 여부와 레슨 수로 첫 화면을 정하고 주소(`#/...`)에 맞는 화면을 연다 |
| `login/index.html` → `src/login.js` | 로그인(SCR-070). A01이 `/login?error=`로 돌려보내므로 다른 문서로 둔다 |
| `src/ui/pages/` | 온보딩(SCR-000), 계정(SCR-060), 레슨 목록·편집(SCR-010), 플랫폼(SCR-030), 대행 업무(SCR-020: ①② `work.js`, ③④와 승인 뒤 읽기 전용 `work-run.js`), 화면을 여는 동안(`loading.js`), 연결 실패 |
| `src/ui/lesson/` | 레슨 입력(`editor.js`, `fields.js`), 저장·삭제 흐름(`edit-view.js`), 사진·자료와 유튜브 주소(`materials.js`), 가이드·자료 서랍(`side.js`, SCR-015·016) |
| `src/ui/platform/` | 등록물 카드(`listings.js`), 조회 결과 고르기와 불러온 결과(`results.js`), 기다리는 카드(`waiting.js`) |
| `src/ui/work/` | 대행 업무 네 단계의 공통 틀(`frame.js`), 준비한 대상 카드(`review.js`), 결과 카드(`results.js`) |
| `src/ui/overlays/` | 보관 동의·철회(SCR-061), 탈퇴 확인(SCR-063), 저장 충돌(SCR-013), 삭제·불러오기(SCR-014), 처리 여부 확인(SCR-029, `unknown.js`), 불러오기 확인(SCR-031, `import.js`), 사진·자료 사용처(SCR-017, `uses.js`), 플랫폼 로그인(SCR-024, `login.js`), 직접 등록용 작성안과 외부 삭제 승인(SCR-023·027, `work.js`) |
| `src/ui/` | 화면 틀, 단계 카드, 좌우 패널, 자리 표시(`skeleton.js`), 가이드 문구, 모달, 알림, 강조색 판, 화면 밝기(`theme.js`), 버튼, 진행 막대 |
| `src/core/` | DOM을 쓰지 않는 모듈. API 호출, 첫 화면 판단, 화면 주소, 로그인 안내 문구, 강조색 계산, 화면 밝기(`theme.js`), 브라우저 저장, 레슨 입력 변환·검사(`lesson-schema.js`), 작성 진행, 저장 판단과 비교(`draft-recovery.js`), 파일 올리기, 관측 4필드(`observation.js`), 등록물 묶기와 플랫폼 상태(`platform-list.js`), 유튜브 주소 검사(`youtube.js`), 플랫폼별 사진·영상 조건(`media-rules.js`)과 자료의 사용처(`material-uses.js`), 불러오기 조건(`import-validator.js`), 업무 상태 확인(`work-state.js`), 진행 중인 조회 기억(`lookups.js`), 등록할 플랫폼 조건(`work-targets.js`), 준비 결과 읽기(`preparation.js`), 결과 판정(`work-results.js`), 단계 이동 규칙(`work-steps.js`), 고르고 승인하는 동안의 기억(`work-desk.js`) |
| `src/styles/` | 토큰, 공통 부품, 화면 틀, 화면별 모양. 색상값은 `tokens.css`에만 두고, 어두운 값은 같은 파일의 `:root[data-theme="dark"]`에 둔다 |
| `src/theme-boot.js` | 어두운 화면을 고른 사람에게 흰 바탕이 번쩍이지 않도록 두 문서가 스타일보다 먼저 읽는 짧은 스크립트 |
| `tests/support/mock-server.mjs` | OpenAPI 17.5로 요청과 응답을 검사하는 모의 서버. 장애 주입 지원. 레슨·파일 처리는 `mock-lessons.mjs`, 조회·불러오기·승인 실행은 `mock-works.mjs`, 준비 검사는 `mock-preparations.mjs`, 예시 레슨은 `sample-lessons.mjs` |
| `tests/e2e/gates.test.mjs` | 전 화면 실측. 버튼 위계와 간격, 대비, 이름, 넘침, 화면 길이, 키보드 초점, XSS, 어두운 화면의 대비와 경계, 비용 측정(완료 여부, 클릭 수, 되돌아간 횟수, 자동 조작 시간). 훑는 화면은 `tests/support/scenes.mjs`, 재는 법은 `audit.mjs`. 화면을 더하면 `scenes.mjs`에도 넣는다 |
| `tests/live/` | 실제 백엔드와 PostgreSQL에 붙이는 연동 시험. Google, 파일 저장소, 플랫폼은 대역이다 |
| `tests/gallery/` | 공통 부품 견본(`index.html`)과 플랫폼 목록·가져오기 창·사진 자료 견본(`screens.html`, 사진 자료는 `#/materials`, 불러오는 동안은 `#/loading`, 제출 결과는 `#/results`, 삭제 거절은 `#/delete`) |

## 실행

```bash
node tests/support/mock-server.mjs        # 제품 http://127.0.0.1:15174/  견본 http://127.0.0.1:15174/tests/gallery/
HOLD=login node tests/support/mock-server.mjs   # 조회와 등록이 모의 플랫폼 로그인을 기다린다
node --test "tests/**/*.test.mjs"         # 단위, 통합, 브라우저 시험
```

- Node 22 이상이 필요하다. 브라우저 시험은 설치된 Chrome을 쓰며 위치가 다르면 `CHROME_PATH`로 알려 준다. Chrome이 없으면 건너뜀으로 표시되고, 이는 통과가 아니라 **실행하지 않음**이다.
- 모의 서버는 실제 플랫폼이나 Google에 연결하지 않는다. 로그인 버튼도 대역(`tests/support/mock-gis.js`)이다. 시험과 견본 화면은 Docker 이미지에 들어가지 않는다.

### 실제 서버 연동 시험

`LIVE_PYTHON`(백엔드 의존성이 있는 Python)과 `LIVE_DSN`(V12 스키마 `database/schema/001-baseline.sql`을 적용한 **시험 전용 빈 DB**)을 모두 줄 때만 실행한다. 없으면 건너뛰며, 이는 **실행하지 않음**이다. `openssl`과 Chrome도 필요하다.

```bash
LIVE_PYTHON=/경로/venv/bin/python LIVE_DSN="host=127.0.0.1 port=55439 user=cju dbname=cju" node --test tests/live/live.test.mjs
```

- `gateway.mjs`가 화면과 API를 HTTPS 한 주소로 묶는다. 인증서는 실행할 때 만들고 끝나면 지운다.
- `backend.py`는 제목만 옮기는 시험용 변환과 플랫폼 세 곳의 대역을 넣는다. 통과해도 실제 변환 규칙, 실제 로그인 화면, 실제 플랫폼이 확인된 것은 아니다.

## 지킬 것

- 공통 CI가 `src/main.js`, `src/style.css`가 있는 것을 확인한다. `package.json`은 검사 도구(ESLint, Prettier)만 담으며 제품 화면은 패키지를 쓰지 않는다.
- `api-client.js`는 실패를 `effect: 'none'`(처리되지 않음)과 `'unknown'`(처리 여부 모름)으로 나눈다. `unknown`을 완료나 실패로 표시하거나 자동으로 다시 보내지 않는다.
- 단계 이름은 `src/ui/step-cards.js`에서만 정한다.
- 화면 밝기는 이 브라우저의 `cju.theme`에만 남고 서버로 보내지 않는다. 값이 없거나 읽지 못하면 밝게 연다. 판단 규칙은 `core/theme.js`와 `theme-boot.js` 두 곳에 있으므로 함께 고친다(`theme.test.mjs`가 같은지 확인한다).
- 색 토큰을 더하면 밝은 값과 어두운 값을 함께 정한다. 흰 글자를 얹는 회색 면은 `--c-idle-fill`, 회색 글자는 `--c-idle`을 쓴다. 강조색 묶음의 값은 `accent.js`가 바탕에 맞춰 계산해 덮어쓴다.
- 플랫폼과 Google이 그리는 로그인 화면은 어두운 화면에서도 그쪽 색으로 보인다.
- 화면 안의 호출은 `main.js`의 `api`를 쓴다. 로그인 만료(401)와 폐기된 계정(403)은 여기서 로그인 화면으로 보낸다.
- 레슨 저장은 `L03`을 다시 읽어 비교한 뒤에만 보낸다(D-4: 화면 비교). 다시 읽기와 저장 사이의 짧은 틈에 생긴 변경은 화면만으로 막을 수 없다.
- 사용자 데이터의 정본은 서버다(R01 협의, 2026-12-23). 로그아웃, 만료, 탈퇴 때와 로그인 화면이 열릴 때 탭에 남은 사용자 상태를 모두 지우고, 다시 로그인하면 서버에서 새로 읽는다. 저장하지 않은 입력은 복원하지 않으며, 새로고침하기 전에 브라우저가 묻는다.
- 업무 목록을 주는 API가 없다. 만료나 로그아웃 뒤에는 진행하던 업무 번호를 알 수 없으므로 플랫폼 조회로 결과를 확인한다.
- 다른 탭에서 새로 로그인해 `XSRF-TOKEN`이 바뀌면 요청을 보내지 않고 상태를 지운 뒤 처음부터 다시 연다.
- 탈퇴 응답을 받지 못하면 처리됐는지 단정하지 않고 다시 로그인해 확인하도록 안내한다.
- 소개 영상은 독립 메뉴나 별도 API로 두지 않는다(R01 회신, 2026-12-23). 유튜브 주소를 레슨의 사진·자료(`materials`의 바깥 주소)로 `L04`·`L05`에 저장한다. 제목이나 썸네일을 받으려고 유튜브에 요청하지 않는다. 영상 파일, 플랫폼별 변환, 자료를 연결하면 등록이 막히는 문제(`MATERIALS_NOT_SUPPORTED`)는 R01이 백엔드에서 검토한다.
- 자료의 연결을 풀고 저장해도 서버에는 연결 없는 자료로 남는다. 화면에도 그렇게 적는다.
- 자료의 사용처(SCR-017)는 서버에 저장되지 않는다. 계약의 자료에 `{ url, targets }`만 있어 `src/core/material-uses.js`가 화면을 여는 동안만 들고 있고, 저장 요청에는 싣지 않는다. 저장할 칸이 계약에 생기면 이 모듈만 바꾼다. 저장된 사진은 형식과 용량을 알 수 없어 막지 않고 확인 필요로 보인다.
- 플랫폼 조건은 R02 조사(2026-12-24)의 화면 안내 기준이다. 확인하지 못한 조건으로는 막지 않는다. 조건이 바뀌면 `src/core/media-rules.js`의 표만 고친다.
- 플랫폼 목록은 `platformState`가 나눈 상태(확인 필요, 등록 확인됨, 찾은 등록물 없음, 아직 확인 전)만 쓴다. 조회 실패를 등록 안 됨으로 적지 않는다.
- 불러오기(`I01`)의 응답을 못 받으면 새로 보내지 않는다. 사용자가 확인을 누르면 **같은 요청**으로 기존 업무 번호를 찾는다. 조회(`W02`)도 스스로 다시 보내지 않는다.
- 플랫폼 로그인 주소는 로그인 창(SCR-024)이 열려 있는 동안 그 안의 iframe에만 있다. 창을 닫으면 지우고 저장소에는 남기지 않는다.
- 승인(`W03`)은 보내기 전에 `cju.work`에 무엇을 보내는지 적는다. 응답을 못 받으면 사용자가 확인을 누를 때 **같은 요청**으로 업무 번호를 찾는다. 이미 반영됐거나 반영 여부를 모르는 대상은 다시 준비하지 않는다.
- `cju.work`와 `cju.works`에는 번호와 고른 대상만 둔다. 준비한 입력값은 메모리에만 있어 새로고침하면 다시 준비한다. 결과를 보면 지운다.
- 레슨 목록 위의 진행 중인 업무 안내(`src/ui/lesson/works-now.js`)는 `cju.works`에 있는 업무만 `W04`로 확인한다. 내 업무 목록 API가 없어 다른 탭이나 다시 로그인한 뒤의 업무는 보이지 않는다.
- `cju.lookups`에는 진행 중인 조회와 불러오기의 번호와 대상만 두고, 결과를 확인하면 지운다.
- 상품이 둘 이상이면 첫 상품만 펴 둔다(화면 길이 3배 이내). 접힌 칸으로 옮길 때는 `fields.focus`가 편다.
- 레슨 자료의 바깥 주소는 스스로 불러오지 않는다. 업로드 허가 주소와 값은 화면이나 기록에 남기지 않는다.
- 개인 정보나 업무 번호를 탭에 기억할 때는 `tabStore`만 쓴다. 로그아웃과 탈퇴 때 모두 지운다.

- 자리 표시는 다른 메뉴로 옮겨 0.2초가 지나도 열리지 않을 때만 보인다. 같은 메뉴 안에서는 보던 화면을 그대로 둔다. 장식은 읽지 않게 하고 상태 글자를 함께 둔다.
- 비용 측정의 시간은 자동 조작이 모의 서버의 화면을 기다린 시간이다. 사람이 읽고 판단하는 시간이 아니므로 사용 시간으로 인용하지 않는다.
- 레슨 삭제가 `409`로 거절되면 이 탭이 기억하는 업무로 가는 링크를 보인다. 다른 탭이나 만료 전에 시작한 업무는 알 수 없어 서버의 이유만 보인다.

## 배포할 때 연결할 것 (R01 결정, 2026-12-23)

- **Google 클라이언트 ID(IF-UI-02):** 환경 설정값을 배포나 서버 기동 때 `login/index.html`의 `<meta name="google-client-id" content="">`에 넣는다. 넣는 방법은 R01이 정한다. 비어 있으면 로그인 버튼이 잠긴다.
- **이용약관·개인정보 처리방침 주소(FN-COM-08):** `index.html`과 `login/index.html`의 `<meta name="terms-url" content="">`, `<meta name="privacy-url" content="">`에 같은 값을 넣는다. 주소와 넣는 방법은 R01이 정한다. `https` 주소만 링크가 되고, 비어 있으면 그 링크를 보이지 않는다.
- **같은 주소에서 API 부르기(IF-UI-01):** 화면과 API를 한 HTTPS 주소에서 제공하고 `/api` 접두사는 붙이지 않는다. 화면은 지금처럼 `/account` 같은 상대 경로로 부른다. 프록시와 HTTPS는 R01이 구성한다.

## 제목 안내의 근거

레슨 제목 칸 아래의 규칙은 크몽 화면 안내(10~30자, `: + - # / . ( )`), 프람피 입력칸 제한(30자), 뮬 공지(이모지)를 옮긴 것이다. 플랫폼 서버가 실제로 거부하는지는 확인하지 않았다. 탈잉은 지원 대상(6곳)이 아니라서 적지 않았다.
