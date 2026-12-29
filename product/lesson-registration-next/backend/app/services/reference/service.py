"""Reference module P1/P2 + getSupport (INTERNAL-CONTRACT-RESOLUTION §1, §8; SEQUENCE-CONTRACT-CLOSURE P01).

- Stable platform_id = earliest retained row id in the exact homepage_url group, *including* null-reference rows;
  it never moves when a reference first appears. Historical row ids resolve to the same anchor.
- Current generation = row with the maximum valid reference.version in the group; none -> unverified.
- SupportFacts per purpose come from a SupportPolicy over the pinned generation. The exact projection from
  Reference to purpose support is still pending in the baseline ("exact procedure projection pending"), so the
  default policy reports `unverified` (evidence absent) — never inferred support. Only `supported` enables execution.
P3/P4 (monitoring, guarded version insert) belong to S01/S02 and are implemented with them.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from app.ports.types import PlatformRow, Purpose, Target
from app.ports.uow import UnitOfWorkFactory
from app.services.errors import NotFound, ServiceError
from app.services.operations.digest import canonical_digest
from app.services.transaction import run_read

PURPOSES = ("CREATE", "READ", "UPDATE", "DELETE", "IMPORT")


class ReferenceMissing(ServiceError):
    """Platform has no reference generation; use is blocked (reference_missing -> block_use)."""


@dataclass(frozen=True)
class SupportFacts:
    availability: str  # supported | unsupported | unverified
    reason_code: str | None


@dataclass(frozen=True)
class ReferenceSnapshot:
    platform_id: int  # stable anchor id (public)
    row_id: int  # generation row id (internal)
    version: int
    digest: str
    reference: dict[str, Any]
    homepage_url: str | None = None  # platform group key (rules blob lookup)


@dataclass(frozen=True)
class PlatformGroup:
    anchor_id: int
    homepage_url: str
    rows: tuple[PlatformRow, ...]
    current: PlatformRow | None

    @property
    def name(self) -> str:
        return (self.current or self.rows[0]).name


class SupportPolicy:
    def facts(
        self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None
    ) -> SupportFacts:
        raise NotImplementedError


class NoEvidenceSupport(SupportPolicy):
    """Default until the Reference -> purpose support projection is defined: evidence absent => unverified."""

    def facts(
        self, anchor: int, row: PlatformRow, purpose: Purpose, target: Target | None = None
    ) -> SupportFacts:
        return SupportFacts("unverified", "support_evidence_missing")


def _version(row: PlatformRow) -> int | None:
    version = (row.reference or {}).get("version")
    return (
        version
        if isinstance(version, int) and not isinstance(version, bool) and version >= 1
        else None
    )


def group_platforms(rows: Iterable[PlatformRow]) -> list[PlatformGroup]:
    by_url: dict[str, list[PlatformRow]] = defaultdict(list)
    for row in rows:
        by_url[row.homepage_url].append(row)
    groups = []
    for url, members in by_url.items():
        members.sort(key=lambda r: r.id)
        versioned = [r for r in members if _version(r) is not None]
        current = max(versioned, key=lambda r: (_version(r), r.id)) if versioned else None
        groups.append(PlatformGroup(members[0].id, url, tuple(members), current))
    return sorted(groups, key=lambda g: g.anchor_id)


class ReferenceService:
    def __init__(self, uow_factory: UnitOfWorkFactory, support: SupportPolicy | None = None):
        self._factory = uow_factory
        self._support = support or NoEvidenceSupport()

    def groups(self) -> list[PlatformGroup]:
        return run_read(self._factory, lambda uow: group_platforms(uow.platforms.list_all()))

    def _group(self, anchor_id: int) -> PlatformGroup:
        for group in self.groups():
            if group.anchor_id == anchor_id:
                return group
        raise NotFound()

    def anchor_of(self, row_id: int) -> int:
        for group in self.groups():
            if any(r.id == row_id for r in group.rows):
                return group.anchor_id
        raise NotFound()

    def _facts(
        self, group: PlatformGroup, purpose: Purpose, target: Target | None = None
    ) -> SupportFacts:
        if group.current is None:
            return SupportFacts("unverified", "reference_missing")
        return self._support.facts(group.anchor_id, group.current, purpose, target)

    # ---------- P1 ----------
    def list_platforms(self) -> list[dict[str, Any]]:
        return [
            {
                "platform_id": g.anchor_id,
                "name": g.name,
                "operations": {p: self._facts(g, Purpose(p)).availability for p in PURPOSES},
            }
            for g in self.groups()
        ]

    # ---------- P2 + getSupport ----------
    def snapshot(
        self, platform_id: int, purpose: Purpose, target: Target | None = None
    ) -> tuple[ReferenceSnapshot, SupportFacts]:
        group = self._group(platform_id)
        if group.current is None:
            raise ReferenceMissing()
        row = group.current
        snap = ReferenceSnapshot(
            platform_id=group.anchor_id,
            row_id=row.id,
            version=_version(row),
            digest=canonical_digest(row.reference),
            reference=row.reference,
            homepage_url=group.homepage_url,
        )
        return snap, self._facts(group, purpose, target)
