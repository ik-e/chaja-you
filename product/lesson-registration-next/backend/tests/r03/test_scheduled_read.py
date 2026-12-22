from uuid import uuid4

import pytest

from app.ports.external import Tri
from app.ports.types import LessonRow, OperationType
from app.services.errors import Conflict, ServiceUnavailable, Unprocessable
from app.services.read_work import ReadWorkService
from tests.r03.test_external_read import URL, database_clock, setup
from tests.r03.support import NOW

POLICY = {"idle_timeout_seconds": None, "absolute_timeout_seconds": None,
          "maintenance_interval_seconds": 3600, "maintenance_action": "refresh-cookie",
          "auth_check": "account-menu-visible", "evidence": ["reference-evidence"],
          "automation_permission": "allowed"}


def _linked_lesson(harness, account):
    lesson_id = uuid4()
    row = LessonRow(lesson_id, 1, account, None, None, [
        {"platform_id": 1, "url": URL, "record_id": 1, "content": {"lesson": {"title": "Applied"}}},
    ], [], NOW, NOW, None)
    assert harness.db.lessons.insert(row)
    return lesson_id


def _allow_s06(harness, account):
    row = harness.db.accounts.get(account)
    harness.db.accounts.update_settings(account, {"background_access": True}, row.version)
    platform, = harness.db.platforms.list_all()
    harness.db.platforms.insert_reference_version(
        platform.id, platform.homepage_url, platform.name,
        {"version": 2, "pages": [], "session_policy": POLICY})


class _Profiles:
    def exists(self, account_id, platform_anchor):
        return True

    def release_work_resources(self, work_record_id):
        return Tri.YES


def test_s06_acceptance_uses_local_date_platform_occurrence_and_deduplicates():
    harness, _, _, account, _ = setup()
    _allow_s06(harness, account)
    harness.app.state.services.external_profiles = _Profiles()
    lesson_id = _linked_lesson(harness, account)
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")

    work_id, dispatch = service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])
    same_id, dispatch_again = service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])

    assert (same_id, dispatch, dispatch_again) == (work_id, True, False)
    request = harness.db.operations.get(work_id)
    assert request.action == "S06"
    assert request.data == {"local_date": "2026-12-23", "platform": 1,
                            "targets": [{"platform_id": 1, "lesson_id": str(lesson_id), "url": URL}],
                            "operation": "READ"}
    assert len(harness.db.operations.find_by_first_ref(work_id, OperationType.TASK, "EXTERNAL_WORK")) == 1
    service.run(account, work_id)
    from app.services.work_status import work_status
    result = work_status(harness.app.state.services, account, work_id)
    assert result["status"] == "ended"
    assert result["results"][0]["items"][0]["url"] == URL


def test_s06_acceptance_reconciles_unknown_commit_and_does_not_duplicate():
    harness, _, _, account, _ = setup()
    _allow_s06(harness, account)
    lesson_id = _linked_lesson(harness, account)
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")
    harness.db.commit_script = ["unknown_applied"]

    work_id, dispatch = service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])

    assert dispatch is False
    rows = harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": 1})
    assert [row.id for row in rows] == [work_id]


def test_s06_lost_acceptance_is_not_dispatched_and_reports_unavailable():
    harness, _, _, account, _ = setup()
    _allow_s06(harness, account)
    lesson_id = _linked_lesson(harness, account)
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")
    harness.db.commit_script = ["unknown_lost"]

    with pytest.raises(ServiceUnavailable):
        service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])
    assert not harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": 1})


def test_s06_acceptance_rechecks_consent_and_session_policy_before_admission():
    harness, _, _, account, _ = setup()
    lesson_id = _linked_lesson(harness, account)
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")
    with pytest.raises(Conflict):
        service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])
    assert not harness.db.operations.find_requests(account, "S06", {"local_date": "2026-12-23", "platform": 1})


def test_s06_worker_rechecks_withdrawn_consent_before_browser_read():
    harness, _, _, account, browser = setup()
    _allow_s06(harness, account)
    harness.app.state.services.external_profiles = _Profiles()
    lesson_id = _linked_lesson(harness, account)
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")
    work_id, dispatch = service.accept_scheduled(account, "2026-12-23", 1, [(1, lesson_id)])
    assert dispatch is True
    row = harness.db.accounts.get(account)
    harness.db.accounts.update_settings(account, {"background_access": False}, row.version)

    service.run(account, work_id)

    from app.services.work_status import work_status
    result = work_status(harness.app.state.services, account, work_id)
    assert result["results"][0]["items"] == []
    assert not browser.probes and not browser.reads


@pytest.mark.parametrize("local_date,platform_id,targets", [
    ("2026-02-30", 1, [(1, None)]), ("2026-12-23T00:00:00", 1, [(1, None)]),
    ("2026-12-23", True, [(True, None)]), ("2026-12-23", 1, [(2, None)]),
    ("2026-12-23", 1, []),
])
def test_s06_invalid_occurrence_scope_is_rejected(local_date, platform_id, targets):
    harness, _, _, account, _ = setup()
    service = ReadWorkService(harness.app.state.services, external_enabled=True, action="S06")
    with pytest.raises(Unprocessable):
        service.accept_scheduled(account, local_date, platform_id, targets)
