#!/usr/bin/env python3
"""In-memory Reference persistence/activation/rollback state tests.
Standard library only. No DB, network, browser, or external platform access.
Run: python3 TASK-072_reference-state-simulation-tests-v0.1-20261216.py
"""
import unittest

class SimulatedCrash(RuntimeError): pass

class FakeReferenceStore:
    def __init__(self):
        self.revisions={"rev-1":{"digest":"d1","health":"PASS"}}
        self.active={"revision":"rev-1","digest":"d1","generation":1}
        self.attempts={}
        self.gate="OPEN"
        self.consumer_revision="rev-1"
        self.db_writes=0
        self.external_writes=0

    def save(self, attempt_id, candidate, response_lost=False, crash_after_commit=False):
        digest=candidate["digest"]
        old=self.attempts.get(attempt_id)
        if old:
            return {"status":"CONFLICT"} if old["digest"]!=digest else {"status":"SAVE_CONFIRMED","revision":old["revision"]}
        self.attempts[attempt_id]={"kind":"SAVE","digest":digest,"status":"IN_PROGRESS","revision":None}
        self.db_writes+=1
        revision="rev-"+digest
        self.revisions[revision]=dict(candidate)
        self.attempts[attempt_id].update(status="COMMITTED",revision=revision)
        if crash_after_commit: raise SimulatedCrash()
        if response_lost: return {"status":"SAVE_UNKNOWN"}
        return {"status":"SAVE_CONFIRMED","revision":revision}

    def lookup(self, attempt_id):
        a=self.attempts.get(attempt_id)
        if not a: return {"status":"NOT_FOUND_CONFIRMED"}
        if a["kind"]=="SAVE" and a["status"]=="COMMITTED":
            return {"status":"SAVE_CONFIRMED","revision":a["revision"],"digest":a["digest"]}
        return {"status":"UNKNOWN"}

    def activate(self, attempt_id, revision, expected_revision, expected_generation,
                 response_lost=False, crash_after_commit=False):
        old=self.attempts.get(attempt_id)
        if old:
            if old.get("kind")!="ACTIVATE" or old.get("revision")!=revision: return {"status":"CONFLICT"}
            return {"status":"ACTIVATION_UNKNOWN"}
        self.attempts[attempt_id]={"kind":"ACTIVATE","revision":revision,"status":"IN_PROGRESS"}
        if self.active["revision"]!=expected_revision or self.active["generation"]!=expected_generation:
            self.attempts[attempt_id]["status"]="CAS_CONFLICT"
            return {"status":"CAS_CONFLICT"}
        if revision not in self.revisions or self.revisions[revision].get("health")!="PASS":
            self.attempts[attempt_id]["status"]="PREFLIGHT_FAIL"
            return {"status":"PREFLIGHT_FAIL"}
        self.gate="CHECKING"
        self.active={"revision":revision,"digest":self.revisions[revision]["digest"],"generation":expected_generation+1}
        self.attempts[attempt_id]["status"]="COMMITTED"
        self.gate="BLOCKED"
        if crash_after_commit: raise SimulatedCrash()
        if response_lost: return {"status":"ACTIVATION_UNKNOWN"}
        return {"status":"ACTIVATION_CONFIRMED",**self.active}

    def reconcile_activation(self, attempt_id):
        a=self.attempts.get(attempt_id)
        if a and a.get("kind")=="ACTIVATE" and a["status"]=="COMMITTED" and self.active["revision"]==a["revision"]:
            return {"status":"ACTIVATION_CONFIRMED",**self.active}
        return {"status":"UNKNOWN"}

    def verify_consumer(self, revision):
        ok=(self.active["revision"]==revision and self.consumer_revision==revision
            and self.revisions[revision].get("health")=="PASS" and self.gate=="OPEN")
        return {"status":"NEW_ACTIVE" if ok else "HOLD"}

    def open_gate(self, revision):
        if self.verify_consumer(revision)["status"]=="NEW_ACTIVE":
            self.gate="OPEN"
            return True
        return False

    def rollback(self, attempt_id, previous_revision, expected_current, expected_generation,
                 response_lost=False, crash_after_commit=False):
        old=self.attempts.get(attempt_id)
        if old:
            if old.get("kind")!="ROLLBACK" or old.get("revision")!=previous_revision: return {"status":"CONFLICT"}
            return {"status":"RECOVERY_UNKNOWN"}
        self.attempts[attempt_id]={"kind":"ROLLBACK","revision":previous_revision,"status":"IN_PROGRESS"}
        if self.active["revision"]!=expected_current or self.active["generation"]!=expected_generation:
            self.attempts[attempt_id]["status"]="CAS_CONFLICT"
            return {"status":"CAS_CONFLICT"}
        if previous_revision not in self.revisions:
            self.attempts[attempt_id]["status"]="ROLLBACK_FAILED_CONFIRMED"
            return {"status":"ROLLBACK_FAILED_CONFIRMED"}
        self.gate="CHECKING"
        self.active={"revision":previous_revision,"digest":self.revisions[previous_revision]["digest"],
                     "generation":expected_generation+1}
        self.attempts[attempt_id]["status"]="COMMITTED"
        self.gate="BLOCKED"
        if crash_after_commit: raise SimulatedCrash()
        if response_lost: return {"status":"RECOVERY_UNKNOWN"}
        return {"status":"ROLLBACK_CONFIRMED",**self.active}

    def reconcile_rollback(self, attempt_id):
        a=self.attempts.get(attempt_id)
        if a and a.get("kind")=="ROLLBACK" and a["status"]=="COMMITTED" and self.active["revision"]==a["revision"]:
            return {"status":"ROLLBACK_CONFIRMED",**self.active}
        return {"status":"RECOVERY_UNKNOWN"}

