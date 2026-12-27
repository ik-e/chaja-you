from copy import deepcopy
from datetime import timedelta

import pytest
from app.ai.reference_mapping import ma_profile, propose_mapping
from app.ai.runtime import AIRuntime
from app.ports.model_provider import ModelResult, ModelStatus
from tests.r03.support import NOW

BASE = {
    "reference": {"row_ref": "reference:1", "version": 1, "digest": "a" * 64},
    "scoped_base": [
        {"ref": "base-1", "label": "Title", "role": "textbox", "control_type": "input"}
    ],
    "observed_projection": [
        {"ref": "observed-1", "label": "Title", "role": "textbox", "control_type": "input"}
    ],
    "target_candidates": [
        {
            "target_ref": "title",
            "before": "base-1",
            "observed": "observed-1",
            "proposed": "candidate-1",
            "evidence_ids": ["ev1"],
            "change_type": "locator",
        }
    ],
    "scope": "edit-form",
    "evidence_ids": ["ev1"],
    "change_type_allowlist": ["locator"],
}
OUT = {
    "mapping_status": "candidate",
    "target_ref": "title",
    "before": "base-1",
    "observed": "observed-1",
    "proposed": "candidate-1",
    "evidence_ids": ["ev1"],
    "uncertainty_reason": None,
    "concise_rationale": "Same control semantics",
}


@pytest.mark.parametrize(
    "mode,expected",
    [
        ("code_resolved", "not_needed"),
        ("valid", "verified_candidate"),
        ("wrong_target", "hold"),
        ("forged_candidate", "hold"),
        ("wrong_evidence", "hold"),
        ("uncertain", "hold"),
        ("verify_failed", "hold"),
        ("verify_error", "hold"),
        ("consent_missing", "hold"),
    ],
)
def test_ma_is_code_gated_and_returns_only_original_candidate(mode, expected):
    calls = []
    answer = deepcopy(OUT)
    if mode == "wrong_target":
        answer["target_ref"] = "other"
    if mode == "forged_candidate":
        answer["proposed"] = "invented"
    if mode == "wrong_evidence":
        answer["evidence_ids"] = ["forged"]
    if mode == "uncertain":
        answer["uncertainty_reason"] = "ambiguous"

    class Provider:
        def generate(self, request):
            calls.append(request)
            return ModelResult(ModelStatus.OK, answer, 1, 1)

    runtime = AIRuntime(
        Provider(),
        {"ma-v1": ma_profile(20000, 1000)},
        lambda: NOW,
        transfer_authorized=lambda _: mode != "consent_missing",
    )

    def verify(candidate, payload):
        if mode == "verify_error":
            raise RuntimeError("fixture")
        return (
            mode != "verify_failed"
            and candidate == BASE["target_candidates"][0]
            and payload == BASE
        )

    actual = propose_mapping(
        runtime,
        invocation_id="ma1",
        account_id=1,
        deadline=NOW + timedelta(seconds=30),
        payload=deepcopy(BASE),
        code_unresolved=mode != "code_resolved",
        verify=verify,
    )
    assert actual.status == expected
    assert len(calls) == (0 if mode in ("code_resolved", "consent_missing") else 1)
    assert actual.candidate == (
        BASE["target_candidates"][0] if expected == "verified_candidate" else None
    )


def test_ma_p4_bridge_never_saves_without_independent_reference_verification():
    import json
    from pathlib import Path

    from app.ai.reference_mapping import MappingProposal, save_verified_mapping
    from app.services.errors import Unprocessable
    from app.services.reference.change import ReferenceChangeService
    from tests.r03.fakes import InMemoryDatabase
    from tests.r03.test_reference_change import HOME, basis, obs, pages

    db = InMemoryDatabase()
    db.platforms.seed("Platform", HOME, {"version": 1, "pages": pages()}, is_supported=True)
    schema = json.loads(
        (
            Path(__file__).resolve().parents[5]
            / "docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json"
        ).read_text()
    )
    base = basis(db)
    candidate = deepcopy(BASE["target_candidates"][0])
    proposal = MappingProposal(
        "verified_candidate",
        candidate,
        {"row_ref": f"reference:{base.row_id}", "version": base.version, "digest": base.digest},
    )
    rejected = ReferenceChangeService(db, schema, lambda *_: False)
    assert (
        save_verified_mapping(MappingProposal("hold"), base, rejected, lambda *_: obs(30)) is None
    )
    stale = MappingProposal(
        "verified_candidate",
        candidate,
        {"row_ref": f"reference:{base.row_id}", "version": base.version, "digest": "b" * 64},
    )
    assert (
        save_verified_mapping(
            stale, base, rejected, lambda *_: pytest.fail("stale basis normalization")
        )
        is None
    )
    with pytest.raises(Unprocessable):
        save_verified_mapping(proposal, base, rejected, lambda *_: obs(30))
    assert len(db.platforms.list_all()) == 1
    verified = ReferenceChangeService(db, schema, lambda *_: True)
    result = save_verified_mapping(proposal, base, verified, lambda *_: obs(30))
    assert result.version == 2 and len(db.platforms.list_all()) == 2


