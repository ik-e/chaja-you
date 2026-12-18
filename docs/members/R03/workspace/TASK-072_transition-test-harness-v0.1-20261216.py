#!/usr/bin/env python3
"""Table-driven MT/ST branch and guard harness. Standard library only."""
import json
import unittest
from pathlib import Path
DATA=json.loads(Path(__file__).with_name('TASK-072_transition-fixtures-v0.1-20261216.json').read_text(encoding='utf-8'))
TRANSITIONS=DATA['transitions']
BY_ID={row['id']:row for row in TRANSITIONS}
def evaluate_branch(source_state,signals):
    candidates=[row for row in TRANSITIONS if row['source']==source_state and row['condition'] in signals]
    if len(candidates)==0:return {'status':'NO_MATCH'}
    if len(candidates)>1:return {'status':'AMBIGUOUS'}
    row=candidates[0]
    return {'status':'ROUTED','transition_id':row['id'],'destination':row['destination']}
def resolve_transition(transition_id):
    row=BY_ID.get(transition_id)
    return {'ok':False,'reason':'UNKNOWN_TRANSITION'} if row is None else {'ok':True,'destination':row['destination']}
def guard_allows(transition_id,c=None):
    c=c or {}
    guards={
      'MT-38':lambda x:x.get('health')=='PASS' and x.get('activeMatches') is True and x.get('consumerMatches') is True and x.get('gate')=='OPEN',
      'MT-47':lambda x:x.get('health')=='PASS' and x.get('activeMatches') is True and x.get('consumerMatches') is True and x.get('gate')=='OPEN',
      'MT-50':lambda x:x.get('previousHealth')=='PASS' and x.get('activeMatches') is True and x.get('consumerMatches') is True and x.get('gate')=='OPEN',
      'MT-51':lambda x:x.get('oldHealth')=='FAIL' and x.get('newHealth')=='FAIL' and x.get('sameScope') is True and x.get('oldEvidenceFresh') is True and x.get('newEvidenceFresh') is True and x.get('independentEvidence') is True,
      'MT-53':lambda x:x.get('incidentDurable') is True or x.get('existingHandoff') is True,
      'ST-11':lambda x:x.get('executionMode')=='APPROVED_WORK' and x.get('approvalValid') is True and x.get('planValid') is True and x.get('pinsValid') is True and x.get('claimValid') is True and x.get('exceptionPolicyApproved') is True,
      'ST-13':lambda x:x.get('executionMode')=='DIAGNOSTIC_ONLY' and x.get('externalWrite') is False,
      'ST-15':lambda x:x.get('sendStatus') in ('SENT','SEND_UNKNOWN') and x.get('sameWriteRetry') is False and x.get('readOnlyReconcile') is True,
      'ST-16':lambda x:x.get('sendStatus')=='NOT_SENT_CONFIRMED' and x.get('blocked') is True,
      'ST-24':lambda x:x.get('priorStatus') in ('STARTED','UNKNOWN') and x.get('claimValid') is True and x.get('readOnlyAuthorized') is True,
      'MT-44':lambda x:x.get('sameAttemptLookup') is True and x.get('rollbackReissue') is False,
      'MT-29':lambda x:x.get('sameAttemptLookup') is True and x.get('writeReissue') is False,
      'MT-36':lambda x:x.get('activationOutcome')=='UNKNOWN' and x.get('authoritativeRecheck') is True,
      'MT-40':lambda x:x.get('authoritativeRecheck') is True and x.get('writeReissue') is False}
    fn=guards.get(transition_id)
    return True if fn is None else bool(fn(c))
def evaluate_transition(source_state,signals,context=None):
    result=evaluate_branch(source_state,signals)
    if result['status']!='ROUTED':return result
    if not guard_allows(result['transition_id'],context):return {'status':'GUARD_REJECTED','transition_id':result['transition_id']}
    return result
class LedgerTests(unittest.TestCase):
    def test_85_rows_unique_ids_and_groups(self):
        self.assertEqual(len(TRANSITIONS),85);self.assertEqual(len(BY_ID),85)
        self.assertEqual(sum(x['id'].startswith('MT-') for x in TRANSITIONS),60)
        self.assertEqual(sum(x['id'].startswith('ST-') for x in TRANSITIONS),25)
    def test_source_statuses_preserved(self):
        self.assertTrue(all(x['source_test_status']=='NOT_RUN' for x in TRANSITIONS))
    def test_every_id_resolves(self):
        for row in TRANSITIONS:
            with self.subTest(id=row['id']):self.assertEqual(resolve_transition(row['id']),{'ok':True,'destination':row['destination']})
    def test_unknown_id_rejected(self):self.assertFalse(resolve_transition('MT-99')['ok'])
class BranchCaseTests(unittest.TestCase):
    def test_positive_negative_and_conflict_cases(self):
        for case in DATA['branch_cases']:
            with self.subTest(id=case['id']):self.assertEqual(evaluate_branch(case['source_state'],case['signals']),case['expected'])
    def test_wrong_source_cases(self):
        for case in DATA['wrong_source_cases']:
            with self.subTest(id=case['id']):self.assertEqual(evaluate_branch(case['source_state'],case['signals']),case['expected'])
    def test_wrong_condition_cases(self):
        for case in DATA['wrong_condition_cases']:
            with self.subTest(id=case['id']):self.assertEqual(evaluate_branch(case['source_state'],case['signals']),case['expected'])
class CriticalGuardTests(unittest.TestCase):
    def test_selected_guard_cases(self):
        for case in DATA['guard_cases']:
            with self.subTest(id=case['id']):self.assertEqual(guard_allows(case['transition_id'],case['context']),case['expected_allowed'])
    def test_guarded_transition_rejects_missing_context(self):
        for tid in ['MT-38','MT-47','MT-50','MT-51','MT-53','ST-11','ST-13','ST-15','ST-16','ST-24','MT-44','MT-29','MT-36','MT-40']:
            with self.subTest(id=tid):self.assertFalse(guard_allows(tid,{}))
if __name__=='__main__':unittest.main(verbosity=2)
