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
| `index.html`, `styles/app.css` | 홈(시안 A 온보딩 문구·가운데 '시작하기', 아래로 내리면 시안 A 한 페이지 구성의 단계별 진행 절차)과 다섯 단계 메뉴 화면 틀, 시안 A 디자인 토큰 |
| `js/main.js` | 진입점: `#/단계` 화면 전환·잠금(열리면 그 화면으로 이동), 왼쪽 가이드 패널, 홈의 빨간 선, 시연 조건 연결, 서버 연결 표시 |
| `js/steps.js`, `js/progress.js` | 5단계 정의(기본 정보·진행·가격·로그인·미리보기·결과)와 완료 상태(메모리 전용) |
| `js/guide.js` | 모의 진행 가이드(할 일·필수 입력 점검표·필수값 자동 세팅·시연 팁) HTML |
| `js/overview.js` | 홈의 '한눈에 보는 진행 절차': 단계별 하는 일·지금 상태(완료·지금 할 차례·잠김)·그 단계 화면으로 가기 HTML |
| `js/api.js`, `js/config.js` | R03 v03 호출 래퍼(서버 거절과 응답 없음 구분), 접속 설정·loopback 검증 |
| `js/write.js`, `js/kmong-form.js` | ① 기본 정보·② 진행·가격: 크몽 필수값을 두 화면에 나눠 입력(플레이스홀더, 선택 항목은 세그먼트, 칸 아래 빠른 선택·예시 문장). ①'다음'은 편집본 저장, ②'최신본 확정하고 다음'은 확정 → 크몽 규격 확인(R02 준비)까지. 이슈를 입력칸 옆에, 초안 복원 선택(KM-T03) |
| `js/lessons.js`, `js/works.js` | 레슨 저장·업무(준비·승인) 로직(DOM 없음): 서버 기준값, 같은 키 재시도 |
| `js/login.js`, `js/auth.js`, `js/viewer-host.js` | ③ 크몽 로그인: 사이트별 로그인 모달(크몽 활성·숨고 준비 중), 공식 창 자리에 Viewer, 없으면 모의 공식 창(아이디·비밀번호 칸 없음) |
| `js/review.js`, `js/review-values.js` | ④ 미리보기·승인: 서버 검토값(`review.values`)을 표시하고 항목마다 출처(서버 준비값·입력값)를 구분, 서버 값이 없는 항목·입력과 다른 값 경고, 동의 후 '크몽 심사 제출 요청'(승인 직후 실행 전 표시) |
| `js/result.js` | ⑤ 진행·결과: 다섯 줄 상태(강사 승인과 크몽 심사 구분)·결과 헤드라인·사유 코드(이력 항목의 `reason_code`)·지나온 기록, 다시 읽어도 재실행 없음(AH-01) |
| `js/scenario.js`, `js/activity.js` | 시연 조건 패널(KM-T01/03/04/06/07/08, 다음 한 번에만 적용), 지나온 기록(sessionStorage) |
| `js/lesson-fields.js` | 이전 작성 양식 검증(레슨 저장 시험용으로 유지) |

`api/client.py`, `workflow.py`는 이전 H1~H9용 Python 클라이언트이며 현재 화면은 사용하지 않는다(기존 시험 유지를 위해 남김, 정리는 별도 판단).

## 기본 모드와 시연 모드

| 모드 | 여는 방법 | 차이 |
|---|---|---|
| 기본(실서버·CI·L3 검증) | `http://127.0.0.1:5173/` | 시연 조건 패널 없음. 화면이 서버 응답을 바꾸거나 버리지 않음 |
| 시연 | 주소 끝에 `?demo=1`, 또는 공유용 시연본 | 오른쪽 아래 시연 조건 패널(KM-T03·T04·T07·T08, 시연본은 T06 포함), 가이드의 '켜기' 버튼 |

필수값 자동 세팅(합성 예시값)은 두 모드 모두에 있습니다. 저장·확정은 사람이 직접 누릅니다.

## R05 Viewer 시험 화면

