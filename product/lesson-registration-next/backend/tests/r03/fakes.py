"""Test-only storage double and compatibility re-exports for R03 test fixtures."""
import base64
import hashlib
from datetime import UTC, datetime
from uuid import UUID

from app.adapters.mock.in_memory import (
    InMemoryDatabase, InMemoryOperations, RepositoryRejected, RepositoryUnavailable,
)
from app.ports.outcome import CommitOutcome


def _now() -> datetime:
    return datetime.now(UTC)


class FakeStorage:
    """ObjectStorage double: owner-scoped staging/final objects, scripted promotion outcome, call log."""

    def __init__(self) -> None:
        from app.ports.storage import ObjectFacts  # local import keeps fakes importable without storage use
        self._Facts = ObjectFacts
        self.staging: dict[tuple[int, UUID], tuple[bytes, object]] = {}
        self.final: dict[tuple[int, UUID], tuple[bytes, object]] = {}
        self.grants: list[tuple] = []
        self.promotions: list[tuple] = []
        self.promote_outcome: CommitOutcome | None = None   # force NOT_COMMITTED / UNKNOWN
        self.unavailable = False

    def _check(self) -> None:
        if self.unavailable:
            raise ConnectionError("storage down")

    def put_staging(self, account_id: int, file_id: UUID, data: bytes, media_type: str, sha256: str | None = None) -> None:
        import base64
        import hashlib
        digest = sha256 or base64.b64encode(hashlib.sha256(data).digest()).decode()
        facts = self._Facts(version_id=f"v{len(self.staging) + 1}", size_bytes=len(data), sha256=digest,
                            media_type=media_type, created_at=_now())
        self.staging[(account_id, file_id)] = (data, facts)

    def issue_upload_grant(self, account_id, file_id, size_bytes, media_type, sha256, ttl_seconds):
        from datetime import timedelta

        from app.ports.storage import UploadGrant
        self._check()
        self.grants.append((account_id, file_id, size_bytes, media_type, sha256, ttl_seconds))
        return UploadGrant(url="https://uploads.example/bucket", fields={"key": f"staging/{account_id}/{file_id}"},
                           expires_at=_now() + timedelta(seconds=ttl_seconds))

    def stage_imported_image(self, account_id, file_id, data, media_type, sha256):
        self._check()
        key = (account_id, file_id)
        if key in self.staging:
            raise ValueError("staging already exists")
        self.staging[key] = (data, ObjectFacts("import-v1", len(data), sha256, media_type, _now()))

    def stat_staging(self, account_id, file_id):
        self._check()
        item = self.staging.get((account_id, file_id))
        return None if item is None else item[1]

    def read_staging_bytes(self, account_id, file_id, version_id, max_bytes):
        self._check()
        data, facts = self.staging[(account_id, file_id)]
        if facts.version_id != version_id:
            raise KeyError("version changed")
        return data[: max_bytes + 1]

    def promote_final(self, account_id, file_id, staging_version_id):
        from app.ports.outcome import WriteResult
        self._check()
        self.promotions.append((account_id, file_id, staging_version_id))
        if self.promote_outcome is not None:
            return WriteResult(self.promote_outcome)
        data, facts = self.staging[(account_id, file_id)]
        existing = self.final.get((account_id, file_id))
        if existing is not None:
            return WriteResult.committed(existing[1]) if existing[1].sha256 == facts.sha256 else WriteResult.not_committed()
        self.final[(account_id, file_id)] = (data, facts)
        return WriteResult.committed(facts)

    def stat_final(self, account_id, file_id):
        self._check()
        item = self.final.get((account_id, file_id))
        return None if item is None else item[1]

    def read_final_bytes(self, account_id, file_id, version_id, max_bytes):
        self._check()
        data, facts = self.final[(account_id, file_id)]
        if facts.version_id != version_id or len(data) > max_bytes:
            raise ValueError("invalid final object version or size")
        return data

    def issue_read_url(self, account_id, file_id, ttl_seconds):
        self._check()
        return f"https://downloads.example/{file_id}?X-Amz-Signature=sig&X-Amz-Expires={ttl_seconds}"

    def list_expired_staging(self, older_than):
        return []

    def list_final(self, account_id=None):
        return list(self.final)

    def list_expired_final(self, account_id, older_than):
        return [key for key, (_, facts) in self.final.items()
                if (account_id is None or key[0] == account_id) and facts.created_at < older_than]

    def delete_staging(self, account_id, file_id):
        from app.ports.outcome import WriteResult
        self.staging.pop((account_id, file_id), None)
        return WriteResult.committed(None)

    def delete_final(self, account_id, file_id):
        from app.ports.outcome import WriteResult
        self.final.pop((account_id, file_id), None)
        return WriteResult.committed(None)

__all__ = ["FakeStorage", "InMemoryDatabase", "InMemoryOperations", "RepositoryRejected", "RepositoryUnavailable"]
