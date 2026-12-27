"""R05 S3 adapter: exact requests and outcome mapping, verified offline with botocore Stubber (no network, no AWS account)."""
import base64
import io
import json
import uuid
from datetime import UTC, datetime, timedelta

import boto3
import pytest
from app.adapters.s3 import S3ObjectStorage, S3Settings, StorageUnavailable
from app.ports.outcome import CommitOutcome
from app.ports.storage import ObjectStorage
from botocore.exceptions import EndpointConnectionError, ReadTimeoutError
from botocore.response import StreamingBody
from botocore.stub import Stubber

BUCKET = "chajayou-materials-test"
ACC = 7
FID = uuid.UUID("11111111-1111-4111-8111-111111111111")
STAGING = f"staging/{ACC}/{FID}"
FINAL = f"final/{ACC}/{FID}"
SHA = base64.b64encode(b"\x01" * 32).decode()
OTHER_SHA = base64.b64encode(b"\x02" * 32).decode()
WHEN = datetime(2026, 12, 21, 3, 0, tzinfo=UTC)


@pytest.fixture
def s3():
    # Dummy credentials only sign locally; Stubber intercepts every API call before any network I/O.
    client = boto3.client("s3", region_name="ap-northeast-2", aws_access_key_id="testing", aws_secret_access_key="testing")
    with Stubber(client) as stub:
        yield client, stub
        stub.assert_no_pending_responses()


@pytest.fixture
def storage(s3):
    return S3ObjectStorage(s3[0], S3Settings(bucket=BUCKET))


def head(version="v1", sha=SHA, size=10, ctype="image/png", checksum=True):
    body = {"VersionId": version, "ContentLength": size, "ContentType": ctype, "LastModified": WHEN, "Metadata": {"sha256": sha}}
    if checksum:
        body["ChecksumSHA256"] = sha
    return body


def test_protocol(storage):
    assert isinstance(storage, ObjectStorage)


def test_settings_validation():
    with pytest.raises(ValueError):
        S3Settings(bucket="b", staging_prefix="same/", final_prefix="same/")
    with pytest.raises(ValueError):
        S3Settings(bucket="b", staging_prefix="/abs/")


# ---------------------------------------------------------------- F01 grant (local signing, no network)
def test_upload_grant_binds_exact_key_size_type_and_checksum(storage):
    grant = storage.issue_upload_grant(ACC, FID, 1234, "image/png", SHA, ttl_seconds=300)
    assert grant.fields["key"] == STAGING
    assert grant.fields["Content-Type"] == "image/png" and grant.fields["x-amz-meta-sha256"] == SHA
    policy = json.loads(base64.b64decode(grant.fields["policy"]))
    assert ["content-length-range", 1234, 1234] in policy["conditions"]
    assert {"key": STAGING} in policy["conditions"] and {"bucket": BUCKET} in policy["conditions"]
    assert {"x-amz-checksum-sha256": SHA} in policy["conditions"]
    expires = datetime.fromisoformat(policy["expiration"].replace("Z", "+00:00"))
    assert timedelta(seconds=290) < expires - datetime.now(UTC) <= timedelta(seconds=300)
    assert BUCKET in grant.url


def test_read_url_targets_final_key_only(storage):
    url = storage.issue_read_url(ACC, FID, ttl_seconds=60)
    assert f"/{FINAL}" in url and "X-Amz-Expires=60" in url and "staging" not in url


def test_presigned_urls_can_use_host_accessible_minio_endpoint():
    from botocore.config import Config

    internal = boto3.client("s3", region_name="us-east-1", endpoint_url="http://minio:9000",
                            aws_access_key_id="testing", aws_secret_access_key="testing",
                            config=Config(signature_version="s3v4", s3={"addressing_style": "path"}))
    public = boto3.client("s3", region_name="us-east-1", endpoint_url="http://127.0.0.1:19000",
                          aws_access_key_id="testing", aws_secret_access_key="testing",
                          config=Config(signature_version="s3v4", s3={"addressing_style": "path"}))
    adapter = S3ObjectStorage(internal, S3Settings(bucket=BUCKET), public)

    upload = adapter.issue_upload_grant(ACC, FID, 12, "image/png", SHA, ttl_seconds=300)
    read = adapter.issue_read_url(ACC, FID, ttl_seconds=60)

    assert upload.url.startswith(f"http://127.0.0.1:19000/{BUCKET}")
    assert read.startswith(f"http://127.0.0.1:19000/{BUCKET}/{FINAL}")


