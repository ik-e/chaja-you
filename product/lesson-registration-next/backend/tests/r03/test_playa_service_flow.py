"""Service integration against an isolated platform double; no external network."""
import json
import pytest
from dataclasses import replace
from pathlib import Path
from app.main import compose_write_projection, compose_import_projector
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus, WriteFailureStage
from app.ports.types import Purpose, ExternalDetail
from app.services.preparation.engine import ConversionEngine,StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.import_projection import project_playa_form
from tests.r03.support import NOW,mutate
from tests.r03.test_external_read import setup,accept,database_clock
from tests.r03.test_preparation import seed_lesson,prepare
from app.adapters.browser.board import PLAYA,compile_board_plan,_bind
from html import unescape
import re

ROOT=Path(__file__).resolve().parents[2]/"app/adapters/platform_seed/references"
URL=_bind(PLAYA.detail,"314")
IMPORT_URL=_bind(PLAYA.detail,"315")
IMAGE="https://hiphopplaya.com/file/2612/authorized-fixture.png"
def form(title,description,html=None,images=None):
    return {"title":title,"description":description,"category":"홍보","body_html":html,
            "image_urls":images or [],"link_urls":["https://example.com/lesson"], "format_partial":False}

def test_playa_inverse_preserves_freeform_and_image_reference_without_inventing_price():
    candidate=project_playa_form(form("랩 레슨","월 4회 25만원",None,[IMAGE,"https://unrelated.example/image.png"]))
    assert candidate
    assert candidate.content["lesson"]["title"]=="랩 레슨"
    assert candidate.content["lesson"]["description"]=="월 4회 25만원"
    assert "packages" not in candidate.content["lesson"]
    assert candidate.media_urls==(IMAGE,)
    assert "EXTERNAL_IMAGE_REFERENCE_ONLY" in candidate.limitations
    assert project_playa_form(form("x","y","<p><script>x</script></p>")) is None

