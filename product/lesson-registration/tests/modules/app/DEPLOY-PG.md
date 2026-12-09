# R03 PostgreSQL 서버 실행·인계 안내 (MOCK 전용)

기준: 고정 설계 RB-03 `d81081486b7f14b277c367d5b1fdac882022b247`, 개발 기준 DEV-BASELINE-20261202. 이 문서의 모든 실행은 명시적 MOCK 환경이며 외부 플랫폼 실제 실행·실제 자격증명·운영 환경을 다루지 않는다. 이 안내를 시험한 환경은 Windows 11, Python 3.12, PostgreSQL 14.24, psycopg 3.2.10이다. Docker·SSH VM·AWS는 이 PC에서 시험하지 못했다(아래 "검증하지 못한 것").

## 1. 준비
- Python 3.12, uv, PostgreSQL 14 이상(시험은 14.24). 제품 폴더에서 `uv sync --locked --group app`.
- `psycopg[binary]==3.2.10`은 공유 `pyproject.toml`/`uv.lock`에 아직 없다(공통 채택은 R01·R02와 검증 뒤 결정). 지금은 `uv run ... --with 'psycopg[binary]==3.2.10'`으로 추가한다. 공통 채택 시 R01이 dependency group과 잠금 파일을 갱신해야 한다.
- 빈 데이터베이스를 만들고 R02의 고정 DDL을 적용한다. 이미 테이블이 있으면 적용하지 않는다.

```
LR_DATABASE_URL="postgresql://user:***@host:5432/dbname"
python -m lesson_registration.app.pg_admin apply-ddl --ddl <native-schema 파일>   # 빈 DB에만
python -m lesson_registration.app.pg_admin check                                    # 9 테이블·97 컬럼 확인
```

종료 코드: 0 정상, 1 확인·적용 실패(적용은 기존 테이블이 있으면 아무것도 바꾸지 않고 실패), 2 설정 오류. 연결 문자열은 출력하지 않는다. 마이그레이션 파일은 R02가 관리하고 R03이 이 도구로 적용한다.

## 2. 서버 실행
```
LR_DATABASE_URL=... python -m lesson_registration.app.pg_serve
```
| 환경 변수 | 기본 | 설명 |
|---|---|---|
| `LR_DATABASE_URL` | 필수 | PostgreSQL 연결 문자열. 로그·오류에 쓰지 않는다 |
| `LR_ENVIRONMENT` | `mock` | `mock`만 허용, 그 밖은 시작하지 않는다 |
| `LR_BIND` | `127.0.0.1` | loopback만 허용(`::1`, `localhost`) |
| `LR_PORT` | `8000` | 1~65535 |
| `LR_WORKER_INTERVAL` | `2` | 작업자 실행 주기(초), 0 초과 |
| `LR_ALLOWED_ORIGINS` | 없음 | 브라우저 출처(쉼표 구분, 정확한 출처만) |
| `LR_PORTS` | `mock` | `mock`: 독립 시험용 MOCK 포트. `integration`: 실제 모듈 연결(아래) |
| `LR_R05_PORTS` | 없음 | `integration`에서 필수. `package.module:factory` 또는 명시적 `mock` |
| `LR_WEB_DIR` | 없음 | R04 화면 폴더(`index.html`이 있어야 함, 예: `web/`). 같은 서버·같은 출처에서 화면(`/`)을 서비스한다. 이 값이 있고 `LR_ALLOWED_ORIGINS`가 없으면 허용 출처는 이 서버 자신의 주소가 된다 |
| `LR_MOCK_OWNER` | 없음 | 화면을 `?owner=` 없이 열었을 때 Viewer 소켓이 쓸 모의 소유자(UUID). 화면의 기본 소유자와 같아야 한다 |
| `LR_MOCK_ASSET_DIR` | 없음 | 합성 이미지 파일 폴더(파일 이름 = asset id). 없는 폴더면 시작하지 않는다 |

