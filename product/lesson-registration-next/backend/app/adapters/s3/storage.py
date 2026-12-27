"""S3 ObjectStorage adapter (FILE-01, ports v0.2). Private versioned bucket; no network calls happen at import.

Keys are derived here, never chosen by clients:
    staging: {staging_prefix}{account_id}/{file_id}   (bucket versioning pins the uploaded version)
    final:   {final_prefix}{account_id}/{file_id}     (immutable; created once with If-None-Match: *)
The declared SHA-256 (base64) is bound to the upload by the POST policy as x-amz-meta-sha256 and, where S3
supports it, x-amz-checksum-sha256. Actual bytes are re-verified by R03 before promotion.
Presigned URLs and grant fields are returned for immediate use only; they are never logged here.
Failures of read/list/grant calls raise StorageUnavailable (R03 maps any storage exception to 503).
"""
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from botocore.exceptions import (
    BotoCoreError,
    ClientError,
    ConnectionClosedError,
    EndpointConnectionError,
    ReadTimeoutError,
)

from app.ports.outcome import WriteResult
from app.ports.storage import ObjectFacts, UploadGrant

_TRANSPORT = (EndpointConnectionError, ConnectionClosedError, ReadTimeoutError)
_NOT_FOUND = {"404", "NoSuchKey", "NoSuchVersion", "NotFound"}


class StorageUnavailable(Exception):
    """Storage could not answer. Message carries the AWS error code only (no keys, URLs or credentials)."""


@dataclass(frozen=True)
class S3Settings:
    bucket: str
    staging_prefix: str = "staging/"
    final_prefix: str = "final/"

    def __post_init__(self) -> None:
        for p in (self.staging_prefix, self.final_prefix):
            if not p.endswith("/") or p.startswith("/"):
                raise ValueError("prefixes must end with '/' and be relative")
        if self.staging_prefix == self.final_prefix:
            raise ValueError("staging and final prefixes must differ")


def _code(exc: ClientError) -> str:
    return str(exc.response.get("Error", {}).get("Code", ""))


