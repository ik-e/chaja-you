"""Private Worker independently gates the pinned Soomgo candidate."""
from copy import deepcopy
import json
from pathlib import Path
from fastapi.testclient import TestClient
import pytest

from app.browser_worker import create_browser_worker_app
from app.adapters.browser.writer import ReferenceBrowserWriter
from app.ports.external import AttemptEvidence, EffectState

REF=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/soomgo-v6.json").read_text(encoding="utf8"))["reference"]
TOKEN="local-test-worker-token-with-at-least-32-bytes"
LID="11111111-1111-4111-8111-111111111111"
QUOTE="https://api.soomgo.com/v2/quote/bookmarks/99"
PROFILE="https://soomgo.com/profile/users/1?from=my_info_preview"

@pytest.mark.parametrize("changes,purpose,url,alter,expected",[
    ({}, "CREATE", None, False, True),
    ({}, "UPDATE", QUOTE, False, True),
    ({}, "DELETE", QUOTE, False, True),
    ({"CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED":"false"}, "CREATE", None, False, False),
    ({"CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"false"}, "UPDATE", QUOTE, False, False),
    ({"CHAJAYOU_TEST_PREVIEW_ENABLED":"false"}, "DELETE", QUOTE, False, False),
    ({"TRUSTED_ORIGINS":"https://d111111abcdef8.cloudfront.net"}, "CREATE", None, False, False),
    ({"BROWSER_EXTERNAL_WRITES_ENABLED":"false"}, "CREATE", None, False, False),
    ({"BROWSER_EXTERNAL_WRITE_HOSTS":"kmong.com"}, "CREATE", None, False, False),
    ({}, "CREATE", None, True, False),
    ({}, "CREATE", None, "historical", False),
    ({}, "UPDATE", PROFILE, False, True),
    ({"CHAJAYOU_TEST_SOOMGO_V6_PROFILE_WRITE_ENABLED":"false"}, "UPDATE", PROFILE, False, False),
    ({"CHAJAYOU_TEST_SOOMGO_V6_PROFILE_WRITE_ENABLED":"false","CHAJAYOU_TEST_SOOMGO_WRITE_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_V5_PROFILE_WRITE_ENABLED":"true"}, "UPDATE", PROFILE, False, False),
    ({}, "DELETE", PROFILE, False, False),
    ({}, "UPDATE", "https://api.soomgo.com/v2/quote/bookmarks/99?changed=1", False, False),
])
def test_private_worker_v5_quote_and_profile_gate(tmp_path,monkeypatch,changes,purpose,url,alter,expected):
    env={"BROWSER_WORKER_TOKEN":TOKEN,"BROWSER_PROFILE_ROOT":str(tmp_path/"profiles"),
         "TRUSTED_ORIGINS":"http://127.0.0.1:15176","BROWSER_EXTERNAL_WRITES_ENABLED":"true",
         "BROWSER_EXTERNAL_WRITE_HOSTS":"soomgo.com","CHAJAYOU_TEST_PREVIEW_ENABLED":"true",
         "CHAJAYOU_TEST_SOOMGO_QUOTE_WORKBENCH_ENABLED":"true","CHAJAYOU_TEST_SOOMGO_QUOTE_WRITE_ENABLED":"true",
         "CHAJAYOU_TEST_SOOMGO_V6_PROFILE_WRITE_ENABLED":"true",**changes}
    exercise_gate(tmp_path,monkeypatch,env,purpose,url,alter,expected)


def exercise_gate(tmp_path,monkeypatch,env,purpose,url,alter,expected,extra_hosts=("api.soomgo.com",),profile=None):
    original=ReferenceBrowserWriter.execute
    calls=[]
    def exercise(writer,command,reference,*args,**kwargs):
        calls.append(writer.enabled)
        if not writer.enabled:
            return original(writer,command,reference,*args,**kwargs)
        # No real browser or native effect is ever opened in the positive test.
        return AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="fixture_gate_enabled")
    monkeypatch.setattr(ReferenceBrowserWriter,"execute",exercise)
    reference=deepcopy(REF)
    if alter=="historical":reference=json.loads((Path(__file__).parents[1]/"app/adapters/platform_seed/reference_candidates/soomgo-v5.json").read_text(encoding="utf8"))["reference"]
    elif alter:reference["pages"][0]["page_url"]+="?changed=1"
    target={"kind":"create" if purpose=="CREATE" else "detail","lesson_id":LID,"platform_id":7}
    if url:target["url"]=url
    body={"claim_record_id":91,"account_id":10,"platform_id":7,"profile":profile or {"platform_id":7,"origin":"https://soomgo.com",
          "account_path":"/profile","login_form_selector":".login","logged_in_selector":".account","extra_hosts":list(extra_hosts)},
          "work_record_id":53,"keep_profile":False,"target":target,"purpose":purpose,"reference_version":reference["version"],
          "expected_effects":["EXTERNAL_"+purpose],"reference":reference}
    with TestClient(create_browser_worker_app(env)) as client:
        res=client.post("/internal/v1/execute",headers={"Authorization":"Bearer "+TOKEN},json=body)
    assert res.status_code==200,res.text
    assert calls==[expected]
    assert res.json()["effect"]=="not_reached"
    assert res.json()["reason_code"]==("fixture_gate_enabled" if expected else "browser_write_disabled")


@pytest.mark.parametrize("changes,purpose,url,alter,extra_hosts,expected",[
    ({}, "CREATE", None, False, ("api.soomgo.com",), True),
    ({}, "UPDATE", QUOTE, False, ("api.soomgo.com",), True),
    ({}, "DELETE", QUOTE, False, ("api.soomgo.com",), True),
    ({}, "UPDATE", PROFILE, False, ("api.soomgo.com",), True),
    ({}, "DELETE", PROFILE, False, ("api.soomgo.com",), False),
    ({}, "UPDATE", "https://api.soomgo.com/v2/quote/bookmarks/99?changed=1", False, ("api.soomgo.com",), False),
    ({}, "CREATE", None, True, ("api.soomgo.com",), False),
    ({}, "CREATE", None, "historical", ("api.soomgo.com",), False),
    ({}, "UPDATE", QUOTE, False, (), False),
    ({"CHAJAYOU_DEPLOYMENT_ENV":"production"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"CHAJAYOU_DEPLOYMENT_ENV":""}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"DEV_QA_CELL_NAME":"Other"}, "UPDATE", QUOTE, False, ("api.soomgo.com",), False),
    ({"DEV_QA_CELL_NAME":""}, "DELETE", QUOTE, False, ("api.soomgo.com",), False),
    ({"BROWSER_UPSTREAM_PROXY":"proxy.invalid:3128"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"BROWSER_UPSTREAM_PROXY":""}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"BROWSER_LOGIN_ALLOW_ANY_HOSTS":"true"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"TRUSTED_ORIGINS":"https://example.com"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"TRUSTED_ORIGINS":"https://d111111abcdef8.cloudfront.net:443"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"TRUSTED_ORIGINS":"https://d111111abcdef8.cloudfront.net,https://evil.example"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"TRUSTED_ORIGINS":"https://d111111abcdef8.cloudfront.net/path"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"BROWSER_EXTERNAL_WRITE_HOSTS":"kmong.com"}, "CREATE", None, False, ("api.soomgo.com",), False),
    ({"BROWSER_EXTERNAL_WRITES_ENABLED":"false"}, "CREATE", None, False, ("api.soomgo.com",), False),
])
def test_private_worker_reviewed_v6_devcell01_gate(tmp_path,monkeypatch,changes,purpose,url,alter,extra_hosts,expected):
    # This is the same non-secret Worker configuration produced by the
    # existing DevCell01 loader; no local-workbench flags are supplied.
    env={"BROWSER_WORKER_TOKEN":TOKEN,"BROWSER_PROFILE_ROOT":str(tmp_path/"profiles"),
         "TRUSTED_ORIGINS":"https://d111111abcdef8.cloudfront.net",
         "CHAJAYOU_DEPLOYMENT_ENV":"development","DEV_QA_CELL_NAME":"DevCell01",
         "BROWSER_UPSTREAM_PROXY":"egress-proxy:3128","BROWSER_LOGIN_ALLOW_ANY_HOSTS":"false",
         "BROWSER_EXTERNAL_WRITES_ENABLED":"true","BROWSER_EXTERNAL_WRITE_HOSTS":"soomgo.com",**changes}
    exercise_gate(tmp_path,monkeypatch,env,purpose,url,alter,expected,extra_hosts)


