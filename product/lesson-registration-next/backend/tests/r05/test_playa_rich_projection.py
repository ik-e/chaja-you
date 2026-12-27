from hashlib import sha256
import json
from app.services.lesson.playa_html import sanitize_playa_markup, safe_playa_html, playa_image_reference
from app.services.import_projection import project_playa_form, materialize_playa_images
from app.services.preparation.engine import _hiphopplaya_body
from app.adapters.browser.board import _safe_playa_html

IMAGE="https://hiphopplaya.com/file/2612/fixture.jpg"

def test_sanitize_observed_body_preserves_alignment_links_and_image_references():
    body=f'<p style="text-align:center"><strong>Title</strong><br><img src="{IMAGE}" onerror="bad()"></p><div class="view_og_container">auto preview<img src="https://og.mania.kr/x.png"></div><a href="https://example.com/info" target="_blank">Link</a><iframe src="https://example.com/player"></iframe>'
    safe=sanitize_playa_markup(body)
    assert safe and safe.omitted
    assert safe.images==(IMAGE,) and safe.links==("https://example.com/info",)
    assert 'text-align: center;' in safe.html and '<strong>Title</strong>' in safe.html
    assert all(x not in safe.html for x in ("onerror", "iframe", "auto preview", "og.mania.kr"))
    assert safe_playa_html(safe.html) and not safe_playa_html(body)
    assert not playa_image_reference("https://hiphopplaya.com/file/2612/extra.jpg?token=oops")

def test_round_trip_uses_unchanged_safe_markup_and_materializes_images():
    html=f'<p style="text-align: center;"><strong>Title</strong><img src="{IMAGE}"></p>'
    candidate=project_playa_form(dict(title="Title",description="Plain body",category="\ud64d\ubcf4",body_html=html,
        image_urls=[IMAGE],link_urls=[],format_partial=True))
    assert candidate and candidate.media_urls==(IMAGE,)
    before=candidate.content["lesson"]
    assert _hiphopplaya_body([before["description"],[],before["summary"]])==html
    assert _hiphopplaya_body(["changed",[],before["summary"]])=="<p>changed</p>"
    result=materialize_playa_images(candidate,7,lambda account,url: "https://chaja.example/materials/fixture")
    assert result.media_urls==("https://chaja.example/materials/fixture",)
    fields=json.loads(result.content["lesson"]["summary"][len("Board fields: "):])
    assert fields["image_urls"]==[IMAGE] and fields["image_material_urls"]==list(result.media_urls)
    assert fields["format_partial"] is True
    assert "EXTERNAL_IMAGE_REFERENCE_ONLY" not in result.limitations

def test_observed_cdn_image_path_is_exact():
    actual="https://cdn.mania.kr/hiphopplaya/file/2612/sample.jpg"
    assert playa_image_reference(actual)==actual
    for inadmissible in ("https://cdn.mania.kr/other/file/2612/sample.jpg",
                         "https://og.mania.kr/sample.jpg",
                         "https://cdn.mania.kr/hiphopplaya/file/2612/sample.mp4",
                         "https://cdn.mania.kr/hiphopplaya/file/2612/sample.jpg?token=secret"):
        assert playa_image_reference(inadmissible) is None
