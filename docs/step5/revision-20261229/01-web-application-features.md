# 대화형 AI 웹 애플리케이션 기능 설명서

| 항목 | 값 |
|---|---|
| 문서 상태 | Step 5 검토용 초안 |
| 문서 버전 | revision-20261229 / 0.2 |
| 배포 URL | https://drt2b3ypckvmm.cloudfront.net/ (개발 환경) |
| AWS 리전 | ap-northeast-2 (개발 배포 workflow 설정) |
| 확인 시각 | 2026-12-29 11:59 KST 배포 smoke, 같은 날 QA 기록은 각 항목 시각 참조 |
| 소스 SHA | `acdf410cc1db2abccd405c3567b98e41eeef00bd` |
| 배포 이미지 태그 | API/Browser Worker는 ECR `api-<SHA>`, `worker-<SHA>` 태그에서 digest로 해석해 배포. 공개 증거에 실제 digest 값이 없어 미기재 |
| 시험 환경·기간 | AWS 개발 배포, 실제 UI 및 일부 읽기 전용 서버 업무 기록, 2026-12-29. 실제 사용자 QA와 격리 합성 부하를 별도 표기 |
| 전체 상태 | 읽기 전용 smoke 4/4 HTTP 200. 실제 UI QA는 사례별 PASS/FAIL/BLOCKED. 인증 흐름·외부 쓰기·무중단은 전체 검증되지 않음 |

## 1. UI/UX 명세

차자유는 레슨 초안을 보관하고 플랫폼별 준비 결과와 외부 플랫폼 작업 상태를 한 화면 흐름으로 보여준다. 실제 URL router(`frontend/src/core/routes.js`)에는 온보딩, 레슨 목록/작성/상세, 작업 목록/상세, 플랫폼 목록/상세, 설정 라우트가 있다. 아래 다섯 화면군은 사용자가 실제 업무를 수행하는 주요 화면을 묶어 설명한다. 라우트 수를 다섯 개라고 주장하지 않는다.

| 화면군 / 화면 ID | 목적·입력 | 사용자 상태 표시 | 연결 동작 |
|---|---|---|---|
| UI-01 레슨 목록·온보딩 | Google 로그인 뒤 기존 레슨 확인, 새 레슨 시작, 임시본 이어쓰기 | 레슨 개수, 작성 중 상태, 복원 선택 | 레슨 목록 조회/생성/삭제. QA-01, 02, 13, 14, 22 |
| UI-02 레슨 편집 | 제목·소개·가격·시간·키워드·장소·미디어 입력 및 저장 | 저장된 초안, 유효성 안내, 동시 수정 충돌 선택 | 레슨 조회/생성/수정 및 파일 업로드. QA-03~08에서 실제 관측. QA-06 직접 클릭 저장은 FAIL |
| UI-03 플랫폼 선택·준비 | 대상 플랫폼과 동의 범위를 고르고 변환값·차단 사유 검토 | 플랫폼별 지원 조건, 승인 가능한 대상, 준비 오류 | W01 준비 결과 및 외부 실행 전 명시적 동의. QA-09~12, 25, 29, 30 |
| UI-04 작업·원격 브라우저 | 외부 조회/로그인/등록 작업의 진행·결과 확인, 필요한 때 원격 브라우저 화면 연결 | 수락, 진행 단계, 사용자 조치 필요, 성공/실패/미확인 결과 | W02/W03 업무 제출·상태 조회 및 Browser Worker viewer. 토큰 스트림이 아님. QA-15~21, 27~31 |
| UI-05 플랫폼·설정·계정 | 플랫폼별 연결/조회 상태, 계정 설정·동의·로그아웃 | 인증 필요, 연결된 레슨, 과거 조회 상태 | OAuth 세션, 플랫폼 조회/import, 설정·동의 API. QA-15~26 및 QA-22 |

표의 `W01`, `W02`, `W03`, `W04`는 플랫폼 준비, 조회/인계, 실행, 상태 조회 계약이다. LLM 토큰 SSE/WebSocket streaming endpoint와 event stream은 배포 source에서 확인되지 않았다. 실제 사용자 흐름은 작업 요청을 접수하고 W04 GET 상태를 조회한다. 첫 W04 요청은 업무 화면 진입 시 즉시 수행한다. 이후 timer는 다음 규칙으로 잡힌다.

