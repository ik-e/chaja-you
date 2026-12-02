"""Regression tests for immutable reference navigation; temporary Git repo only."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import project_docs


class ReferenceNavigationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic Test")
        self.git("config", "user.email", "synthetic@example.invalid")
        self.write("docs/design/contract.json", "{}")
        self.design_sha = self.commit()
        self.design_pin = self.pin(self.design_sha, "docs/design/contract.json")
        self.patcher = patch.object(project_docs, "ROOT", self.root)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

    def write(self, path, content):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def pin(self, commit, path):
        return {"commit": commit, "path": path, "blob": self.git("rev-parse", commit + ":" + path)}

    def entries(self, *, wrong_submission=False, mixed=False, duplicate=False):
        pin = {"ref": self.design_sha, "path": self.design_pin["path"], "blob": self.design_pin["blob"]}
        if mixed:
            pin["ref"] = "0" * 40
        self.write("docs/dev.json", json.dumps({"design": {
            "sha": self.design_sha, "path": "docs/design/",
            "review_baseline": "RB-TEST", "pins": [pin, pin] if duplicate else [pin],
        }}))
        self.write("docs/review.md", "RB-TEST " + self.design_sha)
        self.write("docs/submission.md", "wrong" if wrong_submission else self.design_sha)
        commit = self.commit()
        return {key: self.pin(commit, path) for key, path in (
            ("development", "docs/dev.json"), ("detail_review", "docs/review.md"),
            ("submission", "docs/submission.md"),
        )}

    def test_pin_uses_commit_not_checkout(self):
        self.write("docs/design/contract.json", '{"different":true}')
        project_docs.verify_git_pin(self.design_pin)

    def test_wrong_blob(self):
        with self.assertRaisesRegex(ValueError, "blob mismatch"):
            project_docs.verify_git_pin({**self.design_pin, "blob": "0" * 40})

    def test_missing_path(self):
        with self.assertRaisesRegex(ValueError, "missing pinned object"):
            project_docs.verify_git_pin({**self.design_pin, "path": "docs/nope.json"})

    def test_path_traversal(self):
        with self.assertRaisesRegex(ValueError, "invalid pin"):
            project_docs.verify_git_pin({**self.design_pin, "path": "docs/../outside.json"})

    def test_noncommit_ref(self):
        with self.assertRaisesRegex(ValueError, "expected commit"):
            project_docs.verify_git_pin({**self.design_pin, "commit": self.design_pin["blob"]})

    def test_linked_baselines(self):
        project_docs.verify_development_design_links(self.entries())

    def test_wrong_submission_baseline(self):
        with self.assertRaisesRegex(ValueError, "baseline mismatch"):
            project_docs.verify_development_design_links(self.entries(wrong_submission=True))

    def test_mixed_design_revision(self):
        with self.assertRaisesRegex(ValueError, "mixed development design baseline"):
            project_docs.verify_development_design_links(self.entries(mixed=True))

    def test_duplicate_manifest_pin(self):
        with self.assertRaisesRegex(ValueError, "empty or duplicate"):
            project_docs.verify_development_design_links(self.entries(duplicate=True))


if __name__ == "__main__":
    unittest.main()
