"""Actual Playwright regression for the Kmong CREATE contract, with no external network."""
import html
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import pytest
from playwright.sync_api import Error, sync_playwright

from app.adapters.browser import writer as writer_module
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings, ephemeral_opener
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.ports.external import EffectState, WriteCommand
from app.ports.types import CreateTarget, Purpose


@pytest.mark.parametrize("mode", ["normal", "lost_response", "stale_counter"])
def test_kmong_reference_create_real_browser(monkeypatch, mode):
    lose_response = mode == "lost_response"
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=channel, headless=True).close()
    except Error:
        pytest.skip("test browser unavailable")

    seed_dir = Path(__file__).parents[2] / "app/adapters/platform_seed"
    seed = json.loads((seed_dir / "references/kmong.json").read_text(encoding="utf-8"))
    reference = seed["reference"]
    roles = json.loads((seed_dir / "read_roles.json").read_text(encoding="utf-8"))
    profile = read_profile(1, seed["homepage_url"], reference, roles[seed["homepage_url"]])
    page_url = "https://kmong.com/my-gigs/new"
    result_url = "https://kmong.com/my-gigs/edit/123?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702"
    form = next(page for page in reference["pages"] if page["page_url"] == page_url)
    locators = [
        item["locator"]["fixed"] for item in form["items"]
        if any(action.get("type") == "INPUT" for action in item["actions"])
    ]
    assert len(locators) == 4
    values = ["Synthetic lesson title", "Category One", "Category Two", "Category Three"]
    inputs = tuple(
        {
            "field_id": f"KMONG-P07-F0{index+1}",
            "destination": "title" if index == 0 else f"keywords[{index-1}]",
            "value": value,
            "binding": {"page_url": page_url, "locator_kind": "fixed", "locator": locator},
        }
        for index, (locator, value) in enumerate(zip(locators, values, strict=True))
    )
    command = WriteCommand(
        41, 9, 3, CreateTarget(1, UUID("11111111-1111-4111-8111-111111111111")),
        Purpose.CREATE, reference["version"], inputs=inputs, expected_effects=("EXTERNAL_CREATE",),
    )

    title_placeholder = html.escape(locators[0].split("=", 1)[1], quote=True)
    labels = [locator.split("=", 1)[1] for locator in locators[1:]]
    next_selector = next(
        item["locator"]["fixed"]
        for item in form["items"]
        if any(a.get("effect", {}).get("operation") == "CREATE" for a in item["actions"])
    )
    next_text = next_selector.split('"')[1]
    new_html = f"""<!doctype html><meta charset=utf-8>
      <div><input id="title" placeholder="{title_placeholder}"><span id="counter">0/30</span></div>
      <div id="categories"></div><div id="options"></div>
      <button id="next" disabled>{html.escape(next_text)}</button>
      <script>
       const labels={json.dumps(labels)}, choices={json.dumps(values[1:])};
       const picked=[];
       function render() {{
         document.querySelector('#categories').innerHTML=labels.slice(0,Math.min(picked.length+1,3))
           .map((label,i)=>'<button type="button" data-index="'+i+'"><label>'+label+'</label><div>'+(picked[i]||'')+'</div></button>').join('');
         for(const b of document.querySelectorAll('button[data-index]')) b.onclick=()=>{{
           const i=Number(b.dataset.index);
           setTimeout(()=>{{
             const option=document.createElement('button'); option.textContent=choices[i];
             option.onclick=()=>{{picked[i]=choices[i]; document.querySelector('#title').value=''; document.querySelector('#counter').textContent='0/30'; document.querySelector('#options').replaceChildren(); render();}};
             document.querySelector('#options').replaceChildren(option);
           }}, 50);
         }};
         document.querySelector('#next').disabled=picked.length!==3 || !document.querySelector('#title').value;
       }}
       document.querySelector('#title').oninput=()=>{{document.querySelector('#counter').textContent=document.querySelector('#title').value.length+'/30';render()}};
       document.querySelector('#next').onclick=async()=>{{
         await fetch('/fixture-create',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify([document.querySelector('#title').value,...picked])}});
         location.href={json.dumps(result_url)};
       }};
       render();
      </script>"""
    if mode == "stale_counter":
        new_html = new_html.replace("document.querySelector('#title').value.length+'/30'", "'0/30'")
    writes = []
    read_paths = []

    def install_fixture(context, _allowed_hosts):
        def route_handler(route):
            req = route.request
            parts = urlsplit(req.url)
            if parts.hostname != "kmong.com":
                route.abort()
                return
            if req.method == "POST" and parts.path == "/fixture-create":
                writes.append(req.post_data_json)
                if lose_response:
                    route.abort()
                else:
                    route.fulfill(status=200, content_type="application/json", body="{}")
                return
            if req.method != "GET":
                route.abort()
                return
            read_paths.append(parts.path)
            if parts.path == "/my-gigs/new":
                body = new_html
            elif parts.path == "/my-gigs/edit/123":
                body = "<html><body>Fixture saved draft</body></html>"
            elif parts.path == "/my-gigs":
                assert writes == [values]
                nav_label = profile.list_item_selector.split('aria-label="')[1].split('"')[0]
                categories = "".join(f"<span>{html.escape(v)}</span>" for v in writes[0][1:])
                body = f'<html><main><div class="py-6"><h3>{html.escape(writes[0][0])}</h3><nav aria-label="{html.escape(nav_label)}">{categories}</nav><span>#123</span><span class="font-bold">TEMP</span></div></main></html>'
                body = "<html><body><script>setTimeout(()=>{document.body.innerHTML=" + json.dumps(body) + "},300)</script></body></html>"
            else:
                route.abort()
                return
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)

        # Fulfill or abort every URL locally; no traffic reaches the real platform.
        context.route("**/*", route_handler)

    monkeypatch.setattr(writer_module, "install_write_host_guard", install_fixture)
    settings = BrowserSettings(channel=channel, navigation_timeout_ms=4000, settle_timeout_ms=2000)
    from app.adapters.browser.test_preview import TestPreview
    preview = TestPreview()
    preview.begin(3, 9)
    result = ReferenceBrowserWriter(
        {1: profile}, ephemeral_opener(settings), settings, enabled=True,
        preview=lambda page, stage: preview.capture(3, 9, page, stage),
    ).execute(command, reference)
    preview.finish(3, 9)
    view = preview.get(3, 9)
    assert view["ended"] and view["frame"]["image"]
    assert preview.get(4, 9) is None
    if mode == "stale_counter":
        assert result.effect is EffectState.NOT_REACHED
        assert "create_inputs_unconfirmed" in [frame["stage"] for frame in view["frames"]]
        assert writes == []
        return
    assert "before_save" in [frame["stage"] for frame in view["frames"]]
    assert writes == [values]  # first Next creates exactly one mock TEMP
    if lose_response:
        assert result.effect is EffectState.UNKNOWN
        assert "/my-gigs" not in read_paths
    else:
        assert result.effect is EffectState.CONFIRMED, (result.reason_code, result.failure_stage)
        assert result.url == "https://kmong.com/gig/123"
        assert [field.value for field in result.observed] == values
        assert read_paths.count("/my-gigs/edit/123") == 1
        assert read_paths.count("/my-gigs") == 1
