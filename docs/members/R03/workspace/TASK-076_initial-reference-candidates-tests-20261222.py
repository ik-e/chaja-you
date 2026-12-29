"""R03 integration check for the six initial platform Reference candidates (excluding Taling).

Read-only against the repository's own candidate files; no browser, scheduler, model, external platform or
production DB. It checks only what the agreed contracts already define: the pinned V12 value schema, safe payload
and safe business URLs, canonical digest, unique page_url, and the first-load policy (version 1, unsupported).
It does NOT decide how a Reference projects to per-purpose support, and it does not prove any page works.
"""
import json
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest
from app.services.reference.change import ReferenceChangeService
from app.services.reference.service import ReferenceService, group_platforms
from tests.r03.fakes import InMemoryDatabase

ROOT = Path(__file__).resolve().parents[5]
CANDIDATES = ROOT / ("docs/artifacts/planning/lesson-registration-20261130/R01/design-integration-20261208/"
                     "db-integration-20261212/reference-v05-six-platform-review/v06.3-condition-review")
SCHEMA = ROOT / "docs/members/R01/workspace/api-design-20261216/db-v12-candidate/json-values.schema.json"
PLATFORMS = ("kmong", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople")


def candidate(name):
    return json.loads((CANDIDATES / f"{name}.candidate.json").read_text(encoding="utf-8"))


def home(pages):
    parts = urlsplit(pages[0]["page_url"])
    return f"{parts.scheme}://{parts.netloc}"


@pytest.fixture(scope="module")
def checker():
    return ReferenceChangeService(InMemoryDatabase(), json.loads(SCHEMA.read_text(encoding="utf-8")),
                                  lambda *_: True)


@pytest.mark.parametrize("name", PLATFORMS)
def test_candidate_passes_pinned_value_schema_safety_and_digest(name, checker):
    pages = candidate(name)
    reference = {"version": 1, "pages": pages}
    assert checker._valid(reference)
    digest = canonical_digest(reference)          # internal form is bare hex; the "sha256:" prefix is added on the wire
    assert len(digest) == 64 and set(digest) <= set("0123456789abcdef")
    assert checker._by_url(pages) is not None            # page_url unique
    assert all(urlsplit(p["page_url"]).scheme == "https" for p in pages)   # R05 exception-plan gate is https only


@pytest.mark.parametrize("name", PLATFORMS)
def test_first_load_is_version_one_unsupported_and_support_stays_unverified(name):
    pages = candidate(name)
    homepage = home(pages)
    db = InMemoryDatabase()
    row = db.platforms.insert_reference_version(1, homepage, name, {"version": 1, "pages": pages})
    assert row is not None and row.is_supported is False
    assert db.platforms.insert_reference_version(row.id, homepage, name, {"version": 1, "pages": pages}) is None

    groups = group_platforms(db.platforms.list_all())
    assert len(groups) == 1 and groups[0].anchor_id == row.id and groups[0].current.id == row.id

    snapshot, facts = ReferenceService(db).snapshot(row.id, Purpose.READ)
    assert snapshot.version == 1 and snapshot.digest == canonical_digest({"version": 1, "pages": pages})
    # Support projection from Reference to purpose is still undecided; never inferred.
    assert facts.availability == "unverified"


def test_six_groups_stay_separate_and_anchor_is_stable_when_loaded_together():
    db = InMemoryDatabase()
    homes = {}
    for name in PLATFORMS:
        pages = candidate(name)
        homes[name] = home(pages)
        assert db.platforms.insert_reference_version(1, homes[name], name, {"version": 1, "pages": pages})
    assert len(set(homes.values())) == 6, "candidate homepages must not collide"
    groups = group_platforms(db.platforms.list_all())
    assert len(groups) == 6 and all(g.current is not None for g in groups)
    assert len({g.anchor_id for g in groups}) == 6
