"""The same W01/W03/W04 API used by the UI with an isolated native-effect fixture."""
import json
from pathlib import Path
import pytest
from app.adapters.browser.prompie_lesson import LIST, EDIT
from app.adapters.browser.prompie_service_membership import SERVICES, plan_from_wire, verify_membership_effect
from app.ports.types import PlatformList, Purpose, OperationType
from app.ports.external import AttemptEvidence, EffectState, FieldState, ObservedField, ObservationEvidence, ObservationScope, ObservationStatus
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept

REF=json.loads((Path(__file__).resolve().parents[2]/"app/adapters/platform_seed/reference_candidates/prompie-v4.json").read_text(encoding="utf8"))
def group(code,label,children):
    return {"code":code,"label":label,"url":LIST.format(service_code=code),"curriculum_urls":[EDIT.format(lessonId=x) for x in children]}


@pytest.mark.parametrize("unknown,cleanup",[(False,False),(True,False),(False,True)])
def test_service_membership_work_is_separate_from_curriculum_links(unknown,cleanup,monkeypatch):
    monkeypatch.setattr("app.adapters.mock.in_memory._now",lambda:NOW)
    h,c,csrf,account,browser=setup()
    h.db.platforms.seed(REF["name"],REF["homepage_url"],REF["reference"])
    svc=h.app.state.services
    svc.write_admission=lambda uow,target,purpose: True
    rap={**group("rap","랩 레슨",["original"]),"description":"Original intro"}
    vocal={**group("vocal","보컬 레슨",["clone"]),"description":""}
    state={"groups":[rap],"calls":[]}
    def observe(owner,target,scope,reference,work):
        assert owner==account and scope is ObservationScope.LIST
        children=[u for g in state["groups"] for u in g["curriculum_urls"]]
        items=[{"url":u,"title":"Fixture","observation":{"registration_status":{"state":"present","value":"registered","observed_at":NOW.isoformat()},**{k:{"state":"unsupported"} for k in ("exposure_status","review","student_requests")}}} for u in children]
        return ObservationEvidence(target,scope,ObservationStatus.CONFIRMED,items=items,observed_at=NOW,fields=(
            ObservedField("prompie_service_groups",FieldState.PRESENT,state["groups"],"fixture:groups"),))
    def execute(command,reference):
        assert isinstance(command.target,PlatformList) and command.purpose is Purpose.UPDATE
        assert not command.inputs and not command.materials and command.reference_version==4
        plan=plan_from_wire(command.prompie_membership)
        assert list(plan.before)==state["groups"]
        state["calls"].append(plan.action)
        after=[rap,vocal] if plan.action=="ADD" else [rap,{**vocal,"description":plan.description}] if plan.action=="INTRO" else [rap,{**vocal,"curriculum_urls":[]}] if plan.action=="CLEANUP" else [rap]
        state["groups"]=after
        if unknown:
            return AttemptEvidence(EffectState.UNKNOWN,command.claim_record_id,reason_code="response_lost")
        result=verify_membership_effect(plan,after)
        return AttemptEvidence(EffectState.CONFIRMED,command.claim_record_id,vocal["url"] if plan.action=="INTRO" else SERVICES,command.expected_effects,(
            ObservedField("prompie_membership_result",FieldState.PRESENT,{"groups":after,"created_children":list(result.created_children),"removed_children":list(result.removed_children)},"fixture:readback"),))
    browser.observe=observe;browser.execute=execute
    def read():
        r=accept(c,csrf,[{"platform_id":2}])
        assert r.status_code==202,r.text
        w=c.get(r.headers["location"]).json()["data"]
        assert w["results"][0]["prompie_services"]==state["groups"],w
        return r.json()["data"]["work_id"]
    def prep(action,work,description=None):
        return mutate(c,"POST","/preparations",csrf,json={"operation":"UPDATE","targets":[{"lesson_id":None,"platform_id":2,"observation_work_id":work,"prompie_membership":{"action":action,"label":"보컬 레슨",**({"description":description} if action=="INTRO" else {})}}]})
    def run(p):
        r=mutate(c,"POST","/executions",csrf,json={"preparation_id":p["preparation_id"],"targets":[{"lesson_id":None,"platform_id":2}]})
        assert r.status_code==202,r.text
        result=c.get(r.headers["location"])
        assert result.status_code==200,result.text
        return r.json()["data"]["work_id"],result.json()["data"]["results"][0]
    p=prep("ADD",read())
    assert p.status_code==200,p.text
    data=p.json()["data"]
    assert data["targets"][0]["affected_curricula"]==[] and state["calls"]==[]
    wid,result=run(data)
    assert result["lesson_id"] is None and result["applied_update"]=="not_required"
    assert result["external_effect"]==("unknown" if unknown else "confirmed"),result
    again,again_result=run(data)
    assert again==wid and again_result==result and state["calls"]==["ADD"]
    if unknown:
        assert prep("REMOVE",read()).status_code==409
    elif cleanup:
        assert result["prompie_membership_result"]["created_children"]==vocal["curriculum_urls"]
        from app.services.prompie_membership import pending_cleanup_for_service
        from app.services.transaction import run_read
        def pending():
            return run_read(svc.uow_factory,lambda uow:pending_cleanup_for_service(uow,account,2,{"code":"vocal","label":"보컬 레슨"},state["groups"]))
        assert pending()=={"label":"보컬 레슨","source_work_id":wid,"clone_urls":vocal["curriculum_urls"]}
        def cleanup_prep(url,source):
            return mutate(c,"POST","/preparations",csrf,json={"operation":"UPDATE","targets":[{"lesson_id":None,"platform_id":2,"observation_work_id":read(),"prompie_membership":{"action":"CLEANUP","label":"보컬 레슨","source_work_id":source,"clone_url":url}}]})
        assert cleanup_prep(rap["curriculum_urls"][0],wid).status_code==409
        p=cleanup_prep(vocal["curriculum_urls"][0],wid);assert p.status_code==200,p.text
        _,cleaned=run(p.json()["data"])
        assert cleaned["external_effect"]=="confirmed",cleaned
        assert cleaned["prompie_membership_result"]["removed_children"]==vocal["curriculum_urls"]
        assert state["groups"]==[rap,{**vocal,"curriculum_urls":[]}]
        assert state["calls"]==["ADD","CLEANUP"]
        assert pending() is None
        assert cleanup_prep(vocal["curriculum_urls"][0],wid).status_code==409
    else:
        assert result["prompie_membership_result"]["created_children"]==vocal["curriculum_urls"]
        desc="A test introduction for the vocal service with no edits to the original rap curriculum."
        p=prep("INTRO",read(),desc);assert p.status_code==200,p.text
        _,intro=run(p.json()["data"])
        assert intro["prompie_membership_result"]["groups"][1]["description"]==desc
        assert intro["prompie_membership_result"]["groups"][0]==rap
        p=prep("REMOVE",read());assert p.status_code==200,p.text
        assert p.json()["data"]["targets"][0]["affected_curricula"]==vocal["curriculum_urls"]
        _,removed=run(p.json()["data"])
        assert removed["prompie_membership_result"]["removed_children"]==vocal["curriculum_urls"]
        assert state["groups"]==[rap] and state["calls"]==["ADD","INTRO","REMOVE"]
        read()
    assert h.db.lessons.list_active(account)==[]
    claims=h.db.operations.find_by_first_ref(wid,OperationType.TASK,"UPDATE_EXTERNAL")
    assert len(claims)==1 and "lesson_version" not in claims[0].data
