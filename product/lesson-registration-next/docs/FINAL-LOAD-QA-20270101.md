# 올리오 최종 부하·안전 QA 계획

작성일: 2027-01-01. 시험 대상은 최종 배포 후보의 정확한 커밋과 배포 이미지 digest를 고정한다.
이 문서는 실행 계획이며 결과서가 아니다. 실제 사용자, 운영 DB, 외부 플랫폼, 운영 AI에 부하를 보내지 않는다.

## 1. 이전 결과와 다음 판단

| 범위 | 이전 근거 | 판정 |
|---|---|---|
| 공개 AWS GET | 1 VU, 1 req/s 상한, 120/120 응답·release 확인, p95 860 ms | 공개 경로 smoke만 통과 |
| PostgreSQL + ASGI fixture 20 VU/3분 | 기능 60/60, HTTP 기대응답 480/480, p95 1,904.509 ms | 기존 aggregate gate 통과 |
| 동일 20 VU/10분 | 기능 200/200, 기대응답 1,600/1,600, 중복 0, p95 2,202.069 ms | 지연 기준 2,000 ms 초과로 실패 |
| 실제 AWS 다중 인증 및 원격 브라우저 동시 부하 | 실행하지 않음 | 미검증 |

이전 ASGI TestClient의 W03 p95 2,589.957 ms에는 BackgroundTasks 실행이 포함된다. 실제 HTTP 접수 지연과 W04 업무 종료 지연을 따로 측정해야 한다. 이전 구현·버전의 합성 결과를 새 배포나 실제 외부 CRUD 부하의 근거로 쓰지 않는다.

## 2. 사용자·업무 모델

평균 활성 세션 T=4분이라는 검증 전 가정을 두고, open arrival에서 목표 동시 활성 사용자 N에 필요한 방문률을 N/T로 산정한다. 70% 조회, 20% 내부 레슨 편집, 10% 외부 대행이며 대행 세션 평균 3개 타깃, 타깃 평균 2분으로 가정한다. 이 값은 실제 DAU나 서비스 용량 측정값이 아니다.

| 목표 활성 세션 | 세션 도착률/분 | 10분 신규 세션 | 대행 타깃/분 | 평균 필요 브라우저 수 |
|---:|---:|---:|---:|---:|
| 20 | 5 | 50 | 1.5 | 3 |
| 100 | 25 | 250 | 7.5 | 15 |
| 300 | 75 | 750 | 22.5 | 45 |
| 1,000 | 250 | 2,500 | 75 | 150 |

동시 활성 세션과 동시 HTTP 요청 및 동시 브라우저 수는 별도 계측한다. 20개 브라우저 성공만으로 사용자 1,000명 수용을 주장하지 않는다. 부하 발생기 자체 지연, 미수용 도착/드롭, 대기열 증가를 함께 계측한다. 실제 활성 세션 N이 목표 ±10% 범위를 벗어나면 용량 수치로 판정하지 않는다. 합성 계정은 최소 N개 이상, 필요하면 1.5N개 이상 생성하고 동일 계정이 동시에 두 세션을 사용하지 않도록 풀에서 점유한다.

- 조회 70%: A02, L02/L03, P01, W02→W04 외부 등록물 조회(귀속 및 의미 확인), think time, 결과 재확인.
- 내부 편집 20%: L01, 이미지 F01/자료 fixture, L05 저장 또는 수정, L03 읽기/정합성 검사. 필요 시 L06은 시험 레슨에 한정한다.
- 대행 10%: 최소 검증된 CREATE, UPDATE, DELETE를 40/40/20으로 분배. W01 준비 승인 가능, W03 접수 HTTP202와 Location 검증, W04 종료 및 독립 W02 재확인. 실제 지원되는 4개 플랫폼 타깃 종류를 fixtures로만 재현한다. 불러오기는 지원 대상에만 포함한다.
- 정상과 오류 시나리오를 분리한다. 실제 로그인·Google SSO 요청 없이 전용 발급기로 계정별 독립 session/CSRF를 만든다. 대규모 AI는 stub; 실제 AI는 소수 별도 평가이다. 테스트 유저·레슨은 프로덕션과 연결하지 않는다.

## 3. 안전 격리와 자원

