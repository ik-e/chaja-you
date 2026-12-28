"""Offline tests for scoped short-lived credential brokering."""

from __future__ import annotations

import json
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from credential_broker import CredentialCache, assume_role


def aws_result(expiry: datetime | None = None) -> SimpleNamespace:
    expires = expiry or datetime.now(timezone.utc) + timedelta(hours=1)
    return SimpleNamespace(
        stdout=json.dumps(
            {
                "Credentials": {
                    "AccessKeyId": "synthetic-access-id",
                    "SecretAccessKey": "synthetic-secret-value",
                    "SessionToken": "synthetic-session-token",
                    "Expiration": expires.isoformat(),
                }
            }
        )
    )


class CredentialBrokerTests(unittest.TestCase):
    def test_assumes_exact_role_and_does_not_echo_secrets_in_arguments(self):
        seen = {}

        def run(args, **kwargs):
            seen["args"] = args
            seen["kwargs"] = kwargs
            return aws_result()

        value = assume_role("arn:aws:iam::123456789012:role/DevCell01Api", run=run)
        self.assertEqual(value["Version"], 1)
        self.assertEqual(value["AccessKeyId"], "synthetic-access-id")
        self.assertEqual(seen["args"][seen["args"].index("--role-arn") + 1], "arn:aws:iam::123456789012:role/DevCell01Api")
        self.assertFalse(seen["kwargs"]["shell"])
        self.assertEqual(seen["kwargs"]["stderr"], -3)

    def test_cache_reuses_credentials_until_refresh_window(self):
        calls = []

        def run(args, **kwargs):
            calls.append(args)
            return aws_result()

        cache = CredentialCache("arn:aws:iam::123456789012:role/DevCell01Api", run=run)
        first = cache.get()
        second = cache.get()
        self.assertIs(first, second)
        self.assertEqual(len(calls), 1)

    def test_expired_credentials_are_rejected(self):
        with self.assertRaises(ValueError):
            assume_role(
                "arn:aws:iam::123456789012:role/DevCell01Api",
                run=lambda *_args, **_kwargs: aws_result(datetime.now(timezone.utc) - timedelta(seconds=1)),
            )


if __name__ == "__main__":
    unittest.main()
