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
MEDIA = {"KMONG-P08.2-F03", "KMONG-P08.2-F04", "KMONG-P08.2-F05", "KMONG-CURRICULUM-IMAGE"}
CATEGORIES = IDENTITY[1:4]
NAMES = IDENTITY[-1]


def unchanged_media(materials, position):
    # Compare ordered assignments, not just count or file type. Any added,
    # removed or re-assigned material remains outside a text/price approval.
    def refs(prefix):
        from app.services.lesson.materials import public_video_reference, youtube_reference
        return [(m["url"], m.get("purpose"), tuple(t[len(prefix):] for t in m["targets"]
                 if t == prefix or t.startswith(prefix + "/")))
                for m in materials if any(t == prefix or t.startswith(prefix + "/") for t in m["targets"])
                # Same deterministic omission as partition_optional_materials:
                # public non-YouTube video URLs are retained internally, not uploaded.
                and not (prefix == "/latest" and m.get("purpose") == "intro_video"
                         and not m.get("media_type") and public_video_reference(m["url"])
                         and not youtube_reference(m["url"]))]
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
    NAMES: ("title",),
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
OFFLINE_NEGOTIABLE = "KMONG-P08.2.1-F02"
OFFLINE_REGION = "KMONG-P08.2.1-F03"
OFFLINE_DETAIL = "KMONG-P08.2.1-F04"
OFFLINE_ADDRESS = "KMONG-P08.2.1-F05"
CURRICULUM = "KMONG-P08.5-F04"
CURRICULUM_IMAGE = "KMONG-CURRICULUM-IMAGE"
COMMON_TEXT = {"KMONG-P08.2-F06": "service_process", "KMONG-P08.2-F07": "common_preparation"}
TIMETABLE = ("KMONG-P08.5-F05", "KMONG-P08.5-F06", "KMONG-P08.5-F07")
SUMMARY_TYPE = "KMONG-P08.2-F02"
SUMMARY_LISTS = {"KMONG-P08.5-F01":"대상자", "KMONG-P08.5-F02":"서비스 내용", "KMONG-P08.5-F03":"준비물"}
EDIT_FIELDS = {DESCRIPTION, KEYWORDS, FAQ_Q, FAQ_A, ONLINE_PLACE, OFFLINE_REGION, OFFLINE_DETAIL, OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS, CURRICULUM, *TIMETABLE, *COMMON_TEXT, SUMMARY_TYPE, *SUMMARY_LISTS, *PACKAGE_PATHS}


def _summary_list_patch(summary, key, before, after):
    if not isinstance(summary,str) or not _stable_rows(before,after):
        return None
    prefix=SUMMARY_LISTS[key]+": "
    lines=summary.splitlines()
    slots=[i for i,line in enumerate(lines) if line.startswith(prefix)]
    if len(slots)!=1 or lines[slots[0]]!=prefix+" | ".join(before):
        return None
    if any(" | " in x or "\n" in x or "\r" in x for x in after):
        return None
    lines[slots[0]]=prefix+" | ".join(after)
    return "\n".join(lines)


def _stable_rows(before,after):
    return _stable_curriculum(before,after)


