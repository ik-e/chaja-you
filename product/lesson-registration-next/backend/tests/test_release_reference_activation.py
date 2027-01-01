"""Release maintenance appends only exact reviewed references; no real DB/network."""
from copy import deepcopy
from datetime import UTC, datetime

import pytest

from app.adapters.platform_seed import load_seeds
from app.adapters.platform_seed.release_references import (
    REVIEWED_RELEASE_PINS,
    append_reviewed_release_references,
    load_reviewed_release_seeds,
)
from app.ports.outcome import CommitOutcome
from app.ports.types import PlatformRow
from app.services.operations.digest import canonical_digest


class PendingStore:
    def __init__(self, rows, *, outcome=CommitOutcome.COMMITTED):
        self.rows = list(rows)
        self.staged = []
        self.locks = []
        self.commits = 0
        self.outcome = outcome
        self.platforms = self

    def __call__(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.staged.clear()

    def lock_scope(self, name):
        self.locks.append(name)

    def list_group(self, url):
        return [r for r in self.rows if r.homepage_url == url]

    def insert_reference_version(self, anchor, url, name, reference):
        assert len(self.locks) == 4
        siblings = self.list_group(url)
        assert anchor == min((r.id for r in siblings), default=0)
        row = make_row(100 + len(self.staged), name, url, reference)
        self.staged.append(row)
        return row

    def commit(self):
        self.commits += 1
        if self.outcome is CommitOutcome.COMMITTED:
            self.rows.extend(self.staged)
        return self.outcome


def make_row(row_id, name, url, reference):
    now = datetime.now(UTC)
    return PlatformRow(row_id, 1, name, False, url, deepcopy(reference), now, now)


def baseline():
    return [
        make_row(i, seed.name, seed.homepage_url, seed.reference)
        for i, seed in enumerate(load_seeds(), 1)
    ]


def test_release_pin_manifest_matches_exact_four_valid_references():
    from app.schemas.contract import CONTRACT

    seeds = load_reviewed_release_seeds()
    assert len(seeds) == 4
    for seed in seeds:
        CONTRACT.validate_component("DB_PlatformReference", seed.reference)
        assert (seed.reference["version"], canonical_digest(seed.reference)) == REVIEWED_RELEASE_PINS[seed.homepage_url]


def test_append_only_new_generations_idempotent_preserving_anchor_and_history():
    rows = baseline()
    prompie = next(r for r in rows if r.homepage_url == "https://prompie.com")
    rows[rows.index(prompie)] = make_row(
        prompie.id, prompie.name, prompie.homepage_url, {**prompie.reference, "version": 3}
    )
    db = PendingStore(rows)
    saved = deepcopy(rows)
    assert append_reviewed_release_references(db) == {
        "kmong": "unchanged", "hiphopplaya": "unchanged",
        "prompie": "inserted", "soomgo": "inserted",
    }
    assert db.rows[:len(saved)] == saved
    assert {r.homepage_url for r in db.rows[len(saved):]} == {"https://prompie.com", "https://soomgo.com"}
    assert all(not r.is_supported for r in db.rows)
    assert db.locks == sorted(db.locks) and db.commits == 1
    db.locks.clear()
    assert set(append_reviewed_release_references(db).values()) == {"unchanged"}
    assert db.rows[:len(saved)] == saved and db.commits == 1


@pytest.mark.parametrize("version", [6, 7])
def test_conflicting_or_higher_reference_blocks_before_any_insert(version):
    rows = baseline()
    seed = next(s for s in load_reviewed_release_seeds() if s.key == "soomgo")
    modified = deepcopy(seed.reference)
    modified["version"] = version
    modified["pages"][0]["page_url"] += "?unreviewed"
    rows.append(make_row(90, seed.name, seed.homepage_url, modified))
    db = PendingStore(rows)
    with pytest.raises(RuntimeError, match="reference generation"):
        append_reviewed_release_references(db)
    assert db.rows == rows and db.commits == 0 and db.staged == []


def test_uncertain_reference_commit_is_not_reported_as_activated():
    db = PendingStore(baseline(), outcome=CommitOutcome.UNKNOWN)
    with pytest.raises(RuntimeError, match="commit not confirmed"):
        append_reviewed_release_references(db)
    assert db.commits == 1
