"""Only synthetic objects; no network / browser / real credentials."""
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace as NS
from unittest.mock import Mock
from uuid import uuid4

import pytest

from app.adapters.browser.mule_read import (
    ACTION, INITIAL_LABEL, LIST_ENDPOINT, LOGIN_FORM, LOGIN_MARKER, MORE_LABEL, ORIGIN, OWN,
    READ_ENDPOINTS, ROW, SECTION, TABLE, TITLE, MuleOwnReadGate, exact_lesson_url, pinned_reference,
    read_mule_own,
)
from app.adapters.browser.reader import GuardLog, PlaywrightReadAdapter, install_read_only_guard
from app.adapters.browser.reference_profile import read_profile
from app.adapters.browser.session import BrowserSettings
from app.adapters.platform_seed import load_seeds, load_read_roles
from app.ports.external import ObservationScope, ObservationStatus, FieldState
from app.ports.types import LinkedDetail, PlatformList, Purpose
from app.services.external import verify_read
from app.services.reference.service import LocalMuleValidationSupport, DevelopmentQASupport, NoEvidenceSupport, local_mule_validation_enabled
from tests.test_deployment_qa_policy import platform_row

SEED=next(p for p in load_seeds() if p.key=="mule")
PROFILE=read_profile(4,ORIGIN,SEED.reference,load_read_roles()[ORIGIN])
POSTS=sorted(READ_ENDPOINTS)
LESSON=ORIGIN+"/bbs/info/lesson?v=v&idx=123"
OTHER=ORIGIN+"/bbs/info/other?v=v&idx=124"
ROW1=("개인레슨",LESSON,"레슨 제목")
ROW2=("기타",OTHER,"일반 글")

def test_local_gate_requires_both_flags_and_exact_loopback_origin():
    flags={"CHAJAYOU_TEST_PREVIEW_ENABLED":"true","CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED":"true"}
    assert local_mule_validation_enabled(flags,["http://127.0.0.1:15176"])
    for invalid in ("https://127.0.0.1","http://example.invalid","http://user:pass@localhost:15176","http://localhost/path","http://localhost?x=y","http://localhost#here","http://localhost:99999"):
        assert not local_mule_validation_enabled(flags,[invalid])
    for env in ({"CHAJAYOU_TEST_PREVIEW_ENABLED":"false"},{"CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED":"false"},{"CHAJAYOU_DEPLOYMENT_ENV":"development"},{"CHAJAYOU_DEPLOYMENT_ENV":"production"},{"BROWSER_UPSTREAM_PROXY":"proxy.invalid:3128"}):
        assert not local_mule_validation_enabled({**flags,**env},["http://localhost:15176"])
    assert not local_mule_validation_enabled(flags,[])
    support=LocalMuleValidationSupport(NoEvidenceSupport(),SEED.reference)
    row=platform_row(SEED,4)
    assert {purpose for purpose in Purpose if support.facts(4,row,purpose).availability=="supported"}=={Purpose.READ}
    assert support.facts(4,row,Purpose.IMPORT).reason_code=="board_reverse_conversion_excluded"
    changed=deepcopy(row.reference); changed["pages"][0]["page_url"]+="?changed=1"
    assert support.facts(4,replace(row,reference=changed),Purpose.READ).availability=="unverified"
    dev=DevelopmentQASupport(NoEvidenceSupport(),{i.homepage_url:i.reference for i in load_seeds()})
    assert dev.facts(4,row,Purpose.READ).availability=="unverified"
    assert pinned_reference(SEED.reference) and not pinned_reference(changed)

class Request:
    def __init__(self,page,url,*,method="POST",frame=None,resource="xhr",redirected_from=None,nav=False):
        self.url=url;self.method=method;self.resource_type=resource
        self.frame=page.main_frame if frame is None else frame
        self.redirected_from=redirected_from;self.nav=nav
    def is_navigation_request(self): return self.nav

class Route:
    def __init__(self,request,status=200,response_url=None):
        self.request=request
        self.fetch=Mock(return_value=NS(status=status,url=response_url or request.url))
        self.fulfill=Mock();self.abort=Mock();self.continue_=Mock()

