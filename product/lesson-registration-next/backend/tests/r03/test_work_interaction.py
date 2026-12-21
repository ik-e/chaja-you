from datetime import timedelta

from app.ports.external import ViewerGrant
from tests.r03.support import NOW, conforms
from tests.r03.test_external_read import accept, database_clock, setup


def test_login_wait_exposes_only_owned_viewer_and_reobserves_before_d1():
    harness, client, csrf, account, browser = setup()
    browser.login_required = True
    foreign, _, _ = harness.sign_in(harness.new_client(), "foreign")
    seen, revoked = [], []

    class Viewer:
        def open(self, owner, work, platform, target_url, expires_at):
            assert owner == account and platform == 1
            return ViewerGrant("https://viewer.invalid/session", platform, target_url, NOW + timedelta(seconds=10))

        def revoke(self, owner, work_record_id=None):
            revoked.append((owner, work_record_id))

    harness.app.state.services.external_viewer = Viewer()
    original = browser.observe_access

    def observe_access(owner, target, purpose, work):
        if browser.probes:
            response = client.get(f"/works/{work}")
            conforms("W04", response)
            seen.append(response.json()["data"])
            assert foreign.get(f"/works/{work}").status_code == 404
            browser.login_required = False
        return original(owner, target, purpose, work)

    browser.observe_access = observe_access
    response = accept(client, csrf)
    work_id = response.json()["data"]["work_id"]
    assert seen == [{
        "operation": "READ", "status": "interaction_required",
        "interaction": {"url": "https://viewer.invalid/session", "platform_id": 1,
                        "expires_at": (NOW + timedelta(seconds=10)).isoformat()},
    }]
    assert revoked == [(account, work_id)]
    assert len(browser.probes) == 2 and len(browser.reads) == 1
    assert "viewer.invalid" not in str(harness.db.operations.rows)
