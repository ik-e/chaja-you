#!/usr/bin/env python3
"""ST-01..ST-25 logical business-guard contract tests.
Standard library only. Facts are proposed logical test inputs, not wire/API fields.
Run: python3 TASK-072_ST-business-guard-tests-v0.1-20261216.py
"""
import unittest

RULES = {
'ST-01':('trigger_state','VALID_DISTINCT_OR_RESUMABLE'),
'ST-02':('trigger_state','INVALID_STALE_OR_DUPLICATE'),
'ST-03':('diagnosis_state','ALLOWED'),
'ST-04':('diagnosis_state','STOP_NO_POLICY_OR_BUDGET'),
'ST-05':('work_context_state','APPROVED_READY_NOT_STARTED'),
'ST-06':('work_context_state','DIAGNOSTIC_ONLY'),
'ST-07':('work_context_state','NO_APPROVAL_INPUT_OR_UNSAFE'),
'ST-08':('plan_state','PROPOSED'),
'ST-09':('retry_state','FORMAT_OR_READ_RETRY_ALLOWED'),
'ST-10':('plan_state','NO_SAFE_PLAN_OR_LIMIT'),
'ST-11':('execution_gate_state','APPROVED_MODE_PLAN_AND_EXECUTION_AUTHORIZED'),
'ST-12':('execution_gate_state','NEEDS_NEW_APPROVAL_DENIED_OR_MODE_UNKNOWN'),
'ST-13':('execution_gate_state','DIAGNOSTIC_ONLY_COMPLETED'),
'ST-14':('dispatch_state','CLAIMED_AND_RESULT_RECEIVED'),
'ST-15':('dispatch_state','SENT_OR_SEND_UNKNOWN_RECONCILE'),
'ST-16':('dispatch_state','NOT_SENT_CONFIRMED_BLOCKED'),
'ST-17':('effect_state','VERIFIED_SUCCESS'),
'ST-18':('effect_state','CONFIRMED_NO_EFFECT'),
'ST-19':('effect_state','UNKNOWN_EFFECT'),
'ST-20':('finalization_state','FINAL_OUTCOME_RECORDED'),
'ST-21':('finalization_state','REPORT_OR_DELIVERY_UNCONFIRMED'),
'ST-22':('effect_state','PARTIAL_EFFECT_CONFIRMED'),
'ST-23':('prior_work_state','PRIOR_VERIFIED_RESULT_AVAILABLE'),
'ST-24':('prior_work_state','PRIOR_STARTED_OR_UNKNOWN_READ_ONLY'),
'ST-25':('effect_state','NOT_ATTEMPTED_CONFIRMED'),
}
EXTRA = {
'ST-01':{'incident_dedup_checked':True,'goal_claim_checked':True,'trigger_scope_valid':True},
'ST-02':{'new_execution_forbidden':True,'existing_result_returned_or_handoff':True},
'ST-03':{'incident_valid':True,'scope_same_as_failure_evidence':True,'policy_allows_diagnosis':True},
'ST-04':{'new_ai_action_forbidden':True,'handoff_required':True},
'ST-05':{'approval_valid':True,'account_matches':True,'goal_matches':True,'not_started':True,'pins_current':True},
'ST-06':{'execution_mode_explicit':True,'work_creation_forbidden':True,'external_write_forbidden':True},
'ST-07':{'new_execution_forbidden':True,'unresolved_items_preserved':True},
'ST-08':{'ordered_plan_present':True,'evidence_linked':True,'uncertainties_explicit':True,'target_value_not_invented':True},
'ST-09':{'retry_budget_available':True,'stop_false':True,'read_only_or_format_only':True,'retry_count_within_limit':True},
'ST-10':{'external_write_forbidden':True,'handoff_or_diagnostic_end_recorded':True},
'ST-11':{'approval_valid':True,'goal_matches':True,'plan_valid':True,'pins_valid':True,'claim_valid':True,'exception_policy_approved':True,'stop_false':True,'budget_ok':True},
'ST-12':{'dispatch_forbidden':True,'stale_or_unapproved_reason_recorded':True},
'ST-13':{'execution_mode':'DIAGNOSTIC_ONLY','external_write_forbidden':True,'no_new_work_created':True},
'ST-14':{'claim_owned_by_r05':True,'dispatch_result_durable':True,'exact_target_known':True,'verification_required_next':True},
'ST-15':{'send_state_durable':True,'same_write_retry_forbidden':True,'read_only_reconcile_only':True},
'ST-16':{'not_sent_confirmed':True,'blocked_reason_recorded':True,'no_effect_claim_limited_to_confirmed_scope':True},
'ST-17':{'exact_target_verified':True,'expected_effect_verified':True,'evidence_fresh':True,'r05_is_effect_owner':True},
'ST-18':{'no_effect_confirmed':True,'same_goal_auto_retry_forbidden':True,'r05_is_effect_owner':True},
'ST-19':{'unknown_effect_preserved':True,'same_write_retry_forbidden':True,'read_only_or_handoff':True},
'ST-20':{'work_outcome_recorded':True,'cost_and_counters_recorded':True,'incident_closure_separate':True},
'ST-21':{'delivery_state_separate':True,'work_outcome_preserved':True,'unconfirmed_delivery_recorded':True},
'ST-22':{'confirmed_scope_recorded':True,'unconfirmed_scope_recorded':True,'r05_is_effect_owner':True,'same_write_retry_forbidden':True},
'ST-23':{'prior_result_authoritative':True,'new_write_forbidden':True,'result_reference_returned':True},
'ST-24':{'claim_or_attempt_ref_valid':True,'read_only_authorized':True,'same_write_forbidden':True,'reconcile_target_exact':True},
'ST-25':{'not_attempted_evidence_confirmed':True,'no_send_occurred':True,'r05_is_effect_owner':True},
}

