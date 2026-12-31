import json
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from uuid import UUID

from app.adapters.browser.prompie_lesson import compile_prompie_plan, PROMPIE_PREFIX, EDIT
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus, ViewerGrant
from app.ports.types import Purpose
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import seed_lesson, prepare
from tests.r03.test_platform_full_form_preview import _normal_package

SEED=json.loads((Path(__file__).resolve().parents[2]/'app/adapters/platform_seed/references/prompie.json').read_text(encoding='utf8'))
URL=EDIT.format(lessonId='fixtureA')
IMPORT_URL=EDIT.format(lessonId='fixtureB')


import pytest

@pytest.mark.parametrize("unknown_update", [False, True])
@pytest.mark.parametrize("delayed_login", [False, True])
def test_prompie_service_normal_forms_crud_and_import(unknown_update, delayed_login, monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    h,client,csrf,account,browser=setup()
    h.db.platforms.seed(SEED['name'],SEED['homepage_url'],SEED['reference'])
    svc=h.app.state.services;svc.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(svc);compose_import_projector(svc)
    svc.write_admission=lambda uow,target,purpose:True
    state={'exists':False,'facts':{},'calls':[]}
    opened=[]; revoked=[]
    browser.login_required=True
    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            assert owner==account and platform==2 and target_url=='https://prompie.com'
            opened.append(work)
            browser.login_required=False
            return ViewerGrant("https://viewer.invalid/prompie", platform, target_url, NOW+timedelta(seconds=10))
        def revoke(self, owner, work=None):
            revoked.append((owner,work))
    svc.external_viewer=Viewer()

    def execute(command,ref):
        if command.purpose is Purpose.CREATE:
            assert len(opened)==1 and command.prompie_service=={'code':'rap','label':'랩 레슨'}
        plan=compile_prompie_plan(command,ref,'rap')
        state['calls'].append(command.purpose.value)
        if command.purpose is Purpose.DELETE:
            assert state['exists'] and plan.target_url==URL
            state['exists']=False
            return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects)
        assert state['exists']==(command.purpose is Purpose.UPDATE)
        values={i['field_id']:i['value'] for i in command.inputs}
        if command.purpose is Purpose.UPDATE:
            prior=state['facts']
            for i in command.inputs:
                k=i['field_id'];old=(prior[PROMPIE_PREFIX+'F06']==('private','small_group','big_group')[int(k[-1])]) if k.startswith(PROMPIE_PREFIX+'F06-') else prior[k]
                assert i['expected_previous']==old
            radios=[values.pop(PROMPIE_PREFIX+f'F06-{i}', None) for i in range(3)]
            if any(value is not None for value in radios):
                values[PROMPIE_PREFIX+'F06']=('private','small_group','big_group')[radios.index(True)]
            values={**prior, **values}
        state['facts']=values;state['exists']=True
        if unknown_update and command.purpose is Purpose.UPDATE:
            from app.ports.external import WriteFailureStage
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, URL,
                                   reason_code="response_lost", failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects,tuple(ObservedField(i['field_id'],FieldState.PRESENT,i['value'],'fixture:'+i['field_id']) for i in command.inputs))
    def observe(owner,target,scope,reference,work):
        assert owner==account
        if scope is ObservationScope.LIST:
            children=[IMPORT_URL]+([URL] if state['exists'] else [])
            groups=[{"code":"rap","label":"랩 레슨","url":"https://prompie.com/partners/profile/me/service-intro/?service_code=rap","curriculum_urls":children}]
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(ObservedField("prompie_service_groups",FieldState.PRESENT,groups,"browser:2:"+"c"*24),),items=[{'url':u,'title':'Fixture','observation':{'registration_status':{'state':'present','value':'registered','observed_at':NOW.isoformat()},'exposure_status':{'state':'unsupported'},'review':{'state':'unsupported'},'student_requests':{'state':'unsupported'}}} for u in [IMPORT_URL]+([URL] if state['exists'] else [])])
        facts={**state['facts']}
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(ObservedField('prompie_form',FieldState.PRESENT,facts,'browser:2:'+'a'*24), ObservedField('registration_status',FieldState.PRESENT,'registered','browser:2:'+'b'*24), *(ObservedField(k,FieldState.UNSUPPORTED,None,None) for k in ('exposure_status','review','student_requests'))),items=({'url':target.url,'title':'Imported fixture'},))
    browser.execute=execute;browser.observe=observe
    package=_normal_package();package['description']='\ucde8\ubbf8 \uc785\ubb38 \ud14c\uc2a4\ud2b8';latest={'lesson':{'title':'Fixture','subject':'랩','description':package['description'],'packages':[package]}}
    lid=seed_lesson(h,account,latest=latest)
    def run(op):
        observation_work_id=None
        internal_before=h.db.lessons.get(lid,account)
        if op in ("CREATE","UPDATE"):
            read=accept(client,csrf,[{"platform_id":2,**({"lesson_id":str(lid)} if op=="UPDATE" else {})}])
            assert read.status_code==202,read.text
            observation_work_id=read.json()["data"]["work_id"]
            if delayed_login and op=="CREATE":
                # User logins can consume 7 minutes before this goal finishes.
                # Mutate timestamps only inside the in-memory fixture.
                rows=h.db.operations.rows
                task=next(r for r in rows if r.action=="EXTERNAL_GOAL" and r.record_refs[:1]==(observation_work_id,))
                rows[:]=[replace(r,created_at=NOW-timedelta(minutes=7)) if r.id in (observation_work_id,task.id) else r for r in rows]
                # Stale exact-goal completion must not borrow later work-end freshness.
                end=next(r for r in rows if r.type.value=="END" and r.record_refs[:1]==(task.id,))
                rows[:]=[replace(r,created_at=NOW-timedelta(minutes=6)) if r.id==end.id else r for r in rows]
                stale=prepare((client,csrf,account),op,(lid,2),observation_work_id=observation_work_id).json()["data"]["targets"][0]
                assert not stale["executable"] and stale["errors"][0]["code"]=="EXTERNAL_OBSERVATION_UNCONFIRMED"
                # Preparation opens a transaction and may replace the fixture list.
                rows=h.db.operations.rows
                rows[:]=[replace(r,created_at=NOW) if r.id==end.id else r for r in rows]
        prep=prepare((client,csrf,account),op,(lid,2),observation_work_id=observation_work_id); assert prep.status_code==200,prep.text
        pd=prep.json()['data'];assert pd['targets'][0]['executable'],json.dumps(pd,ensure_ascii=True)
        if op=='UPDATE':
            changes={c['field_id']:c for c in pd['targets'][0]['changes']}
            assert changes[PROMPIE_PREFIX+'F01']['before']=='Externally changed title'
            assert changes[PROMPIE_PREFIX+'F01']['after']=='Changed title'
            assert h.db.lessons.get(lid,account)==internal_before
        res=mutate(client,'POST','/executions',csrf,json={'preparation_id':pd['preparation_id'],'targets':[{'lesson_id':str(lid),'platform_id':2}]})
        assert res.status_code==202,res.text
        result=client.get(res.headers['location']).json()['data']['results'][0]
        if unknown_update and op == 'UPDATE':
            assert result['external_effect']=='unknown' and result['applied_update']=='not_required',result
        else:
            assert result['external_effect']=='confirmed' and result['applied_update']=='confirmed',result
        return res.headers['location']
    run('CREATE')
    assert revoked==[(account,opened[0])]
    row=h.db.lessons.get(lid,account)
    h.db.lessons.update(replace(row,latest={'lesson':{**latest['lesson'],'packages':[{**package,'title':'Changed title'}]}},version=row.version+1),row.version)
    state['facts'][PROMPIE_PREFIX+'F01']='Externally changed title'
    update_work=run('UPDATE')
    if unknown_update:
        old=client.get(update_work).json()
        for op in ('UPDATE','DELETE'):
            blocked=prepare((client,csrf,account),op,(lid,2)).json()['data']
            assert not blocked['targets'][0]['executable']
        linked=accept(client,csrf,[{'platform_id':2,'lesson_id':str(lid)}])
        assert linked.status_code==202
        from app.services.transaction import run_read
        from app.services.work_status import independent_delete_basis
        basis=lambda owner,url,now: run_read(svc.uow_factory,lambda uow: independent_delete_basis(uow,owner,2,lid,url,now))
        assert basis(account,URL,NOW) is not None, json.dumps([old,client.get(linked.headers['location']).json()],ensure_ascii=True)
        assert basis(account,URL,NOW)['read_work_id']==linked.json()['data']['work_id']
        assert basis(account+1,URL,NOW) is None
        assert basis(account,IMPORT_URL,NOW) is None
        assert basis(account,URL,NOW+timedelta(minutes=16)) is None
        assert not prepare((client,csrf,account),'UPDATE',(lid,2)).json()['data']['targets'][0]['executable']
    assert state['facts'][PROMPIE_PREFIX+'F01']=='Changed title'
    observed=accept(client,csrf,[{'platform_id':2}]);assert observed.status_code==202
    imported=mutate(client,'POST','/imports',csrf,json={'work_id':observed.json()['data']['work_id'],'targets':[{'platform_id':2,'url':IMPORT_URL,'lesson_id':None}]})
    assert imported.status_code==202,imported.text
    end=client.get(imported.headers['location']).json()['data']['results'][0]
    assert end['result']=='confirmed',end
    lesson=h.db.lessons.get(UUID(end['lesson_id']),account).draft['lesson']
    assert lesson['packages'][0]['pricing']['amount']==30000 and 'tax_included' not in lesson['packages'][0]['pricing']
    run('DELETE')
    assert state['calls']==['CREATE','UPDATE','DELETE'] and not state['exists']
    if unknown_update:
        current = client.get(update_work).json()
        checks = current["data"].pop("current_checks")
        assert current == old
        assert checks[0]["url"] == URL and checks[0]["presence"] == "present"
        assert old["data"]["results"][0]["external_effect"] == "unknown"


