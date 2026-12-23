"""Run offline: uv run python -m unittest test_cell_data."""

import unittest

from aws_cdk import App
from aws_cdk.assertions import Match, Template
from cell_data import CellDataStack


class CellDataTests(unittest.TestCase):
    def setUp(self):
        self.template = Template.from_stack(
            CellDataStack(App(), "TestCell", service_origin="https://service.example.com")
        )

    def test_private_encrypted_database(self):
        self.template.has_resource_properties(
            "AWS::RDS::DBInstance",
            {
                "PubliclyAccessible": False,
                "StorageEncrypted": True,
                "DeletionProtection": True,
                "Engine": "postgres",
            },
        )
        self.template.has_resource("AWS::RDS::DBInstance", {"DeletionPolicy": "Retain"})

    def test_private_versioned_bucket(self):
        self.template.has_resource_properties(
            "AWS::S3::Bucket",
            {
                "PublicAccessBlockConfiguration": {
                    "BlockPublicAcls": True,
                    "BlockPublicPolicy": True,
                    "IgnorePublicAcls": True,
                    "RestrictPublicBuckets": True,
                },
                "VersioningConfiguration": {"Status": "Enabled"},
                "CorsConfiguration": {
                    "CorsRules": Match.array_with(
                        [
                            Match.object_like(
                                {
                                    "AllowedOrigins": ["https://service.example.com"],
                                    "AllowedMethods": ["POST"],
                                }
                            )
                        ]
                    )
                },
            },
        )
        self.template.has_resource("AWS::S3::Bucket", {"DeletionPolicy": "Retain"})

    def test_no_nat_or_compute(self):
        self.template.resource_count_is("AWS::EC2::NatGateway", 0)
        self.template.resource_count_is("AWS::EC2::Instance", 0)

    def test_bootstrap_has_no_cors(self):
        t = Template.from_stack(CellDataStack(App(), "Bootstrap", bootstrap=True))
        t.has_resource_properties("AWS::S3::Bucket", {"CorsConfiguration": Match.absent()})

    def test_missing_origin_rejected(self):
        with self.assertRaises(ValueError):
            CellDataStack(App(), "Missing")
        with self.assertRaises(ValueError):
            CellDataStack(App(), "Placeholder", service_origin="https://example.invalid")
        with self.assertRaises(ValueError):
            CellDataStack(
                App(), "Mixed", bootstrap=True, service_origin="https://service.example.com"
            )

    def test_host_https_egress(self):
        resources = self.template.to_json()["Resources"]
        rules = [
            r["Properties"]
            for r in resources.values()
            if r["Type"] == "AWS::EC2::SecurityGroupEgress"
        ]
        for r in resources.values():
            if r["Type"] == "AWS::EC2::SecurityGroup":
                rules.extend(r["Properties"].get("SecurityGroupEgress", []))
        self.assertTrue(
            any(
                r.get("CidrIp") == "0.0.0.0/0"
                and r.get("FromPort") == 443
                and r.get("ToPort") == 443
                and r.get("IpProtocol") == "tcp"
                for r in rules
            )
        )
        self.assertFalse(
            any(r.get("CidrIp") == "0.0.0.0/0" and r.get("IpProtocol") == "-1" for r in rules)
        )

    def test_reject_wildcard(self):
        with self.assertRaises(ValueError):
            CellDataStack(App(), "Bad", service_origin="https://*.example.invalid")

    def test_reject_invalid_origins(self):
        for origin in (
            "https://",
            "https://example.invalid?x=1",
            "https://user@example.invalid",
            "https://example.invalid#x",
            "https://example.invalid:bad",
            "https://example.invalid ",
            "http://example.invalid",
        ):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                CellDataStack(App(), "Bad", service_origin=origin)
