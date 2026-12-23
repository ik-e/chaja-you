"""W01 preparation (SERVICE-API-DETAILED W01, SEQUENCE-CONTRACT-CLOSURE W01, Operations V03 W01 basis).

Per target: owned active lesson -> pinned Reference generation + SupportFacts -> exact target resolution
(UPDATE/DELETE: the single applied entry of the platform group) -> support gate -> D2 conversion (CREATE/UPDATE)
or deletion impact (DELETE) -> public projection + server-side basis. No external read or write.
Conversions run before the transaction; REQUEST and RESPONSE(basis) commit together under the account lock.
preparation_id = RESPONSE record id, issued only when at least one target is executable.
"""

import logging
from dataclasses import dataclass
from datetime import timedelta
from typing import Any
from uuid import UUID

from app.ports.types import LessonRow, OperationType, Purpose
from app.ports.uow import UnitOfWork
from app.services.container import Services
from app.services.errors import Conflict, NotFound
from app.services.file_cleanup import cleanup_fenced
from app.services.identity.service import IdentityService
from app.services.lesson.files import FileService
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import (
    UnsafePayload,
    assert_safe_payload,
    is_safe_business_url,
)
from app.services.operations.writer import OperationWriter
from app.services.preparation.conversion import ConversionRequest, ConversionResult
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.reference.service import ReferenceMissing, ReferenceService
from app.services.transaction import Lock, run_read, run_transaction

logger = logging.getLogger(__name__)
Json = dict[str, Any]

_MISSING_CODES = {
    "MISSING_FACT",
    "PRICE_BASIS_MISSING",
    "FILE_REQUIRED",
    "VALUE_CHOICES_MISSING",
    "UNGROUNDED_VALUE",
    "AI_UNAVAILABLE",
    "PRIVATE_INFO_BLOCKED",
}
_INPUT_STATUSES = {"READY", "NEEDS_CONFIRM"}
_PLAN_KEYS = (
    "field_id",
    "binding",
    "value",
    "value_type",
    "repeated",
    "produced_by",
    "sources",
    "status",
    "when_runtime_checks",
)
_EFFECTS = {
    Purpose.CREATE: "EXTERNAL_CREATE",
    Purpose.UPDATE: "EXTERNAL_UPDATE",
    Purpose.DELETE: "EXTERNAL_DELETE",
}
_MESSAGES = {
    "LESSON_NOT_FOUND": "레슨을 찾을 수 없습니다.",
    "PLATFORM_NOT_FOUND": "플랫폼을 찾을 수 없습니다.",
    "REFERENCE_UNAVAILABLE": "플랫폼 정보를 아직 사용할 수 없습니다.",
    "ALREADY_LINKED": "이 플랫폼에 이미 연결된 등록물이 있습니다. 수정을 이용해 주세요.",
    "TARGET_NOT_LINKED": "이 플랫폼에 연결된 등록물이 없습니다.",
    "APPLIED_INTEGRITY_VIOLATION": "같은 플랫폼에 연결된 등록물이 여러 개라 진행할 수 없습니다.",
    "UNSAFE_TARGET_URL": "연결된 등록물 주소를 안전하게 사용할 수 없습니다.",
    "SUPPORT_UNVERIFIED": "이 플랫폼에서 해당 작업 지원이 아직 확인되지 않았습니다.",
    "SUPPORT_UNSUPPORTED": "이 플랫폼에서 지원하지 않는 작업입니다.",
    "CONV_NO_LATEST": "최신본을 먼저 확정해 주세요.",
    "CONVERSION_FAILED": "등록 정보를 준비하지 못했습니다. 잠시 후 다시 시도해 주세요.",
    "UNSAFE_VALUE": "안전하게 보관할 수 없는 값이 있어 실행할 수 없습니다.",
    "MATERIALS_NOT_SUPPORTED": "사진·자료가 연결된 레슨은 아직 플랫폼에 등록할 수 없습니다. 직접 등록용 작성안을 이용해 주세요.",
}


