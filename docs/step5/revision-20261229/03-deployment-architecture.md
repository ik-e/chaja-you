# 배포 아키텍처 및 운영 설계서

| 항목 | 값 |
|---|---|
| 문서 상태 / 버전 | Step 5 검토용 초안 / revision-20261229 0.2 |
| AWS 리전 | ap-northeast-2 |
| 개발 배포 URL | https://drt2b3ypckvmm.cloudfront.net/ |
| 확인 시각 | CI 배포 완료 2026-12-29 11:58 KST, smoke 기록 11:59 KST |
| 배포 소스 SHA | `acdf410cc1db2abccd405c3567b98e41eeef00bd` |
| 이미지 태그 | ECR immutable SHA tags `api-<SHA>`, `worker-<SHA>`; runtime receives digest-pinned references. Evidence does not publish the concrete digest strings |
| 시험 환경·기간·상태 | AWS 개발 `dev-cell01`, 2026-12-29; deploy workflow 성공 및 read-only smoke 4/4. 무중단/rollback/autoscaling 미검증 |

## 1. AWS 배포 구성

### 실제 개발 환경에서 확인된 구성

```mermaid
flowchart LR
  User[사용자 브라우저] -->|HTTPS 443| CF[구현 · CloudFront 개발 URL]
  subgraph AWS[AWS dev · ap-northeast-2]
    CF --> Assets[구현 · 버전 frontend assets / S3]
    subgraph Cell[구현 · 단일 EC2 개발 셀 dev-cell01]
      Caddy[구현 · Caddy host service]
      API[구현 · API container]
      Worker[구현 · Browser Worker]
      Proxy[구성 · egress proxy]
      Prom[구성 · Prometheus]
      Grafana[구성 · Grafana]
    end
    Materials[(구현 · S3 lesson materials)]
  end
  CF -->|API origin HTTPS 443| Caddy
  Caddy -->|loopback HTTP 127.0.0.1:8000| API
  API -->|internal RPC 8100| Worker
  Worker -->|proxy 3128| Proxy
  API -->|AWS API HTTPS 443| Materials
  API --> DB[(구성 · PostgreSQL endpoint; placement unverified)]
  Proxy --> Sites[외부 · 일부 host 접근/CRUD 미검증]
  API -. metrics .-> Prom
  Host[구성 · EC2 host metrics] -.-> Prom
  Prom -.-> Grafana
```

실제 개발 workflow는 CloudFront versioned assets를 S3에 올리고, API 경로를 개발 origin으로 전달하며, SSM으로 `dev-cell01` EC2의 runtime compose를 갱신한다. CDK의 cell ingress/data/runtime stack은 해당 commit에서 **offline synthesis/test candidate**로 존재하며 workflow가 CloudFormation stack deploy를 수행하지 않는다. 따라서 CDK 그림 요소를 모두 이번 배포에서 새로 만들거나 변경한 자원처럼 보지 않는다. [개발 runtime compose](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/infra/runtime/compose.dev.yaml), monitoring compose 및 [deployment run evidence](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ci/DEPLOYMENT-VERIFIED-20261229.md)가 역할 관계를 뒷받침한다. 그림은 구성 관계를 나타내며 모든 네트워크 경로가 end-to-end로 별도 시험됐다는 뜻은 아니다.

표기법: `[구현]`은 fixed evidence에서 배포·동작을 확인한 요소, `[구성]`은 소스/런타임 설정에서 존재를 확인했지만 실제 작동 전 경로·상태를 따로 검증하지 않은 요소, `[설계]`는 아직 배포되지 않은 candidate 또는 확장 계획이다. diagram은 ALB를 포함하지 않는다. 외부 플랫폼 429·미검증 사례가 있어 화살표는 allowlist configured egress path를 뜻하며 모든 외부 host 접근 성공을 뜻하지 않는다. PostgreSQL provider/network placement is not established by the deploy run; offline CDK's private RDS is a candidate only.

