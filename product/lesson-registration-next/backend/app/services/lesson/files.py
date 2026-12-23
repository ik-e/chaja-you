"""FILE-01 lesson-owned file lifecycle: grant (F01), authorized read (F02), finalization during saves.

Storage I/O never runs inside a DB transaction. Finalization (verify pinned staging bytes, conditional immutable
promotion) happens before the save transaction; the save then commits the reference under account+file locks.
Promotion is idempotent and finals are immutable, so the gap between promotion and attach is covered by the
cleanup grace period (> grant lifetime) that S03 must honour while rechecking references under the file lock.
Signed URLs are returned for immediate use only: never stored in Operations or logs.
"""

import base64
import hashlib
import logging
import re
from datetime import timedelta
from io import BytesIO
from typing import Any
from urllib.parse import unquote, urlsplit
from uuid import UUID, uuid4

from PIL import Image, ImageSequence

from app.config import Settings
from app.ports.outcome import CommitOutcome
from app.services.container import Services
from app.services.errors import (
    Conflict,
    FileRejected,
    MutationUnknown,
    NotFound,
    ServiceUnavailable,
    Unprocessable,
)
from app.services.transaction import run_read

logger = logging.getLogger(__name__)
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_INTEGRITY = "업로드한 파일을 확인할 수 없습니다. 다시 업로드해 주세요."


_DEFAULT_PORTS = {"http": 80, "https": 443}


def _location(url: str) -> tuple[str, int, str]:
    """(host, port, path) after undoing the spellings that clients and servers treat as the same address."""
    if any(char.isspace() for char in url):
        raise ValueError("whitespace in URL")
    parts = urlsplit(url)
    host, port = parts.hostname or "", parts.port or _DEFAULT_PORTS[parts.scheme]
    try:
        host = host.encode("idna").decode("ascii")
    except UnicodeError:
        pass  # not a DNS name; compare it as written
    segments: list[str] = []
    for segment in unquote(parts.path).split("/"):
        if segment == "..":
            del segments[-1:]
        elif segment != ".":
            segments.append(segment)
    path = "/" + "/".join(segment for segment in segments if segment)
    return host.lower().rstrip("."), port, path.lower()


def decoded_media_type(data: bytes, pixel_limit: int) -> str | None:
    formats = {"PNG": "image/png", "JPEG": "image/jpeg", "GIF": "image/gif", "WEBP": "image/webp"}
    try:
        with Image.open(BytesIO(data), formats=tuple(formats)) as image:
            if image.width * image.height > pixel_limit:
                return None
            media_type = formats[image.format]
            image.verify()
        # verify() alone does not decode pixels. Reopen and bound total work across frames.
        with Image.open(BytesIO(data), formats=tuple(formats)) as image:
            for frame in ImageSequence.Iterator(image):
                pixel_limit -= frame.width * frame.height
                if pixel_limit < 0:
                    return None
                frame.load()
        return media_type
    except (OSError, SyntaxError, ValueError, EOFError, Image.DecompressionBombError):
        return None


def _integrity() -> FileRejected:
    return FileRejected(422, "FILE_INTEGRITY_FAILED", _INTEGRITY)


