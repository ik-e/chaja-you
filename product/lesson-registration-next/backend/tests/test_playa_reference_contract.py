"""V3 reference inventory and exact bounded field roundtrip, not live IMPORT."""
import json
from pathlib import Path
from uuid import UUID

import pytest

from app.adapters.browser.board import PLAYA, _actions, _bind, compile_board_plan
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.external import WriteCommand
from app.ports.types import CreateTarget, LinkedDetail, Purpose
from app.services.import_projection import project_playa_form
from app.services.lesson.playa_html import sanitize_playa_markup
from app.services.lesson.playa_observation import BODY, CATEGORY, CHOICES, TITLE
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.test_backend_candidate_conversion import _request, _seed

ROOT = Path(__file__).resolve().parents[1]/"app/adapters/platform_seed"
REFERENCE = json.loads((ROOT/"references/hiphopplaya.json").read_text(encoding="utf8"))["reference"]
PID = 5
LID = UUID("11111111-1111-4111-8111-111111111111")
URL = _bind(PLAYA.detail, "314")


def test_v3_inventory_all_controls_have_stored_evidence_and_exact_category_scope():
    keys = [f'{p["page_url"]} {i["locator"]["fixed"]}' for p in REFERENCE["pages"] for i in p["items"]]
    sources = json.loads((ROOT/"evidence.json").read_text(encoding="utf8"))["hiphopplaya"]
    assert REFERENCE["version"] == 3
    assert len(REFERENCE["pages"]) == 7
    assert len(set(keys)) == len(keys) == len(sources) == 51
    assert set(keys) == set(sources)
    assert sources[f"{PLAYA.detail} {PLAYA.owner_edit}"] == "live_20261223_r03_owner_test_post"
    assert sources[f"{PLAYA.edit} {PLAYA.title}"] == "live_20261223_r03_user_update"
    assert REFERENCE["session_policy"]["automation_permission"] == "unknown"
    category = _actions(REFERENCE, PLAYA.create, PLAYA.category, "INPUT")
    assert len(category) == 1
    values = next(c["value"]["values"] for c in category[0]["constraints"] if c["kind"] == "value_choices")
    assert {v.get("value",v["label"]) for v in values} == CHOICES
    assert len(_actions(REFERENCE, PLAYA.edit, PLAYA.category, "READ")) == 1
    assert not _actions(REFERENCE, PLAYA.edit, PLAYA.category, "INPUT")
    for locator in (PLAYA.title,PLAYA.body):
        assert len(_actions(REFERENCE,PLAYA.create,locator,"INPUT")) == 1
        assert len(_actions(REFERENCE,PLAYA.edit,locator,"INPUT")) == 1


@pytest.mark.parametrize("category", sorted(CHOICES))
def test_exact_create_native_binding_and_rich_observed_roundtrip_without_invented_package(category):
    source = '<p style="text-align: center;"><strong>Title</strong></p><p>250,000 won / 4 lessons<br><a href="https://example.com/lesson">Details</a></p>'
    native = sanitize_playa_markup(source)
    assert native and not native.omitted and not native.images and native.html == source
    form = {"title":"Title","description":"Title\n250,000 won / 4 lessons\nDetails","category":category,
            "body_html": native.html, "image_urls":[], "link_urls":list(native.links),"format_partial":False}
    projected = project_playa_form(form)
    assert projected is not None
    assert "packages" not in projected.content["lesson"]
    assert "FREEFORM_PRICE_AND_PACKAGE_RELATION_UNVERIFIED" in projected.limitations
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req = _request(_seed("hiphopplaya"),latest=projected.content)
    output = engine.convert_form(projected.content,req.snapshot.platform_id,snapshot=req.snapshot)
    ready = [item for item in output.items if item["status"]=="READY"]
    assert {i["field_id"]:i["value"] for i in ready} == {CATEGORY:category,TITLE:"Title",BODY:source}
    command = WriteCommand(8,7,1,CreateTarget(PID,LID),Purpose.CREATE,3,
        tuple({"field_id":i["field_id"],"binding":i["binding"],"value":i["value"]} for i in ready),
        expected_effects=("EXTERNAL_CREATE",))
    assert {r[1] for r in compile_board_plan(command,REFERENCE,PLAYA.origin).rows} == {PLAYA.category,PLAYA.title,PLAYA.body}
    # Native edit evidence covers viewing the old category, not changing it.
    row = {"field_id":CATEGORY,"binding":{"page_url":PLAYA.edit,"locator":PLAYA.category,"locator_kind":"fixed"},
           "value":next(v for v in CHOICES if v!=category),"expected_previous":category}
    update = WriteCommand(9,7,1,LinkedDetail(PID,LID,URL),Purpose.UPDATE,3,(row,),
                          expected_effects=("EXTERNAL_UPDATE",))
    with pytest.raises(WritePlanRejected):
        compile_board_plan(update,REFERENCE,PLAYA.origin)
    edited = json.loads(json.dumps(projected.content))
    edited["lesson"]["description"]="Replacement prose"
    result = engine.convert_form(edited,req.snapshot.platform_id,snapshot=req.snapshot)
    body = next(i["value"] for i in result.items if i["field_id"]==BODY)
    assert body == "<p>Replacement prose</p>" and "250,000" not in body
