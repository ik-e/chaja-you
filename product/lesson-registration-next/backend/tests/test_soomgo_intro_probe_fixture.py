import html
import json
from playwright.sync_api import sync_playwright

from tests.soomgo_intro_probe_fixture_support import OfflineProbePermit, probe_intro_offline_fixture
from app.adapters.browser.soomgo_quote import load_active_quote_reference
from app.adapters.browser.soomgo_services import PROFILE_EDIT, PROFILE_PUT_URL, GROUP_OPEN, GROUP_SAVE


def test_isolated_offline_probe_aborts_exact_put_and_late_mutations():
    url = "https://soomgo.com/profile/users/123456?from=my_info_preview"
    endpoint = PROFILE_PUT_URL.format(user_id="123456")
    original = "Original,summary"
    proposed = "Original, summary"
    baseline = {"nickName": "Fixture Teacher", "intro": original, "basic": {"startTime": "10:00", "unused": None},
                "additional": {"employees": 2}, "links": [{"url": "https://fixture.example/private-path"}]}
    payload = {**baseline, "intro": proposed, "basic":{"startTime":"10:00"}, "additional":{"employees":"2"},
               "links":[{"value":"https://fixture.example/private-path"}]}
    label = GROUP_OPEN["intro"].split("=", 1)[1]
    save = GROUP_SAVE["intro"].split('text-is("', 1)[1].split('"', 1)[0]
    editor = f"""<a href="{url}">\ubbf8\ub9ac\ubcf4\uae30</a><button id="open" disabled>{html.escape(label)}</button>
    <section role="dialog" hidden><input name="nickName" value="Fixture Teacher"><textarea name="introduce">{original}</textarea>
    <button id="save">{save}</button></section>
    <script>
    fetch('{endpoint}').then(r=>r.json()).then(()=>document.querySelector('#open').disabled=false);
    document.querySelector('#open').onclick=()=>document.querySelector('section').hidden=false;
    document.querySelector('#save').onclick=()=>{{
      const payload = {json.dumps(payload)};
      payload.intro=document.querySelector('[name=introduce]').value;
      fetch('{endpoint}',{{method:'PUT',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(payload)}}).catch(()=>{{}});
      setTimeout(()=>fetch('https://soomgo.com/late-mutation',{{method:'POST',body:'late'}}).catch(()=>{{}}),20);
    }};
    </script>"""
    public = f'<div class="profile-info"><h1 class="profile-name">Fixture Teacher</h1><p>{original}</p></div>'
    permit = OfflineProbePermit(url, original, proposed)
    documents = {PROFILE_EDIT:editor, url:public, endpoint:{"response":baseline}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        try:
            result = probe_intro_offline_fixture(browser, permit, load_active_quote_reference(), documents)
            assert result["status"] == "observed_aborted_put", result
            assert result["blocked_mutation_count"] == 2
            assert result["group_equal"] == {"nickName":True,"intro":False,"basic":False,"additional":False,"links":False}
            assert result["group_shape"]["basic"]["object_missing_null"] == 1
            assert result["group_shape"]["additional"]["type_mismatch"] == 1
            assert result["group_shape"]["links"]["object_missing_keys"] == 1
            assert not browser.contexts
            assert permit.consumed
            assert result["baseline_known_types"] == {"nickName":"string","intro":"string","basic":"object","additional":"object","links":"array"}
            assert result["proposed_known_types"] == result["baseline_known_types"]
            # A stale approval cannot reach the editor or even initiate a mutation.
            stale = OfflineProbePermit(url, "Stale summary", "Changed summary")
            held = probe_intro_offline_fixture(browser, stale, load_active_quote_reference(), documents)
            assert held["status"] == "held_owner_or_summary" and held["blocked_mutation_count"] == 0
            assert not browser.contexts
            assert all(x not in repr(result) for x in ("Private", "private-path", "Original", "Fixture Teacher", "123456", "startTime", "employees"))
            try:
                probe_intro_offline_fixture(browser, permit, load_active_quote_reference(), documents)
            except ValueError:
                pass
            else:
                raise AssertionError("one-time permit reused")
        finally:
            browser.close()
