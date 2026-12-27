"""Short-lived, claim-scoped material delivery on the browser RPC network."""
from contextlib import contextmanager
from dataclasses import dataclass
from hmac import compare_digest
from secrets import token_urlsafe
from threading import Lock
from time import monotonic
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID

from fastapi import HTTPException
from fastapi.responses import Response


MAX_FILE_BYTES = 64 * 1024 * 1024
_SUFFIX = {"image/jpeg": "jpg", "image/png": "png", "image/gif": "gif", "video/mp4": "mp4"}


@dataclass(frozen=True)
class Grant:
    account_id: int
    claim_id: int
    hashes: dict[UUID, str]
    expires: float


class MaterialTransfer:
    def __init__(self, storage, token: str):
        self.storage = storage
        self.token = token
        self.grants: dict[str, Grant] = {}
        self.lock = Lock()

    @contextmanager
    def open(self, command):
        if not command.materials:
            yield None
            return
        hashes = {UUID(item["file_id"]): item["sha256"] for item in command.materials}
        if len(hashes) != len(command.materials):
            raise ValueError("duplicate approved material")
        for file_id, checksum in hashes.items():
            facts = self.storage.stat_final(command.account_id, file_id)
            if (
                facts is None or facts.sha256 != checksum
                or facts.media_type not in _SUFFIX or not 0 < facts.size_bytes <= MAX_FILE_BYTES
            ):
                raise ValueError("approved browser material unavailable")
        ticket = token_urlsafe(32)
        with self.lock:
            self.grants[ticket] = Grant(command.account_id, command.claim_record_id, hashes, monotonic() + 480)
        try:
            yield ticket
        finally:
            with self.lock:
                self.grants.pop(ticket, None)

    def respond(self, authorization: str, ticket: str, claim_id: int, file_id: UUID) -> Response:
        if not compare_digest(authorization.encode(), f"Bearer {self.token}".encode()):
            raise HTTPException(404)
        with self.lock:
            grant = self.grants.get(ticket)
        if grant is None or grant.expires <= monotonic() or grant.claim_id != claim_id or file_id not in grant.hashes:
            raise HTTPException(404)
        facts = self.storage.stat_final(grant.account_id, file_id)
        if (
            facts is None or facts.sha256 != grant.hashes[file_id]
            or not 0 < facts.size_bytes <= MAX_FILE_BYTES or facts.media_type not in _SUFFIX
        ):
            raise HTTPException(404)
        data = self.storage.read_final_bytes(grant.account_id, file_id, facts.version_id, facts.size_bytes)
        if len(data) != facts.size_bytes:
            raise HTTPException(503)
        return Response(data, media_type=facts.media_type, headers={"Cache-Control": "no-store"})


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch_material(base: str, token: str, ticket: str, claim_id: int, file_id: UUID) -> dict:
    parts = urlsplit(base)
    if (
        parts.scheme not in {"http", "https"} or not parts.hostname or parts.username
        or parts.path not in ("", "/") or parts.query or parts.fragment
    ):
        raise ValueError("invalid private material origin")
    request = Request(
        f"{base.rstrip('/')}/internal/v1/browser-materials/{claim_id}/{file_id}",
        headers={"Authorization": f"Bearer {token}", "X-Material-Ticket": ticket},
    )
    with build_opener(_NoRedirect()).open(request, timeout=45) as response:
        media_type = response.headers.get_content_type()
        if media_type not in _SUFFIX or not 0 < int(response.headers.get("Content-Length", "0")) <= MAX_FILE_BYTES:
            raise ValueError("invalid private material response")
        data = response.read(MAX_FILE_BYTES + 1)
        if not data or len(data) > MAX_FILE_BYTES:
            raise ValueError("invalid private material size")
    return {"name": f"{file_id}.{_SUFFIX[media_type]}", "mimeType": media_type, "buffer": data}
