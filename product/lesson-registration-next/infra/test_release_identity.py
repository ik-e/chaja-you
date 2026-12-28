"""Offline assertions; no AWS calls."""

import json
import unittest

from aws_cdk import App
from aws_cdk.assertions import Match, Template
from release_identity import ReleaseIdentityStack


class ReleaseIdentityTests(unittest.TestCase):
    def test_release_boundary(self):
        t = Template.from_stack(ReleaseIdentityStack(App(), "Release", create_provider=True))
        t.resource_count_is("AWS::IAM::OIDCProvider", 1)
        t.resource_count_is("AWS::IAM::Role", 2)
        t.resource_count_is("AWS::IAM::AccessKey", 0)
        t.has_resource_properties(
            "AWS::ECR::Repository",
            {"ImageTagMutability": "IMMUTABLE", "ImageScanningConfiguration": {"ScanOnPush": True}},
        )
        t.has_resource("AWS::ECR::Repository", {"DeletionPolicy": "Retain"})
        t.has_resource_properties(
            "AWS::IAM::Role",
            {
                "AssumeRolePolicyDocument": {
                    "Statement": Match.array_with(
                        [
                            Match.object_like(
                                {
                                    "Action": "sts:AssumeRoleWithWebIdentity",
                                    "Condition": {
                                        "StringEquals": {
                                            "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                                            "token.actions.githubusercontent.com:sub": "repo:ik-e@76809136/chaja-you@1452829479:environment:dev-image-publish",
                                        }
                                    },
                                }
                            )
                        ]
                    )
                }
            },
        )
        resources = t.to_json()["Resources"]
        roles = [
            (key, value["Properties"])
            for key, value in resources.items()
            if value["Type"] == "AWS::IAM::Role"
        ]
        subjects = {
            role["AssumeRolePolicyDocument"]["Statement"][0]["Condition"]["StringEquals"][
                "token.actions.githubusercontent.com:sub"
            ]: (logical_id, role)
            for logical_id, role in roles
        }
        self.assertEqual(
            set(subjects),
            {
                "repo:ik-e@76809136/chaja-you@1452829479:environment:dev-image-publish",
                "repo:ik-e@76809136/chaja-you@1452829479:environment:dev-deployment",
            },
        )

        def statements_for(subject):
            role_id, _ = subjects[subject]
            role_ref = {"Ref": role_id}
            return [
                statement
                for resource in resources.values()
                if resource["Type"] == "AWS::IAM::Policy"
                and role_ref in resource["Properties"]["Roles"]
                for statement in resource["Properties"]["PolicyDocument"]["Statement"]
            ]

        publisher_actions = [
            action
            for statement in statements_for("repo:ik-e@76809136/chaja-you@1452829479:environment:dev-image-publish")
            for action in (
                statement["Action"]
                if isinstance(statement["Action"], list)
                else [statement["Action"]]
            )
        ]
        self.assertIn("ecr:PutImage", publisher_actions)
        self.assertIn("ecr:BatchGetImage", publisher_actions)
        pull_manifest = next(s for s in statements_for("repo:ik-e@76809136/chaja-you@1452829479:environment:dev-image-publish") if "ecr:BatchGetImage" in s["Action"])
        self.assertNotEqual(pull_manifest["Resource"], "*")
        self.assertFalse(any(action.startswith("ssm:") for action in publisher_actions))
        deploy_statements = statements_for("repo:ik-e@76809136/chaja-you@1452829479:environment:dev-deployment")
        sends = [s for s in deploy_statements if s["Action"] == "ssm:SendCommand"]
        document_send = next(
            s for s in sends if "document/ChajaYou-DevCell01-Deploy" in json.dumps(s["Resource"])
        )
        instance_send = next(s for s in sends if "instance/*" in json.dumps(s["Resource"]))
        self.assertNotIn("Condition", document_send)
        self.assertEqual(
            instance_send["Condition"]["StringEquals"]["ssm:resourceTag/Cell"], "cell-01-dev"
        )
        self.assertNotIn("document/", json.dumps(instance_send["Resource"]))
        self.assertNotIn("instance/", json.dumps(document_send["Resource"]))
        all_actions = [
            action
            for statement in deploy_statements
            for action in (
                statement["Action"]
                if isinstance(statement["Action"], list)
                else [statement["Action"]]
            )
        ]
        self.assertNotIn("ecr:PutImage", all_actions)
        self.assertNotIn("ssm:GetParameter", all_actions)
        self.assertNotIn("iam:PassRole", all_actions)

    def test_import_existing_provider(self):
        t = Template.from_stack(
            ReleaseIdentityStack(
                App(),
                "Imported",
                provider_arn="arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com",
            )
        )
        t.resource_count_is("AWS::IAM::OIDCProvider", 0)
        t.resource_count_is("AWS::IAM::Role", 2)

    def test_explicit_provider_mode_required(self):
        with self.assertRaises(ValueError):
            ReleaseIdentityStack(App(), "Missing")
        with self.assertRaises(ValueError):
            ReleaseIdentityStack(
                App(),
                "Both",
                create_provider=True,
                provider_arn="arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com",
            )

    def test_import_rejects_malformed_provider_arn(self):
        for arn in (
            "not-an-arn:oidc-provider/token.actions.githubusercontent.com",
            "arn:aws:iam::123:oidc-provider/token.actions.githubusercontent.com",
            "arn:aws:iam::123456789012:oidc-provider/attacker.example.com",
        ):
            with self.subTest(arn=arn), self.assertRaises(ValueError):
                ReleaseIdentityStack(App(), "InvalidImport", provider_arn=arn)
