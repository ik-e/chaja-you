"""TASK-072 v0.8 A안 FIELD_ADDED 합성 시험. 모델과 저장소 호출 없이 코드 판정만 재현한다.

실행: python -I -X utf8 TASK-072_v0.8-a-plan-validation-tests-20261218.py
"""
from dataclasses import dataclass, replace
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator


HERE = Path(__file__).resolve().parent
spec = spec_from_file_location(
    "representation", HERE / "TASK-072_v0.8-v11-representation-check-20261218.py"
)
representation = module_from_spec(spec)
spec.loader.exec_module(representation)
schema = representation.SCHEMA
if schema is None:
    raise RuntimeError(representation.SKIP)

DEFS = schema["$defs"]
ACTIONS = {
    action["properties"]["type"]["const"]: action["properties"]
    for action in DEFS["Reference_action"]["oneOf"]
}
VALUE_TYPES = ACTIONS["INPUT"]["value_type"]["anyOf"][0]["enum"]
PROPERTIES = DEFS["Reference_target"]["properties"]["property"]["enum"]
CONSTRAINT = Draft202012Validator(
    {"$defs": DEFS, "$ref": "#/$defs/Reference_constraint"}
)
EXPLICIT_ONLY = {"soomgo", "prompie"}
ESTABLISHED_MARKS = {
    "kmong": {"ui"}, "taling": {"ui"}, "mule": {"ui"},
    "hiphopplaya": {"dom", "js"}, "hiphople": {"js"},
}
TRANSITIONS = {"MT-15", "MT-09a", "MT-11a", "MT-12", "MT-13"}
CLS_FIELDS = {"action_types", "value_type", "duplicate_of", "is_new_item",
              "evidence_ids", "uncertainty_reason", "concise_rationale"}
REQ_FIELDS = {"requiredness", "signal_type", "signal_layer", "condition_ref",
              "evidence_ids", "concise_rationale"}
CONDITION = {"target_id": "mode", "property": "value", "expected": "offline"}
MODE_LOCATOR = "css=#mode"


@dataclass(frozen=True)
class Evidence:
    item: str
    page: str = "form"
    parent: str = "group"
    signal: str = "VISIBLE_MARK"
    layer: str = "ui"
    required: bool = False
    count: str = ""
    condition: dict | None = None


LEDGER = {
    "field": Evidence("new"),
    "required": Evidence("new", required=True),
    "optional": Evidence("new", signal="OPTIONAL_MARK"),
    "zero": Evidence("new", signal="COUNT_NOTATION", count="0/3"),
    "positive": Evidence("new", signal="COUNT_NOTATION", count="1/3", required=True),
    "peer": Evidence("peer", required=True),
    "peer_dom": Evidence("peer", layer="dom", required=True),
    "peer_js": Evidence("peer", layer="js", required=True),
    "other_page": Evidence("peer", page="other", required=True),
    "other_parent": Evidence("peer", parent="other", required=True),
    "conditional": Evidence("new", required=True, condition=CONDITION),
}


@dataclass(frozen=True)
class Candidate:
    tag: str = "custom"
    code: tuple[str, ...] = ()
    code_constraint: bool | None = None
    duplicates: tuple[str, ...] = ()
    evidence_ids: frozenset = frozenset(LEDGER)
    locator: str | None = "css=#new"


def cls(*actions, **changes):
    return dict(
        {"action_types": list(actions), "value_type": "string" if "INPUT" in actions else None,
         "duplicate_of": None, "is_new_item": True, "evidence_ids": ["field"],
         "uncertainty_reason": None, "concise_rationale": "관측 근거"},
        **changes,
    )


def req(decision, *ids, signal="VISIBLE_MARK", layer="ui", condition=None):
    return {
        "requiredness": decision, "signal_type": signal, "signal_layer": layer,
        "condition_ref": condition, "evidence_ids": list(ids), "concise_rationale": "관측 근거",
    }


def cited(output, candidate):
    ids = output.get("evidence_ids")
    if not isinstance(ids, list) or not ids or any(
        not isinstance(key, str) or key not in candidate.evidence_ids or key not in LEDGER
        for key in ids
    ):
        return []
    return [LEDGER[key] for key in ids]


