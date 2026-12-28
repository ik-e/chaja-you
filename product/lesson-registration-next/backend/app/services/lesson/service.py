"""Lesson module L1–L7 (MODULE-INTERFACES-V04, SERVICE-API-DETAILED 레슨, transaction policy v0.1).

Every mutation runs under the account lock, rechecks the account is active, and commits with its Operations
REQUEST/RESPONSE (mutation evidence = canonical digests, never raw content). Unknown commits are reread
by lesson UUID (L01) or request_id (others).
Observations (L02/L03) come from owned, exact W02 READ goal END records.
"""
from dataclasses import replace
from typing import Any
from uuid import UUID, uuid4

from app.observability.service_metrics import domain
from app.ports.types import LessonRow
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import Conflict, NotFound, ServiceUnavailable, Unprocessable
from app.services.file_cleanup import cleanup_fenced
from app.services.identity.service import IdentityService
from app.services.lesson.files import FileService
from app.services.lesson.materials import (
    MaterialError, merge_snapshot_materials, remove_snapshot_pointers, validate_material_targets, youtube_reference, media_reference, restore_imported_material_purposes,
)
from app.services.lesson.observations import lesson_observations
from app.services.operations.conflicts import ensure_no_active_effect
from app.services.operations.digest import canonical_digest
from app.services.operations.writer import OperationWriter
from app.services.transaction import Lock, run_read, run_transaction

Json = dict[str, Any]
_ONLY_DRAFT = "레슨에 다른 저장본이 없어 초안만 삭제할 수 없습니다. 레슨 삭제를 이용해 주세요."


def _row_view(row: LessonRow) -> Json:
    return {"draft": row.draft, "latest": row.latest, "applied": row.applied}


def _title(row: LessonRow) -> str | None:
    candidates = [row.latest, row.draft, *((a.get("content") for a in row.applied) if row.applied else ())]
    for content in candidates:
        title = ((content or {}).get("lesson") or {}).get("title")
        if isinstance(title, str):
            return title
    return None


def _snapshots(row: LessonRow) -> list[str]:
    return [name for name, value in (("draft", row.draft), ("latest", row.latest), ("applied", row.applied)) if value]


def _validate_public_links(content: Json) -> None:
    """Do not accept credential-bearing or non-public URL shapes into typed public links."""
    from app.services.operations.safety import is_safe_business_url
    links=(content.get("profile") or {}).get("public_links",[])
    if not isinstance(links,list):
        raise Unprocessable("공개 링크 형식이 올바르지 않습니다.")
    for link in links:
        url=link.get("url") if isinstance(link,dict) else None
        if not isinstance(url,str) or not url.startswith("https://") or not is_safe_business_url(url):
            raise Unprocessable("공개 링크는 로그인이나 인증정보를 포함하지 않는 HTTPS 주소여야 합니다.")


def _validated(materials: list[Json], row_view: Json) -> None:
    try:
        validate_material_targets(materials, row_view)
    except MaterialError as exc:
        raise Unprocessable("자료 연결 위치가 올바르지 않습니다.") from exc


def _merged(existing: list[Json], requested: list[Json], snapshot: str) -> list[Json]:
    try:
        return merge_snapshot_materials(existing, requested, snapshot)
    except MaterialError as exc:
        raise Unprocessable("자료는 저장하는 저장본에만 연결할 수 있고 URL이 중복될 수 없습니다.") from exc


