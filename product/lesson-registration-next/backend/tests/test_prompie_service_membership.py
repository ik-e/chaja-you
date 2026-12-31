import pytest
from app.adapters.browser.prompie_lesson import LIST, EDIT
from app.adapters.browser.prompie_service_membership import (
    ServiceMembershipPlan, verify_membership_effect,
)


def group(code,label,children):
    return dict(code=code,label=label,url=LIST.format(service_code=code),
                curriculum_urls=[EDIT.format(lessonId=x) for x in children])


def test_add_reports_automatic_clone_and_never_mistakes_it_for_requested_curriculum():
    rap=group("rap","Rap",["original"])
    vocal=group("vocal","Vocal",["clone"])
    plan=ServiceMembershipPlan("Vocal","ADD",(rap,))
    result=verify_membership_effect(plan,(vocal,rap))
    assert result.status=="confirmed"
    assert result.created_children==(EDIT.format(lessonId="clone"),)
    assert result.removed_children==()


def test_remove_pins_automatic_clone_only():
    rap=group("rap","Rap",["original"])
    vocal=group("vocal","Vocal",["clone"])
    plan=ServiceMembershipPlan("Vocal","REMOVE",(rap,vocal),(EDIT.format(lessonId="clone"),))
    result=verify_membership_effect(plan,(rap,))
    assert result.removed_children==(EDIT.format(lessonId="clone"),)
    with pytest.raises(ValueError):
        verify_membership_effect(ServiceMembershipPlan("Vocal","REMOVE",(rap,vocal)),(rap,))


@pytest.mark.parametrize("after",[
    (group("vocal","Vocal",["clone"]),),
    (group("rap","Rap",["changed"]),group("vocal","Vocal",["clone"])),
    (group("rap","Rap",["original"]),group("vocal","Vocal",[]),group("other","Other",[])),
])
def test_unrelated_membership_or_curriculum_changes_are_not_confirmed(after):
    plan=ServiceMembershipPlan("Vocal","ADD",(group("rap","Rap",["original"]),))
    with pytest.raises(ValueError):
        verify_membership_effect(plan,after)