def evaluate(st_id, facts):
    if st_id not in RULES:
        return False
    key, value = RULES[st_id]
    if facts.get(key) != value:
        return False
    return all(facts.get(k) == v for k, v in EXTRA[st_id].items())

def make_facts(st_id):
    key, value = RULES[st_id]
    return {key: value, **EXTRA[st_id]}

class STGuardTests(unittest.TestCase):
    def test_all_25_positive_facts(self):
        self.assertEqual(len(RULES), 25)
        for st in RULES:
            with self.subTest(st=st):
                self.assertTrue(evaluate(st, make_facts(st)))

    def test_all_25_missing_primary_fact_denied(self):
        for st in RULES:
            with self.subTest(st=st):
                self.assertFalse(evaluate(st, {}))

    def test_every_extra_guard_is_enforced(self):
        for st, requirements in EXTRA.items():
            for key, value in requirements.items():
                facts = make_facts(st)
                facts[key] = (not value) if isinstance(value, bool) else None
                with self.subTest(st=st, guard=key):
                    self.assertFalse(evaluate(st, facts))

    def test_diagnostic_only_never_dispatches(self):
        facts = make_facts('ST-13')
        facts['external_write_forbidden'] = False
        self.assertFalse(evaluate('ST-13', facts))

    def test_send_unknown_never_retries_write(self):
        facts = make_facts('ST-15')
        facts['same_write_retry_forbidden'] = False
        self.assertFalse(evaluate('ST-15', facts))

    def test_unknown_effect_not_success(self):
        facts = make_facts('ST-19')
        facts['effect_state'] = 'VERIFIED_SUCCESS'
        self.assertFalse(evaluate('ST-19', facts))

    def test_ack_or_alert_is_not_execution_approval(self):
        facts = make_facts('ST-11')
        facts['approval_valid'] = False
        self.assertFalse(evaluate('ST-11', facts))

    def test_prior_verified_result_returns_without_new_write(self):
        self.assertTrue(evaluate('ST-23', make_facts('ST-23')))
        facts = make_facts('ST-23')
        facts['new_write_forbidden'] = False
        self.assertFalse(evaluate('ST-23', facts))

if __name__ == '__main__':
    unittest.main(verbosity=2)
