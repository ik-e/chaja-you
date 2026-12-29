# 배포 아키텍처 및 운영 설계서

| 항목 | 값 |
|---|---|
| 문서 상태 / 버전 | Step 5 검토용 초안 / revision-20261229 0.1 |
| 개발 배포 URL | https://drt2b3ypckvmm.cloudfront.net/ |
| 확인 시각 | CI 배포 완료 2026-12-29 11:58 KST, smoke 기록 11:59 KST |
| 배포 소스 SHA | `acdf410cc1db2abccd405c3567b98e41eeef00bd` |
| 이미지 태그 | ECR immutable SHA tags `api-<SHA>`, `worker-<SHA>`; runtime receives digest-pinned references. Evidence does not publish the concrete digest strings |
| 시험 환경·상태 | AWS 개발 `dev-cell01`, deploy workflow 성공 및 read-only smoke 4/4. 무중단/rollback/autoscaling 미검증 |

## 1. AWS 배포 구성

### 실제 개발 환경에서 확인된 구성

```mermaid
flowchart LR
  User[사용자 브라우저] --> CF[CloudFront 개발 URL]
  CF --> Assets[버전 frontend assets / web bucket]
  CF -->|API origin routing| EC2[EC2 dev-cell01 / Caddy origin]
  subgraph Cell[단일 개발 셀 런타임]
    Caddy[Caddy host service / edge]
    API[API container]
    Worker[Browser Worker]
    Proxy[egress proxy]
  end
  EC2 --> Caddy
  Caddy --> API
  API --> Worker
  Worker --> Proxy
  API --> DB[(PostgreSQL)]
  API --> S3[(S3 lesson materials)]
  Proxy --> Sites[외부 플랫폼 allowlist 경로]
  API -->|metrics| Prom[Prometheus]
  Host[EC2 host metrics] --> Prom
  Prom --> Grafana[Grafana localhost]
```

