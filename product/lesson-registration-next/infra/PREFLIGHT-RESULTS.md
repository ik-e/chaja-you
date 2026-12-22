# TASK-075 사전 조사·검증 결과

조회 기준일: 2026-12-22 UTC  
작업 브랜치: `r01/implementation-20261221`  
작업 시작 HEAD: `247eab9197805c61743dbf4255fdf1230d0bce76`  
당시 `origin/main`: `20fa422970d09ca40ee773d2ce573ba8ac91a376` (작업 브랜치보다 4 commit 앞섬). 작업 브랜치는 원격 동기화 후 결과만 추가했다. main 및 팀원 브랜치를 병합하지 않았다.

## 요약

- 로컬 CDK 의존성 동기화, 4개 단위 테스트, CellDataStack 템플릿 합성 및 주요 설정 검사는 통과했다. 운영 `app.py`는 Bootstrap만 합성하므로 Cell 인프라 합성으로 보지 않았다.
- AWS `iam-review` 세션은 STS 읽기 호출에 성공했다. 대표 IAM 시뮬레이션상 생성 권한이 넓지만 Budgets/Cost Explorer 조회는 실제 호출에서 거부됐다. 비용 목표 `$150/월`의 완전한 견적이나 예산 강제 여부는 확인할 수 없다. AWS 자원 변경은 하지 않았다.
- R05 PR #146의 전체 backend suite는 Playwright를 임시 주입해 `654 passed, 27 skipped`였다. 브라우저 전용 테스트는 설치된 브라우저 조건을 명시해 별도 실행했을 때 Headless Shell `16 passed`; Chrome channel은 1개 네트워크 오류 코드 기대값 불일치가 있었다.
- 배포 가능한 서비스/Viewer/frontend/CD 경로, production OAuth, S3 전송, Linux 운영 환경은 아직 실증되지 않았다. 이 결과는 사전 조사이지 배포 승인이나 게이트 통과가 아니다.

## 검사 항목

