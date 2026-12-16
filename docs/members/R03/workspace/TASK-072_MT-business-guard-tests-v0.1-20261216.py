#!/usr/bin/env python3
"""MT-01..MT-60 logical business-guard contract tests.
Standard library only. Values are proposed fixture facts, not wire/API fields.
Run: python3 TASK-072_MT-business-guard-tests-v0.1-20261216.py
"""
import unittest

RULES = {
'MT-01': ('base_state','READY'), 'MT-02': ('base_state','MISSING_OR_INVALID'), 'MT-03': ('read_state','FAILED_OR_UNAUTHORIZED'),
'MT-04': ('observation_state','USABLE_EVIDENCE'), 'MT-05': ('retry_state','TRANSIENT_ALLOWED'), 'MT-06': ('observation_state','NO_EVIDENCE_OR_ACCESS_DENIED'), 'MT-07': ('retry_state','EXHAUSTED'),
'MT-08': ('projection_state','READY'), 'MT-09': ('mapping_state','UNCERTAIN_EVIDENCE_SUFFICIENT'), 'MT-10': ('mapping_state','INSUFFICIENT_OR_UNMAPPABLE'),
'MT-11': ('llm_proposal_state','CODE_VERIFIED'), 'MT-12': ('llm_format_state','RETRY_ALLOWED'), 'MT-13': ('llm_proposal_state','UNVERIFIED_OR_LIMIT'),
'MT-14': ('diff_state','NO_CHANGE'), 'MT-15': ('diff_state','CHANGED'), 'MT-16': ('diff_state','UNKNOWN_OR_PARTIAL'),
'MT-17': ('merge_state','DRAFT_READY'), 'MT-18': ('merge_state','FAILED_OR_UNSAFE'),
'MT-19': ('validation_state','VALID_AND_CONTRACT_READY'), 'MT-20': ('validation_state','INVALID_OR_NEEDS_REVIEW'), 'MT-21': ('freshness_contract_state','STALE_OR_UNREADY'),
'MT-22': ('save_preflight_state','FRESH_AND_POLICY_READY'), 'MT-23': ('save_preflight_state','STALE_OR_DENIED'),
'MT-24': ('save_state','SAVED'), 'MT-25': ('save_state','FAILED_CONFIRMED'), 'MT-26': ('save_state','UNKNOWN'),
'MT-27': ('snapshot_lookup_state','COMMITTED_CONFIRMED'), 'MT-28': ('snapshot_lookup_state','NOT_COMMITTED_CONFIRMED'), 'MT-29': ('snapshot_lookup_state','UNKNOWN_RECHECK_ALLOWED'), 'MT-30': ('snapshot_lookup_state','UNKNOWN_LIMIT_OR_CONFLICT'),
'MT-31': ('preflight_state','PASS'), 'MT-32': ('preflight_state','FAIL'), 'MT-33': ('preflight_state','UNKNOWN_OR_STALE'),
'MT-34': ('switch_state','CONFIRMED'), 'MT-35': ('switch_state','FAILED_CONFIRMED'), 'MT-36': ('switch_state','UNKNOWN'), 'MT-37': ('switch_state','CAS_CONFLICT'),
'MT-38': ('activation_assessment','ACTIVE_HEALTH_GATE_OPEN'), 'MT-39': ('activation_assessment','SWITCH_OR_USE_FAIL_CONFIRMED'), 'MT-40': ('activation_assessment','UNKNOWN_RECHECK_ALLOWED'), 'MT-41': ('activation_assessment','UNKNOWN_LIMIT_OR_CONFLICT'),
'MT-42': ('rollback_state','PREVIOUS_POINTER_CONFIRMED'), 'MT-43': ('rollback_state','COMMITTED'), 'MT-44': ('rollback_state','UNKNOWN_RECHECK_ALLOWED'), 'MT-45': ('rollback_state','FAILED_CONFIRMED'), 'MT-46': ('rollback_state','UNKNOWN_LIMIT_OR_CONFLICT'),
'MT-47': ('previous_assessment','HEALTH_AND_GATE_OPEN'), 'MT-48': ('previous_assessment','HEALTH_FAIL'), 'MT-49': ('previous_assessment','HEALTH_OR_GATE_UNCONFIRMED'),
'MT-50': ('pair_assessment','PREVIOUS_PASS_ACTIVE_GATE_OPEN'), 'MT-51': ('pair_assessment','BOTH_FAIL_INDEPENDENT_SAME_SCOPE'), 'MT-52': ('pair_assessment','UNKNOWN_OR_OTHER_CONFLICT'),
'MT-53': ('incident_dispatch_state','DURABLE_OR_HANDOFF_CONFIRMED'), 'MT-54': ('incident_dispatch_state','UNKNOWN_OR_FAILED'),
'MT-55': ('report_state','FINAL_RECORDED'), 'MT-56': ('report_state','DELIVERY_UNCONFIRMED'),
'MT-57': ('health_result_state','CHECKED_OR_NOT_REQUIRED_WITH_RESULT'), 'MT-58': ('health_result_state','PAIR_REASSESSMENT_ALLOWED'), 'MT-59': ('health_result_state','UNKNOWN_OR_DEGRADED_WITHOUT_PAIR'), 'MT-60': ('health_result_state','NEW_PASS_OR_THIRD_REVISION_CONFLICT')
}