1. 최종 SHA에서 별도 worktree/CI 실행으로 테스트 harness만 사용한다. 실행 전 소스 digest, DB schema/reference generation 및 fixture seed를 고정한다.
2. 별도 PostgreSQL 17.12 시험 컨테이너와 전용 시험 DB를 사용하며 운영과 기존 로컬 QA DB 사용을 금지한다. fixture runner는 실제 provider 자격값, 보존 프로필, 운영 볼륨을 받지 않는다.
3. 우선 wire baseline은 독립 Uvicorn 프로세스와 별도 비동기 HTTP 부하 발생기를 loopback HTTPS(임시 시험 CA를 명시적으로 신뢰)로 연결한다. 외부 브라우저·스토리지·AI 대신 주입 fixture ports를 쓴다. Docker network-none/전용 socket 등 외부 네트워크가 불가능한 환경에서 실행한다. 실제 API의 인증, CSRF, W01/W03 승인, W04, 실제 PostgreSQL 트랜잭션을 통과한다. 이는 전체 AWS 배포 실부하 시험이 아니다.
4. 브라우저 자원 시험은 별도 내부 전용 origin fixture와 실제 Playwright/Chromium Worker를 사용하며 외부 egress가 없음을 확인한다. 기존 local QA의 외부 로그인 세션은 사용하지 않는다.
5. 후보 개발 배포 선언 자원은 API 1.5 CPU/1 GiB/256 PIDs, Worker 2 CPU/2 GiB/512 PIDs, Proxy 0.5 CPU/256 MiB/64 PIDs, EC2 t3.medium, RDS db.t4g.micro이다. 실제 배포와 fixture 환경을 따로 기록한다. 컨테이너 resource limit와 부하 발생기 용량을 고정하고, DB는 max_connections 및 실제 연결 수를 관측한다. 별도 비용이 필요한 상위 자원 증설은 별도 결정 사항이다.

## 4. 단계 및 승인 기준

| 단계 | 절차 | 다음 단계 조건 |
|---|---|---|
| 0 | 1 세션 smoke, 안전 probe, fixture 실측, 20 VU 기존 ASGI 재현 | 지표 수집 정상·외부 유출 0 |
| 1 | 20 활성 세션 wire baseline | route p95, p99, 업무·큐·자원 기준 통과 |
| 2 | 100 활성 세션 | 기본 목표, 모든 gate 충족 |
| 3 | 300 활성 세션 | 100 통과 및 여유 확인 |
| 4 | 1,000 활성 세션 | 300 통과 및 여유 확인 |
| W | 독립 실제 fixture-browser 1→5→10→20 contexts, 이후 필요시 50 | 각 선행 gate 통과 |
| E | 100 활성 세션 60분 및 조건 충족 시 20 fixture browser 30분 | 누수 없음, 큐/자원 회복 |
| F | 별도 오류 주입/인증 만료/권한/작업자 종료 | 중복 및 비인가 영향 0, 상태 정합 |

20/100/300/1,000 각 단계는 2분 ramp + 4분 안정화 + 10분 고정 관측 + 최대 6분 drain(필요 시 안전 종료를 별도 기록)으로 실행한다. 모든 단계에 동일한 가정과 gate를 유지한다. 이전 D20_LONG p95 실패를 재현하고 원인을 해소하기 전에는 100 이상을 실행하지 않는다.

| 지표 | 합격 / 중단 |
|---|---|
| API 응답 | 주요 정상 라우트 각각 p95 ≤ 2초, p99 ≤ 5초; 의미까지 확인한 기대 응답 ≥ 99%. W03 접수 latency/TTFB와 업무 종료를 분리 |
| 대행 업무 | 정상 fixture 종료율 ≥99%, 승인→종료 p95 ≤5분(타깃 2분 가정시), 큐 대기 p95 ≤30초 및 최장 60초 이하, 큐 지속 증가 없음 |
| 정합·보안 | 외부 효과 중복, UNKNOWN 재시도, 승인 없는 효과, 타계정 접근/교차 프로필, 잘못된 연결, 실제 외부 호출, 실제 AI 호출 각 0 |
| 자원 | 단계 통과: CPU 평균 <80%, 가용 메모리/디스크 ≥20%, DB 연결 <70% max, 예상치 못한 DB deadlock 0. 부하 생성기의 병목도 확인 |
| 즉시 중단 | 안전·격리 위반, 예상 외 외부/AI 호출, 관측 누락, 실제 비용 발생, 세션/DB 침범 |
| 자원 중단 | 10초 샘플 2회 연속 CPU>90%, 가용 RAM<10%, DB 연결>90%, 디스크 여유<15%, 큐 최장>60초 또는 계속 증가; 오류율>2%가 2분 지속. 새 도착 차단 후 이미 접수된 fixture 작업 안전 종료 및 실패 증빙 |

