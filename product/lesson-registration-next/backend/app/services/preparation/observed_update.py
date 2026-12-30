"""Validate an account-scoped W02 result before using it as UPDATE current values."""
from datetime import datetime, timedelta


class ObservationInvalid(ValueError):
    pass


def exact_observed_values(work, platform_id, lesson_id, target_url, now, *, kmong=False):
    if not isinstance(work, dict):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_REQUIRED")
    if work.get("operation") != "READ" or work.get("status") != "ended":
        raise ObservationInvalid("EXTERNAL_OBSERVATION_UNCONFIRMED")
    matches = [row for row in work.get("results", []) if isinstance(row, dict)
               and row.get("platform_id") == platform_id and row.get("lesson_id") == str(lesson_id)]
    if len(matches) != 1 or matches[0].get("read_status") != "confirmed" or matches[0].get("error"):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_UNCONFIRMED")
    items = matches[0].get("items", [])
    if len(items) != 1 or items[0].get("url") != target_url or items[0].get("missing") or items[0].get("conflict"):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_TARGET_MISMATCH")
    fields = items[0].get("platform_fields")
    values, seen, times = {}, set(), set()
    for field in fields if isinstance(fields, list) else []:
        if not isinstance(field, dict):
            continue
        key = field.get("field_id")
        if not isinstance(key, str) or key in seen:
            raise ObservationInvalid("EXTERNAL_OBSERVATION_CONFLICT")
        seen.add(key)
        if field.get("state") != "present":
            continue
        value = field.get("value")
        # Kmong W04 preserves the inner field state, unlike previous Prompie/Soomgo raw values.
        if kmong and isinstance(value, dict) and "state" in value:
            if value.get("state") != "present" or "value" not in value:
                continue
            value = value["value"]
        if value is None:
            continue
        values[key] = value
        times.add(field.get("observed_at"))
    if not values or len(times) != 1 or not all(isinstance(t, str) for t in times):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_INCOMPLETE")
    observed_at = next(iter(times))
    try:
        stamp = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
        age = now - stamp
    except (ValueError, TypeError):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_UNCONFIRMED") from None
    if age < -timedelta(seconds=5) or age > timedelta(minutes=15):
        raise ObservationInvalid("EXTERNAL_OBSERVATION_UNCONFIRMED")
    if kmong:
        # Never use a form-supplied owner marker as proof of the native state.
        values.pop("KMONG-OWNER-REGISTRATION-STATUS", None)
        registration = (items[0].get("observation") or {}).get("registration_status")
        if isinstance(registration, dict) and registration.get("state") == "present":
            if registration.get("observed_at") == observed_at and isinstance(registration.get("value"), str):
                values["KMONG-OWNER-REGISTRATION-STATUS"] = registration["value"]
    return values, observed_at
