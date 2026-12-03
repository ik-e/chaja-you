"""R03 host composition for the local Kmong MOCK Viewer and authentication."""

import os
from threading import RLock
from urllib.parse import urlsplit
from uuid import uuid4

from contracts.interfaces import PortFailure
from lesson_registration.app.errors import AppError
from lesson_registration.app.knowledge import Knowledge

from .registration_port import KmongRegistrationExecutor
from .runtime_binding import KmongSubmissionObserver, mock_runtime_binding


def _unavailable(*args):
    raise RuntimeError("the R05 work or evidence port is not configured")


class HostViewerRuntime:
    def __init__(self, host, runtime, profile_ref):
        self._host = host
        self._runtime = runtime
        self._profile_ref = profile_ref
        self._sessions = {}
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
                rid = str(uuid4())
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
        return {
            "outcome": "VERIFIED",
            "native_account_key": verified["connection"]["account_ref"],
            "identity_evidence_id": str(uuid4()),
            "session_usage": "USABLE",
            "permission": "NOT_APPLICABLE",
        }

    def close(self):
        self._runtime.close()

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
    runtime = HostViewerRuntime(host, RemoteRuntime([binding], None), profile_ref)
    return {
        "runtime": runtime,
        "executor": KmongRegistrationExecutor(_unavailable, _unavailable, runtime._runtime.clock.now,
                                               profile_ref=profile_ref),
        "observer": KmongSubmissionObserver(binding.driver, lambda *_: None, _unavailable),
    }
