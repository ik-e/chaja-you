"""Bridge the R03 MOCK authentication port to the scoped RemoteRuntime."""

from uuid import UUID

from contracts.interfaces import PortFailure


class KmongAuthRuntime:
    def __init__(self, runtime, resolve_auth_request, publish_viewer, record_identity, *, access_bindings=None):
        self._runtime = runtime
        self._resolve_auth_request = resolve_auth_request
        self._publish_viewer = publish_viewer
        self._record_identity = record_identity
        self._access_bindings = access_bindings

    def open(self, request):
        scope = request["scope"]
        if scope.get("purpose") != "WORK_GOAL":
            raise ValueError("expected a MOCK work-goal authentication scope")
        legacy = self._legacy(request, "open")
        opened = self._runtime.authenticate(legacy)
        self._publish_viewer(scope, opened["grant"])
        return {}

    def verify(self, request):
        if (request.get("platform_id"), request.get("environment")) != ("PL01", "MOCK"):
            raise ValueError("expected Kmong MOCK authentication")
        if not request.get("access_id") or type(request.get("generation")) is not int or request["generation"] < 1:
            raise ValueError("expected the current access generation")
        legacy = self._legacy(request, "finish")
        try:
            verified = self._runtime.authenticate(legacy)
        except PortFailure as error:
            blocked = error.error["code"] in ("AUTH_REQUIRED", "PERMISSION_DENIED", "CONNECTION_MISMATCH")
            return {"outcome": "BLOCKED" if blocked else "UNKNOWN", "session_usage": "UNUSABLE"}

        evidence_id = UUID(str(self._record_identity(request, verified["target"])))
        if self._access_bindings is not None:
            self._access_bindings.bind(request, legacy)
        return {
            "outcome": "VERIFIED",
            "native_account_key": verified["connection"]["account_ref"],
            "identity_evidence_id": str(evidence_id),
            "session_usage": "USABLE",
            # This port establishes identity only. R03 stores this as UNVERIFIED for REGISTER.
            "permission": "NOT_APPLICABLE",
        }

    def _legacy(self, request, action):
        legacy = self._resolve_auth_request(request, action)
        profile = legacy["profile_ref"]
        if (profile["platform"], profile["environment"]) != ("kmong", "mock"):
            raise ValueError("expected a Kmong MOCK runtime profile")
        if legacy["command"]["action"] != action:
            raise ValueError("authentication command does not match the requested action")
        return legacy
