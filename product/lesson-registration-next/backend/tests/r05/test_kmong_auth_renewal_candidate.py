from types import SimpleNamespace
import threading

import pytest
from playwright.sync_api import Error

from app.adapters.browser.kmong_auth_renewal import KmongReadRenewal
from app.adapters.browser.reader import GuardLog, install_read_only_guard
from app.adapters.browser.session import settings_from_env
from app.adapters.browser.viewer import PlaywrightRemoteViewer

ENDPOINT = "https://kid.kmong.com/api/authentication/v1/refresh"


class Route:
    def __init__(self, frame, method="POST", url=ENDPOINT, kind="xhr", status=202, failure=False, redirected=None):
        self.request = SimpleNamespace(frame=frame, method=method, url=url, resource_type=kind,
                                       is_navigation_request=lambda: kind == "document", redirected_from=redirected)
        self.status, self.failure = status, failure
        self.calls = []
        self.response = SimpleNamespace(status=status, url=url, dispose=lambda: None)

    def fetch(self, **kwargs):
        self.calls.append(("fetch", kwargs))
        if self.failure:
            raise Error("synthetic")
        return self.response

    def fulfill(self, **kwargs):
        self.calls.append(("fulfill", kwargs["response"].status))

    def abort(self, reason):
        self.calls.append(("abort", reason))

    def continue_(self):
        self.calls.append(("continue",))


def guard(reserve=lambda: "reserved", start=True, metrics=None):
    frame = SimpleNamespace(url="https://kmong.com/auth-refreshing?fixture=1")
    context = SimpleNamespace(route=lambda _, handler: None, _external_http_observer=metrics)
    page = SimpleNamespace(main_frame=frame, context=context)
    log = GuardLog()
    renewal = KmongReadRenewal(page, log, reserve)
    handler = install_read_only_guard(context, frozenset({"kmong.com"}), log, renewal=renewal)
    if start:
        handler(Route(frame, "GET", "https://kmong.com/my-gigs", "document"))
    return handler, frame, log


def test_exact_native_request_bounded_and_no_duplicate():
    handler, frame, log = guard()
    first, second = Route(frame), Route(frame)
    handler(first); handler(second)
    assert first.calls == [("fetch", {"max_redirects": 0, "max_retries": 0, "timeout": 5000}), ("fulfill", 202)]
    assert second.calls == [("abort", "blockedbyclient")]
    assert log.auth_renewal_failed


@pytest.mark.parametrize("status", [200, 201, 301, 302, 303, 307, 308, 401, 403, 500])
def test_unexpected_status_aborts_without_fulfill(status):
    handler, frame, log = guard()
    route = Route(frame, status=status)
    handler(route)
    assert route.calls == [("fetch", {"max_redirects": 0, "max_retries": 0, "timeout": 5000}), ("abort", "blockedbyclient")]
    assert log.auth_renewal_failed


def test_transport_failure_aborts():
    handler, frame, log = guard()
    route = Route(frame, failure=True)
    handler(route)
    assert route.calls[-1] == ("abort", "blockedbyclient") and log.auth_renewal_failed


@pytest.mark.parametrize("method,url,kind", [
    ("POST", ENDPOINT+"?x=1", "xhr"), ("POST", ENDPOINT+"/", "xhr"),
    ("POST", ENDPOINT.replace("https:", "http:"), "xhr"),
    ("POST", ENDPOINT.replace("kid.kmong.com", "kid.kmong.com.evil.invalid"), "xhr"),
    ("POST", ENDPOINT.replace("kid.kmong.com", "kid.kmong.com:443"), "xhr"),
    ("POST", ENDPOINT, "document"), ("DELETE", ENDPOINT, "xhr"),
    ("GET", ENDPOINT, "xhr"), ("POST", "https://kmong.com/my-gigs", "xhr"),
])
def test_unrelated_request_not_forwarded(method,url,kind):
    handler, frame, _ = guard()
    route = Route(frame,method,url,kind)
    handler(route)
    assert route.calls == [("abort", "blockedbyclient")]


