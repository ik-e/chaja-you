"""Run offline: uv run python -m unittest test_cell_data."""
import unittest
from aws_cdk import App
from aws_cdk.assertions import Template, Match
from cell_data import CellDataStack


class CellDataTests(unittest.TestCase):
    def setUp(self):
        self.template = Template.from_stack(CellDataStack(App(), "TestCell",
            service_origin="https://example.invalid"))

    def test_private_encrypted_database(self):
        self.template.has_resource_properties("AWS::RDS::DBInstance", {
            "PubliclyAccessible": False, "StorageEncrypted": True,
            "DeletionProtection": True, "Engine": "postgres"})
        self.template.has_resource("AWS::RDS::DBInstance", {"DeletionPolicy": "Retain"})

    def test_private_versioned_bucket(self):
        self.template.has_resource_properties("AWS::S3::Bucket", {
            "PublicAccessBlockConfiguration": {
                "BlockPublicAcls": True, "BlockPublicPolicy": True,
                "IgnorePublicAcls": True, "RestrictPublicBuckets": True},
            "VersioningConfiguration": {"Status": "Enabled"},
            "CorsConfiguration": {"CorsRules": Match.array_with([Match.object_like({
                "AllowedOrigins": ["https://example.invalid"], "AllowedMethods": ["POST"]})])}})
        self.template.has_resource("AWS::S3::Bucket", {"DeletionPolicy": "Retain"})

    def test_no_nat_or_compute(self):
        self.template.resource_count_is("AWS::EC2::NatGateway", 0)
        self.template.resource_count_is("AWS::EC2::Instance", 0)

    def test_reject_wildcard(self):
        with self.assertRaises(ValueError):
            CellDataStack(App(), "Bad", service_origin="https://*.example.invalid")

    def test_reject_invalid_origins(self):
        for origin in ("https://", "https://example.invalid?x=1", "https://user@example.invalid", "https://example.invalid#x", "https://example.invalid:bad", "https://example.invalid ", "http://example.invalid"):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                CellDataStack(App(), "Bad", service_origin=origin)
