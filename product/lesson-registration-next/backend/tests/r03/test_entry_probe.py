"""A foreground platform-entry W02 observes existing authentication and never opens a viewer."""
from app.ports.external import AccessObservation, Tri
from tests.r03.support import NOW, mutate, conforms
from tests.r03.test_external_read import database_clock, setup

class Viewer:
    def __init__(self): self.opens = 0
    def open(self,*args): self.opens += 1; raise AssertionError("Entry probe must not open viewer")
    def revoke(self,*args): pass

def probe(client,csrf,allow):
    r=mutate(client,"POST","/external-targets/observe",csrf,json={"targets":[{"platform_id":1}],"allow_login":allow})
    assert r.status_code==202,r.text
    conforms("W02",r)
    w=client.get(r.headers["location"])
    conforms("W04",w)
    return w.json()["data"],r.json()["data"]["work_id"]

def test_foreground_probe_authenticated_lists_without_viewer():
    harness,client,csrf,account,browser=setup()
    viewer=Viewer();harness.app.state.services.external_viewer=viewer
    data,work=probe(client,csrf,False)
    assert data["status"]=="ended" and data["results"][0]["read_status"]=="confirmed"
    assert viewer.opens==0 and len(browser.probes)==1 and len(browser.reads)==1
    assert harness.db.operations.get(work).data["allow_login"] is False

def test_foreground_probe_requires_login_without_viewer_or_wait():
    harness,client,csrf,account,browser=setup()
    viewer=Viewer();harness.app.state.services.external_viewer=viewer
    browser.login_required=True
    data,_=probe(client,csrf,False)
    assert data["status"]=="ended" and data["results"][0]["error"]["code"]=="EXTERNAL_AUTH_REQUIRED"
    assert viewer.opens==0 and len(browser.probes)==1 and len(browser.reads)==0

def test_foreground_probe_denial_is_not_login_required():
    harness,client,csrf,account,browser=setup()
    viewer=Viewer();harness.app.state.services.external_viewer=viewer
    browser.observe_access=lambda *args:AccessObservation(Tri.UNKNOWN,Tri.NO,Tri.UNKNOWN,Tri.UNKNOWN,NOW,"http_403")
    data,_=probe(client,csrf,False)
    assert data["status"]=="ended" and data["results"][0]["error"]["code"]!="EXTERNAL_AUTH_REQUIRED"
    assert viewer.opens==0 and len(browser.reads)==0

def test_foreground_probe_rejects_invalid_allow_login():
    _,client,csrf,_,browser=setup()
    r=mutate(client,"POST","/external-targets/observe",csrf,json={"targets":[{"platform_id":1}],"allow_login":"false"})
    assert r.status_code==400 and not browser.probes
