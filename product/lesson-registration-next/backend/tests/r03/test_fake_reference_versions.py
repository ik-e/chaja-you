"""R03 Fake platform repository parity with the R05 V12 insert policy."""

import unittest

from app.ports.outcome import CommitOutcome
from tests.r03.fakes import InMemoryDatabase

HOME = "https://example.test"
OTHER = "https://other.example.test"


class TestFakeReferenceVersions(unittest.TestCase):
    def setUp(self):
        self.db = InMemoryDatabase()

    def seed(self, version, supported, homepage=HOME):
        reference = None if version is None else {"version": version}
        return self.db.platforms.seed("Platform", homepage, reference, is_supported=supported)

    def insert(self, version, homepage=HOME, anchor_id=1):
        return self.db.platforms.insert_reference_version(
            anchor_id, homepage, "New", {"version": version}
        )

    def test_new_group_defaults_false(self):
        self.seed(7, True, OTHER)
        self.assertIs(self.insert(1).is_supported, False)

    def test_preserves_true_across_successive_versions(self):
        self.seed(1, True)
        self.assertIs(self.insert(2).is_supported, True)
        self.assertIs(self.insert(3).is_supported, True)

    def test_preserves_latest_false_even_when_older_true(self):
        self.seed(1, True)
        self.seed(2, False)
        self.assertIs(self.insert(3).is_supported, False)

    def test_numeric_max_not_last_inserted_or_anchor(self):
        self.seed(10, True)
        older = self.seed(2, False)
        self.assertIs(self.insert(11, anchor_id=older.id).is_supported, True)

    def test_null_reference_does_not_override_versioned_row(self):
        self.seed(2, True)
        self.seed(None, False)
        self.assertIs(self.insert(3).is_supported, True)

    def test_null_only_group_uses_latest_row_id(self):
        self.seed(None, False)
        self.seed(None, True)
        self.assertIs(self.insert(1).is_supported, True)

    def test_null_only_group_preserves_latest_false(self):
        self.seed(None, True)
        self.seed(None, False)
        self.assertIs(self.insert(1).is_supported, False)

    def test_missing_version_is_ordered_as_null(self):
        self.seed(2, True)
        self.db.platforms.seed("Missing version", HOME, {}, is_supported=False)
        self.assertIs(self.insert(3).is_supported, True)

    def test_exact_homepage_group_isolation(self):
        self.seed(1, True)
        self.seed(99, False, HOME + "/")
        self.assertIs(self.insert(2).is_supported, True)

    def test_duplicate_version_does_not_change_existing_rows(self):
        self.seed(1, True)
        self.seed(2, False)
        before = self.db.platforms.list_all()
        self.assertIsNone(self.insert(1))
        self.assertEqual(self.db.platforms.list_all(), before)

    def test_transaction_commit_persists_support_and_rollback_does_not(self):
        self.seed(1, True)
        with self.db.uow() as uow:
            row = uow.platforms.insert_reference_version(1, HOME, "New", {"version": 2})
            self.assertIs(row.is_supported, True)
        self.assertEqual(len(self.db.platforms.list_all()), 1)
        with self.db.uow() as uow:
            row = uow.platforms.insert_reference_version(1, HOME, "New", {"version": 2})
            self.assertIs(row.is_supported, True)
            self.assertEqual(uow.commit(), CommitOutcome.COMMITTED)
        self.assertEqual(self.db.platforms.list_all()[-1], row)