class LessonService:
    def __init__(self, services: Services, files: FileService):
        self._s = services
        self._files = files

    def _finalize_new(self, account_id: int, requested: list[Json], attached: set[str]) -> list[Lock]:
        """FILE-01: verify/promote internal materials not yet attached (storage I/O, outside any transaction).
        Returns the file locks the save transaction must hold (account -> file order applied by run_transaction)."""
        locks = []
        for material in requested:
            file_id = self._files.internal_file_id(material["url"])
            if file_id is None:
                if "original_filename" in material:
                    raise Unprocessable("Original filename is available only for uploaded files.")
                if material.get("purpose") is not None and not (material["purpose"] == "intro_video" and (youtube_reference(material["url"]) or (material["url"] in attached and media_reference(material["url"], "video") == material["url"]))):
                    raise Unprocessable("Invalid material source for purpose.")
                continue
            if material["url"] not in attached:
                self._files.finalize(account_id, file_id)
            if material.get("purpose") is not None:
                facts = self._files._call(self._files._storage().stat_final, account_id, file_id)
                formats = {"video/mp4"} if material["purpose"] == "intro_video" else {"image/jpeg", "image/png", "image/gif", "image/webp"}
                if facts is None or facts.media_type not in formats:
                    raise Unprocessable("Invalid media type for purpose.")
            locks.append(Lock.file(account_id, file_id))
        return locks

    @staticmethod
    def _guard_cleanup_fences(uow: UnitOfWork, account_id: int, file_locks: list[Lock]) -> None:
        """Recheck S03's durable fence while holding the same owner/file locks as cleanup admission.

        Storage promotion happens before this transaction. If S03 admitted deletion in the gap,
        attaching that object here could commit a lesson reference just before the delete completes.
        """
        for lock in file_locks:
            if lock.kind == "file" and cleanup_fenced(uow, account_id, lock.key[1]):
                raise Conflict("자료 정리 중인 파일은 연결할 수 없습니다. 다시 업로드해 주세요.")

    # ---------- reads (L02/L03) ----------
    @domain("lesson", "list_lessons")
    def list_lessons(self, account_id: int) -> list[Json]:
        def read(uow: UnitOfWork) -> list[Json]:
            rows = list(uow.lessons.list_active(account_id))
            rows.sort(key=lambda r: (r.created_at, str(r.id)))
            observations = lesson_observations(uow, account_id, rows, summary=True)
            return [{"lesson_id": str(r.id), "title": _title(r), "snapshots": _snapshots(r),
                     "observations": observations.get(r.id, [])} for r in rows]

        return run_read(self._s.uow_factory, read)

    @domain("lesson", "get")
    def get(self, account_id: int, lesson_id: UUID) -> Json:
        def read(uow: UnitOfWork) -> Json:
            row = self._owned_active(uow, account_id, lesson_id)
            applied = [{"platform_id": a["platform_id"], "url": a["url"], "content": a["content"]}
                       for a in row.applied] if row.applied else None
            observations = lesson_observations(uow, account_id, [row], summary=False)
            return {"lesson_id": str(row.id), "draft": row.draft, "latest": row.latest, "applied": applied,
                    "materials": restore_imported_material_purposes(row, uow.operations.get), "observations": observations.get(row.id, [])}

        return run_read(self._s.uow_factory, read)

    # ---------- L01 ----------
    @domain("lesson", "create")
    def create(self, account_id: int, request_id: str, snapshot: str, content: Json, materials: list[Json]) -> UUID:
        _validate_public_links(content)
        lesson_id, now = uuid4(), self._s.clock()
        merged = _merged([], materials, snapshot)
        view = {"draft": content if snapshot == "draft" else None,
                "latest": content if snapshot == "latest" else None, "applied": None}
        _validated(merged, view)
        file_locks = self._finalize_new(account_id, materials, attached=set())

        def work(uow: UnitOfWork) -> UUID:
            IdentityService._active(uow, account_id)
            self._guard_cleanup_fences(uow, account_id, file_locks)
            row = LessonRow(id=lesson_id, version=1, account_id=account_id, draft=view["draft"], latest=view["latest"],
                            applied=None, materials=merged, created_at=now, updated_at=now, retired_at=None)
            if not uow.lessons.insert(row):
                raise ServiceUnavailable()
            writer = OperationWriter(uow.operations)
            req = writer.request(account_id, "L01", {"request_id": request_id, "input": {"snapshot_type": snapshot}})
            writer.response(req, {"http_status": 201, "result": {
                "lesson_id": str(lesson_id), "mutation": "confirmed", "snapshot": snapshot,
                "content_digest": canonical_digest(content), "materials_digest": canonical_digest(merged)}})
            return lesson_id

        return run_transaction(self._s.uow_factory, work, locks=[Lock.account(account_id), *file_locks],
                               reconcile=lambda uow: lesson_id if uow.lessons.get(lesson_id, account_id) else None)

    # ---------- L04 / L05 ----------
    @domain("lesson", "save")
    def save(self, account_id: int, request_id: str, lesson_id: UUID, snapshot: str, content: Json,
             materials: list[Json]) -> None:
        _validate_public_links(content)
        action = "L04" if snapshot == "draft" else "L05"
        current = run_read(self._s.uow_factory, lambda uow: uow.lessons.get(lesson_id, account_id))
        if current is None or current.retired_at is not None:
            raise NotFound()
        file_locks = self._finalize_new(account_id, materials, attached={m["url"] for m in current.materials})

        def work(uow: UnitOfWork) -> bool:
            IdentityService._active(uow, account_id)
            row = self._owned_active(uow, account_id, lesson_id)
            self._guard_cleanup_fences(uow, account_id, file_locks)
            ensure_no_active_effect(uow, account_id, str(lesson_id))
            existing = restore_imported_material_purposes(row, uow.operations.get)
            attached={m["url"] for m in existing}
            if any(m.get("purpose")=="intro_video" and media_reference(m["url"],"video")==m["url"] and m["url"] not in attached for m in materials):
                raise Unprocessable("Imported video reference no longer belongs to this lesson.")
            merged = _merged(existing, materials, snapshot)
            new = replace(row, materials=merged, **{snapshot: content})
            _validated(merged, _row_view(new))
            if uow.lessons.update(new, row.version) is None:
                raise ServiceUnavailable()
            prior = getattr(row, snapshot)
            result = {"lesson_id": str(lesson_id), "mutation": "confirmed", "snapshot": snapshot,
                      "content_digest": canonical_digest(content), "materials_digest": canonical_digest(merged)}
            if prior is not None:
                result["prior_content_digest"] = canonical_digest(prior)
            self._record(uow, account_id, action, request_id, lesson_id, 200, result)
            return True

        self._mutate(account_id, action, request_id, work, extra_locks=file_locks)

    # ---------- L06 ----------
    @domain("lesson", "retire")
    def retire(self, account_id: int, request_id: str, lesson_id: UUID) -> None:
        now = self._s.clock()

        def work(uow: UnitOfWork) -> bool:
            IdentityService._active(uow, account_id)
            row = self._owned_active(uow, account_id, lesson_id)
            ensure_no_active_effect(uow, account_id, str(lesson_id))
            if uow.lessons.update(replace(row, retired_at=now), row.version) is None:
                raise ServiceUnavailable()
            self._record(uow, account_id, "L06", request_id, lesson_id, 200,
                         {"lesson_id": str(lesson_id), "mutation": "confirmed", "retired": True})
            return True

        self._mutate(account_id, "L06", request_id, work)

    # ---------- L07 ----------
    @domain("lesson", "delete_draft")
    def delete_draft(self, account_id: int, request_id: str, lesson_id: UUID) -> None:
        def work(uow: UnitOfWork) -> bool:
            IdentityService._active(uow, account_id)
            row = self._owned_active(uow, account_id, lesson_id)
            ensure_no_active_effect(uow, account_id, str(lesson_id))
            if row.draft is None:
                mutation = "no_op"
            elif row.latest is None and not row.applied:
                raise Conflict(_ONLY_DRAFT)
            else:
                new = replace(row, draft=None, materials=remove_snapshot_pointers(row.materials, "draft"))
                if uow.lessons.update(new, row.version) is None:
                    raise ServiceUnavailable()
                mutation = "removed"
            self._record(uow, account_id, "L07", request_id, lesson_id, 200,
                         {"lesson_id": str(lesson_id), "mutation": mutation, "snapshot": "draft"})
            return True

        self._mutate(account_id, "L07", request_id, work)

    # ---------- helpers ----------
    @staticmethod
    def _owned_active(uow: UnitOfWork, account_id: int, lesson_id: UUID) -> LessonRow:
        row = uow.lessons.get(lesson_id, account_id)
        if row is None or row.retired_at is not None:
            raise NotFound()
        return row

    @staticmethod
    def _record(uow: UnitOfWork, account_id: int, action: str, request_id: str, lesson_id: UUID, status: int,
                result: Json) -> None:
        writer = OperationWriter(uow.operations)
        req = writer.request(account_id, action, {"request_id": request_id, "input": {"lesson_id": str(lesson_id)}})
        writer.response(req, {"http_status": status, "result": result})

    def _mutate(self, account_id: int, action: str, request_id: str, work, extra_locks: list[Lock] = ()) -> None:
        def reconcile(uow: UnitOfWork) -> bool | None:
            return True if uow.operations.find_requests(account_id, action, {"request_id": request_id}) else None

        run_transaction(self._s.uow_factory, work, locks=[Lock.account(account_id), *extra_locks], reconcile=reconcile)