def classify(output, candidate):
    actions = output.get("action_types")
    if (set(output) - CLS_FIELDS or output.get("is_new_item") is not True
            or not cited(output, candidate) or candidate.duplicates
            or output.get("duplicate_of") is not None):
        return ()
    if (not isinstance(actions, list) or not actions
            or any(not isinstance(action, str) or action not in ACTIONS for action in actions)
            or len(actions) != len(set(actions))):
        return ()
    value_type = output.get("value_type")
    if "INPUT" in actions:
        if value_type not in VALUE_TYPES:
            return ()
    elif value_type is not None:
        return ()
    if candidate.tag in {"select", "textarea"} and "INPUT" not in actions:
        return ()
    if candidate.tag in {"select", "textarea"} and value_type not in {"string", "string[]"}:
        return ()
    if candidate.tag == "textarea" and value_type != "string":
        return ()
    if candidate.tag == "button" and actions == ["INPUT"]:
        return ()
    return tuple(actions)


def required_constraint(output, candidate, platform, errors, reference_items):
    if set(output) - REQ_FIELDS:
        return None
    decision = output.get("requiredness")
    signal = output.get("signal_type")
    layer = output.get("signal_layer")
    condition = output.get("condition_ref")
    evidence = cited(output, candidate)
    if (decision not in {"REQUIRED", "OPTIONAL", "CONDITIONAL"} or not evidence
            or signal not in {"VISIBLE_MARK", "OPTIONAL_MARK", "COUNT_NOTATION",
                              "HELP_TEXT", "VALIDATION_MESSAGE"}
            or layer not in {"ui", "dom", "js"}):
        return None
    if decision != "CONDITIONAL" and condition is not None:
        return None
    local = [item for item in evidence if (item.page, item.parent) == ("form", "group")]
    matching = [item for item in local if (item.signal, item.layer) == (signal, layer)]
    observed = [item for item in matching if item.item == "new"]
    result = {"kind": "value_required", "value": decision != "OPTIONAL"}
    if decision == "CONDITIONAL":
        if (not isinstance(condition, dict) or set(condition) != {"target_id", "property", "expected"}
                or not isinstance(condition["target_id"], str)
                or condition["property"] not in PROPERTIES
                or not any(item.required and item.condition == condition for item in observed)):
            return None
        locator = reference_items.get(condition["target_id"])
        if locator is None:
            return None
        result["when"] = [{
            "target": {"locator": locator, "property": condition["property"]},
            "expected": condition["expected"],
        }]
    elif decision == "REQUIRED":
        if not any(item.required and item.condition is None for item in observed):
            return None
    else:
        explicit = any(
            item.signal == "OPTIONAL_MARK"
            or (item.signal == "COUNT_NOTATION" and item.count.startswith("0/"))
            for item in observed
        )
        absence = (
            platform not in EXPLICIT_ONLY and not errors
            and layer in ESTABLISHED_MARKS.get(platform, set())
            and any(item.item == "new" and not item.required for item in local)
            and not any(item.item == "new" and item.required for item in local)
            and any(item.item != "new" and item.required and item.condition is None
                    for item in matching)
        )
        if not (explicit or absence):
            return None
    return result if CONSTRAINT.is_valid(result) else None


class Run:
    """합성 노드 실행기. M05는 코드 병합 입구이며 이 시험에서 저장 권한이 없다."""

    def __init__(self, platform="mule", errors=0, used=0, reference_items=None):
        self.platform = platform
        self.errors = errors
        self.used = used
        self.reference_items = {"mode": MODE_LOCATOR} if reference_items is None else reference_items
        self.calls = []
        self.trace = []
        self.alerts = set()

    def call(self, task, outputs):
        for attempt in range(2):
            if self.used >= 20:
                self.alerts.add("LARGE_CHANGE_DETECTED")
                return None
            self.used += 1
            self.calls.append(task)
            output = next(outputs)
            if isinstance(output, dict):
                return output
            if attempt == 0:
                self.trace.append("MT-12")
        return None

    def run(self, candidates, proposals=()):
        if len(candidates) > 10:
            self.alerts.add("LARGE_CHANGE_DETECTED")
            return [("HOLD", None)] * len(candidates)
        outputs = iter(proposals)
        return [self.route(item, outputs) for item in candidates]

    def route(self, item, outputs):
        if self.alerts:
            return "HOLD", None
        actions = item.code
        constraint = None
        if item.code_constraint is not None:
            constraint = {"kind": "value_required", "value": item.code_constraint}
        needs_ma = not actions or ("INPUT" in actions and constraint is None)
        if needs_ma:
            self.trace.append("MT-09a")
            if not actions:
                proposal = self.call("MA-CLS", outputs)
                actions = classify(proposal, item) if proposal is not None else ()
            if "INPUT" in actions and constraint is None:
                proposal = self.call("MA-REQ", outputs)
                if proposal is not None:
                    constraint = required_constraint(
                        proposal, item, self.platform, self.errors, self.reference_items
                    )
        if not item.locator or not actions or ("INPUT" in actions and constraint is None):
            self.trace.append("MT-13")
            return "HOLD", None
        self.trace.append("MT-11a" if needs_ma else "MT-15")
        return "M05", constraint


