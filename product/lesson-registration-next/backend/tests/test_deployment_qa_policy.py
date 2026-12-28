from datetime import UTC, datetime
from copy import deepcopy

from app.adapters.platform_seed import load_seeds
from app.ports.types import PlatformRow, Purpose
from app.services.reference.service import DevelopmentQASupport, NoEvidenceSupport


def platform_row(seed, row_id=1):
    now = datetime.now(UTC)
    return PlatformRow(row_id, 1, seed.name, False, seed.homepage_url, deepcopy(seed.reference), now, now)


def test_development_policy_is_pinned_to_exact_seed_and_purpose_matrix():
    support = DevelopmentQASupport(NoEvidenceSupport(), {seed.homepage_url: seed.reference for seed in load_seeds()})
    seeds = {seed.key: seed for seed in load_seeds()}
    expected = {
        "kmong": {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "hiphopplaya": {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "prompie": {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE},
        "soomgo": {Purpose.READ, Purpose.IMPORT, Purpose.UPDATE},
        "hiphople": set(Purpose),
        "mule": set(),
    }
    for index, (name, purposes) in enumerate(expected.items(), 1):
        row = platform_row(seeds[name], index)
        assert support.qa_candidate(row)
        assert {p for p in Purpose if support.facts(index, row, p).availability == "supported"} == purposes

    changed = platform_row(seeds["kmong"], 99)
    changed.reference["version"] = changed.reference["version"] + 1
    assert support.facts(99, changed, Purpose.CREATE).availability == "unverified"


def test_reference_mismatch_never_inherits_development_qa_write_support():
    support = DevelopmentQASupport(NoEvidenceSupport(), {seed.homepage_url: seed.reference for seed in load_seeds()})
    seed = next(item for item in load_seeds() if item.key == "kmong")
    row = platform_row(seed)
    row.reference["pages"][0]["page_url"] += "?changed=1"
    assert support.facts(row.id, row, Purpose.CREATE).availability == "unverified"
