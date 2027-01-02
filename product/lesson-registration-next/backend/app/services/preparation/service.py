"""W01 preparation (SERVICE-API-DETAILED W01, SEQUENCE-CONTRACT-CLOSURE W01, Operations V03 W01 basis).

Per target: owned active lesson -> pinned Reference generation + SupportFacts -> exact target resolution
(UPDATE/DELETE: the single applied entry of the platform group) -> support gate -> D2 conversion (CREATE/UPDATE)
or deletion impact (DELETE) -> public projection + server-side basis. No external read or write.
Conversions run before the transaction; REQUEST and RESPONSE(basis) commit together under the account lock.
preparation_id = RESPONSE record id, issued only when at least one target is executable.
"""

from copy import deepcopy
import logging
import base64
import hashlib
import re
from io import BytesIO

from PIL import Image
from dataclasses import dataclass, replace
from datetime import timedelta
from typing import Any
from uuid import UUID

from app.observability.service_metrics import domain
from app.ports.types import LinkedDetail, CreateTarget, LessonRow, OperationType, Purpose
from app.ports.external import WriteCommand
from app.adapters.browser.write_plan import WritePlanRejected, preflight_kmong_full_form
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
from app.services.work_status import active_external_write_scope, external_write_scope, independent_delete_basis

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
    "PROMPIE_SERVICE_MAPPING_REQUIRED": "프람피에서 지원하는 레슨 주제를 선택해 주세요.",
    "PROMPIE_SERVICE_REGISTRATION_REQUIRED": "선택한 서비스가 프람피에 등록되어 있지 않습니다. 서비스 등록 후 다시 조회해 주세요.",
    "EXTERNAL_OBSERVATION_REQUIRED": "연결된 외부 등록물을 로그인 후 다시 조회해 주세요.",
    "EXTERNAL_OBSERVATION_UNCONFIRMED": "현재 외부 등록물의 조회 결과를 확정하지 못했습니다. 다시 조회해 주세요.",
    "EXTERNAL_OBSERVATION_INCOMPLETE": "외부 입력값을 확인하지 못했습니다. 등록물을 다시 조회해 주세요.",
    "EXTERNAL_OBSERVATION_TARGET_MISMATCH": "조회한 등록물이 현재 연결 대상과 다릅니다.",
    "EXTERNAL_OBSERVATION_CONFLICT": "외부 입력값이 중복되거나 일치하지 않습니다.",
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
    "MAPPING_UNCONFIRMED": "저장된 레슨에서 이 값을 확정하지 못했습니다. 해당 입력이나 플랫폼별 보완값을 확인해 주세요.",
    "LENGTH_TOO_SHORT": "최소 글자 수를 충족하지 못했습니다.",
    "LENGTH_EXCEEDED": "최대 글자 수를 초과했습니다.",
    "NUMBER_OUT_OF_RANGE": "허용된 숫자 범위에 맞춰 입력해 주세요.",
    "COUNT_EXCEEDED": "허용된 입력 개수에 맞춰 조정해 주세요.",
    "VALUE_NOT_ALLOWED": "플랫폼에서 허용하지 않는 값입니다. 선택지를 확인해 주세요.",
    "CHARACTER_NOT_ALLOWED": "플랫폼에서 허용하지 않는 문자가 포함되어 있습니다.",
    "FORBIDDEN_TEXT": "플랫폼에서 허용하지 않는 문구가 포함되어 있습니다.",
    "FORMAT_INVALID": "플랫폼의 입력 형식에 맞지 않습니다.",
    "CONSTRAINT_UNKNOWN": "플랫폼의 입력 조건을 확인하지 못했습니다.",
    "HOLD_RULE": "이 항목의 변환 규칙이 아직 확인되지 않았습니다.",
    "REFERENCE_BINDING_MISSING": "플랫폼 입력 위치를 확인하지 못했습니다.",
    "REFERENCE_CONTRACT_MISMATCH": "플랫폼 입력 조건과 변환 규칙이 일치하지 않습니다.",
    "EXTERNAL_VIDEO_LINK_NOT_MP4_FILE": "이 위치에는 영상 주소가 아니라 MP4 영상 파일이 필요합니다.",
    "EXTERNAL_MEDIA_SOURCE_REQUIRED": "실제 업로드할 원본 파일을 확인해 주세요.",
    "CONVERSION_FAILED": "등록 정보를 준비하지 못했습니다. 잠시 후 다시 시도해 주세요.",
    "FILE_FORMAT_INVALID": "자료의 실제 파일 형식 또는 무결성이 올바르지 않습니다.",
    "FILE_SIZE_EXCEEDED": "플랫폼 파일 크기 제한을 초과했습니다.",
    "FILE_DIMENSIONS_INVALID": "플랫폼 이미지 해상도 조건에 맞지 않습니다.",
    "FILE_REQUIRED": "플랫폼에 필요한 자료가 없습니다.",
    "CURRICULUM_IMAGE_MAPPING_INVALID": "커리큘럼 이미지 연결 또는 형식을 확인해 주세요. 크몽은 항목당 PNG/JPEG 한 장이며, 기존 상품 전체 연결은 항목이 하나일 때만 변환됩니다.",
    "CURRICULUM_IMAGE_WRITE_UNVERIFIED": "크몽 커리큘럼 이미지의 변환 위치는 확인되었으나 실제 저장 및 재조회가 아직 검증되지 않았습니다.",
    "KMONG_MATERIALS_INCLUDED_WRITE_UNVERIFIED": "크몽 준비물 제공 포함 값은 저장되어 있으나 해당 외부 입력의 저장·재조회가 아직 검증되지 않았습니다.",
    "FILE_FORMAT_NOT_ALLOWED": "플랫폼에서 지원하지 않는 파일 형식입니다.",
    "EXTERNAL_SCOPE_UNRESOLVED": "동일 대상의 진행 중이거나 결과 불명인 외부 작업이 있어 실행할 수 없습니다.",
    "KMONG_TITLE_CATEGORY_CHANGE_UNVERIFIED": "카테고리 변경 후 폼 초기화 경로는 아직 검증되지 않았습니다.",
    "WRITE_PLAN_UNAVAILABLE": "현재 실행기로 검증 가능한 작업 경로가 없습니다.",
    "MATERIALS_NOT_SUPPORTED": "이 플랫폼의 등록물은 사진·자료를 지원하지 않습니다. 이번 대상에 한해 자료를 제외할 수 있습니다.",
    "MATERIAL_EXCLUSION_NOT_ALLOWED": "이 플랫폼의 자료 제외는 지원하지 않습니다.",
    "SUPPLEMENT_NOT_ALLOWED": "보완할 수 있는 필드가 변경되었거나 지원되지 않는 값입니다.",
    "UNSAFE_VALUE": "안전하게 보관할 수 없는 값이 있어 실행할 수 없습니다.",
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

    @staticmethod
    def _kmong_execution_preflight(form, snapshot, account_id, lesson_id):
        if form.readiness != "READY_FOR_APPROVAL":
            return None
        inputs = tuple(row for row in form.items if row.get("status") in _INPUT_STATUSES and row.get("value") is not None)
        command = WriteCommand(0, 0, account_id, CreateTarget(snapshot.platform_id, lesson_id), Purpose.CREATE,
                               snapshot.version, inputs=inputs, expected_effects=("EXTERNAL_CREATE",))
        try:
            preflight_kmong_full_form(command, snapshot.reference)
        except WritePlanRejected as exc:
            logger.warning("Kmong preparation static write plan rejected: %s", exc.reason)
            return _error("WRITE_PLAN_UNAVAILABLE")
        return None

    @domain("preparation", "preview_form")
    def preview_form(self, account_id: int, lesson_id: UUID, platform_id: int) -> Json:
        """Read-only full-form conversion; it creates no preparation/approval/execution record."""
        lesson = run_read(self._s.uow_factory, lambda uow: uow.lessons.get(lesson_id, account_id))
        if lesson is None or lesson.retired_at is not None:
            raise NotFound()
        if lesson.latest is None:
            return {"status": "FAILED", "error": _error("CONV_NO_LATEST"), "fields": []}
        snapshot = self._reference.current_snapshot(platform_id)
        if not callable(getattr(self._converter, "convert_form", None)):
            return {"status": "FAILED", "error": _error("CONV_RULES_MISSING"), "fields": []}
        try:
            materials, _ = self._material_context(account_id, lesson, snapshot.homepage_url)
            from app.services.lesson.materials import partition_optional_materials
            materials, omitted_materials = partition_optional_materials(materials, snapshot.homepage_url)
            form = self._converter.convert_form(lesson.latest, platform_id, snapshot=snapshot, materials=materials)
        except ValueError:
            return {"status": "FAILED", "error": _error("FILE_UNAVAILABLE"), "fields": []}
        # Expose form values, not execution permission or storage/credential internals.
        fields = [
            {k: row.get(k) for k in ("field_id", "field_name", "value", "value_type", "status", "form_page", "constraint_results", "row_bindings")}
            for row in form.items
        ]
        result = {"platform_id": platform_id, "reference_version": snapshot.version,
                  "status": form.run_status, "readiness": form.readiness, "fields": fields,
                  "unresolved": form.unresolved}
        if omitted_materials:
            result["omitted_materials"] = omitted_materials
        if form.error:
            result["error"] = form.error
        elif snapshot.homepage_url == "https://kmong.com":
            if preflight_error := self._kmong_execution_preflight(form, snapshot, account_id, lesson_id):
                result["readiness"] = "PREVIEW_ONLY"
                result["error"] = preflight_error
        elif result["readiness"] == "READY_FOR_APPROVAL":
            # A complete candidate form is useful independently of external
            # execution, but never conveys admission for an unverified platform.
            result["readiness"] = "PREVIEW_ONLY"
        try:
            assert_safe_payload(result)
        except UnsafePayload:
            return {"status": "FAILED", "error": _error("UNSAFE_VALUE"), "fields": []}
        return result

    def _material_context(self, account_id: int, lesson: LessonRow, homepage_url: str | None) -> tuple[list[Json], list[Json]]:
        """Resolve facts for the latest form; file contents are never sent to conversion."""
        materials = [m for m in (lesson.materials or [])
                     if any(t == "/latest" or t.startswith("/latest/") for t in m.get("targets", []))]
        material_files = []
        material_facts_by_url = {}
        for file_id in self._files.internal_ids(materials):
            facts = self._files._call(self._files._storage().stat_final, account_id, file_id)
            from app.adapters.browser.file_transfer import MAX_FILE_BYTES
            if facts is None or (homepage_url == "https://kmong.com" and
                                 not 0 < facts.size_bytes <= MAX_FILE_BYTES):
                raise ValueError("FILE_UNAVAILABLE")
            stable_url = self._files.stable_url(file_id)
            material_facts_by_url[stable_url] = {"media_type": facts.media_type, "size_bytes": facts.size_bytes}
            if (
                homepage_url == "https://kmong.com"
                and facts.media_type in {"image/jpeg", "image/png", "image/gif"}
                and any(
                    m["url"] == stable_url and (
                        "/latest/lesson" in m["targets"]
                        or m.get("purpose") == "curriculum_image"
                        or any(re.fullmatch(r"/latest/lesson/packages/\d+", t) for t in m["targets"])
                    )
                    for m in materials
                )
            ):
                data = self._files._call(
                    self._files._storage().read_final_bytes, account_id, file_id, facts.version_id, facts.size_bytes
                )
                try:
                    if len(data) != facts.size_bytes or base64.b64encode(hashlib.sha256(data).digest()).decode("ascii") != facts.sha256:
                        raise ValueError("file integrity changed")
                    with Image.open(BytesIO(data)) as image:
                        if Image.MIME.get(image.format) != facts.media_type:
                            raise ValueError("file format differs from metadata")
                        material_facts_by_url[stable_url].update(width=image.width, height=image.height)
                        image.verify()
                except (OSError, ValueError, Image.DecompressionBombError):
                    material_facts_by_url[stable_url]["integrity_valid"] = False
            if homepage_url=="https://kmong.com" and facts.media_type=="video/mp4":
                from app.services.lesson.files import decoded_media_type
                data=self._files._call(self._files._storage().read_final_bytes,account_id,file_id,facts.version_id,facts.size_bytes)
                if (len(data)!=facts.size_bytes or base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")!=facts.sha256
                        or decoded_media_type(data, 1_000_000)!="video/mp4"):
                    material_facts_by_url[stable_url]["integrity_valid"]=False
            material_files.append({"file_id": str(file_id), "sha256": facts.sha256, "url": stable_url})
        return ([{**m, **material_facts_by_url.get(m["url"], {})} for m in materials], material_files)

    # ---------- public ----------
    @domain("preparation", "prepare")
    def prepare(
        self,
        account_id: int,
        request_id: str,
        operation: str,
        targets: list[tuple[UUID, int]],
        supplements=None,
        update_fields=None,
        observations=None,
        profile_sources=None,
    ) -> Json:
        purpose = Purpose(operation)
        supplements = supplements or {}
        update_fields = update_fields or {}
        observations = observations or {}
        profile_sources = profile_sources or {}
        if profile_sources and (purpose is not Purpose.UPDATE or len(targets)!=1 or set(profile_sources)!=set(targets)
                or supplements or update_fields):
            raise Conflict("Soomgo public profile update requires separate preparation.")
        from app.services.kmong_reconcile import SUPPORTED_UPDATE_FIELDS
        if (set(update_fields)-set(targets) or (update_fields and purpose is not Purpose.UPDATE)
                or any(fields!=SUPPORTED_UPDATE_FIELDS for fields in update_fields.values())
                or set(update_fields)&set(supplements)):
            raise Conflict("선택 수정 범위가 지원되지 않거나 다른 보완 입력과 함께 요청되었습니다.")
        if len(set(targets)) != len(targets) or set(supplements) - set(targets):
            raise Conflict("중복되거나 잘못된 준비 대상입니다.")
        if supplements and purpose is Purpose.DELETE:
            raise Conflict("삭제 업무에는 변환 보완값을 사용할 수 없습니다.")
        # Request-scoped immutable input snapshots; final locked W01 and W03
        # pin checks remain authoritative. No cross-request cache.
        groups = self._reference.groups()
        groups_by_anchor = {g.anchor_id: g for g in groups}
        anchors = {row.id: g.anchor_id for g in groups for row in g.rows}
        lessons = {}
        for lesson_id, _ in targets:
            if lesson_id not in lessons:
                lessons[lesson_id] = run_read(
                    self._s.uow_factory, lambda uow: uow.lessons.get(lesson_id, account_id)
                )
        outcomes = [
            self._prepare_one(account_id, purpose, lesson_id, platform_id, anchors,
                              *supplements.get((lesson_id, platform_id), ({}, False)),
                              update_fields=update_fields.get((lesson_id,platform_id)),
                              external_observation=observations.get((lesson_id,platform_id)),
                              profile_source=profile_sources.get((lesson_id,platform_id)),
                              lesson_snapshot=deepcopy(lessons[lesson_id]),
                              reference_group=deepcopy(groups_by_anchor.get(platform_id)))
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
                if basis_target.get("pins", {}).get("soomgo_profile_source") is not None:
                    from app.services.lesson.soomgo_profile_source import match_source
                    if not match_source(uow,account_id,basis_target["pins"]["soomgo_profile_source"]):
                        raise Conflict("Source lesson changed; prepare again.")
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
                            {"lesson_id": str(l), "platform_id": p,
                             **({"supplement": supplements[(l,p)][0], "omit_materials": supplements[(l,p)][1]} if (l,p) in supplements else {}),
                             **({"update_fields": update_fields[(l,p)]} if (l,p) in update_fields else {}),
                             **({"soomgo_profile_source_lesson_id": str(profile_sources[(l,p)])} if (l,p) in profile_sources else {}),
                             **({"observation_work_id": observations[(l,p)]["work_id"]}
                                if type(observations.get((l,p), {}).get("work_id")) is int else {})} for l, p in targets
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
        supplement=None,
        omit_materials=False,
        update_fields=None,
        external_observation=None,
        profile_source=None,
        *,
        lesson_snapshot,
        reference_group,
    ) -> _Outcome:
        base = {"lesson_id": str(lesson_id), "platform_id": platform_id}
        if update_fields is not None:
            base["update_fields"]=update_fields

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
            if update_fields is not None:
                public["update_status"]="blocked"
            if target_url and purpose is not Purpose.CREATE:
                public["target_url"] = target_url
            return _Outcome(
                public, {**base, "executable": False, "errors": public["errors"]}
            )

        lesson = lesson_snapshot
        if lesson is None or lesson.retired_at is not None:
            return blocked("LESSON_NOT_FOUND")
        try:
            if reference_group is None:
                raise NotFound()
            snapshot, support = self._reference.snapshot_from_group(reference_group, purpose)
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
        if snapshot.homepage_url=="https://soomgo.com":
            resolved=CreateTarget(snapshot.platform_id,lesson_id) if purpose is Purpose.CREATE else LinkedDetail(snapshot.platform_id,lesson_id,target_url)
            try:latest_snapshot,support=self._reference.snapshot(platform_id,purpose,resolved)
            except (ReferenceMissing,NotFound):return blocked("REFERENCE_UNAVAILABLE",target_url)
            if (latest_snapshot.row_id,latest_snapshot.digest)!=(snapshot.row_id,snapshot.digest):return blocked("REFERENCE_UNAVAILABLE",target_url)
        if support.availability != "supported":
            code = (
                "SUPPORT_UNSUPPORTED"
                if support.availability == "unsupported"
                else "SUPPORT_UNVERIFIED"
            )
            return blocked(code, target_url)

        if update_fields is not None and (snapshot.homepage_url!="https://kmong.com" or purpose is not Purpose.UPDATE):
            return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        observed_fields = None
        if snapshot.homepage_url == "https://prompie.com" and purpose is Purpose.UPDATE:
            if not isinstance(external_observation, dict):
                return blocked("EXTERNAL_OBSERVATION_REQUIRED", target_url)
            if external_observation.get("operation") != "READ" or external_observation.get("status") != "ended":
                return blocked("EXTERNAL_OBSERVATION_UNCONFIRMED", target_url)
            matches = [row for row in external_observation.get("results", [])
                       if isinstance(row, dict) and row.get("platform_id") == platform_id
                       and row.get("lesson_id") == str(lesson_id)]
            if len(matches) != 1 or matches[0].get("read_status") != "confirmed":
                return blocked("EXTERNAL_OBSERVATION_UNCONFIRMED", target_url)
            items = matches[0].get("items", [])
            if len(items) != 1 or items[0].get("url") != target_url:
                return blocked("EXTERNAL_OBSERVATION_TARGET_MISMATCH", target_url)
            detail = items[0].get("platform_fields")
            observed_fields = {}
            times = set()
            for field in detail if isinstance(detail, list) else []:
                if not isinstance(field, dict) or field.get("state") != "present":
                    continue
                field_id = field.get("field_id")
                if not isinstance(field_id, str) or field_id in observed_fields:
                    return blocked("EXTERNAL_OBSERVATION_CONFLICT", target_url)
                observed_fields[field_id] = field.get("value")
                times.add(field.get("observed_at"))
            expected = {f"PROMPIE-P18-F{x}" for x in ("01","02","03","04","05","06","07","08","10","11","12")}
            if set(observed_fields) != expected or len(times) != 1 or not all(isinstance(x, str) for x in times):
                return blocked("EXTERNAL_OBSERVATION_INCOMPLETE", target_url)
        if (purpose is Purpose.UPDATE and update_fields is None
                and snapshot.homepage_url in {"https://kmong.com", "https://soomgo.com"}
                and isinstance(self._converter, ConversionEngine)):
            from app.services.preparation.observed_update import exact_observed_values, ObservationInvalid
            try:
                observed_fields, observed_at = exact_observed_values(
                    external_observation, platform_id, lesson_id, target_url, self._s.clock(),
                    kmong=snapshot.homepage_url == "https://kmong.com")
                times = {observed_at}
            except ObservationInvalid as exc:
                return blocked(str(exc), target_url)
        scope = external_write_scope(account_id, snapshot.platform_id, lesson_id, target_url)
        recovery_basis=None
        if update_fields is not None:
            from app.services.kmong_reconcile import independent_update_basis
            recovery_basis=run_read(self._s.uow_factory,lambda uow: independent_update_basis(
                uow,account_id,snapshot.platform_id,lesson_id,target_url,self._s.clock()))
            if recovery_basis is None:
                return blocked("EXTERNAL_SCOPE_UNRESOLVED",target_url,
                    message="크몽 승인 전 등록물의 실제 금액과 상품을 확인하려면 해당 등록물 상세를 다시 조회해 주세요. 진행 중이거나 다른 종류의 미확인 업무가 있으면 실행할 수 없습니다.")
        elif run_read(self._s.uow_factory, lambda uow: active_external_write_scope(uow, scope)):
            if purpose is Purpose.DELETE and snapshot.homepage_url in {"https://hiphopplaya.com", "https://prompie.com"}:
                recovery_basis=run_read(self._s.uow_factory,lambda uow: independent_delete_basis(
                    uow,account_id,snapshot.platform_id,lesson_id,target_url,self._s.clock()))
            if recovery_basis is None:
                extra = {"message": _MESSAGES["EXTERNAL_SCOPE_UNRESOLVED"] +
                    " 크몽 승인 전 등록물의 금액만 새로 수정하려면 해당 등록물 상세를 다시 조회한 뒤 다른 금액으로 준비해 주세요."} if (
                    purpose is Purpose.UPDATE and snapshot.homepage_url == "https://kmong.com"
                ) else {}
                return blocked("EXTERNAL_SCOPE_UNRESOLVED", target_url, **extra)

        if (purpose is Purpose.UPDATE and snapshot.homepage_url == "https://hiphopplaya.com"
                and isinstance(self._converter, ConversionEngine)):
            from app.services.lesson.playa_observation import exact_board_values, reference_pin_matches
            from app.services.preparation.observed_update import exact_observed_values, ObservationInvalid
            try:
                observed_fields, observed_at = exact_observed_values(
                    external_observation, platform_id, lesson_id, target_url, self._s.clock())
                observed_fields = exact_board_values(observed_fields)
                if observed_fields is None:
                    raise ObservationInvalid("EXTERNAL_OBSERVATION_INCOMPLETE")
                if not run_read(self._s.uow_factory, lambda uow: reference_pin_matches(
                        uow, external_observation.get("work_id"), account_id, platform_id,
                        lesson_id, target_url, snapshot)):
                    raise ObservationInvalid("EXTERNAL_OBSERVATION_UNCONFIRMED")
                times = {observed_at}
            except ObservationInvalid as exc:
                return blocked(str(exc), target_url)

        pins = {
            "operation": purpose.value,
            "lesson_id": str(lesson_id),
            "lesson_version": lesson.version,
            "platform_id": snapshot.platform_id,
            "reference_row_id": snapshot.row_id,
            "reference_version": snapshot.version,
            "reference_digest": "sha256:" + snapshot.digest,
        }
        if snapshot.locator_bindings:
            pins["locator_bindings"] = [list(pair) for pair in snapshot.locator_bindings]
        if applied is not None:
            pins.update({"target_url": target_url, "applied_digest": _digest(applied)})

        if purpose is Purpose.DELETE:
            if recovery_basis is not None:
                pins["independent_delete_basis"]=recovery_basis
            return self._delete(base, lesson, target_url, pins, blocked)
        conversion_latest=lesson.latest
        if profile_source is not None:
            from app.adapters.browser.soomgo_services import PUBLIC_PROFILE_PATTERN
            from app.adapters.browser.soomgo_quote import quote_reference_supported
            from app.services.lesson.soomgo_profile_source import source_projection, source_pin
            from app.services.lesson.playa_observation import reference_pin_matches
            if (snapshot.homepage_url!="https://soomgo.com" or not quote_reference_supported(snapshot.reference)
                    or purpose is not Purpose.UPDATE or not target_url or not re.fullmatch(PUBLIC_PROFILE_PATTERN,target_url)
                    or profile_source==lesson_id or not isinstance(observed_fields,dict)
                    or not run_read(self._s.uow_factory,lambda uow:reference_pin_matches(uow,external_observation.get("work_id"),account_id,platform_id,lesson_id,target_url,snapshot))):
                return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
            source=run_read(self._s.uow_factory,lambda uow:uow.lessons.get(profile_source,account_id))
            if source is None or source.retired_at is not None or not source.latest:
                return blocked("CONV_NO_LATEST",target_url)
            from app.adapters.browser.soomgo_education_write_candidate import education_write_reference
            conversion_latest=source_projection(source.latest, include_education=education_write_reference(snapshot.reference))
            pins["soomgo_profile_source"]=source_pin(source)
        if conversion_latest is None:
            return blocked("CONV_NO_LATEST", target_url, lesson_path="/latest")
        required_service = None
        pending_cleanup = None
        if purpose is Purpose.CREATE and snapshot.homepage_url == "https://prompie.com":
            from app.adapters.browser.prompie_service_catalog import music_service_label, select_curriculum_service, verify_service_groups
            if not isinstance(external_observation, dict):
                return blocked("EXTERNAL_OBSERVATION_REQUIRED")
            work_id = external_observation.get("work_id")
            from app.services.preparation.observed_update import fresh_owned_list_goal
            if external_observation.get("operation")!="READ" or external_observation.get("status")!="ended":
                return blocked("EXTERNAL_OBSERVATION_UNCONFIRMED")
            goal=run_read(self._s.uow_factory, lambda uow: fresh_owned_list_goal(
                uow,work_id,account_id,platform_id,snapshot,self._s.clock()))
            rows=[r for r in external_observation.get("results",[]) if isinstance(r,dict)
                  and r.get("platform_id")==platform_id and r.get("lesson_id") is None]
            if goal is None or len(rows)!=1 or rows[0]!=goal:
                return blocked("EXTERNAL_OBSERVATION_UNCONFIRMED")
            try:
                groups = verify_service_groups(rows[0].get("prompie_services"),
                                               {i["url"] for i in rows[0]["items"]})
            except (KeyError, TypeError, ValueError):
                return blocked("EXTERNAL_OBSERVATION_INCOMPLETE")
            try:
                pins["prompie_service"] = select_curriculum_service(lesson.latest, groups)
            except ValueError as exc:
                if str(exc) != "PROMPIE_SERVICE_REGISTRATION_REQUIRED":
                    return blocked(str(exc), lesson_path="/latest/lesson/subject")
                if snapshot.version != 4:
                    return blocked("WRITE_PLAN_UNAVAILABLE")
                required_service = music_service_label(lesson.latest.get("lesson", {}).get("subject"))
            if required_service is None:
                base["prompie_service"] = pins["prompie_service"]
                if snapshot.version == 4:
                    from app.services.prompie_membership import pending_cleanup_for_service
                    pending_cleanup = run_read(self._s.uow_factory, lambda uow: pending_cleanup_for_service(uow,account_id,platform_id,pins["prompie_service"],groups))
        pins["latest_digest"] = _digest(lesson.latest)
        pins["materials_digest"] = _digest(lesson.materials)
        from app.services.lesson.materials import latest_materials
        pins["latest_materials_digest"] = _digest(latest_materials(lesson.materials))
        if update_fields is not None:
            return self._prepare_price_update(base,lesson,snapshot,applied,target_url,pins,recovery_basis,blocked)
        try:
            materials, material_files = self._material_context(account_id, lesson, snapshot.homepage_url)
        except ValueError:
            return blocked("FILE_UNAVAILABLE", target_url)
        from app.services.lesson.materials import partition_optional_materials
        materials, omitted_materials = partition_optional_materials(materials, snapshot.homepage_url)
        omitted_urls = {m["url"] for m in omitted_materials}
        material_files = [f for f in material_files if f["url"] not in omitted_urls]
        omitted_count = len(omitted_materials)
        needs_material_exclusion = False
        if omit_materials and snapshot.homepage_url != "https://prompie.com":
            return blocked("MATERIAL_EXCLUSION_NOT_ALLOWED", target_url)
        if snapshot.homepage_url == "https://prompie.com" and materials:
            if omitted_materials:
                return blocked("MATERIALS_NOT_SUPPORTED", target_url)
            if purpose is not Purpose.CREATE:
                return blocked("MATERIALS_NOT_SUPPORTED", target_url)
            needs_material_exclusion = not omit_materials
            omitted_count += len(materials) if omit_materials else 0
            # Preview the text form independently, but block approval until
            # the excluded materials have been explicitly accepted.
            materials, material_files = [], []
        if snapshot.homepage_url=="https://hiphopplaya.com":
            # A text-only board plan may not silently discard an attached lesson
            # asset, or overwrite a source whose markup could not be fully observed.
            import json
            summary=(lesson.latest or {}).get("lesson",{}).get("summary","")
            fields={}
            if isinstance(summary,str) and summary.startswith("Board fields: "):
                try: fields=json.loads(summary[len("Board fields: "):])
                except (ValueError, TypeError): return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
            if materials or (isinstance(fields,dict) and fields.get("format_partial")):
                return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        try:
            convert = self._converter.convert
            if snapshot.homepage_url == "https://kmong.com":
                convert = getattr(self._converter, "prepare_entire_form", convert)
            result = convert(
                ConversionRequest(
                    account_id=account_id,
                    lesson_id=lesson_id,
                    purpose=purpose,
                    latest=conversion_latest,
                    materials=materials,
                    snapshot=snapshot,
                    support=support,
                    target_url=target_url,
                    applied=applied,
                    supplement=supplement or {},
                    observed_fields=observed_fields,
                )
            )
        except Exception as exc:  # noqa: BLE001 - converter failures must become a target-level error, not a 500
            logger.warning("conversion failed: %s", type(exc).__name__)
            return blocked("CONVERSION_FAILED", target_url)
        if observed_fields is not None:
            result = replace(result, pins={**(result.pins or {}), "external_observation": {
                "work_id": external_observation.get("work_id"), "target_url": target_url,
                "observed_at": next(iter(times)), "fields_digest": _digest(observed_fields),
                "fields": observed_fields,
            }})
        # Source pointers are physical DB indexes, even if optional files were filtered.
        source_indexes = {m["url"]: index for index, m in enumerate(lesson.materials or [])}
        for row in result.items:
            for source in row.get("sources", []):
                pointer, quote = source.get("pointer"), source.get("quote")
                if isinstance(pointer, str) and re.fullmatch(r"/materials/\d+/url", pointer) and quote in source_indexes:
                    source["pointer"] = f"/materials/{source_indexes[quote]}/url"
        if snapshot.homepage_url == "https://kmong.com" and purpose is Purpose.UPDATE and applied is not None:
            previous=(applied.get("content") or {}).get("lesson",{})
            current=(lesson.latest or {}).get("lesson",{})
            old_title=previous.get("title")
            from app.services.preparation.engine import _kmong_category_level, UnresolvedMapping
            if isinstance(observed_fields, dict):
                old_title = observed_fields.get("KMONG-P07-F01")
                old_categories = [observed_fields.get(f"KMONG-P07-F{i:02d}") for i in (2,3,4)]
                if not all(isinstance(v, str) and v.strip() for v in old_categories):
                    old_categories = None
            else:
                try:
                    old_categories = [_kmong_category_level(i)([previous.get("keywords")]) for i in range(3)]
                except UnresolvedMapping:
                    old_categories = None
            predicted = {row["field_id"]: row.get("value") for row in result.items
                         if row.get("status") in _INPUT_STATUSES}
            new_categories = [predicted.get(f"KMONG-P07-F{i:02d}") for i in (2,3,4)]
            if old_categories is None or (all(new_categories) and old_categories != new_categories):
                return blocked("KMONG_TITLE_CATEGORY_CHANGE_UNVERIFIED",target_url)
            if isinstance(old_title,str) and old_title!=current.get("title") and snapshot.version<7:
                return blocked("KMONG_TITLE_CATEGORY_CHANGE_UNVERIFIED",target_url)
        if (snapshot.homepage_url == "https://kmong.com" and purpose is Purpose.UPDATE
                and isinstance(self._converter, ConversionEngine) and applied is not None):
            from app.services.kmong_delta import derive_delta, derive_observed_edit, unchanged_media, MEDIA, PRICE
            if isinstance(observed_fields, dict):
                from app.services.kmong_media_delta import derive_media_edit
                media_edit=derive_media_edit(lesson,applied,result,observed_fields,material_files,snapshot.reference)
                if media_edit is not None:
                    row,guard,files=media_edit
                    from app.services.write_projection import approved_text_plan,reference_text_mappings
                    from app.adapters.browser.write_plan import compile_write_plan
                    outcome=self._project(base,purpose,replace(result,items=[row],unresolved=[],run_status="COMPLETED",readiness="READY_FOR_APPROVAL"),target_url,pins,blocked,files)
                    if outcome.basis.get("executable"):
                        b=outcome.basis
                        b["pins"].update(kmong_delta_guard=guard)
                        b["plan_items"][0].update(kmong_delta_guard=guard,expected_previous=guard["before"])
                        try:
                            cmd=WriteCommand(0,0,account_id,LinkedDetail(snapshot.platform_id,lesson_id,target_url),
                                             purpose,snapshot.version,inputs=tuple(b["plan_items"]),expected_effects=("EXTERNAL_UPDATE",))
                            compile_write_plan(cmd,snapshot.reference,own_list_links=["https://kmong.com/my-gigs/edit/"+target_url.rsplit("/",1)[-1]+"?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
                            if approved_text_plan(b,reference_text_mappings(snapshot,snapshot.platform_id)) is not None:
                                outcome.public["update_status"]="ready"
                                return self._finish(outcome.public,b,blocked,target_url)
                        except WritePlanRejected:
                            pass
                    return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
                position = next((i for i, row in enumerate(lesson.applied or []) if row == applied), None)
                if position is not None and unchanged_media(lesson.materials or [], position):
                    unresolved = [u for u in result.unresolved if u.get("target") not in MEDIA]
                    run_status, readiness = self._converter._form_readiness(unresolved)
                    result = replace(result, run_status=run_status, readiness=readiness,
                                     items=[r for r in result.items if r["field_id"] not in MEDIA],
                                     unresolved=unresolved)
                edit = derive_observed_edit(lesson, applied, result, observed_fields)
                if edit is not None:
                    rows, guard, values, position = edit
                    outcome = self._project(base, purpose, replace(result, items=rows), target_url, pins, blocked, [])
                    if outcome.basis.get("executable"):
                        b = outcome.basis
                        b["pins"].update(kmong_delta_guard=guard, kmong_delta_values=values,
                                         kmong_preserved_media_index=position)
                        for item in b["plan_items"]:
                            item.update(expected_previous=guard["before"][item["field_id"]], kmong_delta_guard=guard)
                        from app.services.write_projection import approved_text_plan, reference_text_mappings
                        from app.adapters.browser.write_plan import compile_write_plan
                        try:
                            cmd = WriteCommand(0, 0, account_id, LinkedDetail(snapshot.platform_id, lesson_id, target_url),
                                               purpose, snapshot.version, inputs=tuple(b["plan_items"]), expected_effects=("EXTERNAL_UPDATE",))
                            compile_write_plan(cmd, snapshot.reference, own_list_links=[
                                "https://kmong.com/my-gigs/edit/" + target_url.rsplit("/", 1)[-1] +
                                "?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
                            if approved_text_plan(b, reference_text_mappings(snapshot, snapshot.platform_id)) is not None:
                                outcome.public["update_status"] = "ready"
                                return self._finish(outcome.public, b, blocked, target_url)
                        except WritePlanRejected:
                            pass
                        return blocked("WRITE_PLAN_UNAVAILABLE", target_url)
            from app.services.write_projection import approved_text_plan, reference_text_mappings
            from app.adapters.browser.write_plan import compile_write_plan, kmong_title_delta_supported
            delta = derive_delta(lesson, applied, result, observed_fields)
            if delta is not None:
                row, guard, values, position = delta
                outcome = self._project(base, purpose, replace(result, items=[row]), target_url, pins, blocked, [])
                if outcome.basis.get("executable"):
                    b = outcome.basis
                    b["pins"].update(kmong_delta_guard=guard, kmong_delta_values=values,
                                     kmong_preserved_media_index=position)
                    plan_item = b["plan_items"][0]
                    plan_item.update(expected_previous=guard["before"], kmong_delta_guard=guard)
                    try:
                        if guard["field"] == PRICE:
                            cmd = WriteCommand(0, 0, account_id, LinkedDetail(snapshot.platform_id, lesson_id, target_url),
                                               purpose, snapshot.version, inputs=(plan_item,), expected_effects=("EXTERNAL_UPDATE",))
                            compile_write_plan(cmd, snapshot.reference, own_list_links=[
                                "https://kmong.com/my-gigs/edit/" + target_url.rsplit("/", 1)[-1] +
                                "?rootCategoryId=1&subCategoryId=1&thirdCategoryId=1"])
                        elif not kmong_title_delta_supported(snapshot.reference, guard["after"]):
                            raise WritePlanRejected("reference_plan_rejected")
                        if approved_text_plan(b, reference_text_mappings(snapshot, snapshot.platform_id)) is not None:
                            if isinstance(observed_fields, dict):
                                outcome.public["update_status"] = "ready"
                            return self._finish(outcome.public, b, blocked, target_url)
                    except WritePlanRejected:
                        pass
                    return blocked("WRITE_PLAN_UNAVAILABLE", target_url)
        if (snapshot.homepage_url == "https://kmong.com" and purpose is Purpose.UPDATE
                and isinstance(observed_fields, dict) and isinstance(self._converter, ConversionEngine)):
            outcome = self._project(base, purpose, result, target_url, pins, blocked, [])
            if outcome.public.get("executable"):
                if not outcome.public.get("changes"):
                    public = {**outcome.public, "executable": False, "update_status": "no_change", "effects": []}
                    return self._finish(public, {**base, "executable": False, "update_status": "no_change"}, blocked, target_url)
                return blocked("WRITE_PLAN_UNAVAILABLE", target_url,
                    message="현재 조회값과 달라진 항목 중 안전한 수정 경로가 확인되지 않은 항목이 있습니다.")
            return outcome
        if (snapshot.homepage_url == "https://kmong.com" and isinstance(self._converter, ConversionEngine)
                and any(page.get("page_url") == "https://kmong.com/my-gigs/new" for page in snapshot.reference.get("pages", []))):
            if preflight_error := self._kmong_execution_preflight(result, snapshot, account_id, lesson_id):
                result = replace(result, error=preflight_error)
        from app.adapters.browser.board import ROUTES, compile_board_plan
        if (snapshot.homepage_url == "https://hiphopplaya.com" and purpose is Purpose.UPDATE
                and isinstance(observed_fields, dict) and result.readiness == "READY_FOR_APPROVAL"
                and not result.error and not result.items and not result.unresolved):
            # Complete fresh native comparison, not an internal applied snapshot.
            public = {**base,"target_url":target_url,"executable":False,"update_status":"no_change",
                      "inputs":[],"changes":[],"missing":[],"errors":[],"effects":[]}
            return self._finish(public,{**base,"executable":False,"update_status":"no_change"},blocked,target_url)
        # These native converters explicitly report equality as a hold marker.
        # Project it as the standard no-change state only with fresh exact
        # observed fields, no other unresolved obligations, and typed equality
        # for every mapped row. No plan or external effect may be authorized.
        equality_marker = {"https://soomgo.com": "SOOMGO_QUOTE_NO_CHANGES",
                           "https://prompie.com": "PROMPIE_NO_CHANGES"}.get(snapshot.homepage_url)
        if (purpose is Purpose.UPDATE and equality_marker is not None
                and isinstance(observed_fields, dict) and not result.error
                and len(result.unresolved) == 1
                and result.unresolved[0].get("target") == equality_marker
                and result.items
                and all(r.get("status") in _INPUT_STATUSES and r.get("applied_diff") == "SAME"
                        and "applied_value" in r and r.get("value") is not None
                        and type(r["value"]) is type(r["applied_value"])
                        and r["value"] == r["applied_value"] for r in result.items)):
            public = {**base,"target_url":target_url,"executable":False,"update_status":"no_change",
                      "inputs":[],"changes":[],"missing":[],"errors":[],"effects":[]}
            return self._finish(public,{**base,"executable":False,"update_status":"no_change"},blocked,target_url)
        if snapshot.homepage_url in ROUTES and result.readiness=="READY_FOR_APPROVAL" and not result.error:
            inputs=tuple({**row, **({"expected_previous":row["applied_value"]} if "applied_value" in row else {})}
                         for row in result.items if row.get("value") is not None and row.get("status") in _INPUT_STATUSES)
            target=CreateTarget(snapshot.platform_id,lesson_id) if purpose is Purpose.CREATE else LinkedDetail(snapshot.platform_id,lesson_id,target_url)
            cmd=WriteCommand(0,0,account_id,target,purpose,snapshot.version,inputs=inputs,
                             expected_effects=(f"EXTERNAL_{purpose.value}",), locator_bindings=snapshot.locator_bindings)
            try:compile_board_plan(cmd,snapshot.reference,snapshot.homepage_url)
            except WritePlanRejected:result=replace(result,error=_error("WRITE_PLAN_UNAVAILABLE"))
        if snapshot.homepage_url == "https://prompie.com" and result.readiness == "READY_FOR_APPROVAL" and not result.error:
            from app.adapters.browser.prompie_lesson import compile_prompie_plan
            inputs=tuple({**r, **({"expected_previous":r["applied_value"]} if "applied_value" in r else {})}
                         for r in result.items if r.get("value") is not None and r.get("status") in _INPUT_STATUSES)
            target=CreateTarget(snapshot.platform_id,lesson_id) if purpose is Purpose.CREATE else LinkedDetail(snapshot.platform_id,lesson_id,target_url)
            cmd=WriteCommand(0,0,account_id,target,purpose,snapshot.version,inputs=inputs,expected_effects=(f"EXTERNAL_{purpose.value}",), locator_bindings=snapshot.locator_bindings)
            try: compile_prompie_plan(cmd,snapshot.reference,"validation")
            except WritePlanRejected:
                result=replace(result,error=_error("WRITE_PLAN_UNAVAILABLE"))
        if snapshot.homepage_url == "https://soomgo.com" and result.readiness == "READY_FOR_APPROVAL" and not result.error and not any(str(r.get("field_id","")).startswith("SOOMGO-QUOTE-") for r in result.items):
            from app.adapters.browser.soomgo_services import compile_soomgo_update, SOOMGO_WRITE_ROUTES
            inputs = tuple({**r, "expected_previous": r["applied_value"]} for r in result.items)
            cmd = WriteCommand(0, 0, account_id, LinkedDetail(snapshot.platform_id, lesson_id, target_url),
                               purpose, snapshot.version, inputs=inputs, expected_effects=("EXTERNAL_UPDATE",), locator_bindings=snapshot.locator_bindings)
            try:
                from app.services.lesson.soomgo_education_candidate import EDUCATION_RECORDS_FIELD
                if any(row.get("field_id") == EDUCATION_RECORDS_FIELD for row in inputs):
                    from app.adapters.browser.soomgo_education_write_candidate import compile_education_update
                    compile_education_update(cmd, snapshot.reference)
                else:
                    groups = compile_soomgo_update(cmd, snapshot.reference)
                    if set(groups) - set(SOOMGO_WRITE_ROUTES):
                        raise WritePlanRejected("reference_plan_rejected")
            except WritePlanRejected:
                result = replace(result, error=_error("WRITE_PLAN_UNAVAILABLE"))
        from app.services.lesson.materials import typed_material_route_matches
        if purpose in (Purpose.CREATE, Purpose.UPDATE) and not result.error and result.readiness == "READY_FOR_APPROVAL" and any(
            not typed_material_route_matches(m, [i for i in result.items if i.get("status") in _INPUT_STATUSES], snapshot.homepage_url)
            for m in materials if m.get("purpose") is not None
        ):
            result = replace(result, error=_error("MATERIALS_NOT_SUPPORTED"))
        if needs_material_exclusion:
            result = replace(result, error=_error("MATERIALS_NOT_SUPPORTED"))
        outcome = self._project(base, purpose, result, target_url, pins, blocked, material_files)
        if needs_material_exclusion:
            outcome.public["material_exclusion_available"] = True
        if omitted_count:
            outcome.public["omitted_material_count"] = omitted_count
            if outcome.basis.get("executable"):
                outcome.basis["omitted_material_count"] = omitted_count
            if omitted_materials:
                outcome.public["omitted_materials"] = omitted_materials
                if outcome.basis.get("executable"):
                    outcome.basis["omitted_materials"] = omitted_materials
        if outcome.basis.get("executable") and isinstance(self._converter, ConversionEngine):
            # W01 must compile the exact same projection and check material authority used at W03.
            from app.services.write_projection import approved_text_plan, reference_text_mappings
            from app.services.lesson.materials import approved_material_routes_match
            approved_plan=approved_text_plan(outcome.basis, reference_text_mappings(snapshot, snapshot.platform_id))
            if snapshot.homepage_url=="https://soomgo.com" and approved_plan is not None and any(str(i.get("field_id","")).startswith("SOOMGO-QUOTE-") for i in approved_plan.inputs):
                from app.adapters.browser.soomgo_quote import compile_quote_plan
                target=CreateTarget(snapshot.platform_id,lesson_id) if purpose is Purpose.CREATE else LinkedDetail(snapshot.platform_id,lesson_id,target_url)
                cmd=WriteCommand(0,0,account_id,target,purpose,snapshot.version,inputs=approved_plan.inputs,
                    expected_effects=("EXTERNAL_"+purpose.value,),locator_bindings=snapshot.locator_bindings)
                try:compile_quote_plan(cmd,snapshot.reference)
                except WritePlanRejected:approved_plan=None
            if (approved_plan is None
                    or not approved_material_routes_match(lesson.materials or [], outcome.basis,
                                                          purpose.value, snapshot.homepage_url)):
                public = {**outcome.public, "executable": False, "effects": [],
                          "errors": [*outcome.public["errors"], _error("WRITE_PLAN_UNAVAILABLE")]}
                basis = {**base, "executable": False, "missing": public["missing"], "errors": public["errors"]}
                return self._finish(public, basis, blocked, target_url)
        if pending_cleanup is not None and outcome.public.get("executable"):
            public={**outcome.public,"executable":False,"effects":[],"prompie_cleanup_required":pending_cleanup,
                    "errors":[_error("PROMPIE_SERVICE_CLEANUP_REQUIRED",message="서비스 등록 준비를 이어서 완료해야 합니다.")]}
            return self._finish(public,{**base,"executable":False,"errors":public["errors"]},blocked,target_url)
        if required_service is not None and outcome.public.get("executable"):
            public = {**outcome.public, "executable": False, "effects": [],
                      "prompie_service_required": required_service,
                      "errors": [_error("PROMPIE_SERVICE_REGISTRATION_REQUIRED", message="레슨 카테고리에 맞는 서비스를 먼저 등록해야 합니다.")]}
            return self._finish(public, {**base, "executable": False, "errors": public["errors"]}, blocked, target_url)
        if purpose is Purpose.UPDATE and isinstance(observed_fields, dict) and outcome.public.get("executable"):
            outcome.public["update_status"] = "ready"
        return self._finish(outcome.public, outcome.basis, blocked, target_url)

    def _prepare_price_update(self, base, lesson, snapshot, applied, target_url, pins, recovery, blocked):
        """Explicit delta scope: convert/validate the requested field and its identity only."""
        from app.services.kmong_reconcile import IDENTITY, PRICE, price_values, narrow_price_plan, _patched_packages
        if not isinstance(self._converter,ConversionEngine):
            return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        result=self._converter.convert_form(lesson.latest,snapshot.platform_id,snapshot=snapshot,materials=())
        rows={row["field_id"]:row for row in result.items}
        keys=(PRICE,*IDENTITY)
        if (result.error or any(k not in rows or rows[k].get("status") not in _INPUT_STATUSES
                or rows[k].get("when_runtime_checks") or rows[k].get("value") is None for k in keys)):
            return blocked("WRITE_PLAN_UNAVAILABLE",target_url,
                message="저장된 레슨의 금액·상품 식별 정보를 정확히 변환할 수 없습니다. 레슨의 금액 입력과 상품명을 확인해 주세요.")
        fields={k:rows[k]["value"] for k in IDENTITY}
        row=rows[PRICE]
        price=row["value"]
        if (not price_values(price) or fields!=recovery["witness"]["fields"]
                or recovery["reference_row_id"]!=snapshot.row_id or recovery["reference_version"]!=snapshot.version
                or _patched_packages(applied,fields,price) is None):
            return blocked("EXTERNAL_SCOPE_UNRESOLVED",target_url,
                message="선택 수정은 동일한 한 개 상품의 금액만 지원합니다. 실제 등록물의 제목·카테고리·상품명과 레슨을 비교해 주세요.")
        public={**base,"target_url":target_url,"executable":False,
                "inputs":[{"field_id":PRICE,"label":row["field_name"],"value":price}],
                "changes":[],"missing":[],"errors":[],"effects":[]}
        if price==recovery["witness"]["price"]:
            public["update_status"]="no_change"
            return self._finish(public,{**base,"executable":False},blocked,target_url)
        blob=(result.pins or {}).get("rules_blob")
        if not isinstance(blob,str) or not blob:return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        pins={**pins,"rules_blob":blob,"desired_identity":fields}
        basis={**base,"executable":True,"target_url":target_url,"pins":pins,"effects":["EXTERNAL_UPDATE"],
               "plan_items":[{"label":row["field_name"],**{k:row.get(k) for k in _PLAN_KEYS}}],
               "material_files":[],"changes":[]}
        narrowed=narrow_price_plan(basis,recovery,applied)
        if narrowed is None:return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        from app.services.write_projection import approved_text_plan, reference_text_mappings
        if approved_text_plan(narrowed,reference_text_mappings(snapshot,snapshot.platform_id)) is None:
            return blocked("WRITE_PLAN_UNAVAILABLE",target_url)
        public.update(executable=True,update_status="ready",changes=narrowed["changes"],effects=narrowed["effects"])
        return self._finish(public,narrowed,blocked,target_url)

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
                code = str(entry.get("reason_code", "UNRESOLVED"))
                message = str(entry.get("detail") or _MESSAGES.get(code, "이 항목의 준비 조건을 확인하지 못했습니다."))
                error = _error(code, field_id=field_id, message=f"{label}: {message}")
                if entry.get("lesson_path"):
                    error["lesson_path"] = str(entry["lesson_path"])
                errors.append(error)
        usable = [
            i
            for i in result.items
            if i.get("value") is not None and i.get("status") in _INPUT_STATUSES
        ]
        unknown_updates = [
            i for i in usable
            if purpose is Purpose.UPDATE and i.get("applied_diff") not in ("CHANGED", "SAME")
        ]
        for i in unknown_updates:
            errors.append(_error(
                "CURRENT_VALUE_UNKNOWN",
                field_id=i["field_id"],
                message=f"{i.get('field_name', i['field_id'])}: 현재 값을 확인하지 못해 수정할 수 없습니다.",
            ))
        executable_items = [
            i for i in usable
            if purpose is not Purpose.UPDATE or i.get("applied_diff") == "CHANGED"
        ]
        inputs = [
            {
                "field_id": i["field_id"],
                "label": i.get("field_name", i["field_id"]),
                "value": i["value"],
            }
            for i in executable_items
        ]
        changes = []
        if purpose is Purpose.UPDATE:
            for i in usable:
                if i.get("applied_diff") == "CHANGED":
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
        routes = []
        for i in executable_items:
            if i.get("value_type") not in ("file", "file[]"):
                continue
            if i.get("row_bindings"):
                routes.extend({"field_id":i["field_id"],"label":f"커리큘럼 {row['row_index']+1}번째 항목 이미지",
                               "urls":[row["url"]]} for row in i["row_bindings"])
            else:
                routes.append({"field_id": i["field_id"], "label": i.get("field_name", i["field_id"]),
                               "urls": i["value"] if isinstance(i["value"], list) else [i["value"]]})
        if routes:
            public["material_routes"] = routes
        if purpose in (Purpose.CREATE, Purpose.UPDATE):
            fields = [i["supplement_field"] for i in result.items if i.get("supplement_field")]
            if fields:
                public["supplement_fields"] = fields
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
                **({"row_bindings":i["row_bindings"]} if i.get("row_bindings") else {}),
                **({"expected_previous": i["applied_value"]} if purpose is Purpose.UPDATE and (str(i.get("field_id", "")).startswith(("PROMPIE-P18-","SOOMGO-QUOTE-")) or i.get("field_id") == "SOOMGO-EDUCATION-RECORDS") and "applied_value" in i else {}),
                **({"expected_previous": i["applied_value"]} if purpose is Purpose.UPDATE and (i.get("field_id")=="KMONG-P07-F01" or str(i.get("field_id","")).startswith(("HIPHOPLE-","HIPHOPPLAYA-","SOOMGO-"))) and i.get("applied_diff")=="CHANGED" and isinstance(i.get("applied_value"),str) else {}),
            }
            for i in executable_items
        ]
        rules_blob = (result.pins or {}).get("rules_blob")
        if isinstance(rules_blob, str) and rules_blob:
            pins = {**pins, "rules_blob": rules_blob}
        if type((result.pins or {}).get("selected_package_index")) is int:
            pins = {**pins, "selected_package_index": result.pins["selected_package_index"]}
        if isinstance((result.pins or {}).get("external_observation"), dict):
            pins = {**pins, "external_observation": result.pins["external_observation"]}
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
