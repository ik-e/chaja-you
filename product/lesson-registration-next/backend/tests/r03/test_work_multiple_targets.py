"""An approved work can update different applied slots on the same lesson."""
from dataclasses import replace

import pytest

from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, Tri, WriteFailureStage
from app.ports.types import OperationType
from app.services.write_projection import LessonTextMapping
from tests.r03.support import conforms, mutate
from tests.r03.test_external_read import URL, database_clock, setup
from tests.r03.test_preparation import FakeConverter, LATEST, item, linked, prepare, ready, seed_lesson

SECOND_URL = "https://second.invalid/listings/1"
TITLE = LATEST["lesson"]["title"]


def batch(operation, *, latest=LATEST, draft=None):
    harness, client, csrf, account, browser = setup()
    assert mutate(client, "PATCH", "/account/settings", csrf, json={"background_access": True}).status_code == 200
    harness.db.platforms.seed("Second", "https://second.invalid", {"version": 1})
    services = harness.app.state.services
    services.write_admission = lambda uow, target, purpose: True
    services.write_text_mappings = tuple(LessonTextMapping(i, 1, "sha256:rules", "title") for i in (1, 2))
    candidate = {**item("title", TITLE), "binding": {"field": "fixture_title"}}
    if operation == "UPDATE":
        candidate.update(applied_diff="CHANGED", applied_value="old")
    services.converter = FakeConverter(ready([candidate]))
    applied = None if operation == "CREATE" else [
        linked(URL, content={"lesson": {"title": "old"}}),
        linked(SECOND_URL, platform_id=2, content={"lesson": {"title": "old"}}),
    ]
    lesson_id = seed_lesson(harness, account, latest=latest, applied=applied, draft=draft)
    prepared = prepare((client, csrf, account), operation, (lesson_id, 1), (lesson_id, 2))
    assert prepared.status_code == 200
    data = prepared.json()["data"]
    assert [target["executable"] for target in data["targets"]] == [True, True]
    body = {"preparation_id": data["preparation_id"],
            "targets": [{"lesson_id": str(lesson_id), "platform_id": i} for i in (1, 2)]}
    commands = []

    def execute(command, reference):
        commands.append(command)
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id,
                               URL if command.target.platform_id == 1 else SECOND_URL,
                               command.expected_effects,
                               (ObservedField("title", FieldState.PRESENT, TITLE, "fixture:title"),))

    browser.execute = execute
    return harness, client, csrf, account, lesson_id, body, commands


def submit(client, csrf, body):
    request = mutate(client, "POST", "/executions", csrf, json=body)
    assert request.status_code == 202
    result = client.get(request.headers["location"])
    assert result.status_code == 200
    conforms("W04", result)
    return request.json()["data"]["work_id"], result.json()["data"]["results"]


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE", "DELETE"))
def test_same_work_can_apply_each_approved_platform_goal_to_the_same_lesson(operation):
    harness, client, csrf, account, lesson_id, body, commands = batch(operation)
    harness.db.commit_script = ["committed", "committed", "committed", "unknown_applied"]

    work_id, results = submit(client, csrf, body)

    assert [entry["platform_id"] for entry in results] == [1, 2]
    assert [(entry["external_effect"], entry["applied_update"]) for entry in results] == [
        ("confirmed", "confirmed"), ("confirmed", "confirmed"),
    ]
    assert [command.target.platform_id for command in commands] == [1, 2]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.latest == LATEST and row.version == 3
    if operation == "DELETE":
        assert row.applied is None
    else:
        assert [link["platform_id"] for link in row.applied] == [1, 2]
    claims = harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, operation + "_EXTERNAL")
    claim_results = [harness.db.operations.find_by_first_ref(task.id, OperationType.END)[0].data["result"]
                     for task in claims]
    assert [entry["applied_lesson_versions"] for entry in claim_results] == [
        {"before": 1, "after": 2}, {"before": 2, "after": 3},
    ]