class Locator:
    def __init__(self,nodes=()):
        self.nodes=list(nodes)
    def count(self):return len(self.nodes)
    def is_visible(self):return self.count()==1 and self.nodes[0].visible
    def inner_text(self):assert self.count()==1;return self.nodes[0].text
    def locator(self,key):assert self.count()==1;return self.nodes[0].children.get(key,Locator())
    def all(self):return [Locator([n]) for n in self.nodes]
    def evaluate(self,expr):assert expr=="a=>a.href" and self.count()==1;return self.nodes[0].href
    def filter(self,has_text):return Locator([n for n in self.nodes if has_text.search(n.text)])
    def click(self,timeout):assert self.count()==1;self.nodes[0].click()
    def query_selector(self,selector):return None

def node(text="",*,visible=True,href=None,children=None,click=None):
    return NS(text=text,visible=visible,href=href,children=children or {},click=click)
def loc(text="",**kw):return Locator([node(text,**kw)])

class DynamicSection:
    def __init__(self,page): self.page=page
    def count(self): return 1
    def is_visible(self): return True
    def locator(self,key):return self.page.section().locator(key)

class Page:
    def __init__(self,pages,*,total=2,initial_status=200,redirect=None,auth=True,load_count=True,more=True,posted_status=200,post_redirect=None):
        self.pages=pages;self.total=total;self.initial_status=initial_status;self.redirect=redirect
        self.auth=auth;self.load_count=load_count;self.more=more;self.posted_status=posted_status;self.post_redirect=post_redirect
        self.url="about:blank";self.main_frame=NS(page=self,url=self.url);self.index=-1
        self.navigated=[];self.dispatch=[];self.actions=[]
        self.context=Mock();self.handler=None
    def goto(self,url,wait_until):
        self.navigated.append(url);self.url=self.redirect or url;self.main_frame.url=self.url
        return NS(status=self.initial_status)
    def wait_for_timeout(self,ms):pass
    def set_gate(self,gate):
        self.handler=install_read_only_guard(self.context,PROFILE.allowed_hosts,GuardLog(),mule_gate=gate)
    def action(self):
        self.actions.append("initial" if self.index<0 else "more")
        routes=POSTS if self.index<0 and self.load_count else [LIST_ENDPOINT]
        for endpoint in routes:
            req=Request(self,endpoint)
            route=Route(req,self.posted_status,self.post_redirect)
            self.handler(route)
            self.dispatch.append(route)
            if route.abort.called:return
        self.index=min(self.index+1,len(self.pages)-1)
    def locator(self,key):
        if key==LOGIN_MARKER:return loc("logout") if self.auth else Locator()
        if key==LOGIN_FORM:return Locator() if self.auth else loc("login")
        if key==SECTION:return DynamicSection(self)
        return Locator()
    def section(self):
        rows=[] if self.index<0 else self.pages[self.index]
        total=0 if self.index<0 else self.total
        label=INITIAL_LABEL if self.index<0 else MORE_LABEL
        action=loc(label,click=self.action) if self.index<0 or (self.more and len(rows)<total) else Locator()
        def row(raw):
            cat,url,title=raw
            return node(children={"td":Locator([node(cat),node(title)]),"a[href]":loc(title,href=url)})
        return loc(children={TITLE:loc(f"나의 글 ({total})"),ACTION:action,
            TABLE:loc(visible=self.index>=0),ROW:Locator([row(r) for r in rows])})
    def query_selector(self,key):
        if key in PROFILE.detail_fields.values():return loc("상세 설명" if key==PROFILE.detail_fields["description"] else "레슨 제목")
        l=self.locator(key)
        return l if l.count()==1 else None
    def query_selector_all(self,key):return self.locator(key).all()

def read(page,**kwargs):
    gate=MuleOwnReadGate();page.set_gate(gate)
    return read_mule_own(page,PROFILE,SEED.reference,gate,settle_ms=5,**kwargs),gate

