"""Bounded tool contract; no live platform or paid model call."""

from datetime import UTC, datetime, timedelta

import pytest
from app.ai.runtime import AIRuntime
from app.ai.work_recovery import (
    FieldScope,
    HostResult,
    ObservedElement,
    RecoveryScope,
    ToolBroker,
    recovery_profile,
    run_recovery,
)
from app.ports.model_provider import ModelResult, ModelStatus

NOW = datetime(2026, 12, 27, tzinfo=UTC)


class Host:
    def __init__(self):
        self.calls = []
        self.allow = True
        self.ambiguous = False
        self.unknown = False

    def preflight(self, call):
        return self.allow

    def validate_binding(self, semantic, element):
        return (
            not self.ambiguous
            and semantic == "title"
            and element.label == "Title"
            and element.control_type == "input"
        )

    def execute(self, call):
        self.calls.append(call)
        if call.tool_name == "observe":
            return HostResult(
                "completed",
                "not_reached",
                ("ev1",),
                (ObservedElement("el1", "ev1", "edit", "textbox", "Title", "input", True, True),),
            )
        if call.tool_name == "navigate":
            return HostResult("completed", "not_reached")
        return HostResult(
            "unknown" if self.unknown else "completed",
            "unknown" if self.unknown else "confirmed",
            ("ev2",),
        )


def setup(host=None, max_calls=8):
    scope = RecoveryScope(
        frozenset({"edit"}),
        {"edit": frozenset({"form"})},
        {"save": "edit"},
        {"title": FieldScope("edit", frozenset({"approved-title"}))},
    )
    host = host or Host()
    return host, ToolBroker(
        scope,
        host,
        lambda: NOW,
        NOW + timedelta(seconds=120),
        max_calls,
        "inv",
        lambda: True,
        current_page="edit",
    )


def call(b, n, name, **args):
    return b.handle({"tool_call_id": str(n), "tool_name": name, "arguments": args})


def binding(b):
    assert (
        call(b, 1, "observe", page_ref="edit", scope_ref="form")["execution_status"] == "completed"
    )
    return call(
        b,
        2,
        "propose_runtime_binding",
        semantic_ref="title",
        observed_element_ref="el1",
        evidence_refs=["ev1"],
    )


def test_binding_scope_value_and_duplicate_dispatch():
    h, b = setup()
    r = binding(b)
    ref = r["bounded_projection"]["runtime_binding_ref"]
    assert (
        call(
            b,
            3,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref=ref,
            approved_value_ref="unapproved",
        )["execution_status"]
        == "not_reached"
    )
    done = call(
        b,
        4,
        "fill",
        page_ref="edit",
        field_ref_or_runtime_binding_ref=ref,
        approved_value_ref="approved-title",
    )
    assert done["tool_action_effect"] == "confirmed" and h.calls[-1].element_ref == "el1"
    assert (
        call(
            b,
            4,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref=ref,
            approved_value_ref="approved-title",
        )
        == done
    )
    assert (
        call(b, 4, "click", page_ref="edit", action_ref_or_runtime_binding_ref="save")[
            "execution_status"
        ]
        == "not_reached"
    )
    assert (
        call(
            b,
            5,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref="title",
            approved_value_ref="approved-title",
        )["execution_status"]
        == "not_reached"
    )
    assert [c.tool_name for c in h.calls] == ["observe", "fill"]


def test_unknown_effect_stops_all_additional_calls():
    h, b = setup()
    ref = binding(b)["bounded_projection"]["runtime_binding_ref"]
    h.unknown = True
    assert (
        call(
            b,
            3,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref=ref,
            approved_value_ref="approved-title",
        )["tool_action_effect"]
        == "unknown"
    )
    assert (
        call(b, 4, "click", page_ref="edit", action_ref_or_runtime_binding_ref="save")[
            "execution_status"
        ]
        == "not_reached"
    )
    assert len(h.calls) == 2