def _status(exc: ClientError) -> int:
    return int(exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode", 0) or 0)


class S3ObjectStorage:
    def __init__(self, client, settings: S3Settings, presign_client=None) -> None:
        self._s3 = client          # boto3 S3 client; credentials come from the runtime IAM role, not from code
        self._presign = presign_client or client
        self._cfg = settings

    # ------------------------------------------------------------ keys
    def _staging_key(self, account_id: int, file_id: UUID) -> str:
        return f"{self._cfg.staging_prefix}{int(account_id)}/{UUID(str(file_id))}"

    def _final_key(self, account_id: int, file_id: UUID) -> str:
        return f"{self._cfg.final_prefix}{int(account_id)}/{UUID(str(file_id))}"

    @staticmethod
    def _parse(prefix: str, key: str) -> tuple[int, UUID] | None:
        if not key.startswith(prefix):
            return None
        parts = key[len(prefix):].split("/")
        if len(parts) != 2:
            return None
        try:
            return int(parts[0]), UUID(parts[1])
        except ValueError:
            return None

    def _read(self, fn, **kwargs):
        try:
            return fn(Bucket=self._cfg.bucket, **kwargs)
        except ClientError as exc:
            if _code(exc) in _NOT_FOUND:
                return None
            raise StorageUnavailable(f"storage error {_code(exc) or _status(exc)}") from None
        except BotoCoreError as exc:
            raise StorageUnavailable(f"storage transport error {type(exc).__name__}") from None

    def _facts(self, head: dict | None) -> ObjectFacts | None:
        if head is None:
            return None
        sha = head.get("ChecksumSHA256") or head.get("Metadata", {}).get("sha256")
        if not sha:
            return None  # an object without a bound checksum is never treated as a usable upload
        return ObjectFacts(version_id=head.get("VersionId") or "null", size_bytes=int(head["ContentLength"]), sha256=sha,
                           media_type=head.get("ContentType", "application/octet-stream"), created_at=head["LastModified"])

    # ------------------------------------------------------------ F01 grant
    def issue_upload_grant(self, account_id: int, file_id: UUID, size_bytes: int, media_type: str,
                           sha256: str, ttl_seconds: int) -> UploadGrant:
        if size_bytes <= 0 or ttl_seconds <= 0:
            raise ValueError("size and ttl must be positive")
        key = self._staging_key(account_id, file_id)
        fields = {"Content-Type": media_type, "x-amz-meta-sha256": sha256,
                  "x-amz-checksum-algorithm": "SHA256", "x-amz-checksum-sha256": sha256}
        conditions = [{"Content-Type": media_type}, {"x-amz-meta-sha256": sha256},
                      {"x-amz-checksum-algorithm": "SHA256"}, {"x-amz-checksum-sha256": sha256},
                      ["content-length-range", size_bytes, size_bytes]]
        expires_at = datetime.now(UTC) + timedelta(seconds=ttl_seconds)
        try:
            post = self._presign.generate_presigned_post(Bucket=self._cfg.bucket, Key=key, Fields=fields,
                                                         Conditions=conditions, ExpiresIn=ttl_seconds)
        except (BotoCoreError, ClientError) as exc:
            raise StorageUnavailable(f"cannot sign upload grant ({type(exc).__name__})") from None
        return UploadGrant(url=post["url"], fields=dict(post["fields"]), expires_at=expires_at)

    # ------------------------------------------------------------ staging
    def stage_imported_image(self, account_id: int, file_id: UUID, data: bytes, media_type: str, sha256: str) -> None:
        """Server-owned import uses the same staging/final verification as F01."""
        try:
            self._s3.put_object(Bucket=self._cfg.bucket, Key=self._staging_key(account_id, file_id),
                                Body=data, ContentType=media_type, Metadata={"sha256": sha256},
                                ChecksumSHA256=sha256, IfNoneMatch="*")
        except (BotoCoreError, ClientError) as exc:
            raise StorageUnavailable(f"import staging failed ({type(exc).__name__})") from None

    def stat_staging(self, account_id: int, file_id: UUID) -> ObjectFacts | None:
        return self._facts(self._read(self._s3.head_object, Key=self._staging_key(account_id, file_id), ChecksumMode="ENABLED"))

    def read_staging_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes:
        return self._read_version_bytes(self._staging_key(account_id, file_id), version_id, max_bytes)

    def read_final_bytes(self, account_id: int, file_id: UUID, version_id: str, max_bytes: int) -> bytes:
        return self._read_version_bytes(self._final_key(account_id, file_id), version_id, max_bytes)

    def _read_version_bytes(self, key: str, version_id: str, max_bytes: int) -> bytes:
        got = self._read(self._s3.get_object, Key=key, VersionId=version_id,
                         Range=f"bytes=0-{int(max_bytes)}")  # max_bytes + 1 bytes: lets the caller detect oversize
        if got is None:
            raise StorageUnavailable("pinned object version is gone")
        try:
            return got["Body"].read(int(max_bytes) + 1)
        except BotoCoreError as exc:
            raise StorageUnavailable(f"storage transport error {type(exc).__name__}") from None
        finally:
            got["Body"].close()

    # ------------------------------------------------------------ promotion
    def promote_final(self, account_id: int, file_id: UUID, staging_version_id: str) -> WriteResult[ObjectFacts]:
        staging_key, final_key = self._staging_key(account_id, file_id), self._final_key(account_id, file_id)
        try:
            self._s3.copy_object(Bucket=self._cfg.bucket, Key=final_key, IfNoneMatch="*", MetadataDirective="COPY",
                                 ChecksumAlgorithm="SHA256",
                                 CopySource={"Bucket": self._cfg.bucket, "Key": staging_key, "VersionId": staging_version_id})
        except ClientError as exc:
            code, status = _code(exc), _status(exc)
            if code == "PreconditionFailed" or status == 412:
                return self._compare_existing(account_id, file_id, staging_version_id)
            if code in _NOT_FOUND or status == 404:
                return WriteResult.not_committed()   # pinned staging version absent: nothing was copied
            if 400 <= status < 500 and code != "ConditionalRequestConflict" and status != 409:
                return WriteResult.not_committed()   # request refused (e.g. AccessDenied): no effect
            return WriteResult.unknown()             # 409 concurrent write, 5xx: copy may or may not exist
        except _TRANSPORT:
            return WriteResult.unknown()             # lost during copy; retry is safe (If-None-Match)
        except BotoCoreError:
            return WriteResult.unknown()
        try:
            facts = self.stat_final(account_id, file_id)
        except StorageUnavailable:
            return WriteResult.unknown()             # copy succeeded but facts unreadable: reread later
        return WriteResult.committed(facts) if facts is not None else WriteResult.unknown()

    def _compare_existing(self, account_id: int, file_id: UUID, staging_version_id: str) -> WriteResult[ObjectFacts]:
        try:
            final = self.stat_final(account_id, file_id)
            pinned = self._facts(self._read(self._s3.head_object, Key=self._staging_key(account_id, file_id),
                                            VersionId=staging_version_id, ChecksumMode="ENABLED"))
        except StorageUnavailable:
            return WriteResult.unknown()
        if final is None or pinned is None:
            return WriteResult.unknown()
        return WriteResult.committed(final) if final.sha256 == pinned.sha256 else WriteResult.not_committed()

    # ------------------------------------------------------------ F02 / final
    def stat_final(self, account_id: int, file_id: UUID) -> ObjectFacts | None:
        return self._facts(self._read(self._s3.head_object, Key=self._final_key(account_id, file_id), ChecksumMode="ENABLED"))

    def issue_read_url(self, account_id: int, file_id: UUID, ttl_seconds: int) -> str:
        try:
            return self._presign.generate_presigned_url("get_object", ExpiresIn=int(ttl_seconds),
                                                        Params={"Bucket": self._cfg.bucket, "Key": self._final_key(account_id, file_id)})
        except (BotoCoreError, ClientError) as exc:
            raise StorageUnavailable(f"cannot sign read URL ({type(exc).__name__})") from None

    # ------------------------------------------------------------ S03 inventory and deletion
    def _list(self, prefix: str) -> list[dict]:
        out: list[dict] = []
        try:
            for page in self._s3.get_paginator("list_objects_v2").paginate(Bucket=self._cfg.bucket, Prefix=prefix):
                out.extend(page.get("Contents", []))
        except (BotoCoreError, ClientError) as exc:
            raise StorageUnavailable(f"cannot list objects ({type(exc).__name__})") from None
        return out

    def list_expired_staging(self, older_than: datetime) -> Sequence[tuple[int, UUID]]:
        found = []
        for obj in self._list(self._cfg.staging_prefix):
            parsed = self._parse(self._cfg.staging_prefix, obj["Key"])
            if parsed and obj["LastModified"] < older_than:
                found.append(parsed)
        return found

    def list_final(self, account_id: int | None = None) -> Sequence[tuple[int, UUID]]:
        prefix = self._cfg.final_prefix if account_id is None else f"{self._cfg.final_prefix}{int(account_id)}/"
        return [p for p in (self._parse(self._cfg.final_prefix, o["Key"]) for o in self._list(prefix)) if p]

    def list_expired_final(self, account_id: int | None, older_than: datetime) -> Sequence[tuple[int, UUID]]:
        prefix = self._cfg.final_prefix if account_id is None else f"{self._cfg.final_prefix}{int(account_id)}/"
        return [parsed for obj in self._list(prefix)
                if obj["LastModified"] < older_than
                if (parsed := self._parse(self._cfg.final_prefix, obj["Key"])) is not None]

    def _delete_all_versions(self, key: str) -> WriteResult[None]:
        try:
            targets: list[dict] = []
            for page in self._s3.get_paginator("list_object_versions").paginate(Bucket=self._cfg.bucket, Prefix=key):
                for v in page.get("Versions", []) + page.get("DeleteMarkers", []):
                    if v["Key"] == key:   # exact key only: never delete a neighbour sharing the prefix
                        targets.append({"Key": key, "VersionId": v["VersionId"]})
        except (ClientError, BotoCoreError):
            return WriteResult.not_committed()   # nothing deleted yet
        try:
            for i in range(0, len(targets), 1000):
                resp = self._s3.delete_objects(Bucket=self._cfg.bucket, Delete={"Objects": targets[i:i + 1000], "Quiet": True})
                if resp.get("Errors"):
                    return WriteResult.unknown()   # partial deletion: reread before deciding
        except ClientError as exc:
            return WriteResult.not_committed() if i == 0 and 400 <= _status(exc) < 500 else WriteResult.unknown()
        except BotoCoreError:
            return WriteResult.unknown()
        return WriteResult.committed(None)

    def delete_staging(self, account_id: int, file_id: UUID) -> WriteResult[None]:
        return self._delete_all_versions(self._staging_key(account_id, file_id))

    def delete_final(self, account_id: int, file_id: UUID) -> WriteResult[None]:
        return self._delete_all_versions(self._final_key(account_id, file_id))