`dev/viewer-harness.html`은 R05 Runtime 화면 연결 시험용 고정 화면입니다. 앱을 띄우지 않고, 스크립트·저장소·외부 요청이 없습니다. 이전 UI 선택자(`.tab-btn[data-target="surface-auth"]`, `#viewer-container`)를 그대로 둡니다. 실제 앱의 Viewer 자리는 로그인 모달 안 `#viewer-container[data-testid="kmong-viewer-slot"]`이며, 모달을 열 때만 생깁니다.

## 안전 규칙

- 모든 요청 `cache: no-store`, `credentials: omit`, owner는 `X-Mock-Owner` 헤더로만 전달(본문 금지).
- 응답을 받지 못한 쓰기 요청은 실패로 단정하지 않고 같은 `request_key`로 확인한다.
- 영구 저장소(localStorage) 사용 금지. Viewer grant는 메모리에만 둔다(P3).

## 전체 흐름 시험 (홈 + 5단계)

서버 3개를 띄운 뒤(서버는 `LR_PORTS=integration LR_R05_PORTS=mock`) 아래를 실행한다. ego-browser가 있는 PC용이며 실제 크몽에는 접속하지 않는다.

```bash
ego-browser nodejs < web/dev/e2e-walkthrough.mjs   # 35개 항목(기본 모드 확인 뒤 ?demo=1로 홈 진행 절차·가이드·입력 보조, 서버 검토값 표시, 시연 조건 T01·T03·T04·T07·T08), 끝에 ALL PASSED. 시연본으로는 38개(KM-T06 사유 코드 포함)
```

ego-browser가 없으면 수동으로(시연 조건까지 보려면 `?demo=1`): 홈 '시작하기' → ① 왼쪽 가이드의 '필수값 자동 세팅' 후 '다음: 진행·가격' → ② STANDARD 회당 시간을 50분으로 '최신본 확정하고 다음' → 칸 옆 안내·로그인 잠김, '60분' 버튼으로 고치면 ③으로 이동 → ③ '크몽 로그인 창 열기' → 모달의 '모의 계정으로 로그인' → ④ 동의 후 '크몽 심사 제출 요청'(직후 "아직 실행 전") → ⑤ "크몽 심사 접수를 확인했습니다", '저장된 결과 다시 읽기' 뒤 실행 시작 기록 1건 유지. 크몽 명시 거부(KM-T06)는 서버가 결과를 정하므로 시연본(`dev/build_standalone.py`)에서만 된다.

### 실서버 대조 시험 (R03 후보 + 실제 R02·R05 모듈 + 합성 크몽)

`dev/e2e_review_values_r03.py`는 R03 하네스(`tests/modules/app/e2e_kmong_scenarios.py`)의 서버 기동·화면 조작을 그대로 쓰므로, 그 파일이 있는 R03 후보 체크아웃에 이 `web/`을 얹어 실행한다(MOCK 전용, 외부 접속 없음).

```bash
cd product/lesson-registration
uv run --locked --python 3.12 --group app --group remote --group verification --with jsonschema python web/dev/e2e_review_values_r03.py
```

- **R04-F3:** 승인할 값 표·요금제 표 = HTTP `review.values`(출처 표시, 기간 미추정), 서버 값 없는 항목 경고. 검토 뒤 다른 탭에서 값이 바뀌면 승인이 막히고 화면이 서버 값을 다시 읽어 동의를 푼다. 다시 보낸 승인의 digest·`prep_token` = 서버 basis. 승인 기록의 `values` = 마지막으로 보여 준 검토값, 합성 크몽 접수 금액 = 화면 금액
- **R04-F1:** 크몽 명시 거부 시 결과 화면 사유 상자의 `data-reason-code`가 `VALIDATION_FAILED`

## 시험

```bash
uv run --locked --python 3.12 python dev.py test r04-web   # Python 정적 시험 + node 단위 시험
```

계약 참조: R03 [API 연결표](../tests/modules/app/API-MAP-R04.md)(IF-01 직접 ACK 전까지 R03의 제안).
