"""R03 composition of the R05 read-only browser adapter for create_runtime_app.

- Read profiles come from the stored Platform References on every lookup, so a newly loaded or saved generation is
  used without a restart (`read_profiles` asks to be rebuilt after a change).
- SESSION-LIFECYCLE-CONTRACT-V01: a platform login is retained in a persistent profile only with explicit
  `background_access` consent; otherwise the browser uses a temporary profile that is discarded when it closes.
- The adapter only observes. External writes stay disabled in the adapter itself (TASK-078).
"""
from collections.abc import Callable, Iterator, Mapping

from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.reference_profile import ReferenceMismatch, read_profile, read_profiles
from app.adapters.browser.session import ContextOpener
from app.ports.types import JsonObject
from app.ports.uow import UnitOfWork
from app.services.transaction import run_read


class StoredReadProfiles(Mapping[int, ReadProfile]):
    def __init__(self, factory: Callable[[], UnitOfWork], roles: Mapping[str, JsonObject]):
        self._factory = factory
        from app.services.reference.service import DISCONTINUED_PLATFORM_ORIGINS, SUSPENDED_PLATFORM_ORIGINS
        self._roles = {origin: role for origin, role in roles.items()
                       if origin not in DISCONTINUED_PLATFORM_ORIGINS | SUSPENDED_PLATFORM_ORIGINS}

    def _current(self) -> dict[int, ReadProfile]:
        return run_read(self._factory, lambda uow: read_profiles(uow.platforms.list_all(), self._roles))

    def for_reference(self, platform_id: int, reference: JsonObject) -> ReadProfile:
        """One exact current generation, never a profile rebuilt from a different version."""
        from app.services.reference.service import group_platforms
        def load(uow):
            group = next((g for g in group_platforms(uow.platforms.list_all()) if g.anchor_id == platform_id), None)
            if (group is None or group.current is None or group.current.reference != reference
                    or group.homepage_url not in self._roles):
                raise ReferenceMismatch("pinned ReadProfile generation is no longer current")
            return read_profile(platform_id, group.homepage_url, reference, self._roles[group.homepage_url])
        return run_read(self._factory, load)

    def __getitem__(self, platform_id: int) -> ReadProfile:
        return self._current()[platform_id]

    def __iter__(self) -> Iterator[int]:
        return iter(self._current())

    def __len__(self) -> int:
        return len(self._current())


def consent_opener(factory: Callable[[], UnitOfWork], *, persistent: ContextOpener,
                   temporary: ContextOpener) -> ContextOpener:
    """Choose the profile per open from the account's current consent; unknown or retired accounts never keep one."""
    def keeps_profile(uow: UnitOfWork, account_id: int) -> bool:
        account = uow.accounts.get(account_id)
        return (account is not None and account.retired_at is None
                and account.settings.get("background_access") is True)

    def open_context(pw, account_id: int, platform_anchor: int, work_record_id: int | None, allowed_hosts):
        keep = run_read(factory, lambda uow: keeps_profile(uow, account_id))
        chosen = persistent if keep else temporary
        return chosen(pw, account_id, platform_anchor, work_record_id, allowed_hosts)

    def open_existing(pw, account_id: int, platform_anchor: int, work_record_id: int | None, allowed_hosts):
        keep = run_read(factory, lambda uow: keeps_profile(uow, account_id))
        existing = getattr(persistent, "open_existing", None)
        if not keep or not callable(existing):
            raise PermissionError("retained profile unavailable")
        return existing(pw, account_id, platform_anchor, work_record_id, allowed_hosts)

    open_context.open_existing = open_existing
    return open_context