def _slots(fields):
    import re
    days, starts, ends = (fields.get(k) for k in TIMETABLE)
    if not all(isinstance(v, list) for v in (days, starts, ends)) or not 0 < len(days) == len(starts) == len(ends) <= 50:
        return None
    weekdays = dict(zip("월화수목금토일", ("MON","TUE","WED","THU","FRI","SAT","SUN"), strict=True))
    out = []
    for day,start,end in zip(days,starts,ends,strict=True):
        if not isinstance(day,str) or day not in weekdays or not all(isinstance(t,str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):(?:00|30)",t) for t in (start,end)) or start>=end:
            return None
        row={"day":weekdays[day],"start":start,"end":end}
        if row in out:
            return None
        out.append(row)
    return out


def _stable_slots(before, after):
    old,new=_slots(before),_slots(after)
    return old is not None and new is not None and len(old)==len(new) and all(v not in old or old.index(v)==i for i,v in enumerate(new))


def _stable_curriculum(before, after):
    # Updating existing native text rows is safe; adding/removing/reordering rows
    # is a separate operation because a row can own a persisted image.
    return (isinstance(before, list) and isinstance(after, list)
            and 0 < len(before) == len(after) <= 50
            and all(isinstance(v, str) and v.strip() for v in before + after)
            and len(set(before)) == len(before) and len(set(after)) == len(after)
            and all(v not in before or before.index(v) == i for i, v in enumerate(after)))


def _valid_curriculum_images(images, count):
    import re
    return (isinstance(images, list) and bool(images) and all(
        isinstance(x, dict) and set(x) == {"row_index", "file_name"}
        and type(x["row_index"]) is int and 0 <= x["row_index"] < count
        and isinstance(x["file_name"], str) and re.fullmatch(r"[A-Za-z0-9_-]+\.(?:png|jpe?g)", x["file_name"], re.I)
        for x in images) and len({x["row_index"] for x in images}) == len(images))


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
    if ONLINE_PLACE in changed and not (observed.get(ONLINE_MODE) is True and type(observed.get(OFFLINE_MODE)) is bool):
        return None
    address_activation = changed & {OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS}
    if address_activation:
        if (address_activation != {OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS}
                or OFFLINE_DETAIL in changed or ONLINE_PLACE in changed
                or observed.get(OFFLINE_NEGOTIABLE) is not True
                or OFFLINE_ADDRESS in observed
                or rows[OFFLINE_NEGOTIABLE].get("value") is not False
                or rows[OFFLINE_ADDRESS].get("applied_value", "missing") is not None):
            return None
        observed = {**observed, OFFLINE_ADDRESS:None}
    before, after = {}, {}
    for key in sorted(changed):
        row = rows[key]
        if (row.get("when_runtime_checks") or key not in observed or
                row.get("applied_value") != observed[key] or (type(observed[key]) is not type(row["value"])
                and not (address_activation and key == OFFLINE_ADDRESS and observed[key] is None))):
            return None
        before[key], after[key] = observed[key], row["value"]
    context = {}
    if CURRICULUM in changed:
        if not _stable_curriculum(before[CURRICULUM], after[CURRICULUM]) or not isinstance(names, list) or len(names) != 1:
            return None
        images = observed.get(CURRICULUM_IMAGE)
        has_link = any(m.get("purpose") == "curriculum_image" and any(
            t.startswith(f"/applied/{position}/content/") for t in m.get("targets", [])) for m in lesson.materials or [])
        if images is not None:
            if not _valid_curriculum_images(images, len(before[CURRICULUM])):
                return None
            context[CURRICULUM_IMAGE] = deepcopy(images)
        elif has_link:
            return None
    if changed & set(TIMETABLE):
        if not isinstance(names,list) or len(names)!=1 or not all(k in observed and k in rows for k in TIMETABLE):
            return None
        for key in set(TIMETABLE) - changed:
            if rows[key].get("value") != observed[key]:
                return None
            context[key]=deepcopy(observed[key])
        if not _stable_slots({**context,**before},{**context,**after}):
            return None
    location_change = changed & {OFFLINE_REGION, OFFLINE_DETAIL}
    if location_change:
        if (OFFLINE_DETAIL not in changed or address_activation or ONLINE_PLACE in changed
                or not isinstance(names,list) or len(names)!=1
                or observed.get(OFFLINE_MODE) is not True or type(observed.get(ONLINE_MODE)) is not bool
                or type(observed.get(OFFLINE_NEGOTIABLE)) is not bool):
            return None
        keys={OFFLINE_MODE,ONLINE_MODE,OFFLINE_NEGOTIABLE,OFFLINE_REGION}-changed
        if observed[OFFLINE_NEGOTIABLE] is False:
            if not isinstance(observed.get(OFFLINE_ADDRESS),str) or not observed[OFFLINE_ADDRESS].strip():
                return None
            keys.add(OFFLINE_ADDRESS)
        if any(k not in observed for k in keys): return None
        context.update({k:deepcopy(observed[k]) for k in keys})
    if address_activation:
        if (not isinstance(names,list) or len(names)!=1
                or observed.get(OFFLINE_MODE) is not True or type(observed.get(ONLINE_MODE)) is not bool
                or not all(isinstance(observed.get(k),str) and observed[k].strip() for k in (OFFLINE_REGION,OFFLINE_DETAIL))):
            return None
        context.update({k:deepcopy(observed[k]) for k in (OFFLINE_MODE,ONLINE_MODE,OFFLINE_REGION,OFFLINE_DETAIL)})
    guard = {"version": 2, "title": title, "categories": categories,
             "before": before, "after": after, "names": names if changed & (PACKAGE_PATHS.keys() | {CURRICULUM, *TIMETABLE, "KMONG-P08.5-F03", SUMMARY_TYPE, OFFLINE_REGION, OFFLINE_DETAIL, OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS}) else [],
             "context": {**context, **{k: observed[k] for k in (FAQ_Q, FAQ_A) if changed & {FAQ_Q, FAQ_A} and k not in changed},
                         **({ONLINE_MODE: True, OFFLINE_MODE: observed[OFFLINE_MODE]} if ONLINE_PLACE in changed else {})}}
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
    target_names = after.get(NAMES, names)
    if changed & PACKAGE_PATHS.keys():
        packages = deepcopy(prior.get("packages"))
        if (not isinstance(packages, list) or [p.get("title") for p in packages] != names
                or rows.get(NAMES, {}).get("value") != target_names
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
    if CURRICULUM in after:
        packages = deepcopy(values.get("packages", prior.get("packages")))
        if not isinstance(packages, list) or len(packages) != 1 or [packages[0].get("title")] != target_names:
            return None
        # Applied CREATE/IMPORT canonicalizes the native common curriculum to
        # one title per row. Never overwrite a richer unrelated representation.
        old = packages[0].get("curriculum")
        if old != {"items": [{"title": v} for v in before[CURRICULUM]]}:
            return None
        packages[0]["curriculum"] = {"items": [{"title": v} for v in after[CURRICULUM]]}
        values["packages"] = packages
    if changed & set(TIMETABLE):
        packages=deepcopy(values.get("packages",prior.get("packages")))
        if not isinstance(packages,list) or len(packages)!=1 or [packages[0].get("title")]!=target_names:
            return None
        target_rows=[row for row in packages[0].get("schedule",[]) if row.get("available_times")]
        old_slots=_slots({**context,**before})
        if len(target_rows)!=1 or target_rows[0]["available_times"]!=old_slots:
            return None
        target_rows[0]["available_times"]=_slots({**context,**after})
        values["packages"]=packages
    if changed & SUMMARY_LISTS.keys():
        summary=prior.get("summary")
        for key in sorted(changed & SUMMARY_LISTS.keys()):
            summary=_summary_list_patch(summary,key,before[key],after[key])
            if summary is None:
                return None
        values["summary"]=summary
        if "KMONG-P08.5-F03" in after:
            packages=deepcopy(values.get("packages",prior.get("packages")))
            if not isinstance(packages,list) or len(packages)!=1 or [packages[0].get("title")]!=target_names or packages[0].get("preparations")!=before["KMONG-P08.5-F03"]:
                return None
            packages[0]["preparations"]=after["KMONG-P08.5-F03"]
            values["packages"]=packages
    if SUMMARY_TYPE in after:
        summary=values.get("summary",prior.get("summary"))
        if not isinstance(summary,str):
            return None
        lines=summary.splitlines()
        prefix="제공 방식: "
        idx=[i for i,line in enumerate(lines) if line.startswith(prefix)]
        if len(idx)!=1 or lines[idx[0]]!=prefix+before[SUMMARY_TYPE]:
            return None
        lines[idx[0]]=prefix+after[SUMMARY_TYPE]
        values["summary"]="\n".join(lines)
        packages=deepcopy(values.get("packages",prior.get("packages")))
        if not isinstance(packages,list) or len(packages)!=1 or [packages[0].get("title")]!=target_names:
            return None
        # Kmong records individual/group type only, never exact group bounds.
        # Match the import projection: represent 1:1 precisely; do not invent
        # participant min/max for a group or enterprise service.
        participants=packages[0].setdefault("participants",{})
        if not isinstance(participants,dict):
            return None
        if after[SUMMARY_TYPE]=="개인레슨":
            participants.update(min=1,max=1)
        else:
            participants.pop("min",None);participants.pop("max",None)
            if not participants:packages[0].pop("participants",None)
        values["packages"]=packages
    if changed & COMMON_TEXT.keys():
        source = deepcopy(prior.get("platform_source") or {})
        kmong = source.setdefault("kmong", {})
        for key in changed & COMMON_TEXT.keys():
            kmong[COMMON_TEXT[key]] = after[key]
        values["platform_source"] = source
    if ONLINE_PLACE in after:
        packages = deepcopy(values.get("packages", prior.get("packages")))
        if not isinstance(packages, list) or not packages:
            return None
        # Set the common platform fact exactly. Associate it with a package
        # location only where there is one unambiguous package/online row.
        source = deepcopy(values.get("platform_source", prior.get("platform_source")) or {})
        common = source.setdefault("kmong", {}).setdefault("common_location", {})
        common.update({"online": True, "offline": observed[OFFLINE_MODE]})
        detail = after[ONLINE_PLACE]
        if detail:
            common["online_meeting_place"] = detail
        else:
            common.pop("online_meeting_place", None)
        values["platform_source"] = source
        if len(packages) == 1:
            schedule = packages[0].setdefault("schedule", [])
            locations = [row for row in schedule if isinstance(row.get("location"), dict)]
            places = [row for row in locations if row["location"].get("mode") == "ONLINE"]
            if not locations and observed[OFFLINE_MODE] is False:
                schedule.append({"location": {"mode": "ONLINE", **({"online_meeting_place": detail} if detail else {})}})
            elif len(places) == 1 and len(locations) == (2 if observed[OFFLINE_MODE] else 1):
                if detail:
                    places[0]["location"]["online_meeting_place"] = detail
                else:
                    places[0]["location"].pop("online_meeting_place", None)
            else:
                return None
            values["packages"] = packages
    if location_change:
        before_region=before.get(OFFLINE_REGION,context.get(OFFLINE_REGION))
        after_region=after.get(OFFLINE_REGION,before_region)
        negotiated=context[OFFLINE_NEGOTIABLE]
        packages = deepcopy(values.get("packages", prior.get("packages")))
        if not isinstance(packages, list) or len(packages) != 1 or [packages[0].get("title")] != target_names:
            return None
        locations = [r.get("location") for r in packages[0].get("schedule", [])
                     if isinstance(r.get("location"), dict)]
        offline = [r for r in locations if r.get("mode") == "IN_PERSON"]
        if len(offline) != 1 or len(locations) != (2 if context[ONLINE_MODE] else 1):
            return None
        row = offline[0]
        if (row.get("region") != before_region + " " + before[OFFLINE_DETAIL]
                or row.get("negotiable") is not negotiated
                or row.get("address_visibility") != ("REGION_ONLY" if negotiated else "FULL_ADDRESS")
                or row.get("address") != (None if negotiated else context[OFFLINE_ADDRESS])):
            return None
        source = deepcopy(values.get("platform_source", prior.get("platform_source")) or {})
        common = source.get("kmong", {}).get("common_location", {})
        if (common.get("region") != before_region or common.get("detail") != before[OFFLINE_DETAIL]
                or common.get("negotiable") is not negotiated or common.get("offline") is not True
                or common.get("online") is not context[ONLINE_MODE]
                or common.get("address") != (None if negotiated else context[OFFLINE_ADDRESS])):
            return None
        row["region"] = after_region + " " + after[OFFLINE_DETAIL]
        common.update(region=after_region,detail=after[OFFLINE_DETAIL])
        values.update(packages=packages, platform_source=source)
    if address_activation:
        packages=deepcopy(values.get("packages",prior.get("packages")))
        if not isinstance(packages,list) or len(packages)!=1 or [packages[0].get("title")]!=target_names:
            return None
        locations=[r["location"] for r in packages[0].get("schedule",[]) if isinstance(r.get("location"),dict)]
        offline=[r for r in locations if r.get("mode")=="IN_PERSON"]
        if len(offline)!=1 or len(locations)!=(2 if context[ONLINE_MODE] else 1):
            return None
        local=offline[0]
        if (local.get("region")!=context[OFFLINE_REGION]+" "+context[OFFLINE_DETAIL]
                or local.get("negotiable") is not True or local.get("address_visibility")!="REGION_ONLY" or local.get("address")):
            return None
        source=deepcopy(values.get("platform_source",prior.get("platform_source")) or {})
        common=source.get("kmong",{}).get("common_location",{})
        if (common.get("region")!=context[OFFLINE_REGION] or common.get("detail")!=context[OFFLINE_DETAIL]
                or common.get("negotiable") is not True or common.get("offline") is not True
                or common.get("online") is not context[ONLINE_MODE] or common.get("address")):
            return None
        local.update(negotiable=False,address_visibility="FULL_ADDRESS",address=after[OFFLINE_ADDRESS])
        common.update(negotiable=False,address=after[OFFLINE_ADDRESS])
        values.update(packages=packages,platform_source=source)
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
    address_activation = set(after) & {OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS}
    location_change=set(after)&{OFFLINE_REGION,OFFLINE_DETAIL}
    if location_change:
        if OFFLINE_DETAIL not in after or address_activation or ONLINE_PLACE in after:
            return False
        expected_context |= {OFFLINE_MODE, ONLINE_MODE, OFFLINE_NEGOTIABLE, OFFLINE_REGION}-set(after)
        if isinstance(context,dict) and context.get(OFFLINE_NEGOTIABLE) is False:
            expected_context.add(OFFLINE_ADDRESS)
    if address_activation:
        if (address_activation != {OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS}
                or OFFLINE_DETAIL in after or ONLINE_PLACE in after
                or before.get(OFFLINE_NEGOTIABLE) is not True or after.get(OFFLINE_NEGOTIABLE) is not False
                or before.get(OFFLINE_ADDRESS,"missing") is not None
                or not isinstance(after.get(OFFLINE_ADDRESS),str) or not after[OFFLINE_ADDRESS].strip()):
            return False
        expected_context |= {OFFLINE_MODE,ONLINE_MODE,OFFLINE_REGION,OFFLINE_DETAIL}
    if not isinstance(context, dict):
        return False
    if address_activation and (context.get(OFFLINE_MODE) is not True or type(context.get(ONLINE_MODE)) is not bool
            or not all(isinstance(context.get(k),str) and context[k].strip() for k in (OFFLINE_REGION,OFFLINE_DETAIL))):
        return False
    if location_change:
        from app.services.kmong_location_data import KMONG_REGION_DETAILS
        if (context.get(OFFLINE_MODE) is not True or type(context.get(ONLINE_MODE)) is not bool
                or type(context.get(OFFLINE_NEGOTIABLE)) is not bool
                or (context[OFFLINE_NEGOTIABLE] is False and
                    (not isinstance(context.get(OFFLINE_ADDRESS),str) or not context[OFFLINE_ADDRESS].strip()))):
            return False
        before_region=before.get(OFFLINE_REGION,context.get(OFFLINE_REGION))
        after_region=after.get(OFFLINE_REGION,before_region)
        if (before_region not in KMONG_REGION_DETAILS or after_region not in KMONG_REGION_DETAILS
                or before[OFFLINE_DETAIL] not in KMONG_REGION_DETAILS[before_region]
                or after[OFFLINE_DETAIL] not in KMONG_REGION_DETAILS[after_region]):
            return False
    if CURRICULUM in after and CURRICULUM_IMAGE in context:
        expected_context.add(CURRICULUM_IMAGE)
        if not _valid_curriculum_images(context[CURRICULUM_IMAGE], len(before[CURRICULUM]) if isinstance(before[CURRICULUM],list) else 0):
            return False
    if set(after) & set(TIMETABLE):
        expected_context |= set(TIMETABLE) - set(after)
        if not _stable_slots({**context,**before},{**context,**after}):
            return False
    if set(context) != expected_context:
        return False
    if ONLINE_PLACE in after and not (context.get(ONLINE_MODE) is True and type(context.get(OFFLINE_MODE)) is bool):
        return False
    if any(not isinstance(v, list) or not all(isinstance(x, str) for x in v)
           for k, v in context.items() if k in {FAQ_Q, FAQ_A}):
        return False
    package_keys = set(after) & (PACKAGE_PATHS.keys() | {CURRICULUM, *TIMETABLE, "KMONG-P08.5-F03", SUMMARY_TYPE, OFFLINE_REGION, OFFLINE_DETAIL, OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS})
    if package_keys and (len(names) not in (1, 3) or not all(isinstance(n, str) and n.strip() for n in names)
                         or len(set(names)) != len(names)):
        return False
    if set(after) & {CURRICULUM, *TIMETABLE, "KMONG-P08.5-F03", SUMMARY_TYPE, OFFLINE_REGION, OFFLINE_DETAIL, OFFLINE_NEGOTIABLE, OFFLINE_ADDRESS} and len(names) != 1:
        return False
    if not package_keys and names:
        return False
    for key, value in after.items():
        old = before[key]
        if address_activation and key in {OFFLINE_NEGOTIABLE,OFFLINE_ADDRESS}:
            continue  # The coupled activation contract was validated above.
        if type(old) is not type(value) or old == value:
            return False
        if key in {DESCRIPTION, ONLINE_PLACE, *COMMON_TEXT}:
            if (not isinstance(value, str) or not isinstance(old, str)
                    or (not value.strip() and not (key == ONLINE_PLACE and value == ""))):
                return False
        elif key in {OFFLINE_REGION,OFFLINE_DETAIL}:
            if not isinstance(value,str):
                return False
        elif key == SUMMARY_TYPE:
            if not isinstance(value,str) or any(v not in {"개인레슨","그룹교육","기업강의"} for v in (old,value)):
                return False
        elif key in TIMETABLE:
            # Cross-field typed and stable-row validation was performed above.
            continue
        elif key in SUMMARY_LISTS:
            if not _stable_rows(old,value):
                return False
        elif key == NAMES:
            if old!=names or not _stable_rows(old,value):
                return False
        elif key == CURRICULUM:
            if not _stable_curriculum(old, value):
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
