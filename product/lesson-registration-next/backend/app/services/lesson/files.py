"""FILE-01 lesson-owned file lifecycle: grant (F01), authorized read (F02), finalization during saves.

Storage I/O never runs inside a DB transaction. Finalization (verify pinned staging bytes, conditional immutable
promotion) happens before the save transaction; the save then commits the reference under account+file locks.
Promotion is idempotent and finals are immutable, so the gap between promotion and attach is covered by the
cleanup grace period (> grant lifetime) that S03 must honour while rechecking references under the file lock.
Signed URLs are returned for immediate use only: never stored in Operations or logs.
"""
import base64
import hashlib
from datetime import timedelta
from io import BytesIO
import logging
import re
from typing import Any
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from PIL import Image, ImageSequence

from app.observability.service_metrics import domain
from app.config import Settings
from app.ports.outcome import CommitOutcome
from app.services.container import Services
from app.services.errors import Conflict, FileRejected, MutationUnknown, NotFound, ServiceUnavailable, Unprocessable
from app.services.transaction import run_read

logger = logging.getLogger(__name__)
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_INTEGRITY = "업로드한 파일을 확인할 수 없습니다. 다시 업로드해 주세요."


def decoded_media_type(data: bytes, pixel_limit: int) -> str | None:
    # MP4 files begin with a 32-bit box size followed by the ISO BMFF ftyp box.
    # The upload grant bounds the complete object; this check avoids parsing or trusting a filename.
    if len(data) >= 12 and data[4:8] == b"ftyp":
        box_size = int.from_bytes(data[:4], "big")
        if 12 <= box_size <= len(data):
            return "video/mp4"
        return None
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
            parts = urlsplit(base)
            self._origin = (parts.scheme, parts.netloc.lower())
            self._prefix = (parts.path.rstrip("/") + "/materials").lower()

    # ---------- identity of internal URLs ----------
    def stable_url(self, file_id: UUID) -> str:
        if not self._base:
            raise ServiceUnavailable()
        return f"{self._base}/materials/{file_id}"

    def internal_file_id(self, url: str) -> UUID | None:
        """UUID for a canonical internal material URL, None for external URLs; aliases/malformed are rejected."""
        if not self._canonical:
            return None
        match = self._canonical.match(url)
        if match:
            return UUID(match.group(1))
        parts = urlsplit(url)
        if (parts.scheme, parts.netloc.lower()) == self._origin and parts.path.lower().startswith(self._prefix):
            raise Unprocessable("서비스 자료 주소 형식이 올바르지 않습니다.")
        return None

    def internal_ids(self, materials: list[dict[str, Any]]) -> list[UUID]:
        return [fid for fid in (self.internal_file_id(m["url"]) for m in materials) if fid is not None]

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
    @domain("files", "grant")
    def grant(self, account_id: int, size_bytes: int, media_type: str, sha256: str) -> dict[str, Any]:
        storage = self._storage()
        if media_type not in self._settings.upload_allowed_types:
            raise FileRejected(415, "UNSUPPORTED_MEDIA_TYPE", "지원하지 않는 파일 형식입니다.")
        max_bytes = self._settings.upload_max_video_bytes if media_type == "video/mp4" else self._settings.upload_max_bytes
        if size_bytes > max_bytes:
            raise FileRejected(413, "PAYLOAD_TOO_LARGE", "파일이 허용 크기를 넘습니다.")
        limit = self._settings.upload_grant_budget_bytes
        if limit is not None:
            now = self._s.clock()
            expires = now + timedelta(seconds=self._settings.upload_grant_ttl_seconds)
            # An ambiguous storage failure may have issued a grant. Keep its reservation until expiry.
            if not self._s.grant_budget.reserve(account_id, size_bytes, limit, now, expires):
                raise FileRejected(429, "UPLOAD_QUOTA_EXCEEDED", "업로드 한도를 초과했습니다. 잠시 후 다시 시도해 주세요.")
        file_id = uuid4()
        grant = self._call(storage.issue_upload_grant, account_id, file_id, size_bytes, media_type, sha256,
                           self._settings.upload_grant_ttl_seconds)
        return {"file_id": str(file_id), "url": self.stable_url(file_id),
                "upload": {"url": grant.url, "fields": dict(grant.fields), "expires_at": grant.expires_at.isoformat()}}

    def import_kmong_image(self, account_id: int, url: str) -> str:
        """Compatibility entry point for the existing Kmong import."""
        from app.services.lesson.materials import media_reference
        if media_reference(url, "image") != url:
            raise _integrity()
        return self.import_observed_image(account_id,url)

    def _read_observed_image(self, url: str):
        """Observed canonical image URL only; no redirects, authentication or video."""
        from app.services.lesson.materials import media_reference
        from app.services.lesson.playa_html import playa_image_reference
        import time
        from urllib.error import URLError
        from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

        if media_reference(url, "image") != url and playa_image_reference(url) != url:
            raise _integrity()
        limit = self._settings.upload_max_bytes
        deadline = time.monotonic() + 30

        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None

        opener = build_opener(ProxyHandler({}), NoRedirect())
        request = Request(url, headers={"Accept": "image/png,image/jpeg,image/gif,image/webp", "Accept-Encoding": "identity", "User-Agent": "Mozilla/5.0"})
        try:
            with opener.open(request, timeout=15) as response:
                if response.status != 200:
                    raise _integrity()
                declared = response.headers.get("content-length")
                if declared is not None and (not declared.isdecimal() or int(declared) > limit):
                    raise _integrity()
                body = bytearray()
                while chunk := response.read(min(65536, limit + 1 - len(body))):
                    body.extend(chunk)
                    if len(body) > limit or time.monotonic() >= deadline:
                        raise _integrity()
        except (URLError, OSError):
            raise ServiceUnavailable() from None
        data = bytes(body)
        media_type = decoded_media_type(data, self._settings.upload_max_pixels)
        if media_type not in {"image/png", "image/jpeg", "image/gif", "image/webp"} or media_type not in self._settings.upload_allowed_types:
            raise _integrity()
        sha = base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")
        return data, media_type, sha

    def observed_image_checksum(self, url: str) -> str:
        """Read-only checksum for a validated Kmong CDN image, without importing it."""
        from app.services.lesson.materials import media_reference
        if media_reference(url, "image") != url:
            raise _integrity()
        return self._read_observed_image(url)[2]

    def observed_video_checksum(self, url: str) -> str:
        """Verify only the observed native Kmong video CDN object, not arbitrary links."""
        import time
        from urllib.error import URLError
        from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
        if not re.fullmatch(r"https://static[.]cdn[.]kmong[.]com/gigs/video/[A-Za-z0-9_-]+[.]mp4",url):
            raise _integrity()
        limit=min(self._settings.upload_max_video_bytes,20*1024**2)
        deadline=time.monotonic()+30
        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None
        try:
            with build_opener(ProxyHandler({}),NoRedirect()).open(
                Request(url,headers={"Accept":"video/mp4","Accept-Encoding":"identity"}),timeout=15
            ) as response:
                if response.status!=200:
                    raise _integrity()
                declared=response.headers.get("content-length")
                if declared is not None and (not declared.isdecimal() or int(declared)>limit):
                    raise _integrity()
                body=bytearray()
                while chunk:=response.read(min(65536,limit+1-len(body))):
                    body.extend(chunk)
                    if len(body)>limit or time.monotonic()>=deadline:
                        raise _integrity()
        except (URLError,OSError):
            raise ServiceUnavailable() from None
        if decoded_media_type(bytes(body),self._settings.upload_max_pixels)!="video/mp4":
            raise _integrity()
        return base64.b64encode(hashlib.sha256(body).digest()).decode("ascii")

    @domain("files", "import_observed_image")
    def import_observed_image(self, account_id: int, url: str) -> str:
        data, media_type, sha = self._read_observed_image(url)
        file_id = uuid4()
        storage = self._storage()
        self._call(storage.stage_imported_image, account_id, file_id, data, media_type, sha)
        self.finalize(account_id, file_id)
        facts = self._call(storage.stat_final, account_id, file_id)
        if facts is None or facts.sha256 != sha or facts.size_bytes != len(data) or facts.media_type != media_type:
            raise _integrity()
        return self.stable_url(file_id)

    # ---------- F02 ----------
    @domain("files", "read_url")
    def read_url(self, account_id: int, file_id: UUID) -> str:
        storage = self._storage()
        url = self.stable_url(file_id)

        def referenced(uow) -> bool:
            return any(m["url"] == url for lesson in uow.lessons.list_active(account_id) for m in lesson.materials)

        if not run_read(self._s.uow_factory, referenced):
            raise NotFound()
        if self._call(storage.stat_final, account_id, file_id) is None:
            raise NotFound()
        return self._call(storage.issue_read_url, account_id, file_id, self._settings.read_url_ttl_seconds)

    # ---------- finalization (L01/L04/L05 via L7) ----------
    @domain("files", "finalize")
    def finalize(self, account_id: int, file_id: UUID) -> None:
        storage = self._storage()
        if self._call(storage.stat_final, account_id, file_id) is not None:
            return  # verified at promotion; retry or reuse
        facts = self._call(storage.stat_staging, account_id, file_id)
        if facts is None:
            raise Conflict("업로드가 아직 완료되지 않았습니다. 업로드 후 다시 저장해 주세요.")
        limit = self._settings.upload_max_video_bytes if facts.media_type == "video/mp4" else self._settings.upload_max_bytes
        if facts.size_bytes > limit:
            raise _integrity()
        data = self._call(storage.read_staging_bytes, account_id, file_id, facts.version_id, limit)
        if len(data) != facts.size_bytes:
            raise _integrity()
        if base64.b64encode(hashlib.sha256(data).digest()).decode() != facts.sha256:
            raise _integrity()
        decoded = decoded_media_type(data, self._settings.upload_max_pixels)
        if decoded is None or decoded != facts.media_type or decoded not in self._settings.upload_allowed_types:
            raise _integrity()
        result = self._call(storage.promote_final, account_id, file_id, facts.version_id)
        if result.outcome is CommitOutcome.NOT_COMMITTED:
            raise _integrity()
        if result.outcome is CommitOutcome.UNKNOWN:
            raise MutationUnknown()
