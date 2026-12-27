
"""Kmong TEMP removal and owner-list draft observation. All network is mocked."""
import html
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import pytest
from playwright.sync_api import Error, sync_playwright
from app.adapters.browser import writer as writer_module
from app.adapters.browser.reader import PlaywrightReadAdapter
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings, ephemeral_opener
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.ports.external import EffectState, FieldState, ObservationScope, ObservationStatus, WriteCommand
from app.ports.types import ExternalDetail, LinkedDetail, Purpose

@pytest.mark.parametrize("mode",["confirmed","absent","partial_list","non_temp","lost","other_changed","last"])
def test_delete_temp_exact_id_one_effect(monkeypatch,mode):
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=channel,headless=True).close()
    except Error:
        pytest.skip("test browser unavailable")
    seed_dir=Path(__file__).parents[2]/"app/adapters/platform_seed"
    seed=json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf-8"))
    roles=json.loads((seed_dir/"read_roles.json").read_text(encoding="utf-8"))
    profile=read_profile(1,seed["homepage_url"],seed["reference"],roles[seed["homepage_url"]])
    target=LinkedDetail(1,UUID("11111111-1111-4111-8111-111111111111"),"https://kmong.com/gig/123")
    cmd=WriteCommand(1,2,3,target,Purpose.DELETE,seed["reference"]["version"],expected_effects=("EXTERNAL_DELETE",))
    ids=[123] if mode=="last" else [123,456]
    if mode=="absent":ids=[456]
    writes=[]
    def fixture(context,_):
        def handler(route):
            req=route.request; u=urlsplit(req.url)
            if u.hostname!="kmong.com":route.abort();return
            if req.method=="POST" and u.path=="/fixture-delete":
                i=req.post_data_json["id"];writes.append(i)
                if i in ids:ids.remove(i)
                if mode=="other_changed" and 456 in ids:ids.remove(456)
                if mode=="lost":route.abort();return
                route.fulfill(status=200,body="ok");return
            if req.method!="GET" or u.path!="/my-gigs":route.abort();return
            total=len(ids)+(1 if mode=="partial_list" else 0)
            rows="".join(f'''<div class="py-6"><h3>Mock {i}</h3><nav aria-label="카테고리"><span>Category</span></nav>
                         <span>#{i}</span><span class="font-bold typo-14">{'판매 중' if mode=='non_temp' and i==123 else '승인 전'}</span>
                         <button>편집하기</button><button aria-label="더보기" onclick="menu({i})">...</button><button>등록하기</button></div>''' for i in ids)
            body=f'''<!doctype html><meta charset="utf-8"><aside><a href="/@mock">owner</a></aside>
              <nav aria-label="내 서비스 상태별 필터"><a href="?statusType=ALL">전체 {total}</a></nav><main>{rows}</main>
              <div id="menu"></div><div id="dialog"></div><script>
              function menu(id){{document.querySelector('#menu').innerHTML='<button id="delete">삭제</button>';
                  document.querySelector('#delete').onclick=()=>{{document.querySelector('#menu').replaceChildren();
                  document.querySelector('#dialog').innerHTML='<div role="dialog"><p>서비스를 삭제하시겠어요?</p><p>서비스를 한 번 삭제하면 되돌릴 수 없어요</p><button>아니오</button><button id="yes">네</button></div>';
                  document.querySelector('#yes').onclick=async()=>{{try{{await fetch('/fixture-delete',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id}})}});document.querySelector('#dialog').replaceChildren()}}catch(e){{}}}};}};}}
              </script>'''
            route.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
        context.route("**/*",handler)
    monkeypatch.setattr(writer_module,"install_write_host_guard",fixture)
    settings=BrowserSettings(channel=channel,navigation_timeout_ms=1800,settle_timeout_ms=700)
    result=ReferenceBrowserWriter({1:profile},ephemeral_opener(settings),settings,enabled=True).execute(cmd,seed["reference"])
    if mode in ("confirmed","last"):
        assert result.effect is EffectState.CONFIRMED,(result.reason_code,result.failure_stage)
        assert result.url==target.url and result.effects==("EXTERNAL_DELETE",)
        assert writes==[123]
    elif mode in ("absent","partial_list","non_temp"):
        assert result.effect is EffectState.NOT_REACHED,(result.reason_code,result.failure_stage)
        assert writes==[]
    else:
        assert result.effect is EffectState.UNKNOWN,(result.reason_code,result.failure_stage)
        assert writes==[123]

@pytest.mark.parametrize("temp", [True, False])
def test_temp_import_title_observed_without_public_detail(temp):
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    try:
        with sync_playwright() as pw:
            pw.chromium.launch(channel=channel,headless=True).close()
    except Error:
        pytest.skip("test browser unavailable")
    seed_dir=Path(__file__).parents[2]/"app/adapters/platform_seed"
    seed=json.loads((seed_dir/"references/kmong.json").read_text(encoding="utf-8"))
    roles=json.loads((seed_dir/"read_roles.json").read_text(encoding="utf-8"))
    profile=read_profile(1,seed["homepage_url"],seed["reference"],roles[seed["homepage_url"]])
    settings=BrowserSettings(channel=channel,navigation_timeout_ms=1800,settle_timeout_ms=700)
    target=ExternalDetail(1,"https://kmong.com/gig/123")
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=channel,headless=True)
        page=browser.new_page()
        calls=[]
        def route(r):
            u=urlsplit(r.request.url);calls.append((r.request.method,u.path))
            if u.hostname!="kmong.com" or r.request.method!="GET":r.abort();return
            if u.path=="/my-gigs":
                body=f'''<aside><a href="/@mock">owner</a></aside><nav aria-label="내 서비스 상태별 필터"><a href="?statusType=ALL">전체 1</a></nav>
                <main><div class="py-6"><h3>Persisted draft title</h3><nav aria-label="카테고리">Category</nav>
                <span>#123</span><span class="font-bold typo-14">{'승인 전' if temp else '판매 중'}</span><button>편집하기</button><button>등록하기</button></div></main>'''
                r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
            else:r.fulfill(status=404,body="not found")
        page.route("**/*",route)
        observed=PlaywrightReadAdapter({1:profile},ephemeral_opener(settings),settings)._observe_page(page,3,target,ObservationScope.DETAIL,profile)
        if temp:
            assert observed.status is ObservationStatus.CONFIRMED
            assert next(f for f in observed.fields if f.field_id=="title").value=="Persisted draft title"
            assert next(f for f in observed.fields if f.field_id=="description").state is FieldState.UNSUPPORTED
            assert ("GET","/gig/123") not in calls
        else:
            assert observed.status is ObservationStatus.NOT_FOUND
        assert all(m=="GET" for m,_ in calls)
        browser.close()
