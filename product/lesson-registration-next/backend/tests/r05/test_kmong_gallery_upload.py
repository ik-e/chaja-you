"""Platform renamed upload identity, failure and duplicate guards, real Chromium with mock traffic."""
import json
import os
from types import SimpleNamespace
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Error, sync_playwright

from app.adapters.browser.writer import _gallery_evidence, _gallery_matches, _upload_kmong_gallery


@pytest.mark.parametrize("mode", ["renamed", "wrong_preview", "rejected", "missing_identity", "existing", "reload_mismatch", "delayed_preview", "cdn_unavailable"])
def test_gallery_receipt_then_readback(mode):
    channel = os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=channel, headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        page = browser.new_page()
        calls = []
        identity = "server-generated-asset.png"
        src = "https://kmong.com/assets/" + identity
        existing = f'<button><img alt="old" src="{src}"></button>' if mode == "existing" else ""
        html = f"""<section id=MAIN_GALLERY><input type=file>{existing}</section><script>
        const input=document.querySelector('input');
        input.onchange=async()=>{{const body=new FormData();body.append('file',input.files[0]);
          const response=await fetch('/api/gig-module/v1/gig-modules/forms/MAIN_GALLERY/files',{{method:'POST',body}});
          if(!response.ok)return;const data=await response.json();if(!data.fileName)return;
          input.value='';const button=document.createElement('button');const img=document.createElement('img');
          img.alt='representative image';img.loading='lazy';img.src='/assets/'+({json.dumps(mode)}==='wrong_preview'?'different.png':data.fileName);button.append(img);if({json.dumps(mode)}==='delayed_preview')setTimeout(()=>input.parentElement.append(button),1400);else input.parentElement.append(button);
        }};</script>"""
        png = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000a49444154789c6360000000020001e221bc330000000049454e44ae426082')
        def route_request(route):
            parts=urlsplit(route.request.url)
            if parts.hostname != 'kmong.com':
                route.abort();return
            if route.request.method == 'POST':
                calls.append(parts.path)
                route.fulfill(status=422 if mode=='rejected' else 200,content_type='application/json',body=json.dumps({} if mode=='missing_identity' else {'fileName':identity}));return
            if parts.path.startswith('/assets/'):
                if mode=='cdn_unavailable': route.fulfill(status=404,body='not found');return
                # SVG bytes served as a valid image, irrespective of stored filename.
                route.fulfill(status=200,content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"><rect width="2" height="2" fill="red"/></svg>');return
            route.fulfill(status=200,content_type='text/html',body=html)
        page.route('**/*',route_request)
        page.goto('https://kmong.com/edit')
        item=SimpleNamespace(field_id='KMONG-P08.2-F03', value=('approved://source',),selector='#MAIN_GALLERY input')
        evidence={}
        result=_upload_kmong_gallery(page,item,'#MAIN_GALLERY button > img',lambda _: {'name':'local.png','mimeType':'image/png','buffer':png},evidence,2500 if mode=='delayed_preview' else 1000)
        assert len(calls)==(0 if mode=='existing' else 1)
        if mode in ('renamed','reload_mismatch','delayed_preview'):
            assert result and evidence=={'approved://source':identity}
            assert _gallery_matches(page,'#MAIN_GALLERY button > img',[identity])
            if mode=='reload_mismatch':
                page.locator('img').evaluate("img=>{img.src='/assets/different.png';img.alt='other'}")
                assert not _gallery_matches(page,'#MAIN_GALLERY button > img',[identity])
        else:
            assert not result and not evidence
            if mode=='cdn_unavailable':
                facts=_gallery_evidence(page,'#MAIN_GALLERY button > img',[identity])
                assert facts['identity_matches'] and not facts['loaded']
        browser.close()


@pytest.mark.parametrize("mode", ["preserve", "replace", "unverified_old"])
@pytest.mark.parametrize("gallery", ["cover", "detail_pinned", "detail_unpinned"])
def test_existing_cover_reuse_or_replace(monkeypatch,mode,gallery):
    import hashlib
    from app.adapters.browser import writer
    from app.adapters.platform_seed import load_seeds
    ref=next(s.reference for s in load_seeds() if s.key=="kmong")
    module="MAIN_GALLERY" if gallery=="cover" else "IMAGE_GALLERY"
    field="KMONG-P08.2-F03" if gallery=="cover" else "KMONG-P08.2-F04"
    if gallery=="detail_pinned":
        from copy import deepcopy
        ref=deepcopy(ref)
        editor=next(p for p in ref["pages"] if p["page_url"].startswith("https://kmong.com/my-gigs/edit/") and any(i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text") for i in p["items"]))
        pin=deepcopy(next(i for i in editor["items"] if i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text")))
        pin["locator"]["fixed"]=pin["locator"]["fixed"].replace("MAIN_GALLERY","IMAGE_GALLERY")
        editor["items"].append(pin)
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel=channel,headless=True)
        except Error:pytest.skip("test browser unavailable")
        page=browser.new_page();calls=[]
        old=b'old-image';new=b'new-image';payload=old if mode=='preserve' else new
        monkeypatch.setattr(writer,"_gallery_asset_digest",lambda *args:None if mode=='unverified_old' else hashlib.sha256(old).digest())
        html="""<section id=MAIN_GALLERY><input type=file><div class=row><button><img alt=old.png src=https://static.cdn.kmong.com/gigs/old.png></button><button onclick="this.parentElement.remove()">삭제</button></div></section><script>
        document.querySelector('input').onchange=async()=>{const response=await fetch('/api/gig-module/v1/gig-modules/forms/MAIN_GALLERY/files',{method:'POST'});const data=await response.json();const row=document.createElement('div');row.className='row';row.innerHTML='<button><img alt="'+data.fileName+'" src="https://static.cdn.kmong.com/gigs/'+data.fileName+'"></button><button onclick="this.parentElement.remove()">삭제</button>';document.querySelector('section').append(row)};
        </script>"""
        html=html.replace("MAIN_GALLERY",module)
        def route_request(route):
            u=urlsplit(route.request.url)
            if route.request.method=='POST':calls.append(u.path);route.fulfill(status=200,content_type='application/json',body='{"fileName":"new.png"}');return
            if u.hostname=='static.cdn.kmong.com':route.fulfill(status=200,content_type='image/svg+xml',body='<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>');return
            if u.hostname=='kmong.com':route.fulfill(status=200,content_type='text/html; charset=utf-8',body=html);return
            route.abort()
        page.route('**/*',route_request);page.goto('https://kmong.com/edit');page.wait_for_timeout(200)
        item=SimpleNamespace(field_id=field,value=('approved://cover',),selector=f'#{module} input');evidence={}
        ok=writer._upload_kmong_gallery(page,item,f'#{module} button > img',lambda _: {'name':'local.png','mimeType':'image/png','buffer':payload},evidence,1800,ref)
        if mode=='preserve':assert ok and not calls and evidence=={'approved://cover':'old.png'}
        elif mode=='replace' and gallery!='detail_unpinned':assert ok and len(calls)==1 and page.locator(f'#{module} img').count()==1 and page.locator(f'#{module} img').get_attribute('alt')=='new.png'
        else:assert not ok and not calls and page.locator(f'#{module} img').count()==1
        browser.close()

@pytest.mark.parametrize("mode",["pinned","unpinned","wrong_identity","ambiguous_delete"])
def test_existing_video_replacement_requires_pin_and_exact_row(mode):
    from copy import deepcopy
    from app.adapters.browser.writer import _upload_kmong_video,_video_gallery_names
    from app.adapters.browser.write_plan import KMONG_VIDEO_FIELD
    from app.adapters.platform_seed import load_seeds
    ref=deepcopy(next(s.reference for s in load_seeds() if s.key=="kmong"))
    if mode!="unpinned":
        editor=next(p for p in ref["pages"] if p["page_url"].startswith("https://kmong.com/my-gigs/edit/") and any(i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text") for i in p["items"]))
        pin=deepcopy(next(i for i in editor["items"] if i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text")))
        pin["locator"]["fixed"]=pin["locator"]["fixed"].replace("MAIN_GALLERY","VIDEO_GALLERY")
        editor["items"].append(pin)
    channel=os.environ.get("CHAJA_TEST_BROWSER_CHANNEL") or None
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel=channel,headless=True)
        except Error:pytest.skip("test browser unavailable")
        page=browser.new_page(); calls=[]
        extra='<button>삭제</button>' if mode=="ambiguous_delete" else ''
        html="""<section id=VIDEO_GALLERY><input type=file accept="video/mp4"><input type=file accept="image/jpeg, image/png"><div id=count>(1/6)</div><ul><li><div>old.mp4</div><button onclick="this.parentElement.remove();count()">삭제</button>"""+extra+"""</li></ul></section><script>
        function count(){document.getElementById('count').textContent='('+document.querySelectorAll('li').length+'/6)'}
        document.querySelector('input').onchange=async()=>{const r=await fetch('/api/gig-module/v1/gig-modules/forms/VIDEO_GALLERY/files',{method:'POST'});const b=await r.json();const li=document.createElement('li');li.innerHTML='<div>'+b.originalName+'</div><button onclick="this.parentElement.remove();count()">삭제</button>';document.querySelector('ul').append(li);count()};
        </script>"""
        def route_request(route):
            u=urlsplit(route.request.url)
            if route.request.method=="POST":
                calls.append(u.path)
                route.fulfill(status=200,content_type="application/json",body='{"originalName":"old.mp4"}' if mode=="wrong_identity" else '{"originalName":"replacement.mp4"}')
            elif u.hostname=="kmong.com":
                route.fulfill(status=200,content_type="text/html; charset=utf-8",body=html)
            else:route.abort()
        page.route("**/*",route_request);page.goto("https://kmong.com/edit")
        item=SimpleNamespace(field_id=KMONG_VIDEO_FIELD,value=("approved://video",),selector='#VIDEO_GALLERY input[type="file"][accept="video/mp4"]')
        names={}
        ok=_upload_kmong_video(page,item,"#VIDEO_GALLERY",lambda _:{"name":"local.mp4","mimeType":"video/mp4","buffer":b"synthetic"},names,1600,ref)
        if mode=="pinned":
            assert ok and _video_gallery_names(page,"#VIDEO_GALLERY")==["replacement.mp4"]
            assert names=={"approved://video":"replacement.mp4"} and len(calls)==1
        else:
            assert not ok
            if mode=="unpinned":assert not calls
            # On any non-confirmed path the original visible row must survive.
            assert page.get_by_text("old.mp4",exact=True).count()>=1
        browser.close()
