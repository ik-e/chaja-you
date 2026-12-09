# 로컬 시연 시작

이 실행은 Windows의 현재 사용자 DPAPI와 PostgreSQL 14를 사용하는 합성 MOCK 시연이다. 브라우저 UI, R02 준비, R03 API/작업자, R05 브라우저 runtime, 합성 크몽 사이트를 연결한다. 실제 크몽이나 OpenAI에 연결하지 않는다.

## 한 번만 준비

PostgreSQL 14에 `lr_demo_*` 형식의 빈 로컬 데이터베이스를 만든 뒤 제품 디렉터리에서 `LR_DATABASE_URL`을 해당 loopback DB에 지정한다. 연결 문자열은 저장소나 로그에 적지 않는다. 다음 DDL은 **빈 DB에만** 적용한다.

```powershell
uv sync --locked --all-groups --python 3.12
$env:PYTHONPATH = "src"
uv run --locked --all-groups --python 3.12 python -m lesson_registration.app.pg_admin apply-ddl --ddl ..\..\docs\artifacts\planning\lesson-registration-20261130\R01\team-integrated-detail-design\native-schema-v03.sql
uv run --locked --all-groups --python 3.12 python -m lesson_registration.app.pg_admin migrate-h1-copies
uv run --locked --all-groups --python 3.12 python -m lesson_registration.app.pg_admin check
```

DDL 적용이 기존 테이블 때문에 거부되면 해당 데이터베이스를 초기화하거나 지우지 말고, 전용 빈 `lr_demo_*` DB를 새로 만든다. `LR_DATABASE_URL`은 `127.0.0.1`, `localhost`, `::1` 중 하나를 가리켜야 한다.

## 시연

```powershell
uv run --locked --all-groups --python 3.12 python evidence/local_demo.py
```

터미널에 출력된 전체 URL(`http://127.0.0.1:<port>/?api=http://127.0.0.1:<port>&owner=<mock-owner>`)을 그대로 연다. `api`가 실행 중인 서버 포트와 다르면 브라우저가 기본 개발 포트 `8000`에 연결해 시연이 시작되지 않는다. 화면에서 합성 예시를 채운다. 오프라인 흐름에서는 공개 범위 확인과 합성 주소를 입력한다. 승인 상세에서 주소 및 합성 이미지 참조/digest 지문을 확인하고, 화면에 출력된 일회성 합성 계정으로 Viewer에 로그인한 뒤 별도 승인을 진행한다. 승인 후 새 서버 실행 컨텍스트가 합성 사이트에 한 번 제출하고, 화면에 저장된 readback 결과를 표시한다. 테스트 종료는 터미널의 Ctrl+C다.

최신 시연 후보에서는 제출 요청을 승인한 뒤 `진행·결과` 화면에 **백엔드 자동화 브라우저 · MOCK** 패널이 나온다. 제출 작업이 진행되는 동안 실제 백엔드 Chromium의 화면 프레임을 읽기 전용으로 보여 준다. 화면을 클릭하거나 키를 보내지 않으며, 프레임은 저장하지 않는다. 작업이 끝나거나 결과 화면을 벗어나면 스트림을 닫는다. 브라우저 동작을 눈으로 확인할 수 있도록 이 로컬 시연에서만 합성 사이트 응답마다 600ms를 두고 작업자 확인 간격을 1.5초로 설정한다. 실제 플랫폼 동작에는 적용되지 않는다. 이전 서버를 계속 실행 중인 경우 코드 변경이 아직 로드되지 않았으므로, 해당 시연 서버를 재시작한 뒤 새 모의 작업으로 확인한다.

실행기는 전용 DB 이름과 loopback host, PostgreSQL 14, 기존 9개 테이블/97개 컬럼을 확인하고 데이터베이스를 재설정하지 않는다. 인증 상태·자산 디렉터리는 실행 중 임시 폴더이며, 서버 종료 때 제거된다. 실제 로그인·외부 플랫폼 실행·외부 API 요청은 수행하지 않는다.