def test_an_outside_lesson_change_between_sibling_goals_still_requires_reapproval():
    harness, client, csrf, account, lesson_id, body, commands = batch("DELETE")
    users_edit = {"lesson": {"title": "Edited while work was in progress"}}

    class Profiles:
        def release_work_resources(self, work_id):
            row = harness.db.lessons.get(lesson_id, account)
            assert harness.db.lessons.update(replace(row, draft=users_edit), row.version)
            return Tri.YES

    harness.app.state.services.external_profiles = Profiles()
    _, results = submit(client, csrf, body)

    assert [entry["external_effect"] for entry in results] == ["confirmed", "not_reached"]
    assert [command.target.platform_id for command in commands] == [1]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.draft == users_edit
    assert [link["platform_id"] for link in row.applied] == [2]


def test_second_deletion_cannot_retire_lesson_without_approved_retirement():
    harness, client, csrf, account, lesson_id, body, commands = batch("DELETE", latest=None)
    _, results = submit(client, csrf, body)

    assert [entry["external_effect"] for entry in results] == ["confirmed", "not_reached"]
    assert [command.target.platform_id for command in commands] == [1]
    row = harness.db.lessons.get(lesson_id, account)
    assert row.retired_at is None and [link["platform_id"] for link in row.applied] == [2]


@pytest.mark.parametrize('operation',['CREATE','UPDATE','DELETE'])
@pytest.mark.parametrize('uncertain_platform',[1,2])
@pytest.mark.parametrize('effect',[EffectState.UNKNOWN,EffectState.FAILED,EffectState.NOT_REACHED])
def test_sibling_goals_independent_and_reprepare_only_no_effect(operation,uncertain_platform,effect):
    draft={'lesson':{'title':'Unaffected draft'}}
    h,client,csrf,account,lid,body,commands=batch(operation,draft=draft)
    original=h.db.lessons.get(lid,account)
    browser=h.app.state.services.external_commands
    execute=browser.execute
    confirmed_platform=3-uncertain_platform
    def mixed(command,reference):
        if command.target.platform_id==uncertain_platform:
            commands.append(command)
            return AttemptEvidence(effect,command.claim_record_id,getattr(command.target,'url',None),reason_code='precondition_failed')
        return execute(command,reference)
    browser.execute=mixed
    work_id,results=submit(client,csrf,body)
    by={r['platform_id']:r for r in results}
    assert by[uncertain_platform]['external_effect']==effect.value
    assert by[uncertain_platform]['applied_update']=='not_required'
    assert by[confirmed_platform]['external_effect']==by[confirmed_platform]['applied_update']=='confirmed'
    assert [c.target.platform_id for c in commands]==[1,2]
    current=h.db.lessons.get(lid,account)
    assert current.latest==original.latest and current.draft==draft and current.version==original.version+1
    links={a['platform_id']:a for a in current.applied or []}
    if operation=='CREATE':
        assert set(links)=={confirmed_platform}
    elif operation=='DELETE':
        assert set(links)=={uncertain_platform}
    else:
        assert set(links)=={1,2} and links[confirmed_platform]['content']['lesson']['title']==TITLE
    if operation!='CREATE':
        assert links[uncertain_platform]==next(a for a in original.applied if a['platform_id']==uncertain_platform)
    same=mutate(client,'POST','/executions',csrf,json=body)
    assert same.status_code==202 and same.json()['data']['work_id']==work_id
    assert len(commands)==2
    fresh=prepare((client,csrf,account),operation,(lid,uncertain_platform)).json()['data']
    target=fresh['targets'][0]
    assert target['executable'] is (effect is not EffectState.UNKNOWN),target
    if effect is EffectState.UNKNOWN:
        assert target['errors'][0]['code']=='EXTERNAL_SCOPE_UNRESOLVED'
    assert ('preparation_id' in fresh) is (effect is not EffectState.UNKNOWN)
    assert len(commands)==2


