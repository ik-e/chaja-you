"""Create the local S3 test bucket and the browser CORS policy."""

from __future__ import annotations

import os
import time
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
client.put_bucket_cors(
    Bucket=bucket,
    CORSConfiguration={
        "CORSRules": [
            {
                "AllowedOrigins": ["http://127.0.0.1:15173", "http://localhost:15173"],
                "AllowedMethods": ["POST", "GET", "HEAD"],
                "AllowedHeaders": ["*"],
                "ExposeHeaders": ["ETag", "x-amz-version-id"],
                "MaxAgeSeconds": 300,
            }
        ]
    },
)
