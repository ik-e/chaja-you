"""R03 EFFECT port for a Kmong MOCK registration: frozen approval -> accepted scope -> K1..K6.

The executor uses only what R03 froze at acceptance and what the runtime verified on the
signed-in session:

- values come from ``frozen["prepared_values"]`` unchanged (R02's typed values that the
  instructor approved). Nothing is defaulted, summarised or filled in here. Missing values
  stop the request before any page action.
- target, slot and account come from the runtime session that R03's access ID and generation
  name (``verified``). They are never taken from the request body.
- main images are read only through the composition's restricted reader and must match the
  approved asset reference (ID, digest, size).

Before each potential effect (K1..K4 draft steps and the K6 submission) the current
``permit_check`` runs. If it refuses before K6, nothing is submitted and the port reports
``{"attempted": False, "outcome": "NOT_REACHED"}``. Any other failure propagates. R03 then
records the attempt as UNKNOWN and does not retry automatically.
"""
from __future__ import annotations

import copy
import re

from lesson_registration.app.errors import AppError

from . import profile
from .adapter import KmongAdapter
from .errors import KmongError
from .page import KmongContext
from .runtime_binding import ApprovedAssets, execute_review_submission

GOAL_KEY = "kmong.product"
DRAFT_STEPS = ("K1", "K2", "K3", "K4", "K5")


class NotPrepared(ValueError):
    """The frozen approval carries no usable prepared values for this profile."""


def accepted_from_frozen(frozen: dict, verified: dict, profile_ref: dict) -> dict:
    """Build the adapter's AcceptedScope from R03's frozen approval and the verified session.

    ``verified`` = {"registration_id", "owner_ref", "target": {...}, "connection": {...}} as
    supplied by the runtime for the exact access ID and generation.
    """
    intent = frozen.get("intent") or {}
    if (intent.get("platform_id"), intent.get("operation"), intent.get("goal_key")) != ("PL01", "REGISTER", GOAL_KEY):
        raise ValueError("frozen intent is not a Kmong registration")
    if (intent.get("target") or {}).get("kind") != "NEW":
        raise ValueError("first registration needs a NEW target")
    values = frozen.get("prepared_values")
    if not isinstance(values, dict) or not values:
        raise NotPrepared("frozen approval has no prepared values")
    values = copy.deepcopy(values)
    images = values.get("main_images")
    assets = copy.deepcopy(images) if isinstance(images, list) else []

    target = dict(verified["target"])
    connection = dict(verified["connection"])
    if target.get("external_account_ref") != connection.get("account_ref"):
        raise ValueError("verified target and connection name different accounts")
    expected_ref = (profile.PLATFORM, profile.OBJECT_KIND, profile.VERSION, profile.ENVIRONMENT)
    ref = dict(profile_ref)
    if (ref.get("platform"), ref.get("object_kind"), ref.get("version"), ref.get("environment")) != expected_ref:
        raise ValueError("profile reference is not the pinned Kmong mock profile")

    scope = {
        "registration_id": verified["registration_id"],
        "profile_ref": ref,
        "values": values,
        "assets": assets,
        "target": target,
        "connection": connection,
        "procedure_ids": list(profile.STEP_IDS),
        "goal_kind": profile.GOAL_KIND,
        "approval_digest": frozen.get("scope_digest"),
    }
    return {"scope": scope, "owner_ref": verified.get("owner_ref")}


class KmongRegistrationExecutor:
    """R03 ``executor.execute`` for a first Kmong MOCK registration (K1..K6 on one session).

    ``bind_attempt(access_id, generation, attempt_id, make_context)`` comes from the runtime's
    access bindings. It must call ``make_context(scoped_page, verified)`` with the session that
    R03's access ID and generation name, and refuse a reused attempt.
    ``read_asset(asset_id) -> bytes`` is the composition's restricted approved-asset reader.
    """

    def __init__(self, bind_attempt, read_asset, now, *, profile_ref, adapter=None, read_attempt_asset=None):
        self._bind_attempt = bind_attempt
        self._read_asset = read_asset
        self._read_attempt_asset = read_attempt_asset
        self._now = now
        self._profile_ref = dict(profile_ref)
        self._adapter = adapter or KmongAdapter()

    def execute(self, request):
        if (request.get("environment"), request.get("platform_id"), request.get("kind"),
                request.get("operation"), request.get("goal_key")) != ("MOCK", "PL01", "EFFECT", "REGISTER", GOAL_KEY):
            raise ValueError("expected a Kmong MOCK registration effect")
        access = request.get("access") or {}
        generation = access.get("generation")
        if not access.get("access_id") or type(generation) is not int or generation < 1:
            raise ValueError("expected the active access generation")
        if not request.get("attempt_id"):
            raise ValueError("expected the claimed attempt ID")
        permit_check = request.get("permit_check")
        if not callable(permit_check):
            raise ValueError("registration requires permit_check")
        frozen = request["frozen"]
        read_asset = self._read_asset
        if self._read_attempt_asset is not None:
            def read_asset(asset_id):
                return self._read_attempt_asset(access["access_id"], generation, request["attempt_id"], asset_id)

        def make_context(page, verified):
            accepted = accepted_from_frozen(frozen, verified, self._profile_ref)
            assets = ApprovedAssets(accepted["scope"]["assets"], read_asset)
            return KmongContext(accepted, page, assets, self._now, permit_check=permit_check)

        try:
            context = self._bind_attempt(access["access_id"], generation, request["attempt_id"], make_context)
        except AppError as error:
            if error.code not in ("AUTH_REQUIRED", "PERMISSION_DENIED"):
                raise
            # No verified session for this access (for example the server restarted and lost it) or the attempt
            # cannot be bound: this runs before any page action, so nothing was sent. Report that, not "unknown".
            return {"attempted": False, "outcome": "NOT_REACHED"}
        operations = {op["step_id"]: op for op in self._adapter.operations(context.accepted)}
        try:
            for step_id in DRAFT_STEPS:
                op = operations[step_id]
                if op["effect_class"] == "potential_effect" and not _permitted(permit_check):
                    return {"attempted": False, "outcome": "NOT_REACHED"}
                self._adapter.perform(context, op)
            return execute_review_submission(self._adapter, context, operations["K6"])
        except KmongError as error:
            return _definite_refusal(error)


def _definite_refusal(error):
    """Turn an error that is known to have changed nothing into a report R03 can show; anything else propagates.

    ``KmongError.verdict == "absent"`` is the adapter's own statement that no effect happened. When the platform
    answered, the adapter attaches what the page returned as ``evidence`` (``_fail``): the request was sent and refused,
    so ``ERROR`` with the cause code, which R03 turns into FAILED only when an independent read also finds no receipt.
    A local check (profile values, approved asset bytes) carries no evidence: nothing was asked of the platform, so
    ``NOT_REACHED`` with the cause code. ``unknown`` or ``confirmed`` (an effect may or did happen) is never reported as
    a refusal: it propagates and R03 records unknown."""
    if error.verdict != "absent" or not re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", error.code or ""):
        raise error
    if error.evidence:
        return {"attempted": True, "outcome": "ERROR", "reason_code": error.code}
    return {"attempted": False, "outcome": "NOT_REACHED", "reason_code": error.code}


def _permitted(permit_check) -> bool:
    try:
        permit_check()
    except AppError as error:
        if error.code in ("AUTH_REQUIRED", "PERMISSION_DENIED"):
            return False
        raise
    return True
