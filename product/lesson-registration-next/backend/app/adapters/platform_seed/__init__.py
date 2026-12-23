"""Initial Platform References of the six supported platforms (R01 2026-12-22; Taling excluded).

references/{key}.json   name, homepage_url and the V12 `platforms.reference` value, stored as is.
evidence.json           where each locator comes from: live_20261222 (seen on the real page by R05, read only),
                        team_dom (id/name/class in the team's DOM records) or team_label (visible text only).
read_roles.json         which locator of the Reference the read adapter uses for which purpose.

Default loading adds the seed generation for a platform with no Reference and never touches anything else. The
explicit `--append-reviewed-version` option can append a higher immutable generation; no existing generation is
replaced (V12). `is_supported` stays false, so loading the data does not enable any platform; support is R03's
decision (`SupportPolicy`).

    python -m app.adapters.platform_seed [--check]          DB_DSN, DB_SCHEMA as for the backend
"""

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from app.ports.outcome import CommitOutcome
from app.ports.types import JsonObject
from app.ports.uow import UnitOfWork

_HERE = Path(__file__).parent
KEYS = ("kmong", "soomgo", "prompie", "mule", "hiphopplaya", "hiphople")


@dataclass(frozen=True)
class PlatformSeed:
    key: str
    name: str
    homepage_url: str
    reference: JsonObject


def load_seeds() -> tuple[PlatformSeed, ...]:
    seeds = []
    for key in KEYS:
        raw = json.loads(
            (_HERE / "references" / f"{key}.json").read_text(encoding="utf-8")
        )
        seeds.append(
            PlatformSeed(key, raw["name"], raw["homepage_url"], raw["reference"])
        )
    return tuple(seeds)


def load_evidence() -> dict[str, dict[str, str]]:
    return json.loads((_HERE / "evidence.json").read_text(encoding="utf-8"))


def load_read_roles() -> dict[str, JsonObject]:
    """homepage_url -> roles (see browser/reference_profile.py)."""
    return json.loads((_HERE / "read_roles.json").read_text(encoding="utf-8"))


def seed_platform(
    factory: Callable[[], UnitOfWork],
    seed: PlatformSeed,
    *,
    check_only: bool = False,
    append_version: bool = False,
) -> str:
    """inserted | unchanged | kept_existing | would_insert | not_committed | unknown (run again: it is safe)."""
    with factory() as uow:
        uow.lock_scope(
            "reference:" + seed.homepage_url
        )  # same key as R03 when it saves a new generation
        group = uow.platforms.list_group(seed.homepage_url)
        existing = [row for row in group if row.reference is not None]
        if existing:
            if any(row.reference == seed.reference for row in existing):
                return "unchanged"
            if not append_version:
                return "kept_existing"
            current_version = max(row.reference.get("version", 0) for row in existing)
            if seed.reference.get("version", 0) <= current_version:
                return "kept_existing"
        if check_only:
            return "would_insert"
        anchor = min((row.id for row in group), default=0)
        row = uow.platforms.insert_reference_version(
            anchor, seed.homepage_url, seed.name, seed.reference
        )
        if row is None or row.reference != seed.reference:
            return "not_committed"
        return {
            CommitOutcome.COMMITTED: "inserted",
            CommitOutcome.NOT_COMMITTED: "not_committed",
            CommitOutcome.UNKNOWN: "unknown",
        }[uow.commit()]


def seed_all(
    factory: Callable[[], UnitOfWork],
    *,
    check_only: bool = False,
    append_version: bool = False,
) -> dict[str, str]:
    """Each platform in its own transaction: one failure does not undo the others."""
    return {
        seed.key: seed_platform(
            factory, seed, check_only=check_only, append_version=append_version
        )
        for seed in load_seeds()
    }
