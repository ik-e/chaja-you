"""Mock Google proof verifier, model provider and object storage (no network, no keys, no real accounts).

These are deterministic stand-ins for local development and integration tests. They are never selected
implicitly: composition (R03) must choose them explicitly, and real adapters replace them per environment.
"""
import base64
import hashlib
import itertools
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from app.ports.google_proof import GoogleProofResult, ProofStatus
from app.ports.model_provider import ModelRequest, ModelResult, ModelStatus
from app.ports.outcome import WriteResult
from app.ports.storage import ObjectFacts, UploadGrant
from app.ports.types import JsonObject

MOCK_CREDENTIAL_PREFIX = "mock-google."


class MockGoogleProofVerifier:
    """Accepts only credentials minted by `mint` for the same audience (and nonce, when given)."""

    def __init__(self, audience: str) -> None:
        self._audience = audience
        self.available = True

    @staticmethod
    def mint(sub: str, audience: str, nonce: str | None = None) -> str:
        raw = f"{sub}|{audience}|{nonce or ''}".encode()
        return MOCK_CREDENTIAL_PREFIX + base64.urlsafe_b64encode(raw).decode()

    def verify(self, credential: str, audience: str, nonce: str | None = None) -> GoogleProofResult:
        if not self.available:
            return GoogleProofResult(ProofStatus.UNAVAILABLE)
        if not credential.startswith(MOCK_CREDENTIAL_PREFIX) or audience != self._audience:
            return GoogleProofResult(ProofStatus.INVALID)
        try:
            sub, aud, token_nonce = base64.urlsafe_b64decode(credential[len(MOCK_CREDENTIAL_PREFIX):]).decode().split("|")
        except (ValueError, UnicodeDecodeError):
            return GoogleProofResult(ProofStatus.INVALID)
        if aud != audience or not sub or (nonce is not None and token_nonce != nonce):
            return GoogleProofResult(ProofStatus.INVALID)
        return GoogleProofResult(ProofStatus.VALID, sub=sub)