EXTRA = {
'MT-04': {'scope_approved': True, 'evidence_preserved': True},
'MT-05': {'read_only': True, 'retry_budget_available': True, 'stop': False},
'MT-09': {'evidence_sufficient': True, 'candidate_mapping_count': 1},
'MT-11': {'proposal_schema_valid': True, 'target_unique': True, 'evidence_linked': True},
'MT-12': {'format_retry_count': 0, 'retry_budget_available': True, 'stop': False},
'MT-14': {'coverage_complete': True, 'comparison_scope_complete': True},
'MT-15': {'coverage_complete': True, 'changed_targets_evidenced': True},
'MT-16': {'unknowns_preserved': True, 'write_forbidden': True},
'MT-17': {'base_snapshot_preserved': True, 'patches_evidenced': True},
'MT-18': {'base_snapshot_preserved': True, 'active_unchanged': True},
'MT-19': {'schema_pass': True, 'semantic_pass': True, 'evidence_pass': True, 'compatibility_pass': True, 'freshness_current': True},
'MT-20': {'active_unchanged': True},
'MT-21': {'active_unchanged': True},
'MT-22': {'expected_revision_matches': True, 'expected_generation_matches': True, 'writer_authorized': True, 'policy_ready': True},
'MT-23': {'write_forbidden': True},
'MT-24': {'candidate_digest_matches': True, 'active_unchanged': True},
'MT-25': {'active_unchanged': True},
'MT-26': {'same_attempt_id': True, 'write_reissue': False},
'MT-27': {'same_attempt_id': True, 'snapshot_digest_matches': True},
'MT-28': {'same_attempt_id': True, 'write_reissue': False},
'MT-29': {'same_attempt_lookup': True, 'write_reissue': False},
'MT-30': {'same_attempt_lookup': True, 'new_write_forbidden': True},
'MT-31': {'candidate_inactive': True, 'all_preflight_gates_pass': True},
'MT-32': {'candidate_remains_inactive': True},
'MT-33': {'activation_forbidden': True},
'MT-34': {'cas_pass': True, 'gate_checking': True},
'MT-35': {'active_state_reconciled': True},
'MT-36': {'same_attempt_lookup': True, 'authoritative_recheck': True, 'switch_reissue': False},
'MT-37': {'switch_forbidden': True, 'latest_active_preserved': True},
'MT-38': {'active_matches': True, 'consumer_matches': True, 'health_pass': True, 'gate_open': True},
'MT-39': {'new_work_blocked': True},
'MT-40': {'authoritative_recheck': True, 'switch_reissue': False},
'MT-41': {'new_work_blocked': True},
'MT-42': {'previous_revision_matches': True, 'generation_monotonic': True},
'MT-43': {'same_recovery_attempt': True, 'generation_monotonic': True},
'MT-44': {'same_attempt_lookup': True, 'rollback_reissue': False},
'MT-45': {'active_state_reconciled': True, 'work_gate_blocked': True},
'MT-46': {'rollback_reissue': False, 'work_gate_blocked': True},
'MT-47': {'active_matches': True, 'consumer_matches': True, 'health_pass': True, 'gate_open': True},
'MT-48': {'work_gate_blocked': True},
'MT-49': {'work_gate_blocked': True},
'MT-50': {'previous_health_pass': True, 'authoritative_active_matches': True, 'consumer_matches': True, 'gate_open': True},
'MT-51': {'old_health_fail': True, 'new_health_fail': True, 'same_scope': True, 'old_evidence_fresh': True, 'new_evidence_fresh': True, 'independent_evidence': True, 'common_access_failure': False},
'MT-52': {'both_fail_claim_forbidden': True},
'MT-53': {'incident_durable': True, 'alert_started_without_ai_wait': True},
'MT-54': {'incident_outcome_preserved': True, 'operator_handoff_required': True},
'MT-55': {'run_result_recorded': True},
'MT-56': {'delivery_status_separate': True, 'business_result_preserved': True},
'MT-57': {'health_result_recorded': True},
'MT-58': {'existing_pair_only': True, 'read_scope_authorized': True, 'new_revision_forbidden': True},
'MT-59': {'unknown_preserved': True, 'operator_reported': True},
'MT-60': {'automatic_activation_forbidden': True, 'conflict_reason_recorded': True}
}