def _error(code: str, **extra: str) -> Json:
    return {
        "code": code,
        "message": _MESSAGES.get(code, "준비할 수 없는 항목이 있습니다."),
        **extra,
    }


def _digest(value: Any) -> str:
    return "sha256:" + canonical_digest(value)


@dataclass
class _Outcome:
    public: Json
    basis: Json


class PreparationService:
    def __init__(self, services: Services, settings):
        self._s = services
        self._ttl = settings.preparation_ttl_seconds
        self._files = FileService(services, settings)
        self._converter = services.converter or ConversionEngine(StaticRules([]))
        self._reference = ReferenceService(
            services.uow_factory, services.support_policy
        )

    # ---------- public ----------
    def prepare(
        self,
        account_id: int,
        request_id: str,
        operation: str,
        targets: list[tuple[UUID, int]],
    ) -> Json:
        purpose = Purpose(operation)
        anchors = {
            row.id: g.anchor_id for g in self._reference.groups() for row in g.rows
        }
        outcomes = [
            self._prepare_one(account_id, purpose, lesson_id, platform_id, anchors)
            for lesson_id, platform_id in targets
        ]
        executable = [i for i, o in enumerate(outcomes) if o.public["executable"]]
        basis = {
            "operation": operation,
            "targets": [o.basis for o in outcomes],
            "executable": executable,
            "expires_at": (self._s.clock() + timedelta(seconds=self._ttl)).isoformat(),
        }

        def work(uow: UnitOfWork) -> int:
            IdentityService._active(uow, account_id)
            for outcome in outcomes:
                basis_target = outcome.basis
                if not basis_target.get("executable"):
                    continue
                lesson_id = UUID(basis_target["lesson_id"])
                row = uow.lessons.get(lesson_id, account_id)
                if row is None or row.retired_at is not None:
                    raise Conflict("레슨 상태가 변경되었습니다. 다시 준비해 주세요.")
                expected = basis_target.get("pins", {}).get("lesson_version")
                material_digest = basis_target.get("pins", {}).get("materials_digest")
                if expected is not None and (
                    row.version != expected
                    or (
                        material_digest is not None
                        and _digest(row.materials) != material_digest
                    )
                ):
                    raise Conflict("레슨 자료가 변경되었습니다. 다시 준비해 주세요.")
                for material in basis_target.get("material_files", []):
                    if cleanup_fenced(uow, account_id, UUID(material["file_id"])):
                        raise Conflict(
                            "자료 정리 중인 파일은 실행 준비에 사용할 수 없습니다."
                        )
            writer = OperationWriter(uow.operations)
            req = writer.request(
                account_id,
                "W01",
                {
                    "request_id": request_id,
                    "input": {
                        "operation": operation,
                        "targets": [
                            {"lesson_id": str(l), "platform_id": p} for l, p in targets
                        ],
                    },
                },
            )
            return writer.response(req, {"http_status": 200, "result": basis})

        def reconcile(uow: UnitOfWork) -> int | None:
            requests = uow.operations.find_requests(
                account_id, "W01", {"request_id": request_id}
            )
            if not requests:
                return None
            responses = uow.operations.find_by_first_ref(
                requests[0].id, OperationType.RESPONSE
            )
            return responses[0].id if responses else None

        file_locks = [
            Lock.file(account_id, UUID(material["file_id"]))
            for outcome in outcomes
            for material in outcome.basis.get("material_files", [])
        ]
        response_id = run_transaction(
            self._s.uow_factory,
            work,
            locks=[Lock.account(account_id), *file_locks],
            reconcile=reconcile,
        )
        data: Json = {"targets": [o.public for o in outcomes]}
        if executable:
            data["preparation_id"] = response_id
        return data

    # ---------- per target ----------
    def _prepare_one(
        self,
        account_id: int,
        purpose: Purpose,
        lesson_id: UUID,
        platform_id: int,
        anchors: dict[int, int],
    ) -> _Outcome:
        base = {"lesson_id": str(lesson_id), "platform_id": platform_id}

        def blocked(code: str, target_url: str | None = None, **extra: str) -> _Outcome:
            public = {
                **base,
                "executable": False,
                "inputs": [],
                "missing": [],
                "errors": [_error(code, **extra)],
                "effects": [],
                "changes": [],
            }
            if target_url and purpose is not Purpose.CREATE:
                public["target_url"] = target_url
            return _Outcome(
                public, {**base, "executable": False, "errors": public["errors"]}
            )

        lesson = run_read(
            self._s.uow_factory, lambda uow: uow.lessons.get(lesson_id, account_id)
        )
        if lesson is None or lesson.retired_at is not None:
            return blocked("LESSON_NOT_FOUND")
        try:
            snapshot, support = self._reference.snapshot(platform_id, purpose)
        except NotFound:
            return blocked("PLATFORM_NOT_FOUND")
        except ReferenceMissing:
            return blocked("REFERENCE_UNAVAILABLE")

        links = [
            a
            for a in (lesson.applied or [])
            if anchors.get(a.get("platform_id")) == snapshot.platform_id
        ]
        target_url, applied = None, None
        if purpose is Purpose.CREATE:
            if links:
                return blocked("ALREADY_LINKED")
        else:
            if not links:
                return blocked("TARGET_NOT_LINKED")
            if len(links) > 1:
                return blocked("APPLIED_INTEGRITY_VIOLATION")
            applied, target_url = links[0], links[0]["url"]
            if not is_safe_business_url(target_url):
                return blocked("UNSAFE_TARGET_URL")
        if support.availability != "supported":
            code = (
                "SUPPORT_UNSUPPORTED"
                if support.availability == "unsupported"
                else "SUPPORT_UNVERIFIED"
            )
            return blocked(code, target_url)

        pins = {
            "lesson_id": str(lesson_id),
            "lesson_version": lesson.version,
            "platform_id": snapshot.platform_id,
            "reference_row_id": snapshot.row_id,
            "reference_version": snapshot.version,
            "reference_digest": "sha256:" + snapshot.digest,
        }
        if applied is not None:
            pins.update({"target_url": target_url, "applied_digest": _digest(applied)})

        if purpose is Purpose.DELETE:
            return self._delete(base, lesson, target_url, pins, blocked)
        if lesson.latest is None:
            return blocked("CONV_NO_LATEST", target_url, lesson_path="/latest")
        # IF-UI-07: files are not transferred to platforms yet; W03 would stop at execution (change_work), so
        # stop here before review, approval and login.
        if any(
            pointer.startswith("/latest/")
            for material in lesson.materials
            for pointer in material["targets"]
        ):
            return blocked("MATERIALS_NOT_SUPPORTED", target_url)
        pins["latest_digest"] = _digest(lesson.latest)
        pins["materials_digest"] = _digest(lesson.materials)
        material_files = []
        for file_id in self._files.internal_ids(lesson.materials):
            facts = self._files._call(
                self._files._storage().stat_final, account_id, file_id
            )
            if facts is None:
                return blocked("FILE_UNAVAILABLE")
            material_files.append(
                {
                    "file_id": str(file_id),
                    "sha256": facts.sha256,
                    "url": self._files.stable_url(file_id),
                }
            )
        try:
            result = self._converter.convert(
                ConversionRequest(
                    account_id=account_id,
                    lesson_id=lesson_id,
                    purpose=purpose,
                    latest=lesson.latest,
                    materials=lesson.materials,
                    snapshot=snapshot,
                    support=support,
                    target_url=target_url,
                    applied=applied,
                )
            )
        except Exception as exc:  # noqa: BLE001 - converter failures must become a target-level error, not a 500
            logger.warning("conversion failed: %s", type(exc).__name__)
            return blocked("CONVERSION_FAILED", target_url)
        return self._project(
            base, purpose, result, target_url, pins, blocked, material_files
        )

    def _delete(
        self, base: Json, lesson: LessonRow, target_url: str, pins: Json, blocked
    ) -> _Outcome:
        effects = [_EFFECTS[Purpose.DELETE]]
        if (
            lesson.draft is None
            and lesson.latest is None
            and len(lesson.applied or []) == 1
        ):
            effects.append(
                "LESSON_RETIRE"
            )  # EXTERNAL-WORK-COMMON: last applied link of an applied-only lesson
        public = {
            **base,
            "executable": True,
            "target_url": target_url,
            "inputs": [],
            "missing": [],
            "errors": [],
            "effects": effects,
            "changes": [],
        }
        return self._finish(
            public,
            {
                **base,
                "executable": True,
                "target_url": target_url,
                "pins": pins,
                "plan_items": [],
                "changes": [],
                "effects": effects,
            },
            blocked,
            target_url,
        )

    def _project(
        self,
        base: Json,
        purpose: Purpose,
        result: ConversionResult,
        target_url: str | None,
        pins: Json,
        blocked,
        material_files: list[Json],
    ) -> _Outcome:
        errors, missing = [], []
        if result.error:
            errors.append(_error(str(result.error.get("code", "CONVERSION_FAILED"))))
        for entry in result.unresolved:
            field_id, label = (
                str(entry.get("target", "")),
                str(entry.get("field_name") or entry.get("target", "")),
            )
            if (
                entry.get("reason_code") in _MISSING_CODES
                and entry.get("owner") == "USER"
            ):
                row = {"field_id": field_id, "label": label, "required": True}
                if entry.get("lesson_path"):
                    row["lesson_path"] = str(entry["lesson_path"])
                missing.append(row)
            else:
                errors.append(
                    _error(
                        str(entry.get("reason_code", "UNRESOLVED")), field_id=field_id
                    )
                )
        usable = [
            i
            for i in result.items
            if i.get("value") is not None and i.get("status") in _INPUT_STATUSES
        ]
        inputs = [
            {
                "field_id": i["field_id"],
                "label": i.get("field_name", i["field_id"]),
                "value": i["value"],
            }
            for i in usable
        ]
        changes = []
        if purpose is Purpose.UPDATE:
            for i in usable:
                if i.get("applied_diff") in ("CHANGED", "UNKNOWN"):
                    change = {
                        "field_id": i["field_id"],
                        "label": i.get("field_name", i["field_id"]),
                    }
                    if i.get("applied_diff") == "CHANGED" and "applied_value" in i:
                        change["before"] = i["applied_value"]
                    change["after"] = i["value"]
                    changes.append(change)
        executable = (
            result.run_status == "COMPLETED"
            and result.readiness == "READY_FOR_APPROVAL"
            and not errors
            and not missing
        )
        effects = [_EFFECTS[purpose]] if executable else []
        public = {
            **base,
            "executable": executable,
            "inputs": inputs,
            "missing": missing,
            "errors": errors,
            "effects": effects,
            "changes": changes,
        }
        if target_url:
            public["target_url"] = target_url
        if not executable:
            return _Outcome(
                public,
                {**base, "executable": False, "missing": missing, "errors": errors},
            )
        plan_items = [
            {
                "label": i.get("field_name", i["field_id"]),
                **{k: i.get(k) for k in _PLAN_KEYS},
            }
            for i in usable
        ]
        rules_blob = (result.pins or {}).get("rules_blob")
        if isinstance(rules_blob, str) and rules_blob:
            pins = {**pins, "rules_blob": rules_blob}
        basis = {
            **base,
            "executable": True,
            "pins": pins,
            "plan_items": plan_items,
            "changes": changes,
            "effects": effects,
        }
        if target_url:
            basis["target_url"] = target_url
        basis["material_files"] = material_files
        return self._finish(public, basis, blocked, target_url)

    @staticmethod
    def _finish(public: Json, basis: Json, blocked, target_url: str | None) -> _Outcome:
        """Operations V03: an approved value that cannot be safely persisted makes the target non-executable."""
        try:
            assert_safe_payload(basis)
            assert_safe_payload(public)
        except UnsafePayload:
            return blocked(
                "UNSAFE_VALUE",
                target_url if target_url and is_safe_business_url(target_url) else None,
            )
        return _Outcome(public, basis)