def test_unverified_binding_and_forbidden_tools_are_never_executed():
    h, b = setup()
    h.ambiguous = True
    assert binding(b)["execution_status"] == "not_reached"
    assert call(b, 3, "navigate", page_ref="https://evil.test")["execution_status"] == "not_reached"
    assert call(b, 4, "evaluate", script="fixture")["execution_status"] == "not_reached"
    assert (
        call(
            b,
            5,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref="title",
            approved_value_ref="approved-title",
            value="injected",
        )["execution_status"]
        == "not_reached"
    )
    assert [c.tool_name for c in h.calls] == ["observe"]


def test_navigation_invalidates_binding_and_deadline_and_claim_are_rechecked():
    h, b = setup()
    ref = binding(b)["bounded_projection"]["runtime_binding_ref"]
    assert call(b, 3, "navigate", page_ref="edit")["execution_status"] == "completed"
    assert (
        call(
            b,
            4,
            "fill",
            page_ref="edit",
            field_ref_or_runtime_binding_ref=ref,
            approved_value_ref="approved-title",
        )["execution_status"]
        == "not_reached"
    )
    h.allow = False
    assert (
        call(b, 5, "click", page_ref="edit", action_ref_or_runtime_binding_ref="save")[
            "execution_status"
        ]
        == "not_reached"
    )
    b.active = lambda: False
    assert (
        call(b, 6, "observe", page_ref="edit", scope_ref="form")["execution_status"]
        == "not_reached"
    )
    assert [c.tool_name for c in h.calls] == ["observe", "navigate"]


def test_model_loop_observes_then_returns_candidate_only():
    h, b = setup()
    requests = []

    class Provider:
        def generate(self, request):
            requests.append(request)
            if len(requests) == 1:
                return ModelResult(
                    ModelStatus.OK,
                    {
                        "decision": {
                            "tool_call": {
                                "tool_call_id": "1",
                                "tool_name": "observe",
                                "arguments": {"page_ref": "edit", "scope_ref": "form"},
                            }
                        }
                    },
                    1,
                    1,
                )
            assert (
                request.input["tool_results"][0]["bounded_projection"]["elements"][0]["label"]
                == "Title"
            )
            return ModelResult(
                ModelStatus.OK,
                {
                    "decision": {
                        "final_disposition": {
                            "disposition": "candidate_complete",
                            "evidence_refs": ["ev1"],
                            "unresolved": [],
                        }
                    }
                },
                1,
                1,
            )

    runtime = AIRuntime(
        Provider(),
        {"w03-recovery-v1": recovery_profile(30000, 2000)},
        lambda: NOW,
        transfer_authorized=lambda _: True,
    )
    result = run_recovery(
        runtime,
        b,
        {
            "work_ref": "work1",
            "goal_ref": "goal1",
            "operation": "UPDATE",
            "target_ref": "target1",
            "error": {
                "reason_code": "structure_changed",
                "phase": "input_element_check",
                "effect_state": "not_reached",
            },
            "reference": {"row_ref": "ref1", "version": 1, "digest": "a" * 64},
        },
        1,
        4,
    )
    assert result["disposition"] == "candidate_complete"
    assert len(requests) == 2 and [c.tool_name for c in h.calls] == ["observe"]