@pytest.mark.parametrize("materialize,unknown_update", [(False,False),(True,False),(False,True)])
def test_playa_service_create_update_read_import_delete(materialize,unknown_update):
    harness, client, csrf, account,browser=setup()
    seed=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))
    harness.db.platforms.seed(seed["name"],seed["homepage_url"],seed["reference"])
    services=harness.app.state.services
    services.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(services)
    compose_import_projector(services)
    imported_images=[]
    stable=(services.materials_base_url or "https://chaja.example")+"/materials/11111111-1111-4111-8111-111111111111"
    if materialize:
        def import_image(owner,url):
            assert owner==account and url==IMAGE
            imported_images.append(url)
            return stable
        services.import_image=import_image
    services.write_admission=lambda uow,target,purpose: True
    state={"exists":False,"title":None,"html":None,"category":None,"calls":[],"partial":False}
    def execute(command,ref):
        assert command.target.platform_id==2
        compiled=compile_board_plan(command,ref,PLAYA.origin)
        state["calls"].append(command.purpose.value)
        phase=command.purpose
        if phase is Purpose.DELETE:
            assert state["exists"] and compiled.target_url==URL
            state["exists"]=False
            return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects)
        assert not state["exists"] if phase is Purpose.CREATE else state["exists"]
        fields={PLAYA.title:"title",PLAYA.body:"html",PLAYA.category:"category"}
        for key,locator,value,previous in compiled.rows:
            if phase is Purpose.UPDATE:assert state[fields[locator]]==previous
            state[fields[locator]]=value
        state["exists"]=True
        if unknown_update and phase is Purpose.UPDATE:
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,URL,
                reason_code="response_lost",failure_stage=WriteFailureStage.SAVE)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,URL,command.expected_effects,
                    tuple(ObservedField(i["field_id"],FieldState.PRESENT,i["value"],"fixture:"+i["field_id"]) for i in command.inputs))
    def observe(owner,target,scope,reference,work):
        assert owner==account and target.platform_id==2
        if scope is ObservationScope.LIST:
            urls=[IMPORT_URL]+([URL] if state["exists"] else [])
            return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,items=[
                {"url":url,"title":"Fixture","observation":{"registration_status":{"state":"present","value":"등록됨","observed_at":NOW.isoformat()},"exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}} for url in urls])
        f=(form(state["title"],"수업 소개 수정",state["html"]) if getattr(target,"url",None)==URL
           else form("Imported lesson","Imported freeform price", "<p>Imported freeform price</p>",[IMAGE]))
        if getattr(target,"url",None)==URL:
            f["category"] = state["category"]
            f["format_partial"] = state["partial"]
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,observed_at=NOW,fields=(
            ObservedField("title",FieldState.PRESENT,f["title"],"fixture-title"),
            ObservedField("description",FieldState.PRESENT,f["description"],"fixture-description"),
            ObservedField("playa_form",FieldState.PRESENT,f,"browser:2:0123456789abcdef01234567"),
            *(ObservedField(k,FieldState.UNSUPPORTED,None,"fixture:"+k) for k in ("registration_status","exposure_status","review","student_requests"))),
            items=({"url":target.url,"title":f["title"]},))
    browser.execute=execute;browser.observe=observe
    latest={"lesson":{"title":"랩 레슨","description":"수업 소개","keywords":["홍보"]}}
    lid=seed_lesson(harness,account,latest=latest)
    def current_read():
        linked=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
        assert linked.status_code==202,linked.text
        return linked.json()["data"]["work_id"]
    def run(operation):
        observation_work_id=current_read() if operation=="UPDATE" else None
        prep=prepare((client,csrf,account),operation,(lid,2),observation_work_id=observation_work_id)
        assert prep.status_code==200,prep.text
        pd=prep.json()["data"]
        assert pd["targets"][0]["executable"],pd["targets"][0]["errors"]
        res=mutate(client,"POST","/executions",csrf,json={"preparation_id":pd["preparation_id"],"targets":[{"lesson_id":str(lid),"platform_id":2}]})
        assert res.status_code==202,res.text
        end=client.get(res.headers["location"])
        assert end.status_code==200,end.text
        outcome=end.json()["data"]["results"][0]
        if unknown_update and operation=="UPDATE":
            assert outcome["external_effect"]=="unknown",outcome
            assert outcome["applied_update"]=="not_required",outcome
        else:
            assert outcome["external_effect"]=="confirmed",outcome
            assert outcome["applied_update"]=="confirmed",outcome
        return res.headers["location"]
    run("CREATE")
    assert state["html"]=="<p>수업 소개</p>"
    row=harness.db.lessons.get(lid,account)
    assert row.applied[0]["content"]["lesson"]["description"]==state["html"]
    updated={"lesson":{**latest["lesson"],"title":"랩 레슨 수정","description":"수업 소개 수정"}}
    harness.db.lessons.update(replace(row,latest=updated,version=row.version+1),row.version)
    absent=prepare((client,csrf,account),"UPDATE",(lid,2)).json()["data"]
    assert absent["targets"][0]["errors"][0]["code"]=="EXTERNAL_OBSERVATION_REQUIRED"
    state["partial"] = True
    incomplete=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=current_read()).json()["data"]
    assert incomplete["targets"][0]["errors"][0]["code"]=="EXTERNAL_OBSERVATION_INCOMPLETE"
    state["partial"] = False
    # A category difference is not a supported edit (the observed edit form
    # exposes only reading the category, title/body are the approved write scope).
    state["category"] = "음악홍보"
    mismatch=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=current_read()).json()["data"]
    assert not mismatch["targets"][0]["executable"]
    state["category"] = "홍보"
    # A native post may already match the saved lesson even while the applied
    # snapshot still contains both old values. Compare each native field, never
    # infer either a write or an equality from the internal snapshot.
    state["title"] = updated["lesson"]["title"]
    state["html"] = "<p>수업 소개 수정</p>"
    unchanged=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=current_read()).json()["data"]
    assert "preparation_id" not in unchanged
    no_change=unchanged["targets"][0]
    assert no_change.get("update_status")=="no_change" and not no_change["executable"],json.dumps(no_change)
    assert not no_change["errors"] and not no_change["changes"] and not no_change["effects"]
    state["title"] = "externally edited"
    title_only=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=current_read()).json()["data"]
    assert title_only["targets"][0]["executable"]
    assert [(c["field_id"],c["before"],c["after"]) for c in title_only["targets"][0]["changes"]]==[
        ("HIPHOPPLAYA-P05-F02","externally edited",updated["lesson"]["title"])]
    state["title"] = updated["lesson"]["title"]
    state["html"] = "<p>outside edit</p>"
    body_only=prepare((client,csrf,account),"UPDATE",(lid,2),observation_work_id=current_read()).json()["data"]
    assert body_only["targets"][0]["executable"]
    assert [(c["field_id"],c["before"],c["after"]) for c in body_only["targets"][0]["changes"]]==[
        ("HIPHOPPLAYA-P05-F03","<p>outside edit</p>","<p>수업 소개 수정</p>")]
    # Make the applied snapshot stale on purpose. Native write must use the
    # independently re-read previous values, not those first registered.
    state["title"] = "externally edited"
    state["html"] = "<p>outside edit</p>"
    update_work=run("UPDATE")
    if unknown_update:
        old=client.get(update_work).json()
        for operation in ("UPDATE","DELETE"):
            blocked=prepare((client,csrf,account),operation,(lid,2)).json()["data"]
            assert not blocked["targets"][0]["executable"],blocked
            assert blocked["targets"][0]["errors"][0]["code"]=="EXTERNAL_SCOPE_UNRESOLVED"
        linked=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
        assert linked.status_code==202,linked.text
        linked_result=client.get(linked.headers["location"])
        assert linked_result.status_code==200,linked_result.text
        from tests.r03.test_external_read import records
        assert records(harness,account,linked.json()["data"]["work_id"])[1][0].data["result"]["read_status"]=="confirmed",linked_result.text
        retry=prepare((client,csrf,account),"UPDATE",(lid,2)).json()["data"]
        assert not retry["targets"][0]["executable"],retry
        from app.services.transaction import run_read
        from app.services.work_status import independent_delete_basis
        from datetime import timedelta
        get_basis=lambda owner,target,now: run_read(services.uow_factory,lambda uow: independent_delete_basis(uow,owner,2,lid,target,now))
        assert get_basis(account,URL,NOW)["read_work_id"]==linked.json()["data"]["work_id"]
        assert get_basis(account+1,URL,NOW) is None
        assert get_basis(account,URL.replace("314","315"),NOW) is None
        assert get_basis(account,URL,NOW+timedelta(minutes=16)) is None
        # A newer failed read cannot be replaced by an older positive read.
        browser.observe=lambda owner,target,scope,reference,work: ObservationEvidence(target,scope,ObservationStatus.UNKNOWN)
        rejected=accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}])
        assert rejected.status_code==202
        assert get_basis(account,URL,NOW) is None
        browser.observe=observe
        assert accept(client,csrf,[{"platform_id":2,"lesson_id":str(lid)}]).status_code==202
        assert get_basis(account,URL,NOW) is not None
    assert state["title"]=="랩 레슨 수정" and state["html"]=="<p>수업 소개 수정</p>"
    observed=accept(client,csrf,[{"platform_id":2}])
    assert observed.status_code==202
    read=client.get(observed.headers["location"])
    assert read.status_code==200
    imported=mutate(client,"POST","/imports",csrf,json={"work_id":observed.json()["data"]["work_id"],"targets":[{"platform_id":2,"url":IMPORT_URL,"lesson_id":None}]})
    assert imported.status_code==422, imported.text
    assert all(row.id == lid for row in harness.db.lessons.list_active(account))
    if materialize:
        assert not imported_images
    run("DELETE")
    assert not state["exists"] and state["calls"]==["CREATE","UPDATE","DELETE"]
    assert not harness.db.lessons.get(lid,account).applied
    if unknown_update:
        current = client.get(update_work).json()
        checks = current["data"].pop("current_checks")
        assert current == old
        assert checks[0]["url"] == URL and checks[0]["presence"] == "present"
        assert old["data"]["results"][0]["external_effect"] == "unknown"