### 배포 방식 선택 근거 (가이드 평가 요소)

| 관점 | 고정 evidence가 보여주는 사실 | 한계 / 확인 항목 |
|---|---|---|
| 부하 | API와 Browser Worker를 분리해 단일 cell에 올렸다. 별도 격리 ASGI/PostgreSQL fixture의 D20_LONG은 20 VU·10분에서 p95 2,202.069ms로 2초 기준을 넘었다 | 해당 fixture는 실제 dev AWS 전체 부하가 아니며 scale policy가 없다. worker/API 병목·실사용 동시성 결론 불가 |
| 비용 | 개발 배포에서 CloudFront, EC2 cell, managed DB, S3를 사용한다는 구성은 있음 | 월 AWS 비용/크레딧/LLM 예산 대 실측은 고정 배포 evidence에 없어 선택 근거를 수치로 채울 수 없음 |
| 운영 | workflow를 수동 validate/publish/deploy로 분리하고 OIDC·digest pinning·single-cell release concurrency를 사용한다 | 왜 다른 AWS 배포 방식보다 EC2 Compose를 골랐는지에 관한 당시 결정 기록이 evidence에 없음. 합리화 문장을 새로 만들지 않고 최종 메모에서 자료 추가 대상으로 남김 |

서비스 환경을 development와 product/production으로 자동 일반화하지 않는다. 이 증거는 development branch `codex/r01-dev-deployment-20261228`와 개발 release URL에 관한 것이다. 제품 환경의 같은 구성·권한·데이터 분리는 별도 증거가 필요하다.

## 2. 컨테이너 구성

| 서비스 | 이미지 / 식별자 | 역할·health 확인 | 주요 경계 | 표시 / 검증 |
|---|---|---|---|---|
| Caddy host service | EC2 host의 `/opt/chaja-you/bin/caddy`와 systemd unit; Docker Caddy SHA image도 publish되지만 runtime deploy에서 사용하지 않음 | HTTPS origin edge, static/API proxy; systemd process state | origin secret file, limited Linux capabilities; release script stop/start | [구현] runtime deploy path에 존재. 무중단 전환 아님 |
| API container | ECR `api-<source SHA>` resolved to digest | auth, lessons, W01–W04/I01; health `GET /ready` (15s interval config) | non-root, read-only FS, capabilities dropped, no-new-privileges, bounded CPU/memory/PIDs, readonly secret mounts | [구현] 배포 성공, `/ready` smoke 200. active work restore 미검증 |
| Browser Worker container | ECR `worker-<source SHA>` resolved to digest | browser navigation/read/write/viewer; health `GET /internal/v1/health` with bearer (15s config) | internal `browser-rpc`; account profile volume; shared worker token; egress proxy route | [구현] 배포 성공; restart/reconnect under deployment not tested |
| egress proxy container | same API image digest | Browser Worker upstream exit; socket healthcheck 10s | `browser-rpc` + outbound network; allowlist configuration | [구성] compose에 설정; full allowlist enforcement not independently tested |
| migration one-shot container | same API image digest, `maintenance` profile | PostgreSQL schema/platform seed migration; no long-lived health endpoint | no public port; API egress network | [구현] deploy path runs it; applied schema rollback not proven |
| PostgreSQL | PostgreSQL runtime endpoint (not an app container); provisioning type is not established by the deployment run evidence | durable accounts, lessons, accepted operations/results | API connection settings; private isolated RDS subnet exists in offline CDK candidate | [구현] 업무 records observed; AWS resource identity, HA/failover evidence absent |
| S3 materials | private materials bucket | upload/download lesson files | role-based access, block public access/encryption in infrastructure source | [구현] QA-03/04 file observations; capacity/DR not tested |
| Prometheus / Grafana / node-exporter | pinned image digests in monitoring compose | service/host metrics and dashboards | localhost bind, file secrets, restricted process/container permissions | [구성] monitoring compose exists; fixed deploy smoke did not observe post-deploy metric values |

