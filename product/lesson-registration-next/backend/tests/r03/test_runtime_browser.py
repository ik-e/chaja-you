"""R03 composition of the R05 read-only browser adapter (create_runtime_app)."""
import pytest

from app.adapters.platform_seed import load_read_roles, seed_all
from app.runtime_browser import StoredReadProfiles, consent_opener
from tests.r03.fakes import InMemoryDatabase


def _account(db, background_access):
    with db.uow() as uow:
        row = uow.accounts.create("sub-1")
        if background_access is not None:
            row = uow.accounts.update_settings(row.id, {"background_access": background_access}, row.version)
        assert uow.commit().value == "committed"
    return row.id


def test_profiles_follow_the_stored_references_without_a_restart():
    db = InMemoryDatabase()
    profiles = StoredReadProfiles(db.uow, load_read_roles())
    assert dict(profiles) == {}
    seed_all(db.uow)
    assert len(profiles) == 4
    assert {p.origin for p in profiles.values()} == {
        "https://kmong.com", "https://soomgo.com", "https://prompie.com", "https://hiphopplaya.com"
    }
    assert {p.anchor for p in profiles.values()} == set(profiles)
    assert profiles.get(999) is None


@pytest.mark.parametrize("background_access,expected", [(True, "persistent"), (False, "temporary"), (None, "temporary")])
def test_profile_is_kept_only_with_background_access_consent(background_access, expected):
    """SESSION-LIFECYCLE: a retained profile needs explicit consent; otherwise a temporary profile."""
    db = InMemoryDatabase()
    account_id = _account(db, background_access)
    used = []
    opener = consent_opener(db.uow, persistent=lambda *a: used.append("persistent") or "ctx",
                            temporary=lambda *a: used.append("temporary") or "ctx")
    assert opener(None, account_id, 1, None, frozenset()) == "ctx"
    assert used == [expected]


def test_unknown_or_retired_account_never_gets_the_retained_profile():
    db = InMemoryDatabase()
    account_id = _account(db, True)
    with db.uow() as uow:
        row = uow.accounts.get(account_id)
        uow.accounts.retire(account_id, row.version)
        assert uow.commit().value == "committed"
    used = []
    opener = consent_opener(db.uow, persistent=lambda *a: used.append("persistent"),
                            temporary=lambda *a: used.append("temporary"))
    opener(None, account_id, 1, None, frozenset())
    opener(None, 12345, 1, None, frozenset())
    assert used == ["temporary", "temporary"]
