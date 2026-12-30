"""Create the local S3 test bucket and the browser CORS policy."""

from __future__ import annotations

import os
import time
from urllib.parse import urlsplit
from urllib.error import URLError
from urllib.request import urlopen

import boto3
from botocore.exceptions import ClientError


endpoint = os.environ["S3_ENDPOINT_URL"]
bucket = os.environ["S3_BUCKET"]
client = boto3.client("s3", endpoint_url=endpoint, region_name=os.environ["AWS_REGION"])

for _ in range(60):
    try:
        with urlopen(endpoint + "/_localstack/health", timeout=2):
            break
    except (OSError, URLError):
        time.sleep(1)
else:
    raise SystemExit("local S3 service did not become ready")

try:
    client.create_bucket(Bucket=bucket)
except ClientError as exc:
    if exc.response.get("Error", {}).get("Code") not in {"BucketAlreadyOwnedByYou", "BucketAlreadyExists"}:
        raise

client.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={"Status": "Enabled"})
origins = [v.strip() for v in os.getenv("LOCAL_BROWSER_ORIGINS", "http://127.0.0.1:15173,http://localhost:15173").split(",") if v.strip()]
for origin in origins:
    parsed = urlsplit(origin)
    if (parsed.scheme != "http" or parsed.hostname not in {"127.0.0.1", "localhost"}
            or parsed.port is None or parsed.path or parsed.query or parsed.fragment or parsed.username):
        raise SystemExit("local browser origin must be an exact loopback origin with port")
if not origins:
    raise SystemExit("local browser origin missing")
client.put_bucket_cors(
    Bucket=bucket,
    CORSConfiguration={
        "CORSRules": [
            {
                "AllowedOrigins": origins,
                "AllowedMethods": ["POST", "GET", "HEAD"],
                "AllowedHeaders": ["*"],
                "ExposeHeaders": ["ETag", "x-amz-version-id"],
                "MaxAgeSeconds": 300,
            }
        ]
    },
)