| ID | 질문·실행 근거 | 출처 / 관측 | 상태 | 영향·다음 조치 | 승인 필요 |
|---|---|---|---|---|---|
| SYNC-01 | `git fetch origin --prune`; `git pull --ff-only`; `git status --short`; `git rev-list --left-right --count origin/main...HEAD` | 시작 HEAD `247eab9`; main `20fa422`; count `4 5`; 작업 트리 시작 시 clean | PASS | 작업 브랜치 원격 최신 상태에서 진행. main 통합은 별도이며 여기서 하지 않음 | 아니오 |
| STATE-01 | `origin/main:docs/artifacts/state/current.json` 및 TASK-075 확인 | 활성 Phase `PHASE-20261221-01`; 활성 TASK 목록에 TASK-075 포함 | PASS | 핸드오프 범위에 맞춰 결과만 기록 | 아니오 |
| TEAM-03 | main backend/frontend 파일, R03/R05 브랜치 및 PR 파일 확인 | main `/health`는 `bootstrap`; `/ready` 없음. R03 adapter 디렉터리에 운영 browser/Viewer 구현 없음. frontend는 `Environment probe` 정적 화면. Compose는 로컬 포트 중심이며 backend/frontend healthcheck 및 배포 릴리스 경로 없음 | UNKNOWN | API readiness/종료/스케줄러 운영 조건, 실제 Viewer 및 R04 화면 연결, 배포 계약 필요 | 배포 전 책임자 확인 |
| TEAM-04 | `gh pr list`, `gh pr checks 146`; R04 관련 브랜치 확인 | R05 PR #146 열림, checks `bootstrap-and-boundary`, `environment`, `projections`, `validate` 모두 pass. 현재 R04 구현 PR/브랜치는 확인되지 않음. R05 progress.json은 빈 work 목록 | UNKNOWN | CI 통과는 PR 통합/기능 검증이 아님. FE 구현·API 경로·GIS·Viewer·업로드 연결은 미확인 | 아니오 |
| TEAM-05 | R05 PR #146 `session.py`, `reader.py`, tests와 backend 의존성 확인 | 읽기 어댑터는 GET/HEAD만 허용하고 `execute`는 `NOT_REACHED`; 파일 기반 계정/플랫폼별 프로필 잠금. PR의 `pyproject.toml`에는 Playwright가 빠져 있어 lock 설치만 한 테스트는 1개 모듈 skip | FAIL | Playwright를 배포 이미지 의존성/브라우저 설치 절차에 포함하고 일반 CI에서 skip 없이 확인. 외부 쓰기 구현은 승인/별도 게이트 뒤에만 | 배포 전 코드 담당자 조치 |
| IAM-01 | `aws sts get-caller-identity --profile iam-review`; `aws configure get region --profile iam-review` | STS 성공, IAM user 세션, 리전 `ap-northeast-2`; 결과 식별자는 비공개 유지 | PASS | 해당 세션에 대한 읽기 확인만 의미. 만료 시 재인증 필요 | 아니오 |
| IAM-02 | `aws iam list-attached-user-policies`; `list-groups-for-user`; `get-user`; `simulate-principal-policy` 대표 action 묶음 | AdministratorAccess 연결, 그룹 0, permission boundary 미설정. 대표 CloudFormation/IAM/EC2/RDS/S3/ECR/SSM/CloudFront/KMS/CloudTrail action은 simulator에서 allowed. Budgets 및 CE action은 denied | UNKNOWN | IAM simulator는 SCP/resource condition/서비스 실행 결과 전체를 증명하지 않는다. 권한 범위가 넓고 비용 열람은 제한됨. 배포 role은 최소권한으로 별도 설계해야 함 | 배포 role 승인 필요 |
| AWS-01 | `describe-availability-zones`, `describe-instance-type-offerings` | 서울에서 가용 AZ 4개; t3.small/medium 및 t4g.small/medium이 4개 AZ 모두에서 제공됨 | PASS | AZ 제공 여부만 확인, 실제 용량 확보는 보장되지 않음 | 아니오 |
| AWS-02 | `service-quotas list-service-quotas` 및 EC2/RDS/ELB 조회 | EC2 표준 On-Demand vCPU 적용값 512; EIP/Region 5; RDS DB instance 40; ALB/Region 50으로 반환. 기존 VPC/EIP/NAT/ALB/NLB/CloudFront distribution/CloudFormation stack/ECR/OIDC provider/SSM parameter/S3 bucket은 조회 결과 0 | PASS | CloudFront/VPC/NAT 일부는 계정별 적용 quota를 얻지 못해 아래 일반 기본값과 구분. 0개는 해당 계정/리전의 현재 목록 결과 | 아니오 |
| AWS-03 | `aws rds describe-db-engine-versions`; `describe-orderable-db-instance-options` | PostgreSQL 17 minor 중 최신 목록 `17.9`; `db.t4g.micro` 서울 4 AZ에서 orderable | PASS | RDS가 실제 생성 시 허용하는 patch/default는 시점·엔진 설정에 따라 달라질 수 있음. 템플릿은 major `17`만 지정 | 아니오 |
| COST-01 | Pricing API read-only `get-products` 서울 price list; AWS VPC 가격 문서 확인 | 아래 기준값 표. 조회 불가한 스토리지/NAT/전송 등은 산출하지 않음 | UNKNOWN | 정식 월 견적이 아니며 `$150` 목표 충족을 입증하지 못함. Budgets/CE 호출은 AccessDenied | 실제 비용 추정/예산 권한 담당 확인 |
| NET-01 | AWS CloudFront WSS 및 VPC Origins 문서 확인 | CloudFront WSS 지원. VPC origin은 서울 지원 리전이며 private subnet의 ALB/NLB/EC2 origin 가능. 별도 CloudFront distribution·origin SG 규칙은 Cell stack에 없음 | UNKNOWN | 문서상 기능 지원과 현재 설계의 통합 검증을 구분. WSS, private origin, SG, TLS를 mock/실제 AWS 변경 없이 end-to-end 시험하지 않음 | PoC 실행 전 별도 승인 |
| NET-02 | CloudFront HTTPS origin 문서, 현행 CDK 코드 확인 | viewer/origin TLS는 설계 선택 필요. HTTPS custom origin은 신뢰된 인증서와 origin hostname/SNI/Host 정합성 필요. Cell stack은 viewer/origin 미구현 | UNKNOWN | 실제 도메인 A/B, 인증서 소유·발급, Host 전달, origin TLS는 별도 설계·검증 필요 | 도메인 결정 필요 |
| AUTH-01 | Google GIS JS origin 및 OAuth brand verification 공식 문서 확인 | JS origin은 scheme + FQDN이며 path 불가. production 브랜드 검증은 도메인 소유/검증과 홈/개인정보/약관 HTTPS URL 요구와 연결됨. CloudFront 기본 도메인의 등록 가능성은 사용자 소유/검증 상황을 확인 못해 미확정 | UNKNOWN | A(CloudFront 제공 도메인)는 Google Console 등록·검증 가능 여부를 실제 설정 변경 없이 확인하지 못함. B(소유 도메인+ACM)는 소유/검증 경로가 명확한 대안. Cognito 전환은 제안하지 않음 | A/B와 도메인 소유자 판단 필요 |
| FILE-01 | `FILE-TRANSFER-CONTRACT-V01.md`, CellDataStack CORS 템플릿 확인 | 계약은 presigned POST staging → 검증/승격 → immutable final을 요구. CDK는 POST와 정확한 HTTPS origin, `AllowedHeaders=*`, versioning/retain/public block을 설정. 실제 presigned POST나 promotion/delete 경쟁은 실행 안 함 | UNKNOWN | staging 수명/최종 object immutability는 설정만으로 보장되지 않음. 권한, checksum/크기/media type 조건, fencing, sweep를 구현하고 stub + 실제 승인된 시험으로 확인 | AWS 쓰기 PoC 별도 승인 |
| REF-01 | main API Reference 관련 구현·테스트 검색 | 로컬 DB 기준 acceptance/fencing/recovery 테스트가 있으나 배포 다중 worker/Cell의 `max+1`, 불명확 readback 전파와 공정한 분산 동시성은 운영 환경에서 미검증 | UNKNOWN | 단일 DB 테스트를 다중 Cell 검증으로 해석하지 않음. 병렬 수락/timeout/commit unknown/복구 시험을 계약별로 연결 | 아니오 |
| OPS-01 | main compose/health 및 observability 설정 검토 | `/health`는 bootstrap 상태만 반환. 독립 관측·알림 및 외부 효과/동의 대조 복구를 production에서 실행한 근거 없음 | UNKNOWN | readiness/liveness, dependency 상태, 알림 소유자·임계치, DB 복구 후 업무 reconciliation/RPO/RTO가 필요 | 운영 기준값 결정 |
| CD-01 | infra `app.py`, `cell_data.py`, workflow 조회 | `app.py`는 빈 Bootstrap; CellDataStack의 로컬 synth만 가능. 배포 파이프라인, 순차 rollout, 실제 rollback/해제 실행 근거 없음 | NOT_RUN | synth는 deploy, drift, rollback, release gate 통과를 증명하지 않음 | 배포 승인 게이트에서 필요 |