@pytest.mark.parametrize('via_writer,cleanup',[(False,False),(True,False),(True,True)])
def test_native_membership_workflow_add_remove_one_post_each(via_writer,cleanup,monkeypatch):
    import json
    from urllib.parse import parse_qs, urlsplit
    from playwright.sync_api import sync_playwright
    from app.adapters.browser.prompie_lesson import ADD, SERVICE_INTRO, PRICE, DELETE_API
    from app.adapters.browser.prompie_service_membership import SERVICES, execute_membership
    from app.adapters.browser.prompie_service_catalog import _OBSERVED_LABELS
    from pathlib import Path
    reference=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/prompie-v4.json").read_text(encoding="utf8"))["reference"]
    vocal_label="보컬 레슨"
    rap_label="랩 레슨"
    state={"labels":{rap_label},"writes":0,"clone_present":True,"descriptions":{rap_label:"Original introduction",vocal_label:""}}
    permit={"url":None,"method":None,"used":False,"status":None}
    def route(r):
        url=r.request.url
        if r.request.method=="POST":
            if not via_writer:
                assert permit["url"]==url and permit["method"]=="POST" and not permit["used"]
            body=parse_qs(r.request.post_data or "")
            if url==SERVICES:
                state["labels"]=set(body.get("member",[]))
            elif url==LIST.format(service_code="vocal"):
                state["descriptions"][vocal_label]=body["text"][0]
            else:
                pytest.fail("unapproved POST")
            state["writes"]+=1
            permit.update(used=True,status=302)
            r.fulfill(status=302,headers={"Location":url});return
        if r.request.method=="DELETE":
            assert url==DELETE_API.format(lessonId="clone") and state["clone_present"]
            state["clone_present"]=False;state["writes"]+=1
            r.fulfill(status=204);return
        if r.request.method!="GET":r.abort();return
        if url==SERVICES:
            chips="".join(f'<span class="category"># {x}</span>' for x in sorted(state["labels"]))
            checks="".join(f'<div class="service-select"><label><input type="checkbox" name="member" value="{x}" {"checked" if x in state["labels"] else ""}>{x}</label></div>' for x in _OBSERVED_LABELS)
            body=f'<div class="current-service">{chips}</div><form action="{SERVICES}" method="post"><select id="category_2"><option>다른 분류</option><option>음악</option></select><div id="dynamic-options" hidden>{checks}</div><button>저장하기</button></form><script>document.querySelector("#category_2").onchange=()=>setTimeout(()=>document.querySelector("#dynamic-options").hidden=false,750)</script>'
        elif url==PRICE:
            api=DELETE_API.format(lessonId="clone")
            body=f'<button class="delete-btn" data-lesson-key="clone" data-lesson-title="Test" onclick="if(confirm(\'[Test] 레슨을 삭제 하시겠습니까?\')) fetch(\'{api}\',{{method:\'DELETE\'}}).then(()=>this.remove())">Delete</button>'
        elif url==SERVICE_INTRO or url.startswith(SERVICE_INTRO+"?"):
            codes={rap_label:"rap",vocal_label:"vocal"}
            current="rap" if url==SERVICE_INTRO else parse_qs(urlsplit(url).query)["service_code"][0]
            menu="".join(f'<li data-code="{codes[x]}">{x}</li>' for x in sorted(state["labels"]))
            ident="original" if current=="rap" else "clone"
            label=rap_label if current=="rap" else vocal_label
            body=f'<ul>{menu}</ul><div id="serviceLessonDetail"><form method="post" action="{LIST.format(service_code=current)}"><textarea id="id_text" name="text">{state["descriptions"][label]}</textarea><button type="submit" class="save-btn">Save intro</button></form><div id="lesson{ident}"><h6 class="sub-title">Test</h6><a class="modify-btn" href="{EDIT.format(lessonId=ident)}">Edit</a></div><a href="{ADD.format(service_code=current)}">Add</a></div>'
            if current=="vocal" and not state["clone_present"]:
                start=body.index('<div id="lessonclone">');end=body.index('</div>',start)+6;body=body[:start]+body[end:]
            if url==SERVICE_INTRO:body+=f'<script>history.replaceState(null,"","{LIST.format(service_code=current)}")</script>'
        else:r.abort();return
        r.fulfill(status=200,content_type="text/html; charset=utf-8",body=body)
    with sync_playwright() as pw:
        try: browser=pw.chromium.launch(headless=True)
        except Exception as exc:pytest.skip(type(exc).__name__)
        try:
            context=browser.new_context()
            context.route("**/*",route)
            page=context.new_page()
            if via_writer:
                from app.adapters.browser import writer as writer_module
                from app.adapters.browser.profile import ReadProfile
                from app.adapters.browser.session import BrowserSettings
                from app.adapters.browser.writer import ReferenceBrowserWriter
                from app.ports.types import PlatformList, Purpose
                from app.ports.external import WriteCommand, EffectState
                from app.services.external import verify_effect
                from app.services.prompie_membership import confirmed_membership
                class Live:
                    def run_authorized_write(self,account,platform,work,fn): return True,fn(page)
                monkeypatch.setattr(writer_module,'install_write_host_guard',lambda context,*args,**kwargs: context.route("**/*",route))
                wr=ReferenceBrowserWriter({3:ReadProfile(3,"https://prompie.com","/account","#owner","#login")},None,BrowserSettings(navigation_timeout_ms=5000),True,live=Live())
                def invoke(plan):
                    raw={"label":plan.label,"action":plan.action,"before":list(plan.before),
                         "expected_affected_curricula":list(plan.expected_affected_curricula),**({"description":plan.description} if plan.action=="INTRO" else {"source_work_id":plan.source_work_id,"clone_url":plan.clone_url} if plan.action=="CLEANUP" else {})}
                    cmd=WriteCommand(state["writes"]+1,1,1,PlatformList(3),Purpose.UPDATE,4,
                        expected_effects=("EXTERNAL_UPDATE",),prompie_membership=raw)
                    attempt=wr.execute(cmd,reference)
                    assert verify_effect(cmd,attempt) is EffectState.CONFIRMED,attempt
                    confirmed=confirmed_membership(cmd,attempt)
                    from app.adapters.browser.prompie_service_membership import MembershipResult
                    return MembershipResult("confirmed",tuple(confirmed["groups"]),tuple(confirmed["created_children"]),tuple(confirmed["removed_children"]))
            else:
                def invoke(plan): return execute_membership(page,reference,plan,permit)
            plan=ServiceMembershipPlan(vocal_label,"ADD",({**group("rap",rap_label,["original"]),"description":"Original introduction"},))
            result=invoke(plan)
            assert result.status=="confirmed",result
            assert result.created_children==(EDIT.format(lessonId="clone"),)
            assert state["writes"]==1
            permit.update(url=None,method=None,used=False,status=None)
            if cleanup:
                clone=result.created_children[0]
                cleaned=invoke(ServiceMembershipPlan(vocal_label,"CLEANUP",result.groups,(clone,),source_work_id=1,clone_url=clone))
                assert cleaned.status=="confirmed" and cleaned.removed_children==(clone,)
                assert state["labels"]=={rap_label,vocal_label} and state["writes"]==2 and not state["clone_present"]
                assert next(g for g in cleaned.groups if g["label"]==rap_label)["curriculum_urls"]==[EDIT.format(lessonId="original")]
                assert next(g for g in cleaned.groups if g["label"]==vocal_label)["curriculum_urls"]==[]
                return
            description="A separate, test-only introduction for vocal service. It does not modify the original rap service."
            intro=invoke(ServiceMembershipPlan(vocal_label,"INTRO",result.groups,description=description))
            assert intro.status=="confirmed" and state["descriptions"][vocal_label]==description
            assert state["descriptions"][rap_label]=="Original introduction"
            assert intro.created_children==() and intro.removed_children==()
            assert state["writes"]==2
            permit.update(url=None,method=None,used=False,status=None)
            removal=ServiceMembershipPlan(vocal_label,"REMOVE",intro.groups,result.created_children)
            restored=invoke(removal)
            assert restored.status=="confirmed",restored
            assert restored.removed_children==result.created_children
            assert state["labels"]=={rap_label}
            assert state["writes"]==3
        finally: browser.close()


def test_membership_refuses_old_reference_before_navigation():
    from app.adapters.browser.prompie_service_membership import execute_membership
    plan=ServiceMembershipPlan("보컬 레슨","ADD",(group("rap","랩 레슨",["original"]),))
    class NoNavigation:
        def goto(self,*args,**kwargs):
            raise AssertionError("must not navigate on rejected reference")
    permit={"url":None,"method":None,"used":False,"status":None}
    result=execute_membership(NoNavigation(),{"version":3},plan,permit)
    assert result.status=="not_reached" and permit["url"] is None
