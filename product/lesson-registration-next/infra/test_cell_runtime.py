import unittest

from aws_cdk import App
from aws_cdk.assertions import Template
from cell_runtime import CellRuntimeStack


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
        self.assertEqual(props["GroupId"], {"Ref": "DatabaseSecurityGroupId"})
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
            }.issubset(granted_actions)
        )
        self.assertFalse(
            any(
                a in granted_actions
                for a in (
                    "ssm:PutInventory",
                    "ssm:PutComplianceItems",
                    "ssm:StartSession",
                    "ssmmessages:OpenDataChannel",
                    "ec2messages:GetMessages",
                )
            )
        )
        image_read = next(s for s in statements if "ecr:BatchGetImage" in s["Action"])
        self.assertIn("CaddyRepositoryArn", str(image_read["Resource"]))
        self.assertEqual(
            next(s for s in statements if "ecr:GetAuthorizationToken" in s["Action"])["Resource"],
            "*",
        )

    def test_userdata_contains_no_origin_secret_and_pins_image_digest(self):
        host = self.resources("AWS::EC2::Instance")[0]["Properties"]
        user_data = str(host["UserData"])
        self.assertIn("CaddyImageDigestUri", user_data)
        self.assertIn("OriginSecretParameterName", user_data)
        self.assertIn("http://169.254.169.254/latest/api/token", user_data)
        self.assertNotIn("ORIGIN_SECRET=", user_data)
        self.assertNotIn("docker.sock", user_data)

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
