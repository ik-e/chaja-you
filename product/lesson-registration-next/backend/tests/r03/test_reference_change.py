"""Independent P3/P4 boundary tests. No browser, scheduler, model or production DB."""

import json
from pathlib import Path

import pytest

from app.ports.types import Purpose
from app.services.errors import Conflict, MutationUnknown, ServiceUnavailable, Unprocessable
from app.services.reference.change import Observation, ReferenceChangeService
from app.services.reference.service import ReferenceService
from tests.r03.fakes import InMemoryDatabase

HOME = "https://test.example"
PAGE = HOME + "/form"
OTHER = HOME + "/other"


def form(limit=20):
    return {
        "page_url": PAGE,
        "items": [
            {
                "locator": {"fixed": "css=#title"},
                "actions": [
                    {
                        "type": "INPUT",
                        "value_type": "string",
                        "constraints": [{"kind": "string_length", "value": {"max": limit}}],
                    }
                ],
            }
        ],
    }


def pages(limit=20):
    return [form(limit), {"page_url": OTHER, "items": []}]


def obs(limit=20, *, status="complete", observed=None, evidence=None):
    return Observation(
        status,
        pages(limit) if observed is None else observed,
        {PAGE: ("e-form",), OTHER: ("e-other",)} if evidence is None else evidence,
    )


@pytest.fixture
def db():
    d = InMemoryDatabase()
    d.platforms.seed("Platform", HOME, {"version": 1, "pages": pages()}, is_supported=True)
    return d


@pytest.fixture
def schema():
    path = (
        Path(__file__).resolve().parents[5]
        / "docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json"
    )
    return json.loads(path.read_text())


def basis(db):
    return ReferenceService(db).snapshot(1, Purpose.READ)[0]


def service(db, schema, verify=lambda *_: True):
    return ReferenceChangeService(db, schema, verify)


def test_complete_same_is_no_change(db, schema):
    r = service(db, schema).compare(basis(db), obs())
    assert r.status == "NO_CHANGE" and r.candidate is None and r.changed_pages == ()
    assert len(db.platforms.list_all()) == 1


def test_complete_changed_creates_candidate_only(db, schema):
    r = service(db, schema).compare(basis(db), obs(30))
    assert r.status == "CHANGED" and r.changed_pages == (PAGE,)
    assert r.candidate == {"version": 2, "pages": pages(30)}
    assert len(db.platforms.list_all()) == 1


@pytest.mark.parametrize(
    "status,expected", [("partial", "PARTIAL"), ("unknown", "UNKNOWN"), ("failed", "FAILED")]
)
def test_noncomplete_not_no_change(db, schema, status, expected):
    r = service(db, schema).compare(basis(db), obs(status=status))
    assert r.status == expected and r.candidate is None


@pytest.mark.parametrize(
    "observation",
    [
        obs(observed=[form()]),  # missing page
        obs(observed=pages() + [{"page_url": HOME + "/new", "items": []}]),
        obs(observed=[form(), form()]),
        obs(observed=[{"page_url": PAGE, "items": "bad"}, {"page_url": OTHER, "items": []}]),
        obs(evidence={PAGE: ("e-form",)}),
        obs(evidence={PAGE: ("",), OTHER: ("e-other",)}),
    ],
)
def test_incomplete_ambiguous_or_invalid_candidate_holds(db, schema, observation):
    result = service(db, schema).compare(basis(db), observation)
    assert result.status == "HOLD" and result.candidate is None


@pytest.mark.parametrize("verified", [False, None])
def test_independent_semantic_evidence_verifier_must_accept(db, schema, verified):
    s = service(db, schema, lambda *_: verified)
    assert s.compare(basis(db), obs(30)).status == "HOLD"
    with pytest.raises(Unprocessable):
        s.save(basis(db), obs(30))
    assert len(db.platforms.list_all()) == 1