@pytest.mark.parametrize("purpose,url",[("CREATE",None),("UPDATE",QUOTE),("DELETE",QUOTE),("UPDATE",PROFILE)])
def test_devcell01_loader_reference_role_worker_contract(tmp_path,monkeypatch,purpose,url):
    """Exercise the real loader -> Reference role -> private RPC gate contract.

    The synthetic config comes from the deployment loader's established offline
    fixture. Intercept file writes and the native browser writer; no actual
    credentials, disk secrets, database, or external network are used.
    """
    import runpy
    from dataclasses import asdict
    from app.adapters.browser.reference_profile import read_profile
    from app.adapters.platform_seed import load_read_roles

    runtime=Path(__file__).parents[2]/"infra/runtime"
    monkeypatch.syspath_prepend(str(runtime))
    import load_runtime_config as loader
    config=runpy.run_path(str(runtime/"test_load_runtime_config.py"))["config"]()
    projected={}
    monkeypatch.setattr(loader,"_write_secret",lambda *_:None)
    monkeypatch.setattr(loader,"_write_env",lambda path,values:projected.update({path.name:values}))
    loader.install_config(config,tmp_path/"api.env",tmp_path/"worker.env")
    profile=read_profile(7,"https://soomgo.com",REF,load_read_roles()["https://soomgo.com"])

    env={**projected["worker.env"],"BROWSER_PROFILE_ROOT":str(tmp_path/"profiles")}
    egress=set(projected["egress-proxy.env"]["BROWSER_EGRESS_ALLOWED_HOSTS"].split(","))
    writes=set(env["BROWSER_EXTERNAL_WRITE_HOSTS"].split(","))
    assert "api.soomgo.com" in profile.allowed_hosts
    assert profile.allowed_hosts <= egress
    assert "soomgo.com" in writes and "api.soomgo.com" not in writes
    assert not any(key.startswith("CHAJAYOU_TEST_") for key in env)
    # Use the fixture's actual Worker token for private RPC authorization.
    env["BROWSER_WORKER_TOKEN"]=TOKEN
    exercise_gate(tmp_path,monkeypatch,env,purpose,url,False,True,profile=asdict(profile))
