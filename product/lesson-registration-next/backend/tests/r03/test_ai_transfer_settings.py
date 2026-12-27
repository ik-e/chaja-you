"""Separate AI-transfer consent must never be inferred from browser retention permission."""
from fastapi.testclient import TestClient

from app.config import load_settings
from app.main import create_app
from app.services.container import Services
from app.ports.types import OperationType
from tests.r03.fakes import InMemoryDatabase
from tests.r03.test_identity_api import ENV, Clock, FakeGoogle, signed_in, mutate


def setup(policy="notice-1", db=None):
    db=db or InMemoryDatabase()
    env=dict(ENV)
    if policy is not None: env["AI_TRANSFER_POLICY_VERSION"]=policy
    svc=Services(uow_factory=db,google_verifier=FakeGoogle(),clock=Clock())
    app=create_app(load_settings(env),svc)
    return db,TestClient(app,base_url="https://testserver",raise_server_exceptions=False,follow_redirects=False)


def test_ai_consent_is_independent_versioned_and_revocable():
    db,client=setup(); csrf=signed_in(client)
    assert client.get('/account').json()['data']['settings']=={"background_access":False,"ai_data_transfer":{"allowed":False,"policy_version":"notice-1"}}
    r=mutate(client,"PATCH","/account/settings",csrf,json={"background_access":True})
    assert r.status_code==200 and r.json()['data']['settings']['ai_data_transfer']['allowed'] is False
    r=mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":True,"policy_version":"notice-1"}})
    assert r.status_code==200, r.text
    assert r.json()['data']['settings']=={"background_access":True,"ai_data_transfer":{"allowed":True,"policy_version":"notice-1"}}
    row=db.accounts.get_by_google_sub('google-sub-1'); assert row.settings['ai_data_transfer']['allowed'] is True
    r=mutate(client,"PATCH","/account/settings",csrf,json={"background_access":False})
    assert r.status_code==200 and r.json()['data']['settings']['ai_data_transfer']['allowed'] is True
    r=mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":False,"policy_version":"notice-1"}})
    assert r.status_code==200 and r.json()['data']['settings']['ai_data_transfer']['allowed'] is False
    assert db.accounts.get_by_google_sub('google-sub-1').settings['background_access'] is False


def test_no_config_or_stale_notice_cannot_grant():
    for version, policy, status in (("notice-0","notice-1",400),("notice-1",None,503)):
        db,client=setup(policy);csrf=signed_in(client)
        r=mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":True,"policy_version":version}})
        assert r.status_code==status,r.text
        assert not db.accounts.get_by_google_sub('google-sub-1').settings.get('ai_data_transfer',{}).get('allowed')


def test_policy_rotation_invalidates_old_grant_and_retirement_revokes_it():
    db,client=setup();csrf=signed_in(client)
    assert mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":True,"policy_version":"notice-1"}}).status_code==200
    db,other=setup("notice-2",db);csrf2=signed_in(other)
    assert other.get('/account').json()['data']['settings']['ai_data_transfer']=={"allowed":False,"policy_version":"notice-2"}
    assert mutate(other,"PATCH","/account/settings",csrf2,json={"ai_data_transfer":{"allowed":True,"policy_version":"notice-2"}}).status_code==200
    assert mutate(other,"DELETE","/account",csrf2).status_code==200
    row=db.accounts.get_by_google_sub('google-sub-1');assert row.retired_at is not None and row.settings['ai_data_transfer']['allowed'] is False


def test_runtime_gate_reads_persisted_consent_on_every_invocation():
    from datetime import timedelta
    from app.ai.runtime import AIRuntime, AgentProfile, Invocation
    from app.ports.model_provider import ModelResult, ModelStatus
    from app.services.identity.ai_consent import account_transfer_gate
    db,client=setup();csrf=signed_in(client)
    account=db.accounts.get_by_google_sub('google-sub-1').id
    calls=[]
    class Provider:
        def generate(self, request):
            calls.append(request)
            return ModelResult(ModelStatus.OK,{"result":"ok"},1,1)
    now=Clock()()
    profile=AgentProfile("A2",frozenset({"preparation.D2"}),{"type":"object"},{"type":"object"},"fixture",200,200)
    runtime=AIRuntime(Provider(),{"a2":profile},lambda:now,transfer_authorized=account_transfer_gate(db,"notice-1"))
    def invoke(n,owner=account):
        return runtime.invoke(Invocation(str(n),"preparation.D2","A2","a2",owner,{"value":"synthetic"},now+timedelta(seconds=10),True))
    assert invoke(1).reason_code=="transfer_not_authorized" and not calls
    assert mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":True,"policy_version":"notice-1"}}).status_code==200
    assert invoke(2).status=="ok" and len(calls)==1
    assert invoke(3,owner=account+1).reason_code=="transfer_not_authorized" and len(calls)==1
    assert mutate(client,"PATCH","/account/settings",csrf,json={"ai_data_transfer":{"allowed":False,"policy_version":"notice-1"}}).status_code==200
    assert invoke(4).reason_code=="transfer_not_authorized" and len(calls)==1
