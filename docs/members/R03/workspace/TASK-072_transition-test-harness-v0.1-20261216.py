#!/usr/bin/env python3
"""Deterministic routing/guard harness generated from the v0.7 MT/ST ledger.
This validates the transition map and selected safety guards, not live adapters.
Run: python3 test_transition_harness.py
"""
import json
import unittest
from pathlib import Path

DATA = json.loads((Path(__file__).with_name("transition-fixtures.json")).read_text(encoding="utf-8"))
TRANSITIONS = DATA["transitions"]
BY_ID = {row["id"]: row for row in TRANSITIONS}

def route(transition_id, context=None):
    context = context or {}
    row = BY_ID.get(transition_id)
    if row is None:
        return {"ok": False, "reason": "UNKNOWN_TRANSITION"}
    guards = {
        "MT-38": lambda c: c.get("health") == "PASS" and c.get("activeMatches") is True and c.get("consumerMatches") is True and c.get("gate") == "OPEN",
        "MT-47": lambda c: c.get("health") == "PASS" and c.get("activeMatches") is True and c.get("consumerMatches") is True and c.get("gate") == "OPEN",
        "MT-50": lambda c: c.get("previousHealth") == "PASS" and c.get("activeMatches") is True and c.get("consumerMatches") is True and c.get("gate") == "OPEN",
        "MT-51": lambda c: c.get("oldHealth") == "FAIL" and c.get("newHealth") == "FAIL" and c.get("sameScope") is True and c.get("oldEvidenceFresh") is True and c.get("newEvidenceFresh") is True and c.get("independentEvidence") is True,
        "MT-53": lambda c: c.get("incidentDurable") is True or c.get("existingHandoff") is True,
        "ST-11": lambda c: c.get("executionMode") == "APPROVED_WORK" and c.get("approvalValid") is True and c.get("planValid") is True and c.get("pinsValid") is True and c.get("claimValid") is True and c.get("exceptionPolicyApproved") is True,
        "ST-13": lambda c: c.get("executionMode") == "DIAGNOSTIC_ONLY" and c.get("externalWrite") is False,
        "ST-15": lambda c: c.get("sendStatus") in ("SENT", "SEND_UNKNOWN") and c.get("sameWriteRetry") is False and c.get("readOnlyReconcile") is True,
        "ST-16": lambda c: c.get("sendStatus") == "NOT_SENT_CONFIRMED" and c.get("blocked") is True,
        "ST-24": lambda c: c.get("priorStatus") in ("STARTED", "UNKNOWN") and c.get("claimValid") is True and c.get("readOnlyAuthorized") is True,
        "MT-44": lambda c: c.get("sameAttemptLookup") is True and c.get("rollbackReissue") is False,
        "MT-29": lambda c: c.get("sameAttemptLookup") is True and c.get("writeReissue") is False,
        "MT-36": lambda c: c.get("activationOutcome") == "UNKNOWN" and c.get("authoritativeRecheck") is True,
        "MT-40": lambda c: c.get("authoritativeRecheck") is True and c.get("writeReissue") is False,
    }
    guard = guards.get(transition_id)
    if guard and not guard(context):
        return {"ok": False, "reason": "GUARD_REJECTED"}
    return {"ok": True, "destination": row["destination"]}

class TransitionLedgerTests(unittest.TestCase):
    def test_exactly_85_rows(self):
        self.assertEqual(len(TRANSITIONS), 85)
    def test_60_normal_and_25_specialist(self):
        self.assertEqual(sum(x["id"].startswith("MT-") for x in TRANSITIONS), 60)
        self.assertEqual(sum(x["id"].startswith("ST-") for x in TRANSITIONS), 25)
    def test_unique_ids(self):
        self.assertEqual(len(BY_ID), 85)
    def test_all_source_rows_were_not_run(self):
        self.assertTrue(all(x["source_test_status"] == "NOT_RUN" for x in TRANSITIONS))
    def test_every_transition_routes_to_ledger_destination(self):
        for row in TRANSITIONS:
            with self.subTest(transition=row["id"]):
                result = route(row["id"])
                self.assertTrue(result["ok"])
                self.assertEqual(result["destination"], row["destination"])
    def test_unknown_transition_rejected(self):
        self.assertFalse(route("MT-99")["ok"])

class CriticalGuardTests(unittest.TestCase):
    def test_guard_cases(self):
        cases = [
            ("MT-38", {}, False),
            ("MT-38", {"health":"PASS","activeMatches":True,"consumerMatches":True,"gate":"OPEN"}, True),
            ("MT-51", {"oldHealth":"FAIL","newHealth":"FAIL","sameScope":True,"oldEvidenceFresh":True,"newEvidenceFresh":True,"independentEvidence":True}, True),
            ("MT-51", {"oldHealth":"FAIL","newHealth":"FAIL","sameScope":True,"oldEvidenceFresh":True,"newEvidenceFresh":False,"independentEvidence":True}, False),
            ("ST-11", {"executionMode":"APPROVED_WORK","approvalValid":True,"planValid":True,"pinsValid":True,"claimValid":True,"exceptionPolicyApproved":False}, False),
            ("ST-11", {"executionMode":"APPROVED_WORK","approvalValid":True,"planValid":True,"pinsValid":True,"claimValid":True,"exceptionPolicyApproved":True}, True),
            ("ST-13", {"executionMode":"DIAGNOSTIC_ONLY","externalWrite":False}, True),
            ("ST-13", {"executionMode":"DIAGNOSTIC_ONLY","externalWrite":True}, False),
            ("ST-15", {"sendStatus":"SEND_UNKNOWN","sameWriteRetry":False,"readOnlyReconcile":True}, True),
            ("ST-15", {"sendStatus":"SEND_UNKNOWN","sameWriteRetry":True,"readOnlyReconcile":True}, False),
            ("ST-24", {"priorStatus":"UNKNOWN","claimValid":True,"readOnlyAuthorized":True}, True),
            ("ST-24", {"priorStatus":"UNKNOWN","claimValid":True,"readOnlyAuthorized":False}, False),
            ("MT-44", {"sameAttemptLookup":True,"rollbackReissue":False}, True),
            ("MT-44", {"sameAttemptLookup":True,"rollbackReissue":True}, False),
            ("MT-53", {"incidentDurable":True}, True),
            ("MT-53", {}, False),
        ]
        for transition_id, context, expected in cases:
            with self.subTest(transition=transition_id, context=context):
                self.assertEqual(route(transition_id, context)["ok"], expected)

if __name__ == "__main__":
    unittest.main(verbosity=2)
