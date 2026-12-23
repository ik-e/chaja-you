"""R05 read-only browser adapter (Playwright). Imports Playwright, so compose it only where it is installed."""

from app.adapters.browser.profile import STATUS_FIELDS, ReadProfile
from app.adapters.browser.reader import GuardLog, PlaywrightReadAdapter, install_read_only_guard
from app.adapters.browser.session import (
    CHROME_ARGS,
    BrowserSettings,
    ephemeral_opener,
    network_lock_args,
    profile_opener,
    settings_from_env,
)
from app.adapters.profile_store import FileSystemProfileStore, ProfileBusy, ProfileStoreError

__all__ = [
    "CHROME_ARGS",
    "STATUS_FIELDS",
    "BrowserSettings",
    "FileSystemProfileStore",
    "GuardLog",
    "PlaywrightReadAdapter",
    "ProfileBusy",
    "ProfileStoreError",
    "ReadProfile",
    "ephemeral_opener",
    "install_read_only_guard",
    "network_lock_args",
    "profile_opener",
    "settings_from_env",
]
