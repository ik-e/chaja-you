#!/usr/bin/env python3
"""TASK-072 v0.7: synthetic R03 → R04 → R05 handoff checks.

Run with python3 and this file's name. The three simulated roles run in one
process. Pins, policy, evidence and dispatch counts are fixtures, with no
production API, database, AI calls or external platform effects.
"""
import unittest
from dataclasses import asdict, dataclass, replace


@dataclass(frozen=True)
class Reference:
    revision: str
    digest: str
    generation: int


@dataclass(frozen=True)
class Notice:
    phase: str
    old: Reference
    new: Reference


@dataclass(frozen=True)
class Effect:
    target: str
    applied_value: str
    effect: str
    scope: str
    success_criterion: str


class R03Reference:
    def __init__(self, current):
        self.current = current

    def publish(self, phase, new):
        notice = Notice(phase, self.current, new)
        if phase in {"ACTIVE_CONFIRMED", "ROLLBACK_CONFIRMED"}:
            self.current = new
        return notice


class R04Plan:
    def __init__(self, pin):
        self.pin = pin
        self.state = "CURRENT"

    def accept(self, notice):
        if notice.phase not in {"ACTIVE_CONFIRMED", "ROLLBACK_CONFIRMED"}:
            return
        if self.pin is None or notice.new.generation > self.pin.generation:
            self.state = "STALE"

    def confirm_comparison(self, current):
        self.pin = current
        self.state = "CURRENT"


@dataclass
class Controls:
    approval_valid: bool = True
    user_authorized: bool = True
    operator_enabled: bool = True
    supported_scope: bool = True
    both_references_failed: bool = True
    normal_recovered: bool = False
    read_allowed: bool = True
    send_phase: str = "NOT_SENT"


@dataclass(frozen=True)
class Comparison:
    reference: Reference
    observed: dict[str, str]


class R05Execution:
    def __init__(self, original_pin, approved_effect):
        self.original_pin = original_pin
        self.approved_effect = approved_effect
        self.comparison_record = None
        self.dispatches = 0

    def keep_approval(self, plan, current, comparison, controls):
        if plan.pin is None:
            return "HOLD"
        if comparison is not None and comparison.reference != current:
            plan.state = "STALE"
            return "HOLD"
        if (not controls.approval_valid or not controls.user_authorized
                or comparison is None or asdict(self.approved_effect) != comparison.observed):
            plan.state = "STALE"
            return "REAPPROVAL_REQUIRED"
        self.comparison_record = (self.original_pin, current, comparison.observed.copy())
        plan.confirm_comparison(current)
        return "APPROVAL_RETAINED"

    def dispatch_exception(self, plan, current, controls):
        # A prior send takes priority over stop/policy. Only a permitted
        # read-only result check can follow it.
        if controls.send_phase != "NOT_SENT":
            return "READ_ONLY_RECONCILE" if controls.read_allowed else "HOLD"
        if (plan.state != "CURRENT" or plan.pin != current
                or self.comparison_record is None or self.comparison_record[1] != current):
            return "HOLD"
        if (not controls.operator_enabled or not controls.supported_scope
                or not controls.both_references_failed or controls.normal_recovered
                or not controls.approval_valid or not controls.user_authorized):
            return "HOLD"
        self.dispatches += 1
        controls.send_phase = "SENT"
        return "SENT"


class HandoffIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.v1 = Reference("v1", "digest-a", 1)
        self.v2 = Reference("v2", "digest-b", 2)
        self.rolled_back = Reference("v1", "digest-a", 3)
        self.effect = Effect("lesson-17", "Intermediate", "UPDATE", "lesson title", "same ID readback")
        self.r03 = R03Reference(self.v1)
        self.plan = R04Plan(self.v1)
        self.r05 = R05Execution(self.v1, self.effect)
        self.controls = Controls()

    def change(self):
        notice = self.r03.publish("ACTIVE_CONFIRMED", self.v2)
        self.plan.accept(notice)

    def proof(self, observed=None):
        return Comparison(self.r03.current, asdict(self.effect) if observed is None else observed)

    def prepare_exception(self):
        self.change()
        outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), self.controls)
        self.assertEqual(outcome, "APPROVAL_RETAINED")
        self.assertEqual(self.r05.dispatches, 0)

    def dispatch(self):
        return self.r05.dispatch_exception(self.plan, self.r03.current, self.controls)

    def test_pending_reference_does_not_replace_current(self):
        for phase in ("CANDIDATE_VALIDATED", "SAVED_INACTIVE", "ACTIVATION_CHECKING"):
            with self.subTest(phase=phase):
                self.plan.accept(self.r03.publish(phase, self.v2))
                self.assertEqual((self.r03.current, self.plan.pin, self.plan.state),
                                 (self.v1, self.v1, "CURRENT"))
        self.assertEqual(self.r05.dispatches, 0)

    def test_confirmed_change_holds_until_r05_verifies_and_preserves_original_pin(self):
        self.change()
        self.assertEqual(self.plan.state, "STALE")
        self.assertEqual(self.dispatch(), "HOLD")
        proof = asdict(self.effect)
        outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(proof), self.controls)
        self.assertEqual(outcome, "APPROVAL_RETAINED")
        self.assertEqual((self.plan.pin, self.plan.state), (self.v2, "CURRENT"))
        self.assertEqual(self.r05.comparison_record, (self.v1, self.v2, proof))
        self.assertEqual(self.r05.original_pin, self.v1)
        self.assertEqual(self.r05.dispatches, 0)

    def test_any_changed_effect_dimension_requires_reapproval(self):
        self.change()
        for key in asdict(self.effect):
            with self.subTest(field=key):
                proof = asdict(replace(self.effect, **{key: "changed"}))
                outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(proof), self.controls)
                self.assertEqual(outcome, "REAPPROVAL_REQUIRED")
                self.assertEqual((self.plan.state, self.plan.pin), ("STALE", self.v1))
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual(self.r05.dispatches, 0)

    def test_unproven_effect_dimension_requires_reapproval(self):
        self.change()
        for key in asdict(self.effect):
            with self.subTest(field=key):
                proof = asdict(self.effect)
                del proof[key]
                outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(proof), self.controls)
                self.assertEqual(outcome, "REAPPROVAL_REQUIRED")
                self.assertEqual(self.plan.state, "STALE")
        self.assertIsNone(self.r05.comparison_record)
        self.assertEqual(self.r05.dispatches, 0)

    def test_expired_approval_or_lost_permission_cannot_be_retained(self):
        self.change()
        for flag in ("approval_valid", "user_authorized"):
            with self.subTest(flag=flag):
                controls = replace(self.controls, **{flag: False})
                result = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), controls)
                self.assertEqual(result, "REAPPROVAL_REQUIRED")
        self.assertEqual(self.plan.state, "STALE")
        self.assertEqual(self.r05.dispatches, 0)

    def test_same_digest_rollback_marks_original_generation_stale(self):
        self.r03.publish("ACTIVE_CONFIRMED", self.v2)
        notice = self.r03.publish("ROLLBACK_CONFIRMED", self.rolled_back)
        self.assertEqual(self.plan.pin.digest, notice.new.digest)
        self.assertNotEqual(self.plan.pin.generation, notice.new.generation)
        self.assertEqual(self.dispatch(), "HOLD")  # Before delivery of the notice
        self.plan.accept(notice)
        self.assertEqual(self.plan.state, "STALE")
        result = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), self.controls)
        self.assertEqual(result, "APPROVAL_RETAINED")
        self.assertEqual(self.plan.pin, self.rolled_back)
        self.assertEqual(self.r05.dispatches, 0)

    def test_rollback_notice_with_missing_plan_pin_remains_on_hold(self):
        self.plan.pin = None
        self.r03.publish("ACTIVE_CONFIRMED", self.v2)
        self.plan.accept(self.r03.publish("ROLLBACK_CONFIRMED", self.rolled_back))
        self.assertEqual(self.plan.state, "STALE")
        result = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), self.controls)
        self.assertEqual(result, "HOLD")
        self.assertEqual(self.r05.dispatches, 0)

    def test_prior_generation_comparison_cannot_clear_rollback_stale(self):
        self.prepare_exception()
        previous_proof = self.proof()
        self.plan.accept(self.r03.publish("ROLLBACK_CONFIRMED", self.rolled_back))
        result = self.r05.keep_approval(self.plan, self.r03.current, previous_proof, self.controls)
        self.assertEqual(result, "HOLD")
        self.assertEqual(self.plan.state, "STALE")
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual(self.r05.dispatches, 0)

    def test_no_validated_comparison_means_no_exception_dispatch(self):
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual(self.r05.dispatches, 0)

    def test_lost_activation_notice_blocks_previously_validated_plan(self):
        self.prepare_exception()
        old_pin = self.plan.pin
        self.r03.publish("ACTIVE_CONFIRMED", Reference("v3", "digest-c", 3))

        # R04 never receives the notice and still considers the plan current.
        self.assertEqual((self.plan.state, self.plan.pin), ("CURRENT", old_pin))
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

    def test_lost_rollback_notices_block_same_digest_at_new_generation(self):
        self.prepare_exception()
        old_pin = self.plan.pin
        self.r03.publish("ROLLBACK_CONFIRMED", self.rolled_back)
        self.r03.publish("ACTIVE_CONFIRMED", replace(self.v2, generation=4))

        self.assertEqual((self.plan.state, self.plan.pin), ("CURRENT", old_pin))
        self.assertEqual(self.plan.pin.digest, self.r03.current.digest)
        self.assertNotEqual(self.plan.pin.generation, self.r03.current.generation)
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

    def test_duplicate_notice_does_not_unblock_stale_or_invalidate_fresh_plan(self):
        self.prepare_exception()
        new = Reference("v3", "digest-c", 3)
        notice = self.r03.publish("ACTIVE_CONFIRMED", new)
        for _ in range(2):
            self.plan.accept(notice)
            self.assertEqual((self.plan.state, self.plan.pin), ("STALE", self.v2))
            self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

        outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), self.controls)
        self.assertEqual(outcome, "APPROVAL_RETAINED")
        self.plan.accept(notice)
        self.assertEqual((self.plan.state, self.plan.pin), ("CURRENT", new))
        self.assertEqual(self.r05.dispatches, 0)
        self.assertEqual(self.dispatch(), "SENT")
        self.plan.accept(notice)
        self.assertEqual(self.dispatch(), "READ_ONLY_RECONCILE")
        self.assertEqual(self.r05.dispatches, 1)

    def test_out_of_order_notices_do_not_restore_old_plan_or_pin(self):
        self.prepare_exception()
        older = self.r03.publish("ACTIVE_CONFIRMED", Reference("v3", "digest-c", 3))
        newest = self.r03.publish("ROLLBACK_CONFIRMED", replace(self.v2, generation=4))

        for notice in (newest, older):
            self.plan.accept(notice)
            self.assertEqual((self.plan.state, self.plan.pin), ("STALE", self.v2))
            self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

        outcome = self.r05.keep_approval(self.plan, self.r03.current, self.proof(), self.controls)
        self.assertEqual(outcome, "APPROVAL_RETAINED")
        self.plan.accept(older)
        self.assertEqual((self.plan.state, self.plan.pin), ("CURRENT", newest.new))
        self.assertEqual(self.r05.dispatches, 0)
        self.assertEqual(self.dispatch(), "SENT")
        self.assertEqual(self.r05.dispatches, 1)

    def test_dispatch_holds_when_authoritative_generation_is_unavailable(self):
        self.prepare_exception()
        outcome = self.r05.dispatch_exception(self.plan, None, self.controls)
        self.assertEqual(outcome, "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

    def test_operator_stop_after_approval_recheck_blocks_dispatch(self):
        self.prepare_exception()
        self.controls.operator_enabled = False
        self.assertEqual(self.dispatch(), "HOLD")
        self.assertEqual((self.controls.send_phase, self.r05.dispatches), ("NOT_SENT", 0))

    def test_other_dispatch_guards_are_rechecked(self):
        self.prepare_exception()
        changes = {
            "supported_scope": False, "both_references_failed": False,
            "normal_recovered": True, "approval_valid": False, "user_authorized": False,
        }
        for field, value in changes.items():
            with self.subTest(field=field):
                controls = replace(self.controls, **{field: value})
                self.assertEqual(self.r05.dispatch_exception(self.plan, self.r03.current, controls), "HOLD")
                self.assertEqual(controls.send_phase, "NOT_SENT")
        self.assertEqual(self.r05.dispatches, 0)

    def test_prior_sent_or_unknown_is_read_only_even_after_operator_stop(self):
        self.prepare_exception()
        for phase in ("SENT", "SEND_UNKNOWN"):
            for permitted in (True, False):
                with self.subTest(phase=phase, read_allowed=permitted):
                    controls = replace(self.controls, send_phase=phase, operator_enabled=False,
                                       read_allowed=permitted)
                    expected = "READ_ONLY_RECONCILE" if permitted else "HOLD"
                    self.assertEqual(self.r05.dispatch_exception(self.plan, self.r03.current, controls),
                                     expected)
                    self.assertEqual(controls.send_phase, phase)
        self.assertEqual(self.r05.dispatches, 0)

    def test_authorized_unsent_exception_dispatches_once(self):
        self.prepare_exception()
        self.assertEqual(self.dispatch(), "SENT")
        self.assertEqual(self.dispatch(), "READ_ONLY_RECONCILE")
        self.assertEqual(self.r05.dispatches, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