def test_exact_post_only_in_main_frame_and_active_scope_and_no_redirect_follow():
    gate=MuleOwnReadGate(); page=Page([[ROW1,ROW2]]);page.goto(OWN,"domcontentloaded")
    log=GuardLog();guard=install_read_only_guard(page.context,PROFILE.allowed_hosts,log,mule_gate=gate)
    before=Route(Request(page,LIST_ENDPOINT));guard(before)
    before.abort.assert_called_once();before.fetch.assert_not_called()
    gate.arm(page)
    disallowed=[Request(page,ORIGIN+"/api/delete"),Request(page,"https://example.invalid/api/getMyBbs"),
        Request(page,LIST_ENDPOINT+"?extra=1"),Request(page,LIST_ENDPOINT,resource="document"),
        Request(page,LIST_ENDPOINT,frame=NS(page=page,url=OWN)),Request(page,LIST_ENDPOINT,redirected_from=object()),
        Request(page,LIST_ENDPOINT,nav=True)]
    page.main_frame.url="https://www.mule.co.kr/"
    wrong_document=Route(Request(page,LIST_ENDPOINT));guard(wrong_document);wrong_document.abort.assert_called_once()
    page.main_frame.url=OWN
    for req in disallowed:
        route=Route(req);guard(route);route.abort.assert_called_once();route.fetch.assert_not_called()
    for endpoint in POSTS:
        route=Route(Request(page,endpoint));guard(route)
        route.fetch.assert_called_once_with(max_redirects=0,max_retries=0,timeout=8_000);route.fulfill.assert_called_once()
        route.continue_.assert_not_called()
    dup=Route(Request(page,LIST_ENDPOINT));guard(dup);dup.abort.assert_called_once();dup.fetch.assert_not_called()
    assert gate.failure=="mule_read_duplicate"
    gate.disarm()
    later=Route(Request(page,LIST_ENDPOINT));guard(later);later.abort.assert_called_once();later.fetch.assert_not_called()
    # Unmodified D8/writer guard does not allow even the two endpoints.
    normal=install_read_only_guard(page.context,PROFILE.allowed_hosts,GuardLog())
    denied=Route(Request(page,LIST_ENDPOINT));normal(denied);denied.fetch.assert_not_called();denied.abort.assert_called_once()
    gate=MuleOwnReadGate(); guard=install_read_only_guard(page.context,PROFILE.allowed_hosts,log,mule_gate=gate)
    gate.arm(page)
    redirected=Route(Request(page,LIST_ENDPOINT),status=307,response_url="https://example.invalid/target")
    guard(redirected); redirected.fetch.assert_called_once_with(max_redirects=0,max_retries=0,timeout=8_000)
    redirected.abort.assert_called_once();redirected.fulfill.assert_not_called()
    assert gate.failure=="mule_read_redirect"
    other=Route(Request(page,POSTS[0]));guard(other);other.abort.assert_called_once();other.fetch.assert_not_called()
    gate.disarm()

@pytest.mark.parametrize("status,reason",[(403,"http_403"),(429,"http_429"),(500,"http_error")])
def test_post_non200_stops_second_request(status,reason):
    page=Page([[ROW1,ROW2]],posted_status=status)
    result,gate=read(page)
    assert result[0] is ObservationStatus.UNKNOWN and result[2]==reason
    assert len(page.dispatch)==1 and not gate.active

def test_own_list_complete_filters_only_lesson_and_pagination():
    page=Page([[ROW1],[ROW1,ROW2]])
    (status,items,reason),gate=read(page)
    assert status is ObservationStatus.CONFIRMED and reason is None and not gate.active
    assert page.navigated==[OWN] and page.actions==["initial","more"]
    assert [i["url"] for i in items]==[LESSON]
    assert len(page.dispatch)==3 and all(r.fetch.called for r in page.dispatch)
    projected=verify_read(PlatformList(4),ObservationScope.LIST,
        __import__("app.ports.external",fromlist=["ObservationEvidence"]).ObservationEvidence(PlatformList(4),ObservationScope.LIST,status,items=items,observed_at=__import__("datetime").datetime.now(__import__("datetime").UTC)),{})
    assert projected.status is ObservationStatus.CONFIRMED and projected.items[0]["url"]==LESSON

@pytest.mark.parametrize("pages,total,more,reason",[
    ([[ROW1]],26,False,"structure_changed"),
    ([[ROW1],[ROW2]],2,True,"mule_page_incomplete"),
    ([[ROW1,ROW1]],2,False,"structure_changed"),
    ([[ROW1,("개인레슨",OTHER,"잘못된 분류")]],2,False,"structure_changed"),
    ([[ROW1,("기타",LESSON,"잘못된 분류")]],2,False,"structure_changed"),
    ([[ROW1,("기타","https://example.invalid/bbs/info/other?v=v&idx=124","위험")]],2,False,"structure_changed"),
    ([[("기타","https://example.invalid/bbs/info/other?v=v&idx=124","위험"),ROW1]],2,False,"structure_changed"),
])
def test_incomplete_duplicate_or_category_mismatch_never_confirmed(pages,total,more,reason):
    (status,items,why),_=read(Page(pages,total=total,more=more))
    assert status is ObservationStatus.PARTIAL and [i["url"] for i in items]==[LESSON] and why==reason