@pytest.mark.parametrize("document", ["https://kmong.com/auth-refreshing-other", "https://evil.invalid/auth-refreshing", "https://kmong.com:443/auth-refreshing"])
def test_wrong_initiator(document):
    handler, frame, _ = guard()
    frame.url=document
    route=Route(frame);handler(route)
    assert route.calls == [("abort", "blockedbyclient")]


def test_unbound_start_reserve_or_redirect_denied():
    for start, reserve, redirected in [(False, True, None), (True, False, None), (True,True,object())]:
        handler, frame, _ = guard(lambda:"reserved" if reserve else "ineligible",start)
        route=Route(frame,redirected=redirected);handler(route)
        assert route.calls == [("abort", "blockedbyclient")]


def test_other_frame_denied():
    handler, frame, _ = guard()
    route=Route(SimpleNamespace(url=frame.url, other=True));handler(route)
    assert route.calls == [("abort", "blockedbyclient")]


def test_dev_opt_in_requires_confirmed_proxy():
    assert not settings_from_env({}).kmong_auth_renewal
    for env in ({"BROWSER_KMONG_DEV_AUTH_RENEWAL":"true"}, {"BROWSER_KMONG_DEV_AUTH_RENEWAL":"true","BROWSER_UPSTREAM_PROXY":"proxy.invalid:1234"}):
        with pytest.raises(ValueError):settings_from_env(env)
    valid={"BROWSER_KMONG_DEV_AUTH_RENEWAL":"true","BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED":"true","BROWSER_UPSTREAM_PROXY":"egress-proxy:3128","CHAJAYOU_DEPLOYMENT_ENV":"development","DEV_QA_CELL_NAME":"DevCell01"}
    for key,value in (("CHAJAYOU_DEPLOYMENT_ENV","production"),("DEV_QA_CELL_NAME","Other"),("BROWSER_UPSTREAM_PROXY","proxy.invalid:1234"),("BROWSER_LOGIN_ALLOW_ANY_HOSTS","true")):
        with pytest.raises(ValueError):settings_from_env({**valid,key:value})
    settings=settings_from_env(valid)
    assert settings.kmong_auth_renewal and settings.upstream_proxy=="egress-proxy:3128"


def test_session_witness_and_one_reservation_per_work():
    session=SimpleNamespace(keep_profile=True, profile=SimpleNamespace(origin="https://kmong.com"),
                            _automation_only=True, _input_open=threading.Event(), _guard=threading.Lock(),
                            _authenticated_platforms={1}, _auth_renewal_work=None, work_id=17, alive=True)
    viewer=SimpleNamespace(settings=SimpleNamespace(account_scoped=True),
                           _session_for=lambda a,p,w:session if (a,p,w)==(7,1,17) else None)
    reserve=lambda a=7,p=1,w=17:PlaywrightRemoteViewer.reserve_kmong_read_renewal(viewer,a,p,w)
    assert reserve(a=8)==reserve(p=2)==reserve(w=18)=="ineligible"
    session._authenticated_platforms.clear();assert reserve()=="ineligible"
    session._authenticated_platforms.add(1);session.keep_profile=False;assert reserve()=="ineligible"
    session.keep_profile=True;session._input_open.set();assert reserve()=="ineligible"
    session._input_open.clear();assert reserve()=="reserved";assert reserve()=="already_attempted"
    session._authenticated_platforms.clear();assert reserve()=="already_attempted"


def test_response_identity_mismatch_even_when_202():
    handler, frame, log = guard()
    route = Route(frame)
    route.response.url = ENDPOINT+"/wrong"
    handler(route)
    assert route.calls[-1] == ("abort", "blockedbyclient") and log.auth_renewal_failed


def test_repeat_from_separate_d8_guard_is_unknown_and_no_fetch():
    handler, frame, log = guard(lambda:"already_attempted")
    route=Route(frame);handler(route)
    assert route.calls == [("abort", "blockedbyclient")] and log.auth_renewal_failed