def test_save_inserts_max_plus_one_and_preserves_old(db, schema):
    base = basis(db)
    db.platforms.seed("Other", "https://other.example", {"version": 99, "pages": pages()})
    current = service(db, schema).save(base, obs(30))
    assert (
        current.version == 2
        and current.platform_id == 1
        and current.reference["pages"] == pages(30)
    )
    rows = db.platforms.list_group(HOME)
    assert rows[0].reference == base.reference and rows[-1].is_supported is True
    assert db.lock_log[-2] == [("scope", "reference:" + HOME)]


def test_stale_basis_cannot_insert(db, schema):
    base = basis(db)
    db.platforms.seed("Platform", HOME, {"version": 2, "pages": pages(25)}, is_supported=True)
    with pytest.raises(Conflict):
        service(db, schema).save(base, obs(30))
    assert [r.reference["version"] for r in db.platforms.list_group(HOME)] == [1, 2]


def test_no_change_cannot_write(db, schema):
    with pytest.raises(Unprocessable):
        service(db, schema).save(basis(db), obs())
    assert len(db.platforms.list_all()) == 1


@pytest.mark.parametrize("mode", ["not_committed", "unknown_lost"])
def test_proven_failed_storage_preserves_previous_and_no_blind_retry(db, schema, mode):
    base = basis(db)
    db.commit_script = [mode]
    with pytest.raises(ServiceUnavailable):
        service(db, schema).save(base, obs(30))
    assert db.commits == 1 and basis(db) == base


def test_unknown_applied_reconciles_exact_version_without_retry(db, schema):
    base = basis(db)
    db.commit_script = ["unknown_applied"]
    actual = service(db, schema).save(base, obs(30))
    assert actual.version == 2 and db.commits == 1
    assert len(db.platforms.list_all()) == 2
    assert db.lock_log[-3:-1] == [[("scope", "reference:" + HOME)]] * 2


def test_unknown_with_unavailable_reread_remains_unknown(db, schema):
    base = basis(db)
    db.commit_script = ["unknown_applied"]
    db.fail_from_enter = db.enters + 2
    with pytest.raises(MutationUnknown):
        service(db, schema).save(base, obs(30))
    assert db.commits == 1


def test_reordered_pages_are_not_change(db, schema):
    assert (
        service(db, schema).compare(basis(db), obs(observed=list(reversed(pages())))).status
        == "NO_CHANGE"
    )


def test_forged_digest_or_version_cannot_be_used(db, schema):
    from dataclasses import replace

    base = basis(db)
    for forged in (replace(base, digest="forged"), replace(base, version=10)):
        assert service(db, schema).compare(forged, obs(30)).status == "HOLD"


def test_semantic_verifier_failure_fails_closed(db, schema):
    def broken(*_):
        raise RuntimeError("private error")

    s = service(db, schema, broken)
    assert s.compare(basis(db), obs(30)).status == "HOLD"
    with pytest.raises(Unprocessable):
        s.save(basis(db), obs(30))
    assert db.commits == 0


def test_verifier_cannot_mutate_candidate_or_basis(db, schema):
    def mutate(base, observation, candidate, changed):
        assert changed == (PAGE,)
        base.reference["pages"].clear()
        observation.pages.clear()
        candidate["pages"].clear()
        return True

    base = basis(db)
    snapshot = service(db, schema, mutate).save(base, obs(30))
    assert snapshot.reference["pages"] == pages(30) and base.reference["pages"] == pages()


def test_readback_failure_blocks_success_after_confirmed_commit(db, schema):
    base = basis(db)
    db.fail_from_enter = db.enters + 2
    with pytest.raises(MutationUnknown):
        service(db, schema).save(base, obs(30))
    assert db.commits == 1 and len(db.platforms.list_group(HOME)) == 2


def test_session_policy_is_not_modified_by_page_candidate(db, schema):
    policy = {
        "idle_timeout_seconds": None,
        "absolute_timeout_seconds": None,
        "maintenance_interval_seconds": None,
        "maintenance_action": None,
        "auth_check": None,
        "evidence": [],
        "automation_permission": "unknown",
    }
    db.platforms.seed("Platform", HOME, {"version": 2, "pages": pages(), "session_policy": policy})
    result = service(db, schema).save(basis(db), obs(30))
    assert result.version == 3 and result.reference["session_policy"] == policy