### AWS 비용 참고치

AWS Pricing API의 서울 on-demand Linux/shared 단가로 730시간을 곱했다. 인스턴스/RDS는 시간당 단가이며, IPv4는 AWS VPC 가격표의 `$0.005/address-hour`를 사용했다.

| 항목 | 단가 | 730시간 참고액 | 제한 |
|---|---:|---:|---|
| EC2 t3.small | $0.0260/h | $18.98 | compute만 |
| EC2 t3.medium | $0.0520/h | $37.96 | compute만 |
| EC2 t4g.small | $0.0208/h | $15.18 | compute만 |
| EC2 t4g.medium | $0.0416/h | $30.37 | compute만 |
| RDS PostgreSQL db.t4g.micro Single-AZ | $0.025/h | $18.25 | DB compute만 |
| public IPv4 1개 | $0.005/address-h | $3.65 | VPC 가격표 단가 |

예: t4g.small + RDS micro + IPv4 1개 = 약 `$37.08/월`의 부분합이다. 저장공간/IO/백업, NAT 시간·GB, CloudFront, S3, 데이터 전송, 로그, AI/API, 세금은 포함하지 않았다. 서울 NAT 정확 단가는 조회 결과를 확보하지 못했고 임의의 다른 리전 단가로 대체하지 않았다. 가격은 workload와 할인/약정에 따라 달라지며 예산 상한이 아니다.