class FileService:
    def __init__(self, services: Services, settings: Settings):
        self._s = services
        self._settings = settings
        base = settings.materials_base_url
        self._base = base
        self._canonical = re.compile(rf"^{re.escape(base)}/materials/({_UUID})$") if base else None
        if base:
            self._host, self._port, self._prefix = _location(f"{base}/materials")

    # ---------- identity of internal URLs ----------
    def stable_url(self, file_id: UUID) -> str:
        if not self._base:
            raise ServiceUnavailable()
        return f"{self._base}/materials/{file_id}"

    def internal_file_id(self, url: str) -> UUID | None:
        """UUID for a canonical internal material URL, None for external URLs; aliases/malformed are rejected."""
        try:
            host, port, path = _location(url)
        except ValueError:
            raise Unprocessable("자료 주소 형식이 올바르지 않습니다.") from None
        if not self._canonical:
            return None
        match = self._canonical.match(url)
        if match:
            return UUID(match.group(1))
        # Plain http on its default port is the same service as https on 443.
        same_port = port == self._port or (port, self._port) == (80, 443)
        if host == self._host and same_port and path.startswith(self._prefix):
            raise Unprocessable("서비스 자료 주소 형식이 올바르지 않습니다.")
        return None

    def internal_ids(self, materials: list[dict[str, Any]]) -> list[UUID]:
        return [
            fid for fid in (self.internal_file_id(m["url"]) for m in materials) if fid is not None
        ]

    # ---------- storage access ----------
    def _storage(self):
        if self._s.storage is None or not self._base:
            raise ServiceUnavailable()
        return self._s.storage

    def _call(self, fn, *args):
        try:
            return fn(*args)
        except Exception as exc:
            logger.warning("object storage call failed: %s", type(exc).__name__)
            raise ServiceUnavailable() from None

    # ---------- F01 ----------
    def grant(
        self, account_id: int, size_bytes: int, media_type: str, sha256: str
    ) -> dict[str, Any]:
        storage = self._storage()
        if media_type not in self._settings.upload_allowed_types:
            raise FileRejected(415, "UNSUPPORTED_MEDIA_TYPE", "지원하지 않는 파일 형식입니다.")
        if size_bytes > self._settings.upload_max_bytes:
            raise FileRejected(413, "PAYLOAD_TOO_LARGE", "파일이 허용 크기를 넘습니다.")
        limit = self._settings.upload_grant_budget_bytes
        if limit is not None:
            now = self._s.clock()
            expires = now + timedelta(seconds=self._settings.upload_grant_ttl_seconds)
            # An ambiguous storage failure may have issued a grant. Keep its reservation until expiry.
            if not self._s.grant_budget.reserve(account_id, size_bytes, limit, now, expires):
                raise FileRejected(
                    429,
                    "UPLOAD_QUOTA_EXCEEDED",
                    "업로드 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.",
                )
        file_id = uuid4()
        grant = self._call(
            storage.issue_upload_grant,
            account_id,
            file_id,
            size_bytes,
            media_type,
            sha256,
            self._settings.upload_grant_ttl_seconds,
        )
        return {
            "file_id": str(file_id),
            "url": self.stable_url(file_id),
            "upload": {
                "url": grant.url,
                "fields": dict(grant.fields),
                "expires_at": grant.expires_at.isoformat(),
            },
        }

    # ---------- F02 ----------
    def read_url(self, account_id: int, file_id: UUID) -> str:
        storage = self._storage()
        url = self.stable_url(file_id)

        def referenced(uow) -> bool:
            return any(
                m["url"] == url
                for lesson in uow.lessons.list_active(account_id)
                for m in lesson.materials
            )

        if not run_read(self._s.uow_factory, referenced):
            raise NotFound()
        if self._call(storage.stat_final, account_id, file_id) is None:
            raise NotFound()
        return self._call(
            storage.issue_read_url, account_id, file_id, self._settings.read_url_ttl_seconds
        )

    # ---------- finalization (L01/L04/L05 via L7) ----------
    def finalize(self, account_id: int, file_id: UUID) -> None:
        storage = self._storage()
        if self._call(storage.stat_final, account_id, file_id) is not None:
            return  # verified at promotion; retry or reuse
        facts = self._call(storage.stat_staging, account_id, file_id)
        if facts is None:
            raise Conflict("업로드가 아직 완료되지 않았습니다. 업로드 후 다시 저장해 주세요.")
        limit = self._settings.upload_max_bytes
        if facts.size_bytes > limit:
            raise _integrity()
        data = self._call(storage.read_staging_bytes, account_id, file_id, facts.version_id, limit)
        if len(data) != facts.size_bytes:
            raise _integrity()
        if base64.b64encode(hashlib.sha256(data).digest()).decode() != facts.sha256:
            raise _integrity()
        decoded = decoded_media_type(data, self._settings.upload_max_pixels)
        if (
            decoded is None
            or decoded != facts.media_type
            or decoded not in self._settings.upload_allowed_types
        ):
            raise _integrity()
        result = self._call(storage.promote_final, account_id, file_id, facts.version_id)
        if result.outcome is CommitOutcome.NOT_COMMITTED:
            raise _integrity()
        if result.outcome is CommitOutcome.UNKNOWN:
            raise MutationUnknown()
