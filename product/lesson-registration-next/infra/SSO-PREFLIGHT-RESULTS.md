# TASK-075 AWS CloudFront 기본 도메인 Google SSO 사전 검증

조회일: 2026-12-22 UTC
작업 브랜치 시작 HEAD: `2d06552913131138ed1497b050585dbd685ceed3`
조회한 `origin/main`: `20fa422970d09ca40ee773d2ce573ba8ac91a376`

## 판정

**A안: UNKNOWN — 공식 정책상 시도할 수 있는 소유권 검증 경로는 확인했지만 실제 hostname에서 Google OAuth 등록·검증·로그인을 확인하지 못했다.**

CloudFront 기본 hostname은 `https://<distribution>.cloudfront.net` 형식이고 AWS 기본 CloudFront 인증서로 HTTPS를 제공할 수 있다. Public Suffix List에는 `cloudfront.net`이 private suffix로 등록되어 있다. 따라서 예시 hostname의 Google 검증 대상 “top private domain”은 `cloudfront.net` 자체라기보다 배포별 `<distribution>.cloudfront.net`이 될 것으로 해석된다. Google Search Console은 DNS 제어가 없는 경우에도 URL-prefix property에 HTML 파일 또는 태그로 사이트 소유권을 확인할 수 있다. 이 조합은 A안이 기술적으로 성립할 수 있는 경로를 제공한다.

Google 공식 문서는 `cloudfront.net`의 기본 hostname에 대한 OAuth Authorized domains UI 승인이나 실제 브랜드 검증 성공을 보장하지 않는다. 현재 AWS 조회에서 사용할 distribution hostname을 얻지 못했고 Google Cloud Console에서 서비스 소유 프로젝트·OAuth client도 확인되지 않아, Google의 도메인 승인과 production 사용을 확정할 수 없다. 그러므로 PASS나 FAIL로 올리지 않는다.

## 증거

