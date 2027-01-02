"""Browser-backed synthetic integration; executable with or without pytest.

Always run the manual module in an isolated network-none container.
"""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from app.adapters.browser.soomgo_services import read_own_soomgo_profile_form
from app.adapters.browser.soomgo_education_read_candidate import (
    education_read_reference, public_education_projection, read_own_education_projection,
)

PUBLIC = "https://soomgo.com/profile/users/123?from=my_info_preview"
EDITOR = "https://soomgo.com/profile/education"
ENDPOINT = "https://api.soomgo.com/v2/user/123/profile?role=provider"
ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "app/adapters/platform_seed/reference_candidates/soomgo-v7-education-observed.json"
LEGACY = ROOT / "app/adapters/platform_seed/reference_candidates/soomgo-v6.json"

def exercise():
    reference = json.loads(CANDIDATE.read_text(encoding="utf8"))["reference"]
    assert education_read_reference(reference)
    assert not education_read_reference(json.loads(LEGACY.read_text(encoding="utf8"))["reference"])
    public = """<div class="profile-info"><h1 class="profile-name">Example Teacher</h1><p>Music lesson</p></div><div id="about"><div class="profile-education"><div class="profile-career-item-wrap">
    <div class="education-list-item profile has-image"><div class="contents">
    <h3>Example College</h3><div class="date-info">2018년 3월 - 2022년 2월</div>
    <div class="description">Music</div></div><img></div></div></div></div>"""
    editor = f'<h1>학력</h1><script>fetch({json.dumps(ENDPOINT)});</script>'
    baseline = {"id": 1, "school": "Example College", "major": "Music",
        "startYear": 2018, "startMonth": 3, "endYear": 2022, "endMonth": 2,
        "inprogress": False, "imageUrl": "https://example.invalid/proof"}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        ctx = browser.new_context(service_workers="block")
        state = {"native": baseline, "writes": 0}
        def route(r):
            req = r.request
            if req.method != "GET":
                state["writes"] += 1
                r.abort()
            elif req.url == "https://soomgo.com/profile":
                r.fulfill(status=200, content_type="text/html; charset=utf-8", body=f'<a href="{PUBLIC}">미리보기</a>')
            elif req.url == PUBLIC:
                r.fulfill(status=200, content_type="text/html; charset=utf-8", body=public)
            elif req.url == EDITOR:
                r.fulfill(status=200, content_type="text/html; charset=utf-8", body=editor)
            elif req.url == ENDPOINT:
                r.fulfill(status=200, content_type="application/json",
                    headers={"access-control-allow-origin":"https://soomgo.com"},
                    body=json.dumps({"code":0,"response":{"role":"provider","education":{"data":[state["native"]]}}}))
            else:
                r.abort()
        ctx.route("**/*", route)
        page = ctx.new_page()
        page.goto(PUBLIC)
        observed = public_education_projection(page)
        assert len(observed) == 1 and observed[0]["start_month"] == "2018-03"
        actual = read_own_education_projection(page, reference, PUBLIC, public_projection=observed)
        assert actual == observed and "proof" not in str(actual)
        form = read_own_soomgo_profile_form(page, reference, PUBLIC)
        assert form is not None and form["SOOMGO-EDUCATION-RECORDS"] == observed
        assert "SOOMGO-EDUCATION-SCHOOL" not in form
        legacy = read_own_soomgo_profile_form(page, json.loads(LEGACY.read_text(encoding="utf8"))["reference"], PUBLIC)
        assert legacy is not None and legacy["SOOMGO-EDUCATION-SCHOOL"] == "Example College"
        assert "SOOMGO-EDUCATION-RECORDS" not in legacy
        page.goto(PUBLIC)
        state["native"] = dict(baseline, major="Externally changed")
        assert read_own_education_projection(page, reference, PUBLIC, public_projection=observed) is None
        assert state["writes"] == 0
        browser.close()
    print("Candidate education browser fixture: exact read + mismatch blocking + zero writes passed")

def test_browser_candidate_observation():
    exercise()

if __name__ == "__main__":
    exercise()
