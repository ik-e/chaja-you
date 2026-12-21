"""Port contract rules shared with R05 adapters (TASK-076 ports draft v0.1)."""
import ast
import sys
import typing
from pathlib import Path

import pytest

from app.ports.outcome import CommitOutcome, WriteResult

PORTS_DIR = Path(__file__).resolve().parents[2] / "app" / "ports"


# --- 3-valued write outcome (R05 agreement 2026-12-21) ---

def test_committed_result_carries_value():
    r = WriteResult.committed(7)
    assert r.outcome is CommitOutcome.COMMITTED and r.value == 7


@pytest.mark.parametrize("factory", [WriteResult.not_committed, WriteResult.unknown])
def test_non_committed_results_never_carry_value(factory):
    r = factory()
    assert r.value is None
    with pytest.raises(ValueError):
        WriteResult(outcome=r.outcome, value=1)


def test_unknown_is_not_treated_as_failure():
    assert WriteResult.unknown().outcome is not CommitOutcome.NOT_COMMITTED
    assert not WriteResult.unknown().is_committed
    assert WriteResult.committed(None).is_committed


# --- boundary: ports are pure interfaces ---

def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(a.name.split(".")[0] if not a.name.startswith("app.") else a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module if node.module.startswith("app.") else node.module.split(".")[0])
    return names


@pytest.mark.parametrize("path", sorted(PORTS_DIR.glob("*.py")), ids=lambda p: p.name)
def test_ports_depend_only_on_stdlib_and_ports(path):
    for name in _imports(path):
        if name.startswith("app."):
            assert name.startswith("app.ports"), f"{path.name} imports {name}"
        else:
            assert name in sys.stdlib_module_names or name == "__future__", f"{path.name} imports {name}"


# --- protocol surface R05 implements ---

EXPECTED = {
    "app.ports.uow": ["UnitOfWork", "UnitOfWorkFactory"],
    "app.ports.repositories": ["AccountRepository", "LessonRepository", "PlatformRepository", "OperationRepository"],
    "app.ports.google_proof": ["GoogleProofVerifier"],
    "app.ports.storage": ["ObjectStorage"],
    "app.ports.model_provider": ["ModelProvider"],
    "app.ports.external": ["ExternalAccessProbe", "ExternalCommands", "RemoteViewer", "ProfileStore"],
}


@pytest.mark.parametrize("module,names", EXPECTED.items())
def test_expected_protocols_exist(module, names):
    mod = __import__(module, fromlist=names)
    for name in names:
        cls = getattr(mod, name)
        assert getattr(cls, "_is_protocol", False), f"{module}.{name} is not a Protocol"
        assert getattr(cls, "_is_runtime_protocol", False), f"{module}.{name} is not runtime_checkable"


def test_google_proof_sub_present_only_when_valid():
    from app.ports.google_proof import GoogleProofResult, ProofStatus

    assert GoogleProofResult(ProofStatus.VALID, "sub-1").sub == "sub-1"
    with pytest.raises(ValueError):
        GoogleProofResult(ProofStatus.VALID)
    with pytest.raises(ValueError):
        GoogleProofResult(ProofStatus.INVALID, "sub-1")


def test_targets_are_closed_union_without_arbitrary_url():
    from app.ports import types as t

    kinds = {c.__name__ for c in typing.get_args(t.Target)}
    assert kinds == {"PlatformList", "LinkedDetail", "ExternalDetail", "CreateTarget"}
    assert "url" not in t.PlatformList.__dataclass_fields__
    assert "url" not in t.CreateTarget.__dataclass_fields__
