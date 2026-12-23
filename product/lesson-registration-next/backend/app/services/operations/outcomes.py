"""END outcome rules (Operations V03 payload rules, EXTERNAL-WORK-COMMON §4)."""

from collections.abc import Iterable
from enum import Enum
from typing import Any


class Outcome(Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"


# (external_effect, applied_update) -> goal outcome. Any other combination is forbidden.
_WRITE_COMBINATIONS: dict[tuple[str, str], Outcome] = {
    ("confirmed", "confirmed"): Outcome.SUCCESS,
    ("confirmed", "not_required"): Outcome.SUCCESS,
    ("confirmed", "failed"): Outcome.FAILED,
    ("confirmed", "unknown"): Outcome.UNKNOWN,
    ("failed", "not_required"): Outcome.FAILED,
    ("not_reached", "not_required"): Outcome.FAILED,
    ("unknown", "not_required"): Outcome.UNKNOWN,
}


def write_goal_outcome(external_effect: str, applied_update: str) -> Outcome:
    try:
        return _WRITE_COMBINATIONS[(external_effect, applied_update)]
    except KeyError:
        raise ValueError(
            f"forbidden result combination: {external_effect}/{applied_update}"
        ) from None


def aggregate(outcomes: Iterable[Outcome]) -> Outcome:
    """Representative outcome: UNKNOWN if any unknown, else FAILED if any failure, else SUCCESS."""
    values = list(outcomes)
    if not values:
        raise ValueError("cannot aggregate zero goal outcomes")
    if Outcome.UNKNOWN in values:
        return Outcome.UNKNOWN
    if Outcome.FAILED in values:
        return Outcome.FAILED
    return Outcome.SUCCESS


def end_payload(
    outcome: Outcome,
    result: dict[str, Any] | None = None,
    errors: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """END data is exactly {outcome, result?, errors?}; non-success requires errors; result nonempty."""
    data: dict[str, Any] = {"outcome": outcome.value}
    if result is not None:
        if not isinstance(result, dict) or not result:
            raise ValueError("END result must be a nonempty object")
        data["result"] = result
    if errors is not None:
        if not isinstance(errors, list) or not errors:
            raise ValueError("END errors must be a nonempty array")
        data["errors"] = errors
    if outcome is not Outcome.SUCCESS and "errors" not in data:
        raise ValueError("non-success END requires errors")
    return data
