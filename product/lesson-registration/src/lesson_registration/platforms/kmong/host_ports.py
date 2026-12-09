"""R03 host composition for the local Kmong MOCK Viewer and authentication."""

import os
from threading import RLock
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from contracts.interfaces import PortFailure
from lesson_registration.app.errors import AppError
from lesson_registration.app.knowledge import Knowledge

from .registration_port import KmongRegistrationExecutor
from .profile import PROFILE_ID
from .runtime_binding import KmongSubmissionObserver, mock_runtime_binding


def _unavailable(*args):
    raise RuntimeError("the R05 work or evidence port is not configured")


def _viewer_router_factory(runtime):
    def make_router(*, allowed_origin, resolve_owner, authorize_access, resolve_access=None,
                    resolve_observer=None):
        """Mount with an async owner resolver and a synchronous access-owner check.

        The contract's ViewerGrant carries no access id (the server binds the grant to its access), so a screen presents
        only viewer_grant and generation. ``resolve_access(owner, viewer_grant, generation)`` then names the access;
        a grant that does carry an ``access_id`` is still accepted as before. Either way the access must belong to the
        resolved owner (``authorize_access``) before a viewer is attached."""
        from lesson_registration.remote.transport import viewer_router

        def attach_grant(grant, owner, sink):
            try:
                access_id = grant.get("access_id")
                generation = grant["generation"]
                if access_id is None and resolve_access is not None:
                    access_id = resolve_access(owner, grant["viewer_grant"], generation)
                access_id = str(UUID(access_id or ""))
                if generation < 1 or authorize_access(owner, access_id, generation) is not True:
                    raise ValueError()
                return runtime.attach_viewer(grant["viewer_grant"], access_id, generation, sink)
            except (AppError, TypeError, ValueError, AttributeError):
                raise ValueError("viewer attachment rejected") from None

        def attach_observer(owner, work_id, sink):
            if resolve_observer is None:
                raise ValueError("execution observer is unavailable")
            attempt = resolve_observer(owner, work_id)
            return runtime.attach_observer(attempt["access_id"], attempt["generation"],
                                           attempt["attempt_id"], sink)

        return viewer_router(runtime, allowed_origin=allowed_origin, resolve_owner=resolve_owner,
                             attach_grant=attach_grant,
                             attach_observer=attach_observer if resolve_observer is not None else None,
                             resolve_observer=resolve_observer)

    return make_router