def test_prompie_price_display_normalizes_only_valid_grouping():
    from app.adapters.browser.prompie_lesson import canonical_price_input, WritePlanRejected
    import pytest
    assert canonical_price_input('65,000')=='65000'
    assert canonical_price_input('65000')=='65000'
    for bad in ('65,00','65.000','65,000\uac19\uc740','-1','1,000,000,000,000'):
        with pytest.raises(WritePlanRejected): canonical_price_input(bad)

def test_import_save_prepare_preserves_same_target_observed_curriculum(monkeypatch):
    """Exercise W02/I01/L05/W01 using the real routers, projector and converter.
    Browser reads are a synthetic observed fixture; no external writes occur.
    """
    from copy import deepcopy
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    h, client, csrf, account, browser = setup()
    h.db.platforms.seed(SEED["name"], SEED["homepage_url"], SEED["reference"])
    svc = h.app.state.services
    svc.converter = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(svc)
    compose_import_projector(svc)
    svc.write_admission = lambda uow, target, purpose: True
    values = {
        "F01": "Fixture curriculum", "F02": "Custom purpose text", "F03": "Any skill level",
        "F04": "Venue by agreement", "F05": "4-8 weeks",
        "F06": "private", "F07": "90\ubd84", "F08": "65000",
        "F10": "An existing observed lesson description.",
        "F11": ["A", "B", "C"], "F12": ["First", "Second", "Third"],
    }
    facts = {PROMPIE_PREFIX + k: v for k, v in values.items()}
    def observe(owner, target, scope, reference, work):
        assert owner == account
        if scope is ObservationScope.LIST:
            return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, observed_at=NOW, items=[
                {"url": IMPORT_URL, "title": values["F01"], "observation": {
                    "registration_status": {"state": "present", "value": "registered", "observed_at": NOW.isoformat()},
                    "exposure_status": {"state": "unsupported"}, "review": {"state": "unsupported"},
                    "student_requests": {"state": "unsupported"}}}])
        return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, observed_at=NOW,
            fields=(ObservedField("prompie_form", FieldState.PRESENT, facts, "browser:2:"+'c'*24),
                ObservedField("registration_status", FieldState.PRESENT, "registered", "browser:2:"+'d'*24),
                *(ObservedField(k, FieldState.UNSUPPORTED, None, None)
                  for k in ("exposure_status", "review", "student_requests"))),
            items=({"url": target.url, "title": values["F01"]},))
    browser.observe = observe
    browser.execute = lambda *args: pytest.fail("No external write allowed in this test")
    observed = accept(client, csrf, [{"platform_id": 2}])
    assert observed.status_code == 202
    imported = mutate(client, "POST", "/imports", csrf, json={
        "work_id": observed.json()["data"]["work_id"],
        "targets": [{"platform_id": 2, "url": IMPORT_URL, "lesson_id": None}]})
    assert imported.status_code == 202
    end = client.get(imported.headers["location"]).json()["data"]["results"][0]
    assert end["result"] == "confirmed", end
    lid = UUID(end["lesson_id"])
    original = deepcopy(h.db.lessons.get(lid, account).draft)
    assert original["lesson"]["packages"][0]["pricing"] == {
        "amount": 65000, "price_time_unit": "PER_CLASS", "minutes_per_class": 90}
    preparation = {}
    def save_and_prepare(content, operation):
        saved = mutate(client, "PUT", f"/lessons/{lid}/latest", csrf,
                       json={"content": content, "materials": []})
        assert saved.status_code == 200, saved.text
        observation_work_id=None
        if operation=="UPDATE":
            read=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
            assert read.status_code==202,read.text
            observation_work_id=read.json()["data"]["work_id"]
        res = prepare((client, csrf, account), operation, (lid, 2), observation_work_id=observation_work_id)
        assert res.status_code == 200, res.text
        preparation.update(res.json()["data"])
        return preparation["targets"][0]

    changed = deepcopy(original)
    pkg = changed["lesson"]["packages"][0]
    # Simulate a save that includes empty optional arrays and changes the title only.
    pkg["preparations"] = []
    pkg["schedule"] = []
    pkg["curriculum"]["classes"] = []
    pkg["title"] = "New fixture title"
    target = save_and_prepare(changed, "UPDATE")
    assert target["executable"], json.dumps(target, ensure_ascii=True)
    assert {i["field_id"]: i["value"] for i in target["inputs"]} == {
        PROMPIE_PREFIX+"F01": "New fixture title"}
    assert "tax_included" not in pkg["pricing"] and "price_group_scope" not in pkg["pricing"]
    unchanged = save_and_prepare(original, "UPDATE")
    assert not unchanged["executable"] and not unchanged["missing"], unchanged
    assert unchanged["update_status"] == "no_change" and not unchanged["errors"] and not unchanged["effects"], unchanged
    altered_price = deepcopy(changed)
    altered_price["lesson"]["packages"][0]["pricing"]["amount"] = 70000
    price_and_title = save_and_prepare(altered_price, "UPDATE")
    assert price_and_title["executable"], price_and_title
    assert {i["field_id"]: i["value"] for i in price_and_title["inputs"]} == {
        PROMPIE_PREFIX+"F01": "New fixture title", PROMPIE_PREFIX+"F08": "70000"}

    # Same-target preservation does not make a new listing from unverified price facts.
    from app.services.preparation.conversion import ConversionRequest
    from tests.test_backend_candidate_conversion import _request
    req = _request(SEED, latest=changed, purpose=Purpose.CREATE)
    assert svc.converter.convert(req).readiness != "READY_FOR_APPROVAL"
    # A source copied to a different target URL or edited by the client is not trusted.
    applied = h.db.lessons.get(lid, account).applied[0]
    update = replace(req, purpose=Purpose.UPDATE, applied=applied, target_url=URL)
    assert svc.converter.convert(update).readiness != "READY_FOR_APPROVAL"
    bad = deepcopy(changed)
    bad["lesson"]["platform_source"]["prompie"][PROMPIE_PREFIX+"F08"] = "1"
    # A changed client-side source is not authoritative. With the private fee
    # now independently convertible from typed lesson facts, it is safe to
    # retain the real prior amount rather than block the unrelated title edit.
    tampered = svc.converter.convert(replace(update, latest=bad, target_url=IMPORT_URL))
    assert tampered.readiness == "READY_FOR_APPROVAL"
    price = next(item for item in tampered.items if item["field_id"] == PROMPIE_PREFIX + "F08")
    assert price["value"] == "65000" and price["applied_value"] == "65000"
    assert price["applied_diff"] == "SAME"
    assert price.get("sources") and all(
        "/platform_source/" not in source["pointer"] for source in price["sources"])

    # A later pure title correction has a new applied title but the same
    # independently observed per-field source values for price/body/etc.
    next_applied = deepcopy(applied)
    next_applied["content"]["lesson"]["platform_source"]["prompie"][PROMPIE_PREFIX+"F01"] = "New fixture title"
    next_latest = deepcopy(changed)
    next_latest["lesson"]["packages"][0]["title"] = "Another title"
    following = svc.converter.convert(replace(update, latest=next_latest, target_url=IMPORT_URL,
                                               applied=next_applied))
    assert following.readiness == "READY_FOR_APPROVAL", following.unresolved


    # R02 reproduction: the current external fee changes after import.
    facts[PROMPIE_PREFIX+"F08"] = "62500"
    target = save_and_prepare(original, "UPDATE")
    assert target["executable"], target
    assert target["changes"] == [{"field_id": PROMPIE_PREFIX+"F08",
        "label": "1회당 레슨비용", "before": "62500", "after": "65000"}]
    calls = []
    def execute(command, reference):
        plan = compile_prompie_plan(command, reference, "rap")
        assert plan.target_url == IMPORT_URL
        assert len(command.inputs) == 1
        change = command.inputs[0]
        assert change["field_id"] == PROMPIE_PREFIX+"F08"
        assert change["expected_previous"] == facts[change["field_id"]]
        facts[change["field_id"]] = change["value"]
        calls.append(change["field_id"])
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, IMPORT_URL,
            command.expected_effects, (ObservedField(change["field_id"], FieldState.PRESENT,
                change["value"], "fixture:price-readback"),))
    browser.execute = execute
    res = mutate(client, "POST", "/executions", csrf, json={
        "preparation_id": preparation["preparation_id"],
        "targets": [{"lesson_id": str(lid), "platform_id": 2}]})
    assert res.status_code == 202, res.text
    result = client.get(res.headers["location"]).json()["data"]["results"][0]
    assert result["external_effect"] == "confirmed" and result["applied_update"] == "confirmed", result
    persisted = h.db.lessons.get(lid, account)
    assert calls == [PROMPIE_PREFIX+"F08"]
    assert persisted.applied[0]["content"] == original
    assert persisted.latest == original
    assert facts[PROMPIE_PREFIX+"F10"] == values["F10"]
    edited = deepcopy(original)
    edited["lesson"]["packages"][0]["pricing"]["amount"] = 70000
    target = save_and_prepare(edited, "UPDATE")
    assert target["executable"] and len(target["inputs"]) == 1, target
    res = mutate(client, "POST", "/executions", csrf, json={
        "preparation_id": preparation["preparation_id"],
        "targets": [{"lesson_id": str(lid), "platform_id": 2}]})
    assert res.status_code == 202, res.text
    result = client.get(res.headers["location"]).json()["data"]["results"][0]
    assert result["external_effect"] == result["applied_update"] == "confirmed", result
    persisted = h.db.lessons.get(lid, account)
    projected = persisted.applied[0]["content"]["lesson"]
    assert projected["packages"][0]["pricing"]["amount"] == 70000
    assert projected["platform_source"]["prompie"][PROMPIE_PREFIX+"F08"] == "70000"
    assert projected["packages"][0]["curriculum"] == original["lesson"]["packages"][0]["curriculum"]
    assert projected["description"] == original["lesson"]["description"]
    assert persisted.latest == edited
    assert calls == [PROMPIE_PREFIX+"F08"] * 2