실제 개발 workflow는 CloudFront versioned assets를 S3에 올리고, API 경로를 개발 origin으로 전달하며, SSM으로 `dev-cell01` EC2의 runtime compose를 갱신한다. CDK의 cell ingress/data/runtime stack은 해당 commit에서 **offline synthesis/test candidate**로 존재하며 workflow가 CloudFormation stack deploy를 수행하지 않는다. 따라서 CDK 그림 요소를 모두 이번 배포에서 새로 만들거나 변경한 자원처럼 보지 않는다. [개발 runtime compose](https://github.com/ik-e/chaja-you/blob/acdf410cc1db2abccd405c3567b98e41eeef00bd/product/lesson-registration-next/infra/runtime/compose.dev.yaml), monitoring compose 및 [deployment run evidence](https://github.com/ik-e/chaja-you/blob/140464fd0e0bc775e1e689ea8e2b3eeecddf3f11/docs/submissions/evidence-20261229/ci/DEPLOYMENT-VERIFIED-20261229.md)가 역할 관계를 뒷받침한다. 그림은 구성 관계를 나타내며 모든 네트워크 경로가 end-to-end로 별도 시험됐다는 뜻은 아니다.

서비스 환경을 development와 product/production으로 자동 일반화하지 않는다. 이 증거는 development branch `codex/r01-dev-deployment-20261228`와 개발 release URL에 관한 것이다. 제품 환경의 같은 구성·권한·데이터 분리는 별도 증거가 필요하다.

## 2. 컨테이너 구성

| 컨테이너/서비스 | 역할·경계 | 실제 dev compose 통제 | 검증 상태 |
|---|---|---|---|
| Caddy | EC2 host에서 frontend/API edge 전달 | host systemd service, protected Caddyfile/origin secret, restricted Linux service | deployment code stops/starts it around runtime update. Caddy image publication exists, but deploy command passes only API/worker digests; do not describe it as a running compose container |
| API | 인증, 레슨/플랫폼 업무, DB/S3·worker 호출 | non-root UID, read-only root FS, all capabilities drop, no-new-privileges, pids/memory/CPU 제한, health `/ready`, secrets file mount | deploy 성공 및 HTTP smoke. 인증된 전 기능은 별도 QA 일부 |
| Browser Worker | 플랫폼 브라우저 작업과 계정 프로필 경계 | non-root/read-only, 제한 리소스, internal `browser-rpc`, profile volume, API와 shared secret | QA-15~31 일부 관측. 모든 플랫폼/계정 교차 격리 실검증은 아님 |
| egress proxy | Browser Worker 외부 통신 출구 제한 | 별도 outbound 네트워크, allowlist 설정·건강 확인 | 소스/설정 및 workflow에서 구성 확인. 전 플랫폼 정책 전체 작동 증거 아님 |
| PostgreSQL | 사용자/레슨/업무 상태 영속화 | 외부 managed DB 설정/secret 및 migration job | 개발 배포 및 일부 업무 관측. 장애 복구/HA 전환은 미검증 |
| S3 | 레슨 자료 저장 | role 기반 AWS 자격 증명, private materials bucket | dev QA에서 시험용 파일 업로드/조회 동작 관측. 규모·DR 미검증 |
| Prometheus/Grafana/node-exporter | API/host 계측·운영 확인 | localhost binding, secret file, read-only filesystem, 제한 권한·자원 | 코드/배포 구성 및 일부 collector evidence. 배포 직후 metrics 확인은 미완료 |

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

가용성이나 무중단 보장을 주장하지 않는다. 데이터베이스 HA/복구 및 브라우저 프로필 처리도 별도 검증 대상이다.

## 5. 배포 검증 결과

| 증거 | source/environment | 실제 결과 | 판정 |
|---|---|---|---|
| image publish | `acdf410...`, GitHub Actions run 52433008908 | offline + publish_images 성공 | PASS |
| runtime deploy | `acdf410...`, run 52436818570, 완료 2026-12-29 02:58:47 UTC | offline + deploy_dev 성공 | PASS |
| read-only smoke | CloudFront 개발 URL, 2026-12-29 11:59 KST | `/`, `/health`, `/ready`, `/release.json` 모두 200; release SHA 일치 | PASS 4/4 |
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

| 계층 | 요소 | 설정·책임 |
|---|---|---|
| Edge/web | CloudFront, versioned assets bucket, API origin/ingress | web asset 배포 및 URL. read-only smoke 확인 |
| Compute | EC2 cell + host Caddy, API/Browser Worker/egress proxy containers | 셀별 compose runtime, 제한 권한/자원, health checks |
| Data | PostgreSQL, private S3 materials, browser profile volume | 계정/레슨/업무 저장 및 브라우저 프로필 분리. 복구/다중 AZ 성능은 이 근거에서 미검증 |
| CI identity | GitHub Actions OIDC → AWS roles | image publish 및 dev deploy 권한 경계 |
| Artifact | ECR immutable digest references + release manifest | source SHA, image digest와 release identity 연결 |
| Observability | Prometheus, Grafana, node-exporter, API metrics | 내부/localhost 기반 수집 및 dashboard. 알림 전송 정책 검증 결과 별도 필요 |
| Secrets | protected GitHub environment vars/role references, host root-only secret files, AWS role credentials | 비밀값은 저장소/문서에 두지 않음. 실제 값 미공개 |

운영 알림의 지표·threshold·recipient/route가 실제로 활성화된 결과는 고정 배포 smoke 자료만으로 모두 확인할 수 없다. 설계 파일이 존재하는 것과 paging/notification이 운영됨을 구분한다.

## 8. 배포 절차

실제 검증된 release path는 다음과 같다.

1. 선택된 dev branch의 source SHA로 offline checks를 실행한다.
2. 수동 `publish` workflow에서 CI 검증 이후 ECR SHA tags로 API/worker/Caddy images를 publish하고 digest를 기록한다.
3. 별도 수동 `deploy` workflow에서 해당 SHA의 image digests를 resolve하고 버전 assets와 release identity를 올린다.
4. concurrency group으로 cell deploy를 직렬화하고 runtime service update를 수행한다.
5. 별도 client에서 `/`, `/health`, `/ready`, `/release.json`을 요청해 HTTP status와 release identity를 확인한다.
6. 인증된 UI·기능 QA는 별도 동의된 시험 계획과 안전한 내부 fixture를 사용한다. smoke 결과만으로 배포 후 기능 전체 완료를 선언하지 않는다.

workflow는 source SHA 기반 image를 publish하고 해당 release를 배포한다. `deploy_release.py`에는 신규 배포의 기존 release 저장/rollback 및 실패 시 복구 경로가 코드로 있으나, 이번 성공 run에서 rollback 경로가 실행되지는 않았다. frontend version assets는 versioned S3 path에 쌓이고 root release pointer/HTML을 바꾸는 방식이다. 이번 고정 evidence에는 이전 버전 asset 삭제/retention 실행, 전체 CloudFormation 자원 생성·삭제 또는 제품 cell 폐기 증거가 없다. 따라서 CI/CD에서 실제로 확인한 것은 image publish와 runtime/assets update이며 service registration/delete lifecycle은 완료했다고 쓰지 않는다. Blue/green traffic switch 및 DB migration rollback도 미검증이다.

## 9. 장애 및 보안 운영

- 컨테이너는 최소 권한 사용자, read-only root filesystem, capability drop, `no-new-privileges`, tmpfs 및 자원 제한을 사용한다. healthcheck failure가 자동 복구·무중단을 보장한다고 표현하지 않는다.
- API에서 Browser Worker로 향하는 RPC는 internal network와 shared token으로 제한한다. Browser Worker 외부 통신은 egress proxy 경로 및 허용 host 설정에 묶는다. 실제 전체 host allowlist 통과 시험은 별도 증거가 필요하다.
- API secret 파일과 AWS role credential process는 host protected path/readonly mount로 참조한다. GitHub OIDC publish/deploy roles는 목적별 환경 경계다. 비밀값/계정정보를 문서나 캡처에 복사하지 않는다.
- Prometheus/Grafana는 localhost listen, 인증 설정, 제한된 권한 및 파일 mount를 사용한다. alert rules가 저장소에 있음만으로 알림 수신이 실증된 것은 아니다.
- 배포 실패 시 확인 순서는 release identity, CI job 결과, `/health`와 `/ready`, API/worker readiness, migration, DB/S3 접근 및 metrics/host resource다. 실제 operator runbook 실행/복구시간 증거는 이 문서 범위에 없다.
- 개발 중인 QA A/B 수정은 통합 후 별도 release SHA와 동일 QA ID의 재시험으로 반영한다. 이 초안의 소스는 배포 기준 `acdf410...`이며, 미배포 코드 변경을 production/dev 배포 결과로 섞지 않는다.
