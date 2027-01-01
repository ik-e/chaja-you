import pytest
from fastapi.testclient import TestClient

from app.browser_worker import create_browser_worker_app


def test_worker_requires_private_token_and_keeps_profiles_account_scoped(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    with TestClient(app) as client:
        denied = client.get("/internal/v1/health")
        assert denied.status_code == 404
        ready = client.get(
            "/internal/v1/health", headers={"Authorization": f"Bearer {token}"}
        )
        assert ready.json() == {"ready": True, "read_only": True, "render_mode": "headless", "metrics": {"browser_active": 0, "browser_capacity": 2, "browser_capacity_configured": 1, "browser_waiting": 0, "browser_admission_deferred": 0, "browser_peak_active": 0}}
        for account_id in (10, 11):
            response = client.post(
                "/internal/v1/profile/exists",
                headers={"Authorization": f"Bearer {token}"},
                json={"account_id": account_id, "platform_id": 7},
            )
            assert response.json() == {"exists": False}


def test_worker_reports_explicit_headed_mode_without_enabling_test_or_write_features(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app({
        "BROWSER_WORKER_TOKEN": token,
        "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        "BROWSER_RENDER_MODE": "headed",
        "BROWSER_UPSTREAM_PROXY": "egress-proxy:3128",
    })
    with TestClient(app) as client:
        assert client.get("/internal/v1/health").status_code == 404
        health = client.get("/internal/v1/health", headers={"Authorization": f"Bearer {token}"})
        assert health.json()["render_mode"] == "headed"
        assert health.json()["read_only"] is True


def test_worker_rejects_unknown_internal_request_fields(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    with TestClient(app) as client:
        response = client.post(
            "/internal/v1/viewer/revoke",
            headers={"Authorization": f"Bearer {token}"},
            json={"account_id": 1, "unexpected": "value"},
        )
        assert response.status_code == 422


def test_worker_external_write_endpoint_stays_disabled_by_default(tmp_path):
    token = "local-test-worker-token-with-at-least-32-bytes"
    app = create_browser_worker_app(
        {
            "BROWSER_WORKER_TOKEN": token,
            "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
        }
    )
    body = {
        "claim_record_id": 91,
        "account_id": 10,
        "platform_id": 7,
        "profile": {
            "platform_id": 7,
            "origin": "https://kmong.com",
            "account_path": "/my-gigs",
            "login_form_selector": "css=.login",
            "logged_in_selector": "css=.account",
        },
        "work_record_id": 53,
        "keep_profile": True,
        "target": {
            "kind": "create",
            "platform_id": 7,
            "lesson_id": "11111111-1111-4111-8111-111111111111",
        },
        "purpose": "CREATE",
        "reference_version": 2,
        "expected_effects": ["EXTERNAL_CREATE"],
        "reference": {"version": 2, "pages": []},
    }
    with TestClient(app) as client:
        response = client.post(
            "/internal/v1/execute",
            headers={"Authorization": f"Bearer {token}"},
            json=body,
        )
    assert response.status_code == 200
    assert response.json()["effect"] == "not_reached"
    assert response.json()["reason_code"] == "browser_write_disabled"

def test_worker_release_endpoint_requires_private_authentication(tmp_path):
    token="local-test-worker-token-with-at-least-32-bytes"
    app=create_browser_worker_app({"BROWSER_WORKER_TOKEN":token,
        "BROWSER_PROFILE_ROOT":str(tmp_path/"profiles")})
    with TestClient(app) as client:
        assert client.post("/internal/v1/work/release",json={"work_record_id":1}).status_code==404
        h={"Authorization":f"Bearer {token}"}
        assert client.post("/internal/v1/work/release",headers=h,json={"work_record_id":0}).status_code==422
        assert client.post("/internal/v1/work/release",headers=h,json={"work_record_id":1}).json()=={"result":"yes"}


@pytest.mark.parametrize("origin", ["https://kmong.com", "https://soomgo.com", "https://prompie.com",
    "https://www.mule.co.kr", "https://hiphopplaya.com", "https://hiphople.com", "https://taling.me"])
def test_read_failure_does_not_discard_authorized_login(tmp_path, monkeypatch, origin):
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.adapters.browser.viewer import PlaywrightRemoteViewer
    from app.ports.external import ObservationEvidence, ObservationStatus

    token = "local-test-worker-token-with-at-least-32-bytes"
    calls = []
    status = ObservationStatus.UNKNOWN
    reads = []

    def read(self, account_id, target, scope, reference, work_id):
        reads.append(work_id)
        return ObservationEvidence(target, scope, status, reason_code="structure_changed")

    monkeypatch.setattr(PlaywrightReadAdapter, "observe_in_viewer", read)
    monkeypatch.setattr(PlaywrightRemoteViewer, "_session_for", lambda self, *args: object())
    monkeypatch.setattr(PlaywrightRemoteViewer, "park",
                        lambda self, *args: calls.append(args) or True)
    app = create_browser_worker_app({
        "BROWSER_WORKER_TOKEN": token,
        "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
    })
    body = {
        "account_id": 10, "platform_id": 3, "work_record_id": 53,
        "keep_profile": True, "target": {"kind": "list", "platform_id": 3},
        "scope": "list", "reference": {},
        "profile": {"platform_id": 3, "origin": origin,
                    "account_path": "/account", "login_form_selector": ".login",
                    "logged_in_selector": ".account"},
    }
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app) as client:
        result = client.post("/internal/v1/observe", headers=headers, json=body)
        if origin in {"https://hiphople.com", "https://www.mule.co.kr"}:
            reason_code = ("platform_support_discontinued" if origin == "https://hiphople.com"
                           else "platform_support_suspended")
            assert result.status_code == 403 and result.json()["detail"] == reason_code
            assert not reads and not calls
            return
        assert result.status_code == 200 and result.json()["status"] == "unknown"
        assert calls == [(10, 3, 53)]
        for status in (ObservationStatus.AUTH_REQUIRED, ObservationStatus.BLOCKED):
            assert client.post("/internal/v1/observe", headers=headers, json=body).json()["status"] == status.value
        status = ObservationStatus.UNKNOWN
        body["keep_profile"] = False
        assert client.post("/internal/v1/observe", headers=headers, json=body).json()["status"] == "unknown"
        assert calls == [(10, 3, 53)] * 3  # another platform's valid login may remain even when this platform is denied


@pytest.mark.parametrize("origin", ["https://kmong.com", "https://soomgo.com", "https://prompie.com",
    "https://www.mule.co.kr", "https://hiphopplaya.com", "https://hiphople.com", "https://taling.me"])
def test_unknown_write_preserves_only_consented_login(tmp_path, monkeypatch, origin):
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.browser.viewer import PlaywrightRemoteViewer
    from app.ports.external import AttemptEvidence, EffectState, WriteFailureStage

    token = "local-test-worker-token-with-at-least-32-bytes"
    calls = []
    writes = []
    reason = "response_lost"

    def execute(self, command, reference):
        writes.append(command.claim_record_id)
        return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id,
                               reason_code=reason, failure_stage=WriteFailureStage.SAVE)

    monkeypatch.setattr(ReferenceBrowserWriter, "execute", execute)
    monkeypatch.setattr(PlaywrightRemoteViewer, "park", lambda self, *args: calls.append(args) or True)
    app = create_browser_worker_app({
        "BROWSER_WORKER_TOKEN": token,
        "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles"),
    })
    body = {
        "account_id": 10, "platform_id": 3, "work_record_id": 53,
        "claim_record_id": 54, "keep_profile": True,
        "target": {"kind": "detail", "platform_id": 3, "lesson_id": "11111111-1111-4111-8111-111111111111", "url": origin + "/lesson/test/"},
        "purpose": "DELETE", "reference_version": 3,
        "expected_effects": ["EXTERNAL_DELETE"], "reference": {},
        "profile": {"platform_id": 3, "origin": origin,
                    "account_path": "/account", "login_form_selector": ".login",
                    "logged_in_selector": ".account"},
    }
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(app) as client:
        result = client.post("/internal/v1/execute", headers=headers, json=body)
        if origin in {"https://hiphople.com", "https://www.mule.co.kr"}:
            reason_code = ("platform_support_discontinued" if origin == "https://hiphople.com"
                           else "platform_support_suspended")
            assert result.status_code == 403 and result.json()["detail"] == reason_code
            assert not writes and not calls
            return
        assert result.status_code == 200, result.text
        assert result.json()["effect"] == "unknown" and result.json()["effects"] == []
        assert calls == [(10, 3, 53)] and writes == [54]
        reason = "auth_required"
        body.update(work_record_id=55, claim_record_id=56)
        assert client.post("/internal/v1/execute", headers=headers, json=body).json()["effect"] == "unknown"
        reason = "response_lost"
        body.update(work_record_id=57, claim_record_id=58, keep_profile=False)
        assert client.post("/internal/v1/execute", headers=headers, json=body).json()["effect"] == "unknown"
        assert calls == [(10, 3, 53), (10, 3, 55)] and writes == [54, 56, 58]


