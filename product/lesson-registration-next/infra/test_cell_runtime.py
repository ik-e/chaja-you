import unittest
import hashlib
import io
import json
import tarfile

from aws_cdk import App
from aws_cdk.assertions import Template
from cell_runtime import CellRuntimeStack, build_runtime_bundle, _BOOTSTRAP_FILES
from runtime.load_runtime_config import reference_allowlists


class CellRuntimeTests(unittest.TestCase):
    def setUp(self):
        self.stack = CellRuntimeStack(App(), "Cell01Runtime")
        self.template = Template.from_stack(self.stack).to_json()

    def resources(self, resource_type):
        return [r for r in self.template["Resources"].values() if r["Type"] == resource_type]

    def test_host_is_hardened_and_has_no_profile_backup(self):
        hosts = self.resources("AWS::EC2::Instance")
        self.assertEqual(len(hosts), 1)
        props = hosts[0]["Properties"]
        self.assertEqual(props["MetadataOptions"]["HttpTokens"], "required")
        self.assertEqual(props["MetadataOptions"]["HttpPutResponseHopLimit"], 1)
        self.assertTrue(props["BlockDeviceMappings"][0]["Ebs"]["Encrypted"])
        self.assertEqual(props["BlockDeviceMappings"][0]["Ebs"]["DeleteOnTermination"], True)
        self.assertFalse(
            any(r["Type"] == "AWS::EC2::Volume" for r in self.template["Resources"].values())
        )

    def test_only_cloudfront_https_and_world_acme_http_are_ingress(self):
        sg = self.resources("AWS::EC2::SecurityGroup")[0]["Properties"]
        ingress = sg["SecurityGroupIngress"]
        self.assertEqual(len(ingress), 2)
        self.assertEqual({x["FromPort"] for x in ingress}, {80, 443})
        self.assertTrue(any(x.get("SourcePrefixListId") for x in ingress if x["FromPort"] == 443))
        self.assertTrue(any(x.get("CidrIp") == "0.0.0.0/0" for x in ingress if x["FromPort"] == 80))

    def test_runtime_host_is_authorized_as_database_client(self):
        ingress = self.resources("AWS::EC2::SecurityGroupIngress")
        self.assertEqual(len(ingress), 1)
        props = ingress[0]["Properties"]
        self.assertEqual(props["FromPort"], 5432)
        self.assertEqual(props["ToPort"], 5432)
        self.assertEqual(props["GroupId"], {"Fn::ImportValue": "DevCell01Data-DatabaseSecurityGroupId"})
        self.assertEqual(props["SourceSecurityGroupId"], {"Fn::GetAtt": ["RuntimeSecurityGroup", "GroupId"]})

    def test_instance_secret_read_and_ecr_repository_are_scoped(self):
        policies = [r["Properties"]["PolicyDocument"] for r in self.resources("AWS::IAM::Policy")]
        statements = [s for p in policies for s in p["Statement"]]
        secret = next(s for s in statements if "ssm:GetParameter" in s["Action"])
        self.assertIn("${Name}", str(secret["Resource"]))
        fixed_document = next(s for s in statements if "ssm:GetDocument" in s["Action"])
        self.assertIn("document/ChajaYou-DevCell01-Deploy", str(fixed_document["Resource"]))
        self.assertFalse(any(s.get("Action") == "ssm:SendCommand" for s in statements))
        granted_actions = {
            a
            for s in statements
            for a in (s["Action"] if isinstance(s["Action"], list) else [s["Action"]])
        }
        self.assertTrue(
            {
                "ssm:UpdateInstanceInformation",
                "ssmmessages:CreateControlChannel",
                "ssmmessages:OpenControlChannel",
                "ssmmessages:CreateDataChannel",
                "ssmmessages:OpenDataChannel",
            }.issubset(granted_actions)
        )
        self.assertFalse(
            any(
                a in granted_actions
                for a in (
                    "ssm:PutInventory",
                    "ssm:PutComplianceItems",
                    "ssm:StartSession",
                    "ec2messages:GetMessages",
                )
            )
        )
        image_read = next(s for s in statements if "ecr:BatchGetImage" in s["Action"])
        self.assertIn("DevReleaseIdentity-ImageRepositoryArn", str(image_read["Resource"]))
        self.assertEqual(
            next(s for s in statements if "ecr:GetAuthorizationToken" in s["Action"])["Resource"],
            "*",
        )

    def test_data_and_ecr_resources_are_imported_from_dev_stacks_only(self):
        parameters = self.template.get("Parameters", {})
        self.assertNotIn("VpcId", parameters)
        self.assertNotIn("DatabaseSecurityGroupId", parameters)
        self.assertNotIn("MaterialsBucketArn", parameters)
        self.assertNotIn("ImageRepositoryArn", parameters)
        serialized = str(self.template)
        for name in (
            "DevCell01Data-VpcId",
            "DevCell01Data-RuntimeSubnetId",
            "DevCell01Data-DatabaseSecurityGroupId",
            "DevCell01Data-MaterialsBucketArn",
            "DevCell01Data-OriginEipAllocationId",
            "DevCell01Data-OriginIp",
            "DevCell01Data-AlertTopicArn",
            "DevReleaseIdentity-ImageRepositoryArn",
            "DevReleaseIdentity-ImageRepositoryUri",
        ):
            self.assertIn(name, serialized)
        self.assertRegex(parameters["OriginSecretParameterName"]["AllowedPattern"], r"/chaja-you/dev/")
        self.assertRegex(parameters["ApiConfigParameterName"]["AllowedPattern"], r"/chaja-you/dev/")

    def test_userdata_contains_no_origin_secret_and_pins_image_digest(self):
        host = self.resources("AWS::EC2::Instance")[0]["Properties"]
        user_data = str(host["UserData"])
        self.assertIn("CaddyImageDigestUri", user_data)
        self.assertIn("OriginSecretParameterName", user_data)
        self.assertIn("http://169.254.169.254/latest/api/token", user_data)
        self.assertNotIn("ORIGIN_SECRET=", user_data)
        self.assertNotIn("docker.sock", user_data)

    def test_bootstrap_bundle_is_digest_pinned_and_userdata_is_bounded(self):
        sha, content = build_runtime_bundle()
        self.assertEqual(sha, hashlib.sha256(content).hexdigest())
        self.assertEqual((sha, content), build_runtime_bundle())
        with tarfile.open(fileobj=io.BytesIO(content), mode="r:gz") as archive:
            self.assertEqual(set(archive.getnames()), set(_BOOTSTRAP_FILES))
            self.assertTrue(all(item.isfile() for item in archive))
            caddy_unit = archive.extractfile("chaja-caddy.service").read().decode()
            for setting in ("User=10003", "Group=10003", "AmbientCapabilities=CAP_NET_BIND_SERVICE",
                            "CapabilityBoundingSet=CAP_NET_BIND_SERVICE", "NoNewPrivileges=true",
                            "ProtectSystem=strict", "StateDirectory=caddy caddy-config",
                            "ExecStart=/opt/chaja-you/bin/caddy run"):
                self.assertIn(setting, caddy_unit)
            self.assertNotIn("docker run", caddy_unit)
            scope = json.loads(archive.extractfile("reference_scope.json").read())
            hosts, writes, pages = reference_allowlists()
            self.assertEqual(scope, {"hosts": sorted(hosts), "write_hosts": sorted(writes), "public_pages": sorted(pages)})
        host = self.resources("AWS::EC2::Instance")[0]["Properties"]
        self.assertIn("Fn::Base64", host["UserData"])
        join = host["UserData"]["Fn::Base64"]["Fn::Join"][1]
        literal_size = sum(len(part.encode()) for part in join if isinstance(part, str))
        self.assertLess(literal_size + 512 * sum(not isinstance(part, str) for part in join), 16384)
        serialized = str(host["UserData"])
        self.assertIn(sha, serialized)
        self.assertIn("docker-compose-linux-x86_64", serialized)
        self.assertIn("sha256sum -c", serialized)
        self.assertIn("install -d -o 10003 -g 10003 -m 0700 /var/lib/caddy", serialized)
        self.assertIn("install -d -o root -g 10002 -m 0750 /run/chaja-you-dev/credentials", serialized)
        policies = [r["Properties"]["PolicyDocument"] for r in self.resources("AWS::IAM::Policy")]
        statements = [s for p in policies for s in p["Statement"]]
        bootstrap = [s for s in statements if sha in str(s["Resource"])]
        self.assertEqual(len(bootstrap), 1)
        self.assertEqual(bootstrap[0]["Action"], "s3:GetObject")
        self.assertIn("__deployment/runtime-bootstrap/", str(bootstrap[0]["Resource"]))

    def test_eip_association_and_fixed_ssm_deploy_document_are_present(self):
        self.assertEqual(len(self.resources("AWS::EC2::EIP")), 0)
        self.assertEqual(len(self.resources("AWS::EC2::EIPAssociation")), 1)
        self.assertEqual(
            self.resources("AWS::EC2::EIPAssociation")[0]["Properties"]["AllocationId"],
            {"Fn::ImportValue": "DevCell01Data-OriginEipAllocationId"},
        )
        document = self.resources("AWS::SSM::Document")[0]["Properties"]
        self.assertEqual(document["Name"], "ChajaYou-DevCell01-Deploy")
        self.assertEqual(document["Tags"], [{"Key": "Cell", "Value": "cell-01-dev"}])
        self.assertIn("deploy_release.py", str(document["Content"]))
        host = self.resources("AWS::EC2::Instance")[0]["Properties"]
        self.assertIn("EXPECTED_PUBLIC_IP", str(host["UserData"]))
        self.assertIn("public-ipv4", str(host["UserData"]))

    def test_host_status_alarm_requires_two_failed_minutes_and_external_topic(self):
        alarm = self.resources("AWS::CloudWatch::Alarm")[0]["Properties"]
        self.assertEqual(alarm["Namespace"], "AWS/EC2")
        self.assertEqual(alarm["MetricName"], "StatusCheckFailed")
        self.assertEqual(alarm["Period"], 60)
        self.assertEqual(alarm["EvaluationPeriods"], 2)
        self.assertEqual(alarm["DatapointsToAlarm"], 2)
        self.assertEqual(alarm["TreatMissingData"], "breaching")
        self.assertIn("AlertTopicArn", str(alarm["AlarmActions"]))


if __name__ == "__main__":
    unittest.main()
