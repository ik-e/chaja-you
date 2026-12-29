"""Offline assertions for the Cell01 S3/OAC/CloudFront candidate."""

import unittest
import json
from pathlib import Path

from aws_cdk import App
from aws_cdk.assertions import Match, Template
from cell_ingress import CellIngressStack


class CellIngressTests(unittest.TestCase):
    def setUp(self):
        self.template = Template.from_stack(CellIngressStack(App(), "Ingress"))
        self.resources = self.template.to_json()["Resources"]
        self.distribution = next(
            r["Properties"]["DistributionConfig"]
            for r in self.resources.values()
            if r["Type"] == "AWS::CloudFront::Distribution"
        )

    def test_static_assets_are_private_and_oac_signed(self):
        self.template.has_resource_properties(
            "AWS::S3::Bucket",
            {
                "PublicAccessBlockConfiguration": Match.object_like(
                    {
                        "BlockPublicAcls": True,
                        "BlockPublicPolicy": True,
                        "IgnorePublicAcls": True,
                        "RestrictPublicBuckets": True,
                    }
                ),
                "VersioningConfiguration": {"Status": "Enabled"},
            },
        )
        self.template.has_resource_properties(
            "AWS::CloudFront::OriginAccessControl",
            {
                "OriginAccessControlConfig": {
                    "OriginAccessControlOriginType": "s3",
                    "SigningBehavior": "always",
                    "SigningProtocol": "sigv4",
                }
            },
        )
        self.template.has_resource_properties(
            "AWS::S3::BucketPolicy",
            {
                "PolicyDocument": Match.object_like(
                    {
                        "Statement": Match.array_with(
                            [
                                Match.object_like(
                                    {
                                        "Principal": {"Service": "cloudfront.amazonaws.com"},
                                        "Action": "s3:GetObject",
                                        "Condition": {
                                            "StringEquals": {"AWS:SourceArn": Match.any_value()}
                                        },
                                    }
                                )
                            ]
                        )
                    }
                )
            },
        )

    def test_default_viewer_route_is_static_https(self):
        default = self.distribution["DefaultCacheBehavior"]
        self.assertEqual(default["AllowedMethods"], ["GET", "HEAD"])
        self.assertEqual(default["ViewerProtocolPolicy"], "redirect-to-https")
        self.assertEqual(default["TargetOriginId"], "private-static-assets")
        self.assertEqual(default["FunctionAssociations"][0]["EventType"], "viewer-request")
        self.assertIn("/login/index.html", json.dumps(self.resources))
        self.assertIn("request.uri === '/login/'", json.dumps(self.resources))

    def test_dynamic_routes_are_https_uncached_and_forward_viewer_state(self):
        behaviors = self.distribution["CacheBehaviors"]
        paths = {item["PathPattern"] for item in behaviors}
        self.assertEqual(
            paths,
            {
                "/auth/*",
                "/account",
                "/account/*",
                "/lessons",
                "/lessons/*",
                "/platforms",
                "/preparations",
                "/external-targets/*",
                "/executions",
                "/works/*",
                "/imports",
                "/materials/*",
                "/viewer/*",
                "/health",
                "/ready",
            },
        )
        for behavior in behaviors:
            self.assertEqual(behavior["ViewerProtocolPolicy"], "https-only")
            self.assertEqual(
                behavior["AllowedMethods"],
                ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"],
            )
            self.assertEqual(behavior["CachePolicyId"], "4135ea2d-6df8-44a3-9df3-4b5a84be39ad")
            self.assertEqual(
                behavior["OriginRequestPolicyId"], "b689b0a8-53d0-40ab-baf2-68738e2966ac"
            )

    def test_all_openapi_operations_and_health_checks_reach_api_origin(self):
        behaviors = self.distribution["CacheBehaviors"]
        paths = {item["PathPattern"] for item in behaviors}
        spec_path = Path(__file__).parents[1] / "backend" / "app" / "schemas" / "openapi-v17.5.json"
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        operations = [
            (method, path)
            for path, methods in spec["paths"].items()
            for method in methods
            if method in {"get", "post", "put", "patch", "delete"}
        ]
        self.assertTrue(operations, "OpenAPI must contain product operations")
        self.assertIn(("post", "/works/{work_id}/targets/{goal_index}/cancel-login"), operations)
        for method, path in operations:
            behavior = next((item for item in behaviors
                if path == item["PathPattern"] or (item["PathPattern"].endswith("/*")
                    and path.startswith(item["PathPattern"][:-1]))), None)
            with self.subTest(method=method, path=path):
                self.assertIsNotNone(behavior, f"OpenAPI path is not routed to the API origin: {path}")
                self.assertEqual(behavior["TargetOriginId"], "trusted-caddy-origin")
                self.assertIn(method.upper(), behavior["AllowedMethods"])
        self.assertIn("/health", paths)
        self.assertIn("/ready", paths)

    def test_origin_requires_tls_and_secret_parameter_is_no_echo(self):
        origin = next(
            item for item in self.distribution["Origins"] if item["Id"] == "trusted-caddy-origin"
        )
        self.assertEqual(origin["CustomOriginConfig"]["OriginProtocolPolicy"], "https-only")
        self.assertEqual(origin["CustomOriginConfig"]["OriginSSLProtocols"], ["TLSv1.2"])
        self.assertEqual(
            origin["OriginCustomHeaders"],
            [{"HeaderName": "X-Chaja-Origin-Secret", "HeaderValue": {"Ref": "OriginHeaderSecret"}}],
        )
        self.assertEqual(
            origin["DomainName"], {"Fn::ImportValue": "DevCell01Data-OriginHostname"}
        )
        self.assertNotIn("OriginDomain", self.template.to_json().get("Parameters", {}))
        self.template.has_parameter(
            "OriginHeaderSecret",
            {
                "NoEcho": True,
                "MinLength": 43,
                "MaxLength": 43,
                "AllowedPattern": "[A-Za-z0-9_-]{43}",
            },
        )


if __name__ == "__main__":
    unittest.main()
