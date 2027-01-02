import json
from pathlib import Path
from uuid import uuid4
import pytest
from app.adapters.browser.kmong_curriculum_image import FIELD,INPUT,READ,curriculum_reference
from app.adapters.browser.write_plan import preflight_kmong_full_form,compile_write_plan,WritePlanRejected,PlannedInput
from app.adapters.browser.writer import _upload_kmong_curriculum_image,_curriculum_image_matches
from app.services.preparation.engine import ConversionEngine,StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.lesson.materials import typed_material_route_matches
from app.ports.external import WriteCommand
from app.ports.types import Purpose,CreateTarget,LinkedDetail
from tests.test_backend_candidate_conversion import _request,_seed


def fixture():
    latest=json.loads((Path(__file__).resolve().parents[1]/'fixtures/kmong-lesson-fixture.json').read_text('utf-8'))
    latest['lesson']['packages']=latest['lesson']['packages'][:1]
    mats=[
        {'url':'https://files.test/cover.png','purpose':'cover_image','targets':['/latest/lesson'],'media_type':'image/png','size_bytes':10000,'width':1000,'height':800},
        {'url':'https://files.test/curriculum.png','purpose':'curriculum_image','targets':['/latest/lesson/packages/0/curriculum/items/0'],'media_type':'image/png','size_bytes':10000,'width':1000,'height':800},
    ]
    return latest,mats


def test_prepare_entire_form_and_preflight_new_draft():
    latest,mats=fixture(); seed=_seed('kmong')
    assert curriculum_reference(seed['reference'])
    req=_request(seed,latest=latest,materials=mats)
    engine=ConversionEngine(StaticRules(list(candidate_rule_sets())))
    prepared=engine.prepare_entire_form(req)
    assert prepared.readiness=="READY_FOR_APPROVAL",prepared.unresolved
    selected=tuple(r for r in prepared.items if r['status'] in ('READY','NEEDS_CONFIRM'))
    row=next(r for r in selected if r['field_id']==FIELD)
    assert row['row_bindings']==[{'row_index':0,'url':mats[1]['url'],'source_target':mats[1]['targets'][0]}]
    assert typed_material_route_matches(mats[1],selected,'https://kmong.com')
    cmd=WriteCommand(1,2,7,CreateTarget(1,uuid4()),Purpose.CREATE,seed["reference"]["version"],inputs=selected,expected_effects=('EXTERNAL_CREATE',))
    preflight_kmong_full_form(cmd,seed['reference'])
    from app.services.preparation.service import PreparationService
    from app.services.write_projection import approved_text_plan,reference_text_mappings
    from app.services.operations.safety import assert_safe_payload
    assert PreparationService._kmong_execution_preflight(prepared,req.snapshot,7,req.lesson_id) is None
    basis={"platform_id":1,"pins":{"reference_version":seed["reference"]["version"],"rules_blob":prepared.pins["rules_blob"],"operation":"CREATE"},"plan_items":list(selected)}
    assert_safe_payload(basis)
    assert approved_text_plan(basis,reference_text_mappings(req.snapshot,1)) is not None
    # preserve negative guard for standalone UPDATE
    update=engine.prepare_entire_form(_request(seed,latest=latest,materials=mats,purpose=Purpose.UPDATE))
    assert update.readiness!="READY_FOR_APPROVAL"
    assert any(u['reason_code']=='CURRICULUM_IMAGE_WRITE_UNVERIFIED' for u in update.unresolved)


