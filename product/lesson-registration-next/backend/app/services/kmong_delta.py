"""Ordinary, known-delta Kmong updates; never resolve an earlier UNKNOWN claim.

A prior applied snapshot supplies the proposed compare value, not proof of the
current site. The owner/editor must match that value again immediately before
any input. Only the approved title or price controls may be changed.
"""
from copy import deepcopy

from app.services.kmong_reconcile import IDENTITY, PRICE
from app.services.external import element_is_safe

TITLE = "KMONG-EDIT-TITLE"
TITLE_LIST = IDENTITY[0]
MEDIA = {"KMONG-P08.2-F03", "KMONG-P08.2-F04", "KMONG-P08.2-F05"}
CATEGORIES = IDENTITY[1:4]
NAMES = IDENTITY[-1]


def unchanged_media(materials, position):
    # Compare ordered assignments, not just count or file type. Any added,
    # removed or re-assigned material remains outside a text/price approval.
    def refs(prefix):
        return [(m["url"], m.get("purpose"), tuple(t[len(prefix):] for t in m["targets"]
                 if t == prefix or t.startswith(prefix + "/")))
                for m in materials if any(t == prefix or t.startswith(prefix + "/") for t in m["targets"])]
    return refs("/latest") == refs(f"/applied/{position}/content")


def valid_values(value):
    return (isinstance(value, list) and len(value) in (1, 3)
            and all(type(x) is int and x > 0 for x in value))


def derive_delta(lesson, applied, result):
    if result.error or result.readiness != "READY_FOR_APPROVAL":
        return None
    position = next((i for i, item in enumerate(lesson.applied or []) if item == applied), None)
    if position is None or not unchanged_media(lesson.materials or [], position):
        return None
    rows = {r["field_id"]: r for r in result.items if r.get("status") in ("READY", "NEEDS_CONFIRM")
            and r.get("value") is not None}
    changed = {k for k, r in rows.items() if r.get("applied_diff") == "CHANGED"}
    unknown = {k for k, r in rows.items() if r.get("applied_diff") not in ("SAME", "CHANGED")}
    if unknown - MEDIA or not changed:
        return None
    # A title appears twice in the full form. Its actual edit control is
    # canonical; the creation control is never invoked by an UPDATE.
    if changed == {TITLE_LIST, TITLE}:
        field = TITLE
    elif changed == {PRICE}:
        field = PRICE
    else:
        return None
    row = rows[field]
    if row.get("when_runtime_checks") or "applied_value" not in row:
        return None
    prior = applied.get("content", {}).get("lesson", {})
    title = prior.get("title")
    categories = [rows.get(k, {}).get("value") for k in CATEGORIES]
    if not isinstance(title, str) or not title.strip() or any(
            not isinstance(v, str) or not v.strip() or rows[k].get("applied_diff") != "SAME"
            for k, v in zip(CATEGORIES, categories)):
        return None
    guard = {"version": 1, "field": field, "title": title, "categories": categories,
             "before": row["applied_value"], "after": row["value"]}
    if field == TITLE:
        if guard["before"] != title or rows[TITLE_LIST]["value"] != guard["after"]:
            return None
        values = {"title": guard["after"]}
    else:
        packages = deepcopy(prior.get("packages"))
        names = rows.get(NAMES, {}).get("value")
        if (not valid_values(guard["before"]) or not valid_values(guard["after"])
                or not isinstance(packages, list) or not isinstance(names, list)
                or len(packages) != len(names) or len(names) != len(guard["after"])
                or len(names) != len(guard["before"]) or rows[NAMES].get("applied_diff") != "SAME"
                or [p.get("title") for p in packages] != names
                or len(set(names)) != len(names)):
            return None
        for index, p in enumerate(packages):
            pricing = p.get("pricing", {})
            if (pricing.get("price_time_unit") != "TOTAL" or pricing.get("tax_included") is not True
                    or pricing.get("amount") != guard["before"][index]):
                return None
            pricing["amount"] = guard["after"][index]
        values = {"packages": packages}
        guard["names"] = names
    if not valid_guard(guard) or not element_is_safe("Content", {"lesson": values}):
        return None
    return row, guard, values, position


def valid_guard(guard):
    if not isinstance(guard, dict) or guard.get("version") != 1:
        return False
    field, title, categories = guard.get("field"), guard.get("title"), guard.get("categories")
    before, after = guard.get("before"), guard.get("after")
    if (not isinstance(title, str) or not title.strip() or not isinstance(categories, list)
            or len(categories) != 3 or not all(isinstance(v, str) and v.strip() for v in categories)
            or before == after):
        return False
    if field == TITLE:
        return set(guard) == {"version", "field", "title", "categories", "before", "after"} and before == title and isinstance(after, str) and bool(after.strip())
    names = guard.get("names")
    return (field == PRICE and set(guard) == {"version", "field", "title", "categories", "before", "after", "names"}
            and valid_values(before) and valid_values(after) and isinstance(names, list)
            and len(before) == len(after) == len(names)
            and all(isinstance(n, str) and n.strip() for n in names) and len(set(names)) == len(names))