def test_revoked_consent_after_first_model_turn_prevents_followup_and_effect():
    h, b = setup()
    consent = {"allowed": True}
    b.active = lambda: consent["allowed"]
    requests = []

    class Provider:
        def generate(self, request):
            requests.append(request)
            consent["allowed"] = False  # withdrawal after first request, before tool call
            return ModelResult(
                ModelStatus.OK,
                {
                    "decision": {
                        "tool_call": {
                            "tool_call_id": "1",
                            "tool_name": "click",
                            "arguments": {
                                "page_ref": "edit",
                                "action_ref_or_runtime_binding_ref": "save",
                            },
                        }
                    }
                },
                1,
                1,
            )

    runtime = AIRuntime(
        Provider(),
        {"w03-recovery-v1": recovery_profile(30000, 2000)},
        lambda: NOW,
        transfer_authorized=lambda _: consent["allowed"],
    )
    result = run_recovery(
        runtime,
        b,
        {
            "work_ref": "work1",
            "goal_ref": "goal1",
            "operation": "UPDATE",
            "target_ref": "target1",
            "error": {
                "reason_code": "structure_changed",
                "phase": "input_element_check",
                "effect_state": "not_reached",
            },
            "reference": {"row_ref": "ref1", "version": 1, "digest": "a" * 64},
        },
        1,
        4,
    )
    assert result["disposition"] == "hold" and len(requests) == 1 and h.calls == []


@pytest.mark.parametrize(
    "fault",
    ["lost", "wrong_invocation", "wrong_call", "unexpected_projection", "secret", "wrong_page"],
)
def test_remote_broker_does_not_replay_invalid_or_lost_worker_result(fault):
    from app.ai.work_recovery import RemoteToolBroker

    h, worker = setup()
    dispatch = []

    def transport(request):
        dispatch.append(request)
        result = worker.handle(request)
        if fault == "lost":
            raise TimeoutError()
        if fault == "wrong_invocation":
            result["invocation_id"] = "other"
        if fault == "wrong_call":
            result["tool_call_id"] = "other"
        if fault == "unexpected_projection":
            result["bounded_projection"]["runtime_binding_ref"] = "injected"
        if fault == "secret":
            result["bounded_projection"]["raw_dom"] = "private"
        if fault == "wrong_page":
            result["bounded_projection"]["elements"][0]["page_ref"] = "other"
        return result

    mirror = RemoteToolBroker(
        worker.scope, transport, lambda: NOW, worker.deadline, 8, "inv", lambda: True
    )
    assert (
        call(mirror, 1, "observe", page_ref="edit", scope_ref="form")["tool_action_effect"]
        == "unknown"
    )
    assert (
        call(mirror, 1, "observe", page_ref="edit", scope_ref="form")["execution_status"]
        == "not_reached"
    )
    assert (
        call(mirror, 2, "click", page_ref="edit", action_ref_or_runtime_binding_ref="save")[
            "execution_status"
        ]
        == "not_reached"
    )
    assert len(dispatch) == 1 and mirror.observations == {}


def test_remote_broker_deduplicates_and_checks_withdrawal_before_ipc():
    from app.ai.work_recovery import RemoteToolBroker

    h, worker = setup()
    dispatch = []
    active = {"ok": True}

    def transport(request):
        dispatch.append(request)
        return worker.handle(request)

    mirror = RemoteToolBroker(
        worker.scope, transport, lambda: NOW, worker.deadline, 8, "inv", lambda: active["ok"]
    )
    result = call(mirror, 1, "observe", page_ref="edit", scope_ref="form")
    assert result == call(mirror, 1, "observe", page_ref="edit", scope_ref="form")
    active["ok"] = False
    assert (
        call(mirror, 2, "click", page_ref="edit", action_ref_or_runtime_binding_ref="save")[
            "execution_status"
        ]
        == "not_reached"
    )
    assert len(dispatch) == 1


