"""Explicit mock Runtime binding. The caller supplies a restricted approved-asset reader.

The reader is per accepted registration. R03 must enforce owner/lease authorization
inside that reader. No STORE, filesystem path or raw browser is exposed to the adapter.
"""
import hashlib
from dataclasses import replace
from uuid import UUID

from lesson_registration.app.errors import AppError

from .adapter import KmongAdapter
from .errors import KmongError
from .page import KmongContext, NavigationUnknown, PageStructureError, PageView
from .profile import PROFILE_ID


class _ReviewPermitDenied(Exception):
    """The final permit check rejected this submission before dispatch."""


def execute_review_submission(adapter: KmongAdapter, context: KmongContext, operation: dict) -> dict:
    """Execute K6 at the R03 report boundary with the current request's permit check."""
    if operation.get("step_id") != "K6":
        raise ValueError("review submission requires the K6 operation")
    permit_check = context.permit_check
    if permit_check is None:
        raise ValueError("review submission requires permit_check")

    def check():
        try:
            permit_check()
        except AppError as error:
            if error.code not in ("AUTH_REQUIRED", "PERMISSION_DENIED"):
                raise
            raise _ReviewPermitDenied from error

    try:
        outcome = adapter.perform(replace(context, permit_check=check), operation)
    except _ReviewPermitDenied:
        return {"attempted": False, "outcome": "NOT_REACHED"}

    return {
        "attempted": True,
        "outcome": "RETURNED",
        "evidence_ref": outcome.evidence[0]["evidence_id"],
    }


class KmongReviewExecutor:
    """R03 EFFECT port for an already prepared K6 submission in the local MOCK.

    The composition supplies a resolver that binds the access generation, attempt
    and frozen approval to the prepared KmongContext.
    """

    def __init__(self, adapter, resolve_context):
        self._adapter = adapter
        self._resolve_context = resolve_context

    def execute(self, request):
        if (request.get("environment"), request.get("platform_id"), request.get("kind"),
                request.get("operation")) != ("MOCK", "PL01", "EFFECT", "REGISTER"):
            raise ValueError("expected a Kmong MOCK registration effect")
        access = request["access"]
        if not access["access_id"] or type(access["generation"]) is not int or access["generation"] < 1:
            raise ValueError("expected the active access generation")
        if not request["attempt_id"]:
            raise ValueError("expected the claimed attempt ID")
        permit_check = request["permit_check"]
        if not callable(permit_check):
            raise ValueError("review submission requires permit_check")

        context = self._resolve_context(request)
        operation = next(
            operation for operation in self._adapter.operations(context.accepted)
            if operation["step_id"] == "K6"
        )
        return execute_review_submission(
            self._adapter, replace(context, permit_check=permit_check), operation
        )


class KmongSubmissionObserver:
    """Read a submitted MOCK product through its authorized, attempt-bound session.

    The resolver must check current read authorization for the exact access ID,
    generation and attempt. Return None when that binding cannot be established.
    The evidence recorder persists the readback and returns its UUID.
    """

    def __init__(self, adapter, resolve_context, record_evidence):
        self._adapter = adapter
        self._resolve_context = resolve_context
        self._record_evidence = record_evidence

    def observe(self, request):
        if (request.get("environment"), request.get("platform_id"), request.get("goal_key"),
                request.get("operation")) != ("MOCK", "PL01", "kmong.product", "REGISTER"):
            raise ValueError("expected a Kmong MOCK registration observation")

        empty = {"query_outcome": "BLOCKED", "native_target": None, "facts": [], "evidence_refs": []}
        access = request.get("access") or {}
        generation = access.get("generation")
        if not access.get("access_id") or type(generation) is not int or generation < 1 or not request.get("attempt_id"):
            return empty
        context = self._resolve_context(access["access_id"], generation, request["attempt_id"])
        if context is None:
            return empty

        try:
            readback = self._adapter.observe_goal(context)
        except (NavigationUnknown, PageStructureError, KmongError):
            return {**empty, "query_outcome": "ERROR"}
        if readback.verdict == "unknown":
            return {**empty, "query_outcome": "UNKNOWN"}
        if readback.verdict == "not_reached" and not readback.product_id:
            # The receipt page itself says nothing was received for this slot. That reading is kept as evidence
            # (obs.submission NOT_SUBMITTED): alone it proves nothing about a later effect, but together with an
            # explicit refusal the executor reported it lets R03 prove the failure.
            try:
                anchor = str(UUID(str(self._record_evidence(request, readback))))
            except (AppError, ValueError):
                return {**empty, "query_outcome": "ERROR"}
            source = {"kind": "MOCK", "environment": "MOCK", "revision": PROFILE_ID}
            return {"query_outcome": "RETURNED", "native_target": None, "evidence_refs": [anchor], "facts": [
                {"field_key": "obs.submission", "path": "/submission", "verdict": "PRESENT", "value": "NOT_SUBMITTED",
                 "anchor_ref": anchor, "source": source}]}
        if readback.verdict != "confirmed" or not readback.product_id:
            return {**empty, "query_outcome": "RETURNED"}

        try:
            anchor = str(UUID(str(self._record_evidence(request, readback))))
        except (AppError, ValueError):
            return {**empty, "query_outcome": "ERROR"}
        source = {"kind": "MOCK", "environment": "MOCK", "revision": PROFILE_ID}
        facts = [
            {"field_key": key, "path": path, "verdict": "PRESENT", "value": value,
             "anchor_ref": anchor, "source": dict(source)}
            for key, path, value in (
                ("obs.submission", "/submission", "SUBMITTED"),
                ("obs.title", "/title", readback.observed_title),
                ("obs.native_id", "/native_id", readback.product_id),
            )
        ]
        return {"query_outcome": "RETURNED",
                "native_target": {"kind": "PRODUCT", "native_object_key": readback.product_id},
                "facts": facts, "evidence_refs": [anchor]}


