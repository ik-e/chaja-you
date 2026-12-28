"""Candidate image-publishing boundary. Offline synth; not deployment approval."""

import re

from aws_cdk import CfnOutput, Fn, RemovalPolicy, Stack
from aws_cdk import aws_ecr as ecr
from aws_cdk import aws_iam as iam
from constructs import Construct


class ReleaseIdentityStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        create_provider: bool = False,
        provider_arn: str | None = None,
        **kwargs,
    ):
        super().__init__(scope, construct_id, **kwargs)
        if create_provider == bool(provider_arn):
            raise ValueError("select exactly one OIDC provider mode")
        if provider_arn and not re.fullmatch(
            r"arn:(?:aws|aws-us-gov|aws-cn):iam::\d{12}:oidc-provider/token\.actions\.githubusercontent\.com",
            provider_arn,
        ):
            raise ValueError("GitHub OIDC provider ARN required")
        self.repository = ecr.Repository(
            self,
            "Images",
            repository_name="chaja-you-dev",
            image_tag_mutability=ecr.TagMutability.IMMUTABLE,
            image_scan_on_push=True,
            removal_policy=RemovalPolicy.RETAIN,
            encryption=ecr.RepositoryEncryption.AES_256,
        )
        if create_provider:
            self.provider = iam.OidcProviderNative(
                self,
                "GitHubOidc",
                url="https://token.actions.githubusercontent.com",
                client_ids=["sts.amazonaws.com"],
            )
            self.provider.apply_removal_policy(RemovalPolicy.RETAIN)
        else:
            self.provider = iam.OpenIdConnectProvider.from_open_id_connect_provider_arn(
                self, "GitHubOidcImported", provider_arn
            )
        assets_bucket_arn = Fn.import_value("DevCell01Ingress-WebAssetsBucketArn")
        distribution_arn = Fn.import_value("DevCell01Ingress-DistributionArn")
        self.publisher = iam.Role(
            self,
            "ImagePublisher",
            assumed_by=iam.OpenIdConnectPrincipal(
                self.provider,
                conditions={
                    "StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                        "token.actions.githubusercontent.com:sub": "repo:ik-e@76809136/chaja-you@1452829479:environment:dev-image-publish",
                    }
                },
            ),
            description="Publish immutable Cell images; no infrastructure or runtime deployment access.",
        )
        self.publisher.add_to_policy(
            iam.PolicyStatement(actions=["ecr:GetAuthorizationToken"], resources=["*"])
        )
        self.publisher.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "ecr:DescribeImages",
                    "ecr:BatchCheckLayerAvailability",
                    "ecr:BatchGetImage",
                    "ecr:InitiateLayerUpload",
                    "ecr:UploadLayerPart",
                    "ecr:CompleteLayerUpload",
                    "ecr:PutImage",
                ],
                resources=[self.repository.repository_arn],
            )
        )
        # Development deployment is a separate OIDC environment and cannot
        # publish images, pass roles, modify infrastructure, or read secrets.
        deploy_role = iam.Role(
            self,
            "CellAppDeploy",
            assumed_by=iam.OpenIdConnectPrincipal(
                self.provider,
                conditions={
                    "StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                        "token.actions.githubusercontent.com:sub": "repo:ik-e@76809136/chaja-you@1452829479:environment:dev-deployment",
                    }
                },
            ),
            description="Deploy only to tagged Cell01 through its fixed SSM document.",
        )
        document_arn = self.format_arn(
            service="ssm", resource="document", resource_name="ChajaYou-DevCell01-Deploy"
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["ecr:DescribeImages"], resources=[self.repository.repository_arn]
            )
        )
        instance_arn = self.format_arn(service="ec2", resource="instance", resource_name="*")
        deploy_role.add_to_policy(
            iam.PolicyStatement(actions=["ssm:SendCommand"], resources=[document_arn])
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["ssm:SendCommand"],
                resources=[instance_arn],
                conditions={"StringEquals": {"ssm:resourceTag/Cell": "cell-01-dev"}},
            )
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "ssm:GetCommandInvocation",
                    "ssm:ListCommandInvocations",
                    "ssm:DescribeInstanceInformation",
                ],
                resources=["*"],
            )
        )
        stack_arn = self.format_arn(
            service="cloudformation", resource="stack", resource_name="DevCell01Runtime/*"
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(actions=["cloudformation:DescribeStacks"], resources=[stack_arn])
        )
        # DescribeInstances is a read-only API without resource-level scoping.
        deploy_role.add_to_policy(
            iam.PolicyStatement(actions=["ec2:DescribeInstances"], resources=["*"])
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["s3:ListBucket"],
                resources=[assets_bucket_arn],
            )
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:AbortMultipartUpload"],
                resources=[Fn.join("", [assets_bucket_arn, "/*"])],
            )
        )
        deploy_role.add_to_policy(
            iam.PolicyStatement(
                actions=["cloudfront:CreateInvalidation", "cloudfront:GetInvalidation"],
                resources=[distribution_arn],
            )
        )
        self.app_deployer = deploy_role
        CfnOutput(self, "ImageRepositoryUri", value=self.repository.repository_uri)
        CfnOutput(self, "ImageRepositoryArn", value=self.repository.repository_arn)
        CfnOutput(
            self,
            "ExportedImageRepositoryUri",
            value=self.repository.repository_uri,
            export_name="DevReleaseIdentity-ImageRepositoryUri",
        )
        CfnOutput(
            self,
            "ExportedImageRepositoryArn",
            value=self.repository.repository_arn,
            export_name="DevReleaseIdentity-ImageRepositoryArn",
        )
        CfnOutput(self, "ImagePublisherRoleArn", value=self.publisher.role_arn)
        CfnOutput(self, "AppDeployerRoleArn", value=self.app_deployer.role_arn)
        # Environment branch restrictions and approval must be verified separately.
        # The publisher role has no deploy, PassRole, SSM, secret-read, or delete grant.
