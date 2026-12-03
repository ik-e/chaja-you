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
                self.assertTrue({"assignment", "evaluation"} <= ids)
                self.assertEqual(ctx["selected_optional"], [])

    def test_reused_required_sections_are_explicit_and_authorized(self):
        for task, source in (("TASK-060", "structures"), ("TASK-061", "process"),
                             ("TASK-063", "external_registry")):
            ctx = wc.task_context(task, self.cfg, self.state, self.resolved, check=True)
            self.assertIn(source, {r["id"] for r in ctx["task_required"]})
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
        with self.assertRaises(ValueError):
            wc.task_context("TASK-060", self.cfg, self.state, self.resolved,
                            select=["local_R05"], check=True)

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
                             self.state["common_design_baseline_ref"]["url"])
            self.assertTrue(ctx["application"]["preserve"])
        cfg = copy.deepcopy(self.cfg)
        cfg["tasks"]["TASK-060"]["application"]["source_ids"] = ["local_R05"]
        with self.assertRaisesRegex(ValueError, "application evidence"):
            wc.task_context("TASK-060", cfg, self.state, self.resolved, check=True)

    def test_missing_extraction_sections_do_not_fall_back(self):
        row = copy.deepcopy(self.resolved["structures"])
        row["sections"] = ["not_a_real_section"]
        with self.assertRaises(ValueError):
            wc.extract_sections(row)


if __name__ == "__main__":
    unittest.main()
