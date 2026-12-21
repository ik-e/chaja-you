"""Mock remote-browser adapters over an in-memory fake platform (no browser, no network, no real accounts).

Purpose: let R03/R04 and integration tests exercise D8/D1/D4-D6 behaviour, including the hard cases:
- an effect that happened but whose response was lost (EffectState.UNKNOWN),
- one committed claim = at most one attempt (a second execute with the same claim never reaches the platform),
- stop before any effect when the claim cannot be verified.
Only observed facts cross the port; nothing here stores credentials, cookies or raw page data.
"""
import itertools
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta

from app.ports.external import (AccessObservation, AttemptEvidence, EffectState, FieldState, ObservationEvidence,
                                ObservationScope, ObservationStatus, ObservedField, Tri, ViewerGrant, WriteCommand)
from app.ports.types import CreateTarget, ExternalDetail, JsonObject, LinkedDetail, PlatformList, Purpose, Target


def _now() -> datetime:
    return datetime.now(UTC)


@dataclass
class FakeListing:
    url: str
    owner: int                # account the listing belongs to on the fake platform
    content: JsonObject


@dataclass
class FakePlatform:
    """One fake external platform. `login` per account: 'ok' | 'login_required' | 'denied' | 'wrong_account'."""
    platform_id: int
    base_url: str = "https://fake-platform.invalid"
    login: dict[int, str] = field(default_factory=dict)
    listings: dict[str, FakeListing] = field(default_factory=dict)
    fault: str | None = None  # next execute: 'lose_response' | 'reject' | 'down'
    _seq: itertools.count = field(default_factory=lambda: itertools.count(1))

    def new_url(self) -> str:
        return f"{self.base_url}/{self.platform_id}/items/{next(self._seq)}"

    def owned(self, account_id: int) -> list[FakeListing]:
        return [x for x in self.listings.values() if x.owner == account_id]


class FakePlatformWorld:
    def __init__(self, *platforms: FakePlatform) -> None:
        self.platforms = {p.platform_id: p for p in platforms}
        self.effects: list[tuple[int, str, str]] = []   # (claim_record_id, purpose, url) actually applied

    def get(self, platform_id: int) -> FakePlatform | None:
        return self.platforms.get(platform_id)


_PURPOSE_ACTION = {Purpose.CREATE: "CREATE_EXTERNAL", Purpose.UPDATE: "UPDATE_EXTERNAL", Purpose.DELETE: "DELETE_EXTERNAL"}


def operations_claim_verifier(uow_factory) -> Callable[[WriteCommand], bool]:
    """Verify the committed claim row (V12 operations) before any effect: owner, claim flag, action for purpose."""
    def verify(command: WriteCommand) -> bool:
        with uow_factory() as uow:
            row = uow.operations.get(command.claim_record_id)
        return (row is not None and row.type.value == "TASK" and row.account_id == command.account_id
                and row.data.get("execution_claim") is True and row.action == _PURPOSE_ACTION.get(command.purpose))
    return verify


def _platform_id(target: Target) -> int:
    return target.platform_id


class MockAccessProbe:
    def __init__(self, world: FakePlatformWorld) -> None:
        self._w = world

    def observe_access(self, account_id: int, target: Target, purpose: Purpose,
                       work_record_id: int | None = None) -> AccessObservation:
        p = self._w.get(_platform_id(target))
        if p is None or p.fault == "down":
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "platform_unreachable")
        state = p.login.get(account_id, "login_required")
        if state == "ok":
            return AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.YES, _now())
        if state == "wrong_account":
            return AccessObservation(Tri.NO, Tri.YES, Tri.NO, Tri.UNKNOWN, _now(), "account_mismatch")
        if state == "denied":
            return AccessObservation(Tri.NO, Tri.YES, Tri.YES, Tri.NO, _now(), "permission_denied")
        return AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "login_required")


