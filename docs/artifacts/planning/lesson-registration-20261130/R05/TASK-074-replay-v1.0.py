"""Replay the historical TASK-074 v1.0 logical test without editing files.

From the repository root: python docs/artifacts/planning/lesson-registration-20261130/R05/TASK-074-replay-v1.0.py
Requires git, Python, jsonschema, and the pinned commit in the local history.
The evaluator is the recovered historical simulation. It makes no external calls.
"""

import json
import re
import subprocess

from jsonschema import Draft202012Validator

BASELINE = "d7d93cea6831482f6958f096b721dea0a9f171cd"
MACHINE = "docs/artifacts/planning/lesson-registration-20261130/R05/TASK-074-execution-design-20261216.json"
HUMAN = "docs/members/R05/workspace/TASK-074_execution-design-draft-20261216.md"


def read_baseline(path):
    return subprocess.check_output(
        ["git", "cat-file", "blob", f"{BASELINE}:{path}"], encoding="utf-8"
    )


if not __debug__:
    raise SystemExit("Run without -O. This replay uses assertions.")

design = json.loads(read_baseline(MACHINE))
exception = design["exception_design"]
recorded = exception["logical_verification"]
proposal_schema = exception["ai"]["synthetic_output_schema"]
reference_schema = json.loads(read_baseline(design["sources"]["reference"]))
for schema in (reference_schema, proposal_schema):
    Draft202012Validator.check_schema(schema)
schema_validator = Draft202012Validator(proposal_schema)

reference_pages = recorded["synthetic_reference_fixture"]
Draft202012Validator(reference_schema).validate(reference_pages)
pages = dict(zip(("CREATE", "UPDATE", "DELETE", "READ"), reference_pages, strict=True))
examples = recorded["synthetic_valid_proposal_examples"]
write_proposal, read_proposal, empty_proposal = (
    examples[name] for name in ("write", "read", "hold")
)
steps = write_proposal["steps"]
url_root = "https://platform.example.test/lessons/"
for proposal in (write_proposal, read_proposal, empty_proposal):
    schema_validator.validate(proposal)

invalids = {
    'free_url': {**write_proposal, 'url':url_root},
    'missing_unconfirmed_items': {key:value for key,value in write_proposal.items() if key != 'unknown_items'},
    'script_step': {**write_proposal,'steps':[{**steps[0],'script':'invalid'}]},
    'missing_value_ref': {**write_proposal,'steps':[{key:value for key,value in steps[1].items() if key != 'value_ref'}]},
    'insufficient_evidence_with_steps': {**write_proposal,'status':'INSUFFICIENT_EVIDENCE'},
    'write_effect_for_read_step': {**write_proposal,'steps':[{**steps[0],'effect':'APPROVED_WRITE'}]},
}
for name, payload in invalids.items():
    assert not schema_validator.is_valid(payload), name
uncertain_proposal = {**write_proposal, 'steps':[steps[0], {**steps[1], 'effect':'UNKNOWN'}, *steps[2:]]}
unbound_proposal = {**write_proposal, 'steps':[{**steps[0], 'target_handle':'TGT-2'}, *steps[1:]]}
assert schema_validator.is_valid(uncertain_proposal)
assert schema_validator.is_valid(unbound_proposal)
material_unknown = {**write_proposal, 'unknown_items':['The expected effect cannot be verified']}
assert schema_validator.is_valid(material_unknown)

same = dict.fromkeys(('target','value','effect','scope','verification'), True)

contract_fields = {c['id']:set(c['fields']) for c in design['runtime_contracts']}

def public_fields_valid(contract, submitted_fields):
    return set(submitted_fields) <= contract_fields[contract]