# ---------------------------------------------------------------- staging
def test_stat_staging_and_missing(storage, s3):
    _, stub = s3
    stub.add_response("head_object", head(), {"Bucket": BUCKET, "Key": STAGING, "ChecksumMode": "ENABLED"})
    stub.add_client_error("head_object", service_error_code="404", http_status_code=404,
                          expected_params={"Bucket": BUCKET, "Key": STAGING, "ChecksumMode": "ENABLED"})
    facts = storage.stat_staging(ACC, FID)
    assert (facts.version_id, facts.size_bytes, facts.sha256, facts.media_type) == ("v1", 10, SHA, "image/png")
    assert storage.stat_staging(ACC, FID) is None


def test_stat_without_bound_checksum_is_not_usable(storage, s3):
    s3[1].add_response("head_object", {**head(checksum=False), "Metadata": {}})
    assert storage.stat_staging(ACC, FID) is None


def test_metadata_checksum_used_when_s3_checksum_absent(storage, s3):
    s3[1].add_response("head_object", head(checksum=False))
    assert storage.stat_staging(ACC, FID).sha256 == SHA


def test_read_staging_bytes_pins_version_and_bounds_range(storage, s3):
    data = b"x" * 20
    s3[1].add_response("get_object", {"Body": StreamingBody(io.BytesIO(data), len(data))},
                       {"Bucket": BUCKET, "Key": STAGING, "VersionId": "v1", "Range": "bytes=0-10"})
    assert storage.read_staging_bytes(ACC, FID, "v1", max_bytes=10) == data[:11]


def test_storage_failure_raises_without_secrets(storage, s3):
    s3[1].add_client_error("head_object", service_error_code="AccessDenied", http_status_code=403)
    with pytest.raises(StorageUnavailable) as err:
        storage.stat_final(ACC, FID)
    assert "AccessDenied" in str(err.value) and FINAL not in str(err.value) and BUCKET not in str(err.value)


# ---------------------------------------------------------------- promotion
COPY = {"Bucket": BUCKET, "Key": FINAL, "IfNoneMatch": "*", "MetadataDirective": "COPY", "ChecksumAlgorithm": "SHA256",
        "CopySource": {"Bucket": BUCKET, "Key": STAGING, "VersionId": "v1"}}


def test_promote_creates_final_once_with_if_none_match(storage, s3):
    s3[1].add_response("copy_object", {}, COPY)
    s3[1].add_response("head_object", head(version="f1"), {"Bucket": BUCKET, "Key": FINAL, "ChecksumMode": "ENABLED"})
    result = storage.promote_final(ACC, FID, "v1")
    assert result.outcome is CommitOutcome.COMMITTED and result.value.version_id == "f1"


def test_promote_retry_with_same_checksum_is_committed(storage, s3):
    s3[1].add_client_error("copy_object", service_error_code="PreconditionFailed", http_status_code=412, expected_params=COPY)
    s3[1].add_response("head_object", head(version="f1"), {"Bucket": BUCKET, "Key": FINAL, "ChecksumMode": "ENABLED"})
    s3[1].add_response("head_object", head(version="v1"), {"Bucket": BUCKET, "Key": STAGING, "VersionId": "v1", "ChecksumMode": "ENABLED"})
    result = storage.promote_final(ACC, FID, "v1")
    assert result.outcome is CommitOutcome.COMMITTED and result.value.version_id == "f1"


def test_promote_existing_final_with_different_checksum_is_not_committed(storage, s3):
    s3[1].add_client_error("copy_object", service_error_code="PreconditionFailed", http_status_code=412)
    s3[1].add_response("head_object", head(version="f1", sha=OTHER_SHA))
    s3[1].add_response("head_object", head(version="v1"))
    assert storage.promote_final(ACC, FID, "v1").outcome is CommitOutcome.NOT_COMMITTED


@pytest.mark.parametrize("code,status,expected", [
    ("NoSuchVersion", 404, CommitOutcome.NOT_COMMITTED),   # pinned staging version gone: nothing copied
    ("AccessDenied", 403, CommitOutcome.NOT_COMMITTED),    # refused request: no effect
    ("ConditionalRequestConflict", 409, CommitOutcome.UNKNOWN),
    ("InternalError", 500, CommitOutcome.UNKNOWN),
])
def test_promote_error_mapping(storage, s3, code, status, expected):
    s3[1].add_client_error("copy_object", service_error_code=code, http_status_code=status)
    assert storage.promote_final(ACC, FID, "v1").outcome is expected