def test_unloaded_zero_and_unconfirmed_empty_never_confirmed():
    (status,items,reason),_=read(Page([[]],total=0))
    assert status is ObservationStatus.UNKNOWN and not items and reason=="mule_empty_unconfirmed"
    (status,items,reason),_=read(Page([[ROW1]],total=1,load_count=False))
    assert status is ObservationStatus.UNKNOWN and not items and reason=="mule_page_incomplete"

def test_nonlesson_only_is_confirmed_empty_for_lesson_scope_after_count_match():
    (status,items,reason),_=read(Page([[ROW2]],total=1))
    assert status is ObservationStatus.CONFIRMED and items==[] and reason is None

def test_redirect_auth_and_exact_target_ownership():
    (status,items,reason),_=read(Page([[ROW1]],total=1,redirect="https://example.invalid"))
    assert status is ObservationStatus.UNKNOWN and not items
    (status,items,reason),_=read(Page([[ROW1]],total=1,auth=False))
    assert status is ObservationStatus.AUTH_REQUIRED and not items
    for url in [LESSON,OTHER,LESSON+"&extra=1","https://evil.invalid/bbs/info/lesson?v=v&idx=123"]:
        assert exact_lesson_url(url)==(url==LESSON)
    page=Page([[ROW1,ROW2]])
    gate=MuleOwnReadGate();page.set_gate(gate)
    adapter=PlaywrightReadAdapter({4:PROFILE},Mock(),BrowserSettings(settle_timeout_ms=5),mule_read_workbench=True)
    target=LinkedDetail(4,uuid4(),LESSON)
    evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,PROFILE,SEED.reference,mule_gate=gate)
    assert evidence.status is ObservationStatus.CONFIRMED and page.navigated==[OWN,LESSON]
    assert len({f.field_id for f in evidence.fields})==len(evidence.fields)
    assert next(f for f in evidence.fields if f.field_id=="registration_status").state is FieldState.PRESENT
    page=Page([[ROW2]],total=1);gate=MuleOwnReadGate();page.set_gate(gate)
    evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,PROFILE,SEED.reference,mule_gate=gate)
    assert evidence.status is ObservationStatus.UNKNOWN and evidence.reason_code=="ownership_unconfirmed" and page.navigated==[OWN]
    page=Page([[ROW1]],total=1);gate=MuleOwnReadGate();page.set_gate(gate)
    adapter.mule_read_workbench=False
    evidence=adapter._observe_page(page,1,target,ObservationScope.DETAIL,PROFILE,SEED.reference,mule_gate=gate)
    assert evidence.status is ObservationStatus.UNKNOWN and page.navigated==[]



def test_runtime_api_local_flag_admits_only_read_and_never_while_proxy_configured(monkeypatch):
    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.main import create_runtime_app
    monkeypatch.setattr(BrowserWorkerClient,"check_ready",lambda self,**kw:True)
    monkeypatch.setattr(BrowserWorkerClient,"check_read_only_ready",lambda self:True)
    monkeypatch.setattr("app.services.reference.revision_support.run_read",lambda factory,read:[])
    origin="http://127.0.0.1:15176"
    env={"DB_DSN":"postgresql://app:synthetic@127.0.0.1:5432/postgres",
         "GOOGLE_CLIENT_ID":"synthetic.apps.googleusercontent.com", "SESSION_SECRET":"s"*48,
         "PUBLIC_ORIGIN":origin,"TRUSTED_ORIGINS":origin,
         "REMOTE_VIEWER_BASE_URL":origin,"ALLOW_LOCAL_HTTP_VIEWER":"true",
         "EXTERNAL_EXECUTION_ENABLED":"true","BROWSER_WORKER_URL":"http://browser-worker:8100",
         "BROWSER_WORKER_TOKEN":"s"*48,"CHAJAYOU_TEST_PREVIEW_ENABLED":"true",
         "CHAJAYOU_TEST_MULE_READ_WORKBENCH_ENABLED":"true"}
    for proxy,expected in [("","supported"),("proxy.invalid:3128","unverified")]:
        app=create_runtime_app({**env,"BROWSER_UPSTREAM_PROXY":proxy})
        support=app.state.services.support_policy
        row=platform_row(SEED,4)
        assert app.state.services.browser_isolated
        assert support.facts(4,row,Purpose.READ).availability==expected
        assert all(support.facts(4,row,p).availability!="supported" for p in Purpose if p is not Purpose.READ)
