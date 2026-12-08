"""Compose the synthetic auth-store spike with the existing RemoteRuntime.

This remains an R01 evidence harness: the product runtime and owner paths are
not modified. A test-only BrowserHost injects stored state into one fresh
context. The mock site is the repository's local NeutralSite fixture.
"""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests/modules/remote"))

from lesson_registration.remote import RemoteRuntime
from lesson_registration.remote.browser import BrowserHost
from retained_auth_spike import DPAPI, DisposableAuthStore
import support as remote_test_support


REF = {"platform": "kmong", "object_kind": "service_listing", "version": "mock.v2",
       "digest": "a" * 64, "environment": "mock"}
OWNER = "owner-r01-synthetic"
ACCOUNT = "acct-a"
REGISTRATION = "registration-r01-retained-synthetic"


def auth(action: str, **kwargs) -> dict:
    return {"registration_id": REGISTRATION, "profile_ref": REF, "owner_ref": OWNER,
            "command": {"action": action, "expected_revision": 1, **kwargs}}


class RestoreOnceHost(BrowserHost):
    """Inject only the next newly allocated context; no runtime/session survives."""

    def __init__(self, state: dict):
        self._restore_state = state
        super().__init__()

    async def new_context(self, **kwargs):
        if self._restore_state is not None:
            kwargs["storage_state"] = self._restore_state
            self._restore_state = None
        return await super().new_context(**kwargs)


def main() -> None:
    observations = {}
    site = remote_test_support.NeutralSite().start()
    binding = remote_test_support.binding(site, remote_test_support.NeutralDriver({}))
    try:
        with TemporaryDirectory(prefix="r01-runtime-auth-", dir=ROOT / ".local") as temp:
            store = DisposableAuthStore(Path(temp), DPAPI())
            runtime = RemoteRuntime([binding], store=None)
            try:
                opened = runtime.authenticate(auth("open"))
                sink = remote_test_support.Sink()
                viewer = runtime.attach_viewer(opened["grant"]["viewer_grant"], OWNER, sink)
                remote_test_support.human_login_via_viewer(viewer, ACCOUNT, site.accounts[ACCOUNT])
                assert remote_test_support.wait_until(lambda: site.logins == 1)
                verified = runtime.authenticate(auth("finish", generation=opened["auth"]["generation"]))
                assert verified["connection"]["account_ref"] == ACCOUNT
                session = runtime.sessions[REGISTRATION]
                state = runtime.host.run(session.context.storage_state())
                context_id_before_close = id(session.context)
                ref = store.save(owner=OWNER, platform="kmong", environment="mock", account=ACCOUNT,
                    consent_ref="consent-r01-runtime-synthetic", state=state, ttl_seconds=900,
                    consented=True)
            finally:
                runtime.close()
            assert runtime.sessions == {}
            observations["first_runtime_context_closed"] = True

            restored = store.restore(ref, owner=OWNER, platform="kmong", environment="mock", account=ACCOUNT)
            restore_host = RestoreOnceHost(restored)
            next_runtime = RemoteRuntime([binding], store=None, host=restore_host)
            try:
                opened_again = next_runtime.authenticate(auth("open"))
                session_again = next_runtime.sessions[REGISTRATION]
                assert id(session_again.context) != context_id_before_close
                verified_again = next_runtime.authenticate(auth(
                    "finish", generation=opened_again["auth"]["generation"]))
                assert verified_again["auth"]["state"] == "verified"
                assert verified_again["connection"]["account_ref"] == ACCOUNT
                assert verified_again["target"]["identity"]["external_account_ref"] == ACCOUNT
                observations["new_runtime_context"] = True
                observations["remote_runtime_identity_recheck"] = "PASS"
                # This existing auth contract checks identity, not platform-specific write permission.
                observations["platform_write_permission_recheck"] = "NOT_PROVEN"
            finally:
                next_runtime.close()
                restore_host.close()
            observations["second_runtime_context_closed"] = True
            observations["real_platform"] = "NOT_RUN"
            observations["product_runtime_modified"] = False
            assert all(value is True or value is False or value in ("PASS", "NOT_PROVEN", "NOT_RUN")
                       for value in observations.values())
            print(json.dumps({"candidate": subprocess.check_output(["git", "rev-parse", "HEAD"],
                cwd=REPO, text=True).strip(), "verdict": "pass",
                "transport": "existing RemoteRuntime + local synthetic NeutralSite",
                "observations": observations}, ensure_ascii=True, indent=2))
    finally:
        site.stop()


if __name__ == "__main__":
    main()
