"""File-system ProfileStore for browser sessions (ports v0.2), respecting the release gate
"retained profile and unattended access disabled until gates pass" (IMPLEMENTATION-BASELINE).

Two areas under one private root:
    work/w{work}/a{account}-p{anchor}/     browser profile for one external work only; removed by
                                           release_work_resources(work) when that work ends
    retained/a{account}-p{anchor}/         long-lived profile with generation.json {"creation_task_id": N}
                                           (only when retention is enabled; disabled by default)

With retention disabled (default) nothing is ever retained: exists() is False, list_retained() is empty,
retain() refuses, and purge() still removes anything found (defensive). Retention can only be enabled together
with `encrypted_at_rest=True`, an infrastructure assertion that the root sits on encrypted storage (R01).
Directories are 0700, names are built from integers only, and deletion never follows symlinks out of the root.
"""
import json
import os
import shutil
import threading
from collections.abc import Sequence
from pathlib import Path

from app.ports.external import Tri

_GENERATION = "generation.json"


class ProfileStoreError(Exception):
    pass


class FileSystemProfileStore:
    def __init__(self, root: Path, *, retention_enabled: bool = False, encrypted_at_rest: bool = False) -> None:
        if retention_enabled and not encrypted_at_rest:
            raise ProfileStoreError("profile retention requires encrypted-at-rest storage (release gate)")
        self._root = Path(root).resolve()
        self._retention = retention_enabled
        self._lock = threading.Lock()
        for sub in ("work", "retained"):
            (self._root / sub).mkdir(parents=True, exist_ok=True, mode=0o700)
            os.chmod(self._root / sub, 0o700)

    # ------------------------------------------------------------ paths
    @staticmethod
    def _name(account_id: int, platform_anchor: int) -> str:
        return f"a{int(account_id)}-p{int(platform_anchor)}"

    def _inside(self, path: Path) -> Path:
        resolved = path.resolve()
        if self._root not in resolved.parents:
            raise ProfileStoreError("path escapes the profile root")
        return resolved

    def work_dir(self, work_record_id: int, account_id: int, platform_anchor: int) -> Path:
        """Create (if needed) and return the profile directory for one work. Used by the browser opener."""
        work = self._root / "work" / f"w{int(work_record_id)}"
        path = self._inside(work / self._name(account_id, platform_anchor))
        path.mkdir(parents=True, exist_ok=True, mode=0o700)
        os.chmod(work, 0o700)
        return path

    def _retained_dir(self, account_id: int, platform_anchor: int) -> Path:
        return self._inside(self._root / "retained" / self._name(account_id, platform_anchor))

    @staticmethod
    def _remove(path: Path) -> Tri:
        if path.is_symlink():
            path.unlink()
            return Tri.YES
        if not path.exists():
            return Tri.YES
        try:
            shutil.rmtree(path)
        except OSError:
            return Tri.UNKNOWN          # partially removed: caller retries cleanup later
        return Tri.NO if path.exists() else Tri.YES

    # ------------------------------------------------------------ retention (gated)
    def retain(self, work_record_id: int, account_id: int, platform_anchor: int, creation_task_id: int) -> None:
        """Keep a work's profile beyond the work. Refused while the release gate keeps retention disabled."""
        if not self._retention:
            raise ProfileStoreError("profile retention is disabled until release gates pass")
        source = self.work_dir(work_record_id, account_id, platform_anchor)
        target = self._retained_dir(account_id, platform_anchor)
        with self._lock:
            if target.exists():
                self._remove(target)
            shutil.move(str(source), str(target))
            (target / _GENERATION).write_text(json.dumps({"creation_task_id": int(creation_task_id)}), encoding="utf-8")
            os.chmod(target, 0o700)

    def _generation(self, path: Path) -> int | None:
        try:
            return int(json.loads((path / _GENERATION).read_text(encoding="utf-8"))["creation_task_id"])
        except (OSError, ValueError, KeyError, TypeError):
            return None

    # ------------------------------------------------------------ port
    def exists(self, account_id: int, platform_anchor: int) -> bool:
        return self._retention and self._retained_dir(account_id, platform_anchor).is_dir()

    def purge(self, account_id: int, platform_anchor: int | None, creation_task_id: int | None) -> Tri:
        results = []
        with self._lock:
            for path in sorted((self._root / "retained").iterdir()):
                parsed = self._parse(path.name)
                if parsed is None or parsed[0] != int(account_id):
                    continue
                if platform_anchor is not None and parsed[1] != int(platform_anchor):
                    continue
                if creation_task_id is not None and self._generation(path) != int(creation_task_id):
                    continue                    # another generation (N07): keep it
                results.append(self._remove(self._inside(path) if not path.is_symlink() else path))
        if Tri.UNKNOWN in results:
            return Tri.UNKNOWN
        return Tri.NO if Tri.NO in results else Tri.YES

    def release_work_resources(self, work_record_id: int) -> Tri:
        path = self._root / "work" / f"w{int(work_record_id)}"
        with self._lock:
            return self._remove(path if path.is_symlink() else self._inside(path))

    def list_retained(self, account_id: int | None = None) -> Sequence[tuple[int, int, int | None]]:
        if not self._retention:
            return []
        out = []
        for path in sorted((self._root / "retained").iterdir()):
            parsed = self._parse(path.name)
            if parsed and path.is_dir() and not path.is_symlink() and (account_id is None or parsed[0] == int(account_id)):
                out.append((parsed[0], parsed[1], self._generation(path)))
        return out

    def list_work(self) -> Sequence[int]:
        """Work ids that still hold browser resources (for cleanup of abandoned work)."""
        ids = []
        for path in (self._root / "work").iterdir():
            if path.name.startswith("w") and path.name[1:].isdigit():
                ids.append(int(path.name[1:]))
        return sorted(ids)

    @staticmethod
    def _parse(name: str) -> tuple[int, int] | None:
        if not name.startswith("a") or "-p" not in name:
            return None
        account, _, anchor = name[1:].partition("-p")
        return (int(account), int(anchor)) if account.isdigit() and anchor.isdigit() else None
