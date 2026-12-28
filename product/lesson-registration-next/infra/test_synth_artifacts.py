"""Inspect the actual CDK CI templates rather than only in-memory stacks."""

import json
from pathlib import Path
import unittest


class SynthArtifactTests(unittest.TestCase):
    def setUp(self):
        self.out = Path(__file__).parent / "cdk.out"

    def template(self, stack: str) -> dict:
        path = self.out / f"{stack}.template.json"
        self.assertTrue(path.is_file(), f"missing CDK synth artifact: {path.name}")
        return json.loads(path.read_text(encoding="utf-8"))

    def test_dev_stack_artifacts_and_fixed_boundaries(self):
        data = self.template("DevCell01Data")
        ingress = self.template("DevCell01Ingress")
        runtime = self.template("DevCell01Runtime")
        identity = self.template("DevReleaseIdentity")
        for template in (data, ingress, runtime, identity):
            self.assertNotIn("Prod", json.dumps(template))
            self.assertNotIn("production", json.dumps(template).lower())
            self.assertNotIn("BootstrapVersion", template.get("Parameters", {}))
            self.assertNotIn("CheckBootstrapVersion", template.get("Rules", {}))

        resources = runtime["Resources"].values()
        self.assertTrue(any(r["Type"] == "AWS::SSM::Document" for r in resources))
        self.assertTrue(any(r["Type"] == "AWS::EC2::EIPAssociation" for r in resources))
        self.assertTrue(any(r["Type"] == "AWS::EC2::EIP" for r in data["Resources"].values()))
        self.assertTrue(any(r["Type"] == "AWS::SNS::Topic" for r in data["Resources"].values()))
        self.assertTrue(any(r["Type"] == "AWS::EC2::SecurityGroupIngress" for r in resources))

        identities = identity["Resources"]
        self.assertEqual(sum(r["Type"] == "AWS::IAM::OIDCProvider" for r in identities.values()), 1)
        repo = next(r for r in identities.values() if r["Type"] == "AWS::ECR::Repository")
        self.assertEqual(repo["Properties"]["RepositoryName"], "chaja-you-dev")
        self.assertEqual(repo["Properties"]["ImageTagMutability"], "IMMUTABLE")
        subjects = [
            json.dumps(r["Properties"].get("AssumeRolePolicyDocument", {}))
            for r in identities.values()
            if r["Type"] == "AWS::IAM::Role"
        ]
        self.assertTrue(any("environment:dev-image-publish" in s for s in subjects))
        self.assertTrue(any("environment:dev-deployment" in s for s in subjects))
        self.assertNotIn("repository:ik-e/chaja-you:ref:refs/heads/main", json.dumps(identity))

        distribution = next(
            r["Properties"]["DistributionConfig"]
            for r in ingress["Resources"].values()
            if r["Type"] == "AWS::CloudFront::Distribution"
        )
        self.assertTrue(any("/login/index.html" in json.dumps(r) for r in ingress["Resources"].values()))
        self.assertEqual(len(distribution["CacheBehaviors"]), 15)


if __name__ == "__main__":
    unittest.main()