@pytest.mark.parametrize("exc", [EndpointConnectionError(endpoint_url="https://s3.example"),
                                 ReadTimeoutError(endpoint_url="https://s3.example")])
def test_promote_lost_connection_is_unknown(storage, exc, monkeypatch):
    def lost(**_):
        raise exc
    monkeypatch.setattr(storage._s3, "copy_object", lost)
    assert storage.promote_final(ACC, FID, "v1").outcome is CommitOutcome.UNKNOWN


def test_promote_succeeded_but_facts_unreadable_is_unknown(storage, s3):
    s3[1].add_response("copy_object", {})
    s3[1].add_client_error("head_object", service_error_code="InternalError", http_status_code=500)
    assert storage.promote_final(ACC, FID, "v1").outcome is CommitOutcome.UNKNOWN


# ---------------------------------------------------------------- S03 inventory and deletion
def test_inventory_parses_only_well_formed_keys(storage, s3):
    old, new = WHEN - timedelta(days=2), WHEN
    s3[1].add_response("list_objects_v2", {"Contents": [
        {"Key": STAGING, "LastModified": old}, {"Key": f"staging/{ACC}/{uuid.uuid4()}", "LastModified": new},
        {"Key": "staging/not-a-number/x", "LastModified": old}, {"Key": f"staging/{ACC}/{FID}/extra", "LastModified": old}]},
        {"Bucket": BUCKET, "Prefix": "staging/"})
    s3[1].add_response("list_objects_v2", {"Contents": [{"Key": FINAL, "LastModified": old}]},
                       {"Bucket": BUCKET, "Prefix": f"final/{ACC}/"})
    assert storage.list_expired_staging(WHEN - timedelta(days=1)) == [(ACC, FID)]
    assert storage.list_final(ACC) == [(ACC, FID)]


def test_delete_removes_every_version_of_exact_key_only(storage, s3):
    neighbour = f"{STAGING}0"
    s3[1].add_response("list_object_versions", {
        "Versions": [{"Key": STAGING, "VersionId": "v1"}, {"Key": STAGING, "VersionId": "v2"}, {"Key": neighbour, "VersionId": "n1"}],
        "DeleteMarkers": [{"Key": STAGING, "VersionId": "d1"}]}, {"Bucket": BUCKET, "Prefix": STAGING})
    s3[1].add_response("delete_objects", {}, {"Bucket": BUCKET, "Delete": {"Quiet": True, "Objects": [
        {"Key": STAGING, "VersionId": "v1"}, {"Key": STAGING, "VersionId": "v2"}, {"Key": STAGING, "VersionId": "d1"}]}})
    assert storage.delete_staging(ACC, FID).outcome is CommitOutcome.COMMITTED


def test_delete_partial_errors_are_unknown(storage, s3):
    s3[1].add_response("list_object_versions", {"Versions": [{"Key": FINAL, "VersionId": "f1"}]})
    s3[1].add_response("delete_objects", {"Errors": [{"Key": FINAL, "VersionId": "f1", "Code": "InternalError"}]})
    assert storage.delete_final(ACC, FID).outcome is CommitOutcome.UNKNOWN


def test_delete_listing_failure_is_not_committed(storage, s3):
    s3[1].add_client_error("list_object_versions", service_error_code="AccessDenied", http_status_code=403)
    assert storage.delete_final(ACC, FID).outcome is CommitOutcome.NOT_COMMITTED


def test_expired_final_inventory_filters_by_last_modified(storage, s3):
    old, new = WHEN - timedelta(days=2), WHEN
    s3[1].add_response("list_objects_v2", {"Contents": [
        {"Key": FINAL, "LastModified": old},
        {"Key": f"final/{ACC}/{uuid.uuid4()}", "LastModified": new},
        {"Key": "final/not-a-number/x", "LastModified": old},
    ]}, {"Bucket": BUCKET, "Prefix": f"final/{ACC}/"})
    assert storage.list_expired_final(ACC, WHEN - timedelta(days=1)) == [(ACC, FID)]
