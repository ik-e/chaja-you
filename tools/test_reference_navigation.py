"""Regression tests for immutable references and live document entrypoints."""
import json
import posixpath
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit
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

    def test_materialized_design_blob_matches_source(self):
        item = {"path": self.design_pin["path"], "ref": self.design_sha,
                "blob": self.design_pin["blob"]}
        self.assertEqual(project_docs.verify_materialized_blob(item),
                         self.root / item["path"])

    def test_materialized_design_blob_rejects_checkout_change(self):
        item = {"path": self.design_pin["path"], "ref": self.design_sha,
                "blob": self.design_pin["blob"]}
        self.write(item["path"], '{"changed":true}')
        with self.assertRaisesRegex(ValueError, "materialized design blob mismatch"):
            project_docs.verify_materialized_blob(item)

    def test_materialized_design_blob_rejects_path_traversal(self):
        item = {"path": "docs/../outside.json", "ref": self.design_sha,
                "blob": self.design_pin["blob"]}
        with self.assertRaisesRegex(ValueError, "invalid local path"):
            project_docs.verify_materialized_blob(item)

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



class LiveReadingRoutesTests(unittest.TestCase):
    """Check live navigation, not the content or links of historical snapshots."""

    def test_live_entrypoint_paths(self):
        root = Path(__file__).resolve().parents[1]
        tracked = set(subprocess.check_output(
            ["git", "ls-files", "-z"], cwd=root
        ).decode("utf-8").rstrip("\0").split("\0"))
        directories = {part for name in tracked
                       for part in ("/".join(name.split("/")[:i])
                                    for i in range(1, len(name.split("/"))))}
        top = {"README.md", "PROJECT.md", "CURRENT.md", "EVAL.md",
               "docs/문서_관리_규칙.md", "docs/public/프로젝트_개요.md"}
        navigation = sorted(name for name in tracked if name in top or (
            name.endswith("/README.md") and (
                re.fullmatch(r"docs/(?!archive/)[^/]+/README\.md", name)
                or re.fullmatch(r"docs/(?:artifacts|design|human)/[^/]+/README\.md", name)
                or name == "docs/README.md"
            )
        ))
        links, fixed, missing = 0, set(), []
        for name in navigation:
            source = (root / name).read_text(encoding="utf-8")
            # Literal code samples and fenced examples are not navigation.
            source = re.sub(r"(?ms)^\s*(\x60{3,}|~{3,})[^\n]*\n.*?^\s*\1[^\n]*$", "", source)
            source = re.sub(r"\x60[^\x60\n]+\x60", "", source)
            for match in re.finditer(r"\]\(([^)\n]+)\)", source):
                raw = match.group(1).strip()
                if raw.startswith("<") and raw.endswith(">"):
                    raw = raw[1:-1]
                try:
                    url = urlsplit(raw)
                except ValueError:
                    continue
                if url.netloc == "github.com":
                    pin = re.fullmatch(
                        r"/ik-e/chaja-you/(?:blob|tree)/([0-9a-f]{40})/(.+)", url.path
                    )
                    if pin:
                        fixed.add((pin.group(1), unquote(pin.group(2))))
                    continue
                if url.scheme or url.netloc or not url.path:
                    continue
                path = unquote(url.path)
                target = (path.lstrip("/") if path.startswith("/") else
                          posixpath.normpath(posixpath.join(posixpath.dirname(name), path)))
                links += 1
                if target not in tracked and target not in directories and target != ".":
                    missing.append((name, target))
        for commit, path in sorted(fixed):
            result = subprocess.run(
                ["git", "cat-file", "-e", commit + ":" + path],
                cwd=root, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            if result.returncode:
                missing.append(("fixed revision " + commit, path))
        print(f"live-navigation: files={len(navigation)}, relative_links={links}, "
              f"unique_fixed_paths={len(fixed)}, missing={len(missing)}", flush=True)
        self.assertFalse(missing, f"missing navigation paths: {missing}")

    def test_inventory_candidate_reference_diagnostic(self):
        # A dated diagnostic, not permission to move or delete any artifact.
        root = Path(__file__).resolve().parents[1]
        inventory = json.loads((root / "docs/review/document-inventory-20261202.json")
                               .read_text(encoding="utf-8"))
        candidates = [r[1] for r in inventory["rows"]
                      if r[0] == "main" and r[5] in (
                          "REVIEW_BEFORE_MOVE", "REVIEW_BEFORE_CLASS_CHANGE")]
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8")
        hits = {path: [] for path in candidates}
        scanned, skipped = 0, 0
        for name in tracked.rstrip("\0").split("\0"):
            if name.startswith("docs/review/DOCUMENT-INVENTORY-") or name.startswith(
                    "docs/review/document-inventory-"):
                continue
            try:
                text = (root / name).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                skipped += 1
                continue
            if "\0" in text:
                skipped += 1
                continue
            scanned += 1
            for path in candidates:
                if path == name:
                    continue
                # Full path or unique basename token. Basename hits can be ambiguous;
                # the result is conservative evidence, never proof of no dependencies.
                basename = posixpath.basename(path)
                if path in text or (basename != "README.md" and basename in text):
                    hits[path].append(name)
        print("inventory-candidate-diagnostic: " + json.dumps({
            "candidates": len(candidates), "tracked_utf8_files": scanned,
            "skipped_non_text": skipped, "with_literal_hits": sum(bool(v) for v in hits.values()),
            "without_literal_hits": [k for k, v in hits.items() if not v],
            "examples": {k: v[:3] for k, v in hits.items() if v},
        }, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    unittest.main()
