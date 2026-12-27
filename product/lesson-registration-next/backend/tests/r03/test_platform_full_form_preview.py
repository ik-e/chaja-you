from pathlib import Path
import json
from app.services.preparation.engine import ConversionEngine,StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.test_backend_candidate_conversion import _seed,_request


def test_hiphople_full_form_can_be_converted_independent_of_execution():
    seed=_seed("hiphople");engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    description="Verified synthetic lesson body, no external posting."
    latest={"lesson":{"title":"Rap lesson", "description":description,"keywords":["rap"],"packages":[{"pricing":{"amount":30000,"price_time_unit":"PER_CLASS","minutes_per_class":60,"class_count":4}}]}}
    req=_request(seed,latest=latest)
    result=engine.convert_form(latest,1,snapshot=req.snapshot,materials=[])
    fields={x["field_id"]:x for x in result.items}
    assert fields["HIPHOPLE-P05-F02"]["value"].startswith(description)
    assert "30,000" in fields["HIPHOPLE-P05-F02"]["value"]
    assert fields["HIPHOPLE-P05-F02"]["status"]=="READY"
    assert fields["HIPHOPLE-P05.2-F02"]["status"]=="READY"
    assert not any(x.get("target","").startswith("UNMAPPED_INPUT:") for x in result.unresolved)


def _normal_package():
    return {"title":"랩 입문","description":"취미 입문 레슨",
            "participants":{"min":1,"max":1},
            "pricing":{"amount":30000,"price_time_unit":"PER_CLASS","price_group_scope":"PER_PERSON","tax_included":True,"minutes_per_class":60,"class_count":4},
            "schedule":[{"location":{"mode":"ONLINE","online_meeting_place":"Zoom"}}],
            "curriculum":{"items":[{"title":"기초","description":"리듬 연습"}],"stages":[{"title":"입문","item_indices":[0]}]}}


def test_hiphopplaya_body_keeps_two_package_prices_and_never_invents_location():
    seed=_seed("hiphopplaya");e=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    a=_normal_package();b={**a,"title":"심화","pricing":{**a["pricing"],"amount":50000}}
    latest={"lesson":{"title":"랩 레슨","description":"랩 레슨 소개","keywords":["레슨"],"packages":[a,b]}}
    req=_request(seed,latest=latest)
    form=e.convert_form(latest,1,snapshot=req.snapshot)
    body=next(r for r in form.items if r["field_id"]=="HIPHOPPLAYA-P05-F03")
    assert body["status"]=="READY"
    assert "30,000원" in body["value"] and "50,000원" in body["value"]
    assert "[1] 랩 입문" in body["value"] and "[2] 심화" in body["value"]


def test_prompie_candidate_price_and_stage_mapping_uses_one_exact_package():
    seed=_seed("prompie");e=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    latest={"lesson":{"title":"랩 레슨","description":"랩 레슨 소개","packages":[_normal_package()]}}
    req=_request(seed,latest=latest)
    form=e.convert(req)
    fields={r["field_id"]:r for r in form.items}
    assert fields["PROMPIE-P18-F07"]["value"]=="60분"
    assert fields["PROMPIE-P18-F08"]["value"]=="30000"
    assert fields["PROMPIE-P18-F11"]["value"]==["입문"]
    assert fields["PROMPIE-P18-F12"]["value"]==["리듬 연습"]
    for k in ("PROMPIE-P18-F07","PROMPIE-P18-F08","PROMPIE-P18-F11","PROMPIE-P18-F12"):
        assert fields[k]["status"]=="READY",fields[k]

def test_prompie_curriculum_round_trip_excludes_shared_profile_requirements():
    from app.services.import_projection import project_prompie_form
    seed=_seed("prompie"); engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    pkg=_normal_package()
    pkg["description"]="취미 입문 테스트"
    latest={"lesson":{"title":"Fixture","description":pkg["description"],"packages":[pkg]}}
    req=_request(seed,latest=latest)
    r=engine.convert_form(latest,req.snapshot.platform_id,snapshot=req.snapshot)
    assert r.readiness=="READY_FOR_APPROVAL"
    assert len(r.items)==11 and all(x["field_id"].startswith("PROMPIE-P18-") for x in r.items)
    form={x["field_id"]:x["value"] for x in r.items}
    restored=project_prompie_form(form)
    assert restored is not None
    r2=engine.convert_form(restored.content,req.snapshot.platform_id,snapshot=req.snapshot)
    # Price amount can be imported, but missing VAT/group facts must not
    # be invented merely to make the reverse round trip complete.
    assert {u["target"] for u in r2.unresolved}=={"PROMPIE-P18-F08"}
    assert "PRICE_TAX_AND_GROUP_SCOPE_UNVERIFIED" in restored.limitations
    assert restored.content["lesson"]["packages"][0]["pricing"]["amount"]==30000
    assert "tax_included" not in restored.content["lesson"]["packages"][0]["pricing"]
    assert {x["field_id"]:x["value"] for x in r2.items if x["status"]=="READY"}=={
        k:v for k,v in form.items() if k!="PROMPIE-P18-F08"}


