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


def derive_delta(lesson, applied, result, observed=None):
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
    if isinstance(observed, dict) and observed.get("KMONG-OWNER-REGISTRATION-STATUS") != "승인 전":
        return None
    title = observed.get(TITLE_LIST) if isinstance(observed, dict) else prior.get("title")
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


# The ordinary exact-form workflow is not an explicit price-only recovery.
# These fields have reversible common-lesson mapping and native edit bindings.
DESCRIPTION = "KMONG-P08.2-F01"
KEYWORDS = "KMONG-P08.4-F01"
FAQ_Q, FAQ_A = "KMONG-P08.4-F02", "KMONG-P08.4-F03"
PACKAGE_PATHS = {
    "KMONG-P08.3.1-F03": ("description",),
    PRICE: ("pricing", "amount"),
    "KMONG-P08.3.1-F05": ("platform_options", "kmong", "work_days"),
    "KMONG-P08.3.1-F06": ("platform_options", "kmong", "revision_count"),
    "KMONG-P08.3.1-F07": ("pricing", "minutes_per_class"),
    "KMONG-P08.3.1-F08": ("pricing", "class_count"),
    "KMONG-P08.3.1-F09": ("pricing", "materials_included"),
    "KMONG-P08.3.1-F10": ("pricing", "classroom_included"),
}
ONLINE_PLACE = "KMONG-P08.2.1-ONLINE-PLACE"
ONLINE_MODE = "KMONG-P08.2.1-F01-ONLINE"
OFFLINE_MODE = "KMONG-P08.2.1-F01"
EDIT_FIELDS = {DESCRIPTION, KEYWORDS, FAQ_Q, FAQ_A, ONLINE_PLACE, *PACKAGE_PATHS}


def _set_path(obj, path, value):
    for key in path[:-1]:
        if key not in obj:
            obj[key] = {}
        obj = obj[key]
        if not isinstance(obj, dict):
            raise ValueError("invalid package shape")
    obj[path[-1]] = deepcopy(value)


def derive_observed_edit(lesson, applied, result, observed):
    """Build one native edit plan from real typed before/after values.

    Only the fields with a lossless applied-content inverse are emitted.
    Changes to category, package identity, or unconfirmed controls are blocked.
    """
    if result.error or result.readiness != "READY_FOR_APPROVAL":
        return None
    position = next((i for i, item in enumerate(lesson.applied or []) if item == applied), None)
    if position is None or not unchanged_media(lesson.materials or [], position):
        return None
    if observed.get("KMONG-OWNER-REGISTRATION-STATUS") != "승인 전":
        return None
    rows = {r["field_id"]: r for r in result.items if r.get("status") in ("READY", "NEEDS_CONFIRM")
            and r.get("value") is not None}
    changed = {k for k, r in rows.items() if r.get("applied_diff") == "CHANGED"}
    if not changed or changed - EDIT_FIELDS:
        return None
    if any(r.get("applied_diff") not in ("SAME", "CHANGED") for k, r in rows.items() if k not in MEDIA):
        return None
    title = observed.get(TITLE_LIST)
    categories = [observed.get(k) for k in CATEGORIES]
    names = observed.get(NAMES)
    if (not isinstance(title, str) or not title.strip() or
            any(not isinstance(v, str) or not v.strip() for v in categories)
            or any(rows.get(k, {}).get("value") != v for k, v in zip(CATEGORIES, categories))
            or rows.get(TITLE_LIST, {}).get("value") != title):
        return None
    if changed & {FAQ_Q, FAQ_A}:
        if not all(k in rows and k in observed for k in (FAQ_Q, FAQ_A)):
            return None
    if ONLINE_PLACE in changed and not (observed.get(ONLINE_MODE) is True and observed.get(OFFLINE_MODE) is False):
        return None
    before, after = {}, {}
    for key in sorted(changed):
        row = rows[key]
        if (row.get("when_runtime_checks") or key not in observed or
                row.get("applied_value") != observed[key] or type(observed[key]) is not type(row["value"])):
            return None
        before[key], after[key] = observed[key], row["value"]
    guard = {"version": 2, "title": title, "categories": categories,
             "before": before, "after": after, "names": names if changed & PACKAGE_PATHS.keys() else [],
             "context": {**{k: observed[k] for k in (FAQ_Q, FAQ_A) if changed & {FAQ_Q, FAQ_A} and k not in changed},
                         **({ONLINE_MODE: True, OFFLINE_MODE: False} if ONLINE_PLACE in changed else {})}}
    if not valid_observed_guard(guard):
        return None
    prior = (applied.get("content") or {}).get("lesson", {})
    values = {}
    if DESCRIPTION in after:
        values["description"] = after[DESCRIPTION]
    if KEYWORDS in after:
        # Common snapshot retains the hierarchy in addition to search tags.
        values["keywords"] = list(dict.fromkeys([*categories, *after[KEYWORDS]]))
    if changed & {FAQ_Q, FAQ_A}:
        qs, ans = rows[FAQ_Q]["value"], rows[FAQ_A]["value"]
        if (not isinstance(qs, list) or not isinstance(ans, list) or len(qs) != len(ans)
                or not all(isinstance(x, str) for x in qs + ans)):
            return None
        values["faq"] = [{"question": q, "answer": a} for q, a in zip(qs, ans, strict=True)]
    if changed & PACKAGE_PATHS.keys():
        packages = deepcopy(prior.get("packages"))
        if (not isinstance(packages, list) or [p.get("title") for p in packages] != names
                or rows.get(NAMES, {}).get("value") != names
                or any(not isinstance(p.get("pricing"), dict)
                       or p["pricing"].get("price_time_unit") != "TOTAL"
                       or p["pricing"].get("tax_included") is not True for p in packages)):
            return None
        try:
            for key in changed & PACKAGE_PATHS.keys():
                for pkg, value in zip(packages, after[key], strict=True):
                    _set_path(pkg, PACKAGE_PATHS[key], value)
        except (ValueError, TypeError, KeyError):
            return None
        values["packages"] = packages
    if ONLINE_PLACE in after:
        packages = deepcopy(values.get("packages", prior.get("packages")))
        if not isinstance(packages, list) or not packages:
            return None
        # Set the common platform fact exactly. Associate it with a package
        # location only where there is one unambiguous package/online row.
        source = deepcopy(prior.get("platform_source") or {})
        common = source.setdefault("kmong", {}).setdefault("common_location", {})
        common.update({"online": True, "offline": False})
        detail = after[ONLINE_PLACE]
        if detail:
            common["online_meeting_place"] = detail
        else:
            common.pop("online_meeting_place", None)
        values["platform_source"] = source
        if len(packages) == 1:
            schedule = packages[0].setdefault("schedule", [])
            places = [row for row in schedule if isinstance(row.get("location"), dict)]
            if not places:
                schedule.append({"location": {"mode": "ONLINE", **({"online_meeting_place": detail} if detail else {})}})
            elif len(places) == 1 and places[0]["location"].get("mode") == "ONLINE":
                if detail:
                    places[0]["location"]["online_meeting_place"] = detail
                else:
                    places[0]["location"].pop("online_meeting_place", None)
            else:
                return None
            values["packages"] = packages
    if not values or not element_is_safe("Content", {"lesson": values}):
        return None
    return [rows[k] for k in sorted(changed)], guard, values, position


