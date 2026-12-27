import os,json
from types import SimpleNamespace
from urllib.parse import urlsplit
import pytest
from playwright.sync_api import sync_playwright,Error
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.adapters.browser.session import BrowserSettings
from app.adapters.platform_seed import load_seeds

@pytest.mark.parametrize("mode",["success","lost","stale_title"])
def test_title_dialog_uses_single_full_draft_put(mode):
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel=channel,headless=True)
        except Error:pytest.skip("test browser unavailable")
        page=browser.new_page();ref=next(s.reference for s in load_seeds() if s.key=="kmong");calls=[]
        old="Original title";new="Changed title";actual="Different title" if mode=="stale_title" else old
        html=f"""<h2>{actual}</h2><button id=edit>편집</button><section role=dialog hidden><input placeholder='제목을 입력해 주세요' value='{actual}'><span id=count>{len(actual)}/30</span><button id=submit>변경하기</button></section><script>
        const d=document.querySelector('section'),t=d.querySelector('input');document.getElementById('edit').onclick=()=>d.hidden=false;
        t.oninput=()=>document.getElementById('count').textContent=t.value.length+'/30';document.getElementById('submit').onclick=async()=>{{const r=await fetch('https://api.kmong.com/gig-app/gig-module/v1/gig-modules/form/1/draft',{{method:'PUT',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{items:[{{title:t.value}}]}})}});if(r.ok){{document.querySelector('h2').textContent=t.value;d.hidden=true;}}}};
        </script>"""
        def handle(route):
            u=urlsplit(route.request.url)
            if route.request.method=='OPTIONS':route.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Methods':'PUT','Access-Control-Allow-Headers':'content-type'});return
            if route.request.method=='PUT':calls.append(route.request.post_data_json);route.fulfill(status=500 if mode=='lost' else 200,headers={'Access-Control-Allow-Origin':'*'},body='{}');return
            route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html)
        page.route('**/*',handle);page.goto('https://kmong.com/editor');writer=ReferenceBrowserWriter({},None,BrowserSettings(navigation_timeout_ms=2000,settle_timeout_ms=1000),enabled=True);command=SimpleNamespace(target=SimpleNamespace(url="https://kmong.com/gig/1"));result=writer._save_kmong_changed_title(page,command,ref,new,old)
        assert result is (mode=='success')
        assert len(calls)==(0 if mode=='stale_title' else 1)
        if calls:assert calls[0]['items'][0]['title']==new
        browser.close()