class SaveTests(unittest.TestCase):
    def test_save_success_keeps_candidate_inactive(self):
        s=FakeReferenceStore(); r=s.save("s1",{"digest":"d2","health":"PASS"})
        self.assertEqual(r["status"],"SAVE_CONFIRMED"); self.assertEqual(s.active["revision"],"rev-1")
    def test_save_response_lost_reconciles_without_rewrite(self):
        s=FakeReferenceStore(); self.assertEqual(s.save("s2",{"digest":"d2"},response_lost=True)["status"],"SAVE_UNKNOWN")
        writes=s.db_writes; self.assertEqual(s.lookup("s2")["status"],"SAVE_CONFIRMED"); self.assertEqual(s.db_writes,writes)
    def test_same_attempt_different_digest_conflicts(self):
        s=FakeReferenceStore(); s.save("s3",{"digest":"d2"}); n=s.db_writes
        self.assertEqual(s.save("s3",{"digest":"d3"})["status"],"CONFLICT"); self.assertEqual(s.db_writes,n)
    def test_crash_after_save_commit_reconciles(self):
        s=FakeReferenceStore()
        with self.assertRaises(SimulatedCrash): s.save("s4",{"digest":"d2"},crash_after_commit=True)
        self.assertEqual(s.lookup("s4")["status"],"SAVE_CONFIRMED"); self.assertEqual(s.active["revision"],"rev-1")