class HostViewerRuntime:
    def __init__(self, host, runtime, profile_ref, *, mock_registration_account=None):
        self._host = host
        self._runtime = runtime
        self._profile_ref = profile_ref
        self._mock_registration_account = mock_registration_account
        self._sessions = {}
        self._attempts = {}
        self._lock = RLock()

    def open(self, request):
        if request["scope"].get("purpose") != "WORK_GOAL":
            raise ValueError("expected a work-goal authentication scope")
        # R03 issues the grant after OPEN. Browser creation waits for its consumption.
        return {}

    def attach_viewer(self, grant, access_id, generation, sink):
        access = self._host.consume_viewer_grant(grant, access_id, generation)
        scope = access["scope"]
        if (access["platform_id"], access["environment"], scope["purpose"]) != ("PL01", "MOCK", "WORK_GOAL"):
            raise AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")

        key = (access["access_id"], access["generation"])
        with self._lock:
            rid = self._sessions.get(key)
            if rid is None:
                # Stable only inside this R05 runtime contract; access_id is already an opaque scoped identifier.
                # It lets a restarted worker rehydrate the same isolated context without storing a second ID.
                rid = access["access_id"]
                if scope.get("work_id") is None or scope.get("goal_id") is None:
                    raise AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")
                opened = self._runtime.authenticate(self._command(rid, access_id, "open"))
            else:
                session = self._runtime.sessions.get(rid)
                if session is None or session.state != "human":
                    raise AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")
                opened = self._runtime.authenticate(self._command(rid, access_id, "refresh", session.generation))
            self._sessions[key] = rid
            # The legacy Runtime's internal capability never crosses the R05 boundary.
            return self._runtime.attach_viewer(opened["grant"]["viewer_grant"], access_id, sink)

    def verify(self, request):
        if (request.get("platform_id"), request.get("environment")) != ("PL01", "MOCK"):
            raise ValueError("expected Kmong MOCK authentication")
        key = (request["access_id"], request["generation"])
        with self._lock:
            session = self._runtime.sessions.get(self._sessions.get(key))
            if session is None:
                return {"outcome": "BLOCKED", "session_usage": "UNUSABLE"}
            try:
                verified = self._runtime.authenticate(
                    self._command(session.registration_id, key[0], "finish", session.generation)
                )
            except PortFailure:
                return {"outcome": "UNKNOWN", "session_usage": "UNUSABLE"}
        native_key = verified["connection"]["account_ref"]
        scope = request["scope"]
        expected_id = request.get("expected_account_id")
        grant_permission = (
            scope.get("purpose") == "WORK_GOAL"
            and scope.get("operation") == "REGISTER"
            and bool(expected_id and native_key)
            and (expected_id, native_key) == self._mock_registration_account
        )
        return {
            "outcome": "VERIFIED",
            "native_account_key": native_key,
            "identity_evidence_id": str(uuid4()),
            "session_usage": "USABLE",
            "permission": "GRANTED" if grant_permission else "NOT_APPLICABLE",
        }

    def close(self):
        self._runtime.close()

    def retain_state(self, request):
        """R03 calls only after the separate v2 retention consent has been validated."""
        if (request.get("platform_id"), request.get("environment")) != ("PL01", "MOCK"):
            raise AppError("PERMISSION_DENIED", "합성 크몽 인증만 보존할 수 있습니다.")
        access_id, generation = request["access_id"], request["generation"]
        key = (access_id, generation)
        with self._lock:
            rid = self._sessions.get(key)
            session = self._runtime.sessions.get(rid) if rid else None
            if (session is None or session.state != "verified" or session.owner_ref != access_id
                    or session.identity is None
                    or session.identity.get("external_account_ref") != request.get("account_ref")):
                raise AppError("AUTH_REQUIRED", "현재 인증된 합성 계정을 찾을 수 없습니다.")
            state_ref = self._runtime.retain_verified_session(
                rid, access_id, state_owner_ref=request["owner_id"], consent_ref=request["consent_ref"],
                consented=request["consented"], ttl_seconds=request["ttl_seconds"])
            self._sessions.pop(key, None)
            for attempt, entry in list(self._attempts.items()):
                if entry[:2] == key:
                    del self._attempts[attempt]
            return state_ref

    def revoke_state(self, request):
        access_id = request["runtime_owner_ref"]
        state_ref, owner_id = request["state_ref"], request["owner_id"]
        with self._lock:
            for key, rid in list(self._sessions.items()):
                if key[0] == access_id:
                    session = self._runtime.sessions.get(rid)
                    if session is not None:
                        self._runtime._close(session)
                        self._runtime.sessions.pop(rid, None)
                    del self._sessions[key]
                    for attempt, entry in list(self._attempts.items()):
                        if entry[:2] == key:
                            del self._attempts[attempt]
        return self._runtime.revoke_retained_state(state_ref, owner_id)

    def discard_session(self, access_id, generation):
        key = (access_id, generation)
        with self._lock:
            rid = self._sessions.get(key)
            session = self._runtime.sessions.get(rid) if rid else None
            if session is not None:
                self._runtime._close(session, require_disposal=True)
                self._runtime.sessions.pop(rid, None)
            self._sessions.pop(key, None)
            for attempt, entry in list(self._attempts.items()):
                if entry[:2] == key:
                    del self._attempts[attempt]

    def restore_for_work(self, request):
        """Verify saved MOCK identity in a fresh browser owned by the new work access."""
        account = request["account_ref"]
        if (request["expected_account_id"], account) != self._mock_registration_account:
            raise AppError("AUTH_REQUIRED", "선택한 합성 계정의 보존 인증을 사용할 수 없습니다.")
        access_id, generation = request["access_id"], request["generation"]
        profile_id = ".".join(self._profile_ref[name] for name in ("platform", "object_kind", "version"))
        with self._lock:
            try:
                verified = self._runtime.restore_retained_session(
                    access_id, access_id, request["owner_id"], profile_id, account, request["state_ref"],
                    permission_check=lambda identity, target: identity.get("external_account_ref") == account
                    and target.get("identity", {}).get("external_account_ref") == account)
            except PortFailure:
                raise AppError("AUTH_REQUIRED", "보존된 합성 인증을 복원하지 못했습니다.") from None
            self._sessions[(access_id, generation)] = access_id
        return {"outcome": "VERIFIED", "native_account_key": verified["connection"]["account_ref"],
                "identity_evidence_id": str(uuid4()), "session_usage": "USABLE", "permission": "GRANTED"}

    def _restore_retained(self, access_id, generation):
        binding = self._host.retained_auth_binding(access_id, generation, effect=True)
        if (binding["platform_id"], binding["environment"]) != ("PL01", "MOCK"):
            raise AppError("PERMISSION_DENIED", "합성 크몽 인증 범위가 아닙니다.")
        verified = self._runtime.restore_retained_session(
            access_id, access_id, binding["owner_id"], self._profile_ref["platform"] + "."
            + self._profile_ref["object_kind"] + "." + self._profile_ref["version"],
            binding["account_ref"], binding["state_ref"], permission_check=lambda identity, target: (
                identity.get("external_account_ref") == binding["account_ref"]
                and target.get("identity", {}).get("external_account_ref") == binding["account_ref"]
                and self._host.verify_retained_auth_permission(access_id, generation).get("permitted") is True))
        if verified["connection"]["account_ref"] != binding["account_ref"]:
            raise AppError("ACCOUNT_MISMATCH", "보존된 인증 계정이 달라졌습니다.")
        self._sessions[(access_id, generation)] = access_id
        return self._runtime.sessions[access_id]

    def bind_verified_attempt(self, access_id, generation, attempt_id, make_context):
        with self._lock:
            key = (access_id, generation)
            rid = self._sessions.get(key)
            session = self._runtime.sessions.get(rid) if rid else None
            if session is None:
                session = self._restore_retained(access_id, generation)
            if (session is None or session.state != "verified" or session.owner_ref != access_id
                    or session.identity is None or session.connection_ref is None
                    or attempt_id in self._attempts):
                raise AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")
            verified = {
                "registration_id": session.registration_id,
                "owner_ref": session.owner_ref,
                "target": dict(session.identity),
                "connection": {
                    "connection_ref": session.connection_ref,
                    "verified_generation": session.generation,
                    "account_ref": session.identity["external_account_ref"],
                },
            }
            context = make_context(session.scoped_page, verified)
            self._attempts[attempt_id] = (access_id, generation, context)
            return context

    def observe_context(self, access_id, generation, attempt_id):
        with self._lock:
            entry = self._attempts.get(attempt_id)
            if entry is None or entry[:2] != (access_id, generation):
                return None
            rid = self._sessions.get((access_id, generation))
            session = self._runtime.sessions.get(rid) if rid else None
            context = entry[2]
            if session is None or session.state != "verified" or session.scoped_page is not context.page:
                return None
            return context

    def attach_observer(self, access_id, generation, attempt_id, sink):
        """Expose frames only for an attempt already bound to this verified MOCK context."""
        with self._lock:
            entry = self._attempts.get(attempt_id)
            key = (access_id, generation)
            rid = self._sessions.get(key)
            session = self._runtime.sessions.get(rid) if rid else None
            if (entry is None or entry[:2] != key or session is None or session.state != "verified"
                    or session.identity is None or session.identity.get("environment") != "mock"
                    or entry[2].page is not session.scoped_page):
                raise AppError("AUTH_REQUIRED", "실행 화면을 사용할 수 없습니다.")
            # An encrypted restore opens another Runtime generation under the same DB access.
            return self._runtime.attach_observer(rid, session.generation, sink)

    def _command(self, rid, owner, action, generation=None):
        command = {"action": action, "expected_revision": 1}
        if generation is not None:
            command["generation"] = generation
        return {"registration_id": rid, "owner_ref": owner, "profile_ref": self._profile_ref, "command": command}