| ID | 질문 / 명령 또는 관측 | 근거 | 상태 | 영향 및 다음 조치 |
|---|---|---|---|---|
| SYNC-01 | `git fetch origin --prune`; `git switch r01/implementation-20261221`; `git pull --ff-only`; `git status --short` | 원격 브랜치가 로컬보다 1 commit 앞서 있어 fast-forward 완료. 시작 HEAD `2d065529`; main `20fa4229` | PASS | main은 병합하지 않음 |
| AWS-01 | `aws sts get-caller-identity --profile iam-review`; `aws configure get region --profile iam-review` | STS 읽기 성공, IAM user 세션, 기본 리전 `ap-northeast-2`. principal/account 식별자는 커밋에 기록하지 않음 | PASS | 인증 세션이 만료되면 AWS CLI 재인증 필요 |
| AWS-02 | `aws cloudfront list-distributions --profile iam-review --region us-east-1 --no-cli-pager --query 'DistributionList.Quantity' --output text` 및 동일 명령의 JSON 출력 | query 결과 `None`, JSON 출력은 빈 값. 확인 가능한 배포 hostname을 받지 못함 | UNKNOWN | 0개라고 단정하지 않음. 적절한 권한과 정상 응답을 확인해 실제 distribution hostname을 얻어야 함 |
| GCP-01 | Google Cloud Console의 OAuth credentials 및 Google Auth Platform overview를 읽기 전용 확인 | 현재 선택된 Console 프로젝트에는 OAuth 플랫폼 “아직 구성되지 않음”, OAuth 2.0 client 목록은 비어 있음. 이 프로젝트가 chaja-you의 정식 SSO 프로젝트인지 연결 근거가 없어 프로젝트 ID/개인정보는 기록하지 않음 | UNKNOWN | 현재 보이는 프로젝트 상태는 사용 대상 프로젝트 상태를 증명하지 않음. 올바른 프로젝트 선택/접근 확인 필요 |
| GCP-02 | Google GIS client setup, OAuth brand verification, Search Console ownership 공식 문서 검토 | Web OAuth client는 HTTPS JS origin에 scheme+FQDN을 등록하며 path는 포함하지 않음. OAuth의 관련 domain은 top private domain이어야 하고 Search Console owner 확인 필요. HTML file/tag 방식은 URL-prefix property에서 가능 | PASS (정책 해석) | 실제 OAuth authorized-domain 필드가 해당 CloudFront hostname을 받아들이는지 및 브랜드 검증 결과는 아직 PoC 필요 |
| GCP-03 | Google production OAuth 정책 검토 | `openid`, `email`, `profile` 기본 정보만 쓰는 Sign in with Google이라도 production에서 브랜드 표시를 위해 brand verification 제출이 요구됨. Production home page는 공개 접근 가능하고 앱 설명 및 개인정보 처리방침 링크를 포함하며 검증된 소유 도메인에 있어야 함 | PASS (정책) | test login 성공만으로 production 승인으로 간주할 수 없음. Workspace 내부 전용 예외는 제품 이용 범위와 조직 소유 조건이 확인되지 않아 적용하지 않음 |
| AUTH-01 | backend/frontend 파일과 테스트 확인 | contract port는 Google ID token adapter가 signature/audience/issuer/expiry를 확인한다고 명시. 테스트는 FakeGoogle 사용. `app/main.py`는 `app.adapters.google.GoogleIdTokenVerifier`를 import하지만 현재 branch/main tree에 구현 파일이 없음. frontend는 `Environment probe` 화면이며 GIS script/client 설정이 없음 | FAIL (구현 근거 부재) | 현재 checkout에는 실제 end-to-end SSO를 실행할 수 있는 구현이 없다. 배포 hostname PoC 전에 verifier 및 GIS frontend 연결이 필요하다. 이것은 CloudFront 도메인 자체 불가 판정은 아님 |
| AWS-TLS-01 | CloudFront 기본 도메인/HTTPS 공식 문서 검토 | 기본 hostname은 distribution 생성 시 AWS가 배정. 기본 `*.cloudfront.net` certificate를 선택해 viewer HTTPS에 사용할 수 있음 | PASS (문서) | 실제 distribution 설정과 policy는 없음. AWS 자원은 생성/변경하지 않음 |

### Console 범위

Console 조회는 로그인된 브라우저의 현재 선택 프로젝트만 대상으로 했다. OAuth client를 만들거나 설정을 바꾸지 않았고, 도메인을 등록/검증하지 않았으며, Google login도 수행하지 않았다. 현재 선택 프로젝트와 제품의 정식 OAuth 프로젝트 간 연결이 확인되지 않아 “Google Console에서 기존 client가 없다”고 일반화하지 않는다.

### 사용자 후속 설정 및 추가 관측 (2026-12-22)

사용자가 PoC 전용 Google Cloud project를 만들고 OAuth 동의 화면 준비를 완료했다고 보고했다. 열린 Console의 IAM 설정 화면에서 선택된 project ID는 `chaja-you-sso-preflight`로 확인했다. 프로젝트 번호 및 계정 식별자는 기록하지 않는다. 다만 현재 화면이 IAM 설정 화면이었으므로 OAuth 동의 화면 저장 상태, publishing status, test users, OAuth client 목록은 이번 추가 확인으로 검증되지 않았다. 별도 test Web OAuth client는 아직 확인/생성하지 않았고 Google 설정을 변경하지 않았다.

AWS CloudFront 배포 생성 Console은 현재 계정에서 Free 정액 플랜 `$0/month` 카드를 표시했다. 플랜 선택 버튼 입력이 반영되어 다음 단계로 진행되는 것을 확인하지 못했고, Distribution은 생성하지 않았다. AWS CLI `sts get-caller-identity --profile iam-review`는 성공했으나 식별자는 공개하지 않는다. 이어 실행한 `aws cloudfront list-distributions --profile iam-review --region us-east-1 --no-cli-pager --output json`은 exit code 0이지만 stdout이 비어 있어 distribution 개수나 hostname을 판정하는 증거로 사용할 수 없다. 따라서 기존 AWS-02의 UNKNOWN 상태를 유지한다.