def test_worker_common_claim_release_and_background_consent(tmp_path, monkeypatch):
    from app.adapters.browser.reader import PlaywrightReadAdapter
    from app.adapters.browser.viewer import PlaywrightRemoteViewer
    from app.ports.external import AccessObservation, ObservationEvidence, ObservationStatus, Tri
    from datetime import UTC, datetime

    token = "local-test-worker-token-with-at-least-32-bytes"
    actions = []
    def access(self, account, target, purpose, work):
        actions.append(("access", account, target.platform_id, work))
        return AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.YES, datetime.now(UTC))
    def observe(self, account, target, scope, ref, work):
        actions.append(("observe", account, target.platform_id, work))
        return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED)
    monkeypatch.setattr(PlaywrightReadAdapter, "observe_access_existing", access)
    monkeypatch.setattr(PlaywrightReadAdapter, "observe_existing", observe)
    monkeypatch.setattr(PlaywrightRemoteViewer, "ensure_access", lambda self, *args, **kwargs: actions.append(("claim", *args)) or True)
    monkeypatch.setattr(PlaywrightRemoteViewer, "_session_for", lambda self, *args: object())
    from app.adapters.profile_store import FileSystemProfileStore
    monkeypatch.setattr(FileSystemProfileStore, "exists", lambda self,a,p: p==0)
    monkeypatch.setattr(PlaywrightRemoteViewer, "revoke_retained", lambda self, *args: actions.append(("revoke", *args)))
    monkeypatch.setattr(PlaywrightRemoteViewer, "park", lambda self, *args: actions.append(("park", *args)) or True)
    monkeypatch.setattr(PlaywrightRemoteViewer, "finish_work", lambda self, owner,work,keep: actions.append(("release", work)))
    app = create_browser_worker_app({"BROWSER_WORKER_TOKEN": token, "BROWSER_PROFILE_ROOT": str(tmp_path/"profiles")})
    headers = {"Authorization": f"Bearer {token}"}
    body = {"account_id": 10, "platform_id": 7, "work_record_id": 53,
            "keep_profile": True, "existing_only": True, "target": {"kind": "list", "platform_id": 7},
            "scope": "list", "reference": {}, "profile": {"platform_id": 7, "origin": "https://kmong.com",
            "account_path": "/account", "login_form_selector": ".login", "logged_in_selector": ".account"}}
    with TestClient(app) as client:
        assert client.post("/internal/v1/access", headers=headers, json=body).json()["login_required"] == "no"
        assert client.post("/internal/v1/observe", headers=headers, json=body).json()["status"] == "confirmed"
        assert client.post("/internal/v1/work/release", headers=headers, json={"work_record_id": 53}).json()=={"result":"yes"}
        assert actions == [("claim",10,7,53),("access",10,7,53),("observe",10,7,53),("park",10,7,53),("release",53)]
        actions.clear(); body.update(keep_profile=False, work_record_id=54)
        assert client.post("/internal/v1/access", headers=headers, json=body).json()["permission"]=="no"
        assert client.post("/internal/v1/observe", headers=headers, json=body).json()["status"]=="blocked"
        assert actions == [("revoke",10,7,54),("revoke",10,7,54)]


