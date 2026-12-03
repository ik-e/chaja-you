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

    def test_historical_response_collisions_use_exact_paths(self):
        first = "docs/human/responses/HRESP-20261201-01_first.md"
        second = "docs/human/responses/HRESP-20261201-01_second.md"
        for path in (first, second):
            self.write(path, "# Historical input")
        state = {"human_input": {"responses_dir": "docs/human/responses",
                                 "legacy_response_id_collisions": {"HRESP-20261201-01": [first, second]}},
                 "confirmed_provenance": [{"source_id": "HRESP-20261201-01", "source_ref": second}]}
        self.assertEqual(project_docs.validate_response_identities(state),
                         {"HRESP-20261201-01": [first, second]})
        self.write("docs/human/responses/HRESP-20261201-01_new.md", "# New duplicate")
        with self.assertRaisesRegex(ValueError, "collision drift"):
            project_docs.validate_response_identities(state)

    def test_response_provenance_requires_matching_full_path(self):
        path = "docs/human/responses/HRESP-20261203-01_input.md"
        self.write(path, "# Input")
        state = {"human_input": {"responses_dir": "docs/human/responses"},
                 "confirmed_provenance": [{"source_id": "HRESP-20261203-02", "source_ref": path}]}
        with self.assertRaisesRegex(ValueError, "identity/provenance mismatch"):
            project_docs.validate_response_identities(state)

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

    def test_current_profile_amendment_is_exact_and_fixture_only(self):
        path = "docs/artifacts/design/lesson-registration-20261124/platform-profiles-v2.json"
        authority = "docs/human/responses/HRESP-TEST.md"
        def profile(minutes, environment="mock"):
            return {"profiles": [{"platform": "kmong", "environment": environment,
                                  "fixture_rules": {"minutes": minutes, "work_days": [7],
                                                    "revision_counts": [0], "note": "MOCK"}}]}
        self.write(path, json.dumps(profile([90])))
        old = self.commit()
        manifest = {"source_commit": old, "inventory": [{"path": path, "sha": self.pin(old, path)["blob"]}]}
        self.write(path, json.dumps(profile([60, 90])))
        revised = self.commit()
        pin = self.pin(revised, path)
        self.write(authority, "# R01")
        workspace = "product/lesson-registration/WORKSPACE.json"
        self.write(workspace, json.dumps({"pins": [pin]}))
        with self.assertRaisesRegex(ValueError, "lacks R01 reference"):
            project_docs.current_lesson_design_inventory(manifest)
        self.write(workspace, json.dumps({"pins": [{**pin, "amendment_ref": authority}]}))
        self.assertEqual(project_docs.current_lesson_design_inventory(manifest)[path], pin["blob"])
        self.assertNotEqual(manifest["inventory"][0]["sha"], pin["blob"])
        self.write(path, json.dumps({**profile([60, 90]), "unrelated": True}))
        changed = self.commit()
        self.write(workspace, json.dumps({"pins": [{**self.pin(changed, path), "amendment_ref": authority}]}))
        with self.assertRaisesRegex(ValueError, "exceeds delegated MOCK choices"):
            project_docs.current_lesson_design_inventory(manifest)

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


    def test_design_history_reference_diagnostic(self):
        """Conservative read-only diagnostic, not a deletion or adoption gate."""
        root = Path(__file__).resolve().parents[1]
        placement = json.loads((root / "docs/design/lesson-registration/WORKING-BASELINE-20261202.json")
                               .read_text(encoding="utf-8"))
        archive = json.loads((root / "docs/archive/design-history-20261202/manifest.json")
                             .read_text(encoding="utf-8"))
        current = {x["path"]: x["role"] for x in placement["working"]}
        history = {x["path"] for x in placement["working"] if x["role"] == "HISTORY"}
        previous = {x["path"] for x in archive["retained_prior_archive_candidates"]}
        relocated = {x["source_path"] for x in archive["archive"]
                     if x.get("disposition") == "RELOCATED_FROM_WORKING_PATH"}
        candidates = history | previous | relocated
        # Explicitly exclude only classification ledgers from reference evidence.
        ledgers = {"docs/design/lesson-registration/WORKING-BASELINE-20261202.json",
                   "docs/archive/design-history-20261202/manifest.json",
                   "docs/review/DOCUMENT-INVENTORY-20261202.md",
                   "docs/review/document-inventory-20261202.json"}
        tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8")
        basename_groups = {}
        for name in tracked.rstrip("\0").split("\0"):
            basename_groups.setdefault(posixpath.basename(name), []).append(name)
        hits = {p: {"local_link": set(), "full_path": set(), "unique_basename": set(),
                    "ambiguous_basename": set(), "pinned_link": set(),
                    "historical_source": set(), "tool_or_code": set()} for p in sorted(candidates)}
        scanned, skipped = 0, 0
        for name in tracked.rstrip("\0").split("\0"):
            if name in ledgers:
                continue
            try:
                source = (root / name).read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                skipped += 1
                continue
            if "\0" in source:
                skipped += 1
                continue
            scanned += 1
            old_source = name in candidates or name.startswith("docs/archive/")
            code = name.startswith(("tools/", ".github/", "product/", "prototype/")) and name.endswith(
                (".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".sh", ".yml", ".yaml", ".sql"))
            # Markdown links can resolve a sibling without spelling the full path.
            # Immutable GitHub links are provenance rather than live path dependencies.
            for match in re.finditer(r"\]\(([^)\n]+)\)", source):
                raw = match.group(1).strip()
                if raw.startswith("<") and raw.endswith(">"):
                    raw = raw[1:-1]
                try:
                    url = urlsplit(raw)
                except ValueError:
                    continue
                if url.netloc == "github.com":
                    pin = re.fullmatch(r"/ik-e/chaja-you/(?:blob|tree)/([0-9a-f]{40})/(.+)", url.path)
                    if pin and unquote(pin.group(2)) in hits:
                        hits[unquote(pin.group(2))]["pinned_link"].add(name)
                    continue
                if url.scheme or url.netloc or not url.path:
                    continue
                path = unquote(url.path)
                target = (path.lstrip("/") if path.startswith("/") else
                          posixpath.normpath(posixpath.join(posixpath.dirname(name), path)))
                if target in hits and target != name:
                    hits[target]["historical_source" if old_source else "local_link"].add(name)
            for path in candidates:
                if path == name:
                    continue
                basename = posixpath.basename(path)
                if path in source:
                    kind = "full_path"
                elif basename == "README.md" or basename not in source:
                    continue
                else:
                    # Filename-only mentions can be ambiguous, even when currently unique.
                    kind = "unique_basename" if len(basename_groups.get(basename, [])) == 1 else "ambiguous_basename"
                if old_source:
                    hits[path]["historical_source"].add(name)
                else:
                    hits[path][kind].add(name)
                    if code:
                        hits[path]["tool_or_code"].add(name)
        def summarize(path):
            categories = hits[path]
            return {
                "path": path,
                "group": ("relocated_history" if path in relocated else
                          "new_group_history" if path in history else "previous_archive_candidate"),
                "counts": {k: len(v) for k, v in categories.items()},
                "examples": {k: sorted(v)[:4] for k, v in categories.items() if v},
            }
        print("design-history-reference-diagnostic: " + json.dumps({
            "candidates": len(candidates), "new_group_history": len(history),
            "previous_archive_candidates": len(previous), "relocated_history": len(relocated),
            "tracked_utf8_files": scanned, "skipped_non_text": skipped,
            "rows": [summarize(p) for p in sorted(candidates)],
            "limits": "literal and Markdown path diagnostic; dynamic references, directory links, owner usage and unmerged branches are not proved absent",
        }, ensure_ascii=False), flush=True)
        self.assertEqual(len(history), len([x for x in placement["working"] if x["role"] == "HISTORY"]))
        self.assertEqual(len(previous), len(archive["retained_prior_archive_candidates"]))
        self.assertFalse(relocated & (history | previous))
        self.assertFalse([p for p in relocated if (root / p).exists()])


if __name__ == "__main__":
    unittest.main()
