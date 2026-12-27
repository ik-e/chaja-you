"""Cross-platform round-trip of verified form facts, not a live-site write."""

import json
import re
from html import unescape
from pathlib import Path

import pytest
from app.services.import_projection import (
    materialize_kmong_images,
    project_kmong_form,
    project_le_form,
    project_playa_form,
    project_prompie_form,
    project_soomgo_form,
)
from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from tests.r03.test_platform_full_form_preview import _normal_package
from tests.test_backend_candidate_conversion import _request, _seed

CDN = "https://static.cdn.kmong.com/gigs/fixture.jpg"
STORED = "https://materials.chaja-you.local/materials/00000000-0000-0000-0000-000000000001"


def image(url):
    return {
        "url": url,
        "targets": ["/latest/lesson"],
        "media_type": "image/jpeg",
        "size_bytes": 1000,
        "width": 652,
        "height": 488,
    }


def fixture(name):
    if name == "kmong":
        latest = json.loads(
            (Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(
                encoding="utf-8"
            )
        )
        return latest, [image(CDN)]
    if name == "soomgo":
        return {
            "profile": {
                "activity_name": "Fixture teacher",
                "summary": "Rap lessons",
                "description": "Website: https://example.com",
                "credentials": [
                    {"type": "학력", "description": "학교: Music University\n전공: Music"}
                ],
            },
            "lesson": {
                "description": "Detailed lesson profile",
                "keywords": ["랩"],
                "faq": [
                    {"question": q, "answer": f"Answer {i}"} for i, q in enumerate(FAQ_QUESTIONS)
                ],
            },
        }, []
    return {
        "lesson": {
            "title": "랩 레슨",
            "description": "랩 레슨 소개",
            "keywords": ["랩 레슨"],
            "packages": [_normal_package()],
        }
    }, []


def ready(result):
    return {x["field_id"]: x["value"] for x in result.items if x["status"] == "READY"}


@pytest.mark.parametrize(
    ("name", "expected_ready", "expected_unavailable", "limit"),
    [
        ("kmong", 32, {"KMONG-P08.2-F06"}, "CURRICULUM_PACKAGE_ASSOCIATION_LOST"),
        ("prompie", 11, {"PROMPIE-P18-F08"}, "PRICE_TAX_AND_GROUP_SCOPE_UNVERIFIED"),
        ("soomgo", 10, set(), "MEDIA_UPLOAD_AND_ORIGINAL_NOT_OBSERVED"),
        ("hiphople", 6, {"HIPHOPLE-P05-F04"}, "BOARD_RICH_FORMAT_AND_TAGS_NOT_IMPORTED"),
        ("hiphopplaya", 3, set(), "FREEFORM_PRICE_AND_PACKAGE_RELATION_UNVERIFIED"),
    ],
)
def test_forward_observed_inverse_forward(name, expected_ready, expected_unavailable, limit):
    latest, materials = fixture(name)
    req = _request(_seed(name), latest=latest, materials=materials)
    engine = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    before_form = engine.convert_form(latest, 1, snapshot=req.snapshot, materials=materials)
    before = ready(before_form)
    restored_materials = []
    if name == "kmong":
        observed = {
            x["field_id"]: {"state": "present", "value": x["value"]}
            if x["status"] == "READY"
            else {"state": "absent"}
            for x in before_form.items
        }
        # The browser read adapter returns structured URL observations, not upload strings.
        for field in ("KMONG-P08.2-F03", "KMONG-P08.2-F04", "KMONG-P08.2-F05"):
            if field in before and isinstance(before[field], list):
                observed[field] = {
                    "state": "present",
                    "value": [{"url": url} for url in before[field]],
                }
        original = project_kmong_form(observed)
        assert original and original.media_urls == (CDN,)
        calls = []

        def importer(account, url):
            calls.append((account, url))
            return STORED

        restored = materialize_kmong_images(original, 7, importer)
        assert calls == [(7, CDN)]
        assert restored.media_urls == (STORED,)
        assert "EXTERNAL_IMAGES_NOT_IMPORTED_TO_PRIVATE_STORAGE" not in restored.limitations
        restored_materials = [image(STORED)]
        # Same observed image, now represented by the private storage location.
        before = {
            k: [STORED if u == CDN else u for u in v] if isinstance(v, list) else v
            for k, v in before.items()
        }
    elif name == "prompie":
        restored = project_prompie_form(before)
    elif name == "soomgo":
        restored = project_soomgo_form(before)
    elif name == "hiphople":
        restored = project_le_form(
            dict(
                title=before["HIPHOPLE-P05-F01"],
                description=before["HIPHOPLE-P05-F02"],
                category=before["HIPHOPLE-P05.2-F01"],
                price=before["HIPHOPLE-P05.2-F02"],
                image_count=0,
            )
        )
    else:
        body = before["HIPHOPPLAYA-P05-F03"]
        restored = project_playa_form(
            dict(
                title=before["HIPHOPPLAYA-P05-F02"],
                description=unescape(re.sub("<[^>]+>", " ", body)).strip(),
                category=before["HIPHOPPLAYA-P05-F01"],
                body_html=body,
                image_urls=[],
                link_urls=[],
            )
        )
    assert restored and limit in restored.limitations
    after = engine.convert_form(
        restored.content, 1, snapshot=req.snapshot, materials=restored_materials
    )
    after_values = ready(after)
    assert len(before) == expected_ready
    assert set(before) - set(after_values) == expected_unavailable
    assert {k: after_values[k] for k in before if k in after_values} == {
        k: v for k, v in before.items() if k not in expected_unavailable
    }
    assert all(x["produced_by"] != "AI" for x in before_form.items + after.items)
    if name == "prompie":
        pricing = restored.content["lesson"]["packages"][0]["pricing"]
        assert "tax_included" not in pricing and "price_group_scope" not in pricing
    if name in ("soomgo", "hiphopplaya"):
        assert "packages" not in restored.content.get("lesson", {})
    print(
        f"{name}: before={len(before)} preserved={len(before) - len(expected_unavailable)} unavailable={sorted(expected_unavailable)} limitations={restored.limitations}"
    )
