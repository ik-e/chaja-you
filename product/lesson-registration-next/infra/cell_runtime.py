"""Offline EC2 runtime candidate for the Cell01 edge host."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import tarfile
from pathlib import Path

from aws_cdk import CfnOutput, CfnParameter, CfnResource, Fn, Stack, Tags
from aws_cdk import aws_cloudwatch as cloudwatch
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_iam as iam
from constructs import Construct
from runtime.load_runtime_config import reference_allowlists

_RUNTIME_DIR = Path(__file__).parent / "runtime"


_BOOTSTRAP_FILES = {
    "load_origin_secret.py": ("/opt/chaja-you/bin/load_origin_secret.py", "0755"),
    "load_runtime_config.py": ("/opt/chaja-you/bin/load_runtime_config.py", "0755"),
    "reference_scope.json": ("/opt/chaja-you/bin/reference_scope.json", "0644"),
    "credential_broker.py": ("/opt/chaja-you/bin/credential_broker.py", "0755"),
    "aws_credentials_process.py": ("/opt/chaja-you/bin/aws_credentials_process.py", "0755"),
    "deploy_release.py": ("/opt/chaja-you/bin/deploy_release.py", "0755"),
    "compose.dev.yaml": ("/opt/chaja-you/compose.dev.yaml", "0644"),
    "compose.monitoring.yaml": ("/opt/chaja-you/compose.monitoring.yaml", "0644"),
    "setup_monitoring.py": ("/opt/chaja-you/bin/setup_monitoring.py", "0755"),
    "compose.notifications.yaml": ("/opt/chaja-you/compose.notifications.yaml", "0644"),
    "monitoring-alertmanager.yml": ("/opt/chaja-you/monitoring/alertmanager.yml", "0644"),
    "chaja-alert-publisher.service": ("/etc/systemd/system/chaja-alert-publisher.service", "0644"),
    "chaja-alertmanager.service": ("/etc/systemd/system/chaja-alertmanager.service", "0644"),
    "setup_alerting.py": ("/opt/chaja-you/bin/setup_alerting.py", "0755"),
    "publish_monitoring_alerts.py": ("/opt/chaja-you/bin/publish_monitoring_alerts.py", "0755"),
    "collect_resources.py": ("/opt/chaja-you/bin/collect_resources.py", "0755"),
    "chaja-resource-collector.service": ("/etc/systemd/system/chaja-resource-collector.service", "0644"),
    "chaja-resource-collector.timer": ("/etc/systemd/system/chaja-resource-collector.timer", "0644"),
    "operations_metrics_query.py": ("/opt/chaja-you/bin/operations_metrics_query.py", "0644"),
    "collect_operations_metrics.py": ("/opt/chaja-you/bin/collect_operations_metrics.py", "0755"),
    "chaja-operations-metrics.service": ("/etc/systemd/system/chaja-operations-metrics.service", "0644"),
    "chaja-operations-metrics.timer": ("/etc/systemd/system/chaja-operations-metrics.timer", "0644"),
    "chaja-monitoring.service": ("/etc/systemd/system/chaja-monitoring.service", "0644"),
    "monitoring-prometheus.yml": ("/opt/chaja-you/monitoring/prometheus.yml", "0644"),
    "monitoring-alerts.yml": ("/opt/chaja-you/monitoring/alerts.yml", "0644"),
    "monitoring-datasource.yml": ("/opt/chaja-you/monitoring/datasource.yml", "0644"),
    "monitoring-dashboard-provider.yml": ("/opt/chaja-you/monitoring/dashboard-provider.yml", "0644"),
    "monitoring-dashboard.json": ("/opt/chaja-you/monitoring/dashboard.json", "0644"),
    "Caddyfile": ("/etc/chaja-you-dev/Caddyfile", "0644"),
    "chaja-origin-secret.service": ("/etc/systemd/system/chaja-origin-secret.service", "0644"),
    "chaja-caddy.service": ("/etc/systemd/system/chaja-caddy.service", "0644"),
    "chaja-api-credential-broker.service": ("/etc/systemd/system/chaja-api-credential-broker.service", "0644"),
    "chaja-runtime-config.service": ("/etc/systemd/system/chaja-runtime-config.service", "0644"),
}


def build_runtime_bundle() -> tuple[str, bytes]:
    """Deterministic, nonsecret bootstrap artifact, not embedded in EC2 user data."""
    buffer = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=buffer, mode="wb", mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w|") as archive:
            for name in sorted(_BOOTSTRAP_FILES):
                if name == "reference_scope.json":
                    hosts, writes, pages = reference_allowlists()
                    data = json.dumps(
                        {"hosts": sorted(hosts), "write_hosts": sorted(writes), "public_pages": sorted(pages)},
                        separators=(",", ":"), sort_keys=True,
                    ).encode("utf-8")
                else:
                    data = (_RUNTIME_DIR / name).read_bytes().replace(b"\r\n", b"\n")
                info = tarfile.TarInfo(name)
                info.size = len(data)
                info.mode = 0o644
                archive.addfile(info, io.BytesIO(data))
    content = buffer.getvalue()
    return hashlib.sha256(content).hexdigest(), content


class CellRuntimeStack(Stack):
    """Parameterised candidate; synthesis is offline and does not create resources."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs):
        super().__init__(scope, construct_id, **kwargs)
        vpc_id = Fn.import_value("DevCell01Data-VpcId")
        subnet_id = Fn.import_value("DevCell01Data-RuntimeSubnetId")
        db_sg_id = Fn.import_value("DevCell01Data-DatabaseSecurityGroupId")
        materials_bucket_arn = Fn.import_value("DevCell01Data-MaterialsBucketArn")
        bootstrap_sha, _ = build_runtime_bundle()
        bootstrap_key = f"__deployment/runtime-bootstrap/{bootstrap_sha}.tar.gz"
        materials_bucket_name = Fn.select(1, Fn.split(":::", materials_bucket_arn))
        eip_allocation_id = Fn.import_value("DevCell01Data-OriginEipAllocationId")
        eip_public_ip = Fn.import_value("DevCell01Data-OriginIp")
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
        api_image = CfnParameter(
            self,
            "ApiImageDigestUri",
            type="String",
            allowed_pattern=r"^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com\/[a-z0-9._/-]+@sha256:[0-9a-f]{64}$",
        )
        browser_worker_image = CfnParameter(
            self,
            "BrowserWorkerImageDigestUri",
            type="String",
            allowed_pattern=r"^[0-9]{12}\.dkr\.ecr\.[a-z0-9-]+\.amazonaws\.com\/[a-z0-9._/-]+@sha256:[0-9a-f]{64}$",
        )
        image_repository_arn = Fn.import_value("DevReleaseIdentity-ImageRepositoryArn")
        image_repository_uri = Fn.import_value("DevReleaseIdentity-ImageRepositoryUri")
        secret_name = CfnParameter(
            self,
            "OriginSecretParameterName",
            type="String",
            allowed_pattern=r"^/chaja-you/dev/[A-Za-z0-9_.\-/]{1,225}$",
            no_echo=True,
        )
        api_config_name = CfnParameter(
            self,
            "ApiConfigParameterName",
            type="String",
            allowed_pattern=r"^/chaja-you/dev/[A-Za-z0-9_.\-/]{1,225}$",
        )
        alert_topic_arn = Fn.import_value("DevCell01Data-AlertTopicArn")

        runtime_sg = ec2.CfnSecurityGroup(
            self,
            "RuntimeSecurityGroup",
            group_description="Cell01: HTTPS only from CloudFront; HTTP for ACME validation",
            vpc_id=vpc_id,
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
            destination_security_group_id=db_sg_id,
                    description="PostgreSQL to Cell01 DB",
                ),
            ],
        )
        # The runtime host SG must be the actual database client. The data stack's
        # API SG is not attached to this candidate EC2 instance.
        ec2.CfnSecurityGroupIngress(
            self,
            "RuntimeDatabaseIngress",
            group_id=db_sg_id,
            ip_protocol="tcp",
            from_port=5432,
            to_port=5432,
            source_security_group_id=runtime_sg.attr_group_id,
            description="Cell01 runtime host to private PostgreSQL",
        )

        role = iam.Role(self, "RuntimeRole", assumed_by=iam.ServicePrincipal("ec2.amazonaws.com"))
        role.add_to_policy(
            iam.PolicyStatement(
                actions=["s3:GetObject"],
                resources=[Fn.join("", [materials_bucket_arn, "/", bootstrap_key])],
            )
        )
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
                actions=[
                    "ssmmessages:CreateControlChannel",
                    "ssmmessages:OpenControlChannel",
                    "ssmmessages:CreateDataChannel",
                    "ssmmessages:OpenDataChannel",
                ],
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
            iam.PolicyStatement(
                actions=["kms:Decrypt"],
                resources=["*"],
                conditions={
                    "StringEquals": {
                        "kms:ViaService": Fn.sub("ssm.${AWS::Region}.amazonaws.com"),
                        "kms:EncryptionContext:PARAMETER_ARN": Fn.sub(
                            "arn:${AWS::Partition}:ssm:${AWS::Region}:${AWS::AccountId}:parameter${Name}",
                            {"Name": secret_name.value_as_string},
                        ),
                    }
                },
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
                resources=[image_repository_arn],
            )
        )

        api_role = iam.Role(
            self,
            "ApiRole",
            assumed_by=iam.ArnPrincipal(role.role_arn),
            description="DevCell01 API-only SSM config and materials access; never mounted in Browser Worker.",
        )
        api_role.add_to_policy(
            iam.PolicyStatement(
                actions=["ssm:GetParameter"],
                resources=[
                    Fn.sub(
                        "arn:${AWS::Partition}:ssm:${AWS::Region}:${AWS::AccountId}:parameter${Name}",
                        {"Name": api_config_name.value_as_string},
                    )
                ],
            )
        )
        api_role.add_to_policy(
            iam.PolicyStatement(
                actions=["kms:Decrypt"],
                resources=["*"],
                conditions={
                    "StringEquals": {
                        "kms:ViaService": Fn.sub("ssm.${AWS::Region}.amazonaws.com"),
                        "kms:EncryptionContext:PARAMETER_ARN": Fn.sub(
                            "arn:${AWS::Partition}:ssm:${AWS::Region}:${AWS::AccountId}:parameter${Name}",
                            {"Name": api_config_name.value_as_string},
                        ),
                    }
                },
            )
        )
        api_role.add_to_policy(
            iam.PolicyStatement(
                actions=["s3:ListBucket", "s3:ListBucketVersions"],
                resources=[materials_bucket_arn],
                conditions={"StringLike": {"s3:prefix": ["staging/*", "final/*"]}},
            )
        )
        api_role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "s3:AbortMultipartUpload",
                    "s3:DeleteObject",
                    "s3:DeleteObjectVersion",
                    "s3:GetObject",
                    "s3:GetObjectVersion",
                    "s3:PutObject",
                ],
                resources=[
                    Fn.join("", [materials_bucket_arn, "/staging/*"]),
                    Fn.join("", [materials_bucket_arn, "/final/*"]),
                ],
            )
        )
        role.add_to_policy(
            iam.PolicyStatement(actions=["sts:AssumeRole"], resources=[api_role.role_arn])
        )

        profile = iam.CfnInstanceProfile(self, "RuntimeInstanceProfile", roles=[role.role_name])
        user_data = ec2.UserData.for_linux()
        user_data.add_commands(
            "set -euo pipefail",
            "dnf install -y docker python3 tar gzip",
            "install -d -m 0755 /usr/local/lib/docker/cli-plugins",
            "COMPOSE_TMP=$(mktemp)",
            'curl -fsSL --retry 3 https://github.com/docker/compose/releases/download/v5.8.1/docker-compose-linux-x86_64 -o "$COMPOSE_TMP"',
            'printf "%s  %s\\n" cf2713394ca63900da5d00e0be12045634cea93a504e1ab2f2ae24eed7f2d359 "$COMPOSE_TMP" | sha256sum -c -',
            'install -m 0755 "$COMPOSE_TMP" /usr/local/lib/docker/cli-plugins/docker-compose',
            'rm -f "$COMPOSE_TMP"',
            "docker compose version",
            "command -v aws",
            "systemctl enable --now docker",
            "getent group caddy >/dev/null || groupadd --system --gid 10001 caddy",
            "getent group chaja-edge >/dev/null || groupadd --system --gid 10003 chaja-edge",
            "getent passwd chaja-edge >/dev/null || useradd --system --uid 10003 --gid 10003 --no-create-home --shell /sbin/nologin chaja-edge",
            "test $(id -u chaja-edge) = 10003 && test $(id -g chaja-edge) = 10003",
            "getent group chaja-api >/dev/null || groupadd --system --gid 10002 chaja-api",
            "install -d -o root -g root -m 0755 /etc/chaja-you-dev /opt/chaja-you/bin /opt/chaja-you/monitoring",
            "install -d -o root -g root -m 0700 /run/chaja-you-dev",
            "install -d -o root -g 10002 -m 0750 /run/chaja-you-dev/credentials",
            "install -d -o root -g 10001 -m 0770 /var/lib/chaja-you-dev/ai-budget",
            "install -d -o 10003 -g 10003 -m 0700 /var/lib/caddy /var/lib/caddy-config",
            "BOOTSTRAP_TMP=$(mktemp -d)",
            f'aws s3api get-object --bucket "{materials_bucket_name}" --key "{bootstrap_key}" "$BOOTSTRAP_TMP/runtime.tar.gz" >/dev/null',
            f'printf "%s  %s\\n" "{bootstrap_sha}" "$BOOTSTRAP_TMP/runtime.tar.gz" | sha256sum -c -',
            'tar -xzf "$BOOTSTRAP_TMP/runtime.tar.gz" -C "$BOOTSTRAP_TMP"',
            *[
                f'install -m {mode} "$BOOTSTRAP_TMP/{name}" "{destination}"'
                for name, (destination, mode) in _BOOTSTRAP_FILES.items()
            ],
            'rm -rf "$BOOTSTRAP_TMP"',
            f"printf '%s\\n' 'AWS_REGION={Stack.of(self).region}' 'ORIGIN_SECRET_PARAMETER_NAME={secret_name.value_as_string}' 'APP_CONFIG_PARAMETER_NAME={api_config_name.value_as_string}' 'CADDY_IMAGE={caddy_image.value_as_string}' 'API_IMAGE={api_image.value_as_string}' 'BROWSER_WORKER_IMAGE={browser_worker_image.value_as_string}' 'API_ROLE_ARN={api_role.role_arn}' 'EXPECTED_PUBLIC_IP={eip_public_ip}' > /etc/chaja-you-dev/runtime.env",
            f"printf 'IMAGE_REPOSITORY_URI={image_repository_uri}\\n' >> /etc/chaja-you-dev/runtime.env",
            "chmod 0600 /etc/chaja-you-dev/runtime.env",
            f"printf '%s\\n' '[profile api-runtime]' 'region = {Stack.of(self).region}' 'credential_process = /usr/bin/env python3 /opt/chaja-you/bin/aws_credentials_process.py' > /etc/chaja-you-dev/aws-config",
            "chmod 0644 /etc/chaja-you-dev/aws-config",
            "TOKEN=$(curl -fsS -X PUT -H 'X-aws-ec2-metadata-token-ttl-seconds: 60' http://169.254.169.254/latest/api/token)",
            'for attempt in $(seq 1 120); do PUBLIC_IP=$(curl -fsS -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4 || true); test "$PUBLIC_IP" = "$(sed -n "s/^EXPECTED_PUBLIC_IP=//p" /etc/chaja-you-dev/runtime.env)" && break; sleep 5; done',
            'test "$PUBLIC_IP" = "$(sed -n "s/^EXPECTED_PUBLIC_IP=//p" /etc/chaja-you-dev/runtime.env)"',
            '. /etc/chaja-you-dev/runtime.env',
            f'printf "AWS_REGION=%s\\nORIGIN_SECRET_PARAMETER_NAME=%s\\nORIGIN_HOST=%s\\nCADDY_IMAGE=%s\\n" "$AWS_REGION" "$ORIGIN_SECRET_PARAMETER_NAME" "{Fn.join("", [eip_public_ip, ".sslip.io"])}" "$CADDY_IMAGE" > /etc/chaja-you-dev/caddy-site.env',
            'printf "API_ROLE_ARN=%s\\n" "$API_ROLE_ARN" > /etc/chaja-you-dev/api-role.env',
            "chmod 0600 /etc/chaja-you-dev/caddy-site.env /etc/chaja-you-dev/api-role.env",
            "systemctl daemon-reload",
            "systemctl enable --now chaja-api-credential-broker.service",
            "systemctl enable --now chaja-runtime-config.service",
            ". /etc/chaja-you-dev/runtime.env",
            'EXPECTED_IMAGE_REPOSITORY="$IMAGE_REPOSITORY_URI"',
            "export API_IMAGE BROWSER_WORKER_IMAGE EXPECTED_IMAGE_REPOSITORY",
            'GOOGLE_CLIENT_ID=$(sed -n "s/^GOOGLE_CLIENT_ID=//p" /run/chaja-you-dev/api.env)',
            'DOCKER_AUTH_DIR=/run/chaja-you-dev/docker-auth',
            'install -d -o root -g root -m 0700 "$DOCKER_AUTH_DIR"',
            'trap \'rm -f "$DOCKER_AUTH_DIR/config.json"; rmdir "$DOCKER_AUTH_DIR" 2>/dev/null || true\' EXIT',
            'aws ecr get-login-password --region "$AWS_REGION" | docker --config "$DOCKER_AUTH_DIR" login --username AWS --password-stdin "${CADDY_IMAGE%%/*}" >/dev/null',
            'docker --config "$DOCKER_AUTH_DIR" pull "$CADDY_IMAGE"',
            'CADDY_CONTAINER=$(docker create "$CADDY_IMAGE")',
            'docker cp "$CADDY_CONTAINER":/usr/bin/caddy /opt/chaja-you/bin/caddy',
            'docker rm "$CADDY_CONTAINER" >/dev/null',
            'chown root:root /opt/chaja-you/bin/caddy && chmod 0755 /opt/chaja-you/bin/caddy',
            'rm -f "$DOCKER_AUTH_DIR/config.json"; rmdir "$DOCKER_AUTH_DIR"; trap - EXIT',
            "systemctl enable --now chaja-origin-secret.service",
            'python3 /opt/chaja-you/bin/deploy_release.py --operation deploy --release-id "bootstrap-${AWS_REGION}" --api-image "$API_IMAGE" --browser-worker-image "$BROWSER_WORKER_IMAGE" --google-client-id "$GOOGLE_CLIENT_ID"',
            "systemctl enable --now chaja-caddy.service",
            "systemctl enable --now chaja-monitoring.service",
        )
        instance = ec2.CfnInstance(
            self,
            "RuntimeHost",
            image_id=ami_id.value_as_string,
            instance_type="t3.medium",
            subnet_id=subnet_id,
            security_group_ids=[runtime_sg.attr_group_id],
            iam_instance_profile=profile.ref,
            user_data=Fn.base64(user_data.render()),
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
        association = ec2.CfnEIPAssociation(
            self,
            "RuntimeEipAssociation",
            allocation_id=eip_allocation_id,
            instance_id=instance.ref,
        )
        association.node.add_dependency(instance)
        deploy_document = CfnResource(
            self,
            "FixedDeployDocument",
            type="AWS::SSM::Document",
            properties={
                "Name": "ChajaYou-DevCell01-Deploy",
                "DocumentType": "Command",
                "TargetType": "/AWS::EC2::Instance",
                "Content": {
                    "schemaVersion": "2.2",
                    "description": "Deploy digest-pinned images to the isolated DevCell01 host",
                    "parameters": {
                        "Operation": {"type": "String", "allowedValues": ["deploy", "rollback"]},
                        "ReleaseId": {"type": "String", "allowedPattern": "^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$"},
                        "ApiImage": {"type": "String", "allowedPattern": "^[0-9]{12}\\.dkr\\.ecr\\.[a-z0-9-]+\\.amazonaws\\.com/[a-z0-9._/-]+@sha256:[a-f0-9]{64}$"},
                        "BrowserWorkerImage": {"type": "String", "allowedPattern": "^[0-9]{12}\\.dkr\\.ecr\\.[a-z0-9-]+\\.amazonaws\\.com/[a-z0-9._/-]+@sha256:[a-f0-9]{64}$"},
                        "GoogleClientId": {"type": "String", "allowedPattern": "^[A-Za-z0-9._-]+\\.apps\\.googleusercontent\\.com$"},
                    },
                    "mainSteps": [{
                        "action": "aws:runShellScript",
                        "name": "deployDevRelease",
                        "inputs": {"runCommand": [
                            "set -euo pipefail",
                            "export EXPECTED_IMAGE_REPOSITORY=$(sed -n 's/^IMAGE_REPOSITORY_URI=//p' /etc/chaja-you-dev/runtime.env)",
                            "if [ '{{ Operation }}' = 'rollback' ]; then python3 /opt/chaja-you/bin/deploy_release.py --operation rollback; else python3 /opt/chaja-you/bin/deploy_release.py --operation deploy --release-id '{{ ReleaseId }}' --api-image '{{ ApiImage }}' --browser-worker-image '{{ BrowserWorkerImage }}' --google-client-id '{{ GoogleClientId }}'; fi",
                        ]},
                    }],
                },
                "UpdateMethod": "NewVersion",
                "Tags": [{"Key": "Cell", "Value": "cell-01-dev"}],
            },
        )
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
            alarm_actions=[alert_topic_arn],
        )
        host_status_alarm.node.add_dependency(instance)
        CfnResource(
            self,
            "DevAlertTopicPolicy",
            type="AWS::SNS::TopicPolicy",
            properties={
                "Topics": [alert_topic_arn],
                "PolicyDocument": {
                    "Version": "2012-10-17",
                    "Statement": [{
                        "Effect": "Allow",
                        "Principal": {"Service": "cloudwatch.amazonaws.com"},
                        "Action": "sns:Publish",
                        "Resource": alert_topic_arn,
                        "Condition": {
                            "StringEquals": {"aws:SourceAccount": Stack.of(self).account},
                            "ArnEquals": {
                                "aws:SourceArn": Fn.join("", [
                                    "arn:", Stack.of(self).partition, ":cloudwatch:",
                                    Stack.of(self).region, ":", Stack.of(self).account,
                                    ":alarm:", host_status_alarm.ref,
                                ])
                            },
                        },
                    }],
                },
            },
        )
        CfnOutput(self, "RuntimeInstanceId", value=instance.ref)
        CfnOutput(self, "RuntimePublicIp", value=eip_public_ip)
        CfnOutput(
            self, "RuntimeOriginHostname", value=Fn.join("", [eip_public_ip, ".sslip.io"])
        )
