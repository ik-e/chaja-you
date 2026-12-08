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
import time
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests/modules/remote"))

from lesson_registration.app.local_dpapi_auth_store import AuthStateError, LocalDpapiAuthStateStore
from contracts.interfaces import PortFailure
from lesson_registration.remote import RemoteRuntime
import support as remote_test_support


REF = {"platform": "kmong", "object_kind": "service_listing", "version": "mock.v2",
       "digest": "a" * 64, "environment": "mock"}
OWNER = "owner-r01-synthetic"
ACCOUNT = "acct-a"
REGISTRATION = "registration-r01-retained-synthetic"


def auth(action: str, **kwargs) -> dict:
    return {"registration_id": REGISTRATION, "profile_ref": REF, "owner_ref": OWNER,
            "command": {"action": action, "expected_revision": 1, **kwargs}}


def main() -> None:
    observations = {}
    site = remote_test_support.NeutralSite().start()
    binding = remote_test_support.binding(site, remote_test_support.NeutralDriver({}))
    try:
        with TemporaryDirectory(prefix="r01-runtime-auth-", dir=ROOT / ".local") as temp:
            store = LocalDpapiAuthStateStore(Path(temp))
            try:
                store.save(owner=OWNER, platform="kmong", environment="mock", account="acct-expire",
                    consent_ref="consent-expiry", state={"cookies": []}, ttl_seconds=1, consented=True)
                expired_ref = "authref:" + next(p.stem for p in Path(temp).glob("*.bin"))
                time.sleep(1.05)
                try:
                    store.restore(expired_ref, owner=OWNER, platform="kmong", environment="mock",
                                  account="acct-expire")
                    raise AssertionError("expired state must not restore")
                except AuthStateError as exc:
                    assert exc.code == "AUTH_STATE_EXPIRED"
                assert not store._path(expired_ref).exists()
                assert store.revoke(expired_ref, owner=OWNER)
                observations["expiry_refuses_and_deletes_ciphertext"] = True
                corrupt_ref = store.save(owner=OWNER, platform="kmong", environment="mock", account="acct-corrupt",
                    consent_ref="consent-corrupt", state={"cookies": []}, ttl_seconds=900, consented=True)
                store._path(corrupt_ref).write_bytes(b"not-a-dpapi-record")
                try:
                    store.restore(corrupt_ref, owner=OWNER, platform="kmong", environment="mock",
                                  account="acct-corrupt")
                    raise AssertionError("corrupt state must not restore")
                except AuthStateError as exc:
                    assert exc.code == "AUTH_STATE_CORRUPT"
                assert store.revoke(corrupt_ref, owner=OWNER)
                assert not store._path(corrupt_ref).exists()
                observations["corrupt_state_fails_closed"] = True
            finally:
                for p in Path(temp).glob("*.bin"):
                    p.unlink(missing_ok=True)
            store = LocalDpapiAuthStateStore(Path(temp))
            runtime = RemoteRuntime([binding], store=None, auth_state_store=store)
            try:
                opened = runtime.authenticate(auth("open"))
                sink = remote_test_support.Sink()
                viewer = runtime.attach_viewer(opened["grant"]["viewer_grant"], OWNER, sink)
                remote_test_support.human_login_via_viewer(viewer, ACCOUNT, site.accounts[ACCOUNT])
                assert remote_test_support.wait_until(lambda: site.logins == 1)
                verified = runtime.authenticate(auth("finish", generation=opened["auth"]["generation"]))
                assert verified["connection"]["account_ref"] == ACCOUNT
                session = runtime.sessions[REGISTRATION]
                context_id_before_close = id(session.context)
                try:
                    runtime.retain_verified_session(REGISTRATION, OWNER, state_owner_ref=OWNER,
                        consent_ref="consent-r01-runtime-synthetic", consented=False, ttl_seconds=900)
                    raise AssertionError("retention without explicit consent must fail")
                except PortFailure as exc:
                    assert exc.error["code"] == "AUTH_REQUIRED"
                    assert REGISTRATION in runtime.sessions
                ref = runtime.retain_verified_session(REGISTRATION, OWNER, state_owner_ref=OWNER,
                    consent_ref="consent-r01-runtime-synthetic", consented=True, ttl_seconds=900)
                wrong_owner = False
                try:
                    store.revoke(ref, owner="another-owner")
                except AuthStateError as exc:
                    wrong_owner = exc.code == "AUTH_SCOPE_MISMATCH"
                assert wrong_owner
                ciphertext = next(Path(temp).glob("*.bin")).read_bytes()
                assert ACCOUNT.encode() not in ciphertext
                observations["windows_dpapi_ciphertext_hides_identity"] = True
            finally:
                runtime.close()
            assert runtime.sessions == {}
            observations["first_runtime_context_closed"] = True

            next_runtime = RemoteRuntime([binding], store=None, auth_state_store=store)
            try:
                wrong_account = False
                try:
                    next_runtime.restore_retained_session(REGISTRATION, OWNER, OWNER, binding.profile_id,
                        "acct-other", ref, permission_check=lambda *_: True)
                except PortFailure as exc:
                    wrong_account = exc.error["code"] == "AUTH_SCOPE_MISMATCH"
                assert wrong_account
                observations["wrong_account_rejected"] = True
                verified_again = next_runtime.restore_retained_session(REGISTRATION, OWNER, OWNER,
                    binding.profile_id, ACCOUNT, ref, permission_check=lambda identity, target:
                        identity.get("external_account_ref") == ACCOUNT and target.get("identity", {}).get(
                            "external_account_ref") == ACCOUNT)
                session_again = next_runtime.sessions[REGISTRATION]
                assert id(session_again.context) != context_id_before_close
                assert verified_again["connection"]["account_ref"] == ACCOUNT
                assert verified_again["target"]["identity"]["external_account_ref"] == ACCOUNT
                observations["new_runtime_context"] = True
                observations["remote_runtime_identity_recheck"] = "PASS"
                observations["current_permission_recheck"] = "PASS"
                denied = False
                try:
                    next_runtime.restore_retained_session("registration-denied", OWNER, OWNER,
                        binding.profile_id, ACCOUNT, ref, permission_check=lambda *_: False)
                except Exception:
                    denied = True
                assert denied
                observations["permission_denial_fails_closed"] = True
            finally:
                next_runtime.close()
            observations["second_runtime_context_closed"] = True
            observations["physical_revoke"] = store.revoke(ref, owner=OWNER)
            revoked = False
            try:
                store.restore(ref, owner=OWNER, platform="kmong", environment="mock", account=ACCOUNT)
            except Exception:
                revoked = True
            assert revoked
            observations["real_platform"] = "NOT_RUN"
            observations["product_runtime_modified"] = True
            print(json.dumps({"candidate": subprocess.check_output(["git", "rev-parse", "HEAD"],
                cwd=REPO, text=True).strip(), "verdict": "pass",
                "transport": "existing RemoteRuntime + local synthetic NeutralSite",
                "observations": observations}, ensure_ascii=True, indent=2))
    finally:
        site.stop()


if __name__ == "__main__":
    main()
