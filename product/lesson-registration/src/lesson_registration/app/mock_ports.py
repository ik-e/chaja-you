"""Deterministic MOCK implementations of the ports R02, R05 and the result evaluator will provide.

For explicit MOCK deployments (local, SSH VM tests) so R03's PostgreSQL server runs end to end before the real
modules exist. They never contact an external platform, hold no credentials and are never a fallback for ACTUAL:
``pg_serve`` refuses any environment other than mock. Replace each one by injecting the real port.
"""
from uuid import uuid4

from .errors import AppError

# goal_key -> (platform, operation, information_required, description, prerequisites)
_GOALS = {
    "kmong.product": ("PL01", "REGISTER", True, "크몽에 새 서비스(상품)를 처음 등록 신청", ["외부 계정 연결", "인증"]),
    "soomgo.list": ("PL02", "REGISTER", False, "숨고에 서비스 설정을 처음 등록", ["외부 계정 연결", "인증"]),
    "soomgo.read": ("PL02", "READ", False, "숨고 서비스 상태를 조회", ["외부 계정 연결"]),
}
_TERMS = {"kind": "PLATFORM_TERMS", "policy_ref": "mock-terms-1", "scope_digest": "0" * 64}


class MockRegistry:
    """I1: a small fixed catalog; anything else is an unsupported target."""

    def resolve(self, platform_id, goal_key, operation):
        goal = _GOALS.get(goal_key)
        if goal is None or (goal[0], goal[1]) != (platform_id, operation):
            raise AppError("UNSUPPORTED_TARGET", "지원하지 않는 목표입니다.")
        return {"rule_ref": "mock-rule-" + goal_key, "information_required": goal[2]}

    def list_goals(self):
        """A16: the goals this registry supports (a stored list, no platform call)."""
        return [{"platform_id": p, "goal_key": key, "operation": op, "goal_description": text,
                 "rule_ref": "mock-rule-" + key, "prerequisites": needs}
                for key, (p, op, _info, text, needs) in sorted(_GOALS.items())]


class MockPreparer:
    """I2: an information goal needs ``platform.category``; everything else is ready."""

    def prepare(self, request):
        info = request["rule"]["information_required"]
        issues = []
        if info and "platform.category" not in request["answers"]:
            issues.append({"code": "FIELD_REQUIRED", "field_key": "platform.category",
                           "field_path": "/answers/platform.category", "blocking": True, "gate": "INFORMATION"})
        ready, read = not issues, request["intent"]["operation"] == "READ"
        return {"issues": issues, "answers_patch": None, "review": {
            "information_required": info, "scope_approval_required": not read, "ready": ready,
            "eligible": ready, "values": [], "effects": [], "shared_impact": [], "consents": [],
            "preview_kind": "EXPECTED", "rule_ref": request["rule"]["rule_ref"]}}


class MockRuntime:
    """I3: the human viewer is simulated. Verification reports the linked account the access expects."""

    def __init__(self, store):
        self.store = store

    def open(self, request):
        return {}

    def verify(self, request):
        key = None
        if request.get("expected_account_id"):
            with self.store.transaction() as conn:
                row = conn.execute("SELECT native_account_key FROM external_accounts WHERE external_account_id=%s",
                                   (request["expected_account_id"],)).fetchone()
            key = row["native_account_key"] if row else None
        return {"outcome": "VERIFIED", "native_account_key": key, "identity_evidence_id": str(uuid4()),
                "account_hint": "mo***", "session_usage": "USABLE", "permission": "GRANTED"}


class MockExecutor:
    """I4: pretends to submit once. Calls ``permit_check`` right before the (simulated) send, as R05 must."""

    def execute(self, request):
        check = request.get("permit_check")
        if check is not None:
            try:
                check()
            except AppError:
                return {"attempted": False, "outcome": "NOT_REACHED"}
        return {"attempted": True, "outcome": "RETURNED", "evidence_ref": "mock-" + request["attempt_id"]}


class MockEvaluator:
    """I5: proposes CONFIRMED for every effect a report says was attempted, UNKNOWN when it says nothing."""

    def evaluate(self, request):
        state = request["state"]
        outcome = (state.get("report") or {}).get("outcome")
        if "read_execution" in state:
            read = state["read_execution"]
            verdict = "CONFIRMED" if read["attempt"] == "ATTEMPTED" and read["outcome"] == "RETURNED" else (
                "NOT_REACHED" if read["attempt"] == "NOT_ATTEMPTED" else "UNKNOWN")
            return {"verdict": verdict, "read": read}
        effects = []
        for effect in state["effects"]:
            if effect["attempt"] == "ATTEMPTED" and outcome == "RETURNED":
                effects.append({"effect_id": effect["effect_id"], "verdict": "CONFIRMED",
                                "proof_refs": [str(uuid4())]})
            elif effect["attempt"] == "NOT_ATTEMPTED":
                effects.append({"effect_id": effect["effect_id"], "verdict": "NOT_ATTEMPTED",
                                "proof_refs": [str(uuid4())]})
            else:
                effects.append({"effect_id": effect["effect_id"], "verdict": "UNKNOWN", "proof_refs": [],
                                "reason_code": "NO_OBSERVATION"})
        verdicts = {e["verdict"] for e in effects}
        verdict = ("UNKNOWN" if "UNKNOWN" in verdicts else "CONFIRMED" if verdicts == {"CONFIRMED"} else
                   "NOT_REACHED" if verdicts == {"NOT_ATTEMPTED"} else "FAILED")
        return {"verdict": verdict, "effects": effects}
