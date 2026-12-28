import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

import operations_metrics_query as q
import collect_operations_metrics as c


class FakeCursor:
    def execute(self, sql, params):
        self.sql = sql
        self.params = params

    def fetchone(self):
        if self.sql == q.COUNTS_SQL:
            return (2, 1)
        if self.sql == q.QUANTILE_SQL:
            return (0, None, None)
        raise AssertionError(self.sql)

    def fetchall(self):
        if self.sql == q.GOAL_SQL:
            return [
                ("CREATE", "1", "SUCCESS", "confirmed", 3),
                ("CREATE", "1", "FAILED", "not_reached", 1),
                ("CREATE", "1", "UNKNOWN", "unknown", 1),
                ("CREATE", "1", "UNRESOLVED", "unresolved", 2),
            ]
        if self.sql == q.WORK_SQL:
            return [("SUCCESS", 3, 1, 2), ("UNRESOLVED", 2, None, None)]
        if self.sql in (q.EVENT_SQL, q.RETRY_SQL):
            return []
        raise AssertionError(self.sql)


class TestOperationsMetrics(unittest.TestCase):
    def test_cohort_denominator_and_unknown(self):
        rows = q.report(FakeCursor())
        self.assertIn('chaja_ops_cohort_accepted_goals{window="24h",operation="CREATE",platform="1"} 7', rows)
        self.assertIn('chaja_ops_cohort_goal_outcomes{window="24h",operation="CREATE",platform="1",outcome="UNKNOWN"} 1', rows)
        self.assertIn('chaja_ops_cohort_goal_outcomes{window="24h",operation="CREATE",platform="1",outcome="UNRESOLVED"} 2', rows)
        self.assertFalse(any(x.startswith('chaja_ops_cohort_duration_seconds{') for x in rows))
        self.assertTrue(all(c.SAMPLE.fullmatch(x) for x in rows))

    def test_atomic_replacement(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "a.prom"
            c.atomic_write("chaja_ops_report_up 1\n", p)
            c.atomic_write("chaja_ops_report_up 0\n", p)
            self.assertEqual(p.read_text(), "chaja_ops_report_up 0\n")
            self.assertEqual(list(Path(folder).iterdir()), [p])

    def test_reject_non_metric_output_and_remove_stale_success(self):
        proc = subprocess.CompletedProcess([],0,b"chaja_ops_report_up 1\nnot-allowed\n",b"")
        with patch.object(c, "atomic_write") as write, patch.object(Path, "read_bytes", return_value=b"query"), patch.object(c.subprocess,"run",return_value=proc):
            self.assertEqual(c.collect(), 1)
            write.assert_called_once_with("chaja_ops_report_up 0\n")

    def test_valid_report(self):
        proc = subprocess.CompletedProcess([],0,b"chaja_ops_report_up 1\nchaja_ops_report_timestamp_seconds 1\n",b"")
        with patch.object(c, "atomic_write") as write, patch.object(Path, "read_bytes", return_value=b"query"), patch.object(c.subprocess,"run",return_value=proc):
            self.assertEqual(c.collect(), 0)
            write.assert_called_once_with("chaja_ops_report_up 1\nchaja_ops_report_timestamp_seconds 1\n")


if __name__ == "__main__":
    unittest.main()
