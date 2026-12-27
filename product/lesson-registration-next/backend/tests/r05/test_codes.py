"""R05 closed vocabularies: executor actions match the Reference schema; every emitted reason_code is listed."""
import ast
import json
from pathlib import Path

from app.adapters.codes import (ATTEMPT_REASONS, EFFECT_CAPABLE_ACTIONS, PRESS_KEYS, ExecutorAction,
                                ReasonCode)

ADAPTERS = Path(__file__).resolve().parents[2] / "app" / "adapters"
OPENAPI = Path(__file__).resolve().parents[5] / "docs" / "design" / "api" / "openapi-v17.5.json"


def test_executor_actions_equal_reference_action_types():
    schema = json.loads(OPENAPI.read_text(encoding="utf-8"))["components"]["schemas"]["DB_Reference_action"]
    reference_types = {variant["properties"]["type"]["const"] for variant in schema["oneOf"]}
    assert {a.value for a in ExecutorAction} == reference_types        # no new action types for exception plans


def test_press_keys_are_single_keys_without_modifiers():
    assert all("+" not in k and k not in {"Control", "Meta", "Alt", "Shift"} for k in PRESS_KEYS)
    assert ExecutorAction.READ not in EFFECT_CAPABLE_ACTIONS and ExecutorAction.HOVER not in EFFECT_CAPABLE_ACTIONS


def _emitted_reason_literals() -> set[str]:
    """String literals passed as reason/reason_code (keyword or the stop() helper) anywhere in R05 adapters."""
    found = set()
    for path in ADAPTERS.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            for kw in node.keywords:
                if kw.arg in ("reason", "reason_code"):
                    def check_reason(value):
                        if isinstance(value, ast.IfExp):
                            check_reason(value.body)
                            check_reason(value.orelse)
                        elif isinstance(value, ast.BoolOp) and isinstance(value.op, ast.Or):
                            for branch in value.values:
                                check_reason(branch)
                        else:
                            assert isinstance(value, (ast.Constant, ast.Name, ast.Attribute)), f"dynamic reason in {path.name}:{node.lineno}"
                            if isinstance(value, ast.Constant) and isinstance(value.value, str):
                                found.add(value.value)
                    check_reason(kw.value)
            name = getattr(node.func, "id", None)
            if name == "stop" and node.args and isinstance(node.args[0], ast.Constant):
                found.add(node.args[0].value)
            if name == "AccessObservation" and len(node.args) >= 6 and isinstance(node.args[5], ast.Constant):
                if isinstance(node.args[5].value, str):
                    found.add(node.args[5].value)
    return found


def test_every_emitted_reason_is_in_the_closed_list():
    emitted = _emitted_reason_literals()
    listed = {c.value for c in ReasonCode}
    assert emitted, "scanner found no reasons; the scan itself is broken"
    assert emitted <= listed, f"unlisted reason codes: {sorted(emitted - listed)}"


def test_attempt_reason_groups_are_disjoint_and_listed():
    groups = list(ATTEMPT_REASONS.values())
    assert all(not (a & b) for i, a in enumerate(groups) for b in groups[i + 1:])
    assert ReasonCode.STRUCTURE_CHANGED in ATTEMPT_REASONS["not_reached"]


def test_public_write_diagnostics_match_port_and_closed_vocabulary():
    from app.ports.external import SAFE_WRITE_FAILURE_CODES, WriteFailureStage
    schema = json.loads(OPENAPI.read_text(encoding="utf-8"))["components"]["schemas"]["WriteResult"]
    diagnostic = schema["properties"]["execution_diagnostic"]["properties"]
    assert set(diagnostic["reason_code"]["enum"]) == SAFE_WRITE_FAILURE_CODES
    assert SAFE_WRITE_FAILURE_CODES <= {code.value for code in ReasonCode}
    assert set(diagnostic["stage"]["enum"]) == {stage.value for stage in WriteFailureStage}
