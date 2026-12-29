# TASK-075 배포 설계 독립 검증 (R03, 2026-12-23)

R01 요청에 따라 배포 설계 V07과 인프라 구성 파일을 서비스 요구사항·API 계약·현재 구현 기준으로 정적 검증했다. 설계·코드는 수정하지 않았고 AWS 리소스는 만들지 않았다.

## 1. 검증 기준

| 항목 | 값 |
|---|---|
| 검증 대상 커밋 | `r01/implementation-20261221` **`c3d9c4a7ba643651a83c163ce0b2c919459c65ff`** (2026-12-23 11:37 KST) |
| 비교 기준 | `main` `8c665b83` (PR #157·#158 포함). 대상 브랜치는 main보다 5커밋 뒤(PR #157·#158 미포함) |
| 프론트 비교 | R04 PR #156 (TASK-077 화면 구현, 열림) |
| 읽은 파일 | `infra/DEPLOYMENT-BASELINE-V07.md`, `CADDY-PREFLIGHT-RESULTS.md`, `DEPLOYMENT-BASELINE-V07-LOCAL-RESULTS.md`, `app.py`, `cell_data.py`, `cell_ingress.py`, `cell_runtime.py`, `release_identity.py`, `runtime/Caddyfile`, `runtime/chaja-caddy.service`, `runtime/chaja-origin-secret.service`, `runtime/Dockerfile.caddy`, `runtime/load_origin_secret.py`, backend `main.py`·`api/identity.py`·`adapters/browser/*`·OpenAPI v17.5 |
| 방법 | 정적 대조(코드·설정 읽기, OpenAPI 경로와 CloudFront 경로 패턴 기계 대조). 실행 시험은 하지 않음 |
| 외부 근거 | AWS CloudFront 가격 등급, SSM Agent 메시지 API, Let's Encrypt 속도 제한 문서 (§7) |

**판정 용어**: `OK` 설계·구현이 요구사항과 맞음 / `ISSUE` 이대로 배포하면 동작 안 함 또는 보안 경계 위반 / `GAP` 아직 구현되지 않은 단계(설계 순서상 예정) / `VERIFY` 정적으로 판단 불가, 실제 확인 필요.

## 2. 요약

설계(V07)의 방향은 서비스 계약과 대체로 맞는다. API 20개의 경로가 모두 동적 경로에 연결되고, 쿠키·Origin 전달, 출처 비밀 헤더, 비공개 RDS·S3, IMDSv2, 암호화 디스크, OIDC 범위 제한이 계약과 일치한다.

다만 **현재 인프라 코드 그대로 배포하면 서비스가 동작하지 않는 문제 5건**을 찾았다.
1. API 호스트가 DB에 접속할 수 없다.
2. 원본 호스트 이름이 EIP와 어긋날 수 있다.
3. Caddy가 443·80 포트를 열지 못할 가능성이 높다.
4. 로그인 오류 페이지(`/login`)가 정적 저장소에서 열리지 않는다.
5. 백엔드에 `/ready`가 없다.

여기에 외부 실행을 켜기 전 반드시 막아야 할 **보안 경계 문제 1건**(브라우저가 API 프로세스 안에서 실행됨)이 있다.

## 3. 영역별 결과

| 영역 | 판정 | 요약 |
|---|---|---|
| AWS 아키텍처·리소스 | OK / ISSUE | 구성 방향 OK. DB 보안 그룹 연결(P0-1), EIP 이름(P0-2) |
| 네트워크·통신 경로 | OK / ISSUE | 20개 API 경로 매핑 OK, WSS 경로 OK. 정적 경로 `/login`(P0-4), 가격 등급(P1-2) |
| 인증·보안·사용자 격리 | OK / ISSUE | 쿠키·CSRF·Origin 전달 OK, 출처 비밀 헤더 OK. 브라우저 격리(P0-6), 보안 헤더(P1-4) |
| 배포 절차·CI/CD | GAP | 앱·정적 파일·스키마 배포 경로와 SSM 문서 미구현(P1-1) |
| 장애 대응·복구 | OK / GAP / ISSUE | RDS 백업·보호 OK. `/ready` 부재(P0-5), 독립 HTTPS 감시 미구현 |
| 운영·비용 | OK / VERIFY | $59.86 소계 OK. S3 이전 버전 비용(P2-2), 가격 등급 비용 변화 |
| 계약·구현 정합성 | ISSUE / GAP | `/ready`, 최신 main 설정값(P1-6), DB TLS(P1-5) |

## 4. 발견된 문제와 개선 사항 (우선순위순)

### P0 — 이대로 배포하면 동작하지 않음 / 보안 경계 위반

**P0-1. API 호스트가 RDS에 접속할 수 없음** — `ISSUE`
- 근거: RDS 보안 그룹 수신 규칙은 Data 스택의 `ApiSecurityGroup`만 허용한다(`cell_data.py:62`). 런타임 EC2는 Runtime 스택이 따로 만든 `RuntimeSecurityGroup`만 단다(`cell_runtime.py:181`). Runtime 스택은 DB 쪽으로 나가는 규칙만 추가하고, DB 보안 그룹에 런타임 그룹을 허용하는 수신 규칙은 추가하지 않는다. `ApiSecurityGroup`을 다는 인스턴스는 없다.
- 영향: 모든 API(로그인 포함)가 DB 연결 시간 초과로 503.
- 개선: Runtime 스택에서 DB 보안 그룹에 `RuntimeSecurityGroup` 출처 5432 수신 규칙을 추가하거나, 인스턴스에 Data 스택의 `ApiSecurityGroup`을 함께 단다. 수신·송신 짝을 검사하는 시험을 추가한다.

**P0-2. 원본 호스트 이름이 EIP가 아닌 임시 공인 IP로 정해질 수 있음** — `ISSUE` (`VERIFY` 권장)
- 근거: 사용자 데이터가 첫 부팅 때 IMDS `public-ipv4`로 `ORIGIN_HOST=<IP>.sslip.io`를 만든다(`cell_runtime.py:169-170`). EIP는 인스턴스가 만들어진 뒤 `CfnEIP(instance_id=...)`로 연결된다(`:220`). CDK 공개 서브넷은 기본적으로 공인 IP를 자동 할당하므로, 사용자 데이터 실행 시점에는 EIP가 아닌 자동 IP가 읽힐 수 있다. PoC는 EIP를 미리 연결한 상태에서 수동으로 진행했다.
- 영향: Caddy가 틀린 이름으로 인증서를 받고, CloudFront 원본(EIP 기반 이름)과 SNI·인증서가 맞지 않아 전체 동적 경로 502. 값이 `/etc/chaja-you/caddy-site.env`에 남아 재부팅해도 고쳐지지 않는다.
- 개선: EIP를 먼저 할당하고 그 주소를 `Fn.sub`로 사용자 데이터에 넣은 뒤 `CfnEIPAssociation`으로 연결한다. 또는 EIP가 붙은 네트워크 인터페이스로 시작하거나, 부팅 시 `public-ipv4`가 기대 EIP와 같아질 때까지 기다린다(실패 시 중단).

**P0-3. Caddy 컨테이너가 443·80 포트를 열지 못할 가능성이 높음** — `ISSUE` / `VERIFY`
- 근거: 운영 실행은 `--user 10001:10001 --cap-drop ALL --cap-add NET_BIND_SERVICE --security-opt no-new-privileges`이다(`chaja-caddy.service:17`). 그런데 이미지는 "8080만 쓰므로" 바이너리의 파일 권한(`setcap`)을 제거해 만든다(`Dockerfile.caddy:4,7`). 운영 Caddyfile은 사이트 주소 `{$ORIGIN_HOST}`로 443(HTTPS)과 80(ACME·리다이렉트)을 연다. 비루트 사용자는 `--cap-add`만으로 1024 미만 포트를 열지 못한다는 보고가 여럿 있다(§7). PoC는 루트 systemd 바이너리로 실행했고(`CADDY-PREFLIGHT-RESULTS.md:33`), CI 검사는 8080 로컬 이미지만 확인했다.
- 영향: Caddy 시작 실패 → 원본 전체 불가, systemd 재시작 3회 뒤 중지.
- 개선: 운영용 이미지는 파일 권한을 유지(또는 별도 운영 이미지)하거나, 호스트 `net.ipv4.ip_unprivileged_port_start`를 조정하거나, 높은 포트로 열고 호스트에서 전달한다. 어느 쪽이든 운영 구성 그대로 443 바인딩과 ACME 발급을 시험한다.

**P0-4. 로그인 화면 `/login`이 정적 저장소(S3)에서 열리지 않음** — `ISSUE`
- 근거: A01은 실패 시 `303 /login?error=<코드>`, 성공 시 `303 /`로 보낸다(`identity.py:81,126`, OpenAPI v17.5 고정). R04 화면(#156)은 `login/index.html`에 두고 nginx의 디렉터리 이동(`/login` → `/login/`)에 기대고 있다(`frontend/nginx.conf`). 배포 설계의 정적 경로는 CloudFront 기본 동작 → 비공개 S3(OAC)이고, `default_root_object`는 루트(`/`)에만 적용된다(`cell_ingress.py:86`). S3 키 `login`이 없으므로 403이 난다. 배포 설계도 "배포 전체 오류 재작성 금지"라서 대신할 장치가 없다.
- 영향: 로그인 실패 안내 화면이 열리지 않는다. 화면을 `/login/` 같은 하위 경로로 추가할 때마다 같은 문제가 생긴다.
- 개선: 기본 동작에 CloudFront Function(viewer request)을 달아 확장자 없는 경로를 `/<경로>/index.html`로 바꾼다. 동적 경로에는 달지 않는다. R04 화면 경로 목록과 함께 시험한다. A01 리다이렉트 주소 변경은 계약 변경이라 권장하지 않는다.

**P0-5. 백엔드에 `/ready`가 없음 (R03 담당)** — `ISSUE`
- 근거: 설계는 `/ready`를 CloudFront 동적 경로·준비 확인·배포 smoke·독립 감시에 쓴다(V07 F01, 감시 표 "HTTPS readiness"). 백엔드에는 `/health`만 있다(`main.py:52`). 인프라 README도 "백엔드 담당이 구현할 때까지 사용할 수 없음"이라고 적었다.
- 영향: 배포 준비 확인과 감시가 항상 실패하고, 배포 상태 기계(release_control)가 진행하지 못한다.
- 개선(R03): `/ready`를 구현한다. 내용은 DB 연결, 필수 설정, 스케줄러 소유권 등 "안전한 상태만" 노출한다. 응답 형식·검사 항목은 R01과 맞춘 뒤 정한다.

**P0-6. 플랫폼 브라우저가 API 프로세스 안에서 실행됨 (외부 실행 활성화 전 필수)** — `ISSUE`
- 근거: 설계 F02/F03은 "브라우저는 별도 네임스페이스, 자격 증명·DB·IMDS 접근 없음, 통제된 프록시만"이다. 현재 R05 어댑터는 API 프로세스가 직접 Playwright로 Chromium을 띄운다(`adapters/browser/session.py` `browser_context`). 따라서 브라우저는 API 컨테이너의 환경 변수(`SESSION_SECRET`, `DB_DSN`, 향후 AWS 자격 증명), 파일 시스템, 네트워크를 공유한다. R05의 PAC 프록시 잠금(`network_lock_args`)은 브라우저의 요청 대상만 제한한다.
- 영향: 외부 플랫폼 페이지가 브라우저를 탈취하면 서비스 비밀값과 DB에 닿을 수 있다(사용자 간 격리 붕괴).
- 개선: 브라우저 실행을 별도 사용자·컨테이너(비밀값 없음, 네트워크는 통제 프록시만)로 분리하고 API와는 범위가 정해진 IPC로만 통신한다. 그전까지 `EXTERNAL_EXECUTION_ENABLED`는 운영에서 켜지 않는다. 담당: R01(런타임)·R05(어댑터)·R03(구성).

### P1 — 배포 전 해결 필요 (기능·운영)

**P1-1. 서비스 본체 배포 경로 없음** — `GAP`
- 런타임 사용자 데이터는 Caddy만 설치·실행한다. API·브라우저·Prometheus/Grafana 컨테이너, 정적 파일 S3 업로드와 CloudFront 무효화, DB 스키마(`001-baseline.sql`) 적용과 앱 전용 DB 역할 생성, 앱 비밀값(DB·`SESSION_SECRET`·Google) 전달, API 자격 증명 중개(broker)가 없다.
- 배포 역할이 호출하는 SSM 문서 `ChajaYou-Cell01-Deploy`는 이름만 참조되고 정의가 없다. 배포 워크플로(GitHub Actions)도 없다.
- 런타임 역할에는 S3 자료 버킷·앱 비밀값 권한이 없다(설계상 broker 경유 예정).
- 설계의 구현 순서 2~3단계에 해당하는 예정 작업이므로 문제라기보다 **배포 불가 상태의 명시**로 기록한다.

**P1-2. CloudFront `PriceClass_100`에 한국 엣지가 없음** — `ISSUE`
- `cell_ingress.py:87`. PriceClass_100은 미국·캐나다·유럽·이스라엘만 포함하고, 한국은 PriceClass_200에 있다(§7).
- 영향: 국내 사용자가 먼 엣지로 연결돼 API 지연이 늘고, 특히 원격 로그인 화면(WSS 화면 전송·입력)의 체감 지연이 커진다.
- 개선: `PriceClass_200`으로 바꾸고 비용표에 반영한다.

**P1-3. 정적 HTML 캐시** — `ISSUE`
- 기본 동작이 `CachingOptimized`(`cell_ingress.py:120`)라 `index.html`·`login/index.html`이 엣지에 오래 남는다. 배포 뒤 무효화 절차가 없다.
- 개선: HTML은 짧은 TTL이나 캐시 안 함으로 두고, 해시가 붙은 정적 자산만 길게 캐시한다. 또는 배포 단계에 무효화를 넣는다.

**P1-4. 보안 응답 헤더 없음** — `ISSUE`
- CloudFront 응답 헤더 정책과 Caddy 헤더가 없다(HSTS, CSP, `X-Frame-Options`/`frame-ancestors`, `Referrer-Policy`, `X-Content-Type-Options`).
- 원격 로그인 화면과 로그인 페이지는 클릭재킹·리퍼러 유출 방지가 필요하다.
- 개선: 응답 헤더 정책을 추가한다. CSP는 Google GIS 도메인을 허용하고, `connect-src`에 S3 자료 업로드 주소를 허용해야 하므로 R04와 맞춘다.

**P1-5. DB TLS `verify-full` 준비 없음** — `GAP`
- 설계는 RDS 5432 `verify-full`이다. RDS `rds.force_ssl=1`은 있으나(`cell_data.py`), API 이미지의 RDS CA 번들과 DSN `sslmode=verify-full sslrootcert=` 설정이 없다.
- 개선: CA 번들을 이미지에 넣고 DSN 형식을 배포 설정에 고정한다.

**P1-6. 최신 main 설정값 반영 필요** — `ISSUE` (정합성)
- 대상 브랜치에 PR #157·#158이 없다. 배포 설정에 다음이 필요하다.
  - `EXTERNAL_EXECUTION_ENABLED=true`면 `BROWSER_PROFILE_ROOT`가 필수다(#157, 없으면 시작 오류).
  - `TRUSTED_ORIGINS`·Google 승인 출처·S3 CORS·원격 화면 `base_url`·`MATERIALS_BASE_URL`은 모두 같은 CloudFront 주소로 맞춘다.
- 원격 화면 동시 세션 기본값은 4다(`viewer.py:79`). 설계는 "측정 전 동시 1"이므로 배포 설정에서 1로 고정해야 한다.

**P1-7. SSM 권한이 설계 표와 다름** — `VERIFY`
- 런타임 역할은 `ssmmessages:CreateControlChannel/OpenControlChannel`만 있고 DataChannel이 없다(`cell_runtime.py:117`). 설계 표는 Runtime에 Create/Open DataChannel을 포함하고, 운영자 Session Manager 접근을 둔다.
- SSM Agent 3.3.40 이상은 `ssmmessages`로 Run Command를 받는다(§7). AMI의 Agent 버전 고정이 필요하다.
- 개선: Session Manager를 쓸지 결정하고 DataChannel 권한을 맞춘다. Agent 버전을 확인한다.

### P2 — 개선 권장

**P2-1. CloudFront 원본 접두사 목록의 보안 그룹 규칙 소모**
- 관리형 접두사 목록은 최대 항목 수만큼 보안 그룹 규칙 할당량을 쓴다. 규칙을 더 추가하면 할당량에 걸릴 수 있다. 할당량을 확인한다(`VERIFY`).

**P2-2. 자료 S3 버킷 비용 증가**
- 버전 관리는 켜져 있으나 이전 버전·스테이징 정리 수명 주기가 없다. FILE-01은 "최종 객체는 맹목 만료 금지"이므로, 이전 버전과 스테이징 접두사에 한정한 규칙만 검토한다.

**P2-3. sslip.io 의존**
- 제3자 DNS라 장애 시 원본 전체가 불가하다(설계도 조건부로 수용).
- Let's Encrypt는 등록 도메인마다 7일 50개 한도가 있다. sslip.io가 공개 접미사 목록(PSL)에 없으면 모든 sslip.io 사용자와 한도를 공유한다(§7, PSL 등재 여부 `VERIFY`).
- 운영 전환 시 자체 도메인(Route 53)으로 바꾸는 경로를 남겨 둔다.

**P2-4. 감시 범위**
- 경보는 EC2 상태 검사 하나뿐이다. 설계의 독립 HTTPS 감시, 인증서 만료 경보, 디스크·브라우저 지표가 미구현이다(`GAP`).

## 5. 정합성 확인 결과 (문제 없음)

| 항목 | 결과 |
|---|---|
| OpenAPI 20개 작업 경로 ↔ CloudFront 동적 경로 14개 | 16개 경로 모두 매칭(기계 대조) |
| 쿠키·쿼리·Origin·WSS 헤더 전달 | `AllViewerExceptHostHeader`, 캐시 끔, 7개 메서드 허용 |
| 출처 비밀 헤더 | CloudFront가 덮어쓰고 Caddy가 확인 후 제거, 불일치 403 |
| 쿠키 `Secure`·`SameSite=Lax`, 상대 경로 리다이렉트 | 같은 HTTPS 출처 구성과 맞음 |
| 자료 업로드 | 비공개 버킷, TLS 강제, 버전 관리, CORS는 정확한 출처 + POST만, 부트스트랩 단계 CORS 없음 |
| RDS | PostgreSQL 17(DDL 기준과 일치), 비공개, 암호화, 삭제 보호, 7일 백업, `force_ssl` |
| 호스트 | IMDSv2 필수·hop 1, 루트 EBS 암호화, 443은 CloudFront 접두사 목록만 |
| 프로필 보관 | 프로필 포함 스냅샷·AMI 금지, 호스트 손실 시 재로그인(동의 계약과 일치) |
| 배포 신원 | ECR 불변 태그, OIDC `sub`을 environment로 한정, 게시·배포 역할 분리, `SendCommand`를 문서+태그로 제한 |

## 6. 실제 배포 이후 확인할 항목

1. 운영 구성 그대로 Caddy 443/80 바인딩과 Let's Encrypt 발급·갱신(P0-3), EIP 이름과 인증서 일치(P0-2)
2. 런타임 → RDS 5432 TLS `verify-full` 연결(P0-1, P1-5)
3. 실제 CloudFront 주소에서 Google 로그인 → 세션 → `/login?error=` 화면 → 레슨 저장 → 자료 업로드(S3 CORS·지역 엔드포인트)
4. WSS 원격 화면 연결·재연결, CloudFront를 거친 유휴 연결 유지 시간, 국내 지연(P1-2)
5. 출처 비밀 없는 직접 접속·다른 배포 거부, 헤더 위조, 잘못된 인증서·SNI 거부
6. 재부팅·호스트 교체 시 자동 기동, 인증서 유지·재발급, 프로필 미복원과 재로그인
7. 브라우저 격리: 브라우저에서 IMDS·DB·호스트·비밀값 접근 불가(P0-6)
8. 독립 경보 수신(호스트 손실·heartbeat 누락), `/ready` 기반 배포 smoke(P0-5)
9. t3.medium에서 브라우저 1개 동시 실행 시 메모리·CPU, 비용 실측(가격 등급 변경 포함)

## 7. 외부 근거

- CloudFront 가격 등급(한국은 PriceClass_200 포함, 100 미포함): [AWS CloudFront Price Class](https://docs.aws.amazon.com/ko_kr/AmazonCloudFront/latest/DeveloperGuide/PriceClass.html), [AWS CDK PriceClass](https://docs.aws.amazon.com/cdk/api/v2/docs/aws-cdk-lib.aws_cloudfront.PriceClass.html)
- SSM Agent 3.3.40부터 `ssmmessages` 우선, `OpenControlChannel` 필수: [Systems Manager message API reference](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-setting-up-messageAPIs.html)
- Let's Encrypt 등록 도메인(PSL 기준)당 7일 50개: [Let's Encrypt Rate Limits](https://letsencrypt.org/docs/rate-limits/)
- 비루트 컨테이너에서 `NET_BIND_SERVICE`만으로 낮은 포트 바인딩 실패 보고(공식 규정 아님, 실제 확인 필요): [Caddy community](https://caddy.community/t/solved-how-to-configure-caddy-in-docker-container-getting-permission-denied/2076), [Red Hat KB](https://access.redhat.com/node/6992666), [Binding to low ports as non-root](https://nickjanetakis.com/blog/binding-to-low-ports-as-a-non-root-user-with-docker-and-kubernetes)

## 8. R03 후속 작업

- P0-5 `/ready` 구현: 응답 형식·검사 항목을 R01과 맞춘 뒤 진행
- P1-6 배포 설정값 목록(TRUSTED_ORIGINS, BROWSER_PROFILE_ROOT, 원격 화면 base_url·max_sessions 등)을 R01에 전달
- P0-6 브라우저 분리 시 R03 구성(`create_runtime_app`) 변경 협의
