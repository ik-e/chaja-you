from types import SimpleNamespace
import unittest

from lesson_registration.platforms.kmong.host_ports import HostViewerRuntime


class HostPermission(unittest.TestCase):
    def test_only_explicitly_allowed_mock_registration_account_is_granted(self):
        request = {
            "platform_id": "PL01", "environment": "MOCK", "access_id": "access",
            "generation": 1, "expected_account_id": "linked-id",
            "scope": {"purpose": "WORK_GOAL", "operation": "REGISTER"},
        }
        session = SimpleNamespace(registration_id="registration", generation=1)
        for allowed, native_key, expected in (
            (("linked-id", "mock-account"), "mock-account", "GRANTED"),
            (None, "mock-account", "NOT_APPLICABLE"),
            (("linked-id", "mock-account"), "another-account", "NOT_APPLICABLE"),
            (("another-id", "mock-account"), "mock-account", "NOT_APPLICABLE"),
        ):
            with self.subTest(allowed=allowed, native_key=native_key):
                remote = SimpleNamespace(
                    sessions={"registration": session},
                    authenticate=lambda command: {"connection": {"account_ref": native_key}},
                )
                runtime = HostViewerRuntime(None, remote, {}, mock_registration_account=allowed)
                runtime._sessions[("access", 1)] = "registration"
                result = runtime.verify(request)
                self.assertEqual(result["native_account_key"], native_key)
                self.assertEqual(result["permission"], expected)
