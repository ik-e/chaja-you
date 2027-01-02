"""Nested curriculum mapping compatibility, no external calls."""
from copy import deepcopy
from app.services.preparation.engine import (_package_curriculum,_kmong_service_process,_prompie_stage_rows,_kmong_services)
from app.services.preparation.curriculum_images import bind_curriculum_images
from app.services.lesson.materials import purpose_target_matches
from app.services.lesson.curriculum import stage_rows
from app.schemas.contract import Contract
from pathlib import Path
import json

def package():
    return {"title":"Basic lesson","curriculum":{"classes":[
        {"title":"First session","stages":[{"title":"Breathing","description":"Practice the breathing technique slowly and receive feedback."},{"title":"Voice","description":"Practice sustained notes at a comfortable volume."}]},
        {"title":"Second session","stages":[{"title":"Performance","description":"Apply the techniques to a practice song."}]}
    ]}}

def test_nested_conversions_and_material_route():
    p=package(); before=deepcopy(p)
    rows=_package_curriculum([[p],""])
    assert len(rows)==3 and rows[0]=="First session · Breathing · Practice the breathing technique slowly and receive feedback."
    assert _prompie_stage_rows([[p]],title=True)==["Breathing","Voice","Performance"]
    assert _prompie_stage_rows([[p]],title=False)[1]=="Practice sustained notes at a comfortable volume."
    process=_kmong_service_process([[p],"",None])
    assert "First session · Breathing" in process and "Second session · Performance" in process
    assert _kmong_service_process([[p],"","Existing explicit process"])=="Existing explicit process"
    url="https://materials.test/materials/11111111-1111-4111-8111-111111111111"
    target="/latest/lesson/packages/0/curriculum/classes/1/stages/0"
    bound=bind_curriculum_images({"lesson":{"packages":[p]}},[{"purpose":"curriculum_image","url":url,"targets":[target],"media_type":"image/png"}])
    assert len(bound)==1 and bound[0].row==2 and bound[0].description==rows[2]
    assert purpose_target_matches("curriculum_image",target)
    assert p==before

def test_nested_and_legacy_wire_shapes_are_distinct():
    from jsonschema import Draft202012Validator
    from referencing import Registry,Resource
    from referencing.jsonschema import DRAFT202012
    spec=json.loads((Path(__file__).resolve().parents[2]/"app/schemas/openapi-v17.5.json").read_text(encoding="utf8"))
    registry=Registry().with_resource("urn:spec",Resource.from_contents(spec,default_specification=DRAFT202012))
    validator=Draft202012Validator({"$ref":"urn:spec#/components/schemas/DB_Lesson_Curriculum"},registry=registry)
    assert validator.is_valid(package()["curriculum"])
    assert validator.is_valid({"items":[{"title":"Old"}],"classes":[{"title":"One","item_indices":[0]}]})
    assert not validator.is_valid({"items":[{"title":"Old"}],**package()["curriculum"]})
    assert not validator.is_valid({"classes":[{"title":"Mixed","stages":[{"title":"New"}],"item_indices":[0]}]})

def test_actual_reference_bound_conversion_for_nested_fields():
    from tests.test_backend_candidate_conversion import _seed,_request
    from app.services.preparation.engine import ConversionEngine,StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from app.ports.types import Purpose
    from app.schemas.contract import CONTRACT
    latest={"lesson":{"title":"Music lesson","description":"Lesson description.","packages":[package()]}}
    CONTRACT.validate_component("DB_Lesson_Content",latest)
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    for key,expected in {
        "kmong":{"KMONG-P08.5-F04":["First session · Breathing · Practice the breathing technique slowly and receive feedback.","First session · Voice · Practice sustained notes at a comfortable volume.","Second session · Performance · Apply the techniques to a practice song."],"KMONG-P08.5-F02":["Breathing","Voice","Performance"]},
        "prompie":{"PROMPIE-P18-F11":["Breathing","Voice","Performance"],"PROMPIE-P18-F12":["Practice the breathing technique slowly and receive feedback.","Practice sustained notes at a comfortable volume.","Apply the techniques to a practice song."]},
    }.items():
        result=engine.convert(_request(_seed(key),purpose=Purpose.UPDATE,latest=latest))
        fields={item["field_id"]:item for item in result.items}
        for field,value in expected.items():
            assert fields[field]["status"]=="READY",fields[field]
            assert fields[field]["value"]==value
