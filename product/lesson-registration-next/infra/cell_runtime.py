"""Offline EC2 runtime candidate for the Cell01 edge host."""

from __future__ import annotations

import base64
from pathlib import Path

from aws_cdk import CfnOutput, CfnParameter, Fn, Stack, Tags
from aws_cdk import aws_cloudwatch as cloudwatch
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_iam as iam
from constructs import Construct

_RUNTIME_DIR = Path(__file__).parent / "runtime"


def _b64(path: str) -> str:
    return base64.b64encode((_RUNTIME_DIR / path).read_bytes()).decode("ascii")


class CellRuntimeStack(Stack):
    """Parameterised candidate; synthesis is offline and does not create resources."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        vpc_id = CfnParameter(self, "VpcId", type="AWS::EC2::VPC::Id")
        subnet_id = CfnParameter(self, "PublicSubnetId", type="AWS::EC2::Subnet::Id")
        db_sg_id = CfnParameter(self, "DatabaseSecurityGroupId", type="AWS::EC2::SecurityGroup::Id")
        cf_prefix_list = CfnParameter(
            self,
            "CloudFrontOriginFacingPrefixListId",
            type="String",
            allowed_pattern=r"^pl-[0-9a-f]+$",
        )
        ami_id = CfnParameter(self, "AmiId", type="AWS::EC2::Image::Id")
        caddy_image = CfnParameter(
            self,
            "CaddyImageDigestUri",
            type="String",
            allowed_pattern=r"^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com\/[a-z0-9._/-]+@sha256:[0-9a-f]{64}$",
        )
        caddy_repository_arn = CfnParameter(
            self,
            "CaddyRepositoryArn",
            type="String",
            allowed_pattern=r"^arn:aws:ecr:[a-z0-9-]+:[0-9]{12}:repository/[a-z0-9._/-]+$",
        )
        secret_name = CfnParameter(
            self,
            "OriginSecretParameterName",
            type="String",
            allowed_pattern=r"^/[A-Za-z0-9_.\-/]{1,254}$",
            no_echo=True,
        )
        alert_topic_arn = CfnParameter(
            self,
            "AlertTopicArn",
            type="String",
            allowed_pattern=r"^arn:aws:sns:[a-z0-9-]+:[0-9]{12}:[A-Za-z0-9_-]{1,256}$",
        )

        runtime_sg = ec2.CfnSecurityGroup(
            self,
            "RuntimeSecurityGroup",
            group_description="Cell01: HTTPS only from CloudFront; HTTP for ACME validation",
            vpc_id=vpc_id.value_as_string,
            security_group_ingress=[
                ec2.CfnSecurityGroup.IngressProperty(
                    ip_protocol="tcp",
                    from_port=443,
                    to_port=443,
                    source_prefix_list_id=cf_prefix_list.value_as_string,
                    description="CloudFront origin HTTPS",
                ),
                ec2.CfnSecurityGroup.IngressProperty(
                    ip_protocol="tcp",
                    from_port=80,
                    to_port=80,
                    cidr_ip="0.0.0.0/0",
                    description="ACME HTTP-01 validation and redirect only",
                ),
            ],
            security_group_egress=[
                ec2.CfnSecurityGroup.EgressProperty(
                    ip_protocol="tcp",
                    from_port=443,
                    to_port=443,
                    cidr_ip="0.0.0.0/0",
                    description="HTTPS package, SSM, ECR and ACME endpoints",
                ),
                ec2.CfnSecurityGroup.EgressProperty(
                    ip_protocol="tcp",
                    from_port=5432,
                    to_port=5432,
                    destination_security_group_id=db_sg_id.value_as_string,
                    description="PostgreSQL to Cell01 DB",
                ),
            ],
        )
        # The runtime host SG must be the actual database client. The data stack's
        # API SG is not attached to this candidate EC2 instance.
        ec2.CfnSecurityGroupIngress(
            self,
            "RuntimeDatabaseIngress",
            group_id=db_sg_id.value_as_string,
            ip_protocol="tcp",
            from_port=5432,
            to_port=5432,
            source_security_group_id=runtime_sg.attr_group_id,
            description="Cell01 runtime host to private PostgreSQL",
        )

        role = iam.Role(self, "RuntimeRole", assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"))
        # Minimal intended SSM channel for Run Command. EC2/SSM command control
        # channel actions require Resource="*" in the service authorization model.
        role.add_to_policy(
            iam.PolicyStatement(actions=["ssm:UpdateInstanceInformation"], resources=["*"])
        )
        deploy_document_arn = self.format_arn(
            service="ssm", resource="document", resource_name="ChajaYou-DevCell01-Deploy"
        )
        role.add_to_policy(
            iam.PolicyStatement(
                actions=["ssm:GetDocument", "ssm:DescribeDocument"], resources=[deploy_document_arn]
            )
        )
        role.add_to_policy(
            iam.PolicyStatement(
                actions=["ssmmessages:CreateControlChannel", "ssmmessages:OpenControlChannel"],
                resources=["*"],
            )
        )
        role.add_to_policy(
            iam.PolicyStatement(
                actions=["ssm:GetParameter"],
                resources=[
                    Fn.sub(
                        "arn:${AWS::Partition}:ssm:${AWS::Region}:${AWS::AccountId}:parameter${Name}",
                        {"Name": secret_name.value_as_string},
                    )
                ],
            )
        )
        role.add_to_policy(
            iam.PolicyStatement(actions=["ecr:GetAuthorizationToken"], resources=["*"])
        )
        role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "ecr:BatchCheckLayerAvailability",
                    "ecr:BatchGetImage",
                    "ecr:GetDownloadUrlForLayer",
                ],
                resources=[caddy_repository_arn.value_as_string],
            )
        )

        profile = iam.CfnInstanceProfile(self, "RuntimeInstanceProfile", roles=[role.role_name])
        user_data = ec2.UserData.for_linux()
        user_data.add_commands(
            "set -euo pipefail",
            "dnf install -y docker python3",
            "command -v aws",
            "systemctl enable --now docker",
            "getent group caddy >/dev/null || groupadd --system --gid 10001 caddy",
            "install -d -o root -g root -m 0755 /etc/chaja-you /opt/chaja/bin",
            "install -d -o caddy -g caddy -m 0700 /var/lib/caddy",
            "install -d -o caddy -g caddy -m 0700 /var/lib/caddy-config",
            f"echo '{_b64('load_origin_secret.py')}' | base64 -d > /opt/chaja/bin/load_origin_secret.py",
            f"echo '{_b64('Caddyfile')}' | base64 -d > /etc/chaja-you/Caddyfile",
            f"echo '{_b64('chaja-origin-secret.service')}' | base64 -d > /etc/systemd/system/chaja-origin-secret.service",
            f"echo '{_b64('chaja-caddy.service')}' | base64 -d > /etc/systemd/system/chaja-caddy.service",
            "chmod 0755 /opt/chaja/bin/load_origin_secret.py",
            "chmod 0644 /etc/chaja-you/Caddyfile /etc/systemd/system/chaja-origin-secret.service /etc/systemd/system/chaja-caddy.service",
            f"printf '%s\\n' 'AWS_REGION={Stack.of(self).region}' 'ORIGIN_SECRET_PARAMETER_NAME={secret_name.value_as_string}' 'CADDY_IMAGE={caddy_image.value_as_string}' > /etc/chaja-you/caddy-site.env",
            "chmod 0600 /etc/chaja-you/caddy-site.env",
            ". /etc/chaja-you/caddy-site.env",
            'aws ecr get-login-password --region "$AWS_REGION" | docker login --username AWS --password-stdin "${CADDY_IMAGE%%/*}"',
            'docker pull "$CADDY_IMAGE"',
            "TOKEN=$(curl -fsS -X PUT -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' http://169.254.169.254/latest/api/token)",
            'PUBLIC_IP=$(curl -fsS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4)',
            "printf 'ORIGIN_HOST=%s.sslip.io\\n' \"$PUBLIC_IP\" >> /etc/chaja-you/caddy-site.env",
            "systemctl daemon-reload",
            "systemctl enable --now chaja-origin-secret.service",
            "systemctl enable --now chaja-caddy.service",
        )
        instance = ec2.CfnInstance(
            self,
            "RuntimeHost",
            image_id=ami_id.value_as_string,
            instance_type="t3.medium",
            subnet_id=subnet_id.value_as_string,
            security_group_ids=[runtime_sg.attr_group_id],
            iam_instance_profile=profile.ref,
            user_data=user_data.render(),
            metadata_options=ec2.CfnInstance.MetadataOptionsProperty(
                http_endpoint="enabled", http_tokens="required", http_put_response_hop_limit=1
            ),
            block_device_mappings=[
                ec2.CfnInstance.BlockDeviceMappingProperty(
                    device_name="/dev/xvda",
                    ebs=ec2.CfnInstance.EbsProperty(
                        volume_size=30,
                        volume_type="gp3",
                        encrypted=True,
                        delete_on_termination=True,
                    ),
                )
            ],
        )
        Tags.of(instance).add("Cell", "cell-01-dev")
        Tags.of(instance).add("Name", "chaja-you-dev-cell01-runtime")
        host_status_alarm = cloudwatch.CfnAlarm(
            self,
            "HostStatusAlarm",
            alarm_description="Cell01 EC2 status-check failure or missing status heartbeat",
            namespace="AWS/EC2",
            metric_name="StatusCheckFailed",
            dimensions=[
                cloudwatch.CfnAlarm.DimensionProperty(name="InstanceId", value=instance.ref)
            ],
            statistic="Maximum",
            period=60,
            evaluation_periods=2,
            datapoints_to_alarm=2,
            comparison_operator="GreaterThanOrEqualToThreshold",
            threshold=1,
            treat_missing_data="breaching",
            alarm_actions=[alert_topic_arn.value_as_string],
        )
        host_status_alarm.node.add_dependency(instance)
        eip = ec2.CfnEIP(self, "RuntimeEip", domain="vpc", instance_id=instance.ref)
        CfnOutput(self, "RuntimeInstanceId", value=instance.ref)
        CfnOutput(self, "RuntimePublicIp", value=eip.attr_public_ip)
        CfnOutput(
            self, "RuntimeOriginHostname", value=Fn.join("", [eip.attr_public_ip, ".sslip.io"])
        )
