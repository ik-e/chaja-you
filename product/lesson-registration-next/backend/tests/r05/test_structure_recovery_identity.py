from types import SimpleNamespace
import pytest
from playwright.sync_api import sync_playwright
from app.adapters.browser.native_recovery import _generic_control_digest, SaveSpec


def test_generic_shape_only_and_ambiguous_hold():
    profile=SimpleNamespace(origin="https://fixture.invalid")
    command=SimpleNamespace(purpose=SimpleNamespace(value="CREATE"))
    spec=SaveSpec("css=#old-save","Save","button")
    ref={"version":1}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        page=browser.new_page()
        def inspect(html):
            page.set_content(html)
            return _generic_control_digest(page,spec,profile,command,ref)
        a=inspect('<input value="account A"><button id="btn-save">Save</button>')
        b=inspect('<input value="different owner"><button id="btn-save">Save</button>')
        c=inspect('<button id="submit-button">Save</button>')
        assert a and a==b and c and c!=a
        assert inspect('<button id="account-123">Save</button>') is None
        assert inspect('<button id="btn-save">Save</button><button id="submit-button">Save</button>') is None
        assert inspect('<button>Save</button>') is None
        assert inspect('<button id="old-save">Save</button>') is None
        browser.close()

def test_reuse_broker_with_independent_real_browser_binding():
    from datetime import UTC, datetime, timedelta
    from app.adapters.browser.recovery_host import PlaywrightRecoveryHost, SemanticControl
    from app.ai.work_recovery import RecoveryScope, ToolBroker, RemoteToolBroker
    from app.services.operations.recovery_execution import _bind_verified_native

    url="https://fixture.invalid/edit"
    def clock(): return datetime.now(UTC)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True)
        ctx=browser.new_context(service_workers="block")
        ctx.route("**/*",lambda route: route.fulfill(status=200,content_type="text/html",body='<form id="form"><button id="new-save">Save</button></form>') if route.request.url==url and route.request.method=="GET" else route.abort())
        page=ctx.new_page();page.goto(url)
        host=PlaywrightRecoveryHost(page,pages={"form":url},scopes={("form","save-control"):"#form"},
            semantics={"native-save":SemanticControl("form","save-control","button","Save","button","#old-save")},
            values={},active=lambda:True,read_guard_active=lambda:True,effect_executor=lambda *_: pytest.fail("binding may not mutate"))
        scope=RecoveryScope(frozenset({"form"}),{"form":frozenset({"save-control"})},{"native-save":"form"},{})
        end=clock()+timedelta(seconds=30)
        worker=ToolBroker(scope,host,clock,end,4,"fixture-own",lambda:True,current_page="form",candidate_only=True)
        remote=RemoteToolBroker(scope,worker.handle,clock,end,4,"fixture-own",lambda:True,current_page="form")
        assert _bind_verified_native(remote)
        assert len(worker.bindings)==1 and not worker.consumed
        assert not remote.unknown and not remote.partial_effect
        assert remote.calls==2
        ctx.close();browser.close()