@pytest.mark.parametrize("allow",[False,True])
def test_first_attempt_holds_owner_only_for_verified_staged_recovery(tmp_path,monkeypatch,allow):
    from datetime import UTC,datetime,timedelta
    from types import SimpleNamespace
    from app.adapters.browser.writer import ReferenceBrowserWriter
    from app.adapters.browser.viewer import PlaywrightRemoteViewer
    from app.ports.external import AttemptEvidence,EffectState,WriteFailureStage
    from app.services.operations.retry import NoEffectProof,command_digest
    token="local-test-worker-token-with-at-least-32-bytes"
    calls=[]
    def execute(self,command,reference):
        attempt=AttemptEvidence(EffectState.NOT_REACHED,command.claim_record_id,reason_code="structure_changed",failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK)
        if self.recovery_sessions is not None:
            proof=NoEffectProof(command.claim_record_id,command_digest(command),'a'*64,'a'*64,True,True,0)
            self.recovery_sessions.stage_on_owner_thread(command,attempt,proof,SimpleNamespace(context=object()),datetime.now(UTC)+timedelta(seconds=30),lambda *_:None,lambda *_:None)
        return attempt
    monkeypatch.setattr(ReferenceBrowserWriter,'execute',execute)
    monkeypatch.setattr(PlaywrightRemoteViewer,'finish_work',lambda self,*args:calls.append(args))
    app=create_browser_worker_app({'BROWSER_WORKER_TOKEN':token,'BROWSER_PROFILE_ROOT':str(tmp_path/'profiles')})
    body={'account_id':10,'platform_id':3,'work_record_id':53,'claim_record_id':54,'keep_profile':False,'allow_recovery':allow,
          'target':{'kind':'create','platform_id':3,'lesson_id':'11111111-1111-4111-8111-111111111111'},'purpose':'CREATE','reference_version':3,'expected_effects':['EXTERNAL_CREATE'],'reference':{},
          'profile':{'platform_id':3,'origin':'https://kmong.com','account_path':'/account','login_form_selector':'.login','logged_in_selector':'.account'}}
    h={'Authorization':f'Bearer {token}'}
    with TestClient(app) as client:
        response=client.post('/internal/v1/execute',json=body,headers=h)
        assert response.status_code==200,response.text
        assert calls==([] if allow else [(10,53,False)])
        assert client.post('/internal/v1/recovery/proof',json={'account_id':10,'platform_id':3,'work_record_id':53,'first_claim_record_id':54},headers=h).status_code==(200 if allow else 409)
        assert client.post('/internal/v1/work/release',json={'work_record_id':53},headers=h).status_code==200
        assert client.post('/internal/v1/recovery/proof',json={'account_id':10,'platform_id':3,'work_record_id':53,'first_claim_record_id':54},headers=h).status_code==409