def evaluate(mt_id, facts):
    if mt_id not in RULES:
        return False
    key, value = RULES[mt_id]
    if facts.get(key) != value:
        return False
    return all(facts.get(k) == v for k, v in EXTRA.get(mt_id, {}).items())

def fixture(mt_id, mutate=None):
    key, value = RULES[mt_id]
    facts = {key: value}
    facts.update(EXTRA.get(mt_id, {}))
    if mutate:
        mutate(facts)
    return facts

class MTGuardTests(unittest.TestCase):
    def test_all_60_positive(self):
        self.assertEqual(len(RULES), 60)
        for mt_id in RULES:
            with self.subTest(mt=mt_id):
                self.assertTrue(evaluate(mt_id, fixture(mt_id)))
    def test_all_60_negative_missing_primary_fact(self):
        for mt_id in RULES:
            with self.subTest(mt=mt_id):
                self.assertFalse(evaluate(mt_id, {}))
    def test_all_declared_extra_guards_are_enforced(self):
        for mt_id, requirements in EXTRA.items():
            for key, value in requirements.items():
                def mutate(facts, k=key, v=value):
                    facts[k] = (not v) if isinstance(v, bool) else None
                with self.subTest(mt=mt_id, guard=key):
                    self.assertFalse(evaluate(mt_id, fixture(mt_id, mutate)))
    def test_mt51_common_access_failure_is_not_both_fail(self):
        facts = fixture('MT-51', lambda x: x.update(common_access_failure=True))
        self.assertFalse(evaluate('MT-51', facts))
    def test_mt38_requires_consumer_health_and_gate(self):
        for key in ('active_matches', 'consumer_matches', 'health_pass', 'gate_open'):
            facts = fixture('MT-38', lambda x, k=key: x.update({k: False}))
            self.assertFalse(evaluate('MT-38', facts))
    def test_mt58_cannot_create_new_revision(self):
        facts = fixture('MT-58', lambda x: x.update(new_revision_forbidden=False))
        self.assertFalse(evaluate('MT-58', facts))

if __name__ == '__main__':
    unittest.main(verbosity=2)
