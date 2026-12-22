# V07 offline deployment candidate

This file records R01-owned deployment infrastructure candidates. Synthesis and tests are offline; they do not create AWS resources or establish that deployment is authorized.

## Current candidate slices

- `CellData` defines the existing private VPC, RDS and materials bucket. Its bootstrap mode omits CORS. A later configuration pass must set one exact HTTPS CloudFront viewer origin.
- `ReleaseIdentity` separates the immutable image publisher from the Cell app deploy role. The publisher can push only to its ECR repository and cannot send SSM commands. The deploy role can invoke only `ChajaYou-Cell01-Deploy` against instances tagged `Cell=cell-01`; it cannot publish images, pass roles or read parameters. The CDK role policy remains a candidate until IAM simulation and actual SSM resource-condition behavior are checked in an approved sandbox.
- `CellIngress` is an optional offline synthesis (`SYNTH_INGRESS=1`). It defines a private versioned static bucket with OAC, default GET/HEAD static delivery, and 14 HTTPS-only dynamic paths with caching disabled, including `/viewer/*` and `/ready`. CloudFront uses HTTPS-only to the configured Caddy origin and replaces the origin secret header. It has no custom viewer domain, WAF, or distribution-wide SPA error rewrite.
- `CellRuntime` is an optional offline synthesis (`SYNTH_RUNTIME=1`). It defines a parameterised x86 `t3.medium`, encrypted 30 GiB gp3 root volume, EIP, IMDSv2 required / hop limit 1, CloudFront managed prefix-list HTTPS ingress, public HTTP only for ACME challenge/redirect, and PostgreSQL egress to the supplied DB security group. Boot installs the Caddy secret loader and systemd units, fetches a digest-pinned Caddy image from the supplied exact ECR repository, derives the `sslip.io` origin from the EIP, and retrieves the SSM SecureString using the instance role. The secret value is not put in user data, process arguments, or command output; the container receives it from a root-controlled `--env-file` path.
- `CellRuntime` is not an approved or proven launch template. Its AMI package assumptions, generated user data on the chosen AL2023 AMI, ECR login/pull, ACME issue/renewal, SSM retrieval, prefix-list ID and Caddy startup require a sandbox integration run. Its role still attaches `AmazonSSMManagedInstanceCore`, so exact SSM channel permissions are not yet implemented. ECR image pulls are repository-scoped except the service-required `ecr:GetAuthorizationToken` action on `*`. The product API container and health readiness are not installed by this stack.

## Secret and configuration boundary

The origin secret is a CloudFormation `NoEcho` input in the ingress candidate so its value is not committed in the template. This does not make the deployed CloudFront configuration non-sensitive: principals allowed to read or update the distribution can access the configured custom header, so production IAM must restrict those operations and protect change sets and logs. AWS documents that `ssm-secure` dynamic references are supported only for listed resource properties; `AWS::CloudFront::Distribution` is not on that list. A custom resource workaround is not adopted because secure references are also unsupported for custom resources. The secret is not embedded into EC2 user data, SSM Run Command parameters, test logs, or this repository.

The static bucket and CloudFront distribution are separate from the materials bucket. The static website bucket is retained by default. A separate data-stack configuration with the final CloudFront domain is needed to enable exact-origin materials CORS, avoiding a cross-stack cycle.

## Remaining gates

- Validate the EC2 runtime candidate's actual boot path and replace the broad managed SSM instance policy with the exact reviewed action set; integrate the API/Viewer runtime only after owners provide pinned product images and health contracts.
- Finish a deployable CloudFormation execution-role policy from every synthesized stack, the fixed-version SSM document, a release manifest/digest verifier, drain/readiness/rollback behavior, and negative policy tests. The current deployment role does not yet grant infrastructure mutation.
- Check that GitHub Environment branch restrictions, required reviewers, OIDC trust and repository/environment variables match the candidate roles. These settings are outside the repository and have not been inspected.
- Build owner-provided R05 remote-browser/profile/viewer runtime into the isolated host network boundary; R01 owns the infrastructure boundary, not the browser adapter implementation.
- Add production monitoring and independent alert delivery after an alert recipient and pricing are decided. Local Prometheus/Grafana is not production alert evidence.
- Complete the Seoul low/base/high cost worksheet with current rates and bounded traffic/model assumptions before any AWS resource approval.
- Integrate and test the R03/R04/R05 implementation before deploying a product candidate or claiming the public user flow.

## Candidate secret delivery limitation

CloudFormation cannot provide the SSM SecureString directly to a CloudFront distribution property through an `ssm-secure` dynamic reference. The `NoEcho` parameter keeps the literal value out of the synthesized template, but deployment automation still needs a protected value source and restricted CloudFront read path. That operational path is a release gate; the local loader only covers EC2 host retrieval and does not solve CloudFront header provisioning or rotation.