def test_prompie_imported_precomposed_body_is_not_repeated_or_stale():
    from app.services.import_projection import project_prompie_form
    from copy import deepcopy
    seed=_seed("prompie");engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    pkg=_normal_package();pkg["description"]="취미 입문"
    req=_request(seed,latest={"lesson":{"description":pkg["description"],"packages":[pkg]}})
    form={x["field_id"]:x["value"] for x in engine.convert_form(req.latest,req.snapshot.platform_id,snapshot=req.snapshot).items}
    restored=project_prompie_form(form).content
    unchanged=engine.convert_form(restored,req.snapshot.platform_id,snapshot=req.snapshot)
    assert next(x for x in unchanged.items if x["field_id"]=="PROMPIE-P18-F10")["value"]==form["PROMPIE-P18-F10"]
    changed=deepcopy(restored);changed["lesson"]["packages"][0]["pricing"]["amount"]=99999
    result=engine.convert_form(changed,req.snapshot.platform_id,snapshot=req.snapshot)
    assert next(x for x in result.items if x["field_id"]=="PROMPIE-P18-F10")["status"]=="NEEDS_INPUT"

def test_board_sections_order_and_no_hidden_address():
    from app.services.preparation.engine import _hiphople_body, _hiphopplaya_body
    pkg=_normal_package()
    pkg["schedule"]=[{"location":{"mode":"IN_PERSON","region":"Seoul","address":"PRIVATE STREET","address_visibility":"HIDDEN"}}]
    values=["Introduction",[pkg],None,[{"question":"Q1","answer":"A1"}],"Closing notice"]
    for render in (_hiphople_body,_hiphopplaya_body):
        body=render(values)
        assert body.index("Introduction")<body.index("30,000")<body.index("Q1")<body.index("Closing notice")
        assert "PRIVATE STREET" not in body and "Seoul" not in body

def test_le_multiple_packages_use_body_price_instead_of_arbitrary_amount():
    seed=_seed("hiphople");engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    a=_normal_package();b={**a,"title":"Advanced","pricing":{**a["pricing"],"amount":50000}}
    latest={"lesson":{"title":"Rap lesson","description":"Introduction","keywords":["rap"],"packages":[a,b]}}
    req=_request(seed,latest=latest)
    fields={v["field_id"]:v for v in engine.convert_form(latest,req.snapshot.platform_id,snapshot=req.snapshot).items}
    assert fields["HIPHOPLE-P05.2-F02"]["value"]=="본문"
    assert "30,000" in fields["HIPHOPLE-P05-F02"]["value"] and "50,000" in fields["HIPHOPLE-P05-F02"]["value"]

def test_board_public_video_link_order_no_download_or_duplicate():
    for platform,field in (("hiphople","HIPHOPLE-P05-F02"),("hiphopplaya","HIPHOPPLAYA-P05-F03")):
        seed=_seed(platform);eng=ConversionEngine(StaticRules(list(candidate_rule_sets())))
        latest={"lesson":{"title":"Rap lesson","description":"Intro","keywords":["rap"],"packages":[_normal_package()]}}
        req=_request(seed,latest=latest)
        v=eng.convert_form(latest,req.snapshot.platform_id,snapshot=req.snapshot,materials=[
            {"url":"https://youtu.be/AbCdEf12345","targets":["/latest/lesson"]},
            {"url":"https://www.youtube.com/watch?v=AbCdEf12345","targets":["/latest/lesson"]}])
        body=next(f for f in v.items if f["field_id"]==field)
        assert body["status"]=="READY"
        assert body["value"].index("30,000")<body["value"].index("AbCdEf12345")
        assert body["value"].count("AbCdEf12345")== (2 if platform=="hiphopplaya" else 1)