실패 단계는 실패로 남긴다. 기대 UNKNOWN 등 오류 주입 결과는 정상 성공률에서 분리한다. 같은 계정과 준비 요청의 반복 W03는 기존 작업 ID 및 외부 시도 1회, 동일 작업 UNKNOWN은 재시도 0을 독립 DB 기록으로 검증한다.

## 5. 실행 명령과 준비 상태

이전 별도 fixture CI 브랜치의 실행 가능 입력은 SMOKE, C1, C2, D1, D2, D5, D10, D20, D20_LONG이다. 과거 코드 재현 명령이며 최신 후보 결과로 사용할 수 없다.

```sh
gh workflow run dev-fixture-load.yml --repo ik-e/chaja-you --ref codex/r01-fixture-load-20261229 -f stage=D20_LONG
```

신규 후보에서는 정확한 SHA의 별도 worktree에 이전 ASGI harness를 복사/호환 점검하고 새로운 일회용 PostgreSQL 환경에서만 실행한다. 일반 local DB·AWS URL·운영 자격값을 받는 실행은 금지한다.

```sh
git worktree add --detach ../allio-load-qa <FINAL_SHA>
cd ../allio-load-qa
mkdir -p product/lesson-registration-next/backend/devtools
git show origin/codex/r01-fixture-load-20261229:product/lesson-registration-next/backend/devtools/fixture_load_pg.py > product/lesson-registration-next/backend/devtools/fixture_load_pg.py
cd product/lesson-registration-next/backend
# 아래 DSN은 이전 ASGI harness 전용, 오직 신규 disposable fixture PG에서만 설정
export CHAJA_DB_TEST_DSN='<DISPOSABLE_FIXTURE_PG_DSN>'
export CHAJA_DB_REQUIRED=1 CHAJA_FIXTURE_LOAD=1 CHAJA_FIXTURE_STAGE=D20_LONG
export CHAJA_FIXTURE_ARTIFACT='<QA_ARTIFACT_PATH>'
uv run --locked python -m pytest -p no:cacheprovider devtools/fixture_load_pg.py -v
```

최신 wire harness는 QA 전용으로 분리해 다음 명령 인터페이스를 구현·검증한 다음 실행한다. 이 인터페이스를 현 후보에서 바로 실행 가능하다고 보장하지 않는다. 대규모 실행은 먼저 smoke, stage 20 및 리소스 검증을 통과해야 한다.

```sh
python -m devtools.fixture_load_wire --stage 20 --seed 20270101 \
  --ramp-sec 120 --warm-up-sec 240 --measure-sec 600 --drain-sec 360 \
  --artifact-dir <QA_ARTIFACT_PATH>
# 20 통과 후 100, 100 통과 후 300, 300 통과 후에만 1000
```

## 6. 안전·보안 최종 항목과 증거

- 서로 다른 시험 계정이 타 계정 레슨 L03, 업무 W04, 불러오기 I01에 접근하지 못함(정확한 API 계약에 따른 오류).
- 세션 만료, CSRF 미일치, 잘못된 승인/선택 타깃, 만료·오래된 준비, 동시에 같은 레슨 수정 요청 및 계정별 브라우저 연결이 비인가 효과 없이 처리됨.
- 외부에서 변경/삭제된 연결 등록물 추적은 정확한 별도 fixture 조회 증거에 기반하고, 목록 누락·403·429·로그인 실패만으로 삭제 처리하지 않음.
- AI 오류 대응은 정상경로 0호출, 구조 오류 복구·오판 교정·안전 종료·UNKNOWN 미재시도 및 비용·호출 한도를 별도 시험.
- 단계별 원본 요청 CSV(요청 ID, route, 기대/실제 상태와 지연, 자격값/개인정보 없음), 업무별 최종 결과(합성 타깃 ID), 자원 샘플, p50/p95/p99, 실제 도착량 및 동시량, backlog·드롭, DB 연결·lock·query, worker resource를 보존한다.
- fixture API latency 및 browser isolation 시험은 결과에 명시한다. 실제 AWS는 소수 인가된 시험 계정의 UI/CRUD, 공개 GET 소량 smoke와 관측 지표로만 별도 검증한다. 대규모 실제 AWS 부하는 현재 실행 범위가 아니다.
- 모든 데이터/프로필/네트워크/컨테이너 정리 및 운영 release/DB/외부 플랫폼 무변경을 확인한 뒤 최종 판정한다.
