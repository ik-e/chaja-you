"""Offline-synth data/network candidate; not production deployment authorization."""

import re
from urllib.parse import urlsplit

from aws_cdk import Duration, RemovalPolicy, Stack
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_rds as rds
from aws_cdk import aws_s3 as s3
from constructs import Construct


class CellDataStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        service_origin: str | None = None,
        bootstrap: bool = False,
        **kwargs,
    ):
        super().__init__(scope, construct_id, **kwargs)
        if bootstrap:
            if service_origin is not None:
                raise ValueError("bootstrap must not configure CORS")
        else:
            if not service_origin:
                raise ValueError("service origin required outside bootstrap")
            if not re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?", service_origin):
                raise ValueError("exact HTTPS service origin required")
            origin = urlsplit(service_origin)
            if not origin.hostname or not all(
                re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
                for label in origin.hostname.split(".")
            ):
                raise ValueError("valid DNS hostname required")
            if origin.port is not None and not 1 <= origin.port <= 65535:
                raise ValueError("valid port required")
            if origin.hostname.endswith(".invalid") or "." not in origin.hostname:
                raise ValueError("placeholder origin forbidden")
        self.vpc = ec2.Vpc(
            self,
            "Vpc",
            max_azs=2,
            nat_gateways=0,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public", subnet_type=ec2.SubnetType.PUBLIC, cidr_mask=24
                ),
                ec2.SubnetConfiguration(
                    name="Data", subnet_type=ec2.SubnetType.PRIVATE_ISOLATED, cidr_mask=24
                ),
            ],
        )
        self.api_sg = ec2.SecurityGroup(
            self, "ApiSecurityGroup", vpc=self.vpc, allow_all_outbound=False
        )
        self.db_sg = ec2.SecurityGroup(
            self, "DatabaseSecurityGroup", vpc=self.vpc, allow_all_outbound=False
        )
        self.db_sg.add_ingress_rule(self.api_sg, ec2.Port.tcp(5432))
        self.api_sg.add_egress_rule(self.db_sg, ec2.Port.tcp(5432))
        # Host egress only; browser isolation remains a separate release gate.
        self.api_sg.add_egress_rule(ec2.Peer.any_ipv4(), ec2.Port.tcp(443))
        self.database = rds.DatabaseInstance(
            self,
            "Database",
            engine=rds.DatabaseInstanceEngine.postgres(version=rds.PostgresEngineVersion.VER_17),
            instance_type=ec2.InstanceType("db.t4g.micro".removeprefix("db.")),
            vpc=self.vpc,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PRIVATE_ISOLATED),
            security_groups=[self.db_sg],
            publicly_accessible=False,
            multi_az=False,
            allocated_storage=20,
            storage_encrypted=True,
            deletion_protection=True,
            backup_retention=Duration.days(7),
            removal_policy=RemovalPolicy.RETAIN,
            credentials=rds.Credentials.from_generated_secret("celladmin"),
            parameters={"rds.force_ssl": "1"},
        )
        self.materials = s3.Bucket(
            self,
            "Materials",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            versioned=True,
            removal_policy=RemovalPolicy.RETAIN,
            cors=None
            if bootstrap
            else [
                s3.CorsRule(
                    allowed_origins=[service_origin],
                    allowed_methods=[s3.HttpMethods.POST],
                    allowed_headers=["*"],
                )
            ],
        )
        # No final-object expiry, public compute, or deployment pipeline here.
