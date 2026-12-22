# 차자유 레슨 화면 (R04)

프레임워크와 패키지 없이 표준 HTML, CSS, ES Modules로 만든다. 설계 기준은 R04 workspace의 `TASK-077 UIUX 구현 및 독립검증 계획안 v0.7`, API는 OpenAPI 17.5다.

## 지금 있는 것 (I0, I1)

| 위치 | 내용 |
| :--- | :--- |
| `index.html` → `src/main.js` | 로그인 여부와 레슨 수로 첫 화면을 정하고 주소(`#/...`)에 맞는 화면을 연다 |
| `login/index.html` → `src/login.js` | 로그인(SCR-070). A01이 `/login?error=`로 돌려보내므로 다른 문서로 둔다 |
| `src/ui/pages/` | 온보딩(SCR-000), 계정(SCR-060), 연결 실패. `pending.js`는 레슨(I2)과 플랫폼(I3)이 들어오면 지운다 |
| `src/ui/overlays/` | 보관 동의·철회(SCR-061), 탈퇴 확인(SCR-063) |
| `src/ui/` | 화면 틀, 단계 카드, 좌우 패널, 가이드 문구, 모달, 알림, 강조색 판, 버튼, 진행 막대 |
| `src/core/` | DOM을 쓰지 않는 모듈. API 호출, 첫 화면 판단, 화면 주소, 로그인 안내 문구, 강조색 계산, 브라우저 저장 |
| `src/styles/` | 토큰, 공통 부품, 화면 틀, 화면별 모양. 색상값은 `tokens.css`에만 둔다 |
| `tests/support/mock-server.mjs` | OpenAPI 17.5로 요청과 응답을 검사하는 모의 서버. 장애 주입 지원 |
| `tests/gallery/` | 공통 부품 견본 화면 |

## 실행

```bash
node tests/support/mock-server.mjs        # 제품 http://127.0.0.1:15174/  견본 http://127.0.0.1:15174/tests/gallery/
node --test "tests/**/*.test.mjs"         # 단위, 통합, 브라우저 시험
```

- Node 22 이상이 필요하다. 브라우저 시험은 설치된 Chrome을 쓰며 위치가 다르면 `CHROME_PATH`로 알려 준다. Chrome이 없으면 건너뜀으로 표시되고, 이는 통과가 아니라 **실행하지 않음**이다.
- 모의 서버는 실제 플랫폼이나 Google에 연결하지 않는다. 로그인 버튼도 대역(`tests/support/mock-gis.js`)이다. 시험과 견본 화면은 Docker 이미지에 들어가지 않는다.

## 지킬 것

- 공통 CI가 `package.json`이 없는 것과 `src/main.js`, `src/style.css`가 있는 것을 확인한다.
- `api-client.js`는 실패를 `effect: 'none'`(처리되지 않음)과 `'unknown'`(처리 여부 모름)으로 나눈다. `unknown`을 완료나 실패로 표시하거나 자동으로 다시 보내지 않는다.
- 단계 이름은 `src/ui/step-cards.js`에서만 정한다.
- 화면 안의 호출은 `main.js`의 `api`를 쓴다. 로그인 만료(401)와 폐기된 계정(403)은 여기서 로그인 화면으로 보낸다.
- 개인 정보나 업무 번호를 탭에 기억할 때는 `tabStore`만 쓴다. 로그아웃과 탈퇴 때 모두 지운다.

## 아직 연결하지 않은 것

- **Google 클라이언트 ID:** `login/index.html`의 `google-client-id`가 비어 있어 배포본의 로그인 버튼은 잠겨 있다. 넣는 방법은 `IF-UI-02`에서 정한다.
- **같은 주소에서 API 부르기:** 화면은 `/account`처럼 같은 출처를 부른다. 프록시 구성은 `IF-UI-01`에서 정한다.