class MockExternalCommands:
    def __init__(self, world: FakePlatformWorld, claim_verifier: Callable[[WriteCommand], bool]) -> None:
        self._w = world
        self._verify = claim_verifier
        self._used_claims: set[int] = set()

    # ------------------------------------------------------------ D1 read-only
    def observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                work_record_id: int | None = None) -> ObservationEvidence:
        p = self._w.get(_platform_id(target))
        if p is None or p.fault == "down":
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(), reason_code="platform_unreachable")
        if p.login.get(account_id) != "ok":
            return ObservationEvidence(target, scope, ObservationStatus.AUTH_REQUIRED, observed_at=_now())
        if isinstance(target, PlatformList):
            items = [{"url": x.url, "title": x.content.get("title")} for x in p.owned(account_id)]
            return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, items=items, observed_at=_now())
        if isinstance(target, (LinkedDetail, ExternalDetail)):
            item = p.listings.get(target.url)
            if item is None or item.owner != account_id:
                return ObservationEvidence(target, scope, ObservationStatus.NOT_FOUND, observed_at=_now())
            fields = [ObservedField(k, FieldState.PRESENT, v) for k, v in sorted(item.content.items())]
            return ObservationEvidence(target, scope, ObservationStatus.CONFIRMED, items=[{"url": item.url}], fields=fields,
                                       observed_at=_now())
        return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(), reason_code="unsupported_target")

    # ------------------------------------------------------------ D4/D5/D6 effect-capable
    def execute(self, command: WriteCommand, reference: JsonObject) -> AttemptEvidence:
        def stop(reason: str) -> AttemptEvidence:
            return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code=reason)

        if command.claim_record_id in self._used_claims:
            return stop("claim_already_attempted")        # never a second attempt for the same claim
        if not self._verify(command):
            return stop("claim_unverified")
        p = self._w.get(_platform_id(command.target))
        if p is None or p.fault == "down":
            return stop("platform_unreachable")
        if p.login.get(command.account_id) != "ok":
            return stop("auth_required")
        self._used_claims.add(command.claim_record_id)     # from here on an effect is possible
        fault, p.fault = p.fault, None
        if fault == "reject":
            return AttemptEvidence(EffectState.FAILED, command.claim_record_id, reason_code="platform_rejected")

        content: JsonObject = dict(command.inputs[0]) if command.inputs else {}
        url = self._apply(p, command, content)
        if url is None:
            return AttemptEvidence(EffectState.FAILED, command.claim_record_id, reason_code="target_not_found")
        self._w.effects.append((command.claim_record_id, command.purpose.value, url))
        if fault == "lose_response":
            return AttemptEvidence(EffectState.UNKNOWN, command.claim_record_id, reason_code="response_lost")
        observed = [ObservedField(k, FieldState.PRESENT, v) for k, v in sorted(content.items())]
        return AttemptEvidence(EffectState.CONFIRMED, command.claim_record_id, url=url,
                               effects=list(command.expected_effects), observed=observed)

    def _apply(self, p: FakePlatform, command: WriteCommand, content: JsonObject) -> str | None:
        target = command.target
        if command.purpose is Purpose.CREATE and isinstance(target, CreateTarget):
            url = p.new_url()
            p.listings[url] = FakeListing(url, command.account_id, content)
            return url
        if isinstance(target, (LinkedDetail, ExternalDetail)):
            item = p.listings.get(target.url)
            if item is None or item.owner != command.account_id:
                return None
            if command.purpose is Purpose.UPDATE:
                item.content = content
                return item.url
            if command.purpose is Purpose.DELETE:
                del p.listings[item.url]
                return item.url
        return None


class MockRemoteViewer:
    def __init__(self, base_url: str = "https://viewer.invalid") -> None:
        self._base = base_url
        self.open_grants: dict[tuple[int, int], ViewerGrant] = {}

    def open(self, account_id: int, work_record_id: int, platform_id: int, target_url: str,
             expires_at: datetime) -> ViewerGrant:
        if expires_at <= _now() or expires_at > _now() + timedelta(hours=1):
            raise ValueError("viewer grants must be short-lived")
        grant = ViewerGrant(f"{self._base}/{account_id}/{work_record_id}", platform_id, target_url, expires_at)
        self.open_grants[(account_id, work_record_id)] = grant
        return grant

    def revoke(self, account_id: int, work_record_id: int | None = None) -> None:
        for key in [k for k in self.open_grants if k[0] == account_id and (work_record_id is None or k[1] == work_record_id)]:
            del self.open_grants[key]


class MockProfileStore:
    def __init__(self) -> None:
        self.profiles: dict[tuple[int, int], int | None] = {}   # (account, anchor) -> creation_task_id
        self.work_resources: set[int] = set()

    def add(self, account_id: int, platform_anchor: int, creation_task_id: int | None) -> None:
        self.profiles[(account_id, platform_anchor)] = creation_task_id

    def exists(self, account_id: int, platform_anchor: int) -> bool:
        return (account_id, platform_anchor) in self.profiles

    def purge(self, account_id: int, platform_anchor: int | None, creation_task_id: int | None) -> Tri:
        for key, gen in list(self.profiles.items()):
            if key[0] == account_id and (platform_anchor is None or key[1] == platform_anchor):
                if creation_task_id is None or gen == creation_task_id:   # only the named generation (N07)
                    del self.profiles[key]
        return Tri.YES

    def release_work_resources(self, work_record_id: int) -> Tri:
        self.work_resources.discard(work_record_id)
        return Tri.YES

    def list_retained(self, account_id: int | None = None) -> Sequence[tuple[int, int, int | None]]:
        return sorted((a, p, g) for (a, p), g in self.profiles.items() if account_id is None or a == account_id)