def build(host):
    """Build R05 ports for a configured loopback MOCK. Host calls run only during requests."""
    from lesson_registration.remote import RemoteRuntime

    origin = os.environ["LR_R05_KMONG_MOCK_ORIGIN"]
    parsed = urlsplit(origin)
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1" or not parsed.port or origin != f"http://127.0.0.1:{parsed.port}":
        raise ValueError("expected a loopback Kmong MOCK origin")
    profile_ref = Knowledge().resolve("kmong")["profile"]["ref"]
    binding = mock_runtime_binding(origin, lambda _: _unavailable)
    expected_id = os.environ.get("LR_R05_KMONG_MOCK_ALLOWED_ACCOUNT_ID")
    native_key = os.environ.get("LR_R05_KMONG_MOCK_ALLOWED_NATIVE_KEY")
    allowed_account = (expected_id, native_key) if expected_id and native_key else None
    runtime = HostViewerRuntime(host, RemoteRuntime([binding], None, auth_state_store=host), profile_ref,
                                mock_registration_account=allowed_account)

    def record_observation(request, readback):
        access = request["access"]
        receipt = readback.goal_observation or {}
        submitted = readback.verdict == "confirmed"
        return host.record_observation(access["access_id"], access["generation"], request["attempt_id"], {
            "source_revision": PROFILE_ID,
            "fact": {"field_key": "obs.submission", "path": "/submission",
                     "value": "SUBMITTED" if submitted else "NOT_SUBMITTED"},
            "facts": {
                "readback": readback.verdict,
                "product_id": readback.product_id,
                "observed_title": readback.observed_title,
                "receipt_state": receipt.get("observed_state"),
                "receipt_ref": receipt.get("external_ref"),
                "asset_digests": receipt.get("asset_digests"),
            },
        })

    return {
        "runtime": runtime,
        "viewer_router": _viewer_router_factory(runtime),
        "executor": KmongRegistrationExecutor(
            runtime.bind_verified_attempt, _unavailable, runtime._runtime.clock.now,
            profile_ref=profile_ref, read_attempt_asset=host.read_approved_asset,
        ),
        "observer": KmongSubmissionObserver(binding.driver, runtime.observe_context, record_observation),
    }