def evaluate(facts):
    info = {'goal':'UPDATE', 'failure':None, 'target_count':1, 'active':'FAILED', 'prior':'FAILED',
            'previous_send':'NOT_SENT','closed':False,'approval':True,'read_allowed':True,
            'diagnosis_allowed':True,'execution_allowed':True,'effect_claim_available':True,
            'separate_route_approved':False, 'operator_enabled':True,
            'operator_enabled_immediately_before_send':True,
            'public_input_fields':['request_ref'], 'local_account_match':True, 'supported_platform':True,
            'supported_action':True, 'plan_readiness':'APPROVED', 'plan_issue':None, 'latest_unchanged':True,
            'fresh_approval':True,'target_observed':True,'evidence_fresh':True,'rights_current':True,
            'same_requirement':True,'same_effect':True,'same_side_effect':True,'recovered':False,
            'pins_state':'CURRENT','title':'Sample','observed_effect':'OBSERVED','internal_success':True}
    info.update(facts)
    goal = info['goal']
    model_count = 0
    effect_count = 0
    path = []

    def record(result):
        return {'result':result, 'edges':path+['E10'], 'model_calls':model_count, 'effect_attempts':effect_count}

    def verify():
        path.append('E09')
        if goal == 'READ':
            return record('READ_VERIFIED')
        if info['observed_effect'] == 'UNKNOWN':
            return record('EFFECT_UNKNOWN')
        if info['observed_effect'] == 'PARTIAL':
            return record('PARTIAL')
        if not info['internal_success']:
            return record('VERIFIED_INTERNAL_CONFLICT')
        return record('VERIFIED')

    if info['closed'] or info['previous_send'] != 'NOT_SENT':
        path.append('E01')
        if info['closed']:
            return record('RETURN_EXISTING')
        return record('RETURN_EXISTING_AND_RECONCILE' if info['read_allowed'] else 'EFFECT_UNKNOWN')
    if not public_fields_valid('IF-R01-IN', info['public_input_fields']) or not info['local_account_match']:
        path.append('E01')
        return record('AUTH_BOUNDARY_BLOCKED')
    if not info['supported_platform'] or not info['supported_action']:
        path.append('E01')
        return record('BLOCKED')
    if goal != 'READ' and not info['approval']:
        path.append('E02')
        return record('NEEDS_APPROVAL')
    path.append('E03')
    if not info['latest_unchanged'] and goal != 'READ':
        path.append('E04')
        return record('NEEDS_APPROVAL')
    blocked_plan_issues = {'UNBOUND','HOLD','CONSTRAINT_UNKNOWN','BINDING_NOT_FOUND','OPERATION_SCOPE_UNKNOWN'}
    if goal != 'READ' and (info['plan_readiness'] != 'APPROVED' or info['plan_issue'] in blocked_plan_issues):
        path.append('E04')
        return record('BLOCKED')
    retention = (
        info.get('new_reference_revalidated') is True and info.get('equivalence_evidence') is True
        and info.get('equivalence') == same and info.get('approval_scope_confirmed') is True
    )
    valid_pins = info['pins_state'] == 'CURRENT' or retention
    if info['failure'] is None and not valid_pins:
        path.append('E04')
        return record('HOLD')
    page = pages[goal]
    input_rules = [a['constraints'][0]['value'] for item in page['items'] for a in item['actions'] if a['type']=='INPUT']
    if any(not rule['min'] <= len(info['title']) <= rule['max'] for rule in input_rules):
        path.append('E04')
        return record('BLOCKED')

    if info['failure'] is None:
        if goal == 'READ':
            assert any(a['type']=='READ' for item in page['items'] for a in item['actions'])
            path.append('E05')
            return verify()
        action = page['items'][-1]['actions'][-1]
        assert action['effect']['operation'] == goal and action['changes']
        path.append('E06')
    else:
        if (info['failure'] not in exception['selection']['eligible_change_kinds']
            or info['active'] != 'FAILED' or info['prior'] != 'FAILED'
            or not info['diagnosis_allowed'] or not info['evidence_fresh']
            or not info['rights_current'] or (goal == 'READ' and not info['read_allowed'])):
            path.append('E04')
            return record('HOLD')
        model_count += 1
        path.append('E11')
        policy = info.get('proposal', 'read' if goal=='READ' else 'write')
        if policy in ('timeout', 'insufficient'):
            path.append('E13')
            return record('DIAGNOSIS_ONLY')
        path.append('E12')
        proposal = {'write':write_proposal,'read':read_proposal,'free_url':invalids['free_url'],
                    'unknown_effect':uncertain_proposal,'unbound_target':unbound_proposal,
                    'material_unknown':material_unknown}[policy]
        if info['recovered'] or not info['execution_allowed'] or not info['separate_route_approved'] or not info['operator_enabled']:
            path.append('E15')
            return record('DIAGNOSIS_ONLY')
        verified = (
            schema_validator.is_valid(proposal) and not proposal['unknown_items']
            and proposal['goal_ref'] == 'GOAL-1' and proposal['incident_ref'] == 'INC-1'
            and info['target_count'] == 1 and info['target_observed'] and info['same_requirement']
            and info['same_effect'] and info['same_side_effect'] and valid_pins
            and all(step['effect'] != 'UNKNOWN' and step['target_handle'] == 'TGT-1'
                    and step['evidence_ref'] in proposal['evidence_refs']
                    and step['evidence_ref'] == 'EVD-1' and step['expected_observation'] == 'OBS-1'
                    and step.get('value_ref','VAL-1') == 'VAL-1' for step in proposal['steps'])
        )
        allowed_steps = ('OPEN_VERIFIED_VIEW', 'READ_TARGET', 'VERIFY_RESULT')
        if goal == 'READ':
            verified = verified and all(step['kind'] in allowed_steps for step in proposal['steps'])
        else:
            verified = verified and sum(step['kind']=='SUBMIT_APPROVED_GOAL' for step in proposal['steps']) == 1
        if not verified:
            path.append('E15')
            return record('HOLD')
        if goal == 'READ':
            path.append('E16')
            return verify()
        path.append('E14')
    if 'E14' in path and not info['operator_enabled_immediately_before_send']:
        path.append('E07')
        return record('BLOCKED')
    if not info['fresh_approval'] or not info['effect_claim_available']:
        path.append('E07')
        return record('NEEDS_APPROVAL' if not info['fresh_approval'] else 'BLOCKED')
    effect_count += 1
    path.append('E08')
    return verify()

