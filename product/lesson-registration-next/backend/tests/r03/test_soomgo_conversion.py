"""Soomgo bidirectional conversion for observed Reference V3, no external writes."""
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.import_projection import project_soomgo_form
from tests.test_backend_candidate_conversion import _request, _seed
from app.schemas.contract import CONTRACT

def convert(content):
    seed = _seed("soomgo")
    req = _request(seed, latest=content)
    return ConversionEngine(StaticRules(list(candidate_rule_sets()))).convert_form(
        content, req.snapshot.platform_id, snapshot=req.snapshot
    )

def test_soomgo_round_trip_known_fields():
    profile = {
        "activity_name": "Rap teacher",
        "summary": "Personal music lessons",
        "description": "Website: https://teacher.example.com\ninstagram: https://instagram.com/teacher",
        "credentials": [{"type": "학력", "description": "학교: Music School\n전공: Composition"}],
    }
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    lesson = {"description": "Individual rap lessons with a verified lesson plan.",
              "faq": [{"question": q, "answer": f"Verified answer {i}"} for i,q in enumerate(FAQ_QUESTIONS)]}
    first = convert({"profile":profile,"lesson":lesson})
    fields = {v["field_id"]: v for v in first.items}
    assert len(fields) == 34
    assert not any(k.startswith("UNMAPPED_INPUT:") for k in fields)
    assert fields["SOOMGO-P06.2-F01"]["value"] == lesson["description"]
    assert fields["SOOMGO-EDUCATION-SCHOOL"]["value"] == "Music School"
    assert fields["SOOMGO-EDUCATION-MAJOR"]["value"] == "Composition"
    assert all(fields[f"SOOMGO-PREF-{i:02d}"]["status"] == "NOT_CONVERTED" for i in range(1,17))
    form = {k:v["value"] for k,v in fields.items() if v["status"]=="READY"}
    inverse = project_soomgo_form(form)
    assert inverse is not None
    expected_profile = {k:v for k,v in profile.items() if k != "description"}
    expected_profile["public_links"] = [{"kind": "HOMEPAGE", "url": "https://teacher.example.com"}, {"kind": "INSTAGRAM", "url": "https://instagram.com/teacher"}]
    assert inverse.content == {"profile": expected_profile, "lesson":lesson}
    CONTRACT.validate_component("Content", inverse.content)
    second = convert(inverse.content)
    assert {v["field_id"]:v["value"] for v in second.items if v["status"]=="READY"} == form

def test_missing_priority_and_price_are_not_invented():
    result = project_soomgo_form({"SOOMGO-P06.1-F01":"Teacher", "SOOMGO-PREF-01":True, "SOOMGO-PREF-13":False})
    assert result is not None
    assert result.content == {"profile":{"activity_name":"Teacher"}}
    assert "REQUEST_PRIORITY_IS_NOT_LESSON_CONSTRAINT" in result.limitations
    assert project_soomgo_form({"SOOMGO-PREF-01":True}) is None

def test_bad_reverse_values_fail_closed():
    assert project_soomgo_form({"SOOMGO-P06.1-F07":"https://not-facebook.example/"}) is None
    assert project_soomgo_form({"SOOMGO-P06.1-F06":"https://example.com/?token=abc"}) is None
    assert project_soomgo_form({"SOOMGO-P06.1-F01":"Teacher", "SOOMGO-PREF-01":"true"}) is None
    assert project_soomgo_form({"SOOMGO-EDUCATION-MAJOR":"Music"}) is None

def test_multiple_education_records_are_not_silently_combined():
    result = convert({"profile":{"activity_name":"Teacher","summary":"Music lessons",
        "credentials":[{"type":"학력","description":"학교: A"},{"type":"학력","description":"학교: B"}]}})
    fields = {v["field_id"]:v for v in result.items}
    assert fields["SOOMGO-EDUCATION-SCHOOL"]["status"] == "NEEDS_INPUT"
    assert fields["SOOMGO-P06.1-F06"]["status"] == "NOT_CONVERTED"

def test_faq_exact_questions_and_limits():
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    r=convert({"lesson":{"faq":[{"question":"Unrelated","answer":"Do not infer"},
        {"question":FAQ_QUESTIONS[2],"answer":"x"*501}]}})
    f={v["field_id"]:v for v in r.items}
    assert f["SOOMGO-QNA-1"]["status"]=="NOT_CONVERTED"
    assert f["SOOMGO-QNA-3"]["status"]!="READY"
    assert project_soomgo_form({"SOOMGO-QNA-3":"x"*501}) is None

def test_read_only_profile_projection_matches_bound_dom():
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.soomgo_services import read_soomgo_public_form
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    import html
    url="https://soomgo.com/profile/users/123?from=my_info_preview"
    body='<div class="profile-info"><h1 class="profile-name">Teacher</h1><p>Rap lessons</p></div>'
    body+='<div id="about"><div class="profile-service-desc"><span class="description">Detailed description of a music lesson.</span></div><div class="profile-service-list"><button>Rap</button></div></div>'
    body+='<div id="FAQ"><ul>'+''.join(f'<li><div class="question">Q. {html.escape(q)}</div><div class="answer">Answer {i}</div></li>' for i,q in enumerate(FAQ_QUESTIONS))+'</ul></div>'
    reference=_seed("soomgo")["reference"]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        context=browser.new_context()
        context.route("**/*",lambda r:r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body) if r.request.method=="GET" else r.abort())
        try:
            page=context.new_page()
            page.goto(url)
            form=read_soomgo_public_form(page,reference,url)
            assert form is not None and len(form)==9
            inverse=project_soomgo_form(form)
            assert inverse is not None
            assert len(inverse.content["lesson"]["faq"])==5
            assert inverse.content["lesson"]["keywords"]==["Rap"]
            assert read_soomgo_public_form(page,reference,url.replace("123","124")) is None
            assert read_soomgo_public_form(page,{**reference,"version":2},url) is None
        finally:
            context.close(); browser.close()

def test_soomgo_media_preview_only_youtube_and_unknown_photo_limits():
    seed=_seed("soomgo"); req=_request(seed,latest={"profile":{"activity_name":"Teacher","summary":"Rap lessons"}})
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    data=engine.convert_form(req.latest,req.snapshot.platform_id,snapshot=req.snapshot,materials=[
        {"url":"https://youtu.be/AbCdEf12345","targets":["/latest/lesson"]},
        {"url":"https://www.youtube.com/shorts/AbCdEf12345","targets":["/latest/lesson"]},
        {"url":"https://files.example/cover.jpg","media_type":"image/jpeg","targets":["/latest/lesson"]}])
    fields={r["field_id"]:r for r in data.items}
    assert fields["SOOMGO-YOUTUBE"]["value"]==["https://www.youtube.com/watch?v=AbCdEf12345"]
    assert fields["SOOMGO-PHOTO"]["status"]=="HOLD"