@pytest.mark.parametrize("verifier_mode", ["confirmed", "wrong_claim", "missing", "unknown"])
def test_recovery_disposition_is_not_attempt_result(verifier_mode):
    from uuid import UUID

    from app.ai.work_recovery import execute_recovery_attempt
    from app.ports.external import AttemptEvidence, EffectState, WriteCommand
    from app.ports.types import CreateTarget, Purpose

    h, b = setup()
    command = WriteCommand(
        9, 1, 1, CreateTarget(1, UUID("11111111-1111-4111-8111-111111111111")), Purpose.CREATE, 1
    )

    class Provider:
        def generate(self, request):
            return ModelResult(
                ModelStatus.OK,
                {
                    "decision": {
                        "final_disposition": {
                            "disposition": "candidate_complete",
                            "evidence_refs": [],
                            "unresolved": [],
                        }
                    }
                },
                1,
                1,
            )

    runtime = AIRuntime(
        Provider(),
        {"w03-recovery-v1": recovery_profile(30000, 2000)},
        lambda: NOW,
        transfer_authorized=lambda _: True,
    )
    checked = []

    def verify(cmd, disposition, broker):
        checked.append(disposition)
        if verifier_mode == "missing":
            return None
        return AttemptEvidence(
            EffectState.UNKNOWN if verifier_mode == "unknown" else EffectState.CONFIRMED,
            8 if verifier_mode == "wrong_claim" else cmd.claim_record_id,
        )

    result = execute_recovery_attempt(
        command,
        runtime,
        b,
        {
            "work_ref": "work1",
            "goal_ref": "goal1",
            "operation": "CREATE",
            "target_ref": "target1",
            "error": {
                "reason_code": "structure_changed",
                "phase": "input_element_check",
                "effect_state": "not_reached",
            },
            "reference": {"row_ref": "ref1", "version": 1, "digest": "a" * 64},
        },
        4,
        verify,
    )
    assert checked[0]["disposition"] == "candidate_complete"
    assert result.effect is (
        EffectState.CONFIRMED if verifier_mode == "confirmed" else EffectState.UNKNOWN
    )


def test_turn_schema_enforces_exactly_one_decision():
    from app.ai.work_recovery import TURN_SCHEMA
    from jsonschema import Draft202012Validator

    validator = Draft202012Validator(TURN_SCHEMA)
    tool = {
        "tool_call_id": "call1",
        "tool_name": "propose_runtime_binding",
        "arguments": {
            "semantic_ref": "title",
            "observed_element_ref": "el1",
            "evidence_refs": ["ev1"],
        },
    }
    final = {"disposition": "candidate_complete", "evidence_refs": ["ev1"], "unresolved": []}
    assert validator.is_valid({"decision": {"tool_call": tool}})
    assert validator.is_valid({"decision": {"final_disposition": final}})
    assert not validator.is_valid({"decision": {"tool_call": tool, "final_disposition": final}})
    assert not validator.is_valid(
        {"decision": {"final_disposition": {**final, "disposition": "continue"}}}
    )
    assert not validator.is_valid({"decision": {}})
    assert not validator.is_valid({"tool_call_batch": [tool], "final_disposition": final})


def test_duplicate_binding_proposal_with_new_call_id_reuses_admitted_binding():
    h, b = setup()
    b.current_page = "edit"
    b.observations["el1"] = ObservedElement(
        "el1", "ev1", "edit", "textbox", "Title", "input", True, True
    )
    b.evidence.add("ev1")
    args = {"semantic_ref": "title", "observed_element_ref": "el1", "evidence_refs": ["ev1"]}
    a = call(b, 1, "propose_runtime_binding", **args)
    c = call(b, 2, "propose_runtime_binding", **args)
    assert a["execution_status"] == c["execution_status"] == "completed"
    assert (
        a["bounded_projection"]["runtime_binding_ref"]
        == c["bounded_projection"]["runtime_binding_ref"]
    )
    assert len(b.bindings) == 1
    b.observations["el2"] = ObservedElement(
        "el2", "ev2", "edit", "textbox", "Title", "input", True, True
    )
    rejected = call(
        b,
        3,
        "propose_runtime_binding",
        semantic_ref="title",
        observed_element_ref="el2",
        evidence_refs=["ev2"],
    )
    assert rejected["execution_status"] == "not_reached" and len(b.bindings) == 1
    assert not h.calls