class MockModelProvider:
    """Returns scripted outputs per agent; otherwise INVALID_OUTPUT. Records requests without their raw content."""

    def __init__(self, outputs: dict[str, JsonObject] | None = None) -> None:
        self.outputs = dict(outputs or {})
        self.next_status: ModelStatus | None = None
        self.calls: list[str] = []          # agent names only

    def generate(self, request: ModelRequest) -> ModelResult:
        self.calls.append(request.agent)
        if self.next_status is not None and self.next_status is not ModelStatus.OK:
            status, self.next_status = self.next_status, None
            return ModelResult(status)
        output = self.outputs.get(request.agent)
        if output is None:
            return ModelResult(ModelStatus.INVALID_OUTPUT)
        return ModelResult(ModelStatus.OK, output=dict(output), input_tokens=len(str(request.input)) // 4,
                           output_tokens=len(str(output)) // 4)


@dataclass
class _Obj:
    data: bytes
    facts: ObjectFacts


class MockObjectStorage:
    """In-memory storage with the same rules as the S3 adapter: owner-scoped keys, pinned staging versions,
    immutable final created once, idempotent promotion by checksum, versioned deletion."""

    def __init__(self) -> None:
        self.staging: dict[tuple[int, UUID], list[_Obj]] = {}
        self.final: dict[tuple[int, UUID], _Obj] = {}
        self.grants: dict[tuple[int, UUID], tuple[int, str, str, datetime]] = {}
        self.fault: str | None = None        # next promote: 'lose_response' | 'down'
        self._versions = itertools.count(1)

    # --- test helper standing in for the browser's direct POST to S3 ---
    def upload(self, account_id: int, file_id: UUID, data: bytes, media_type: str, sha256: str) -> bool:
        grant = self.grants.get((account_id, file_id))
        if grant is None:
            return False
        size, gtype, gsha, expires = grant
        actual = base64.b64encode(hashlib.sha256(data).digest()).decode()
        if datetime.now(UTC) > expires or len(data) != size or media_type != gtype or sha256 != gsha or actual != gsha:
            return False                     # the POST policy / checksum would refuse it
        facts = ObjectFacts(f"v{next(self._versions)}", len(data), sha256, media_type, datetime.now(UTC))
        self.staging.setdefault((account_id, file_id), []).append(_Obj(data, facts))
        return True

    def accept_granted_upload(self, account_id: int, file_id: UUID, data: bytes, media_type: str) -> bool:
        """Receive bytes for the local demo's direct-upload URL using the exact issued grant constraints."""
        grant = self.grants.get((account_id, file_id))
        if grant is None:
            return False
        _, expected_type, expected_sha, _ = grant
        return self.upload(account_id, file_id, data, media_type, expected_sha)

    def issue_upload_grant(self, account_id: int, file_id: UUID, size_bytes: int, media_type: str,
                           sha256: str, ttl_seconds: int) -> UploadGrant:
        expires = datetime.now(UTC) + timedelta(seconds=ttl_seconds)
        self.grants[(account_id, file_id)] = (size_bytes, media_type, sha256, expires)
        return UploadGrant(url="https://storage.invalid/upload", fields={"key": f"staging/{account_id}/{file_id}"},
                           expires_at=expires)

    def stage_imported_image(self, account_id: int, file_id: UUID, data: bytes, media_type: str, sha256: str) -> None:
        key = (account_id, file_id)
        if key in self.staging or base64.b64encode(hashlib.sha256(data).digest()).decode() != sha256:
            raise ValueError("invalid imported image staging")
        facts = ObjectFacts(f"v{next(self._versions)}", len(data), sha256, media_type, datetime.now(UTC))
        self.staging[key] = [_Obj(data, facts)]

    def stat_staging(self, account_id: int, file_id: UUID) -> ObjectFacts | None:
        versions = self.staging.get((account_id, file_id))
        return versions[-1].facts if versions else None

    def read_staging_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes:
        for obj in self.staging.get((account_id, file_id), []):
            if obj.facts.version_id == version_id:
                return obj.data[: max_bytes + 1]
        raise KeyError("pinned staging version is gone")

    def promote_final(self, account_id: int, file_id: UUID, staging_version_id: str) -> WriteResult[ObjectFacts]:
        if self.fault == "down":
            return WriteResult.unknown()
        pinned = next((o for o in self.staging.get((account_id, file_id), []) if o.facts.version_id == staging_version_id), None)
        existing = self.final.get((account_id, file_id))
        if existing is not None:
            if pinned is None:
                return WriteResult.unknown()
            return WriteResult.committed(existing.facts) if existing.facts.sha256 == pinned.facts.sha256 else WriteResult.not_committed()
        if pinned is None:
            return WriteResult.not_committed()
        self.final[(account_id, file_id)] = _Obj(pinned.data, ObjectFacts(
            f"f{next(self._versions)}", pinned.facts.size_bytes, pinned.facts.sha256, pinned.facts.media_type, datetime.now(UTC)))
        if self.fault == "lose_response":
            self.fault = None
            return WriteResult.unknown()     # the copy happened, the answer was lost
        return WriteResult.committed(self.final[(account_id, file_id)].facts)

    def stat_final(self, account_id: int, file_id: UUID) -> ObjectFacts | None:
        obj = self.final.get((account_id, file_id))
        return None if obj is None else obj.facts

    def read_final_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes:
        obj = self.final[(account_id, file_id)]
        if obj.facts.version_id != version_id:
            raise KeyError("pinned final version is gone")
        return obj.data[:max_bytes + 1]

    def issue_read_url(self, account_id: int, file_id: UUID, ttl_seconds: int) -> str:
        return f"https://storage.invalid/final/{account_id}/{file_id}?expires={int(ttl_seconds)}"

    def list_expired_staging(self, older_than: datetime) -> Sequence[tuple[int, UUID]]:
        return [k for k, v in self.staging.items() if v and v[-1].facts.created_at < older_than]

    def list_final(self, account_id: int | None = None) -> Sequence[tuple[int, UUID]]:
        return [k for k in self.final if account_id is None or k[0] == account_id]

    def list_expired_final(self, account_id: int | None, older_than: datetime) -> Sequence[tuple[int, UUID]]:
        return [k for k, obj in self.final.items()
                if (account_id is None or k[0] == account_id) and obj.facts.created_at < older_than]

    def delete_staging(self, account_id: int, file_id: UUID) -> WriteResult[None]:
        self.staging.pop((account_id, file_id), None)
        return WriteResult.committed(None)

    def delete_final(self, account_id: int, file_id: UUID) -> WriteResult[None]:
        self.final.pop((account_id, file_id), None)
        return WriteResult.committed(None)


__all__ = ["MockGoogleProofVerifier", "MockModelProvider", "MockObjectStorage"]