@pytest.mark.parametrize(
    "mode,expected,calls",
    [
        ("partial", "PARTIAL", 0),
        ("resolved", "CHANGED", 0),
        ("same", "NO_CHANGE", 0),
        ("ma", "CHANGED", 1),
        ("stale", "HOLD", 0),
        ("no_consent", "HOLD", 0),
        ("unverified", "HOLD", 1),
    ],
)
def test_s01_code_first_ma_only_on_full_unresolved_scope(mode, expected, calls):
    import json
    from pathlib import Path

    from app.services.reference.change import ReferenceChangeService
    from app.services.reference.observation import Assessment, run_reference_observation
    from tests.r03.fakes import InMemoryDatabase
    from tests.r03.test_reference_change import HOME, basis, obs, pages

    db = InMemoryDatabase()
    db.platforms.seed("Platform", HOME, {"version": 1, "pages": pages()}, is_supported=True)
    schema = json.loads(
        (
            Path(__file__).resolve().parents[5]
            / "docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json"
        ).read_text()
    )
    base = basis(db)
    payload = deepcopy(BASE)
    payload["reference"] = {
        "row_ref": f"reference:{base.row_id}",
        "version": base.version,
        "digest": base.digest if mode != "stale" else "b" * 64,
    }
    service = ReferenceChangeService(db, schema, lambda *_: True)
    provider_calls = []

    class Provider:
        def generate(self, request):
            provider_calls.append(request)
            return ModelResult(ModelStatus.OK, OUT, 1, 1)

    runtime = AIRuntime(
        Provider(),
        {"ma-v1": ma_profile(20000, 1000)},
        lambda: NOW,
        transfer_authorized=lambda _: mode != "no_consent",
    )

    def observe(_):
        if mode in ("resolved", "same"):
            return Assessment("complete", "resolved", obs(30 if mode == "resolved" else 20))
        return Assessment(
            "partial" if mode == "partial" else "complete", "unresolved", ma_payload=payload
        )

    result = run_reference_observation(
        base,
        observe,
        service,
        runtime=runtime,
        invocation_id="s01-run",
        account_id=1,
        deadline=NOW + timedelta(seconds=30),
        verify_mapping=lambda *_: mode != "unverified",
        normalize_mapping=lambda *_: obs(30),
    )
    assert result.status == expected and len(provider_calls) == calls
    assert len(db.platforms.list_all()) == (2 if expected == "CHANGED" else 1)


def test_s01_internal_run_records_partial_and_never_repeats_occurrence():
    from types import SimpleNamespace

    from app.ports.types import OperationType
    from app.services.reference.observation import ReferenceRunResult, run_s01
    from tests.r03.fakes import InMemoryDatabase
    from tests.r03.test_reference_change import HOME, basis, pages

    db = InMemoryDatabase()
    db.platforms.seed("Platform", HOME, {"version": 1, "pages": pages()}, is_supported=True)
    base = basis(db)
    calls = []
    services = SimpleNamespace(uow_factory=db)

    def observe(b):
        calls.append(b)
        return ReferenceRunResult("PARTIAL", evidence_refs=("ev:structural",))

    r = run_s01(services, "20261227", "manual", (base,), observe)
    assert r["status"] == "UNKNOWN" and calls == [base]
    tasks = db.operations.find_by_first_ref(
        r["run_record_id"], OperationType.TASK, "OBSERVE_REFERENCE"
    )
    assert len(tasks) == 1
    end = db.operations.find_by_first_ref(tasks[0].id, OperationType.END)[0]
    assert end.data["result"] == {
        "coverage": "partial",
        "result_code": "PARTIAL",
        "evidence_refs": ["ev:structural"],
    }
    assert run_s01(services, "20261227", "manual", (base,), observe) == {
        "status": "held"
    } and calls == [base]
    db.commit_script = ["unknown_applied"]
    assert run_s01(services, "20261227", "manual", (base,), observe) == {
        "status": "held"
    } and calls == [base]
    assert len(db.platforms.list_all()) == 1