class ApprovedAssets:
    def __init__(self, refs, read):
        self._refs = {ref['asset_id']: dict(ref) for ref in refs}
        self._read = read

    def read(self, asset_id, digest):
        ref = self._refs.get(asset_id)
        if ref is None or ref['digest'] != digest:
            raise KmongError('PERMISSION_DENIED', 'asset is outside accepted scope', 'absent')
        try:
            data = self._read(asset_id)
        except Exception:
            raise KmongError('PERMISSION_DENIED', 'approved asset could not be read', 'absent') from None
        if (not isinstance(data, bytes) or len(data) != ref['bytes']
                or hashlib.sha256(data).hexdigest() != digest):
            raise KmongError('VALIDATION_FAILED', 'approved asset bytes differ', 'absent')
        return data


def mock_runtime_binding(origin, approved_reader_for_scope=None, *, approved_reader_for_worker=None,
                         binding_version="legacy", permit_check_for_worker=None):
    """Build a PlatformBinding when the remote package is present.

    Production mock composition uses
    ``approved_reader_for_worker(store_context) -> read(asset_id)`` so R03 can
    authorize each read against the current registration, owner and lease.
    ``approved_reader_for_scope`` remains available for isolated legacy fixtures.
    Both STORE and this binding must explicitly select the same binding_version.
    A supplied permit_check_for_worker returns a check for the current execution.
    """
    from lesson_registration.remote import Identity, PlatformBinding
    if (approved_reader_for_scope is None) == (approved_reader_for_worker is None):
        raise ValueError('exactly one restricted asset reader factory is required')

    if permit_check_for_worker is not None and approved_reader_for_worker is None:
        raise ValueError('permit check requires runtime worker context')

    def identify(page):
        view = page.goto('/home')
        account = view.one('account_ref')
        return Identity(account, account) if view.page == 'home' and account else None

    def resolve_target(page, identity):
        from urllib.parse import quote
        view = page.goto('/slots/' + quote(identity['slot_ref'], safe='') + '/receipt')
        if view.one('account_ref') != identity['external_account_ref']:
            return 'ambiguous', 'account not verified'
        if view.page == 'receipt_absent':
            return 'new', 'no receipt observed'
        if view.page == 'receipt':
            return 'existing', 'receipt observed'
        return 'ambiguous', 'target not resolved'

    def make_context(accepted, page, now):
        if approved_reader_for_scope is None:
            raise ValueError('worker-bound reader requires runtime worker context')
        assets = ApprovedAssets(accepted['scope']['assets'], approved_reader_for_scope(accepted))
        return KmongContext(accepted, page, assets, now)

    def make_worker_context(accepted, page, now, store_context):
        assets = ApprovedAssets(accepted['scope']['assets'], approved_reader_for_worker(store_context))
        permit_check = None
        if permit_check_for_worker is not None:
            permit_check = permit_check_for_worker(store_context)
            if not callable(permit_check):
                raise TypeError('worker permit check must be callable')
        return KmongContext(accepted, page, assets, now, permit_check=permit_check)

    return PlatformBinding(PROFILE_ID, origin, '/login', identify, resolve_target,
                           KmongAdapter(binding_version=binding_version), make_context,
                           unknown_exc=NavigationUnknown, structure_exc=PageStructureError,
                           view_factory=PageView,
                           make_worker_context=make_worker_context if approved_reader_for_worker else None)