def test_observability_distinguishes_fetched_origin_response(caplog):
    import logging
    from app.adapters.platform_seed import load_read_roles
    from app.observability.external_http import ExternalHttpMetrics, GUARD, METHOD, RESPONSE
    collector=ExternalHttpMetrics(load_read_roles())
    caplog.set_level(logging.INFO, logger="uvicorn.error")
    handler, frame, _=guard(metrics=collector)
    frame.url="https://kmong.com/auth-refreshing?token=DO_NOT_LOG"
    route=Route(frame)
    route.response.private_value="DO_NOT_LOG"
    handler(route)
    rows=collector.snapshot()["rows"]
    assert [METHOD,"kmong","login_only","subresource","direct","POST",1] in rows
    assert [RESPONSE,"kmong","login_only","subresource","direct","202",1] in rows
    assert [GUARD,"kmong","login_only","subresource","browser","POST|read_only|allowed|auth_candidate",1] in rows
    assert "DO_NOT_LOG" not in caplog.text


@pytest.mark.parametrize("reservation,status,raises", [("reserved",307,False),("reserved",307,True),("already_attempted",202,False)])
@pytest.mark.parametrize("purpose", ["READ", "IMPORT", "CREATE", "UPDATE", "DELETE"])
def test_d8_never_accepts_failed_renewal_even_if_marker_available(monkeypatch,reservation,status,raises,purpose):
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.adapters.browser.profile import ReadProfile
    from app.adapters.browser.session import BrowserSettings
    from app.ports.external import AccessObservation,Tri
    from app.ports.types import PlatformList,Purpose
    from datetime import datetime,UTC

    class Context:
        _chaja_kmong_renewal_proxy="egress-proxy:3128"
        def route(self,pattern,handler):self.handler=handler
        def unroute(self,pattern,handler):assert self.handler is handler

    ctx=Context(); frame=SimpleNamespace(url="https://kmong.com/auth-refreshing")
    page=SimpleNamespace(main_frame=frame,context=ctx)
    viewer=SimpleNamespace(is_retained_claim=lambda *args:True,
                           reserve_kmong_read_renewal=lambda *args:reservation,
                           observe_login=lambda a,p,w,read:read(page))
    profile=ReadProfile(1,"https://kmong.com","/my-gigs","#logged-in","#login")
    adapter=PlaywrightReadAdapter({1:profile},None,BrowserSettings(kmong_auth_renewal=True,upstream_proxy="egress-proxy:3128"),
                                  live=viewer,allow_kmong_foreground_renewal=True)
    def read(*args):
        ctx.handler(Route(frame,"GET","https://kmong.com/my-gigs","document"))
        route=Route(frame,status=status);ctx.handler(route)
        if raises:raise Error("synthetic navigation error")
        return AccessObservation(Tri.NO,Tri.YES,Tri.YES,Tri.YES,datetime.now(UTC))
    monkeypatch.setattr(adapter,"_read_access",read)
    result=adapter.observe_access(7,PlatformList(1),Purpose(purpose),17)
    assert result.login_required is Tri.UNKNOWN
    assert result.account_matches is Tri.UNKNOWN
    assert result.permission is Tri.UNKNOWN


def test_local_opt_in_requires_explicit_local_verified_proxy_and_does_not_enable_production():
    env={"BROWSER_KMONG_LOCAL_AUTH_RENEWAL":"true",
         "BROWSER_KMONG_LOCAL_AUTH_RENEWAL_PROXY_VERIFIED":"true",
         "BROWSER_UPSTREAM_PROXY":"egress-proxy:3128", "CHAJAYOU_DEPLOYMENT_ENV":"local"}
    assert settings_from_env(env).kmong_auth_renewal
    for key,value in (("BROWSER_KMONG_LOCAL_AUTH_RENEWAL_PROXY_VERIFIED","false"),
                      ("CHAJAYOU_DEPLOYMENT_ENV","production"),
                      ("BROWSER_UPSTREAM_PROXY","localhost:3128"),
                      ("BROWSER_LOGIN_ALLOW_ANY_HOSTS","true"),
                      ("BROWSER_KMONG_DEV_AUTH_RENEWAL","true")):
        with pytest.raises(ValueError): settings_from_env({**env,key:value})
