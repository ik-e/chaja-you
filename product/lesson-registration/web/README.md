# r04-web — 크몽 최초 등록 화면 (TASK-062, R04)

결정 시안 A(빨간 선) + 단계별 화면 전환. 순수 HTML/CSS/JS(ES modules), 설치·빌드 없음. **모의 환경 전용**이며 실제 크몽에는 접속하지 않는다.

## 실행 (로컬 모의, 한 번 준비 후 반복)

```bash
# 0) PostgreSQL 14 (Homebrew의 postgresql@14는 지원 종료로 설치 불가 → Docker, loopback 전용)
docker run -d --name lr-pg14 -p 127.0.0.1:55432:5432 -e POSTGRES_PASSWORD=<로컬용 비밀번호> -e POSTGRES_DB=lesson_registration postgres:14
cd product/lesson-registration
export PYTHONPATH=src LR_DATABASE_URL="postgresql://postgres:<비밀번호>@127.0.0.1:55432/lesson_registration"
RUN="uv run --locked --python 3.12 --group app --with psycopg[binary]==3.2.10"
# 1) 처음 한 번: 스키마(R02 DDL)와 화면용 기본 사용자
$RUN python -m lesson_registration.app.pg_admin apply-ddl --ddl ../../docs/artifacts/planning/lesson-registration-20261130/R01/team-integrated-detail-design/native-schema-v03.sql
docker exec -i lr-pg14 psql -U postgres -d lesson_registration < web/dev/seed-local-owner.sql
# 2) R03 서버: 화면 출처를 정확히 허용해야 한다
LR_ALLOWED_ORIGINS=http://127.0.0.1:5173 $RUN python -m lesson_registration.app.pg_serve
# 2-1) 준비 단계까지 R02 실제 모듈로 보려면 서버에 LR_PORTS=integration LR_R05_PORTS=mock 를 함께 준다
# 3) 화면 정적 서버 후 브라우저에서 http://127.0.0.1:5173/
cd web && python3 dev/serve.py 5173   # 캐시를 끈 loopback 정적 서버
```

- 서버가 사용자를 인정하려면 `accounts`에 활성 계정이 있어야 한다(없으면 403). `dev/seed-local-owner.sql`이 화면 기본 사용자(`a4a4a4a4-0000-4000-8000-000000000004`)를 넣는다. 로컬 모의 DB 전용.
- 서버 주소·사용자는 `?api=http://127.0.0.1:8000&owner=<UUID>`로 바꿀 수 있다(loopback http만 허용, 세션 동안 유지).
- `?dev=1`은 단계 잠금을 모두 푼다(화면 골격 확인용, 제품 동작 시험에는 쓰지 않는다).
- 시험에 쓴 DB는 14.25(Docker 이미지 `postgres:14`)이며 팀 잠정 기준 14.24와 패치 버전이 다르다.

## 구성

| 경로 | 역할 |
|---|---|
| `index.html`, `styles/app.css` | 5단계 화면 틀, A안 디자인 토큰 |
| `js/main.js` | 진입점, 서버 연결 표시 |
| `js/router.js` | 해시 라우터(`#write` `#ready` `#login` `#review` `#result`), 단계 잠금, 진행 선 |
| `js/progress.js` | 단계 완료 상태(메모리 전용) |
| `js/api.js` | R03 v03 호출 래퍼: 서버 거절(problem)과 응답 없음(unknown)을 구분 |
| `js/config.js` | 접속 설정, loopback 주소 검증 |
| `js/stages.js` | 5단계 화면 등록부 |
| `js/write.js` | 1단계 작성 화면(P1): 입력·임시저장·확정 저장·복원·충돌·응답 유실 |
| `js/lessons.js` | 레슨 저장 로직(DOM 없음): 서버 기준값 사용, 확정 뒤 rebase, 같은 키 재시도 |
| `js/lesson-fields.js` | 입력 항목·검증(항목 키는 R02 대응표 확인 전) |
| `js/ready.js`, `js/kmong-form.js`, `js/works.js` | 2단계 크몽 준비(P2): 입력, 업무 생성·준비, 이슈를 입력칸 옆에 표시 |
| `js/review.js` | 4단계 미리보기·승인(P4): 승인 요청, 사유 코드 안내, 승인 뒤 실행 전 표시 |
| `js/result.js` | 5단계 진행·결과(P5): 저장된 진행·결과·반영 값·기록 읽기, 다시 읽어도 재실행 없음 표시 |
| `js/login.js`, `js/auth.js`, `js/viewer-host.js` | 3단계 크몽 로그인(P3): 인증 API, 완료 판정, Viewer 연결부(모듈이 없으면 모의 확인만) |

`api/client.py`, `workflow.py`는 이전 H1~H9용 Python 클라이언트이며 현재 화면은 사용하지 않는다(기존 시험 유지를 위해 남김, 정리는 별도 판단).

## 안전 규칙

- 모든 요청 `cache: no-store`, `credentials: omit`, owner는 `X-Mock-Owner` 헤더로만 전달(본문 금지).
- 응답을 받지 못한 쓰기 요청은 실패로 단정하지 않고 같은 `request_key`로 확인한다.
- 영구 저장소(localStorage) 사용 금지. Viewer grant는 메모리에만 둔다(P3).

## 전체 흐름 시험 (5개 화면)

서버 3개를 띄운 뒤(서버는 `LR_PORTS=integration LR_R05_PORTS=mock`) 아래를 실행한다. ego-browser가 있는 PC용이며 실제 크몽에는 접속하지 않는다.

```bash
ego-browser nodejs < web/dev/e2e-walkthrough.mjs   # 11개 항목, 끝에 ALL PASSED
```

ego-browser가 없으면 수동으로: ① 레슨 입력(회당 50분)·확정 저장 → ② 크몽 준비 입력 후 50분이 안내와 함께 유지되고 로그인이 잠기는지, 60분으로 고치면 열리는지 → ③ 로그인 시작·완료 → ④ 체크 전 승인 불가, 승인 직후 "아직 실행 전" → ⑤ 결과 "끝남", '다시 읽기' 뒤 실행 시작 기록 1건 유지.

## 시험

```bash
uv run --locked --python 3.12 python dev.py test r04-web   # Python 정적 시험 + node 단위 시험
```

계약 참조: R03 [API 연결표](../tests/modules/app/API-MAP-R04.md)(IF-01 직접 ACK 전까지 R03의 제안).