- `GET /healthz`: DB에 `SELECT 1`을 해 200 `ok` 또는 503 `unavailable`.
- 한 프로세스가 API와 작업자 스레드를 함께 띄운다. 작업자는 수락된 업무를 실행·판정하는 유일한 호출자이고, 같은 목표를 두 번 실행하지 않는다(선점 기록). 서버를 여러 개 띄워도 같은 보장이 적용된다. 중단하면 작업자도 멈춘다.
- 지원 경로: 레슨(A07·A09~A13·A15), 업무(W01·W02·W04·W05·W06), 인증(W03), 결과(A17·A18·A25), 종료(A26·A27·A30). 기존 H1-H9 경로(`/v1/sources`, `/v1/registrations`)는 이 서버에서 404다. H1–H9 시험은 호환 API용 PostgreSQL 진입점에서 실행한다. A16도 지원. 미구현: A01~A06·A14·A19~A24·A28·A29·A31~A35(구현 20/40).
- 기본(`LR_PORTS=mock`)에서 정보 준비(R02)·원격 인증·실행(R05)·판정은 `app/mock_ports.py`의 결정적 MOCK이고, 이 구성은 독립 시험으로만 센다. 실제 모듈은 `build_services(dsn, registry=, preparer=, runtime=, executor=, evaluator=)`에 주입한다. 실행기는 요청의 `permit_check()`를 전송 직전에 호출해야 한다.

