from dataclasses import replace
from uuid import uuid4

from app.ports.types import LessonRow, OperationType
from app.services.scheduled_listing import next_s06_tick, run_scheduled_day
from tests.r03.test_external_read import URL, database_clock, setup
from tests.r03.support import NOW


POLICY = {"idle_timeout_seconds": None, "absolute_timeout_seconds": None,
          "maintenance_interval_seconds": 3600, "maintenance_action": "refresh-cookie",
          "auth_check": "account-menu-visible", "evidence": ["reference-evidence"],
          "automation_permission": "allowed"}


class Profiles:
    def __init__(self, retained):
        self.retained = retained

    def list_retained(self, account_id=None):
        return [row for row in self.retained if account_id is None or row[0] == account_id]

    def exists(self, account_id, platform_anchor):
        return any(row[:2] == (account_id, platform_anchor) for row in self.retained)


def eligible(harness, account):
    row = harness.db.accounts.get(account)
    assert harness.db.accounts.update_settings(account, {"background_access": True}, row.version)
    group, = harness.db.platforms.list_all()
    harness.db.platforms.insert_reference_version(group.id, group.homepage_url, group.name,
                                                   {"version": 2, "pages": [], "session_policy": POLICY})
    generation, = harness.db.operations.list_for_account(account, type=OperationType.REQUEST)[:1]
    harness.app.state.services.external_profiles = Profiles([(account, group.id, generation.id)])
    lesson_id = uuid4()
    assert harness.db.lessons.insert(LessonRow(lesson_id, 1, account, None, None, [
        {"platform_id": group.id, "url": URL, "record_id": 1, "content": {"lesson": {"title": "Applied"}}},
    ], [], NOW, NOW, None))
    return group.id


def test_s06_daily_runner_accepts_and_reads_only_linked_consented_profile():
    harness, _, _, account, browser = setup()
    platform = eligible(harness, account)

    results = run_scheduled_day(harness.app.state.services, True, "2026-12-23")

    assert results == [{"account_id": account, "platform_id": platform, "status": "ended"}]
    requests = harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": platform})
    assert len(requests) == 1
    assert len(browser.reads) == 1
    assert run_scheduled_day(harness.app.state.services, True, "2026-12-23") == [
        {"account_id": account, "platform_id": platform, "status": "existing"}]
    assert len(browser.reads) == 1


def test_s06_daily_runner_holds_when_consent_or_reference_policy_is_unknown():
    harness, _, _, account, browser = setup()
    platform = eligible(harness, account)
    row = harness.db.accounts.get(account)
    harness.db.accounts.update_settings(account, {"background_access": False}, row.version)

    assert run_scheduled_day(harness.app.state.services, True, "2026-12-23") == []
    assert not harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": platform})
    assert not browser.reads


def test_s06_next_tick_uses_0400_korea_local_and_returns_utc():
    from datetime import UTC, datetime

    assert next_s06_tick(datetime(2026, 12, 23, 18, 59, 59, tzinfo=UTC)) == datetime(
        2026, 12, 23, 19, 0, tzinfo=UTC)
    assert next_s06_tick(datetime(2026, 12, 23, 19, 0, tzinfo=UTC)) == datetime(
        2026, 12, 24, 19, 0, tzinfo=UTC)


def test_s06_scheduler_rejects_naive_clock():
    from datetime import datetime

    import pytest

    with pytest.raises(ValueError):
        next_s06_tick(datetime(2026, 12, 23, 19, 0))


def test_s06_daily_runner_holds_if_profile_generation_record_is_missing():
    harness, _, _, account, browser = setup()
    platform = eligible(harness, account)
    harness.app.state.services.external_profiles = Profiles([(account, platform, 999999)])

    assert run_scheduled_day(harness.app.state.services, True, "2026-12-23") == []
    assert not harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": platform})
    assert not browser.reads


def test_s06_daily_runner_holds_when_reference_automation_permission_is_unknown():
    harness, _, _, account, browser = setup()
    platform = eligible(harness, account)
    group = next(row for row in harness.db.platforms.list_all() if row.id == platform)
    harness.db.platforms.insert_reference_version(group.id, group.homepage_url, group.name,
        {"version": 3, "pages": [], "session_policy": {**POLICY, "automation_permission": "unknown"}})

    assert run_scheduled_day(harness.app.state.services, True, "2026-12-23") == []
    assert not harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": platform})
    assert not browser.reads


def test_s06_shared_profile_dispatches_linked_platform_not_storage_anchor():
    harness, _, _, account, browser = setup()
    platform = eligible(harness, account)
    services = harness.app.state.services
    generation=services.external_profiles.retained[0][2]
    class Shared(Profiles):
        def exists(self, account_id, platform_anchor):
            return any(a==account_id and p==0 for a,p,_ in self.retained)
    services.external_profiles=Shared([(account,0,generation),(account,platform,generation)])
    assert run_scheduled_day(services,True,"2026-12-23")==[{"account_id":account,"platform_id":platform,"status":"ended"}]
    assert len(browser.reads)==1
