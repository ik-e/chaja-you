from datetime import timedelta
from uuid import uuid4

import pytest

from app.ports.storage import ObjectFacts
from app.ports.outcome import WriteResult
from app.ports.types import LessonRow, OperationType
from app.services import file_cleanup
from app.services.errors import Conflict
from app.services.lesson.files import FileService
from app.services.lesson.service import LessonService
from app.services.file_cleanup import sweep_file_objects
from app.services.operations.writer import OperationWriter
from tests.r03.fakes import FakeStorage
from tests.r03.support import NOW, Harness

BASE = "https://materials.test"


def storage_with_old_final(account_id):
    storage = FakeStorage()
    file_id = uuid4()
    facts = ObjectFacts("final-v1", 7, "sha256-fixture", "image/png", NOW - timedelta(hours=2))
    storage.final[(account_id, file_id)] = (b"fixture", facts)
    return storage, file_id


def test_s03_deletes_expired_unreferenced_final_and_records_end():
    storage = FakeStorage()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    h.app.state.services.storage = storage

    assert sweep_file_objects(h.app.state.services, 3600) == (1, 0)
    assert (account_id, file_id) not in storage.final
    request, = h.db.operations.find_requests(account_id, "S03", {"resource_id": str(file_id)})
    task, = h.db.operations.find_by_first_ref(request.id, OperationType.TASK, "CLEANUP_RESOURCES")
    end, = h.db.operations.find_by_first_ref(task.id, OperationType.END)
    assert end.data["outcome"] == "SUCCESS" and end.data["result"]["released"] is True


def test_s03_retains_final_referenced_by_retired_lesson_snapshot():
    storage = FakeStorage()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    h.app.state.services.storage = storage
    lesson_id = uuid4()
    h.db.state.lessons[lesson_id] = LessonRow(
        id=lesson_id, version=2, account_id=account_id, draft=None, latest=None, applied=None,
        materials=[{"url": f"{BASE}/materials/{file_id}", "targets": []}],
        created_at=NOW - timedelta(days=2), updated_at=NOW - timedelta(days=1), retired_at=NOW - timedelta(hours=1),
    )

    assert sweep_file_objects(h.app.state.services, 3600) == (0, 1)
    assert (account_id, file_id) in storage.final
    assert h.db.operations.find_requests(account_id, "S03", {"resource_id": str(file_id)}) == []


def test_s03_retains_final_pinned_by_unexpired_preparation():
    storage = FakeStorage()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    h.app.state.services.storage = storage

    with h.db() as uow:
        writer = OperationWriter(uow.operations)
        request = writer.request(account_id, "W01", {"request_id": "prep-1", "input": {}})
        writer.response(request, {"http_status": 200, "result": {
            "expires_at": (NOW + timedelta(minutes=20)).isoformat(), "targets": [
                {"lesson_id": str(uuid4()), "material_files": [{"file_id": str(file_id), "sha256": "sha256-fixture"}]}
            ]
        }})
        uow.commit()
    assert sweep_file_objects(h.app.state.services, 3600) == (0, 1)
    assert (account_id, file_id) in storage.final


def test_s03_retains_final_pinned_by_w03_with_unknown_terminal_effect(monkeypatch):
    storage = FakeStorage()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    h.app.state.services.storage = storage

    with h.db() as uow:
        writer = OperationWriter(uow.operations)
        work_id = writer.request(account_id, "W03", {
            "request_id": "unknown-write", "operation": "CREATE", "targets": [{
                "materials": [{"file_id": str(file_id), "sha256": "sha256-fixture"}]
            }],
        })
        uow.commit()

    monkeypatch.setattr(file_cleanup, "accepted", lambda uow, owner, ref: (uow.operations.get(ref), uow.operations.get(ref)))
    monkeypatch.setattr(file_cleanup, "terminal", lambda uow, request, representative: {
        "results": [{"external_effect": "unknown"}],
    })
    assert sweep_file_objects(h.app.state.services, 3600) == (0, 1)
    assert (account_id, file_id) in storage.final