class ActivationTests(unittest.TestCase):
    def prepared(self):
        s=FakeReferenceStore(); s.save("s",{"digest":"d2","health":"PASS"}); return s
    def test_cas_success_increments_generation(self):
        s=self.prepared(); r=s.activate("a1","rev-d2","rev-1",1)
        self.assertEqual(r["status"],"ACTIVATION_CONFIRMED"); self.assertEqual(s.active["generation"],2); self.assertEqual(s.gate,"BLOCKED")
    def test_stale_generation_conflict_preserves_active(self):
        s=self.prepared(); s.active["generation"]=2
        self.assertEqual(s.activate("a2","rev-d2","rev-1",1)["status"],"CAS_CONFLICT")
        self.assertEqual(s.active["revision"],"rev-1")
    def test_activation_response_lost_reconciles_without_reissue(self):
        s=self.prepared(); self.assertEqual(s.activate("a3","rev-d2","rev-1",1,response_lost=True)["status"],"ACTIVATION_UNKNOWN")
        n=s.db_writes; self.assertEqual(s.reconcile_activation("a3")["status"],"ACTIVATION_CONFIRMED"); self.assertEqual(s.db_writes,n)
    def test_crash_after_activation_reconciles_gate_blocked(self):
        s=self.prepared()
        with self.assertRaises(SimulatedCrash): s.activate("a4","rev-d2","rev-1",1,crash_after_commit=True)
        self.assertEqual(s.reconcile_activation("a4")["status"],"ACTIVATION_CONFIRMED"); self.assertEqual(s.gate,"BLOCKED")
    def test_consumer_mismatch_blocks_admission(self):
        s=self.prepared(); s.activate("a5","rev-d2","rev-1",1)
        self.assertEqual(s.verify_consumer("rev-d2")["status"],"HOLD"); self.assertFalse(s.open_gate("rev-d2"))
    def test_unknown_health_candidate_not_activated(self):
        s=FakeReferenceStore(); s.save("s",{"digest":"d2","health":"UNKNOWN"})
        self.assertEqual(s.activate("a6","rev-d2","rev-1",1)["status"],"PREFLIGHT_FAIL")
        self.assertEqual(s.active["revision"],"rev-1")

class RollbackTests(unittest.TestCase):
    def activated(self):
        s=FakeReferenceStore(); s.save("s",{"digest":"d2","health":"PASS"}); s.activate("a","rev-d2","rev-1",1); return s
    def test_rollback_success_generation_monotonic(self):
        s=self.activated(); r=s.rollback("r1","rev-1","rev-d2",2)
        self.assertEqual(r["status"],"ROLLBACK_CONFIRMED"); self.assertEqual(s.active["generation"],3); self.assertEqual(s.gate,"BLOCKED")
    def test_rollback_response_lost_reconciles_without_rewrite(self):
        s=self.activated(); self.assertEqual(s.rollback("r2","rev-1","rev-d2",2,response_lost=True)["status"],"RECOVERY_UNKNOWN")
        n=s.db_writes; self.assertEqual(s.reconcile_rollback("r2")["status"],"ROLLBACK_CONFIRMED"); self.assertEqual(s.db_writes,n)
    def test_crash_after_rollback_reconciles(self):
        s=self.activated()
        with self.assertRaises(SimulatedCrash): s.rollback("r3","rev-1","rev-d2",2,crash_after_commit=True)
        self.assertEqual(s.reconcile_rollback("r3")["status"],"ROLLBACK_CONFIRMED"); self.assertEqual(s.active["generation"],3)
    def test_rollback_cas_conflict_preserves_newer_revision(self):
        s=self.activated(); s.active={"revision":"rev-3","digest":"d3","generation":3}
        s.revisions["rev-3"]={"digest":"d3","health":"PASS"}
        self.assertEqual(s.rollback("r4","rev-1","rev-d2",2)["status"],"CAS_CONFLICT")
        self.assertEqual(s.active["revision"],"rev-3")
    def test_rollback_does_not_open_gate_before_consumer_check(self):
        s=self.activated(); s.consumer_revision="rev-d2"; s.rollback("r5","rev-1","rev-d2",2)
        self.assertEqual(s.gate,"BLOCKED"); self.assertFalse(s.open_gate("rev-1"))

class IsolationTests(unittest.TestCase):
    def test_external_write_count_is_zero(self):
        self.assertEqual(FakeReferenceStore().external_writes,0)

if __name__=="__main__": unittest.main(verbosity=2)
