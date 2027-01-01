"""Exact, reviewed reference generations for the development release.

This maintenance migration appends immutable rows; it never edits a reference,
changes is_supported, or admits an external write. Older images may fail closed
against newer references after rollback; keep historical generations intact.
"""
from collections.abc import Callable

from app.adapters.platform_seed import PlatformSeed, load_seeds
from app.ports.outcome import CommitOutcome
from app.ports.uow import UnitOfWork
from app.services.operations.digest import canonical_digest

# Exact generations independently verified by local owner CRUD and read tests.
REVIEWED_RELEASE_PINS = {
    "https://kmong.com": (15, "6daeb1ae20aac6697884550c9dda6ca01ff4c08917c9f2ce76b842741fcbeda3"),
    "https://soomgo.com": (6, "a71489d3842840509d6c5109fd663dd95a6ff1130e2c22d21b2101b4eddae59b"),
    "https://prompie.com": (4, "ae1be9bcb02c8ed7ca2dafcc6a4ae8ee4b0e5bb735ceca3905eefac13a6e8a67"),
    "https://hiphopplaya.com": (3, "38260af74e11ebd1cde1d088283ccf0dc8343ce477ea451ab284444c139768ad"),
}


def load_reviewed_release_seeds() -> tuple[PlatformSeed, ...]:
    from app.adapters.browser.soomgo_quote import load_active_quote_reference

    seeds = []
    for seed in load_seeds():
        if seed.homepage_url not in REVIEWED_RELEASE_PINS:
            continue
        reference = (
            load_active_quote_reference() if seed.key == "soomgo" else seed.reference
        )
        pin = REVIEWED_RELEASE_PINS[seed.homepage_url]
        if (reference.get("version"), canonical_digest(reference)) != pin:
            raise RuntimeError(f"reviewed release reference pin mismatch: {seed.key}")
        seeds.append(PlatformSeed(seed.key, seed.name, seed.homepage_url, reference))
    if {seed.homepage_url for seed in seeds} != set(REVIEWED_RELEASE_PINS):
        raise RuntimeError("reviewed release reference inventory mismatch")
    return tuple(seeds)


def append_reviewed_release_references(
    factory: Callable[[], UnitOfWork],
) -> dict[str, str]:
    """Atomically activate reviewed newer generations, preserving prior rows.

    Same-version conflicts, an unreviewed higher generation, malformed stored
    versions, and an uncertain commit block release. All four reference locks
    are held before validation/insertion so no subset can be committed.
    """
    seeds = load_reviewed_release_seeds()
    with factory() as uow:
        for seed in sorted(seeds, key=lambda s: s.homepage_url):
            uow.lock_scope("reference:" + seed.homepage_url)
        pending = []
        result = {}
        for seed in seeds:
            group = uow.platforms.list_group(seed.homepage_url)
            desired = seed.reference["version"]
            exact = False
            for row in group:
                if row.reference is None:
                    continue
                version = row.reference.get("version")
                if type(version) is not int or version < 1 or version > desired:
                    raise RuntimeError(f"unreviewed stored reference generation: {seed.key}")
                if version == desired:
                    if row.reference != seed.reference:
                        raise RuntimeError(f"conflicting reviewed reference generation: {seed.key}")
                    exact = True
            if exact:
                result[seed.key] = "unchanged"
            else:
                pending.append((seed, min((row.id for row in group), default=0)))
        for seed, anchor in pending:
            row = uow.platforms.insert_reference_version(
                anchor, seed.homepage_url, seed.name, seed.reference
            )
            if row is None or row.reference != seed.reference:
                raise RuntimeError(f"reviewed reference insertion failed: {seed.key}")
            result[seed.key] = "inserted"
        if pending and uow.commit() is not CommitOutcome.COMMITTED:
            raise RuntimeError("reviewed reference migration commit not confirmed")
        return result