### 실제 모듈 연결 (`LR_PORTS=integration`)
```
LR_PORTS=integration LR_R05_PORTS=package.module:factory LR_DATABASE_URL=... python -m lesson_registration.app.pg_serve
```
- 정보 준비: R02 `PreparationProvider`를 `R02PreparationAdapter`로 연결(추출기는 모델 호출 없음, 값은 강사 답변에서 옴).
- 원격 인증·실행·관찰: R05 겉면. `factory()`가 인자 없이 호출되어 `runtime`(`open`, `verify`), `executor`(`execute`), `observer`(`observe`)를 가진 dict 또는 객체를 돌려줘야 한다(`PORT-CONTRACT-R05.md`). 판정은 그 observer 위의 `RuleEvaluator`.
- **`host` 인자**: 연결 함수가 인자를 하나 받으면 R03이 `host`를 넘긴다(인자가 없으면 그대로 호출). `host`는 두 호출만 연다. DB 저장소와 인증 객체는 넘기지 않는다.
  - `host.consume_viewer_grant(grant, access_id, generation)`: 화면이 가져온 로그인 화면(Viewer) 접속권(grant)이 진짜인지 확인하고 **한 번만** 통과시킨다. 소유자는 접근 정보가 알려 주므로 넘기지 않는다. 접근 철회·로그인 완료·종료·세션 만료·접속권 만료(5분)·계정 비활성·새로 고침(`REFRESH`)으로 바뀐 이전 접속권·다른 세대·잘못된 값은 모두 같은 오류(`AUTH_REQUIRED`)로 거절하고 이유는 알려 주지 않으며 아무것도 바꾸지 않는다. 통과하면 `{access_id, generation, platform_id, environment, scope{purpose, work_id, goal_id}, session_expires_at}`를 돌려준다. 접속권은 R03이 발급한다(`OPEN`/`REFRESH` 응답).
  - `host.record_cleanup(access_id, generation, outcome, evidence_id=None)`: 세션 정리 결과 보고(`PENDING`·`FAILED`·`UNKNOWN`·`DISPOSED`, `DISPOSED`만 근거 ID 필수·최종). 차단된 접근에만 기록되고 차단을 풀지 못한다.
  - `host.read_approved_asset(access_id, generation, attempt_id, asset_id)` → 바이트: 실행 중인 그 시도에만, 쓰기 허용 확인(`permit_check`와 같은 확인)을 통과한 접근에만, 강사가 승인한 대표 이미지(`prepared_values.main_images`)에 있는 `asset_id`만 읽고, 내용이 승인된 `digest`·`bytes`와 같을 때만 돌려준다. 모의 시험의 원본은 `LR_MOCK_ASSET_DIR`의 합성 파일이다(폴더 밖은 읽지 못함). 맞지 않으면 사유를 알리지 않는 `AUTH_REQUIRED`, 승인되지 않은 자료는 `PERMISSION_DENIED`, 내용 불일치·읽기 불가는 `RUNTIME_ERROR`.
  - `host.record_observation(access_id, generation, attempt_id, {"source_revision": str, "facts": {...}})` → `record_id`: 읽기 전용 관측이 본 것을 그 시도의 OBSERVATION 이력으로 R03이 저장한다(검증 단계의 그 시도에만, 크기 64KB 이하). R05는 이 `record_id`를 `observe` 응답의 `evidence_refs`와 `facts[].anchor_ref`에 넣는다. 이력 조회(A25)에는 기록 종류·출처·목표만 나오고 `facts` 원문은 나오지 않는다. `host.read_observation(access_id, generation, record_id)`로 같은 접근·세대에서 다시 읽을 수 있다.
  - **엄격 근거 확인**: 실제 R05가 연결된 서버(`LR_PORTS=integration`, R05가 `mock`이 아님)는 "확정"(`CONFIRMED`)·"부재 증명" 판정이 인용한 근거가 **이 시도의 저장된 OBSERVATION 기록**이 아니면 판정을 `UNKNOWN`(`PROOF_NOT_RECORDED`)으로 낮춘다. 가리키는 곳이 없는 UUID로는 확정되지 않는다. MOCK 포트 구성은 기존대로 형식만 확인한다.
  - **Viewer(R05 `viewer_router`)**: R05의 연결 함수가 돌려주는 묶음에 `viewer_router`(= `make_router(allowed_origin=, resolve_owner=, authorize_access=)`)가 있으면 R03이 앱에 붙여 같은 출처(같은 주소·포트)에서 `GET /remote/viewer.js`, `WS /remote/viewer/ws`를 연다. 시작 로그와 `/healthz`의 `ports.viewer`가 `r05`로 표시된다. R03이 넘기는 값: `allowed_origin`은 `LR_ALLOWED_ORIGINS`의 **정확히 하나**(없거나 둘 이상이면 시작하지 않는다, 종료 코드 2), `resolve_owner`는 HTTP와 같은 모의 `X-Mock-Owner` 헤더(loopback 클라이언트만, UUID 형식), `authorize_access`는 그 접근 ID·세대가 그 소유자 것일 때만 참(`PgAuth.owns_access`, 다른 소유자·세대·없는 ID는 모두 거짓). WebSocket은 Viewer가 있을 때만 켠다(`uvicorn ws=websockets`). 브라우저는 WebSocket에 헤더를 직접 붙일 수 없으므로 화면의 개발 서버·프록시가 `/remote/viewer/ws`를 WebSocket으로 R03에 넘기며 `X-Mock-Owner`를 붙여야 한다(모의 전용, 운영 인증 아님). 화면은 `attach` 메시지 `{"t":"attach","grant":{"viewer_grant","generation","access_id"}}`로 연결한다(`OPEN`/`REFRESH` 응답의 접속권·세대와 영수증의 `access_id`).
  - **같은 출처 화면(`LR_WEB_DIR`)**: 화면·API·Viewer가 한 주소(예: `http://127.0.0.1:8000`)에서 열려 R04 화면의 기본 설정(`apiBase=http://127.0.0.1:8000`, Viewer `/remote/viewer.js`)이 그대로 맞는다. 화면은 맨 마지막에 붙으므로 API·Viewer 경로가 항상 우선한다. `GET /`은 `?owner=<UUID>`(없으면 `LR_MOCK_OWNER`)로 모의 소유자 쿠키(`lr_mock_owner`, HttpOnly, SameSite=Strict, 경로 `/`)를 심는다. Viewer WebSocket은 브라우저가 헤더를 붙일 수 없으므로 이 쿠키(또는 `X-Mock-Owner` 헤더)로 소유자를 확인하며, loopback 클라이언트만 받는다. 둘 다 없으면 소유자가 없어 연결이 거절된다.
  - **접속권으로 접근 찾기**: 계약의 `ViewerGrant`에는 `access_id`가 없다(서버가 접속권을 접근에 묶는다). 그래서 화면은 `viewer_grant`와 `generation`만 보내고, R03이 `PgAuth.access_for_grant(owner, grant, generation)`로 그 소유자의 사람 로그인 단계·차단되지 않음·만료 전 접속권의 접근을 찾아 준다(조회는 접속권을 소모하지 않고, 소모는 `consume_viewer_grant`). R05 연결 함수는 `make_router(..., resolve_access=)`로 받는다. `access_id`가 같이 오면 그대로 쓴다.
  - 서버가 만들어진 뒤에 연결되므로 함수 안에서 바로 호출하지 말고 요청을 처리할 때 호출한다(그 전에 부르면 오류).