이 환경에서 실행된 `py -3.12`에는 `boto3` 모듈이 없어 Python SDK 재조회는 수행하지 못했다. AWS 자원 생성/변경/삭제, Free 플랜 구독/연결, Google OAuth 설정 변경, Google login은 아직 수행하지 않았다.

### CLI 가능 범위 추가 점검 (2026-12-22)

| 확인 | 명령 / 관측 | 결과 및 한계 |
|---|---|---|
| AWS 인증 | `aws sts get-caller-identity --profile iam-review --output json` | STS 인증 성공. 사용자/계정 식별자는 저장하지 않음 |
| CloudFront 현재 자원 | `aws cloudfront list-distributions --profile iam-review --region us-east-1 --no-cli-pager --output json --debug` | API HTTP 200, `<Quantity>0</Quantity>`, `IsTruncated=false`. 기존 CloudFront distribution 0개를 확인 |
| AWS 정책 시뮬레이션 | `aws iam simulate-principal-policy --profile iam-review --policy-source-arn <현재 caller ARN> --action-names s3:CreateBucket s3:PutBucketPublicAccessBlock s3:PutBucketPolicy s3:PutObject s3:DeleteBucket cloudfront:CreateDistribution cloudfront:CreateOriginAccessControl cloudfront:GetDistribution cloudfront:DeleteDistribution` | 모든 요청 action이 `allowed`로 평가됨. 이는 IAM simulator 결과이며 실제 create/delete 호출은 하지 않았다. 조직 SCP·외부 정책 조건과 리소스별 요청 조건을 포함한 실제 실행 성공을 보증하지 않음 |
| Google Cloud CLI | `Get-Command gcloud`; 공식 winget package 확인 및 `winget install --id Google.CloudSDK --exact --source winget --scope user ...` | 시작 시 gcloud가 없었음. winget에는 Google LLC 공식 Cloud SDK 패키지(596.0.1, Google download URL)가 있으나 사용자 범위 installer가 없어 실패. 기본 범위 설치는 관리자 권한 요청 단계에 멈췄고 사용자에게 UAC 창이 보이지 않아 중단함. gcloud 인증/프로젝트/API 상태는 조회하지 않음 |

해당 시점의 점검에서 AWS PoC 필수 권한은 정책 시뮬레이션상 허용이고 기존 CloudFront는 0개였지만, AWS 리소스는 생성하지 않았다. Google Cloud CLI는 아래 후속 준비 단계에서 사용자 권한으로 설치·인증했다. Google Auth Platform Web client 및 authorized origin 설정은 변경하지 않았다.

### Google CLI 준비 후 추가 검증 (2026-12-22)

사용자가 CLI 로그인에 명시 동의한 뒤 Google Cloud CLI 596.0.1 공식 Windows archive를 Google 배포 host에서 내려받아 사용자 프로필 아래 `Google\CloudCLI`에 설치했다. 관리자 권한은 사용하지 않았다. 다운로드 archive 크기 107,482,583 bytes. `gcloud auth login` 성공 후 인증 계정은 활성 상태이며 기본 프로젝트를 `chaja-you-sso-preflight`로 설정했다. 계정 이메일은 기록하지 않는다.

