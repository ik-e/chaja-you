"""Offline assertions; no AWS calls."""
import unittest
from aws_cdk import App
from aws_cdk.assertions import Template, Match
from release_identity import ReleaseIdentityStack

class ReleaseIdentityTests(unittest.TestCase):
    def test_release_boundary(self):
        t = Template.from_stack(ReleaseIdentityStack(App(), "Release", create_provider=True))
        t.resource_count_is("AWS::IAM::OIDCProvider", 1)
        t.resource_count_is("AWS::IAM::Role", 1)
        t.resource_count_is("AWS::IAM::AccessKey", 0)
        t.has_resource_properties("AWS::ECR::Repository", {
            "ImageTagMutability": "IMMUTABLE",
            "ImageScanningConfiguration": {"ScanOnPush": True}})
        t.has_resource("AWS::ECR::Repository", {"DeletionPolicy": "Retain"})
        t.has_resource_properties("AWS::IAM::Role", {
            "AssumeRolePolicyDocument": {"Statement": Match.array_with([
                Match.object_like({"Action": "sts:AssumeRoleWithWebIdentity",
                    "Condition": {"StringEquals": {
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                        "token.actions.githubusercontent.com:sub": "repo:ik-e/chaja-you:environment:image-publish"}}})])}})

    def test_import_existing_provider(self):
        t = Template.from_stack(ReleaseIdentityStack(App(), "Imported",
            provider_arn="arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"))
        t.resource_count_is("AWS::IAM::OIDCProvider", 0)
        t.resource_count_is("AWS::IAM::Role", 1)

    def test_explicit_provider_mode_required(self):
        with self.assertRaises(ValueError):
            ReleaseIdentityStack(App(), "Missing")
        with self.assertRaises(ValueError):
            ReleaseIdentityStack(App(), "Both", create_provider=True,
                provider_arn="arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com")

    def test_import_rejects_malformed_provider_arn(self):
        for arn in (
            "not-an-arn:oidc-provider/token.actions.githubusercontent.com",
            "arn:aws:iam::123:oidc-provider/token.actions.githubusercontent.com",
            "arn:aws:iam::123456789012:oidc-provider/attacker.example.com",
        ):
            with self.subTest(arn=arn), self.assertRaises(ValueError):
                ReleaseIdentityStack(App(), "InvalidImport", provider_arn=arn)
