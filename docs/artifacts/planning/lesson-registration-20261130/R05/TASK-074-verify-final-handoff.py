"""Check TASK-074's final logical contract with offline, synthetic inputs."""

import json
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Facts:
    prior_send: str = "NOT_SENT"
    current_version: bool = True
    approval_equivalent: bool = False
    approval_valid: bool = True
    r04_status: str = "COMPLETED"
    readiness: str = "READY_FOR_APPROVAL"
    applied_count: int = 1
    exact_target: bool = True
    when: str = "TRUE"
    skip_preserves_approval: bool = False
    incident: str = "CLEAR"
    candidates_verified: bool = False
    separately_allowed: bool = False
    read_allowed: bool = True
    external_effect: str = "CONFIRMED"
    applied_basis_matches: bool = True


def evaluate(facts):
    """Return dispatch count, external finding and internal update permission."""
    if facts.prior_send != "NOT_SENT":
        outcome = facts.external_effect if facts.read_allowed and facts.exact_target else "UNKNOWN"
        patch = outcome in {"CONFIRMED", "PARTIAL"} and facts.applied_basis_matches
        return 0, outcome, patch
    if not facts.current_version and not facts.approval_equivalent:
        return 0, "STALE", False
    if facts.r04_status != "COMPLETED" or facts.readiness != "READY_FOR_APPROVAL":
        return 0, "HOLD_INPUT", False
    if not facts.approval_valid:
        return 0, "NEEDS_APPROVAL", False
    if facts.applied_count != 1 or not facts.exact_target:
        return 0, "HOLD_TARGET", False
    if facts.when == "FALSE" and facts.skip_preserves_approval:
        return 0, "SKIP_NO_EFFECT", False
    if facts.when != "TRUE":
        return 0, "REPREPARE", False
    if facts.incident == "UNKNOWN":
        return 0, "HOLD_REFERENCE", False
    if facts.incident == "OPEN" and not (
        facts.candidates_verified and facts.separately_allowed
    ):
        return 0, "HOLD_REFERENCE", False
    patch = facts.external_effect in {"CONFIRMED", "PARTIAL"} and facts.applied_basis_matches
    return 1, facts.external_effect, patch


def main():
    path = Path(__file__).with_name("TASK-074-execution-design-20261216.json")
    design = json.loads(path.read_text(encoding="utf-8"))
    contracts = {c["id"]: c for c in design["runtime_contracts"]}
    r04 = contracts["IF-R04-IN"]
    assert r04["version_fields"] == [
        "lesson_id", "latest_digest", "lesson_updated_at", "platform_id",
        "reference_version", "reference_digest", "rules_blob",
    ]
    assert r04["update_only_pins"] == ["target_url", "applied_digest"]
    r03_i2 = set(contracts["IF-R03-OUT"]["fields"])
    assert {"send_state", "send_evidence_refs", "masked_evidence_ref"} <= r03_i2
    r01_report = set(contracts["IF-R01-OUT"]["fields"])
    assert {"send_state", "effect_status", "observation_at", "applied_patch_proposal"} <= r01_report
    assert all(
        "session_handle" not in contract["fields"]
        for contract_id, contract in contracts.items() if contract_id != "IF-LOCAL-AUTH"
    )
    assert not any(
        edge["from"] == "VERIFY" and edge["to"] != "REPORT"
        for edge in design["state"]["edges"]
    )
    cases = design["logical_closeout_20261218"]["synthetic_cases"]
    assert len(cases) == len({case["id"] for case in cases})
    for case in cases:
        observed = evaluate(replace(Facts(), **case["inputs"]))
        expected = case["expected"]
        assert observed == (
            expected["sends"], expected["result"], expected["patch_allowed"]
        ), (case["id"], observed, expected)
    print(f"PASS: {len(cases)} final handoff cases; contract and state boundaries.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O. This check uses assertions.")
    main()
