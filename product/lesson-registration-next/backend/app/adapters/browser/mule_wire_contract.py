"""Pinned historical native Mule protocol, without network execution.

The V6 observation companion is consumed by the standard native-plan candidate.
Raw request bodies and owner identifiers stay transient. A matching protocol
receipt is NOT W03 effect proof, authorization, or a retry grant.
"""
from dataclasses import dataclass, field
import json
from pathlib import Path

from app.adapters.browser.mule_form import pinned_mule_wire_observation, TITLE
from app.adapters.browser.mule_read import exact_lesson_url, post_identity
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest

WIRE_PIN = "ba101a9f4e0fa9eafb6adb8d7e262d68d7c45397ed9f9319e4636397d19f6380"
V7_WIRE_PIN = "394a231d4ef951f5edd7273d92dcd6a90a89357161fb0b389a841a334aac8713"
V8_WIRE_PIN = "ee6b3ff39ad718a9cf15bb87d329b413569a40e51479b22d513db53b7c8abf41"
V9_WIRE_PIN = "dd29f7c12946fba3b2b3c228fa6ba37c1e2bbc4869f6a743d4d5078e17ad23f9"


def load_mule_wire_contract(reference):
    if not pinned_mule_wire_observation(reference):
        raise ValueError("Mule wire reference pin required")
    version = reference["version"]
    path = Path(__file__).parents[1] / f"platform_seed/reference_candidates/mule-v{version}-observation.json"
    candidate = json.loads(path.read_text(encoding="utf8"))
    wire = json.loads(path.with_name(f"mule-v{version}-wire-evidence.json").read_text(encoding="utf8"))
    if candidate["reference"] != reference or canonical_digest(wire) != {6: WIRE_PIN, 7: V7_WIRE_PIN, 8: V8_WIRE_PIN, 9: V9_WIRE_PIN}[version]:
        raise ValueError("Mule wire contract pin mismatch")
    return wire


@dataclass(frozen=True)
class MuleWireReview:
    request_match: bool
    response_match: bool
    reason: str
    # The historical protocol does not confer permission or prove a live effect.
    external_effect_confirmed: bool = field(default=False, init=False)
    execution_admitted: bool = field(default=False, init=False)
    retry_allowed: bool = field(default=False, init=False)


def _strict_json(raw):
    def object_pairs(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError("duplicate key")
            result[k] = v
        return result
    def invalid_constant(_):
        raise ValueError("invalid JSON number")
    if not isinstance(raw, str) or len(raw) > 1_000_000:
        raise ValueError("invalid JSON input")
    return json.loads(raw, object_pairs_hook=object_pairs, parse_constant=invalid_constant)


def _equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_equal(x,y) for x,y in zip(a,b))
    return a == b


def _type_matches(value, spec):
    return {"object":lambda: isinstance(value,dict),
            "string":lambda: isinstance(value,str),
            "string:lesson":lambda: type(value) is str and value == "lesson",
            "integer":lambda: type(value) is int,
            "boolean":lambda: type(value) is bool,
            "string|null":lambda: value is None or isinstance(value,str)}[spec]()


def review_mule_wire(reference, plan, *, method, url, request_json, status, response_json,
                     owner_id, baseline_bbs):
    """Validate one browser-observed request and response, never emit a request.

    A full current native baseline must be independently bound to the approved
    target and owner by the caller. We compare the entire object in memory and
    never return it (contacts, IPs and identifiers may be present).
    """
    from app.adapters.browser.mule_native_contract import MuleNativePlan
    def held(reason):
        return MuleWireReview(False, False, reason)
    try:
        wire = load_mule_wire_contract(reference)
    except (ValueError, KeyError, TypeError):
        return held("reference_pin_mismatch")
    if not isinstance(plan,MuleNativePlan) or plan.reference_pin!=canonical_digest(reference):
        return held("plan_pin_mismatch")
    if plan.purpose is Purpose.CREATE:
        return held("create_live_wire_unobserved" if reference["version"] >= 7 else "create_wire_unobserved")
    if plan.purpose not in (Purpose.UPDATE,Purpose.DELETE) or not exact_lesson_url(plan.target_url):
        return held("target_unverified")
    idx = int(post_identity(plan.target_url)[1])
    if (not isinstance(owner_id,str) or not owner_id.strip() or not isinstance(baseline_bbs,dict)
            or type(baseline_bbs.get("idx")) is not int or baseline_bbs["idx"]!=idx
            or baseline_bbs.get("userid")!=owner_id or baseline_bbs.get("part")!="lesson"
            or not isinstance(baseline_bbs.get("category"),str) or not baseline_bbs["category"]
            or type(baseline_bbs.get("good")) is not int or baseline_bbs["good"]<0):
        return held("owner_baseline_unverified")
    contract = wire[plan.purpose.value]
    request = contract["request"]
    if method!=request["method"] or url!=request["url"]:
        return held("wire_route_mismatch")
    try:
        body = _strict_json(request_json)
        expected_keys = request["exact_top_level"]
        if not isinstance(body,dict) or set(body)!=set(expected_keys) or any(
                not _type_matches(body[k], spec) for k,spec in expected_keys.items()):
            return held("wire_shape_mismatch")
        if plan.purpose is Purpose.UPDATE:
            if len(plan.changes)!=1 or plan.changes[0][0]!=TITLE:
                return held("only_title_edit_observed")
            bbs=body["bbs"]
            if any(k not in bbs or not _type_matches(bbs[k],spec) for k,spec in request["required_bbs"].items()):
                return held("wire_native_shape_mismatch")
            _, before, after = plan.changes[0]
            if (not isinstance(after,str) or not after.strip() or before==after
                    or baseline_bbs.get("title")!=before or not body["request_id"].strip()):
                return held("approved_delta_mismatch")
            expected={**baseline_bbs,"title":after}
            if not _equal(bbs,expected):
                return held("unapproved_native_change")
        else:
            expected={"idx":idx,"userid":owner_id,"part":"lesson",
                      "category":baseline_bbs["category"],"good":baseline_bbs["good"]}
            if not _equal(body,expected) or plan.expected_point_delta!=-(100+50*baseline_bbs["good"]):
                return held("delete_identity_or_point_mismatch")
        if type(status) is not int or status!=contract["response"]["http_status"]:
            return MuleWireReview(True,False,"response_http_unconfirmed")
        try:
            response=_strict_json(response_json)
        except (ValueError,TypeError):
            return MuleWireReview(True,False,"response_shape_unconfirmed")
        expected_response=idx if plan.purpose is Purpose.UPDATE else contract["response"]["body_equals"]
        if not _equal(response,expected_response):
            return MuleWireReview(True,False,"response_target_unconfirmed")
        return MuleWireReview(True,True,"native_receipt_matches")
    except (ValueError,TypeError,KeyError,OverflowError):
        return held("wire_contract_invalid")