일반 문서 quota 참고: VPC per Region 기본 5, NAT per AZ 기본 5, CloudFront distribution 계정 기본 500 및 VPC origin 기본 25. 계정별 증액/실제 사용 가능값은 확인하지 못했다. [VPC quotas](https://docs.aws.amazon.com/vpc/latest/userguide/amazon-vpc-limits.html), [CloudFront quotas](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/cloudfront-limits.html).

## 로컬 브라우저 결과

측정은 Windows 11 x86_64, Python 3.12, Playwright 1.66.1, Chromium Headless Shell revision 1260에서 127.0.0.1의 124-byte 고정 mock HTML만 열었다. 동시성별 1회, browser process tree의 RSS/CPU를 관찰했다. `navigation_ms`는 browser launch 이후 navigation 구간이며 browser startup 시간을 포함하지 않는다. 전송량은 response body bytes로 headers 미포함이다.

| 동시 브라우저 | HTTP 응답 | navigation | 프로세스 | aggregate RSS | CPU sample | 종료 회수 |
|---:|---|---:|---:|---:|---:|---|
| 1 | 1 × 200, 124 B | 21.5 ms | 4 | 187.7 MiB | 약 1.5% | 확인 |
| 2 | 2 × 200, 248 B | 21.3 ms | 8 | 379.2 MiB | 0.0% | 확인 |
| 4 | 4 × 200, 496 B | 43.6 ms | 16 | 769.9 MiB | 0.0% | 확인 |

프로필 분리/잠금/정리 및 request 차단은 R05 테스트에서만 검증했다. 이 단일 표본은 용량계획에 사용할 benchmark가 아니며 실제 Viewer, 사이트, 네트워크, 장시간 세션, Linux 컨테이너/자원 제한을 포함하지 않는다. Google/외부 서비스 인증·로그인·쓰기 수행 없음.

## 실제 실행 및 재현

### CDK (작업 브랜치)

실행 환경: Windows PowerShell, CPython 3.12.10, uv 0.13.5, aws-cdk-lib 2.279.0, constructs 10.8.1.

```powershell
cd product/lesson-registration-next/infra
uv sync --locked
uv run python -m unittest test_cell_data
uv run python app.py
```

`unittest`: 4 tests, OK. `app.py`: exit 0, 빈 Bootstrap template warning. 별도 inline local app에서 `CellDataStack`을 synth하고 template을 확인했다: VPC 1, subnet 4, IGW 1, NAT 0, SG 2, RDS instance 1, parameter group 1, S3 bucket 1, secret 및 RDS attachment 존재. RDS engine `postgres`, template version `17`, class `db.t4g.micro`, public false, deletion protection true, `rds.force_ssl=1`. S3는 exact origin POST CORS, public access block, versioning 및 retain 확인; RDS/secret 보존 관련 설정도 synth 결과에서 확인했다. 별도 테스트 template은 로컬 생성 산출물이며 커밋 대상이 아니다. CORS와 policy는 실제 AWS 요청으로 검증하지 않았다.

### R05 브라우저/backend (읽기 전용 임시 worktree)

```powershell
uv run pytest -q tests/r05/test_browser_reader.py
uv run --with playwright==1.66.1 pytest -q
```

lock 기본 환경에서는 브라우저 패키지가 없어 해당 모듈 1개 skip. 임시 의존성 주입 전체 backend suite: `654 passed, 27 skipped, 2 warnings in 32.32s`. Headless Shell 설치 후 브라우저 모듈은 `16 passed in 25.74s`. Chrome channel 시험은 15 pass / 1 fail: 차단은 되었지만 Chrome의 관측 오류가 기대한 `ERR_PROXY_CONNECTION_FAILED` 대신 `ERR_BLOCKED_BY_CLIENT`였다. 즉 네트워크 차단 동작 자체와 테스트의 오류 문자열 기대가 다르다. 소스 변경이나 PR 수정은 하지 않았다.

### 문서/변경 범위

검증 실행 명령과 결과는 아래 검증 표에 기록한다. 원천 파일 SHA는 작업 시점 blob hash다.

| 입력 | SHA-1 blob |
|---|---|
| `docs/artifacts/tasks/TASK-075.json` | `deda5f846f1c2892a13c0f5dba7413150b4831fb` |
| `docs/design/api/IMPLEMENTATION-BASELINE.json` | `43410e9e35d812e4c1730c350b492e09a3d47a79` |
| `docs/design/api/IMPLEMENTATION-WORK-ALLOCATION.md` | `7dbf4032ec15eee9e4ff249325d7fa425a6a6c28` |
| `docs/design/api/FILE-TRANSFER-CONTRACT-V01.md` | `0d61ec4b7a261f20cdafe2e182b2b0934f07326e` |
| `infra/DEPLOYMENT-DESIGN.md` | `00e2f142143a9fdce0d1eeb11198271a0953c92a` |
| `infra/DEPLOYMENT-VERIFICATION.md` | `92691d7dae884a5c60d3f762c8b5e4010164de6c` |
| `infra/cell_data.py` | `bc845e0ba078b0be66fb08a97b1e93fa73f08899` |
| `infra/test_cell_data.py` | `8163fabd5a7abebdd941e08776dbf103dbc54b6b` |
| `infra/app.py` | `fc4d125e604d646fd7064c70a17b390da636d920` |
| `infra/pyproject.toml` | `e88c9028a62688410910f492961da09ed1425c3d` |

## 공식 문서

- CloudFront WebSocket: [Using WebSockets with CloudFront](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/distribution-working-with.websockets.html). WSS 지원 및 viewer 요청 전달 정책은 실제 배포에서 확인하지 않았다.
- Private origin: [CloudFront VPC origins](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html). 서울 지원 및 private subnet origin 전제 확인.
- Origin TLS: [HTTPS requests from CloudFront to a custom origin](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https-cloudfront-to-custom-origin.html).
- Google GIS: [Get a Google API client ID](https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid), [Authentication policy compliance](https://developers.google.com/identity/verification/authentication-policy-compliance), [OAuth verification](https://developers.google.com/identity/verification/authentication-verification).
- S3: [CORS configuration](https://docs.aws.amazon.com/AmazonS3/latest/userguide/ManageCorsUsing.html).
- 가격: [EC2 On-Demand](https://aws.amazon.com/ec2/pricing/on-demand/), [RDS for PostgreSQL](https://aws.amazon.com/rds/postgresql/pricing/), [VPC](https://aws.amazon.com/vpc/pricing/), [S3](https://aws.amazon.com/s3/pricing/), [CloudFront](https://aws.amazon.com/cloudfront/pricing/). 단가 조회일 2026-12-22.

## 남은 결정 / 승인

| 주제 | 결정 또는 승인 필요 사항 | 근거 |
|---|---|---|
| 도메인 | A CloudFront 제공 도메인에서 Google GIS 운영 브랜드/도메인 검증이 가능한지 도메인 소유자가 Google Console에서 확인. 안 되면 B 소유 도메인+ACM 선택 | AUTH-01; 설정 변경은 이번 범위 밖 |
| 비용 | `$150/월`에 포함할 AI, 전송, 백업, NAT 및 사용량 가정과 담당 예산 알림 권한 확인 | COST-01; CE/Budgets AccessDenied |
| egress/운영 | 외부 목적지 allowlist, DNS/IP/redirect/IMDS/QUIC 방어 방식과 Linux 네트워크 경계 승인 | NET-01, TEAM-05; PAC + GET/HEAD 검사만 로컬 테스트 |
| 내구성/복구 | 다중 Cell acceptance fencing, unknown readback, 파일 최종화/정리 및 외부 부작용 대조의 RPO/RTO/알림 기준 정하기 | FILE-01, REF-01, OPS-01 |
| 배포 게이트 | CD 생성/변경/rollback/해제와 실제 AWS/Google 검증은 이 문서에서 실행하지 않음. 명시적인 후속 실행 승인과 정리 절차 필요 | CD-01 |

이 표의 승인은 제품 정책을 새로 채택하지 않는다. 기존 설계와 미확인 항목을 다음 구현/PoC 단계로 넘긴다.

## 변경 검증

| 명령 | 결과 |
|---|---|
| `uv run --no-project python tools/project_docs.py --validate-only` | PASS — `Canonical sources and references validated; output equality not required.` |
| `uv run --no-project python tools/check_document_links.py` | FAIL — 기존 manifest가 `CURRENT.md`, tasks README, review README 및 TASK-076 참조 blob 변경을 보고. 현재 작업은 해당 생성 projection/manifest를 변경하지 않음. plain `python` launcher도 이 환경에서 `Python `만 출력하고 종료 1이어서 uv interpreter로 재시도함. |
| `git diff --check` | PASS — 출력 없음 |

CDK template 검사 파일은 임시 로컬 `infra/cdk-cell-test/`에 남아 있다. 이 경로는 untracked이며 커밋에서 제외한다. 변경 범위는 이 결과 문서 하나다.