- registry(허용 목표·규칙 표)는 R03의 MOCK 표이며 외부 모듈이 아니다.
- 대체 없음: `integration`인데 R05 설정이 없거나 모듈·함수를 불러오지 못하거나 메서드가 없으면 시작하지 않는다(종료 코드 2, 오류에는 단계와 예외 종류만, 값은 없음). R05를 MOCK으로 두려면 `LR_R05_PORTS=mock`을 명시해야 하고 `/healthz`의 `ports`에 `mock`으로 표시된다. 시작 로그와 `/healthz`에서 `{registry, preparer, runtime, executor, judge}`가 무엇인지 확인한다.

## 3. 인증과 접근 (중요)
이 서버에는 운영용 인증이 없다. 사용자는 합성 헤더 `X-Mock-Owner: <account uuid>`로만 식별되고, 이 헤더는 loopback 클라이언트에서 온 요청만 받는다. 따라서 `LR_BIND`는 loopback이어야 하고 서버는 그 밖의 주소로 시작하지 않는다. 같은 호스트의 화면(R04)이나 프록시가 이 서버에 접속하는 구성에서만 쓸 수 있다. 다른 호스트에서 접속하거나 외부에 공개하려면 소유자 확인 방식(`create_app`의 `owner_resolver`)과 TLS가 먼저 필요하며, 이는 R01·R04와 정할 항목이다.

## 4. 시험
전체 모듈(각각 임시 PostgreSQL을 만들고 끝나면 정리, 서버 바이너리 위치는 `PG_BIN`):
```
uv run --locked --python 3.12 --group app --with 'psycopg[binary]==3.2.10' --with jsonschema \
  python product/lesson-registration/tests/modules/app/postgres/run_all.py
```
16개 모듈이 모두 통과한다. 기존 시험은 `uv run --locked --python 3.12 --group app --group verification python dev.py test r03-app`(기존 H1–H9와 레슨 호환 API 대상). 테스트는 loopback 임시 PostgreSQL 클러스터와 개별 스키마를 만든다.
`test_deploy`는 실제 서버 프로세스와 실제 소켓으로 레슨 입력부터 종료까지, 작업자 자동 실행, 서버 재시작 뒤 상태 유지, 설정 오류, 관리 도구를 확인한다.

## 5. R01 공통 환경 연결 시 확인할 것
1. 공통 PostgreSQL 주요 버전과 드라이버(R03·R02는 14.24, psycopg 3.2.10으로 공동 시험을 시작). 확정하면 `pyproject.toml`·`uv.lock`에 반영.
2. 컨테이너에서 쓰려면: 이미지는 Python 3.12와 `--group app` 의존성, `psycopg[binary]`(libpq 별도 설치 불필요)만 있으면 된다. 프로세스는 1개(`python -m lesson_registration.app.pg_serve`), 상태는 모두 PostgreSQL에 있어 컨테이너는 상태가 없다. 헬스 확인은 `/healthz`. 다만 위 3번 때문에 컨테이너 안에서 loopback에만 바인딩되므로 같은 네트워크 네임스페이스의 프록시·화면이 필요하거나 owner 확인이 먼저 정해져야 한다.
3. 비밀(`LR_DATABASE_URL`)은 환경 변수로만 주입하고 이미지·저장소·로그에 넣지 않는다.
4. 종료 신호(SIGTERM)를 받으면 uvicorn이 정상 종료하고 작업자 스레드가 멈춘다. 처리 중이던 선점은 다음 기동에서 시도 불명(UNKNOWN)으로 복구되며 다시 실행되지 않는다.
5. 로그: 작업자 오류는 서버 로그에만 남고 API 응답에는 나가지 않는다. 연결 문자열·열람 토큰은 어디에도 기록하지 않는다.

## 6. 검증하지 못한 것
- Docker 이미지 빌드·실행, Docker Compose, SSH VM 배포, AWS(EC2·RDS) 환경: 이 PC에 Docker가 없고 VM·AWS 접속 권한이 없어 시험하지 못했다.
- 프록시를 거친 HTTP 왕복과 R04 화면 연동, R05 실제 모듈 연동(R05 겉면이 아직 없어 가짜 겉면으로 연결 방식만 확인). R02 연결은 `LR_PORTS=integration`으로 가능.
- PostgreSQL 14.24 외 버전, RDS 환경에서의 잠금·성능.
- 장시간 운영, 다중 서버 동시 기동 부하, 대량 데이터.
