"""RuntimeAccessBindings.bind_verified_attempt: the executor gets only the verified session facts.

No browser: a stand-in session carries the fields RemoteRuntime sets at FINISH.
"""
import types
import unittest

from lesson_registration.remote.access_bindings import RuntimeAccessBindings


class VerifiedAttempt(unittest.TestCase):
    def setUp(self):
        self.session = types.SimpleNamespace(
            registration_id="goal-1", owner_ref="owner-1", generation=3, state="verified", scoped_page=object(),
            identity={"environment": "mock", "platform": "kmong", "external_account_ref": "acc-1",
                      "object_kind": "service_listing", "slot_ref": "slot-goal-1"},
            connection_ref="conn-1")
        self.permits = []
        runtime = types.SimpleNamespace(sessions={"goal-1": self.session})
        self.bindings = RuntimeAccessBindings(runtime, lambda *a, **k: self.permits.append(k))
        self.bindings.bind({"scope": {"goal_id": "goal-1"}, "access_id": "A", "generation": 1},
                           {"registration_id": "goal-1", "owner_ref": "owner-1", "command": {"generation": 3}})

    def make(self, page, verified):
        return types.SimpleNamespace(page=page, verified=verified)

    def test_context_gets_verified_target_and_connection(self):
        context = self.bindings.bind_verified_attempt("A", 1, "t1", self.make)
        self.assertIs(context.page, self.session.scoped_page)
        self.assertEqual(context.verified["registration_id"], "goal-1")
        self.assertEqual(context.verified["target"]["slot_ref"], "slot-goal-1")
        self.assertEqual(context.verified["connection"],
                         {"connection_ref": "conn-1", "verified_generation": 3, "account_ref": "acc-1"})
        self.assertEqual(self.permits, [{"effect": True}])
        self.assertIs(self.bindings.observe_context("A", 1, "t1"), context)

    def test_wrong_generation_and_reused_attempt_are_refused(self):
        self.bindings.bind_verified_attempt("A", 1, "t1", self.make)
        for args in (("A", 2, "t2"), ("A", 1, "t1")):
            with self.assertRaises(PermissionError):
                self.bindings.bind_verified_attempt(*args, self.make)

    def test_session_without_verified_target_is_refused(self):
        self.session.identity = None
        with self.assertRaises(PermissionError):
            self.bindings.bind_verified_attempt("A", 1, "t1", self.make)
        self.assertIsNone(self.bindings.observe_context("A", 1, "t1"))


if __name__ == "__main__":
    unittest.main()
