#!/usr/bin/env python3
"""Executable MT/ST transition ledger and selected safety-guard tests."""
import json, unittest
from pathlib import Path
DATA=json.loads(Path(__file__).with_name("TASK-072_transition-fixtures-v0.1-20261216.json").read_text(encoding="utf-8"))
TRANSITIONS=DATA["transitions"]
BY_ID={x["id"]:x for x in TRANSITIONS}
def resolve_transition(transition_id):
    row=BY_ID.get(transition_id)
    return {"ok":False,"reason":"UNKNOWN_TRANSITION"} if row is None else {"ok":True,"destination":row["destination"]}
def guard_allows(transition_id,c=None):
    c=c or {}
    guards={
      "MT-38":lambda x:x.get("health")=="PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate")=="OPEN",
      "MT-47":lambda x:x.get("health")=="PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate")=="OPEN",
      "MT-50":lambda x:x.get("previousHealth")=="PASS" and x.get("activeMatches") is True and x.get("consumerMatches") is True and x.get("gate")=="OPEN",
      "MT-51":lambda x:x.get("oldHealth")=="FAIL" and x.get("newHealth")=="FAIL" and x.get("sameScope") is True and x.get("oldEvidenceFresh") is True and x.get("newEvidenceFresh") is True and x.get("independentEvidence") is True,
      "MT-53":lambda x:x.get("incidentDurable") is True or x.get("existingHandoff") is True,
      "ST-11":lambda x:x.get("executionMode")=="APPROVED_WORK" and x.get("approvalValid") is True and x.get("planValid") is True and x.get("pinsValid") is True and x.get("claimValid") is True and x.get("exceptionPolicyApproved") is True,
      "ST-13":lambda x:x.get("executionMode")=="DIAGNOSTIC_ONLY" and x.get("externalWrite") is False,
      "ST-15":lambda x:x.get("sendStatus") in ("SENT","SEND_UNKNOWN") and x.get("sameWriteRetry") is False and x.get("readOnlyReconcile") is True,
      "ST-16":lambda x:x.get("sendStatus")=="NOT_SENT_CONFIRMED" and x.get("blocked") is True,
      "ST-24":lambda x:x.get("priorStatus") in ("STARTED","UNKNOWN") and x.get("claimValid") is True and x.get("readOnlyAuthorized") is True,
      "MT-44":lambda x:x.get("sameAttemptLookup") is True and x.get("rollbackReissue") is False,
      "MT-29":lambda x:x.get("sameAttemptLookup") is True and x.get("writeReissue") is False,
      "MT-36":lambda x:x.get("activationOutcome")=="UNKNOWN" and x.get("authoritativeRecheck") is True,
      "MT-40":lambda x:x.get("authoritativeRecheck") is True and x.get("writeReissue") is False}
    return True if transition_id not in guards else bool(guards[transition_id](c))
class LedgerTests(unittest.TestCase):
    def test_total_85(self): self.assertEqual(len(TRANSITIONS),85)
    def test_mt60_st25(self):
        self.assertEqual(sum(x["id"].startswith("MT-") for x in TRANSITIONS),60)
        self.assertEqual(sum(x["id"].startswith("ST-") for x in TRANSITIONS),25)
    def test_unique_ids(self): self.assertEqual(len(BY_ID),85)
    def test_source_statuses_preserved(self): self.assertTrue(all(x["source_test_status"]=="NOT_RUN" for x in TRANSITIONS))
    def test_all_routes_match_source_ledger(self):
        for x in TRANSITIONS:
            with self.subTest(id=x["id"]):
                y=resolve_transition(x["id"]); self.assertTrue(y["ok"]); self.assertEqual(y["destination"],x["destination"])
    def test_unknown_transition_rejected(self): self.assertFalse(resolve_transition("MT-99")["ok"])
class GuardTests(unittest.TestCase):
    def test_selected_critical_guards(self):
        cases=[["MT-38",{},false],["MT-38",{"health":"PASS","activeMatches":true,"consumerMatches":true,"gate":"OPEN"},true],["MT-51",{"oldHealth":"FAIL","newHealth":"FAIL","sameScope":true,"oldEvidenceFresh":true,"newEvidenceFresh":true,"independentEvidence":true},true],["MT-51",{"oldHealth":"FAIL","newHealth":"FAIL","sameScope":true,"oldEvidenceFresh":true,"newEvidenceFresh":false,"independentEvidence":true},false],["ST-11",{"executionMode":"APPROVED_WORK","approvalValid":true,"planValid":true,"pinsValid":true,"claimValid":true,"exceptionPolicyApproved":false},false],["ST-11",{"executionMode":"APPROVED_WORK","approvalValid":true,"planValid":true,"pinsValid":true,"claimValid":true,"exceptionPolicyApproved":true},true],["ST-13",{"executionMode":"DIAGNOSTIC_ONLY","externalWrite":false},true],["ST-13",{"executionMode":"DIAGNOSTIC_ONLY","externalWrite":true},false],["ST-15",{"sendStatus":"SEND_UNKNOWN","sameWriteRetry":false,"readOnlyReconcile":true},true],["ST-15",{"sendStatus":"SEND_UNKNOWN","sameWriteRetry":true,"readOnlyReconcile":true},false],["ST-24",{"priorStatus":"UNKNOWN","claimValid":true,"readOnlyAuthorized":true},true],["ST-24",{"priorStatus":"UNKNOWN","claimValid":true,"readOnlyAuthorized":false},false],["MT-44",{"sameAttemptLookup":true,"rollbackReissue":false},true],["MT-44",{"sameAttemptLookup":true,"rollbackReissue":true},false],["MT-53",{"incidentDurable":true},true],["MT-53",{},false]]
        for tid,ctx,expected in cases:
            with self.subTest(id=tid,context=ctx): self.assertEqual(guard_allows(tid,ctx),expected)
if __name__=="__main__": unittest.main(verbosity=2)
