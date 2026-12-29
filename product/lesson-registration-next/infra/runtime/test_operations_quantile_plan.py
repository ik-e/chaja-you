import pathlib
import unittest

import operations_metrics_query as q


class TestQuantilePlan(unittest.TestCase):
    def test_single_grouped_task_pass(self):
        self.assertIn("unique_work_tasks AS MATERIALIZED", q.QUANTILE_SQL)
        self.assertIn("HAVING count(*)=1", q.QUANTILE_SQL)
        self.assertIn("SELECT DISTINCT id FROM accepted", q.QUANTILE_SQL)
        self.assertNotIn("WHERE (SELECT count(*)", q.QUANTILE_SQL)
        self.assertIn("e.created_at>=a.created_at", q.QUANTILE_SQL)
        self.assertIn("e.data#>>'{result,operation}'=a.operation", q.QUANTILE_SQL)
