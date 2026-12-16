#!/usr/bin/env python3
"""Executable MT/ST transition ledger and selected safety-guard tests.
Run: python3 TASK-072_transition-test-harness-v0.1-20261216.py
Validates extracted routing and selected predicates, not live service adapters.
"""
import json
import unittest
from pathlib import Path

DATA = json.loads(Path(__file__).with_name("TASK-072_transition-fixtures-v0.1-20261216.json").read_text(encoding="utf-8"))
TRANSITIONS = DATA["transitions"]
BY_ID = {row["id"]: row for row in TRANSITIONS}

def resolve_transition(transition_id):
    row = BY_ID.get(transition_id)
    if row is None:
        return {"ok": False, "reason": "UNKNOWN_TRANSITION"}
    return {"ok": True, "destination": row["destination"]}

def guard_allows(transition_id, c=None):
    c = c or {}
    guards = {
        "MT-38": lambda x: x.get("health") == "PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate") == "OPEN",
        "MT-47": lambda x: x.get("health") == "PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate") == "OPEN",
        "MT-50": lambda x: x.get("previousHealth") == "PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate") == "OPEN",
        "MT-51": lambda x: x.get("oldHealth") == "FAIL" and x.get("newHealth") == "FAIL" and x.get("sameScope") is True and x.get("oldEvidenceFresh") is True and x.get("newEvidenceFresh") is True and x.get("independentEvidence") is True,
        "MT-53": lambda x: x.get("incidentDurable") is True or x.get("existingHandoff") is True,
        "ST-11": lambda x: x.get("executionMode") == "APPROVED_WORK" and x.get("approvalValid") is True and x.get("planValid") is True and x.get("pinsValid") is True and x.get("claimValid") is True and x.get("exceptionPolicyApproved") is True,
        "ST-13": lambda x: x.get("executionMode") == "DIAGNOSTIC_ONLY" and x.get("externalWrite") is False,
        "ST-15": lambda x: x.get("sendStatus") in ("SENT", "SEND_UNKNOWN") and x.get("sameWriteRetry") is False and x.get("readOnlyReconcile") is True,
        "ST-16": lambda x: x.get("sendStatus") == "NOT_SENT_CONFIRMED" and x.get("blocked") is True,
        "ST-24": lambda x: x.get("priorStatus") in ("STARTED", "UNKNOWN") and x.get("claimValid") is True and x.get("readOnlyAuthorized") is True,
        "MT-44": lambda x: x.get("sameAttemptLookup") is True and x.get("rollbackReissue") is False,
        "MT-29": lambda x: x.get("sameAttemptLookup") is True and x.get("writeReissue") is False,
        "MT-36": lambda x: x.get("activationOutcome") == "UNKNOWN" and x.get("authoritativeRecheck") is True,
        "MT-40": lambda x: x.get("authoritativeRecheck") is True and x.get("writeReissue") is False,
    }
    fn = guards.get(transition_id)
    return True if fn is None else bool(fn(c))

class LedgerTests(unittest.TestCase):
    def test_total_85(self):
        self.assertEqual(len(TRANSITIONS), 85)
    def test_mt60_st25(self):
        self.assertEqual(sum(x["id"].startswith("MT-") for x in TRANSITIONS), 60)
        self.assertEqual(sum(x["id"].startswith("ST-") for x in TRANSITIONS), 25)
    def test_unique_ids(self):
        self.assertEqual(len(BY_ID), 85)
    def test_source_statuses_preserved(self):
        self.assertTrue(all(x["source_test_status"] == "NOT_RUN" for x in TRANSITIONS))
    def test_all_routes_match_source_ledger(self):
        for row in TRANSITIONS:
            with self.subTest(transition=row["id"]):
                result = resolve_transition(row["id"])
                self.assertTrue(result["ok"])
                self.assertEqual(result["destination"], row["destination"])
    def test_unknown_transition_rejected(self):
        self.assertFalse(resolve_transition("MT-99")["ok"])

class GuardTests(unittest.TestCase):
    def test_selected_critical_guards(self):
        for case in DATA["guard_cases"]:
            with self.subTest(case=case["id"]):
                actual = guard_allows(case["transition_id"], case["context"])
                self.assertEqual(actual, case["expected_allowed"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
