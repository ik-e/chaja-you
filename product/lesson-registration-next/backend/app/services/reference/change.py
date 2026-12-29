"""Internal P3/P4 boundary for already-normalized, fully observed Reference pages.

No observer, scheduler, model, incident closure or public endpoint is connected here.
The trusted caller must provide the pinned V12 value schema and an independent
specification/evidence verifier; the verifier is not the model's own assertion.
Only changes within the exact existing page set are supported by this increment.
"""

import logging
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

from jsonschema import Draft202012Validator

from app.services.errors import Conflict, MutationUnknown, ServiceError, Unprocessable
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import UnsafePayload, assert_safe_payload, is_safe_business_url
from app.services.reference.service import ReferenceSnapshot, group_platforms
from app.services.transaction import Lock, run_read, run_transaction

Json = dict[str, Any]
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Observation:
    status: str  # complete | partial | unknown | failed
    pages: list[Json]
    evidence: dict[str, tuple[str, ...]]  # exact page URL -> opaque, scoped evidence refs


@dataclass(frozen=True)
class ChangeResult:
    status: str  # NO_CHANGE | CHANGED | PARTIAL | UNKNOWN | FAILED | HOLD
    changed_pages: tuple[str, ...] = ()
    candidate: Json | None = None


class ReferenceChangeService:
    def __init__(
        self,
        uow_factory,
        schema: Json,
        verify: Callable[[ReferenceSnapshot, Observation, Json, tuple[str, ...]], bool],
    ):
        self._factory = uow_factory
        self._schema = Draft202012Validator({**schema, "$ref": "#/$defs/PlatformReference"})
        self._verify = verify

    def _valid(self, value: Json) -> bool:
        try:
            assert_safe_payload(value)
            canonical_digest(value)
        except (UnsafePayload, TypeError, ValueError):
            return False
        if not self._schema.is_valid(value):
            return False
        version = value["version"]
        return (
            isinstance(version, int)
            and not isinstance(version, bool)
            and all(is_safe_business_url(page["page_url"]) for page in value["pages"])
        )

    @staticmethod
    def _by_url(pages: list[Json]) -> dict[str, Json] | None:
        by_url = {page["page_url"]: page for page in pages}
        return by_url if len(by_url) == len(pages) else None

    def compare(self, base: ReferenceSnapshot, observation: Observation) -> ChangeResult:
        if observation.status != "complete":
            return ChangeResult(
                {"partial": "PARTIAL", "unknown": "UNKNOWN", "failed": "FAILED"}.get(
                    observation.status, "HOLD"
                )
            )
        # Work with copies; callers cannot change the bound candidate through the verifier.
        base, observation = deepcopy(base), deepcopy(observation)
        if (
            not self._valid(base.reference)
            or base.reference["version"] != base.version
            or canonical_digest(base.reference) != base.digest
            or not base.homepage_url
        ):
            return ChangeResult("HOLD")
        proposed = {**base.reference, "pages": observation.pages}
        if not self._valid(proposed):
            return ChangeResult("HOLD")
        old = self._by_url(base.reference["pages"])
        new = self._by_url(observation.pages)
        # New/missing pages or ambiguous identity require a separately proven scope.
        if (
            old is None
            or new is None
            or set(old) != set(new)
            or set(observation.evidence) != set(old)
        ):
            return ChangeResult("HOLD")
        if any(
            not isinstance(refs, (tuple, list))
            or not refs
            or any(not isinstance(ref, str) or not ref.strip() for ref in refs)
            for refs in observation.evidence.values()
        ):
            return ChangeResult("HOLD")
        changed = tuple(
            url for url in old if canonical_digest(old[url]) != canonical_digest(new[url])
        )
        proposed["pages"] = [
            new[url] for url in old
        ]  # stable page identity, preserve baseline page order
        if changed:
            proposed["version"] = base.version + 1
            if not self._valid(proposed):
                return ChangeResult("HOLD")
        # Structural shape alone is not proof of semantics or observation coverage.
        # A trusted independent verifier must confirm exact scope/coverage and every changed item.
        try:
            verified = self._verify(
                deepcopy(base), deepcopy(observation), deepcopy(proposed), changed
            )
        except Exception as exc:
            logger.warning("reference evidence verification failed: %s", type(exc).__name__)
            return ChangeResult("HOLD")
        if verified is not True:
            return ChangeResult("HOLD")
        return ChangeResult("CHANGED", changed, proposed) if changed else ChangeResult("NO_CHANGE")

    @staticmethod
    def _current(uow, homepage_url: str) -> ReferenceSnapshot | None:
        groups = group_platforms(uow.platforms.list_group(homepage_url))
        if len(groups) != 1 or groups[0].current is None:
            return None
        group = groups[0]
        row = group.current
        return ReferenceSnapshot(
            group.anchor_id,
            row.id,
            row.reference["version"],
            canonical_digest(row.reference),
            row.reference,
            group.homepage_url,
        )

    def save(self, base: ReferenceSnapshot, observation: Observation) -> ReferenceSnapshot:
        """P4: validate outside the transaction; serialize exact group, check basis,
        insert max+1; reconcile unknown commits and confirm current row/digest.
        Does not grant use-time support, close incidents or retry a write.
        """
        base, observation = deepcopy(base), deepcopy(observation)
        change = self.compare(base, observation)
        if change.status != "CHANGED" or change.candidate is None:
            raise Unprocessable("reference candidate not validated")
        candidate = change.candidate
        expected_digest = canonical_digest(candidate)
        homepage = base.homepage_url

        def work(uow):
            current = self._current(uow, homepage)
            if current != base:
                raise Conflict("reference basis changed")
            group = group_platforms(uow.platforms.list_group(homepage))[0]
            row = uow.platforms.insert_reference_version(
                base.platform_id, homepage, group.name, candidate
            )
            if row is None:
                raise Conflict("reference version already exists")
            if row.reference != candidate or row.homepage_url != homepage:
                raise Conflict("reference insert did not match candidate")
            return ReferenceSnapshot(
                base.platform_id,
                row.id,
                candidate["version"],
                expected_digest,
                deepcopy(candidate),
                homepage,
            )

        def reconcile(uow):
            current = self._current(uow, homepage)
            if current == base:
                return None  # same lock, absence proven
            if (
                current is not None
                and current.platform_id == base.platform_id
                and current.version == candidate["version"]
                and current.digest == expected_digest
            ):
                return current
            raise MutationUnknown()

        saved = run_transaction(
            self._factory, work, locks=[Lock.scope("reference:" + homepage)], reconcile=reconcile
        )
        try:
            confirmed = run_read(self._factory, lambda uow: self._current(uow, homepage))
        except ServiceError:
            raise MutationUnknown() from None
        if confirmed != saved:
            raise MutationUnknown()
        return confirmed
