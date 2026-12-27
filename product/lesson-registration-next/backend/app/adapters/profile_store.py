"""File-system ProfileStore: private profiles keyed by user and storage anchor (ports v0.2).

Account-scoped browser workers use reserved anchor 0 for a user's shared native
profile; positive anchors are legacy per-platform profiles and remain purgeable.
No authentication values are copied between those directories.

R01 decision 2026-12-21: authentication is kept in the user's per-platform browser profile. The cookies the user
provides (by logging in through the remote viewer) are used and refreshed by the browser itself; there is no
separate cookie store and the service never logs in on its own. When a login is needed the adapter only reports
it (AccessObservation.login_required) and R03 asks the user. This replaces the per-work temporary profiles that
followed the IMPLEMENTATION-BASELINE release-gate wording ("retained profile ... disabled until gates pass").

Layout under one private root (directories 0700, names built from integers only):
    profiles/a{account}-p{anchor}/              Chrome user-data directory for that user and platform
    profiles/a{account}-p{anchor}.json          {"creation_task_id": N}  generation of the profile (N07)
    profiles/a{account}-p{anchor}.lock          inter-process lock (flock on POSIX, msvcrt on Windows)
Deletion never follows symlinks out of the root. POSIX permissions (0700/0600) apply where the OS supports them.
"""
import json
import os
import shutil
import threading
import time
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path

from app.ports.external import Tri


try:                                    # POSIX
    import fcntl

    def _try_lock(fd: int) -> bool:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False

    def _unlock(fd: int) -> None:
        fcntl.flock(fd, fcntl.LOCK_UN)
except ImportError:                     # Windows (team development machines)
    import msvcrt

    def _try_lock(fd: int) -> bool:
        os.lseek(fd, 0, os.SEEK_SET)
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False

    def _unlock(fd: int) -> None:
        os.lseek(fd, 0, os.SEEK_SET)
        msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)


class ProfileStoreError(Exception):
    pass


class ProfileBusy(ProfileStoreError):
    """Another browser is still using this profile after the wait limit."""


class ProfileMissing(ProfileStoreError):
    """An existing-profile-only caller must not create or recreate a profile."""


