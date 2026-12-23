# V07 cost worksheet — Seoul

Status: planning estimate only. This is not an AWS quote, an account budget check, or provisioning approval. Rates are USD, 730 hours/month, On-Demand/Linux, single Region `ap-northeast-2`; tax and institution credits/allowances are excluded.

## Compute and fixed address baseline

| Item | Planning input | Calculation | Monthly USD | Evidence / limit |
|---|---:|---:|---:|---|
| EC2 runtime | `t3.medium`, $0.052/hr | 730 × 0.052 | 37.96 | Prior V07 rate snapshot. Current third-party mirror of AWS Price List shows $0.052/hr; confirm through account pricing tools before a paid run. |
| RDS PostgreSQL | `db.t4g.micro`, Single-AZ, $0.025/hr | 730 × 0.025 | 18.25 | Prior V07 rate snapshot. Public price-list mirrors checked 2026-12-22; storage, backup, I/O and engine options excluded. |
| Public IPv4/EIP | one in-use address, $0.005/hr | 730 × 0.005 | 3.65 | AWS VPC public IPv4 price. EIP replaces the runtime public IPv4 address; do not count both. |
| **Subtotal** | | | **59.86** | Compute, DB instance and one address only. |

The subtotal is not the full monthly bill. It excludes 30 GiB root gp3 EBS, 20 GiB RDS storage, backup overage, S3 versions/requests, ECR image storage, CloudFront requests/transfer, external egress, monitoring, AI model use, CPU surplus credits and tax. No Free Tier or education allowance is assumed.

## Monitoring and command charges

The candidate runtime creates one standard 60-second EC2 `StatusCheckFailed` alarm (two consecutive failed periods), with a required external SNS topic ARN. No email subscription or delivery test is included. Its Seoul alarm charge and SNS delivery charges remain a separate line until the AWS Price List/Calculator and institution account context are checked. The CloudWatch page's worked alarm rate is US East and must not be copied as Seoul pricing. [CloudWatch pricing](https://aws.amazon.com/cloudwatch/pricing/)

Systems Manager Run Command has no additional charge when used on EC2 nodes; associated data transfer and any other AWS services can still cost money. [AWS Run Command pricing note](https://docs.aws.amazon.com/systems-manager/latest/userguide/run-command.html)

## Bounded PoC arithmetic versus monthly product cost

| Scope | Inputs | Interpretation |
|---|---|---|
| Prior CloudFront origin PoC | 24h, 1,000 requests, 100 MB; prior estimate <$1 | Applies only to the short PoC's CloudFront traffic assumption. It does not include an always-on EC2/RDS cell. |
| Continuous V07 cell | $59.86/month baseline + omitted lines above | Cannot be certified ≤$150/month until transfer, storage, model, alarm, tax and account-level usage/credit inputs are confirmed. |

The V07 planning target of `$150/month` and `$120` with a 20% reserve remains a candidate, not an institution-confirmed allowance or hard AWS cap. The AWS console's actual account allocation/credit position is not available from this offline work.

## Source quality and reproduction

- Public IPv4 rate: AWS [VPC pricing](https://aws.amazon.com/vpc/pricing/), $0.005 per in-use public IPv4 address-hour; 730-hour calculation gives $3.65.
- EC2 `t3.medium` Seoul `$0.052/hr` and PostgreSQL `db.t4g.micro` Single-AZ Seoul `$0.025/hr` are consistent with public AWS Price List mirrors checked 2026-12-22 ([EC2 snapshot](https://comparecloudservices.com/providers/aws/services/amazon-ec2/pricing/t3-medium), [RDS snapshot](https://instances.usage.ai/aws/rds/region/ap-northeast-2)). AWS Price List API verification with the institution's current account could not run because this workstation had no AWS CLI credentials; no AWS resources were queried or changed.
- Current customer billing, free allowances, education credits and allocated budget require the account's billing/Cost Explorer evidence. Their absence is not evidence of zero cost.