| W04 동작 | 구현 규칙 |
|---|---|
| 전경(visible) | 직전 조회 후 첫 간격 1.5초, 이후 350ms씩 증가, 최대 5초 (`min(5000, 1500 + (checks - 1) × 350)`) |
| 백그라운드(hidden) | 다음 자동 조회 15초 뒤 (`document.hidden`을 timer 설정 때 확인) |
| 연속 실패 | HTTP/API 비정상 응답이 연속 12회면 자동 확인 일시 중지. 이는 frontend watcher의 local `paused` 표시이며 서버 W04 업무 상태가 아니다. 화면에 “자동 확인을 멈췄습니다”와 “지금 상태 확인” 버튼 표시 |
| 수동 확인 | 버튼은 즉시 W04를 다시 요청한다. 성공하면 실패 카운터가 초기화되고 자동 확인을 재개한다. 실패하면 일시중지 상태를 유지한다 |
| terminal/missing | `ended`면 자동 확인을 끝내고 결과 보기로 이동한다. `NOT_FOUND`는 업무 없음 상태로 종료한다 |

W04는 `GET /works/{work_id}` 요청/응답 polling이다. 응답 상태는 `accepted`, `running`, `interaction_required`, terminal `ended`이며, 상황에 따라 `interaction{platform_id,url,expires_at}`, `target_progress[]` 및 종료 결과를 제공한다. first-response latency와 W04 polling latency의 실측 p95는 fixed evidence에 없어 기재하지 않는다. 원격 Browser Worker viewer의 화면/WebSocket 연결은 로그인 브라우저 화면 전송이고 W04 polling 및 LLM 토큰 스트림과 별개다. 브라우저가 다시 열리면 저장된 work ID로 W04를 재조회하지만, 서버 쪽 transient state의 재시작 복원은 [03 §2·§8·§9](03-deployment-architecture.md)와 [통합 시험 미검증 케이스](02-integration-test-result.md#4-e2e-테스트-명세-및-결과)에서 구분한다.

## 2. 스트리밍 구현 결과

| 표현 | 확인 결과 | 문서상 판정 |
|---|---|---|
| LLM 응답 토큰 streaming (SSE/streaming response) | 배포 SHA의 API/프런트 계약 및 고정 배포 증거에서 구현·검증 근거를 확인하지 못함 | 구현 완료로 주장하지 않음. 토큰 스트림 검증 없음 |
| W03 작업 진행 및 W04 상태 조회 | 작업은 수락과 실행/종료 기록으로 다루며 상태 조회는 별도 업무 계약 | 업무 상태 갱신이지 LLM 토큰 스트리밍이 아님 |
| Browser Worker 원격 viewer | 로그인·브라우저 조작을 위한 별도 원격 화면 연결 | 브라우저 화면 전송이며 AI 텍스트 스트림과 다름. 전체 연결·재연결 품질은 이번 QA에서 계측하지 않음 |

고정 evidence에서 W03 작업 실행이 HTTP 202로 접수되는 경우와 후속 작업 결과가 구분된다. 응답 접수 시점을 사용자 화면의 외부 작업 성공 시점으로 표현하지 않는다. 외부 효과가 `unknown`이면 성공/실패로 바꾸거나 다시 실행하지 않는다.

## 3. 가시화 구현 기록

화면 가시화는 레슨 편집값, 플랫폼별 준비/차단 결과, 작업의 진행·종료 상태, 연결/로그인 필요 상태를 사용자에게 구분해 보여준다. W04 상태 단계는 `accepted`/`running`/`interaction_required`/`ended`; 다중 대상 진행은 `pending`/`running`/`login_required`/`ended`로 표현하고, 외부 효과(`confirmed`/`unknown` 등)와 DB 적용 상태는 별도 필드다. QA-15~21에서 이전 조회 결과 유지, 로그인 대기/취소, 외부 접근 실패, 미확인 상태 표시가 관측되었다. QA-20에는 W03 만료를 화면이 로그인 완료로 오표시한 결함이 있고 W03 취소 범위도 미지원으로 기록돼 있다. QA-30은 외부 쓰기 응답 유실 후 `EXTERNAL_EFFECT_UNKNOWN`으로 표시하고 재실행을 막은 사례다. per-stage 도구/시간/first-response 지연에 대한 동일 work ID 측정 원본은 현재 문서 evidence에 없어 새로 만들지 않았다.

Prometheus/Grafana는 서비스 운영 가시화 구성이다. 이를 사용자 화면의 실시간 AI 스트리밍과 혼동하지 않는다. 고정 배포 smoke는 `/`, `/health`, `/ready`, `/release.json`만 확인했고 사용자 인증 화면이나 대시보드 계측을 검증하지 않았다.

## 4. 배포 · 무중단 · 확장

실제 개발 배포는 AWS 개발 단일 셀(`dev-cell01`)에 배포되었고 CloudFront URL에서 read-only smoke를 통과했다. API와 Browser Worker 이미지는 SHA 태그에서 digest를 해석해 EC2 런타임으로 가져오며, frontend는 해당 release ID를 포함한 버전 assets로 게시된다. 해당 배포 증거는 [CI 배포 검증](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ci/DEPLOYMENT-VERIFIED-20261229.md)이다.

CloudFormation/CDK 및 배포 구성은 cell 확장을 염두에 둔 구조를 포함하지만, 고정 근거는 단일 셀 개발 배포의 성공만 입증한다. 자동 확장, 다중 셀 배포, 트래픽 전환, 무중단 배포, 롤백은 실제 검증 결과가 없어 미검증 설계로 남긴다. 배포·구성 세부사항은 [배포 아키텍처 및 운영 설계서](03-deployment-architecture.md)를 참조한다.

## 5. 배포 · 성능 결과

수치는 시험 종류와 소스가 다르므로 같은 실서비스 성능 결과로 합산하지 않는다.

| 시험 | 환경 / 버전 | 결과 | 한계 |
|---|---|---|---|
| 개발 배포 smoke | AWS dev, `acdf410...`, 2026-12-29 | `/`, `/health`, `/ready`, `/release.json` 각 HTTP 200 (4/4) | 인증 UI·전 기능·성능은 시험하지 않음 |
| public HTTP GET A | 개발 URL, `5bb1dd1` 시점 | 120/120 성공, 0 오류, p50 579ms, p95 860ms, p99 938ms | acdf 배포에서 수행한 부하가 아님. HTTP GET 수준 |
| 격리 ASGI/DB fixture C/D | 실제 PostgreSQL 17.12 + 격리 ASGI, fixture, 외부 AI·Google·S3·브라우저 자격증명 없음 | D20 3분: 요청/업무 기대 응답 60/60, 480/480; D20_LONG 10분: 200/200, 1600/1600, 중복 0 | 20 VU는 20개 실제 브라우저가 아님. 공개 인터넷 사용자/실플랫폼 시험 아님 |
| W03 실제 모델 evidence (별도 격리 시험) | API/test baseline `ddffd7f0be379a2f7935f0e2a38746e406645160`, Responses API / `gpt-6-luna`; Step 5 배포 `acdf410...`와 다른 버전 | 실제 생성 31회, 입력 33,168 / 출력 3,062 tokens; 보수적 토큰 단가 추정 `$0.018115` | billing 청구값이 아님. 이 시험에서 실제 외부 플랫폼 write 0건. 현재 dev release의 사용자 성능·복구 결과로 귀속하지 않음 |
| D20_LONG 지연 | 위 격리 fixture | ASGI p95 2,202.069ms로 2초 기준 초과; workflow p95 5,350ms | 성능 목표 불충족. 수치를 성공으로 포장하지 않음 |

세부 원자료는 [고정 증거 트리의 load 보고서](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/load/README.md)와 [AI W03 보고서](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ai/README.md)에 있다. AI 31회는 별도 `ddffd7...` 격리 evidence이며 `acdf410...` 배포 사용량이나 실플랫폼 등록 성공으로 표현하지 않는다. 시험 환경·release SHA 차이를 [추적표](05-implementation-test-trace.md)에 기록한다.

AI cost estimate의 보수적 산식은 `(33,168 generation input + 33,168 preflight token-count input) × $0.00000025 + 3,062 output × $0.0000005 = $0.018115`다. preflight counter는 실제 생성 input과 별도로 한 번 더 포함한 추정이고 provider invoice로 검증한 결제액이 아니다. provider first-token p95 및 AWS `acdf410...`에서의 per-user cost는 측정되지 않았다.

## 6. 사용자 화면 명세

| 화면 ID | 주요 구성·상태 | API/계약 관계 | QA 확인 및 결과 |
|---|---|---|---|
| UI-01 | 레슨 목록, 새 레슨, 임시본 이어쓰기, 삭제 확인 | lesson list/create/detail/delete | QA-01~02, 13~14 PASS |
| UI-02 | 편집 폼, 업로드/미리보기, 저장, 충돌 모달 | lesson read/write, materials upload | QA-03~08. QA-06 직접 저장 click FAIL; QA-08은 입력 blur 후 충돌 확인 |
| UI-03 | 플랫폼 선택, 조건·변환 미리보기, 동의와 승인 대기 | W01 preparation, write consent/target scope | QA-09~12. 승인 전 UI만 확인했고 복수 실제 쓰기는 미검증 |
| UI-04 | 작업 상세, 단계/결과, 로그인 필요/실패/unknown, viewer | W02 read, W03 accept/execute, W04 status, viewer connection | QA-15~21, 27~31. W03 완료 오표시, 429/unknown 사례 보존 |
| UI-05 | 플랫폼 연결/조회/import, 계정·동의·로그아웃 | platform read/import, session/account/policy | QA-15~26, QA-22. 다른 계정 격리 및 일부 필드 동치는 미검증 |

화면별 실제 시험 ID와 근거 SHA는 [구현·시험 추적표](05-implementation-test-trace.md)에 연결했다. 이 문서 버전에서 실제 화면 캡처 이미지가 제공되지 않아 캡처를 삽입하지 않았다.

## 7. 시연 시나리오

### 정상 시연 (실제 관측 근거가 있는 내부 흐름)

1. AWS 개발 URL에서 Google 로그인 후 UI-01에서 레슨 목록을 확인한다. 공개 문서/녹화에 계정 정보는 노출하지 않는다.
2. UI-02에서 내부 시험 레슨의 제목·설명·가격·시간 및 샘플 미디어를 저장하고 새로고침 후 복원한다. QA-01~04의 PASS 범위만 시연한다.
3. UI-03에서 대상 플랫폼별 W01 준비 결과를 비교한다. 50분 값에서 크몽 차단 사유와 수정 후 60분 조건 변화, 프람피/힙합플레이야 승인 가능 상태를 설명한다(QA-05,09~11).
4. 동의 전에는 실행하지 않고 UI-04에서 실제 확인된 조회 결과 또는 보류/로그인 필요 상태를 보여준다. QA-15/16의 기존 조회/내부 import 범위까지만 설명한다.
5. UI-01에서 내부 시험본을 삭제해 내부 데이터가 정리되는 것을 확인한다(QA-13~14). 외부 플랫폼 쓰기는 시연하지 않는다.

### 실패 및 안전 대응 시나리오

1. 입력 필드에 값을 바꾸고 blur 없이 저장을 직접 클릭한다. QA-06에서 PUT 누락과 재조회 시 이전 값이 관측되었으므로 결함 재현은 가능하나, 현재 완료 기능으로 시연하지 않는다.
2. 로그인 대기 또는 외부 접근 실패를 보여준다. QA-18/19/20/21의 BLOCKED 및 만료 오표시를 결과와 함께 공개한다. 429 이후 재시도하지 않는다.
3. 승인된 외부 작업 응답 유실 상태를 QA-30 증거로 설명한다. 외부 값은 미확인(`unknown`)이며 시스템이 자동 재실행하지 않았음을 보여준다. 실제 외부 상태 확인/정리 없이 성공이라고 말하지 않는다.

시나리오에는 실제 외부 CREATE/UPDATE/DELETE 동작을 포함하지 않는다. 재현 시 추가 외부 쓰기나 AI 호출을 수행하지 않고 이미 고정된 근거만 사용한다.

## 8. 화면 캡처

검토용 초안에 포함된 캡처 근거가 없다. 최종 배포 후 승인된 사용자 QA에서 다음 화면을 새로 캡처하고, 이미지마다 화면 ID·시험 ID·배포 SHA·시각·실/합성 환경을 붙인다. 계정명, 플랫폼 프로필, 식별자, 토큰, 쿠키 및 개인정보는 가린다.

| 예정 ID | 화면/상태 | 근거 또는 촬영 조건 | 현재 상태 |
|---|---|---|---|
| CAP-UI-01 | 로그인 후 레슨 목록 및 이어쓰기 안내 | QA-01/02, 최종 배포 SHA 필요 | 미촬영 |
| CAP-UI-02 | 레슨 편집, 미디어 미리보기, 저장·충돌 상태 | QA-03/04/08; QA-06 결함 재검증 후 정상 저장 캡처 추가 | 미촬영 |
| CAP-UI-03 | 플랫폼별 W01 준비 사유와 동의 전 상태 | QA-09~12 | 미촬영 |
| CAP-UI-04 | 작업 진행/종료 및 unknown 안전 표시 | QA-27/30; W03 오표시 결함 수정·재시험 후 정상 캡처. E2E-08/09는 별도 restart 시나리오 capture | 미촬영 |
| CAP-UI-05 | 플랫폼 조회/import와 계정 설정/로그아웃 | QA-16/22 및 개인정보 마스킹 | 미촬영 |
| CAP-DEPLOY | release SHA 표시 및 health/readiness | `ci/DEPLOYMENT-VERIFIED-20261229.md`, 개발 환경 | 미촬영 |