@pytest.mark.parametrize('retry_platform',[1,2])
@pytest.mark.parametrize('valid',[True,False])
def test_proven_no_effect_retry_is_per_goal_and_unknown_neighbor_never_retries(retry_platform,valid):
    from tests.r03.test_write_retry import proof_for
    h,client,csrf,account,lid,body,commands=batch('CREATE')
    browser=h.app.state.services.external_commands
    verified=[]
    def execute(command,reference):
        commands.append(command)
        pid=command.target.platform_id
        if pid!=retry_platform:
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code='response_lost')
        if len([c for c in commands if c.target.platform_id==pid])==1:
            return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code='structure_changed',failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL if pid==1 else SECOND_URL,
                command.expected_effects,(ObservedField('title',FieldState.PRESENT,TITLE,'fixture:title'),))
    def verify(command,attempt,reference):
        verified.append(command.target.platform_id)
        p=proof_for(command)
        return p if valid else replace(p,effect_gate_never_opened=False)
    browser.execute=execute
    h.app.state.services.write_retry_executor=execute
    h.app.state.services.write_retry_proof=verify
    work_id,results=submit(client,csrf,body)
    by={r['platform_id']:r for r in results}
    assert by[retry_platform]['external_effect']==('confirmed' if valid else 'not_reached')
    assert by[3-retry_platform]['external_effect']=='unknown'
    assert verified==[retry_platform]
    assert [c.target.platform_id for c in commands].count(retry_platform)==(2 if valid else 1)
    assert [c.target.platform_id for c in commands].count(3-retry_platform)==1
    claims=h.db.operations.find_by_first_ref(work_id,OperationType.TASK,'CREATE_EXTERNAL')
    assert len(claims)==(3 if valid else 2)
    current=h.db.lessons.get(lid,account)
    assert [a['platform_id'] for a in current.applied or []]==([retry_platform] if valid else [])


@pytest.mark.parametrize('login_platform',[1,2])
def test_w03_target_login_progress_and_cancel_does_not_affect_sibling(login_platform):
    from datetime import timedelta
    from app.ports.external import ViewerGrant
    from tests.r03.support import NOW
    h,client,csrf,account,lid,body,commands=batch('UPDATE')
    services=h.app.state.services
    browser=services.external_commands
    foreign,foreign_csrf,_=h.sign_in(h.new_client(),'foreign')
    revoked=[];waiting=[]
    class Viewer:
        def open(self,owner,work,platform,target_url,expires_at):
            assert owner==account and platform==login_platform
            return ViewerGrant('https://viewer.invalid/target',platform,target_url,NOW+timedelta(seconds=10))
        def revoke(self,owner,work_record_id=None):
            revoked.append((owner,work_record_id))
    services.external_viewer=Viewer()
    original=browser.observe_access
    def observe(owner,target,purpose,work):
        browser.login_required=target.platform_id==login_platform
        response=original(owner,target,purpose,work)
        if browser.login_required and sum(probe[1].platform_id==login_platform for probe in browser.probes)>1:
            result=client.get(f'/works/{work}')
            conforms('W04',result)
            data=result.json()['data']; waiting.append(data)
            assert data['status']=='interaction_required'
            assert data['interaction']['platform_id']==login_platform
            progress={p['platform_id']:p for p in data['target_progress']}
            assert progress[login_platform]['state']=='login_required'
            peer=progress[3-login_platform]
            assert peer['state']==('pending' if login_platform==1 else 'ended')
            if peer['state']=='ended':assert peer['external_effect']==peer['applied_update']=='confirmed'
            assert foreign.get(f'/works/{work}').status_code==404
            assert mutate(foreign,'POST',f'/works/{work}/targets/{login_platform-1}/cancel-login',foreign_csrf).status_code==404
            assert mutate(client,'POST',f'/works/{work}/targets/{login_platform-1}/cancel-login',csrf).status_code==200
        return response
    browser.observe_access=observe
    work_id,results=submit(client,csrf,body)
    by={r['platform_id']:r for r in results}
    assert by[login_platform]['external_effect']=='not_reached'
    assert by[login_platform]['execution_diagnostic']['reason_code']=='goal_cancelled'
    assert by[3-login_platform]['external_effect']==by[3-login_platform]['applied_update']=='confirmed'
    assert [c.target.platform_id for c in commands]==[3-login_platform]
    assert len(waiting)==1 and revoked==[(account,work_id)]
    assert len(h.db.operations.find_by_first_ref(work_id,OperationType.TASK,'UPDATE_EXTERNAL'))==1