def test_local_playa_validation_is_loopback_and_version_pinned():
    from app.services.reference.service import (LocalPlayaValidationSupport,NoEvidenceSupport,local_playa_validation_enabled)
    from app.ports.types import PlatformRow
    seed=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))
    env={"CHAJAYOU_TEST_PLAYA_WORKBENCH_ENABLED":"true","CHAJAYOU_TEST_PREVIEW_ENABLED":"true"}
    assert local_playa_validation_enabled(env,("http://127.0.0.1:15173",))
    assert not local_playa_validation_enabled(env,("https://service.example",))
    assert not local_playa_validation_enabled(env,("http://127.0.0.1:15173","https://service.example"))
    assert not local_playa_validation_enabled({},("http://127.0.0.1:15173",))
    h,_,_,_,_=setup()
    h.db.platforms.seed(seed["name"],seed["homepage_url"],seed["reference"])
    row=next(r for r in h.db.platforms.list_all() if r.homepage_url==seed["homepage_url"])
    policy=LocalPlayaValidationSupport(NoEvidenceSupport(),seed["reference"])
    assert NoEvidenceSupport().facts(2,row,Purpose.CREATE).availability=="unverified"
    assert policy.facts(2,row,Purpose.CREATE).availability=="supported"
    assert policy.facts(2,replace(row,reference={**row.reference,"version":4}),Purpose.CREATE).availability=="unverified"
def test_playa_w01_does_not_silently_drop_attachments():
    h,client,csrf,account,_=setup()
    seed=json.loads((ROOT/"hiphopplaya.json").read_text(encoding="utf8"))
    h.db.platforms.seed(seed["name"],seed["homepage_url"],seed["reference"])
    h.app.state.services.converter=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    lid=seed_lesson(h,account,latest={"lesson":{"title":"랩 레슨","description":"소개","keywords":["홍보"]}})
    row=h.db.lessons.get(lid,account)
    h.db.lessons.update(replace(row,materials=[{"url":IMAGE,"targets":["/latest/lesson"]}],version=row.version+1),row.version)
    result=prepare((client,csrf,account),"CREATE",(lid,2)).json()["data"]
    assert "preparation_id" not in result
    assert result["targets"][0]["errors"][0]["code"]=="WRITE_PLAN_UNAVAILABLE"
