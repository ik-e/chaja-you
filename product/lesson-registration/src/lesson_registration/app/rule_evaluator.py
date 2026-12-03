"""R03's result judgement (I5) from an independent observation. CANDIDATE: the observation port needs R05's ACK.

The executor's own report is never proof that something happened. A goal is CONFIRMED only when a separate,
read-only observation names the exact product and shows the required fact with evidence. Everything else stays
unknown, never a guessed failure: one reading that does not show the submission does not prove it never happened
(a delayed effect is possible), so absence alone is UNKNOWN. A success is the submission being received (Kmong:
``obs.submission = SUBMITTED``), which is not approval, review or publication.

Observation port (R05 provides, read-only, no mutation):
  observer.observe({"environment", "platform_id", "goal_key", "operation", "attempt_id", "access", "expected"})
      -> {"query_outcome": "RETURNED"|"BLOCKED"|"ERROR"|"UNKNOWN"|"NOT_REACHED",
          "native_target": {"kind", "native_object_key", "identity_namespace"?} | None,
          "facts": [{"field_key": "obs.*", "path", "verdict": "PRESENT"|"ABSENT", "value", "anchor_ref": uuid,
                     "source": {...}}],
          "evidence_refs": [uuid]}
The evaluator only proposes; PgResult recomputes the goal verdict and is the only writer.
"""
from uuid import UUID

from .store.pg_result import derive_verdict

SUBMISSION = "obs.submission"


def _is_uuid(value):
    try:
        UUID(str(value))
        return True
    except (ValueError, TypeError, AttributeError):
        return False


def _unknown(effect, reason, verdict="UNKNOWN"):
    return {"effect_id": effect["effect_id"], "verdict": verdict, "proof_refs": [], "reason_code": reason}


class RuleEvaluator:
    def __init__(self, observer):
        self.observer = observer

    def evaluate(self, request):
        state = request["state"]
        if "read_execution" in state:
            return self._read(state)
        effects = state["effects"]
        not_attempted = [e for e in effects if e["attempt"] == "NOT_ATTEMPTED"]
        if not_attempted and len(not_attempted) == len(effects):
            proofs = request.get("attempt_records") or []
            if not proofs:  # nothing recorded the non-attempt: that is not a "never sent"
                return self._all(effects, "NO_ATTEMPT_RECORD")
            return {"verdict": "NOT_REACHED", "effects": [
                {"effect_id": e["effect_id"], "verdict": "NOT_ATTEMPTED", "proof_refs": list(proofs)}
                for e in effects]}
        if len(effects) != 1:  # one observation cannot speak for several effects
            return self._all(effects, "PER_EFFECT_OBSERVATION_REQUIRED")
        return self._submission(request, effects[0])

    # ---- reads: the executor's own query record is the evidence ----
    @staticmethod
    def _read(state):
        read = state["read_execution"]
        verdict = ("CONFIRMED" if (read["attempt"], read["outcome"]) == ("ATTEMPTED", "RETURNED") else
                   "NOT_REACHED" if (read["attempt"], read["outcome"]) == ("NOT_ATTEMPTED", "NOT_REACHED") else
                   "UNKNOWN")
        return {"verdict": verdict, "read": read}

    # ---- a mutation: only an independent observation decides ----
    @staticmethod
    def _all(effects, reason):
        return {"verdict": "UNKNOWN", "effects": [_unknown(e, reason) for e in effects]}

    def _submission(self, request, effect):
        frozen, intent, state = request["frozen"], request["intent"], request["state"]
        try:
            seen = self.observer.observe({
                "environment": "MOCK", "platform_id": intent["platform_id"], "goal_key": intent["goal_key"],
                "operation": intent["operation"], "attempt_id": state.get("claim_id"),
                "access": state.get("access"),  # the access the goal ran with: {access_id, generation} or None
                "expected": {"prepared_values": frozen.get("prepared_values")}})
        except Exception:  # a failing observation never turns into a failure or a success
            return self._all([effect], "OBSERVATION_UNAVAILABLE")
        if not isinstance(seen, dict) or seen.get("query_outcome") != "RETURNED":
            return self._all([effect], "OBSERVATION_UNAVAILABLE")
        evidence = [r for r in seen.get("evidence_refs") or [] if _is_uuid(r)]
        facts = [f for f in seen.get("facts") or [] if isinstance(f, dict) and _is_uuid(f.get("anchor_ref"))]
        if not evidence or not facts:
            return self._all([effect], "EVIDENCE_INSUFFICIENT")
        native = seen.get("native_target")
        if not isinstance(native, dict) or not native.get("native_object_key"):
            return self._all([effect], "TARGET_NOT_IDENTIFIED")  # a product that cannot be named is not this one
        submitted = next((f for f in facts if f["field_key"] == SUBMISSION and f["verdict"] == "PRESENT"), None)
        if submitted is None or submitted.get("value") == "NOT_SUBMITTED":
            return self._all([effect], "NOT_OBSERVED")  # one reading without it proves nothing about a later effect
        if submitted.get("value") != "SUBMITTED":  # withdrawn or an unexpected state: disputed, not decided
            return {"verdict": "UNKNOWN", "effects": [_unknown(effect, "SUBMISSION_STATE_DISPUTED", "DISPUTED")]}
        expected = (frozen.get("prepared_values") or {}).get("title")
        title = next((f.get("value") for f in facts if f["field_key"] == "obs.title" and f["verdict"] == "PRESENT"),
                     None)
        if expected is not None and title is not None and title != expected:
            return {"verdict": "UNKNOWN", "effects": [_unknown(effect, "VALUE_MISMATCH", "DISPUTED")]}
        applied = [f for f in facts if f["verdict"] == "PRESENT"]
        return {"verdict": derive_verdict(["CONFIRMED"]), "effects": [
            {"effect_id": effect["effect_id"], "verdict": "CONFIRMED", "proof_refs": evidence}],
            "applied": [{"effect_id": effect["effect_id"], "native_target": native, "facts": applied}]}