class APlan(unittest.TestCase):
    covered = set()

    def check(self, run, items, proposals, results, calls, trace):
        self.assertEqual(run.run(items, proposals), results)
        self.assertEqual(run.calls, calls)
        self.assertEqual(run.trace, trace)
        self.covered.update(run.trace)

    def test_code_direct_and_no_req_for_non_input(self):
        self.check(Run(), [Candidate(code=("INPUT",), code_constraint=True),
                          Candidate(code=("READ", "CLICK"))], [],
                   [("M05", {"kind": "value_required", "value": True}), ("M05", None)],
                   [], ["MT-15", "MT-15"])

    def test_cls_then_req_and_item_local_hold(self):
        self.check(Run(), [Candidate()] * 3,
                   [cls("INPUT", "READ"), req("REQUIRED", "required"),
                    cls("INPUT"), req("UNKNOWN", "field", signal="NONE"), cls("READ", "CLICK")],
                   [("M05", {"kind": "value_required", "value": True}),
                    ("HOLD", None), ("M05", None)],
                   ["MA-CLS", "MA-REQ", "MA-CLS", "MA-REQ", "MA-CLS"],
                   ["MT-09a", "MT-11a", "MT-09a", "MT-13", "MT-09a", "MT-11a"])

    def test_known_type_needs_only_req(self):
        self.check(Run(), [Candidate(code=("INPUT",))], [req("REQUIRED", "required")],
                   [("M05", {"kind": "value_required", "value": True})],
                   ["MA-REQ"], ["MT-09a", "MT-11a"])

    def test_invalid_requiredness_evidence(self):
        for proposal in [req("REQUIRED", "required", signal="NONE"), req("REQUIRED"),
                         req("REQUIRED", "invented"), req("REQUIRED", "field"),
                         req("REQUIRED", "required", layer="js"),
                         req("OPTIONAL", "optional", "invented", signal="OPTIONAL_MARK"),
                         req("OPTIONAL", "positive", signal="COUNT_NOTATION")]:
            with self.subTest(proposal=proposal):
                self.check(Run(), [Candidate(code=("INPUT",))], [proposal],
                           [("HOLD", None)], ["MA-REQ"], ["MT-09a", "MT-13"])

    def test_optional_explicit_signals_even_when_absence_disabled(self):
        for platform, errors in [("mule", 0), ("soomgo", 0), ("prompie", 0), ("mule", 1)]:
            for signal, key in [("OPTIONAL_MARK", "optional"), ("COUNT_NOTATION", "zero")]:
                with self.subTest(platform=platform, errors=errors, signal=signal):
                    self.check(Run(platform, errors), [Candidate(code=("INPUT",))],
                               [req("OPTIONAL", key, signal=signal)],
                               [("M05", {"kind": "value_required", "value": False})],
                               ["MA-REQ"], ["MT-09a", "MT-11a"])

    def test_optional_absence_requires_same_scope_and_platform_mark(self):
        for platform, errors, peer, layer, expected in [
            ("mule", 0, "peer", "ui", True), ("mule", 0, None, "ui", False),
            ("mule", 0, "other_page", "ui", False), ("mule", 0, "other_parent", "ui", False),
            ("soomgo", 0, "peer", "ui", False), ("prompie", 0, "peer", "ui", False),
            ("mule", 1, "peer", "ui", False), ("hiphople", 0, "peer", "ui", False),
            ("hiphople", 0, "peer_js", "js", True), ("hiphopplaya", 0, "peer_dom", "dom", True),
        ]:
            with self.subTest(platform=platform, errors=errors, peer=peer):
                ids = ("field", peer) if peer else ("field",)
                result = ("M05", {"kind": "value_required", "value": False}) if expected else ("HOLD", None)
                self.check(Run(platform, errors), [Candidate(code=("INPUT",))],
                           [req("OPTIONAL", *ids, layer=layer)], [result], ["MA-REQ"],
                           ["MT-09a", "MT-11a" if expected else "MT-13"])

    def test_conditional_v11(self):
        result = {"kind": "value_required", "value": True, "when": [
            {"target": {"locator": MODE_LOCATOR, "property": "value"}, "expected": "offline"}
        ]}
        self.check(Run(), [Candidate(code=("INPUT",))],
                   [req("CONDITIONAL", "conditional", condition=CONDITION)], [("M05", result)],
                   ["MA-REQ"], ["MT-09a", "MT-11a"])
        doc = representation.mutate(
            lambda ref: ref["pages"][0]["items"][1]["actions"][0].update(constraints=[result])
        )
        doc["pages"][0]["items"][0]["locator"]["fixed"] = MODE_LOCATOR
        representation.VALIDATOR.validate(doc)

    def test_conditional_invalid_target_property_or_observation(self):
        for targets, condition in [
            ({}, CONDITION),
            ({"mode": MODE_LOCATOR}, dict(CONDITION, property="selected")),
            ({"mode": MODE_LOCATOR}, dict(CONDITION, expected="online")),
        ]:
            with self.subTest(targets=targets, condition=condition):
                self.check(Run(reference_items=targets), [Candidate(code=("INPUT",))],
                           [req("CONDITIONAL", "conditional", condition=condition)],
                           [("HOLD", None)], ["MA-REQ"], ["MT-09a", "MT-13"])

    def test_cls_enum_tags_duplicates_and_forbidden_fields(self):
        for item, proposal in [
            (Candidate(), cls("WRITE")), (Candidate(), cls("READ", "READ")),
            (Candidate(), cls()), (Candidate(), cls("INPUT", value_type="date")),
            (Candidate(), cls("CLICK", value_type="string")),
            (Candidate(tag="select"), cls("READ")),
            (Candidate(tag="select"), cls("INPUT", value_type="integer")),
            (Candidate(tag="textarea"), cls("CLICK")),
            (Candidate(tag="button"), cls("INPUT")),
            (Candidate(duplicates=("a", "b")), cls("CLICK", duplicate_of="a")),
            (Candidate(), cls("READ", duplicate_of="invented")),
            (Candidate(), cls("READ", is_new_item=None)),
            (Candidate(), cls("READ", locator="css=#ai")),
            (Candidate(), cls("READ", url="https://example.invalid")),
            (Candidate(locator=None), cls("READ")),
            (Candidate(evidence_ids=frozenset()), cls("READ")),
        ]:
            with self.subTest(item=item, proposal=proposal):
                self.check(Run(), [item], [proposal], [("HOLD", None)],
                           ["MA-CLS"], ["MT-09a", "MT-13"])

    def test_format_retry_success_then_exhaustion(self):
        self.check(Run(), [Candidate()] * 2, [None, cls("HOVER", "PRESS"), None, None],
                   [("M05", None), ("HOLD", None)], ["MA-CLS"] * 4,
                   ["MT-09a", "MT-12", "MT-11a", "MT-09a", "MT-12", "MT-13"])

    def test_twentieth_call_succeeds_but_next_call_and_remaining_items_hold(self):
        run = Run(used=19)
        self.check(run, [Candidate(), Candidate(), Candidate(code=("READ",))], [cls("READ")],
                   [("M05", None), ("HOLD", None), ("HOLD", None)], ["MA-CLS"],
                   ["MT-09a", "MT-11a", "MT-09a", "MT-13"])
        self.assertEqual(run.used, 20)
        self.assertEqual(run.alerts, {"LARGE_CHANGE_DETECTED"})

    def test_retry_counts_toward_limit(self):
        run = Run(used=19)
        self.check(run, [Candidate()], [None], [("HOLD", None)],
                   ["MA-CLS"], ["MT-09a", "MT-12", "MT-13"])
        self.assertEqual(run.used, 20)
        self.assertEqual(run.alerts, {"LARGE_CHANGE_DETECTED"})

    def test_ten_candidates_allowed_eleven_stop_before_calls(self):
        run = Run()
        self.check(run, [Candidate()] * 10, [cls("INPUT"), req("REQUIRED", "required")] * 10,
                   [("M05", {"kind": "value_required", "value": True})] * 10,
                   ["MA-CLS", "MA-REQ"] * 10, ["MT-09a", "MT-11a"] * 10)
        self.assertEqual(run.used, 20)
        self.assertFalse(run.alerts)
        run = Run()
        self.check(run, [Candidate()] * 11, [], [("HOLD", None)] * 11, [], [])
        self.assertEqual(run.alerts, {"LARGE_CHANGE_DETECTED"})

    @classmethod
    def tearDownClass(cls):
        if cls.covered != TRANSITIONS:
            raise AssertionError(f"미시험 전이: {TRANSITIONS - cls.covered}, 원장 밖: {cls.covered - TRANSITIONS}")
        print(f"A안 관측 전이 {len(cls.covered)}/{len(TRANSITIONS)}, 저장 전이 0", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
