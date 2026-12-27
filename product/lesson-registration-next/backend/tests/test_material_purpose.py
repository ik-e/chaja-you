"""R01 integration tests for the first Reference-bound W01 candidate rules."""

import json
from collections import Counter
from pathlib import Path
from uuid import uuid4

from app.ports.types import Purpose
from app.services.preparation.conversion import ConversionRequest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.service import ReferenceSnapshot, SupportFacts
from app.schemas.contract import CONTRACT


import pytest
from app.services.lesson.materials import (merge_snapshot_materials, validate_material_targets, latest_materials, MaterialError, typed_material_route_matches, approved_material_routes_match)
from app.services.operations.digest import canonical_digest
from app.api.lessons import _materials
from app.schemas.requests import MaterialIn
ROOT=Path(__file__).resolve().parents[1]
SEEDS=ROOT/"app/adapters/platform_seed/references"
def _seed(platform: str):
    return json.loads((SEEDS / f"{platform}.json").read_text(encoding="utf-8"))


def _request(seed, *, reference=None, latest=None, materials=None, purpose=Purpose.CREATE):
    ref = seed["reference"] if reference is None else reference
    snapshot = ReferenceSnapshot(
        platform_id=1,
        row_id=1,
        version=ref["version"],
        digest="fixture",
        reference=ref,
        homepage_url=seed["homepage_url"],
    )
    return ConversionRequest(
        account_id=7,
        lesson_id=uuid4(),
        purpose=purpose,
        latest=latest
        or {"lesson": {"title": "파이썬 기초 입문 과정 소개"}, "profile": {}},
        materials=[] if materials is None else materials,
        snapshot=snapshot,
        support=SupportFacts("supported", None),
    )



def m(name, role=None, target="/latest/lesson", mime="image/jpeg"):
    row={"url":"https://materials.example.test/"+name,"targets":[target],"media_type":mime,"width":1000,"height":800,"size_bytes":12345}
    if role is not None: row["purpose"]=role
    return row
def test_merge_contract_and_digest():
    old=[{"url":"https://example.test/a","targets":["/draft/lesson","/applied/0/content/lesson"],"purpose":"cover_image"}, {"url":"https://example.test/legacy","targets":["/draft/profile"]}]
    req=[{"url":old[0]["url"],"targets":["/latest/lesson"],"purpose":"cover_image"}]
    merged=merge_snapshot_materials(old,req,"latest")
    assert merged[0]["targets"]==old[0]["targets"]+["/latest/lesson"]
    assert merged[1]==old[1]
    validate_material_targets(merged,{"draft":{"lesson":{},"profile":{}},"latest":{"lesson":{}},"applied":[{"content":{"lesson":{}}}]})
    assert latest_materials(merged)==req
    assert canonical_digest(req)!=canonical_digest([{**req[0],"purpose":"detail_image"}])
    for wrong in [dict(req[0],purpose="detail_image"), {k:v for k,v in req[0].items() if k!="purpose"},dict(req[0],targets=["/latest/profile"])]:
        with pytest.raises(MaterialError): merge_snapshot_materials(old,[wrong],"latest")
    with pytest.raises(MaterialError): merge_snapshot_materials(old,[{"url":old[1]["url"],"targets":["/latest/lesson"],"purpose":"cover_image"}],"latest")
    assert _materials([MaterialIn(**req[0])])==req
    CONTRACT.validate_component("Material",req[0])
    CONTRACT.validate_component("DB_Lesson_Materials",merged)
def fields_for(platform, mats):
    seed=_seed(platform)
    rule=next(r for r in candidate_rule_sets() if r.platform_key==seed["homepage_url"])
    return {i["field_id"]:i for i in ConversionEngine(StaticRules([rule])).convert(_request(seed,materials=mats,purpose=Purpose.UPDATE)).items}
def test_kmong_separation_and_legacy():
    mats=[m("detail.jpg","detail_image"),m("cover.jpg","cover_image"),m("oldcover.jpg"),m("oldpackage.jpg",target="/latest/lesson/packages/0"),m("curriculum.jpg","curriculum_image",target="/latest/lesson/packages/0/curriculum"),m("video.mp4","intro_video",mime="video/mp4")]
    fields=fields_for("kmong",mats)
    for field,indices in [("KMONG-P08.2-F03",[1,2]),("KMONG-P08.2-F04",[0,3]),("KMONG-P08.2-F05",[5])]:
        assert fields[field]["value"]==[mats[i]["url"] for i in indices],fields[field]
    items=list(fields.values())
    assert typed_material_route_matches(mats[0],items,"https://kmong.com")
    assert not typed_material_route_matches(mats[4],items,"https://kmong.com")
def test_kmong_video_link_never_promoted_to_mp4():
    link={"url":"https://www.youtube.com/watch?v=abcdefghijk","targets":["/latest/lesson"],"purpose":"intro_video"}
    fields=fields_for("kmong",[m("video.mp4","intro_video",mime="video/mp4"),link])
    assert fields["KMONG-P08.2-F05"]["status"]=="NEEDS_INPUT"
    assert fields["KMONG-P08.2-F05"]["value"] is None
def test_approval_rejects_same_bytes_wrong_gallery():
    mat=m("detail.jpg","detail_image")
    row={"field_id":"KMONG-P08.2-F03","binding":{"locator":'css=#MAIN_GALLERY input[type="file"]'},"value":[mat["url"]]}
    assert not approved_material_routes_match([mat],{"material_files":[{"url":mat["url"]}],"plan_items":[row]},"CREATE","https://kmong.com")
def test_unsupported_media_remains_blocked():
    mat=m("video.mp4","intro_video",mime="video/mp4")
    for platform in ("https://hiphopplaya.com","https://soomgo.com","https://prompie.com","https://hiphople.com"):
        assert not typed_material_route_matches(mat,[],platform)
