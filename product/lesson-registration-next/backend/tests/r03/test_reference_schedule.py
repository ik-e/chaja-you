from dataclasses import replace
from datetime import UTC, datetime
from types import SimpleNamespace

from app.config import Settings, load_settings
from app.services.reference.schedule import next_reference_tick, run_reference_day
from tests.r03.fakes import InMemoryDatabase
from tests.r03.test_reference_change import HOME, pages


def test_s01_schedule_disabled_and_pinned_scope():
    db = InMemoryDatabase()
    reference = {"version": 1, "pages": pages()}
    db.platforms.seed("Platform", HOME, reference, is_supported=True)
    db.platforms.seed("Other", "https://other.invalid", {"version": 1, "pages": []})
    seen = []

    def inspect(base):
        seen.append(base)
        return {"status": "partial", "pages": [{"items": [{"evidence_ref": "ev:one"}]}]}

    services = SimpleNamespace(uow_factory=db, reference_inspection=inspect)
    s = Settings(external_execution_enabled=True, reference_public_pages=(pages()[0]["page_url"],))
    assert run_reference_day(services, s, "2026-12-27") == {"status": "disabled"}
    s = replace(s, reference_observation_enabled=True)
    assert run_reference_day(
        services, replace(s, reference_public_pages=("https://absent.invalid/",)), "2026-12-27"
    ) == {"status": "no_scope"}
    assert run_reference_day(services, s, "2026-12-27")["status"] == "UNKNOWN"
    assert len(seen) == 1 and seen[0].homepage_url == HOME
    assert run_reference_day(services, s, "2026-12-27") == {"status": "held"}
    assert len(seen) == 1 and len(db.platforms.list_all()) == 2
    assert run_reference_day(services, s, "2026-12-28")["status"] == "UNKNOWN"
    assert len(seen) == 2


def test_s01_schedule_settings_and_midnight():
    assert not load_settings({}).reference_observation_enabled
    settings = load_settings(
        {
            "REFERENCE_OBSERVATION_ENABLED": "true",
            "BROWSER_REFERENCE_PUBLIC_PAGES": "https://fixture.invalid/form",
        }
    )
    assert settings.reference_observation_enabled and settings.reference_public_pages == (
        "https://fixture.invalid/form",
    )
    assert next_reference_tick(datetime(2026, 12, 27, 0, tzinfo=UTC)) == datetime(
        2026, 12, 27, 15, tzinfo=UTC
    )