**상태 메모리 경계:** API `Services.live_work`/`LiveWork`는 process-local lease와 cancel event, live login interaction grant를 보관한다. API `BackgroundTasks` 실행도 해당 API 프로세스 안에서 시작한다. accepted request와 operation/claim/result 기록은 PostgreSQL에 durable하게 남지만, 이 기록만으로 실행 중인 Python task나 live lease가 다른 API process로 옮겨지지는 않는다. Browser Worker의 Playwright viewer session/page와 WebSocket transport도 별도 worker process memory에 있다. 브라우저 profile은 volume에 보관될 수 있지만, 열린 viewer page/session 자체의 재생성·재연결은 자동 보장하지 않는다. 따라서 API/worker 재시작은 진행 UI·로그인 viewer가 계속 이어지는 것으로 가정할 수 없다.

로컬 `compose.yaml`의 PostgreSQL, LocalStack S3, Prometheus/Grafana는 개발자 재현용 서비스이며 AWS dev 구성이라고 혼동하지 않는다.

## 3. GitHub Actions CI/CD

고정 배포 증거는 Actions workflow `r01-dev-deployment.yml`의 세 단계를 구분한다.

1. `offline`: CDK template synthesis/검사, backend deployment gates, PostgreSQL baseline·AI budget 및 QA policy, frontend unit/lint/format, compose config 확인. 배포가 아니라 CI 검증이다.
2. `publish_images`: GitHub OIDC로 AWS role을 얻고 ECR `chaja-you-dev`에 API/worker 및 Caddy image를 SHA tag로 publish한다. evidence run [52433008908](https://github.com/ik-e/chaja-you/actions/runs/52433008908)에서 offline/publish 성공. 배포 단계가 실제로 resolve/전달하는 digest는 API와 Browser Worker이며 Caddy는 EC2 host service로 실행된다.
3. `deploy_dev`: 별도 OIDC role로 digest를 조회하고 버전 frontend assets/release identity를 배포한 다음 dev cell runtime을 갱신한다. `chaja-you-dev-cell01` concurrency group은 deploy job 중복 동시 실행을 막고 `cancel-in-progress: false`다. run [52436818570](https://github.com/ik-e/chaja-you/actions/runs/52436818570) 성공.

CI workflow는 registry/image publish와 runtime deploy가 자동 push만으로 일어나지 않도록 `workflow_dispatch` action을 `validate`, `publish`, `deploy`로 분리한다. 현재 evidence는 신규 release 등록/업데이트 경로의 실행 성공을 보인다. 삭제/롤백 workflow를 실행한 근거는 없다. OIDC role ARNs 및 vars는 설정 참조명이며 비밀값은 문서에 복사하지 않는다.

## 4. 오토스케일링 정책

실제 배포 셀은 `dev-cell01` 단일 EC2/runtime stack이다. compose resource limits와 workflow concurrency는 자원 경계·동시 배포 제어이지 서비스 오토스케일링이 아니다. CDK/runtime 구조의 확장 가능성을 설계로 기록할 수 있으나, 이 evidence에는 autoscaling policy trigger, EC2/worker replica 증가, scale-in 또는 cell-out 실행 결과가 없다.

| 동작 | 상태 | 필요한 검증 |
|---|---|---|
| 단일 cell 배포 | 실제 수행 | 배포/health evidence 보유 |
| cell 내 수직 확장(scale-up) | 설계/운영 미검증 | 변경 전후 자원·지연·오류 및 용량 정책 |
| worker/API 수평 확장(scale-out) | 설계/운영 미검증 | 복수 replica, 공유 상태/lock/profile 격리와 동일 E2E·부하 결과 |
| cell-out 및 traffic rebalance | 설계/운영 미검증 | second cell provision, ingress 전환, drain 및 rollback 시험 |

scale 정책값은 현재 배포에서 설정되지 않았다. CPU/queue 지표의 autoscale threshold·지속시간, 최소·최대 인스턴스/worker 수, 배포 중 유지 수, cooldown 및 비용/LLM rate-limit 연동도 **정의된 실행 설정 없음**으로 기록한다. 20 VU fixture 결과를 autoscaling 정책의 근거로 전용하지 않는다.

가용성이나 무중단 보장을 주장하지 않는다. 데이터베이스 HA/복구 및 브라우저 프로필 처리도 별도 검증 대상이다.

## 5. 배포 검증 결과

| 증거 | source/environment | 실제 결과 | 판정 |
|---|---|---|---|
| DEP-01 image publish | `acdf410...`, GitHub Actions run 52433008908 | offline + publish_images 성공 | PASS |
| DEP-02 runtime deploy | `acdf410...`, run 52436818570, 완료 2026-12-29 02:58:47 UTC | offline + deploy_dev 성공 | PASS |
| DEP-03 read-only smoke | CloudFront 개발 URL, 2026-12-29 11:59 KST | `/`, `/health`, `/ready`, `/release.json` 모두 200; release SHA 일치 | PASS 4/4 |
| 인증된 사용자 기능 | 같은 release | smoke에서 실행 안 함. 별도 실제 UI QA는 integration result에 사례별 기록 | 미검증/부분 QA |
| 모니터링 직후 수치 | 해당 smoke 시점 | tunnel 접근 불가 기록. 장애인지 여부를 입증하지 않음 | 확인 불가 |
| rollback / 무중단 / autoscaling | 해당 release | 직접 실행 evidence 없음 | 미검증 |

이전 상태 기록(11:41의 queued workflow 등)은 같은 evidence 문서의 최종 deployment addendum로 대체된다. 이전 SHA에서 측정한 public HTTP load는 이 release의 performance proof가 아니다.

## 6. 공통 식별자 · 팀별 적용

| 식별자 | 용도 | 기록/적용 기준 |
|---|---|---|
| source commit SHA | API/worker/frontend 배포 소스 연결 | `acdf410...`를 이번 dev 배포 기준으로 사용 |
| release_id | UI/API 배포에서 같은 릴리스 확인 | `/release.json`, `X-Deployment-Release`가 expected SHA와 일치 |
| image digest | 실행 이미지 불변 참조 | workflow에서 ECR SHA tag를 digest로 resolve하여 compose에 입력; 이 초안에는 증거에 없는 digest 값을 쓰지 않음 |
| workflow run ID | 검증/게시/배포 기록 | publish 52433008908, deploy 52436818570 |
| cell ID | runtime deployment unit | `dev-cell01` / `chaja-you-dev-cell01` |
| work/lesson/account IDs | 업무 추적 및 사용자 범위 | 공개 문서에는 실제 값을 노출하지 않고 내부 QA가 개인정보 제거한 시험 ID만 사용 |

팀별 배포는 동일한 immutable source/image/release identity와 environment 분리를 따라야 한다. 현재 초안은 한 개발 cell 배포의 공통 흐름만 증명한다. 별도 팀 환경이나 제품 환경에서 동일 설정이 적용됐다고 추정하지 않는다.

## 7. 배포 구성 요소

| 계층 | 요소 | 설정·책임 | 상태 |
|---|---|---|---|
| Edge/web | CloudFront, versioned assets bucket, API origin/ingress | web asset 배포 및 URL. read-only smoke 확인 | [구현] |
| Compute | EC2 cell + host Caddy, API/Browser Worker/egress proxy containers | 셀별 compose runtime, 제한 권한/자원, health checks | [구현] runtime deploy; egress policy 효과 일부 미검증 |
| Data | PostgreSQL, private S3 materials, browser profile volume | 계정/레슨/업무 저장 및 브라우저 프로필 분리 | [구현] 일부 UI/업무 확인; HA/DR 미검증 |
| CI identity | GitHub Actions OIDC → AWS roles | image publish 및 dev deploy 권한 경계 | [구현] two success runs |
| Artifact | ECR immutable digest references + release manifest | source SHA, image digest와 release identity 연결 | [구현] deploy check; concrete digest evidence 공개되지 않음 |
| Observability | Prometheus, Grafana, node-exporter, API metrics | 내부/localhost 기반 수집 및 dashboard | [구성] alert delivery/current metric result 일부 미확인 |
| Secrets | protected GitHub environment vars/role references, host root-only secret files, AWS role credentials | secret value는 파일/role로 제공 | [구현] configured paths; values 미공개 |

운영 알림의 지표·threshold·recipient/route가 실제로 활성화된 결과는 고정 배포 smoke 자료만으로 모두 확인할 수 없다. 설계 파일이 존재하는 것과 paging/notification이 운영됨을 구분한다.

## 8. 배포 절차

실제 검증된 release path는 다음과 같다.

1. 선택된 dev branch의 source SHA로 offline checks를 실행한다.
2. 수동 `publish` workflow에서 CI 검증 이후 ECR SHA tags로 API/worker/Caddy images를 publish하고 digest를 기록한다.
3. 별도 수동 `deploy` workflow에서 해당 SHA의 image digests를 resolve하고 버전 assets와 release identity를 올린다.
4. concurrency group으로 cell deploy를 직렬화하고 runtime service update를 수행한다.
5. 별도 client에서 `/`, `/health`, `/ready`, `/release.json`을 요청해 HTTP status와 release identity를 확인한다.
6. 인증된 UI·기능 QA는 별도 동의된 시험 계획과 안전한 내부 fixture를 사용한다. smoke 결과만으로 배포 후 기능 전체 완료를 선언하지 않는다.

| 전이 | 다음 단계로 가는 조건 | 불충족 시 |
|---|---|---|
| CI → image publish | offline job 및 release checks 성공, SHA 고정 | publish 단계 미실행 |
| image publish → runtime deploy | 해당 SHA의 API/worker immutable digest가 ECR에서 resolve됨; 대상 environment/role 확인 | deploy 중단 |
| old runtime → candidate | Caddy ingress fence 및 기존 API 정지; PostgreSQL release gate가 미해결 durable work 없음으로 판정 | candidate 배포를 막고 이전 release 복구 경로로 돌아감. live in-memory state가 보존됐다고 간주하지 않음 |
| migration/runtime start → ingress start | migration 성공, API/worker ready 검증 | Caddy를 다시 열지 않고 이전 release restore path 수행 |
| ingress start → release 확인 | read-only path checks 및 release identity 일치 | run fail/rollback handler; rollback 실행 여부는 run evidence로 별도 기재 |

코드의 release fence는 unresolved PostgreSQL work inventory가 남아 있으면 candidate deploy를 거절하도록 한다. 이 fence는 진행 중 작업이 새 프로세스에서 이어졌다는 증거가 아니다. workflow는 ingress를 닫고 API를 stop한 뒤 release gate를 실행하므로, gate가 막거나 이전 버전을 복구하더라도 이미 종료된 API의 process-local lease/BackgroundTask는 되살아나지 않는다. 먼저 업무가 끝날 때까지 배포를 보류하거나, persist된 claim을 안전하게 `UNKNOWN`/중단 결과로 정산하고 W04 조회·중복 방지 상태를 확인하는 절차가 필요한 이유다.

workflow는 source SHA 기반 image를 publish하고 해당 release를 배포한다. `deploy_release.py`에는 신규 배포의 기존 release 저장/rollback 및 실패 시 복구 경로가 코드로 있으나, 이번 성공 run에서 rollback 경로가 실행되지는 않았다. frontend version assets는 versioned S3 path에 쌓이고 root release pointer/HTML을 바꾸는 방식이다. 이번 고정 evidence에는 이전 버전 asset 삭제/retention 실행, 전체 CloudFormation 자원 생성·삭제 또는 제품 cell 폐기 증거가 없다. 따라서 CI/CD에서 실제로 확인한 것은 image publish와 runtime/assets update이며 service registration/delete lifecycle은 완료했다고 쓰지 않는다. Blue/green traffic switch 및 DB migration rollback도 미검증이다.

## 9. 장애 및 보안 운영

- 컨테이너는 최소 권한 사용자, read-only root filesystem, capability drop, `no-new-privileges`, tmpfs 및 자원 제한을 사용한다. healthcheck failure가 자동 복구·무중단을 보장한다고 표현하지 않는다.
- API에서 Browser Worker로 향하는 RPC는 internal network와 shared token으로 제한한다. Browser Worker 외부 통신은 egress proxy 경로 및 허용 host 설정에 묶는다. 실제 전체 host allowlist 통과 시험은 별도 증거가 필요하다.
- API secret 파일과 AWS role credential process는 host protected path/readonly mount로 참조한다. GitHub OIDC publish/deploy roles는 목적별 환경 경계다. 비밀값/계정정보를 문서나 캡처에 복사하지 않는다.
- Prometheus/Grafana는 localhost listen, 인증 설정, 제한된 권한 및 파일 mount를 사용한다. alert rules가 저장소에 있음만으로 알림 수신이 실증된 것은 아니다.
- 배포 실패 시 확인 순서는 release identity, CI job 결과, `/health`와 `/ready`, API/worker readiness, migration, DB/S3 접근 및 metrics/host resource다. 실제 operator runbook 실행/복구시간 증거는 이 문서 범위에 없다.
- `/health`/`/ready` 200은 liveness/configuration/readiness에 대한 그 시점 응답일 뿐, active BackgroundTask 복원, login viewer WebSocket 재연결, 중복 실행 없음, 사용자 트래픽 무중단을 입증하지 않는다. 배포 smoke 4/4 성공을 무중단 증거로 쓰지 않는다.
- API restart 시 database에 이미 끝난 operation record와 W04 terminal result는 조회할 수 있지만, process-local active lease가 없으면 unresolved task 상태를 다시 “running/login required”로 재구성하지 못할 수 있다. W04는 task와 lease 부재 또는 만료 시 503/확인 불가 상태를 낼 수 있다. startup recovery sweep은 durable claim과 deadline/grace 규칙에 따라 정산하며, 이미 effect claim이 발급된 작업은 외부 결과를 모르면 UNKNOWN으로 닫고 재실행하지 않는다.
- 로그인 viewer는 Browser Worker의 process-local Playwright session이고 API lease에 연결된다. API만 restart할 때 worker가 살아 있어도 W04가 현재 viewer grant를 새 lease에서 다시 제공하는지 확인해야 한다. Browser Worker restart면 열린 page/WebSocket이 끝날 수 있으며, 기존 로그인 cookie/profile 파일이 남아 있어도 viewer page 복구나 인증 재확인은 보장되지 않는다.
- 실제 배포 운용은 “재시작 전에 unresolved work가 끝났는지 기다림/배포 연기” 또는 “claim/result recovery가 terminal 안전 상태를 만들고 W04 조회·중복 방지·viewer 재연결을 확인”하는 절차가 필요하다. 두 번째 경로는 아래 재시작 QA가 미실행이므로 현행 자동 복구 보장으로 표현하지 않는다.
- 개발 중인 QA A/B 수정은 통합 후 별도 release SHA와 동일 QA ID의 재시험으로 반영한다. 이 초안의 소스는 배포 기준 `acdf410...`이며, 미배포 코드 변경을 production/dev 배포 결과로 섞지 않는다.
