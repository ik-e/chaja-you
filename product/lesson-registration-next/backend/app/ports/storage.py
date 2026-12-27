"""Private object storage (FILE-01). Lesson module owns authorization/lifecycle; adapter owns object operations.

Keys are owner-scoped and derived by the adapter from (account_id, file_id); clients never choose keys.
Presigned URLs are returned for immediate use only and must never be persisted or logged.
"""
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, runtime_checkable
from uuid import UUID

from app.ports.outcome import WriteResult


@dataclass(frozen=True)
class UploadGrant:
    url: str
    fields: dict[str, str]
    expires_at: datetime


@dataclass(frozen=True)
class ObjectFacts:
    version_id: str
    size_bytes: int
    sha256: str        # base64, as in F01
    media_type: str    # decoded/validated type for final, declared for staging
    created_at: datetime


@runtime_checkable
class ObjectStorage(Protocol):
    def issue_upload_grant(self, account_id: int, file_id: UUID, size_bytes: int, media_type: str,
                           sha256: str, ttl_seconds: int) -> UploadGrant:
        """Presigned POST for the exact staging key, checksum, type and size."""

    def stage_imported_image(self, account_id: int, file_id: UUID, data: bytes, media_type: str, sha256: str) -> None:
        """Stage validated server-imported image bytes without a client upload grant."""
        ...

    def stat_staging(self, account_id: int, file_id: UUID) -> ObjectFacts | None: ...
    def read_staging_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes:
        """Pinned version only, bounded; for size/checksum/decoded-type validation."""

    def promote_final(self, account_id: int, file_id: UUID, staging_version_id: str) -> WriteResult[ObjectFacts]:
        """Conditional copy (If-None-Match) to the immutable final object; never overwrites an existing final.
        Existing final with same sha256 -> COMMITTED with its facts (idempotent retry);
        existing final with different sha256 -> NOT_COMMITTED (caller treats as integrity conflict);
        connection lost during copy -> UNKNOWN (retry is safe, it can never overwrite)."""

    def stat_final(self, account_id: int, file_id: UUID) -> ObjectFacts | None: ...
    def read_final_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes: ...
    def issue_read_url(self, account_id: int, file_id: UUID, ttl_seconds: int) -> str: ...

    # S03 cleanup inventory
    def list_expired_staging(self, older_than: datetime) -> Sequence[tuple[int, UUID]]: ...
    def list_final(self, account_id: int | None = None) -> Sequence[tuple[int, UUID]]: ...
    def list_expired_final(self, account_id: int | None, older_than: datetime) -> Sequence[tuple[int, UUID]]: ...
    def delete_staging(self, account_id: int, file_id: UUID) -> WriteResult[None]: ...
    def delete_final(self, account_id: int, file_id: UUID) -> WriteResult[None]: ...
