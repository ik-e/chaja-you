import json
from pathlib import Path
from collections import Counter

from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.ports.types import Purpose
from tests.test_backend_candidate_conversion import _request, _seed


def test_form_conversion_is_independent_of_work_and_preserves_stage_values():
    seed = _seed("kmong")
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    materials = [
        {"url": "https://files.test/cover.png", "targets": ["/latest/lesson"], "media_type": "image/png", "size_bytes": 10000, "width": 1000, "height": 800},
        {"url": "https://files.test/detail.png", "targets": ["/latest/lesson/packages/0"], "media_type": "image/png", "size_bytes": 10000, "width": 1000, "height": 1000},
        {"url": "https://files.test/video.mp4", "targets": ["/latest/lesson"], "media_type": "video/mp4", "size_bytes": 10000},
    ]
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req = _request(seed, latest=fixture, materials=materials, purpose=Purpose.CREATE)
    form = engine.convert_form(fixture, req.snapshot.platform_id, snapshot=req.snapshot, materials=materials)
    assert form.readiness == "READY_FOR_APPROVAL"
    assert Counter(row["status"] for row in form.items) == {"READY": 34, "NOT_CONVERTED": 5}
    assert len({row["field_id"] for row in form.items}) == len(form.items)
    assert len({row["form_page"] for row in form.items}) == 2
    assert form.resolved_target_url is None
    assert all(row["applied_diff"] == "NOT_APPLICABLE" for row in form.items)
    expected = {row["field_id"]: row["value"] for row in form.items if row["status"] == "READY"}
    selected = {}
    for purpose, count in [(Purpose.CREATE, 4), (Purpose.UPDATE, 30)]:
        result = engine.convert(_request(seed, latest=fixture, materials=materials, purpose=purpose))
        assert result.readiness == "READY_FOR_APPROVAL"
        stage = {row["field_id"]: row["value"] for row in result.items if row["status"] == "READY"}
        assert len(stage) == count
        assert not set(stage) & set(selected)
        selected.update(stage)
    assert selected == expected
    assert engine.convert_form(fixture, 999, snapshot=req.snapshot, materials=materials).run_status == "FAILED"


def test_form_does_not_claim_complete_when_required_detail_image_missing():
    seed = _seed("kmong")
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    req = _request(seed, latest=fixture)
    form = engine.convert_form(fixture, req.snapshot.platform_id, snapshot=req.snapshot)
    assert form.readiness != "READY_FOR_APPROVAL"
    assert any(row["field_id"] == "KMONG-P08.2-F03" and row["status"] == "NEEDS_INPUT" for row in form.items)
    # The separately authorized legacy CREATE stage remains available for the already-tested workflow.
    assert engine.convert(req).readiness == "READY_FOR_APPROVAL"


def test_kmong_form_price_basis_and_optional_attachments():
    import copy
    seed = _seed("kmong")
    fixture = json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    materials = [{"url": "https://files.test/cover.jpg", "targets": ["/latest/lesson"], "media_type": "image/jpeg", "size_bytes": 10000, "width": 1000, "height": 800}]
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    snapshot = _request(seed, latest=fixture).snapshot
    for unit in ("TOTAL", "PER_CLASS", "PER_HOUR"):
        latest = copy.deepcopy(fixture)
        for package in latest["lesson"]["packages"]:
            package["pricing"]["price_time_unit"] = unit
        latest["lesson"]["keywords"].append("새 검색 레슨")
        form = engine.convert_form(latest, 1, snapshot=snapshot, materials=materials)
        fields = {item["field_id"]: item for item in form.items}
        expected = []
        for p in latest["lesson"]["packages"]:
            pricing = p["pricing"]
            total = pricing["amount"]
            if unit in ("PER_CLASS", "PER_HOUR"):
                total *= pricing["class_count"]
            if unit == "PER_HOUR":
                total = total * pricing["minutes_per_class"] // 60
            expected.append(total)
        assert fields["KMONG-P08.3.1-F04"]["value"] == expected
        assert fields["KMONG-P08.4-F01"]["value"] == latest["lesson"]["keywords"][3:]
        assert fields["KMONG-P07-F02"]["value"] == latest["lesson"]["keywords"][0]
        assert fields["KMONG-P08.2-F04"]["status"] == "NOT_CONVERTED"
        assert fields["KMONG-P08.2-F05"]["status"] == "NOT_CONVERTED"
    latest = copy.deepcopy(fixture)
    latest["lesson"]["packages"][0]["pricing"]["tax_included"] = False
    form = engine.convert_form(latest, 1, snapshot=snapshot, materials=materials)
    price = next(item for item in form.items if item["field_id"] == "KMONG-P08.3.1-F04")
    assert price["status"] == "NEEDS_INPUT"
    assert form.readiness != "READY_FOR_APPROVAL"
