"""Product registration executor: R03 frozen approval -> K1..K6 on the verified session (MOCK).

The runtime's access binding is stood in for by ``FakeBindings``: it hands the executor a
signed-in stdlib FormPage and the verified target/connection, exactly as
``RuntimeAccessBindings.bind_verified_attempt`` does with the Chromium session.
"""
import copy
import unittest
from uuid import uuid4

import support as s
from lesson_registration.app.errors import AppError
from lesson_registration.app.knowledge import Knowledge
from lesson_registration.platforms.kmong import KmongAdapter, KmongError
from lesson_registration.platforms.kmong.registration_port import (
    KmongRegistrationExecutor, NotPrepared, accepted_from_frozen)
from lesson_registration.platforms.kmong.runtime_binding import KmongSubmissionObserver

PROFILE_REF = Knowledge().resolve("kmong")["profile"]["ref"]


class FakeBindings:
    """Stands in for RuntimeAccessBindings: one access, one verified session, attempts bound once."""

    def __init__(self, page, access_id, generation, verified):
        self.page, self.key, self.verified = page, (access_id, generation), verified
        self.attempts = {}

    def bind_verified_attempt(self, access_id, generation, attempt_id, make_context):
        if (access_id, generation) != self.key or attempt_id in self.attempts:
            raise PermissionError("access or attempt cannot be bound")
        context = make_context(self.page, copy.deepcopy(self.verified))
        self.attempts[attempt_id] = context
        return context

    def observe_context(self, access_id, generation, attempt_id):
        return self.attempts.get(attempt_id) if (access_id, generation) == self.key else None