edges = {edge['id']:edge for edge in design['state']['edges']}
nodes = {node['id'] for node in design['state']['nodes']}
assert len(edges) == len(design['state']['edges'])
assert all(edge['from'] in nodes and edge['to'] in nodes for edge in edges.values())
cases = exception["synthetic_cases"]
assert cases and len({case["id"] for case in cases}) == len(cases)
covered = set()
for case in cases:
    observed = evaluate(case["synthetic_input_overrides"])
    assert observed == case["observed_offline"], (case["id"], observed)
    assert (
        observed["result"], observed["edges"], observed["model_calls"], observed["effect_attempts"]
    ) == (
        case["result"], case["edges"], case["max_model_calls"], case["max_effect_attempts"]
    ), case["id"]
    assert observed["model_calls"] <= exception["selection"]["synthetic_model_calls_limit"]
    assert observed["effect_attempts"] <= exception["selection"]["synthetic_effect_attempts_limit"]
    cursor = "PRECHECK"
    for edge_id in observed["edges"]:
        assert edges[edge_id]["from"] == cursor, case["id"]
        cursor = edges[edge_id]["to"]
        covered.add(edge_id)
    assert cursor == "END", case["id"]
assert covered == set(edges)
semantic_rejections = ['unknown_effect', 'unbound_target', 'material_unknown']
for variant in semantic_rejections:
    outcome = evaluate({'failure':'LOCATOR','proposal':variant,'separate_route_approved':True})
    assert outcome['edges'] == 'E03 E11 E12 E15 E10'.split() and outcome['effect_attempts'] == 0
assert evaluate({'failure':'FORM','previous_send':'SENT'})['model_calls'] == 0

auth = design['final_logical_design']['local_authentication']
assert auth['session_handle']['scope'] == 'LOCAL_ONLY'
assert not auth['session_handle']['server_transport'] and not auth['session_handle']['model_access']
assert 'session_handle' in contract_fields['IF-LOCAL-AUTH']
assert design['final_logical_design']['status'] == 'COMPLETE_LOGICAL_DESIGN'
assert exception['execution_policy']['owner'] == '운영자'
assert exception['approval_retention_exception']['equivalence_required'] == ['대상','적용값','실행 효과','영향 범위','결과 확인 기준']
assert {'revision_id','generation','admission'} == set(next(c for c in design['runtime_contracts'] if c['id']=='IF-R04-IN')['reference_metadata'])
assert {'masked_expected_observation','masked_actual_observation_or_unknown_reason','send_state','effect_status'} <= contract_fields['IF-R03-OUT']
blocked_keys = ['session_handle','browser_cookie','credential','remote_debug_ref','restorable_session']
egress_denials = 0
for contract in ['IF-R01-IN','IF-R01-OUT','IF-R03-OUT']:
    marker = next(iter(contract_fields[contract]))
    assert public_fields_valid(contract, [marker])
    for key in blocked_keys:
        assert not public_fields_valid(contract, [marker,key])
        egress_denials += 1


graphs = re.findall(r"~~~mermaid\n(.*?)\n~~~", read_baseline(HUMAN), re.DOTALL)
assert len(graphs) == recorded["mermaid_diagrams_rendered"]
assert set(re.findall(r"\bE\d{2}\b", " ".join(graphs))) == covered
assert len(cases) == recorded["workflow_cases"]
assert sorted(covered) == recorded["covered_edge_ids"]
assert len(pages) == recorded["reference_schema_pages"]
assert list(invalids) == recorded["proposal_schema_rejections"]
assert semantic_rejections == recorded["proposal_semantic_rejections"]
assert egress_denials == recorded["public_contract_local_auth_fields_rejected"]

print(
    f"PASS: {len(cases)} cases, {len(covered)} edges, {len(pages)} Reference pages, "
    f"{len(invalids)} schema and {len(semantic_rejections)} semantic rejections, "
    f"{egress_denials} authentication field rejections."
)
