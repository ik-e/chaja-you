"""Task reading boundaries, explicit reuse and selective extraction on live pins."""
import copy
import unittest
from collections import Counter
from unittest.mock import patch

import work_context as wc


class WorkContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg, cls.state, cls.resolved = wc.resolve_registry()

    def test_assignment_and_sv_required_for_all_active_owners(self):
        for task in self.state["active_task_ids"]:
            with self.subTest(task=task):
                ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
                ids = {r["id"] for r in ctx["common_required"]}
                if self.cfg["phase_ref"].endswith("/PHASE-20261216-01.md"):
                    self.assertTrue({"planning", "common", "scope", "policy", "copies"} <= ids)
                    self.assertTrue(any("HRESP-20261216-01" in p for p in ctx["live_required"]))
                    self.assertNotIn("assignment", ids)
                elif self.cfg.get("implementation_baseline_ref"):
                    self.assertEqual(ids, {"planning"})
                    for path in (
                        self.cfg["implementation_baseline_ref"],
                        "docs/design/api/IMPLEMENTATION-WORK-ALLOCATION.md",
                        "product/lesson-registration-next/README.md",
                    ):
                        self.assertIn(path, ctx["live_required"])
                    self.assertFalse(any("HRESP-20261216-01" in path or
                                         "product/lesson-registration/" in path
                                         for path in ctx["live_required"]))
                else:
                    self.assertTrue({"assignment", "evaluation"} <= ids)
                self.assertEqual(ctx["selected_optional"], [])

    def test_design_phase_routes_the_assigned_instructor_originals(self):
        if not self.cfg["phase_ref"].endswith("/PHASE-20261216-01.md"):
            self.skipTest("December 16 design assignment is not active")
        expected = {"TASK-071": (2, {"/Step2/"}),
                    "TASK-072": (4, {"/Step3/", "/Step4/"}),
                    "TASK-073": (4, {"/Step3/", "/Step4/"}),
                    "TASK-074": (4, {"/Step3/", "/Step4/"})}
        for task in self.state["active_task_ids"]:
            self.assertIn(task, expected)
            count, steps = expected[task]
            with self.subTest(task=task):
                ctx = wc.task_context(task, self.cfg, self.state, self.resolved)
                guides = ctx["instructor_guides"]
                self.assertEqual(len(guides), count)
                self.assertEqual({step for p in guides for step in steps if step in p}, steps)
                self.assertTrue(all(any(step in p for step in steps) for p in guides))
                self.assertTrue(set(guides) <= set(ctx["live_required"]))
                self.assertTrue(all(wc.safe_path(p).is_file() for p in guides))
                self.assertEqual(ctx["selected_optional"], [])

    def test_reused_required_sections_are_explicit_and_authorized(self):
        required_ids = set()
        for task in self.state["active_task_ids"]:
            ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
            required_ids.update(r["id"] for r in ctx["task_required"])
        reused_required = [source for source in required_ids & self.resolved.keys()
                           if self.resolved[source].get("role") == "REUSED_SOURCE"]
        if self.cfg["phase_ref"].endswith("/PHASE-20261216-01.md") or self.cfg.get("implementation_baseline_ref"):
            self.assertFalse(reused_required)
        else:
            self.assertTrue(reused_required)
        for source in reused_required:
            row = self.resolved[source]
            self.assertEqual(row["role"], "REUSED_SOURCE")
            wc.validate_reuse_authority(row, self.resolved)

    def test_no_old_archive_as_default(self):
        with self.assertRaises(ValueError):
            wc.validate_default(self.resolved["platform_field_trace"])
        with self.assertRaises(ValueError):
            wc.validate_default(self.resolved["legacy_wire"])

    def test_no_undeclared_historical_reuse(self):
        row = copy.deepcopy(self.resolved["structures"])
        del row["reuse_authority"]
        with self.assertRaises(ValueError):
            wc.validate_default(row)

    def test_wrong_authority_pointer_rejected(self):
        row = copy.deepcopy(self.resolved["structures"])
        row["reuse_authority"]["pointer"] = ["active_files", "exchange"]
        with self.assertRaises(ValueError):
            wc.validate_reuse_authority(row, self.resolved)

    def test_inactive_or_other_role_source_rejected(self):
        with self.assertRaises(ValueError):
            wc.task_context("TASK-050", self.cfg, self.state, self.resolved, check=True)
        task = self.state["active_task_ids"][0]
        item = self.cfg["tasks"][task]
        other_local = next("local_" + role for role in ("R01", "R02", "R03", "R04", "R05")
                           if role != item["owner"] and "local_" + role not in
                           {source for group in item["optional"] for source in group["ids"]})
        for source in (other_local, "not_a_registered_source"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                wc.task_context(task, self.cfg, self.state, self.resolved,
                                select=[source], check=True)

    def test_structures_extract_only_field_catalog(self):
        result = wc.extract_sections(self.resolved["structures"])
        self.assertEqual(set(result), {"field_catalog"})
        self.assertIn("lesson.title", result["field_catalog"])
        self.assertNotIn("schemas", result)

    def test_archive_trace_only_seven_current_platforms(self):
        row = self.resolved["platform_field_trace"]
        result = wc.extract_sections(row)
        self.assertEqual(set(result), {"rows"})
        self.assertEqual({r["platform"] for r in result["rows"]},
                         set(row["row_filter"]["values"]))
        # The pinned trace's filename is historical; its actual rows already
        # cover precisely the seven active platform groups. Do not infer nine.
        self.assertEqual(Counter(r["platform"] for r in result["rows"]), {
            "kmong": 63, "taling": 44, "soomgo": 29, "prompie": 35,
            "mule": 40, "hiphopplaya": 18, "hiphople": 14,
        })
        # Prove the filter excludes unrelated rows with a separate negative input.
        original = wc.read_source_json(row)
        contaminated = {**original, "rows": original["rows"] + [
            {"platform": "out_of_scope", "label": "synthetic exclusion test"}
        ]}
        with patch.object(wc, "read_source_json", return_value=contaminated):
            self.assertEqual(wc.extract_sections(row), result)

    def test_registry_extract_excludes_legacy_wire(self):
        result = wc.extract_sections(self.resolved["external_registry"])
        self.assertEqual(len(result["goals"]), 34)
        self.assertEqual(len(result["supplemental"]), 8)
        self.assertNotIn("existing_wire", result)
        self.assertTrue(all(g["actual_support"] == "HOLD" for g in result["goals"]))

    def test_in_place_history_not_in_default_routes(self):
        protected = set(self.cfg["_protected_history_paths"])
        self.assertTrue(protected)
        for task in self.state["active_task_ids"]:
            ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
            paths = set(ctx["live_required"])
            for row in ctx["common_required"] + ctx["task_required"]:
                paths.update((row["path"], row.get("local_path")))
            self.assertFalse(paths & protected)
        row = copy.deepcopy(self.resolved["planning"])
        row["path"] = sorted(protected)[0]
        with self.assertRaisesRegex(ValueError, "in-place history"):
            wc.validate_default(row, protected)

    def test_actual_default_selection_only_checks_mandatory_sources(self):
        for task in self.state["active_task_ids"]:
            with self.subTest(task=task):
                with patch.object(wc, "verify_source", wraps=wc.verify_source) as verify:
                    ctx = wc.task_context(task, self.cfg, self.state, self.resolved)
                expected = {r["id"] for r in ctx["common_required"] + ctx["task_required"]}
                self.assertEqual({call.args[0]["id"] for call in verify.call_args_list}, expected)
                self.assertEqual(ctx["selected_optional"], [])
                for row in ctx["common_required"] + ctx["task_required"]:
                    if row.get("sections"):
                        self.assertEqual(row["read_scope"], "declared_sections")
                        self.assertEqual(row["read"], f"python tools/work_context.py --task {task} --extract {row['id']}")

    def test_each_task_has_effective_application_and_authority(self):
        for task in self.state["active_task_ids"]:
            ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
            self.assertIn(ctx["application"]["assignment_baseline_role"],
                          ("historical_assignment", "current"))
            self.assertEqual(ctx["application"]["current_baseline"],
                             self.cfg.get("_implementation_baseline_url",
                                          self.state["common_design_baseline_ref"]["url"]))
            self.assertTrue(ctx["application"]["preserve"])
        cfg = copy.deepcopy(self.cfg)
        task = self.state["active_task_ids"][0]
        cfg["tasks"][task]["application"]["source_ids"] = ["local_R05"]
        with self.assertRaisesRegex(ValueError, "application evidence"):
            wc.task_context(task, cfg, self.state, self.resolved, check=True)

    def test_missing_legacy_assignment_pin_uses_current_but_unknown_pin_rejected(self):
        task = self.state["active_task_ids"][0]
        path = f"docs/artifacts/tasks/{task}.json"
        original = wc.load(path)
        for pin in (None, "https://example.invalid/unknown-assignment"):
            record = copy.deepcopy(original)
            record["traceability"] = record.get("traceability") or {}
            if pin is None:
                record["traceability"].pop("common_baseline_url", None)
            else:
                record["traceability"]["common_baseline_url"] = pin
            with self.subTest(pin=pin), patch.object(wc, "load", return_value=record):
                if pin is None:
                    ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
                    self.assertEqual(ctx["application"]["assignment_baseline_role"], "current")
                else:
                    with self.assertRaisesRegex(ValueError, "unknown task assignment baseline"):
                        wc.task_context(task, self.cfg, self.state, self.resolved, check=True)

    def test_external_signals_are_optional_for_each_active_task(self):
        source = "external_environment_signals"
        for task in self.state["active_task_ids"]:
            with self.subTest(task=task):
                default = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
                required = {r["id"] for r in default["common_required"] + default["task_required"]}
                self.assertNotIn(source, required)
                self.assertEqual(default["selected_optional"], [])
                if self.cfg["phase_ref"].endswith("/PHASE-20261216-01.md"):
                    if not any(source in g["ids"] for g in default["optional_triggers"]):
                        with self.assertRaises(ValueError):
                            wc.task_context(task, self.cfg, self.state, self.resolved, select=[source])
                        continue
                self.assertTrue(any(source in g["ids"] and g.get("required_when")
                                    for g in default["optional_triggers"]) or self.cfg.get("implementation_baseline_ref")
                                and any(source in g["ids"] for g in default["optional_triggers"]))
                selected = wc.task_context(task, self.cfg, self.state, self.resolved, select=[source])
                self.assertEqual([r["id"] for r in selected["selected_optional"]], [source])
                self.assertEqual(selected["selected_optional"][0]["read_scope"], "declared_sections")

    def test_external_signals_cannot_be_default_authority(self):
        source = self.resolved["external_environment_signals"]
        self.assertEqual(source["role"], "EXTERNAL_EVIDENCE")
        with self.assertRaisesRegex(ValueError, "unapproved default role"):
            wc.validate_default(source)
        wc.verify_source(source, check_pin=True)
        self.assertIn("HRESP-20261204-05", self.cfg["policy"]["execution_authority"])

    def test_external_signals_extract_preserves_counterevidence_and_limits(self):
        result = wc.extract_sections(self.resolved["external_environment_signals"])
        self.assertEqual(set(result), {"checked_on", "sources", "observations", "assessment",
                                      "revisit_triggers", "verification"})
        ids = {x["id"] for x in result["sources"]}
        directions = {x["direction"] for x in result["observations"]}
        self.assertIn("POSITIVE", directions)
        self.assertIn("COUNTER_SIGNAL", directions)
        self.assertTrue(all(set(x["source_ids"]) <= ids and x["not_proven"]
                            for x in result["observations"]))
        self.assertTrue(result["assessment"]["not_authority"])
        self.assertTrue(result["revisit_triggers"])

    def test_missing_extraction_sections_do_not_fall_back(self):
        row = copy.deepcopy(self.resolved["structures"])
        row["sections"] = ["not_a_real_section"]
        with self.assertRaises(ValueError):
            wc.extract_sections(row)


if __name__ == "__main__":
    unittest.main()