class RegistrationPort(unittest.TestCase):
    def setUp(self):
        self.site = s.mock_kmong.MockKmong().start()
        self.addCleanup(self.site.stop)
        self.page = s.FormPage(self.site.base_url)
        s.human_login(self.page, self.site)
        base = s.base_accepted()["scope"]
        self.values = copy.deepcopy(base["values"])
        self.access = {"access_id": str(uuid4()), "generation": 1}
        self.verified = {
            "registration_id": str(uuid4()), "owner_ref": "synthetic-owner",
            "target": dict(base["target"]),
            "connection": {"connection_ref": "conn-test", "verified_generation": 1,
                           "account_ref": base["target"]["external_account_ref"]}}
        self.bindings = FakeBindings(self.page, self.access["access_id"], 1, self.verified)
        image = base["assets"][0]
        self.reads = []
        self.image_bytes = s.SHARED_IMAGE.read_bytes()

        def read_asset(asset_id):
            self.reads.append(asset_id)
            return self.image_bytes if asset_id == image["asset_id"] else b""

        self.executor = KmongRegistrationExecutor(
            self.bindings.bind_verified_attempt, read_asset, s.fixed_clock, profile_ref=PROFILE_REF)

    def request(self, *, values="default", permit=lambda: None, attempt_id=None):
        frozen = {"intent": {"target": {"kind": "NEW", "path": "/p", "new_slot": "m"}, "goal_key": "kmong.product",
                             "operation": "REGISTER", "platform_id": "PL01",
                             "external_account_id": str(uuid4())},
                  "scope_digest": "0" * 64, "values": [], "effects": [],
                  "prepared_values": copy.deepcopy(self.values) if values == "default" else values,
                  "answers": {}}
        return {"kind": "EFFECT", "environment": "MOCK", "platform_id": "PL01", "goal_key": "kmong.product",
                "operation": "REGISTER", "attempt_id": attempt_id or str(uuid4()), "access": dict(self.access),
                "frozen": frozen, "permit_check": permit}

    def test_frozen_values_submit_once_and_observe_confirms(self):
        self.values["packages"][0]["minutes_per_session"] = 60
        request = self.request()
        report = self.executor.execute(request)
        self.assertEqual((report["attempted"], report["outcome"]), (True, "RETURNED"))
        self.assertTrue(report["evidence_ref"])
        self.assertEqual(self.site.submissions, 1)
        self.assertEqual(self.reads, ["synthetic-image"])
        context = self.bindings.attempts[request["attempt_id"]]
        self.assertEqual(context.accepted["scope"]["values"], self.values)        # nothing added or changed
        self.assertEqual(context.accepted["scope"]["target"], self.verified["target"])

        records = []
        observer = KmongSubmissionObserver(KmongAdapter(), self.bindings.observe_context,
                                           lambda req, readback: records.append(readback) or str(uuid4()))
        seen = observer.observe({"environment": "MOCK", "platform_id": "PL01", "goal_key": "kmong.product",
                                 "operation": "REGISTER", "attempt_id": request["attempt_id"],
                                 "access": dict(self.access), "expected": {"prepared_values": None}})
        self.assertEqual(seen["query_outcome"], "RETURNED")
        self.assertEqual(seen["native_target"]["native_object_key"], records[0].product_id)
        self.assertEqual(self.site.submissions, 1)                               # observe never resubmits

    def test_off_step_minutes_stop_before_any_page_action(self):
        self.values["packages"][0]["minutes_per_session"] = 50
        before = list(self.page.log)
        # Stopped on a local check before the platform was asked anything: reported as not sent, with the cause.
        self.assertEqual(self.executor.execute(self.request()),
                         {"attempted": False, "outcome": "NOT_REACHED", "reason_code": "VALIDATION_FAILED"})
        self.assertEqual(self.page.log, before)
        self.assertEqual(self.site.submissions, 0)

    def test_changed_approved_image_bytes_prevent_submission(self):
        self.image_bytes = bytes([self.image_bytes[0] ^ 1]) + self.image_bytes[1:]
        report = self.executor.execute(self.request())
        self.assertEqual(report, {"attempted": False, "outcome": "NOT_REACHED", "reason_code": "VALIDATION_FAILED"})
        self.assertEqual(self.reads, ["synthetic-image"])
        self.assertEqual(self.site.submissions, 0)

    def test_no_verified_session_for_the_access_reports_not_reached_and_touches_nothing(self):
        def lost(access_id, generation, attempt_id, make_context):
            raise AppError("AUTH_REQUIRED", "접속 확인에 실패했습니다.")  # e.g. the server restarted and lost the session
        executor = KmongRegistrationExecutor(lost, lambda asset_id: b"", s.fixed_clock, profile_ref=PROFILE_REF)
        before = list(self.page.log)
        self.assertEqual(executor.execute(self.request()), {"attempted": False, "outcome": "NOT_REACHED"})
        self.assertEqual((self.page.log, self.site.submissions), (before, 0))

        def broken(access_id, generation, attempt_id, make_context):
            raise AppError("RUNTIME_ERROR", "unexpected")  # any other failure still propagates: R03 records unknown
        executor = KmongRegistrationExecutor(broken, lambda asset_id: b"", s.fixed_clock, profile_ref=PROFILE_REF)
        with self.assertRaises(AppError):
            executor.execute(self.request())

    def test_permit_refused_before_submission_sends_nothing(self):
        calls = []

        def permit():
            calls.append(1)
            if len(calls) >= 2:
                raise AppError("PERMISSION_DENIED", "revoked")

        report = self.executor.execute(self.request(permit=permit))
        self.assertEqual(report, {"attempted": False, "outcome": "NOT_REACHED"})
        self.assertEqual(self.site.submissions, 0)

    def test_permit_refused_at_k6_sends_nothing(self):
        calls = []

        def permit():
            calls.append(1)
            if len(calls) == 5:   # K1..K4 checks pass; the 5th is the one right before K6 dispatch
                raise AppError("AUTH_REQUIRED", "expired")

        report = self.executor.execute(self.request(permit=permit))
        self.assertEqual(report, {"attempted": False, "outcome": "NOT_REACHED"})
        self.assertEqual(len(calls), 5)
        self.assertEqual(self.site.submissions, 0)

    def test_missing_prepared_values_stop_before_any_page_action(self):
        before = list(self.page.log)
        for values in (None, {}):
            with self.assertRaises(NotPrepared):
                self.executor.execute(self.request(values=values))
        self.assertEqual(self.page.log, before)
        self.assertEqual(self.site.submissions, 0)

    def test_invalid_frozen_values_are_not_corrected(self):
        values = copy.deepcopy(self.values)
        values["title"] = "짧음"
        self.assertEqual(self.executor.execute(self.request(values=values)),
                         {"attempted": False, "outcome": "NOT_REACHED", "reason_code": "VALIDATION_FAILED"})
        self.assertEqual(self.site.submissions, 0)

    def test_the_platform_refusing_the_submission_is_reported_as_a_sent_and_refused_request(self):
        self.site.faults["submit"] = "reject_validation"  # explicit 4xx: the site says it received nothing
        report = self.executor.execute(self.request())
        self.assertEqual(report, {"attempted": True, "outcome": "ERROR", "reason_code": "VALIDATION_FAILED"})
        self.assertEqual(self.site.submissions, 0)

    def test_an_unknown_effect_still_propagates_and_is_never_reported_as_a_refusal(self):
        self.site.faults["submit"] = "drop_after_commit"  # the site committed and the answer was lost
        with self.assertRaises(KmongError) as caught:
            self.executor.execute(self.request())
        self.assertEqual((caught.exception.code, caught.exception.verdict), ("EFFECT_UNKNOWN", "unknown"))
        self.assertEqual(self.site.submissions, 1)

    def test_same_attempt_is_never_bound_twice(self):
        request = self.request()
        self.executor.execute(request)
        with self.assertRaises(PermissionError):
            self.executor.execute(dict(request))
        self.assertEqual(self.site.submissions, 1)

    def test_wrong_generation_is_refused_without_page_action(self):
        before = list(self.page.log)
        request = self.request()
        request["access"] = {**self.access, "generation": 2}
        with self.assertRaises(PermissionError):
            self.executor.execute(request)
        self.assertEqual(self.page.log, before)

    def test_scope_uses_verified_session_not_request_target(self):
        frozen = self.request()["frozen"]
        frozen["intent"]["target"]["new_slot"] = "attacker-slot"
        accepted = accepted_from_frozen(frozen, self.verified, PROFILE_REF)
        self.assertEqual(accepted["scope"]["target"]["slot_ref"], self.verified["target"]["slot_ref"])
        bad = copy.deepcopy(self.verified)
        bad["connection"]["account_ref"] = "someone-else"
        with self.assertRaises(ValueError):
            accepted_from_frozen(frozen, bad, PROFILE_REF)


if __name__ == "__main__":
    unittest.main()
