"""Progress is an independent report, not an execution or completion authority."""
import copy
import unittest
import member_status as ms


class MemberStatusTests(unittest.TestCase):
    def setUp(self):
        self.state, self.tasks = ms.read_context()
        self.report = {"schema_version": 1, "owner": "R03", "reported_on": "2026-12-03",
                       "origin": "synthetic", "work": [{"task_id": "TASK-061", "status": "working",
                       "summary": "계약 검토", "next": "시험", "blockers": [], "evidence_refs": []}]}

    def test_all_actual_reports(self):
        for owner in ms.OWNERS:
            ms.validate_report(ms.load(ms.report_path(owner)), owner, self.tasks)

    def test_other_owner_or_unknown_task_rejected(self):
        for task in ("TASK-060", "TASK-999999"):
            report = copy.deepcopy(self.report)
            report["work"][0]["task_id"] = task
            with self.assertRaises(ValueError):
                ms.validate_report(report, "R03", self.tasks)

    def test_unreported_cannot_contain_claim(self):
        report = copy.deepcopy(self.report)
        report["reported_on"] = None
        with self.assertRaises(ValueError):
            ms.validate_report(report, "R03", self.tasks)

    def test_completed_and_blocked_require_evidence_or_reason(self):
        for status in ("reported_done", "blocked"):
            report = copy.deepcopy(self.report)
            report["work"][0]["status"] = status
            with self.assertRaises(ValueError):
                ms.validate_report(report, "R03", self.tasks)

    def test_separate_work_does_not_activate(self):
        before = copy.deepcopy(self.state)
        self.report["work"][0]["task_id"] = None
        ms.validate_report(self.report, "R03", self.tasks)
        text = ms.render(self.state, self.tasks, {"R03": self.report}, "a" * 40)
        self.assertIn("별도 보고(활성 아님)", text)
        self.assertEqual(self.state, before)
        self.assertNotIn("완료 보고", text)

    def test_invalid_reference_rejected(self):
        self.report["work"][0]["evidence_refs"] = ["../not-in-repo"]
        with self.assertRaises(ValueError):
            ms.validate_report(self.report, "R03", self.tasks)


if __name__ == "__main__":
    unittest.main()