@pytest.mark.parametrize('mode',['success','existing','wrong_row','wrong_receipt','wrong_reload','replace_pinned','replace_unpinned','replace_ambiguous'])
def test_native_row_upload_and_fresh_readback(mode):
    import os
    from copy import deepcopy
    from app.adapters.platform_seed import load_seeds
    from app.adapters.browser.kmong_curriculum_image import DELETE
    ref=deepcopy(next(seed.reference for seed in load_seeds() if seed.key=='kmong'))
    if mode in ('replace_pinned','replace_ambiguous'):
        editor=next(p for p in ref["pages"] if p["page_url"].startswith("https://kmong.com/my-gigs/edit/") and any(i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text") for i in p["items"]))
        pin=deepcopy(next(i for i in editor["items"] if i.get("locator",{}).get("fixed",'').startswith("css=#MAIN_GALLERY button:has-text")))
        pin["locator"]={"pattern":DELETE}
        editor["items"].append(pin)
    from playwright.sync_api import Error,sync_playwright
    with sync_playwright() as pw:
        try:browser=pw.chromium.launch(channel=os.environ.get('CHAJA_TEST_BROWSER_CHANNEL') or None,headless=True)
        except Error:pytest.skip('test browser unavailable')
        page=browser.new_page()
        calls=[]; saved=False
        original='curriculum.png'; persisted='server-name.png'
        png=bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000a49444154789c6360000000020001e221bc330000000049454e44ae426082')
        # Use an actual valid SVG image in local blob preview while native input payload is PNG.
        def html():
            titles=['First approved curriculum row','Second approved curriculum row']
            rows=[]
            for i,t in enumerate(titles):
                icon=(f'<img data-testid="thumbnail-img" title="{persisted if mode!="wrong_reload" else "other.png"}" src="https://static.cdn.kmong.com/assets/icon/file/etc@2x.png">' if i==0 and (saved or mode=='existing') else '')
                if i==0 and mode.startswith('replace_') and not saved:
                    icon='<img data-testid="thumbnail-img" title="old-name.png" src="https://static.cdn.kmong.com/assets/icon/file/etc@2x.png">'
                    control="""<button class="border-none bg-transparent p-0 transition-opacity duration-100" onclick="this.parentElement.querySelector('img').remove();this.parentElement.querySelector('input').disabled=false;this.remove()"><svg></svg></button>"""
                    icon+=control*(2 if mode=='replace_ambiguous' else 1)
                disabled='disabled' if i==0 and mode.startswith('replace_') and not saved else ''
                rows.append(f'<li><textarea name="CURRICULUM.valueData.curriculums.{i}.description">{t}</textarea><input type=file accept="image/png, image/jpeg" {disabled}>{icon}</li>')
            return '<section id=CURRICULUM><ol>'+''.join(rows)+'''</ol></section><script>
for(const input of document.querySelectorAll('input')){
 input.onchange=async()=>{const f=input.files[0];const resp=await fetch('/api/gig-module/v1/gig-modules/forms/CURRICULUM/files',{method:'POST',body:new FormData()});
 const data=await resp.json();if(!resp.ok)return;
 const img=document.createElement('img');img.setAttribute('data-testid','thumbnail-img');img.title=f.name;
 img.src=URL.createObjectURL(new Blob(['<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>'],{type:'image/svg+xml'}));input.parentElement.append(img);
 };}</script>'''
        def route(r):
            if r.request.url=='https://kmong.com/api/gig-module/v1/gig-modules/forms/CURRICULUM/files' and r.request.method=='POST':
                calls.append('UPLOAD');r.fulfill(status=200,content_type='application/json',body=json.dumps({'originalName':'wrong.png' if mode=='wrong_receipt' else original,'fileName':persisted}));return
            if r.request.url=='https://kmong.com/edit':r.fulfill(status=200,content_type='text/html',body=html());return
            r.abort()
        page.route('**/*',route);page.goto('https://kmong.com/edit')
        item=PlannedInput(INPUT.replace('{index}','0'),('approved://image',),FIELD,kind='file[]',row_index=0,row_description='other' if mode=='wrong_row' else 'First approved curriculum row')
        uploaded={}
        good=_upload_kmong_curriculum_image(page,item,lambda _: {'name':original,'mimeType':'image/png','buffer':png},uploaded,1500,ref)
        if mode in ('success','wrong_reload','replace_pinned'):
            assert good and calls==['UPLOAD'] and uploaded=={'approved://image':(original,persisted)}
            assert _curriculum_image_matches(page,item,uploaded['approved://image'],pre_save=True)
            assert not _curriculum_image_matches(page,item,uploaded['approved://image'],pre_save=False)
            saved=True; page.reload()
            assert _curriculum_image_matches(page,item,uploaded['approved://image'],pre_save=False)==(mode in ('success','replace_pinned'))
        else:
            assert not good and len(calls)==(1 if mode=='wrong_receipt' else 0)
        browser.close()
