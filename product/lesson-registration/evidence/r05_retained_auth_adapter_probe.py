"""Exercise the R05 retained-auth adapter with a local synthetic platform and product DPAPI store."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests/modules/remote"))

from lesson_registration.app.knowledge import Knowledge
from lesson_registration.app.local_dpapi_auth_store import LocalDpapiAuthStateStore
from lesson_registration.platforms.kmong.host_ports import HostViewerRuntime
from lesson_registration.remote import RemoteRuntime
import support as remote_test_support


class SyntheticHost:
    def __init__(self, owner_id, access_id, generation):
        self.owner_id, self.access_id, self.generation = owner_id, access_id, generation
        self.state_ref = None
        self.permitted = True

    def consume_viewer_grant(self, grant, access_id, generation):
        assert grant == "one-use-synthetic-grant"
        assert (access_id, generation) == (self.access_id, self.generation)
        return {"access_id": access_id, "generation": generation, "platform_id": "PL01",
                "environment": "MOCK", "scope": {"purpose": "WORK_GOAL", "operation": "REGISTER",
                "work_id": str(uuid4()), "goal_id": str(uuid4())}}

    def retained_auth_binding(self, access_id, generation, *, effect=True):
        assert effect is True and (access_id, generation) == (self.access_id, self.generation)
        assert self.state_ref
        return {"owner_id": self.owner_id, "access_id": access_id, "generation": generation,
                "platform_id": "PL01", "environment": "MOCK", "account_ref": "acct-a",
                "state_ref": self.state_ref}

    def verify_retained_auth_permission(self, access_id, generation):
        return {"permitted": self.permitted and (access_id, generation) == (self.access_id, self.generation)}


def main():
    owner_id, access_id, external_account_id, generation = map(str, (uuid4(), uuid4(), uuid4(), 1))
    site = remote_test_support.NeutralSite().start()
    binding = remote_test_support.binding(site, remote_test_support.NeutralDriver({}))
    profile_ref = Knowledge().resolve("kmong")["profile"]["ref"]
    host = SyntheticHost(owner_id, access_id, int(generation))
    observations = {}
    try:
        with TemporaryDirectory(prefix="r01-r05-auth-", dir=ROOT / ".local") as temp:
            private_store = LocalDpapiAuthStateStore(Path(temp))
            initial_remote = RemoteRuntime([binding], None, auth_state_store=private_store)
            initial = HostViewerRuntime(host, initial_remote, profile_ref,
                mock_registration_account=(external_account_id, "acct-a"))
            try:
                viewer = initial.attach_viewer("one-use-synthetic-grant", access_id, int(generation),
                                               remote_test_support.Sink())
                remote_test_support.human_login_via_viewer(viewer, "acct-a", site.accounts["acct-a"])
                assert remote_test_support.wait_until(lambda: site.logins == 1)
                verified = initial.verify({"platform_id": "PL01", "environment": "MOCK",
                    "access_id": access_id, "generation": int(generation),
                    "expected_account_id": external_account_id,
                    "scope": {"purpose": "WORK_GOAL", "operation": "REGISTER"}})
                assert verified["outcome"] == "VERIFIED" and verified.get("permission") == "GRANTED", verified
                old_context = initial_remote.sessions[access_id].context
                host.state_ref = initial.retain_state({"platform_id": "PL01", "environment": "MOCK",
                    "access_id": access_id, "generation": int(generation), "owner_id": owner_id,
                    "account_ref": "acct-a", "consent_ref": str(uuid4()), "consented": True,
                    "ttl_seconds": 900})
                assert not initial_remote.sessions
            finally:
                initial.close()

            restored_remote = RemoteRuntime([binding], None, auth_state_store=private_store)
            restored = HostViewerRuntime(host, restored_remote, profile_ref,
                mock_registration_account=(external_account_id, "acct-a"))
            try:
                context = restored.bind_verified_attempt(access_id, int(generation), "attempt-synthetic",
                    lambda page, verified: {"page": page, "verified": verified})
                session = restored_remote.sessions[access_id]
                assert session.context is not old_context
                assert session.state == "verified"
                assert session.identity["external_account_ref"] == "acct-a"
                assert context["page"] is session.scoped_page
                observations["r05_adapter_restore_to_fresh_context"] = True
                observations["exact_account_reverified"] = True
                observations["current_permission_gate_invoked"] = True
            finally:
                restored.close()
            host.permitted = False
            denied_remote = RemoteRuntime([binding], None, auth_state_store=private_store)
            denied = HostViewerRuntime(host, denied_remote, profile_ref,
                mock_registration_account=(external_account_id, "acct-a"))
            blocked = False
            try:
                denied.bind_verified_attempt(access_id, int(generation), "attempt-denied",
                    lambda page, verified: {"page": page, "verified": verified})
            except Exception:
                blocked = True
            finally:
                denied.close()
            assert blocked and not denied_remote.sessions
            observations["permission_denial_blocks_worker_binding"] = True
            host.permitted = True
            assert private_store.revoke(host.state_ref, owner=owner_id)
            observations["private_state_physically_revoked"] = True
            observations["external_platform"] = "NOT_RUN"
            print(json.dumps({"candidate": subprocess.check_output(["git", "rev-parse", "HEAD"],
                cwd=REPO, text=True).strip(), "verdict": "pass", "observations": observations},
                ensure_ascii=True, indent=2))
    finally:
        site.stop()


if __name__ == "__main__":
    main()
