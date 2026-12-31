from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from app.adapters.browser.mule_form import (
    BODY, CORE, CREATE_PAGE, EDIT_TEMPLATE, LOCATORS, PRICE, REGION, UNSPECIFIED_REGION,
    MuleFormState, _form_actions, _validated_value, pinned_mule_observation,
)
from app.adapters.browser.mule_native_contract import _owner_urls
from app.adapters.browser.mule_read import ORIGIN, exact_lesson_url, post_identity
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import CreateTarget, LinkedDetail, Purpose
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import UnsafePayload, assert_safe_payload
from app.services.preparation.conversion import ConversionResult
from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class MuleConversionReview:
    """Offline bridge from the common converter to the exact native edit form.

    A board body is not a lossless canonical lesson representation. Comparison
    uses the forward result only for observed scalar fields, stores no new
    source object and cannot grant a preparation ID or external effect.
    """
    purpose: Purpose
    target_url: str | None
    reference_pin: str
    matching: tuple[str, ...]
    changes: tuple[tuple[str, Any, Any], ...]
    unresolved: tuple[str, ...]
    rich_body_text_only: bool
    execution_admitted: bool = field(default=False, init=False)
    complete_equivalence_proved: bool = field(default=False, init=False)


def review_mule_conversion(snapshot, target, baseline, owner_evidence, conversion, *, now=None):
    """Compare a fresh owner-bound six-field native snapshot with real conversion output.

    The binding, type and selected native scalar originate from the pinned
    reference and common converter; never infer a missing price or region.
    Unknown/unconverted fields are reported explicitly. For rich bodies, a
    text comparison alone does not prove markup/media preservation.
    """
    if (not isinstance(snapshot, ReferenceSnapshot)
            or snapshot.homepage_url != ORIGIN
            or not pinned_mule_observation(snapshot.reference)
            or snapshot.version != snapshot.reference["version"]
            or snapshot.digest != canonical_digest(snapshot.reference)
            or not isinstance(target, (CreateTarget, LinkedDetail))
            or target.platform_id != snapshot.platform_id):
        raise WritePlanRejected("reference_version_mismatch")
    now = now or datetime.now(timezone.utc)
    if not isinstance(now, datetime) or now.tzinfo is None:
        raise WritePlanRejected("approved_input_invalid")
    owned = _owner_urls(target, owner_evidence, now)
    actions = _form_actions(snapshot.reference)
    if not isinstance(baseline, MuleFormState) or type(baseline.body_has_elements) is not bool:
        raise WritePlanRejected("approved_input_invalid")
    values = dict(baseline.values)
    if len(values) != len(baseline.values) or set(values) != set(LOCATORS):
        raise WritePlanRejected("approved_input_invalid")
    for key, value in values.items():
        if value not in ("", None):
            _validated_value(key, value, actions[key])
    if isinstance(target, CreateTarget):
        purpose, url = Purpose.CREATE, None
        if (baseline.purpose is not purpose or baseline.target_url is not None
                or baseline.page_url != CREATE_PAGE or baseline.body_has_elements
                or any(value != (UNSPECIFIED_REGION if key == REGION else None if key == PRICE else "")
                       for key, value in values.items())):
            raise WritePlanRejected("approved_input_invalid")
    else:
        purpose, url = Purpose.UPDATE, target.url
        if (not exact_lesson_url(url) or url not in owned
                or baseline.purpose is not purpose or baseline.target_url != url
                or baseline.page_url != EDIT_TEMPLATE.replace("{postId}", post_identity(url)[1])):
            raise WritePlanRejected("reference_page_url_parameter_unresolved")
        if any(not isinstance(values[key], str) or not values[key].strip() for key in CORE):
            raise WritePlanRejected("approved_input_invalid")
    if (not isinstance(conversion, ConversionResult) or conversion.error is not None
            or conversion.run_status not in ("COMPLETED", "NEEDS_USER")
            or not isinstance(conversion.items, list) or not isinstance(conversion.unresolved, list)):
        raise WritePlanRejected("approved_input_invalid")

    seen, matching, changes, unresolved = set(), [], [], set()
    for row in conversion.unresolved:
        if not isinstance(row, dict) or not isinstance(row.get("target"), str):
            raise WritePlanRejected("approved_input_invalid")
        unresolved.add(row["target"])
    for row in conversion.items:
        if not isinstance(row, dict) or not isinstance(row.get("field_id"), str):
            raise WritePlanRejected("approved_input_invalid")
        key = row["field_id"]
        if key in seen:
            raise WritePlanRejected("approved_input_invalid")
        seen.add(key)
        if row.get("status") != "READY" or key not in LOCATORS or key in unresolved:
            unresolved.add(key)
            continue
        binding = row.get("binding")
        if (not isinstance(binding, dict)
                or binding.get("page_url") != CREATE_PAGE
                or binding.get("locator_kind") != "fixed"
                or binding.get("locator") != LOCATORS[key]
                or set(binding) - {"page_url", "locator_kind", "locator", "review_status"}
                or row.get("form_page") != CREATE_PAGE
                or row.get("value_type") != ("integer" if key == PRICE else "string")
                or row.get("repeated") is True):
            raise WritePlanRejected("approved_input_reference_mismatch")
        if (row.get("requires") or row.get("when_runtime_checks")
                or any(not isinstance(c, dict) or c.get("result") != "PASS"
                       for c in row.get("constraint_results", ()))):
            unresolved.add(key)
            continue
        candidate = _validated_value(key, row.get("value"), actions[key])
        # Exact scalar text matching does not prove rich BODY equivalence;
        # leave that field held even if its displayed text currently matches.
        if key == BODY and baseline.body_has_elements:
            unresolved.add(key)
            continue
        if type(candidate) is type(values[key]) and candidate == values[key]:
            matching.append(key)
        else:
            changes.append((key, values[key], candidate))
    unresolved.update(set(LOCATORS) - seen)
    try:
        # Validate only visible business fields, never private/native controls.
        assert_safe_payload(values)
        assert_safe_payload({key: value for key, _, value in changes})
    except UnsafePayload as exc:
        raise WritePlanRejected("approved_input_invalid") from exc
    return MuleConversionReview(purpose, url, snapshot.digest, tuple(sorted(matching)),
                                tuple(sorted(changes)), tuple(sorted(unresolved)), baseline.body_has_elements)


def selected_mule_candidate_inputs(review, selected_fields):
    """Build candidate standard WriteCommand input rows, not an approval.

    UPDATE callers must explicitly choose fields from the actual comparison.
    Missing, equal, or unverified controls cannot be turned into an input.
    """
    if (not isinstance(review, MuleConversionReview)
            or not isinstance(selected_fields, (tuple, list))
            or any(not isinstance(key, str) for key in selected_fields)
            or len(set(selected_fields)) != len(selected_fields)):
        raise WritePlanRejected("approved_input_invalid")
    selected = set(selected_fields)
    differences = {key: (before, after) for key, before, after in review.changes}
    if not selected or not selected <= set(differences) or selected.intersection(review.unresolved):
        raise WritePlanRejected("approved_input_invalid")
    if review.purpose is Purpose.CREATE and not CORE <= selected:
        raise WritePlanRejected("required_create_input_missing")
    return tuple({
        "field_id": key,
        "value": differences[key][1],
        "binding": {"page_url": CREATE_PAGE, "locator_kind": "fixed", "locator": LOCATORS[key]},
        **({"expected_previous": differences[key][0]} if review.purpose is Purpose.UPDATE else {}),
    } for key in sorted(selected))