@pytest.mark.parametrize(
    'case, max_calls, max_turns, expected_observes, disposition',
    [('fresh', 8, 4, 2, 'candidate_complete'),
     ('again_rejected', 8, 4, 2, 'hold'),
     ('tools_exhausted', 3, 4, 1, 'hold'),
     ('turns_exhausted', 8, 3, 1, 'hold'),
     ('consent_revoked', 8, 4, 1, 'hold')],
)
def test_candidate_controlled_refresh_after_binding_rejection(case, max_calls, max_turns,
                                                      expected_observes, disposition):
    """Actual AIRuntime/ToolBroker entry points, deterministic provider, no writes."""
    active = {'allowed': True}

    class RefreshHost(Host):
        def execute(self, call):
            assert call.tool_name == 'observe' and call.scope_ref == 'form'
            self.calls.append(call)
            n = len(self.calls)
            return HostResult('completed', 'not_reached', (f'ev{n}',), (
                ObservedElement(f'el{n}', f'ev{n}', 'edit', 'textbox', 'Title', 'input', True, True),
            ))

        def validate_binding(self, semantic, element):
            assert semantic == 'title'
            if case == 'consent_revoked':
                active['allowed'] = False
            return element.element_ref == 'el2' and case == 'fresh'

    h, b = setup(RefreshHost(), max_calls=max_calls)
    b.candidate_only = True
    b.active = lambda: active['allowed']
    requests = []

    class Provider:
        def generate(self, request):
            requests.append(request)
            turn = len(requests)
            if turn == 1:
                decision = {'tool_call': {'tool_call_id': '1', 'tool_name': 'observe',
                                         'arguments': {'page_ref': 'edit', 'scope_ref': 'form'}}}
            elif turn in (2, 3):
                n = turn - 1
                if n == 2:
                    history = request.input['prior_tool_calls']
                    feedback = request.input['tool_results']
                    assert len(history) == len(feedback) == 3
                    assert history[-1]['tool_call_id'].startswith('code-refresh:')
                    assert history[-1]['tool_call_id'] == feedback[-1]['tool_call_id']
                    assert history[-1]['arguments'] == {'page_ref': 'edit', 'scope_ref': 'form'}
                    assert feedback[1]['bounded_projection']['reason_code'] == 'binding_unverified'
                    assert [e['element_ref'] for e in request.input['observation']] == ['el2']
                decision = {'tool_call': {'tool_call_id': str(turn), 'tool_name': 'propose_runtime_binding',
                                         'arguments': {'semantic_ref': 'title', 'observed_element_ref': f'el{n}',
                                                       'evidence_refs': [f'ev{n}']}}}
            else:
                assert request.input['tool_results'][-1]['bounded_projection']['runtime_binding_ref']
                decision = {'final_disposition': {'disposition': 'candidate_complete',
                                                  'evidence_refs': ['ev2'], 'unresolved': []}}
            return ModelResult(ModelStatus.OK, {'decision': decision}, 1, 1)

    runtime = AIRuntime(Provider(), {'w03-recovery-v1': recovery_profile(30000, 2000)},
                        lambda: NOW, transfer_authorized=lambda _: True)
    result = run_recovery(runtime, b, {
        'work_ref': 'work1', 'goal_ref': 'goal1', 'operation': 'UPDATE', 'target_ref': 'target1',
        'error': {'reason_code': 'structure_changed', 'phase': 'input_element_check', 'effect_state': 'not_reached'},
        'reference': {'row_ref': 'ref1', 'version': 1, 'digest': 'a' * 64},
    }, 1, max_turns)
    assert result['disposition'] == disposition
    assert len(h.calls) == expected_observes
    assert b.calls <= max_calls and len(requests) <= max_turns
    assert not b.unknown and not b.partial_effect
    if case == 'fresh':
        assert len(b.bindings) == 1 and next(iter(b.bindings.values()))[1].element_ref == 'el2'
    else:
        assert not b.bindings and not b.observations