@pytest.mark.parametrize("mutation", ["create", "save"])
def test_s03_cleanup_fence_blocks_new_lesson_material_attachment(mutation):
    class AttachDuringDelete(FakeStorage):
        attach_blocked = False

        def delete_final(self, account_id, file_id):
            services = h.app.state.services
            lessons = LessonService(services, FileService(services, h.app.state.settings))
            materials = [{"url": f"{BASE}/materials/{file_id}", "targets": ["/draft/lesson"]}]
            try:
                if mutation == "create":
                    lessons.create(account_id, "attach-create", "draft", {"lesson": {"title": "candidate"}}, materials)
                else:
                    lessons.save(account_id, "attach-save", lesson_id, "draft",
                                  {"lesson": {"title": "candidate"}}, materials)
            except Conflict:
                self.attach_blocked = True
            else:
                self.attach_blocked = False
            return super().delete_final(account_id, file_id)

    storage = AttachDuringDelete()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    file_id = uuid4()
    facts = ObjectFacts("final-v1", 7, "sha256-fixture", "image/png", NOW - timedelta(hours=2))
    storage.final[(account_id, file_id)] = (b"fixture", facts)
    if mutation == "save":
        lesson_id = uuid4()
        h.db.state.lessons[lesson_id] = LessonRow(
            id=lesson_id, version=1, account_id=account_id, draft=None,
            latest={"lesson": {"title": "existing"}}, applied=None, materials=[],
            created_at=NOW - timedelta(days=1), updated_at=NOW - timedelta(days=1), retired_at=None,
        )

    assert sweep_file_objects(h.app.state.services, 3600) == (1, 0)
    assert storage.attach_blocked is True
    assert (account_id, file_id) not in storage.final
    assert not any(str(file_id) in repr(row.materials) for row in h.db.state.lessons.values())


def test_s03_unknown_delete_is_held_then_retried_idempotently():
    class LoseFirstDelete(FakeStorage):
        lose_once = True

        def delete_final(self, account_id, file_id):
            if self.lose_once:
                self.lose_once = False
                return WriteResult.unknown()
            return super().delete_final(account_id, file_id)

    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=LoseFirstDelete())
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    retry_storage = LoseFirstDelete()
    retry_storage.final = storage.final
    h.app.state.services.storage = retry_storage

    assert sweep_file_objects(h.app.state.services, 3600) == (0, 1)
    assert (account_id, file_id) in retry_storage.final
    assert sweep_file_objects(h.app.state.services, 3600) == (1, 0)
    assert (account_id, file_id) not in retry_storage.final
    requests = h.db.operations.find_requests(account_id, "S03", {"resource_id": str(file_id)})
    assert len(requests) == 2


def test_s03_retries_unfinished_durable_obligation_after_restart():
    storage = FakeStorage()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    storage, file_id = storage_with_old_final(account_id)
    h.app.state.services.storage = storage

    with h.db() as uow:
        writer = OperationWriter(uow.operations)
        request = writer.request(account_id, "S03", {
            "resource": "final", "resource_id": str(file_id), "reason": "unreferenced_final",
        })
        task = writer.task(account_id, "CLEANUP_RESOURCES", (request,), {
            "resource": "final", "resource_id": str(file_id), "reason": "unreferenced_final",
        })
        uow.commit()

    assert sweep_file_objects(h.app.state.services, 3600) == (1, 0)
    assert (account_id, file_id) not in storage.final
    assert len(h.db.operations.find_requests(account_id, "S03", {"resource_id": str(file_id)})) == 1
    assert len(h.db.operations.find_by_first_ref(task, OperationType.END)) == 1


@pytest.mark.parametrize("attached", [True, False])
def test_staging_cleanup_is_independent_from_final_object(attached):
    class ExpiredStaging(FakeStorage):
        def list_expired_staging(self, older_than):
            return list(self.staging)

    storage = ExpiredStaging()
    h = Harness(env={"MATERIALS_BASE_URL": BASE}, storage=storage)
    _, _, account_id = h.sign_in()
    file_id = uuid4()
    key = (account_id, file_id)
    facts = ObjectFacts("final-v1", 7, "sha256-fixture", "image/png", NOW - timedelta(hours=2))
    storage.staging[key] = (b"fixture", facts)
    storage.final[key] = (b"fixture", facts)
    lesson_id = uuid4()
    materials = [{"url": f"{BASE}/materials/{file_id}", "targets": ["/latest/lesson"]}]
    if attached:
        h.db.state.lessons[lesson_id] = LessonRow(
            id=lesson_id, version=1, account_id=account_id, draft=None,
            latest={"lesson": {"title": "before"}}, applied=None, materials=materials,
            created_at=NOW - timedelta(days=1), updated_at=NOW - timedelta(days=1), retired_at=None,
        )
    result = sweep_file_objects(h.app.state.services, 3600)
    assert key not in storage.staging
    if attached:
        assert result == (1, 1)
        assert key in storage.final
        lessons = LessonService(h.app.state.services, FileService(h.app.state.services, h.app.state.settings))
        lessons.save(account_id, "edit-after-staging-cleanup", lesson_id, "latest",
                     {"lesson": {"title": "after"}}, materials)
        assert h.db.state.lessons[lesson_id].latest["lesson"]["title"] == "after"
        assert h.db.state.lessons[lesson_id].materials == materials
    else:
        assert result == (2, 0)
        assert key not in storage.final
        with h.db() as uow:
            assert file_cleanup.cleanup_fenced(uow, account_id, file_id)
