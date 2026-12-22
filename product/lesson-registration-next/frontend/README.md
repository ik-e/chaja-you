# 차자유 레슨 화면 (R04)

프레임워크와 패키지 없이 표준 HTML, CSS, ES Modules로 만든다. 설계 기준은 R04 workspace의 `TASK-077 UIUX 구현 및 독립검증 계획안 v0.7`, API는 OpenAPI 17.5다.

## 지금 있는 것 (I0)

| 위치 | 내용 |
| :--- | :--- |
| `src/styles/` | 토큰, 공통 부품, 화면 틀. 색상값은 `tokens.css`에만 둔다 |
| `src/core/` | DOM을 쓰지 않는 모듈. API 호출(`api-client.js`), 강조색 계산(`accent.js`), 브라우저 저장(`prefs.js`) |
| `src/ui/` | 화면 틀, 단계 카드, 좌우 패널, 모달, 알림, 강조색 판, 버튼, 진행 막대 |
| `tests/support/mock-server.mjs` | OpenAPI 17.5로 요청과 응답을 검사하는 모의 서버. 장애 주입 지원 |
| `tests/gallery/` | 공통 부품 견본 화면 |

온보딩, 로그인, 레슨, 대행 업무 화면은 아직 없다. `index.html`은 준비 중 문구만 보여 준다.

## 실행

```bash
node tests/support/mock-server.mjs        # http://127.0.0.1:15174/tests/gallery/
node --test "tests/**/*.test.mjs"         # 단위, 통합, 브라우저 시험
```

- Node 22 이상이 필요하다. 브라우저 시험은 설치된 Chrome을 쓰며 위치가 다르면 `CHROME_PATH`로 알려 준다. Chrome이 없으면 건너뜀으로 표시되고, 이는 통과가 아니라 **실행하지 않음**이다.
- 모의 서버는 실제 플랫폼이나 Google에 연결하지 않는다. 시험과 견본 화면은 Docker 이미지에 들어가지 않는다.

## 지킬 것

- 공통 CI가 `package.json`이 없는 것과 `src/main.js`, `src/style.css`가 있는 것을 확인한다.
- `api-client.js`는 실패를 `effect: 'none'`(처리되지 않음)과 `'unknown'`(처리 여부 모름)으로 나눈다. `unknown`을 완료나 실패로 표시하거나 자동으로 다시 보내지 않는다.
- 단계 이름은 `src/ui/step-cards.js`에서만 정한다.
