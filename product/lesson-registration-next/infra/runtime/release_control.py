"""Offline release coordinator for exercising the V07 host deploy contract.

This module deliberately contains no AWS SDK, Docker calls, or SSM document.
Production effects must be supplied by an audited host adapter after the
product image and readiness contracts are agreed.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Protocol

_RELEASE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$")
_SHA256 = re.compile(r"^sha256:[a-f0-9]{64}$")


class ReleaseError(RuntimeError):
    pass


class ReleaseBusy(ReleaseError):
    pass


class UnresolvedRelease(ReleaseError):
    pass


class KnownReleaseFailure(ReleaseError):
    """The adapter can prove no externally visible candidate effect occurred."""


class UnknownReleaseEffect(ReleaseError):
    """An operation may have changed host state; do not retry automatically."""


@dataclass(frozen=True)
class ReleaseManifest:
    cell_id: str
    release_id: str
    image_uri: str

    @classmethod
    def parse(
        cls, raw: str, *, repository_uri: str, expected_cell: str = "cell-01"
    ) -> "ReleaseManifest":
        try:

            def no_duplicate_keys(pairs):
                result = {}
                for key, item in pairs:
                    if key in result:
                        raise ReleaseError("release manifest has duplicate keys")
                    result[key] = item
                return result

            value = json.loads(raw, object_pairs_hook=no_duplicate_keys)
        except (TypeError, json.JSONDecodeError) as exc:
            raise ReleaseError("release manifest is not valid JSON") from exc
        required = {"schema_version", "cell_id", "release_id", "image_uri"}
        if not isinstance(value, dict) or set(value) != required:
            raise ReleaseError("release manifest fields do not match schema v1")
        if value["schema_version"] != 1 or value["cell_id"] != expected_cell:
            raise ReleaseError("release manifest schema or cell does not match")
        release_id, image_uri = value["release_id"], value["image_uri"]
        if not isinstance(release_id, str) or not _RELEASE_ID.fullmatch(release_id):
            raise ReleaseError("release id is invalid")
        if not isinstance(image_uri, str) or not image_uri.startswith(repository_uri + "@"):
            raise ReleaseError("image is outside the configured repository")
        digest = image_uri.rsplit("@", 1)[-1]
        if not _SHA256.fullmatch(digest):
            raise ReleaseError("image must use an immutable SHA-256 digest")
        return cls(expected_cell, release_id, image_uri)


@dataclass(frozen=True)
class Journal:
    phase: str
    release_id: str
    target_image: str
    previous_image: str | None
    updated_at: int
    detail_code: str | None = None


def write_journal(path: Path, journal: Journal) -> None:
    """Atomically persist a non-secret release record on local storage."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    payload = json.dumps(asdict(journal), sort_keys=True, separators=(",", ":")).encode("utf-8")
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        if os.name != "nt":
            parent_fd = os.open(path.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                os.fsync(parent_fd)
            finally:
                os.close(parent_fd)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def read_journal(path: Path) -> Journal | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    except (OSError, json.JSONDecodeError) as exc:
        raise UnresolvedRelease("release journal is unreadable; reconcile host state") from exc
    try:
        return Journal(**value)
    except (TypeError, ValueError) as exc:
        raise UnresolvedRelease("release journal schema is invalid; reconcile host state") from exc


class HostLease:
    """Cross-process, non-blocking lock file for release and recovery operations."""

    def __init__(self, path: Path):
        self.path = path
        self._stream = None

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._stream = self.path.open("a+b")
        try:
            if os.name == "nt":
                import msvcrt

                self._stream.seek(0)
                if self.path.stat().st_size == 0:
                    self._stream.write(b"0")
                    self._stream.flush()
                self._stream.seek(0)
                msvcrt.locking(self._stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self._stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (OSError, BlockingIOError) as exc:
            self._stream.close()
            self._stream = None
            raise ReleaseBusy("another release or recovery operation holds the host lease") from exc
        return self

    def __exit__(self, exc_type, exc, tb):
        if self._stream is not None:
            if os.name == "nt":
                import msvcrt

                self._stream.seek(0)
                msvcrt.locking(self._stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(self._stream.fileno(), fcntl.LOCK_UN)
            self._stream.close()
            self._stream = None


class RuntimePort(Protocol):
    def current_image(self) -> str | None: ...
    def pause_admission(self) -> None: ...
    def wait_for_quiescence(self, timeout_seconds: int) -> bool: ...
    def stage(self, image_uri: str) -> None: ...
    def activate(self, image_uri: str) -> None: ...
    def ready(self, image_uri: str) -> bool: ...
    def resume_admission(self) -> None: ...
    def alert(self, event_code: str) -> None: ...


class ReleaseCoordinator:
    """Fail-closed release state machine; RuntimePort is the mock seam."""

    _TERMINAL = {"complete", "rolled_back"}

    def __init__(
        self,
        *,
        lease_path: Path,
        journal_path: Path,
        runtime: RuntimePort,
        drain_timeout_seconds: int = 600,
    ):
        if not 1 <= drain_timeout_seconds <= 600:
            raise ValueError("drain timeout must be within 1..600 seconds")
        self.lease_path = lease_path
        self.journal_path = journal_path
        self.runtime = runtime
        self.drain_timeout_seconds = drain_timeout_seconds

    def _record(
        self,
        phase: str,
        manifest: ReleaseManifest,
        previous: str | None,
        detail_code: str | None = None,
    ) -> None:
        write_journal(
            self.journal_path,
            Journal(
                phase,
                manifest.release_id,
                manifest.image_uri,
                previous,
                int(time.time()),
                detail_code,
            ),
        )

    def deploy(self, manifest: ReleaseManifest) -> str:
        with HostLease(self.lease_path):
            prior_journal = read_journal(self.journal_path)
            if prior_journal is not None and prior_journal.phase not in self._TERMINAL:
                raise UnresolvedRelease(
                    "previous release outcome is unresolved; inspect host and journal"
                )
            previous = self.runtime.current_image()
            if (
                prior_journal is not None
                and prior_journal.release_id == manifest.release_id
                and prior_journal.target_image != manifest.image_uri
            ):
                raise ReleaseError("release id was already used for a different image")
            if previous == manifest.image_uri:
                return "already_active"

            self._record("planned", manifest, previous)
            try:
                self.runtime.pause_admission()
                self._record("draining", manifest, previous)
                if not self.runtime.wait_for_quiescence(self.drain_timeout_seconds):
                    self._record("blocked_unknown", manifest, previous, "QUIESCENCE_NOT_CONFIRMED")
                    self.runtime.alert("RELEASE_DRAIN_UNRESOLVED")
                    return "blocked_unknown"
                self._record("drained", manifest, previous)
                self.runtime.stage(manifest.image_uri)
                self._record("staged", manifest, previous)
                self.runtime.activate(manifest.image_uri)
                self._record("activated", manifest, previous)
                if not self.runtime.ready(manifest.image_uri):
                    raise KnownReleaseFailure("candidate readiness failed")
                self._record("verified", manifest, previous)
                self.runtime.resume_admission()
                self._record("complete", manifest, previous)
                return "deployed"
            except KnownReleaseFailure:
                if previous is None:
                    self._record("rollback_unavailable", manifest, previous, "NO_PREVIOUS_RELEASE")
                    self.runtime.alert("RELEASE_ROLLBACK_UNAVAILABLE")
                    return "rollback_unavailable"
                try:
                    self.runtime.activate(previous)
                    if not self.runtime.ready(previous):
                        raise UnknownReleaseEffect("previous release readiness was not confirmed")
                    self.runtime.resume_admission()
                except Exception:
                    self._record(
                        "rollback_unresolved", manifest, previous, "ROLLBACK_NOT_CONFIRMED"
                    )
                    self.runtime.alert("RELEASE_ROLLBACK_UNRESOLVED")
                    return "rollback_unresolved"
                self._record("rolled_back", manifest, previous, "CANDIDATE_NOT_READY")
                return "rolled_back"
            except UnknownReleaseEffect:
                self._record("blocked_unknown", manifest, previous, "EFFECT_OUTCOME_UNKNOWN")
                self.runtime.alert("RELEASE_EFFECT_UNRESOLVED")
                return "blocked_unknown"
            except Exception:
                # An unclassified failure may have crossed an external effect boundary.
                self._record("blocked_unknown", manifest, previous, "UNCLASSIFIED_FAILURE")
                self.runtime.alert("RELEASE_EFFECT_UNRESOLVED")
                return "blocked_unknown"
