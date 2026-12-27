"""Reference P1/P2/getSupport (INTERNAL-CONTRACT-RESOLUTION §1, §8; SEQUENCE-CONTRACT-CLOSURE P01/W01)."""
import pytest

from app.ports.types import Purpose
from app.services.errors import NotFound, ServiceUnavailable
from app.services.operations.digest import canonical_digest
from app.services.reference.service import (
    NoEvidenceSupport, ReferenceMissing, ReferenceService, SupportFacts,
)
from tests.r03.fakes import InMemoryDatabase, RepositoryUnavailable
from tests.r03.support import Harness, conforms

KMONG = "https://kmong.com"
TALENT = "https://taling.me"


def ref(version):
    return {"version": version, "pages": [{"page_url": f"{KMONG}/p{version}", "items": []}]}


@pytest.fixture
def db():
    d = InMemoryDatabase()
    d.platforms.seed("크몽", KMONG, None)          # id 1: null-reference anchor
    d.platforms.seed("크몽", KMONG, ref(1))        # id 2
    d.platforms.seed("탈잉", TALENT, ref(1))       # id 3
    d.platforms.seed("크몽 v2", KMONG, ref(2))     # id 4: current generation
    return d


class ReadOnly(NoEvidenceSupport):
    def facts(self, anchor, row, purpose, target=None):
        if purpose is Purpose.READ:
            return SupportFacts("supported", None)
        return super().facts(anchor, row, purpose, target)


# ---------------- anchors / generations ----------------

def test_anchor_is_minimum_row_id_including_null_reference(db):
    groups = ReferenceService(db).groups()
    assert [(g.anchor_id, g.current.id if g.current else None) for g in groups] == [(1, 4), (3, 3)]


def test_anchor_does_not_move_when_reference_first_appears():
    d = InMemoryDatabase()
    d.platforms.seed("A", KMONG, None)
    before = ReferenceService(d).groups()[0].anchor_id
    d.platforms.seed("A", KMONG, ref(1))
    assert ReferenceService(d).groups()[0].anchor_id == before == 1


def test_group_without_reference_has_no_generation():
    d = InMemoryDatabase()
    d.platforms.seed("A", KMONG, None)
    assert ReferenceService(d).groups()[0].current is None


def test_historical_row_ids_resolve_to_anchor(db):
    svc = ReferenceService(db)
    assert [svc.anchor_of(i) for i in (1, 2, 3, 4)] == [1, 1, 3, 1]
    with pytest.raises(NotFound):
        svc.anchor_of(99)


# ---------------- P01 list ----------------

def test_list_defaults_every_operation_to_unverified(db):
    platforms = ReferenceService(db).list_platforms()
    assert platforms == [
        {"platform_id": 1, "name": "크몽 v2", "operations": dict.fromkeys(["CREATE", "READ", "UPDATE", "DELETE", "IMPORT"], "unverified")},
        {"platform_id": 3, "name": "탈잉", "operations": dict.fromkeys(["CREATE", "READ", "UPDATE", "DELETE", "IMPORT"], "unverified")},
    ]


def test_list_uses_support_policy_per_operation_independently(db):
    ops = ReferenceService(db, ReadOnly()).list_platforms()[0]["operations"]
    assert ops == {"CREATE": "unverified", "READ": "supported", "UPDATE": "unverified", "DELETE": "unverified",
                   "IMPORT": "unverified"}


def test_group_without_generation_is_unverified_even_with_policy():
    d = InMemoryDatabase()
    d.platforms.seed("A", KMONG, None)
    assert set(ReferenceService(d, ReadOnly()).list_platforms()[0]["operations"].values()) == {"unverified"}


def test_list_storage_failure_is_unavailable(db):
    db.fail_on_enter = RepositoryUnavailable()
    with pytest.raises(ServiceUnavailable):
        ReferenceService(db).list_platforms()


# ---------------- P2 snapshot + support ----------------

def test_snapshot_pins_current_generation_with_digest_and_support(db):
    snap, support = ReferenceService(db, ReadOnly()).snapshot(1, Purpose.READ)
    assert (snap.platform_id, snap.row_id, snap.version) == (1, 4, 2)
    assert snap.digest == canonical_digest(ref(2)) and snap.reference == ref(2)
    assert support == SupportFacts("supported", None)


def test_snapshot_without_evidence_is_unverified(db):
    _, support = ReferenceService(db).snapshot(3, Purpose.CREATE)
    assert support.availability == "unverified" and support.reason_code == "support_evidence_missing"


def test_snapshot_requires_anchor_id(db):
    with pytest.raises(NotFound):
        ReferenceService(db).snapshot(4, Purpose.READ)   # generation row id is internal, not a public platform_id


def test_snapshot_without_reference_blocks_use():
    d = InMemoryDatabase()
    d.platforms.seed("A", KMONG, None)
    with pytest.raises(ReferenceMissing):
        ReferenceService(d).snapshot(1, Purpose.READ)


# ---------------- P01 HTTP ----------------

def test_p01_http_requires_session_and_conforms():
    h = Harness()
    h.db.platforms.seed("크몽", KMONG, ref(1))
    assert h.client.get("/platforms").status_code == 401
    client, _, _ = h.sign_in()
    r = client.get("/platforms")
    assert r.status_code == 200
    conforms("P01", r)
    assert r.json()["data"][0]["platform_id"] == 1


def test_p01_http_storage_failure_is_503():
    h = Harness()
    client, _, _ = h.sign_in()
    h.db.enters = 0
    h.db.fail_from_enter = 2  # 1 auth read, 2 platform read
    r = client.get("/platforms")
    assert (r.status_code, r.json()["code"]) == (503, "UNAVAILABLE")
    conforms("P01", r)


def test_reviewed_purpose_requires_platform_flag_and_exact_reference():
    from dataclasses import replace
    from app.services.reference.service import ReviewedPurposeSupport
    from tests.r03.fakes import InMemoryDatabase
    d=InMemoryDatabase();d.platforms.seed("A",KMONG,ref(10))
    row=ReferenceService(d).groups()[0].current
    policy=ReviewedPurposeSupport({(KMONG,10,canonical_digest(ref(10))):frozenset({Purpose.READ})})
    assert policy.facts(1,replace(row,is_supported=False),Purpose.READ).availability=="unverified"
    enabled=replace(row,is_supported=True)
    assert policy.facts(1,enabled,Purpose.READ).availability=="supported"
    assert policy.facts(1,enabled,Purpose.CREATE).availability=="unverified"
    assert policy.facts(1,replace(enabled,reference=ref(11)),Purpose.READ).availability=="unverified"
    assert policy.facts(1,replace(enabled,reference={"version":10,"pages":[]}),Purpose.READ).availability=="unverified"