| 명령 | 결과 | 해석 |
|---|---|---|
| `gcloud projects describe chaja-you-sso-preflight --format='yaml(projectId,name,lifecycleState)'` | 프로젝트 ACTIVE | 현재 인증 계정으로 프로젝트 조회 가능 |
| `gcloud services list --enabled --project=chaja-you-sso-preflight --format='value(config.name)'` 후 OAuth/identity/IAP/IAM 키워드 필터 | 일치하는 API 이름 없음 | OAuth consent/client 상태를 판정하지 않음 |
| `gcloud iam oauth-clients list --location=global --project=chaja-you-sso-preflight --format='json(name,displayName,clientType,disabled)'` | `[]` | 이 IAM OAuth Clients API에는 client가 없음. GIS용 Google Auth Platform Web OAuth client inventory와 동일하다고 간주하지 않음 |
| `gcloud iam oauth-clients create --help` | client type은 `confidential-client`, `public-client`; redirect URI/scopes 옵션 | GIS Web client의 Authorized JavaScript origins 필드를 설정하는 인터페이스가 아님. 이 명령으로 Web client를 만들지 않음 |

Google Auth Platform의 소비자용 Web OAuth client와 Authorized JavaScript origins는 [GIS Web client 공식 설정 문서](https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid) 흐름과 Google Auth Platform Console에서 확인할 대상이다. `gcloud iam oauth-clients`는 [IAM OAuth Clients 관리 명령](https://docs.cloud.google.com/sdk/gcloud/reference/iam/oauth-clients)이며 위 help 결과상 GIS Web origin 설정 용도와 맞지 않는다. 실제 CloudFront hostname이 아직 없으므로 해당 origin/domain은 입력하지 않았다. 실제 Web client 생성이나 OAuth 설정 수정은 하지 않았다.

### Free 플랜 연결 요구사항 추가 확인 (2026-12-22)

`aws pricing-plan-manager list-subscriptions --profile iam-review --output json`은 빈 구독 목록을 반환했고, `aws wafv2 list-web-acls --profile iam-review --scope CLOUDFRONT --region us-east-1`도 빈 목록을 반환했다. 정책 시뮬레이터는 `wafv2:CreateWebACL`, `wafv2:AssociateWebACL`, `wafv2:GetWebACL` 및 CloudFront 배포 작업을 `allowed`로 평가했다.

AWS PricingPlanManager CLI 문서의 `create-subscription` 입력 조건은 CloudFront 플랜에 정확히 CloudFront distribution 하나와 WAF Web ACL 하나가 필요하다고 명시한다([CLI reference](https://docs.aws.amazon.com/cli/latest/reference/pricing-plan-manager/create-subscription.html), [flat-rate plan guide](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/flat-rate-pricing-plan.html)). 기존 PoC 범위는 WAF를 생성하지 않는 것으로 정했으므로, Free 플랜 연결을 위해 새 Web ACL을 추가할지는 사용자 판단을 요청했다. ACL 생성, 구독, 자원 생성은 아직 실행하지 않았다.

### 기존 인증 계약

`app/ports/google_proof.py`는 verifier가 Google ID token signature, audience, issuer, expiry를 확인하고 VALID일 때만 `sub`를 반환한다고 계약한다. `IdentityService.login()`은 해당 verifier를 `GOOGLE_CLIENT_ID`에 묶어 실행한 뒤 내부 계정 매핑과 자체 세션을 발급한다. `SessionCodec`은 서비스 issuer/audience 및 expiry를 확인한다. 현재 실제 verifier adapter와 GIS frontend는 이 branch 및 조회한 main에 없다. 따라서 URL origin 호환성을 실제 기존 SSO 구현으로 증명할 수 없다.

## 공식 문서 근거

- [Google GIS client ID와 Authorized JavaScript origins](https://developers.google.com/identity/gsi/web/guides/get-google-api-clientid): Web client 설정에 HTTPS scheme와 FQDN만 사용. Client ID는 GIS와 backend ID token 검증에 필요.
- [Google OAuth brand verification](https://developers.google.com/identity/verification/authentication-verification): consent screen 및 client에 연결된 domain의 top private domain을 Search Console에서 검증해야 함.
- [Google OAuth production policy](https://developers.google.com/identity/verification/authentication-policy-compliance): authentication-only Sign in with Google도 production brand verification 제출 필요. production home page는 공개되어야 하고 verified owned domain에 있어야 함.
- [Google Search Console site ownership](https://support.google.com/webmasters/answer/9008080?hl=en): HTML file/tag 방식은 URL-prefix property에서 가능하며 비로그인 공개 경로에 verification proof를 제공해야 함.
- [Public Suffix List](https://publicsuffix.org/list/public_suffix_list.dat): 최신 파일 version `2026-12-18_13-31-53_UTC`; Amazon CloudFront private domains 구역에 `cloudfront.net` 항목이 있음. 이에 따라 distribution별 hostname을 top private domain 후보로 해석했으나 Google Cloud Console 실승인을 대체하지 않음.
- [AWS CloudFront URL](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/LinkFormat.html), [기본 certificate와 distribution settings](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/DownloadDistValuesGeneral.html), [viewer HTTPS](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/using-https-viewers-to-cloudfront.html): 배정 hostname과 기본 `*.cloudfront.net` certificate 기반 HTTPS 설명.
- [AWS CloudFront pricing](https://aws.amazon.com/cloudfront/pricing/), [AWS S3 pricing](https://aws.amazon.com/s3/pricing/): Free plan published allowances 및 S3 가격 구성요소. 계정의 plan 적용 여부는 확인하지 않음.

## A안 최소 PoC 계획

아래 PoC는 **실행하지 않았다.** SSO-PREFLIGHT-HANDOFF의 AWS/Google 설정 변경 금지에 따라 별도 승인 전에는 생성·등록·로그인하지 않는다.

### 제안 실행 범위

| 환경 | 임시 자원/변경 | 수량 및 상한 |
|---|---|---|
| AWS | private S3 Standard bucket; public access block; 한 개 OAC; 한 개 CloudFront standard distribution; bucket policy가 해당 OAC의 읽기만 허용; CloudFront default hostname/default certificate | 각각 1개. VPC/EC2/RDS/ALB/EIP/Route 53/ACM/WAF는 생성하지 않음 |
| 정적 파일 | 공개 `index.html`, `privacy.html`, `terms.html`와 Search Console verification HTML file | 4개 이하, 합계 1GB 이하. 실사용자/서비스 데이터는 넣지 않음 |
| Google | 사용자가 지정한 test Google Cloud project에 test-only Web OAuth client 1개; Authorized domain 1개; JS origin 1개; Search Console URL-prefix property 1개와 ownership proof | 기존 production client/settings는 그대로 둠. project가 지정되지 않으면 시작하지 않음 |
| 사용량 | 요청 최대 1,000회, CloudFront egress 최대 100MB, object 저장 최대 1GB; 관측 시간 최대 24시간 | 한도를 넘기기 전에 중단하고 사용량/요금 재확인 |

AWS 공식 가격 페이지가 현재 CloudFront Free plan을 `$0/month`, 월 1M requests/100GB transfer/5GB S3 Standard credit으로 게시한다. 이 계정의 plan 적용 여부는 확인하지 못했다. Free plan을 사용할 수 있고 선택한 것이 확인되지 않으면 AWS 변경을 진행하지 않는다. S3 API 요청 비용 등 잔여 charge를 포함한 Pricing Calculator 견적이 `$1`을 넘으면 시작 전 재승인 요청한다. `$1`은 견적 중단 기준이며 실시간 hard spending cap은 아니다.

1단계는 **domain-only**다: AWS hostname을 준비하고, Search Console HTML file ownership과 OAuth Authorized domain / HTTPS JS origin 입력 가능 여부까지만 확인한다. 이 단계에서는 Google 사용자 로그인을 실행하지 않고 identity token을 전송하지 않는다. 어느 입력 단계에서든 `cloudfront.net` 도메인 또는 검증이 거부되면 설정을 더 바꾸지 말고 FAIL 근거를 기록한다.

2단계 login test는 별도 후속 게이트다. 현재 backend verifier adapter가 없어 이 코드 상태로는 “기존 verifier로 실제 token 검증” 완료 기준을 충족할 수 없다. Adapter 및 GIS frontend 구현이 검증된 뒤, 사용자가 test account와 token 처리 destination에 동의하고 별도 승인한 경우에만 실행한다. Production client에는 변경을 가하지 않는다.

| 단계 | 실행 내용 / 합격 기준 |
|---|---|
| 준비 | 사용자 또는 owner가 정식 Google Cloud project와 Console/Search Console 권한(프로젝트 연결 계정의 Search Console owner)을 지정. 기존 production OAuth client는 사용/변경하지 않고 별도 test project 또는 test Web client 사용 계획을 승인 |
| 최소 AWS 리소스 | private S3 bucket + CloudFront OAC + 단일 standard distribution만 계획. EC2/RDS, 사용자 데이터, 외부 플랫폼은 불필요. 공개 정적 homepage, privacy page, 짧은 테스트 GIS 페이지 및 Google Search Console verification 파일만 제공. Distribution의 기본 hostname 및 AWS 기본 HTTPS certificate 사용 |
| 소유권/도메인 | 생성된 실제 `https://<distribution>.cloudfront.net/`을 URL-prefix property로 Search Console에 추가하고 HTML file 또는 meta-tag ownership proof를 배포. 해당 hostname이 Google OAuth Authorized domains 입력 및 Brand verification domain review에서 받아들여지고 Search Console owner로 인정되는지 확인 |
| GIS/Web client | 별도 test Web client의 Authorized JavaScript origin에 `https://<distribution>.cloudfront.net`을 정확히 추가(경로 없음). GIS client ID를 페이지에 주입. callback/CSRF 및 기존 contract를 연결 |
| token 검증 | 실제 backend verifier가 구현된 후 Google이 서명한 ID token을 메모리 내에서 기존 verifier로 검증. 정당 token의 `aud/iss/exp/signature` 통과와 잘못된 audience/만료/서명 거부 확인. token/credential은 로그·파일·커밋에 저장하지 않음 |
| test/production 구분 | test user 로그인 성공은 A안 기술 PoC의 부분 성공으로만 판정. Production은 Google brand verification, public homepage/privacy, target audience/publishing status, approved origin과 실제 project ownership가 별도 확인되어야 함 |
| 삭제 및 검증 | test distribution disable 후 배포 완료 대기 후 삭제, OAC 및 bucket 정리, versioned bucket의 모든 object versions/delete markers 제거, Search Console test property/verification proof 제거(필요 시), OAuth test client/project 정리. AWS/GCP 잔여 리소스·비용을 read-only로 재조회 |

비용 참고: AWS의 현재 공식 CloudFront flat-rate 표는 Free plan `$0/month`, 최대 월 1M requests, 100GB data transfer, 5GB S3 Standard storage credit을 표기한다. 이 계정에서 Free plan 사용 가능/적용 상태를 확인하지 않았으므로 이를 확정 견적 또는 계정 비용 상한으로 보지 않는다. 조건을 충족해 선택할 수 있다면 1 distribution, 요청 1,000회 이하, data transfer 100MB 이하, 정적 객체 1GB 이하로 PoC를 제한해 Free allowance 안에 두는 계획이 가능하다. 해당 plan을 쓸 수 없으면 정확한 AWS Pricing Calculator 견적과 예산 상한을 승인 전에 작성한다. PoC 생성·도메인 설정·OAuth client 설정·사용자 로그인 전 별도 승인 필요.

### 확인한 코드 blob

| 파일 | blob SHA-1 |
|---|---|
| `infra/SSO-PREFLIGHT-HANDOFF.md` | `2683af5e44c038ab9c74ecf767c601bb2ca0b83b` |
| `backend/app/ports/google_proof.py` | `5778419dd6f82649f6ab43565a9033b026bb79dc` |
| `backend/app/services/identity/service.py` | `54611dffe3d604e4343a947a9e1cd678f9fb906b` |
| `backend/app/services/identity/session.py` | `f4588c586df3d99cd416002fef827b598dabf5ae` |
| `backend/app/main.py` | `bcf24e380f86fb1da4976d23d8a9aec1b409a528` |
| `frontend/src/main.js` | `1296e01772a349bd8c0c7ff448a8e3f743178675` |

## 결정이 필요한 사항

| 항목 | 필요한 입력 |
|---|---|
| Google project | 정식 SSO용 Google Cloud project의 Console 접근 경로와 해당 프로젝트를 관리하는 owner 지정. 현재 Console에서 본 미구성 프로젝트가 정식 project인지 확인 |
| A안 PoC | 별도 test OAuth client/project와 CloudFront/S3 최소 PoC 생성·설정 변경을 다음 단계에서 승인할지 결정 |
| A/B 선택 기준 | A hostname에서 Search Console ownership 또는 Google Authorized domain/brand review가 실패하면 B 소유 도메인을 사용할지 결정. 성공 전 A를 운영 주소로 확정하지 않음 |
| 인증 구현 | 현재 빠진 Google verifier adapter 및 GIS frontend 작업이 완료된 뒤 PoC할지, 작업 owner와 기존 계약 검증 계획 지정 |

## 금지 범위 준수

AWS에서는 STS 및 CloudFront list만 읽었다. Google Console은 조회만 했다. AWS 리소스 생성/변경/삭제, Google OAuth 설정 변경, token 발급, Google login, 외부 플랫폼 접속/쓰기, main 병합, 팀원 코드 수정은 수행하지 않았다.

### 실행 PoC 후속 기록 (2026-12-22)

이 기록은 위 계획 시점 이후 사용자가 승인한 변경 범위(정액제·WAF 제외, 종량제 CloudFront, S3 + OAC + CloudFront, 24시간/1,000 요청/100MB)를 실행한 결과다. 이전의 “AWS 변경 금지” 및 Free 정액제 전제는 이 후속 범위에 적용하지 않는다.

| ID | 실제 실행/관측 | 결과 | 판정 |
|---|---|---|---|
| AWS-POC-01 | `aws cloudfront create-distribution` 및 S3 API로 ap-northeast-2 private S3, CloudFront OAC, 단일 PAYG 배포 생성. S3 Block Public Access 4개 설정 true, SSE-S3 기본 암호화, 버킷 읽기는 해당 배포 OAC에만 허용 | 완료. WAF 미연결, flat-rate plan 미선택 | PASS |
| AWS-POC-02 | 실제 `https://<임시 CloudFront hostname>/`, `/privacy.html`, `/terms.html` GET 및 응답 본문 제목 확인 | 각 200, 응답 크기 485/461/429 bytes. HTTPS 기본 인증서 및 S3 OAC 읽기 성공 | PASS |
| AWS-POC-03 | `aws cloudfront get-distribution-config`에서 `WebACLId` 빈 값, 배포 설정 확인. S3 public access block 조회 | Web ACL 없음. S3 public ACL/policy 모두 차단 | PASS |
| COST-01 | 24시간, 최대 1,000 HTTPS 요청, 100MB CloudFront egress 가정. PAYG CloudFront 무료 사용량 1TB 및 10M request/month 이내. S3 보수 상한 1GB를 24h 보관, 4 PUT + 1,000 GET 가정 | CloudFront `$0`; S3 약 `$0.00083` 저장 + `$0.00042` 요청 = 약 `$0.0013` (세금/환율/계정별 크레딧 및 이미 소비한 월간 무료량 제외). 따라서 가정 내 예상은 `$1` 이하 | PASS (estimate) |
| COST-02 | 현재 IAM 세션으로 AWS credits/Cost Explorer 조회 권한 확인 | 크레딧 잔액과 계정의 기존 월간 무료량 소비량은 읽을 수 없음 | UNKNOWN |
| GCP-POC-01 | Google Auth Platform에서 테스트 상태 Web application OAuth client를 만들고 JavaScript origin에 임시 CloudFront HTTPS origin을 입력 | 클라이언트 생성 성공. origin 값이 유효하다고 처리되어 저장됨. 테스트 사용자 제한 상태이며 Google 로그인/토큰 사용은 안 함 | PASS (origin config only) |
| GCP-POC-02 | OAuth Branding의 Authorized domains에 동일한 임시 CloudFront hostname 입력 후 저장 | Console이 필드를 저장함. 저장 수락은 Search Console 소유권 검증 또는 production brand verification 성공을 의미하지 않음 | PASS (field save only) |
| GCP-POC-03 | Search Console URL-prefix property 생성 후 제공된 HTML proof 파일을 S3에 원래 파일명으로 올리고 CloudFront HTTPS에서 제공, Search Console의 확인 실행 | 첫 시도는 로컬 임시 이름으로 올려 `사이트를 찾을 수 없음` 실패. Google 제공 파일명으로 다시 업로드한 후 `소유권이 확인됨` 성공 | PASS |
| GCP-POC-04 | 임시 HTTPS page에 GIS Sign in with Google 연결, 사용자 동의 후 credential을 메모리에서 검증 | Google 서명, `aud`, `iss`, `exp` 검증 성공. 페이지는 identity claim/JWT를 표시하거나 저장하지 않음 | PASS (browser PoC) |

PAYG 비용 비교는 [AWS CloudFront PAYG 가격 및 무료량](https://aws.amazon.com/cloudfront/faqs/)과 [S3 가격](https://aws.amazon.com/s3/pricing/) 기준이다. CloudFront의 S3 origin→CloudFront 데이터 전송은 AWS origin에 대해 무료다. 이 계산은 계정의 월간 무료량을 다른 사용량이 이미 소진했을 때의 보수 추정으로, 실제 청구액이나 hard cap을 보장하지 않는다. IAM 정책상 Billing/Cost Explorer 크레딧 확인은 명시 거부되어 계정의 교육기관 할당 예산 잔액을 대조하지 못했다.

이번 재검증은 새 CloudFront hostname으로 OAuth test client's JavaScript origin과 Branding Authorized domain을 갱신했고, Search Console이 HTML file 방식으로 소유권 확인 성공을 표시했다. 이어 GIS에서 실제 Google 계정 동의를 받아 ID token을 메모리에서 Google JWKS로 검증했다. 서명과 `aud`/`iss`/`exp` 확인에 성공했다. 이는 domain + Google credential 발급/검증 단계의 A안 경로를 실증한다. 단, 이 임시 검증은 브라우저 PoC이며 제품 backend 세션을 만들지 않는다. 제품 backend adapter와 세션 연동, 프로덕션 publishing/brand verification은 미검증이므로 실서비스 SSO readiness는 미판정이다.

두 번째 실행에서 HTTPS root와 소유권 파일 각각 200 응답을 확인했고, S3 public access block 4개 true, CloudFront `WebACLId` 빈 값, S3 origin OAC 연결을 확인했다. 요청 수는 1,000 이하, 파일 전송량은 100MB 이하이고 HTML proof 파일은 53 bytes였다. PoC 기간은 24시간 이내였다.

PoC 종료 후 CloudFront 배포를 비활성화하고 삭제했다. AWS CLI 재조회에서 해당 배포와 OAC가 목록에 없고, S3 bucket `head-bucket`이 실패해 세 자원 모두 제거된 것을 확인했다. S3 임시 객체도 bucket 삭제와 함께 제거됐다. Google Cloud Console에서 OAuth 테스트 클라이언트를 삭제해 자격 증명을 폐기했고, Branding의 임시 승인 도메인을 제거한 뒤 저장했다. OAuth client 목록에는 클라이언트가 없고 승인된 도메인 목록은 비어 있다. Search Console 속성도 제거되어 속성 추가 시작 화면으로 돌아온 것을 확인했다. 따라서 이번 PoC의 AWS 및 Google 임시 자원 정리를 완료했다.
