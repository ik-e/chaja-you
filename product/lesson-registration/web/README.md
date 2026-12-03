# r04-web — 크몽 최초 등록 화면 (TASK-062, R04)

결정 시안 A(빨간 선) + 단계별 화면 전환. 순수 HTML/CSS/JS(ES modules), 설치·빌드 없음. **모의 환경 전용**이며 실제 크몽에는 접속하지 않는다.

## 실행

```bash
# 1) R03 서버(PostgreSQL 필요): 화면 출처를 정확히 허용해야 한다
LR_DATABASE_URL=... LR_ALLOWED_ORIGINS=http://127.0.0.1:5173 python -m lesson_registration.app.pg_serve
# 2) 화면 정적 서버
cd product/lesson-registration/web && python3 -m http.server 5173 --bind 127.0.0.1
# 3) 브라우저: http://127.0.0.1:5173/
```

- 서버 주소·사용자는 `?api=http://127.0.0.1:8000&owner=<UUID>`로 바꿀 수 있다(loopback http만 허용, 세션 동안 유지).
- `?dev=1`은 단계 잠금을 모두 푼다(화면 골격 확인용, 제품 동작 시험에는 쓰지 않는다).

## 구성

| 경로 | 역할 |
|---|---|
| `index.html`, `styles/app.css` | 5단계 화면 틀, A안 디자인 토큰 |
| `js/main.js` | 진입점, 서버 연결 표시 |
| `js/router.js` | 해시 라우터(`#write` `#ready` `#login` `#review` `#result`), 단계 잠금, 진행 선 |
| `js/progress.js` | 단계 완료 상태(메모리 전용) |
| `js/api.js` | R03 v03 호출 래퍼: 서버 거절(problem)과 응답 없음(unknown)을 구분 |
| `js/config.js` | 접속 설정, loopback 주소 검증 |
| `js/stages.js` | 단계별 화면(P0는 골격, P1~P5에서 채움) |

`api/client.py`, `workflow.py`는 이전 H1~H9용 Python 클라이언트이며 현재 화면은 사용하지 않는다(기존 시험 유지를 위해 남김, 정리는 별도 판단).

## 안전 규칙

- 모든 요청 `cache: no-store`, `credentials: omit`, owner는 `X-Mock-Owner` 헤더로만 전달(본문 금지).
- 응답을 받지 못한 쓰기 요청은 실패로 단정하지 않고 같은 `request_key`로 확인한다.
- 영구 저장소(localStorage) 사용 금지. Viewer grant는 메모리에만 둔다(P3).

## 시험

```bash
uv run --locked --python 3.12 python dev.py test r04-web   # Python 정적 시험 + node 단위 시험
```

계약 참조: R03 [API 연결표](../tests/modules/app/API-MAP-R04.md)(IF-01 직접 ACK 전까지 R03의 제안).