class FileSystemProfileStore:
    def __init__(self, root: Path, *, lock_wait_s: float = 60.0) -> None:
        self._root = Path(root).resolve()
        self._profiles = self._root / "profiles"
        self._profiles.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(self._root, 0o700)
        os.chmod(self._profiles, 0o700)
        self._lock_wait_s = lock_wait_s
        self._meta_lock = threading.Lock()

    # ------------------------------------------------------------ paths
    @staticmethod
    def _name(account_id: int, platform_anchor: int) -> str:
        return f"a{int(account_id)}-p{int(platform_anchor)}"

    def _inside(self, path: Path) -> Path:
        if self._profiles not in path.resolve().parents:
            raise ProfileStoreError("path escapes the profile root")
        return path

    def _dir(self, account_id: int, platform_anchor: int) -> Path:
        return self._inside(self._profiles / self._name(account_id, platform_anchor))

    def _meta(self, account_id: int, platform_anchor: int) -> Path:
        return self._inside(self._profiles / f"{self._name(account_id, platform_anchor)}.json")

    def profile_dir(self, account_id: int, platform_anchor: int, creation_task_id: int | None = None) -> Path:
        """Return the user's profile for this platform, creating it (with its generation) on first use."""
        path = self._dir(account_id, platform_anchor)
        with self._meta_lock:
            if not path.is_dir():
                path.mkdir(mode=0o700)
                meta = self._meta(account_id, platform_anchor)
                meta.write_text(json.dumps({"creation_task_id": creation_task_id}), encoding="utf-8")
                os.chmod(meta, 0o600)
        return path

    def profile_dir_existing(self, account_id: int, platform_anchor: int) -> Path:
        """Return an already retained, generation-tagged profile without creating anything."""
        path = self._dir(account_id, platform_anchor)
        meta = self._meta(account_id, platform_anchor)
        with self._meta_lock:
            if path.is_symlink() or not path.is_dir() or meta.is_symlink() or not meta.is_file():
                raise ProfileMissing()
            if self._generation(account_id, platform_anchor) is None:
                raise ProfileMissing()
            return path

    @contextmanager
    def using(self, account_id: int, platform_anchor: int) -> Iterator[None]:
        """Exclusive use of one profile (Chrome cannot open a user-data directory twice), across processes."""
        lock_path = self._inside(self._profiles / f"{self._name(account_id, platform_anchor)}.lock")
        fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        locked = False
        try:
            deadline = time.monotonic() + self._lock_wait_s
            while not _try_lock(fd):
                if time.monotonic() >= deadline:
                    raise ProfileBusy("profile is in use")
                time.sleep(0.05)
            locked = True
            yield
        finally:
            if locked:
                _unlock(fd)
            os.close(fd)

    def _generation(self, account_id: int, platform_anchor: int) -> int | None:
        try:
            value = json.loads(self._meta(account_id, platform_anchor).read_text(encoding="utf-8"))["creation_task_id"]
            return None if value is None else int(value)
        except (OSError, ValueError, KeyError, TypeError):
            return None

    @staticmethod
    def _remove(path: Path) -> Tri:
        if path.is_symlink():
            path.unlink()
            return Tri.YES
        if not path.exists():
            return Tri.YES
        try:
            shutil.rmtree(path) if path.is_dir() else path.unlink()
        except OSError:
            return Tri.UNKNOWN      # partially removed: cleanup retries later
        return Tri.NO if path.exists() else Tri.YES

    @staticmethod
    def _parse(name: str) -> tuple[int, int] | None:
        if not name.startswith("a") or "-p" not in name:
            return None
        account, _, anchor = name[1:].partition("-p")
        return (int(account), int(anchor)) if account.isdigit() and anchor.isdigit() else None

    def _profile_keys(self) -> list[tuple[int, int]]:
        keys = []
        for path in sorted(self._profiles.iterdir()):
            parsed = self._parse(path.name)
            if parsed is not None:   # directory (or symlink planted in its place): extensions excluded by _parse
                keys.append(parsed)
        return keys

    # ------------------------------------------------------------ port
    def exists(self, account_id: int, platform_anchor: int) -> bool:
        path = self._profiles / self._name(account_id, platform_anchor)
        return path.is_dir() and not path.is_symlink()

    def purge(self, account_id: int, platform_anchor: int | None, creation_task_id: int | None) -> Tri:
        results = []
        for account, anchor in self._profile_keys():
            if account != int(account_id) or (platform_anchor is not None and anchor != int(platform_anchor)):
                continue
            if creation_task_id is not None and self._generation(account, anchor) != int(creation_task_id):
                continue                                         # another generation (N07): keep it
            with self.using(account, anchor):                    # never delete under a running browser
                if creation_task_id is not None and self._generation(account, anchor) != int(creation_task_id):
                    continue                                     # recheck after waiting for the lock
                path = self._profiles / self._name(account, anchor)
                outcome = self._remove(path if path.is_symlink() else self._inside(path))
                if outcome is Tri.YES:
                    self._remove(self._meta(account, anchor))
                results.append(outcome)
        if Tri.UNKNOWN in results:
            return Tri.UNKNOWN
        return Tri.NO if Tri.NO in results else Tri.YES

    def release_work_resources(self, work_record_id: int) -> Tri:
        """Profiles belong to the user, not to a work: nothing work-scoped is kept on disk."""
        return Tri.YES

    def list_retained(self, account_id: int | None = None) -> Sequence[tuple[int, int, int | None]]:
        return [(a, p, self._generation(a, p)) for a, p in self._profile_keys()
                if self.exists(a, p) and (account_id is None or a == int(account_id))]
