"""Candidate image-publishing boundary. Offline synth; not deployment approval."""
from aws_cdk import Stack, RemovalPolicy
from aws_cdk import aws_ecr as ecr, aws_iam as iam
from constructs import Construct

class ReleaseIdentityStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        self.repository = ecr.Repository(self, "Images",
            image_tag_mutability=ecr.TagMutability.IMMUTABLE,
            image_scan_on_push=True, removal_policy=RemovalPolicy.RETAIN,
            encryption=ecr.RepositoryEncryption.AES_256)
        self.provider = iam.OidcProviderNative(self, "GitHubOidc",
            url="https://token.actions.githubusercontent.com",
            client_ids=["sts.amazonaws.com"])
        self.publisher = iam.Role(self, "ImagePublisher",
            assumed_by=iam.OpenIdConnectPrincipal(self.provider,
                conditions={"StringEquals": {
                    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    "token.actions.githubusercontent.com:sub": "repo:ik-e/chaja-you:environment:production"}}))
        self.publisher.add_to_policy(iam.PolicyStatement(
            actions=["ecr:GetAuthorizationToken"], resources=["*"]))
        self.publisher.add_to_policy(iam.PolicyStatement(
            actions=["ecr:BatchCheckLayerAvailability", "ecr:InitiateLayerUpload",
                "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage"],
            resources=[self.repository.repository_arn]))
        # Environment branch restrictions and approval must be verified separately.
        # No deploy, PassRole, SSM, secret read, or image deletion grant.