def valid_observed_guard(guard):
    if not isinstance(guard, dict) or set(guard) != {"version", "title", "categories", "before", "after", "names", "context"} or guard["version"] != 2:
        return False
    before, after, names = guard["before"], guard["after"], guard["names"]
    if (not isinstance(guard["title"], str) or not guard["title"].strip()
            or not isinstance(guard["categories"], list) or len(guard["categories"]) != 3
            or not all(isinstance(x, str) and x.strip() for x in guard["categories"])
            or not isinstance(before, dict) or not isinstance(after, dict) or not before
            or set(before) != set(after) or set(after) - EDIT_FIELDS or not isinstance(names, list)):
        return False
    context = guard["context"]
    expected_context = {FAQ_Q, FAQ_A} - set(after) if set(after) & {FAQ_Q, FAQ_A} else set()
    if ONLINE_PLACE in after:
        expected_context |= {ONLINE_MODE, OFFLINE_MODE}
    if not isinstance(context, dict) or set(context) != expected_context:
        return False
    if ONLINE_PLACE in after and not (context.get(ONLINE_MODE) is True and context.get(OFFLINE_MODE) is False):
        return False
    if any(not isinstance(v, list) or not all(isinstance(x, str) for x in v)
           for k, v in context.items() if k in {FAQ_Q, FAQ_A}):
        return False
    package_keys = set(after) & PACKAGE_PATHS.keys()
    if package_keys and (len(names) not in (1, 3) or not all(isinstance(n, str) and n.strip() for n in names)
                         or len(set(names)) != len(names)):
        return False
    if not package_keys and names:
        return False
    for key, value in after.items():
        old = before[key]
        if type(old) is not type(value) or old == value:
            return False
        if key in {DESCRIPTION, ONLINE_PLACE}:
            if (not isinstance(value, str) or not isinstance(old, str)
                    or (not value.strip() and not (key == ONLINE_PLACE and value == ""))):
                return False
        elif key in {KEYWORDS, FAQ_Q, FAQ_A}:
            if not isinstance(value, list) or not all(isinstance(v, str) for v in old + value):
                return False
        else:
            kind = str if key == "KMONG-P08.3.1-F03" else bool if key in {"KMONG-P08.3.1-F09", "KMONG-P08.3.1-F10"} else int
            if not isinstance(value, list) or len(value) != len(old) or len(value) != len(names):
                return False
            if not all(type(v) is kind for v in old + value):
                return False
    return True
