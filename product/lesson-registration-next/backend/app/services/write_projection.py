"""W03 exact, pinned mappings for scalar lesson text. No inferred platform bindings."""

import re
import json
from dataclasses import dataclass

from app.ports.external import AttemptEvidence, FieldState
from app.ports.types import JsonObject
from app.services.external import element_is_safe


@dataclass(frozen=True)
class LessonTextMapping:
    platform_id: int
    reference_version: int
    rules_blob: str
    field_id: str
    destination: str = "title"


def reference_text_mappings(row, platform_id: int) -> tuple[LessonTextMapping, ...]:
    """Code owns lesson semantics; the exact Reference generation owns platform facts.

    Do not infer new field semantics or admit a purpose here. W01/W03 compile the
    actual Reference and support policy independently. This removes startup version
    coupling without allowing an arbitrary generation to inherit support.
    """
    from app.services.preparation.platform_rules import candidate_rule_sets

    reference = row.reference
    version = reference.get("version") if isinstance(reference, dict) else None
    if type(version) is not int or version < 1:
        return ()
    rules = next((r for r in candidate_rule_sets() if r.platform_key == row.homepage_url), None)
    if rules is None:
        return ()
    board_fields = {
        "https://hiphople.com": {"HIPHOPLE-P05-F01": "title", "HIPHOPLE-P05-F02": "description",
            "HIPHOPLE-P05.2-F01": "category", "HIPHOPLE-P05-F07": "status", "HIPHOPLE-P05-F04": "tags", "HIPHOPLE-P05.2-F02": "price"},
        "https://hiphopplaya.com": {"HIPHOPPLAYA-P05-F02": "title", "HIPHOPPLAYA-P05-F03": "description", "HIPHOPPLAYA-P05-F01": "category"},
    }
    if row.homepage_url in board_fields:
        destinations = {k: "board:" + v for k, v in board_fields[row.homepage_url].items()}
    elif row.homepage_url == "https://prompie.com":
        from app.adapters.browser.prompie_lesson import PROMPIE_IDS, PROMPIE_PREFIX

        ids = {PROMPIE_PREFIX + suffix for suffix in PROMPIE_IDS.values()} | {PROMPIE_PREFIX + f"F06-{i}" for i in range(3)}
        destinations = {k: "prompie:" + k for k in sorted(ids)}
    elif row.homepage_url == "https://soomgo.com":
        from app.adapters.browser.soomgo_services import UPDATE_FIELDS

        destinations = {k: "soomgo:" + k for k in UPDATE_FIELDS}
    elif row.homepage_url == "https://kmong.com":
        from app.adapters.browser.writer import create_readback_selectors, kmong_create_list_readback

        destinations = {"KMONG-P07-F01": "title", **{f"KMONG-P07-F0{i+2}": f"keywords[{i}]" for i in range(3)}}
        if create_readback_selectors(reference, set(destinations)) is None and not kmong_create_list_readback(reference, set(destinations)):
            return ()
        destinations.update({r.field_id: f"kmong-edit:{r.field_id}" for r in rules.rules
                             if r.binding and r.binding.get("page_url", "").startswith("https://kmong.com/my-gigs/edit/")})
    else:
        return ()
    return tuple(LessonTextMapping(platform_id, version, rules.digest, key, dest) for key, dest in destinations.items())


@dataclass(frozen=True)
class TextPlan:
    inputs: tuple[JsonObject, ...]
    values: dict[str, object]
    destinations: dict[str, str]
    profile_values: dict[str, object] | None = None



_KMONG_CONTENT_FIELDS = {
    "KMONG-EDIT-TITLE": "title",
    "KMONG-P08.2-F01": "description",
    "KMONG-P08.4-F01": "keywords",
}


def _approved_kmong_edit(items: list[JsonObject], destinations: dict[str, str]) -> TextPlan | None:
    values = {}
    approved = {item["field_id"]: item for item in items}
    if len(approved) != len(items) or approved.keys() != destinations.keys():
        return None
    for key, item in approved.items():
        if (
            item.get("status") not in ("READY", "NEEDS_CONFIRM")
            or not isinstance(item.get("binding"), dict)
            or item.get("when_runtime_checks")
            or item.get("value") is None
        ):
            return None
        if key in _KMONG_CONTENT_FIELDS:
            values[_KMONG_CONTENT_FIELDS[key]] = item["value"]
    # A full form uses the same semantic inverse as independent READ/I01.
    # No duplicate category tags, fake notice, or lost timetable in applied content.
    if "KMONG-P07-F01" in approved and "KMONG-P08.2-F01" in approved:
        from app.services.import_projection import project_kmong_form
        observed = {key: {"state": "present", "value": row["value"]}
                    for key, row in approved.items() if row.get("value_type") not in ("file", "file[]")}
        projected = project_kmong_form(observed)
        if projected is None:
            return None
        return TextPlan(tuple(items), projected.content["lesson"], destinations)
    if "KMONG-P08.2-F06" in approved:
        values["summary"] = "서비스 제공 절차: " + approved["KMONG-P08.2-F06"]["value"]
    questions = approved.get("KMONG-P08.4-F02")
    answers = approved.get("KMONG-P08.4-F03")
    if questions is not None or answers is not None:
        if questions is None or answers is None or len(questions["value"]) != len(answers["value"]):
            return None
        values["faq"] = [
            {"question": question, "answer": answer}
            for question, answer in zip(questions["value"], answers["value"], strict=True)
        ]
    # Preserve the canonical latest keyword convention: three category labels then tags.
    category_ids = ("KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04")
    if any(key in approved for key in category_ids):
        if not all(key in approved for key in category_ids):
            return None
        chain=tuple(approved[key]["value"] for key in category_ids)
        known={("취미 레슨","보컬·랩 레슨","랩 레슨"):"랩",("취미 레슨","보컬·랩 레슨","보컬 레슨"):"보컬"}
        if chain in known:
            values["subject"]=known[chain]
        # Never lose the approved category chain when the applied snapshot's
        # search tags are empty or describe several lesson types.
        values["keywords"] = list(dict.fromkeys(list(chain) + list(values.get("keywords", []))))
    if "KMONG-P07-F01" in approved:
        title = approved["KMONG-P07-F01"]["value"]
        if "title" in values and values["title"] != title:
            return None
        values["title"] = title
    package_fields = {
        "KMONG-P08.3.1-F02": "title", "KMONG-P08.3.1-F03": "description",
        "KMONG-P08.3.1-F04": "amount", "KMONG-P08.3.1-F05": "work_days",
        "KMONG-P08.3.1-F06": "revision_count", "KMONG-P08.3.1-F07": "minutes_per_class",
        "KMONG-P08.3.1-F08": "class_count", "KMONG-P08.3.1-F10": "classroom",
    }
    if all(key in approved for key in package_fields):
        arrays = {name: approved[key]["value"] for key, name in package_fields.items()}
        if not all(isinstance(v, list) for v in arrays.values()) or len({len(v) for v in arrays.values()}) != 1:
            return None
        packages = []
        for index in range(len(arrays["title"])):
            get = lambda name: arrays[name][index]
            if (type(get("work_days")) is not int or not 1<=get("work_days")<=90 or
                type(get("revision_count")) is not int or not 0<=get("revision_count")<=15 or
                type(get("classroom")) is not bool):
                return None
            packages.append({"title": get("title"), "description": get("description"),
                             "pricing": {"amount": get("amount"), "price_time_unit": "TOTAL",
                                         "tax_included": True, "minutes_per_class": get("minutes_per_class"),
                                         "class_count": get("class_count"), "classroom_included": get("classroom")},
                             "platform_options":{"kmong":{"work_days":get("work_days"),"revision_count":get("revision_count")}}})
        values["packages"] = packages
    if not values or not element_is_safe("Content", {"lesson": values}):
        return None
    return TextPlan(tuple(items), values, destinations)



def approved_text_plan(
    basis: JsonObject, mappings: tuple[LessonTextMapping, ...]
) -> TextPlan | None:
    pins = basis["pins"]
    items = basis["plan_items"]
    if pins.get("independent_update_basis") is not None:
        from app.services.kmong_reconcile import PRICE, price_values
        guard=pins.get("independent_update_guard", {})
        expected=pins["independent_update_basis"].get("witness")
        if (not isinstance(expected,dict) or not isinstance(guard,dict)
                or len(items)!=1 or items[0].get("field_id")!=PRICE or not price_values(items[0].get("value"))
                or items[0].get("kmong_price_guard")!=expected or items[0].get("expected_previous")!=expected.get("price")
                or not element_is_safe("Content", {"lesson":{"packages":guard.get("packages")}})):
            return None
        matches=[m for m in mappings if m.platform_id==basis["platform_id"] and m.reference_version==pins["reference_version"]
                 and m.rules_blob==pins.get("rules_blob") and m.field_id==PRICE and m.destination==f"kmong-edit:{PRICE}"]
        if len(matches)!=1:return None
        return TextPlan(tuple(items),{"packages":guard["packages"]},{PRICE:matches[0].destination})
    # Board text is a lossy presentation. Preserve verified platform values
    # explicitly instead of reconstructing a price/keyword or package that was
    # not read back independently.
    soomgo_candidates = {m.field_id: m.destination for m in mappings
                         if m.platform_id == basis["platform_id"] and m.reference_version == pins["reference_version"]
                         and m.rules_blob == pins.get("rules_blob") and m.destination.startswith("soomgo:")}
    if items and any(i["field_id"] in soomgo_candidates for i in items):
        from app.services.import_projection import project_soomgo_form
        facts = {}
        for row in items:
            k = row["field_id"]
            if (k not in soomgo_candidates or k in facts or row.get("status") not in ("READY", "NEEDS_CONFIRM")
                    or not isinstance(row.get("binding"), dict) or row.get("when_runtime_checks")
                    or not isinstance(row.get("expected_previous"), str) or not isinstance(row.get("value"), str)
                    or row["expected_previous"] == row["value"]):
                return None
            facts[k] = row["value"]
        projected = project_soomgo_form(facts)
        if projected is None:
            return None
        return TextPlan(tuple(items), projected.content.get("lesson", {}),
                        {k: soomgo_candidates[k] for k in facts}, projected.content.get("profile", {}))
    prompie_candidates = {m.field_id: m.destination for m in mappings if m.platform_id == basis["platform_id"]
                         and m.reference_version==pins["reference_version"] and m.rules_blob==pins.get("rules_blob")
                         and m.destination.startswith("prompie:")}
    if items and any(i["field_id"] in prompie_candidates for i in items):
        from app.services.import_projection import project_prompie_form
        from app.adapters.browser.prompie_lesson import PROMPIE_PREFIX
        if pins.get("operation") == "UPDATE":
            witness = pins.get("external_observation")
            observed = witness.get("fields") if isinstance(witness, dict) else None
            expected_ids = {PROMPIE_PREFIX + suffix for suffix in ("F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F10", "F11", "F12")}
            if not isinstance(observed, dict) or set(observed) != expected_ids:
                return None
            facts = dict(observed)
            changed_ids = set()
            radio_ids = [PROMPIE_PREFIX + f"F06-{index}" for index in range(3)]
            radio_values = [observed[PROMPIE_PREFIX + "F06"] == value for value in ("private", "small_group", "big_group")]
            changed_radio = False
            for row in items:
                key = row["field_id"]
                is_radio = key in radio_ids
                previous = radio_values[radio_ids.index(key)] if is_radio else observed.get(key)
                if (key not in prompie_candidates or row.get("status") not in ("READY", "NEEDS_CONFIRM")
                        or not isinstance(row.get("binding"), dict) or row.get("when_runtime_checks")
                        or row.get("value") is None or "expected_previous" not in row
                        or row.get("expected_previous") != previous or row.get("value") == previous):
                    return None
                if is_radio:
                    radio_values[radio_ids.index(key)] = row["value"]
                    changed_radio = True
                else:
                    facts[key] = row["value"]
                    changed_ids.add(key)
            if changed_radio:
                if sum(radio_values) != 1:
                    return None
                facts[PROMPIE_PREFIX + "F06"] = ("private", "small_group", "big_group")[radio_values.index(True)]
                changed_ids.add(PROMPIE_PREFIX + "F06")
            changed_description = PROMPIE_PREFIX + "F10" in changed_ids
            if not changed_description:
                # Preserve an unchanged external description without rerunning
                # the private information gate for this unrelated update.
                facts[PROMPIE_PREFIX + "F10"] = "Unchanged observed description"
            projected = project_prompie_form(facts)
            if projected is None:
                return None
            full_lesson = projected.content["lesson"]
            values = {}
            scalar_fields = {
                PROMPIE_PREFIX + "F01": "title",
                PROMPIE_PREFIX + "F10": "description",
            }
            for key, destination in scalar_fields.items():
                if key in changed_ids:
                    values[destination] = full_lesson[destination]
            if PROMPIE_PREFIX + "F02" in changed_ids:
                values.setdefault("participants", {})["purposes"] = full_lesson["participants"]["purposes"]
            if PROMPIE_PREFIX + "F03" in changed_ids:
                values.setdefault("participants", {})["levels"] = full_lesson["participants"]["levels"]
            if PROMPIE_PREFIX + "F06" in changed_ids and "min" in full_lesson["participants"]:
                values.setdefault("participants", {}).update({k: full_lesson["participants"][k] for k in ("min", "max") if k in full_lesson["participants"]})
            if PROMPIE_PREFIX + "F04" in changed_ids and "schedule" in full_lesson:
                values["schedule"] = full_lesson["schedule"]
            if PROMPIE_PREFIX + "F05" in changed_ids and "class_count" in full_lesson.get("pricing", {}):
                values.setdefault("pricing", {})["class_count"] = full_lesson["pricing"]["class_count"]
            if PROMPIE_PREFIX + "F07" in changed_ids and "minutes_per_class" in full_lesson.get("pricing", {}):
                values.setdefault("pricing", {})["minutes_per_class"] = full_lesson["pricing"]["minutes_per_class"]
            if PROMPIE_PREFIX + "F08" in changed_ids and "amount" in full_lesson.get("pricing", {}):
                values.setdefault("pricing", {})["amount"] = full_lesson["pricing"]["amount"]
            if changed_ids.intersection({PROMPIE_PREFIX + "F11", PROMPIE_PREFIX + "F12"}) and "curriculum" in full_lesson:
                values["curriculum"] = full_lesson["curriculum"]
            if not values:
                return None
            return TextPlan(tuple(items), values, {i["field_id"]: prompie_candidates[i["field_id"]] for i in items})
        facts = {}
        for row in items:
            key = row["field_id"]
            if (key not in prompie_candidates or key in facts or row.get("status") not in ("READY","NEEDS_CONFIRM")
                    or not isinstance(row.get("binding"),dict) or row.get("when_runtime_checks") or row.get("value") is None):
                return None
            facts[key] = row["value"]
        radio_keys = [PROMPIE_PREFIX+f"F06-{i}" for i in range(3)]
        if any(k in facts for k in radio_keys):
            if not all(type(facts.get(k)) is bool for k in radio_keys) or sum(facts[k] for k in radio_keys)!=1:
                return None
            facts[PROMPIE_PREFIX+"F06"] = ("private","small_group","big_group")[next(i for i,k in enumerate(radio_keys) if facts[k])]
            for k in radio_keys: facts.pop(k)
        projected=project_prompie_form(facts)
        if projected is None: return None
        return TextPlan(tuple(items),projected.content["lesson"],{i["field_id"]:prompie_candidates[i["field_id"]] for i in items})
    board_candidates = {
        m.field_id: m.destination for m in mappings
        if m.platform_id == basis["platform_id"] and m.reference_version == pins["reference_version"]
        and m.rules_blob == pins.get("rules_blob") and m.destination.startswith("board:")
    }
    if items and any(item["field_id"] in board_candidates for item in items):
        if len({item["field_id"] for item in items}) != len(items):
            return None
        values={}; fields={}; destinations={}
        for item in items:
            key=item["field_id"]; dest=board_candidates.get(key)
            value=item.get("value")
            if (not dest or item.get("status") not in ("READY","NEEDS_CONFIRM")
                    or not isinstance(item.get("binding"),dict) or item.get("when_runtime_checks")
                    or not isinstance(value,str) or not value.strip()):
                return None
            destinations[key]=dest
            if dest in {"board:title","board:description"}:
                name=dest.split(":",1)[1]
                if name in values:return None
                values[name]=value
            else:
                fields[key]=value
        if fields:values["summary"]="Board fields: "+json.dumps(fields,ensure_ascii=False,separators=(",",":"),sort_keys=True)
        if not values or not element_is_safe("Content",{"lesson":values}):
            return None
        return TextPlan(tuple(items),values,destinations)
    edit_candidates = {
        m.field_id: m.destination
        for m in mappings
        if m.platform_id == basis["platform_id"]
        and m.reference_version == pins["reference_version"]
        and m.rules_blob == pins.get("rules_blob")
        and m.destination == f"kmong-edit:{m.field_id}"
    }
    if items and all(item["field_id"] in edit_candidates for item in items):
        return _approved_kmong_edit(
            items, {item["field_id"]: edit_candidates[item["field_id"]] for item in items}
        )
    # One complete form can include creation fields and detailed edit fields.
    create_candidates = {
        m.field_id: m.destination for m in mappings
        if m.platform_id == basis["platform_id"] and m.reference_version == pins["reference_version"]
        and m.rules_blob == pins.get("rules_blob") and m.field_id in {
            "KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04"
        }
    }
    combined = {**create_candidates, **edit_candidates}
    if any(i["field_id"] in create_candidates for i in items) and any(i["field_id"] in edit_candidates for i in items):
        if set(create_candidates) != {"KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04"}:
            return None
        if not all(i["field_id"] in combined for i in items):
            return None
        return _approved_kmong_edit(items, {i["field_id"]: combined[i["field_id"]] for i in items})
    values: dict[str, object] = {}
    category_keywords: dict[int, str] = {}
    destinations = {}
    seen = set()
    for item in items:
        key = item["field_id"]
        matches = [
            m
            for m in mappings
            if (
                m.platform_id == basis["platform_id"]
                and m.reference_version == pins["reference_version"]
                and m.rules_blob == pins.get("rules_blob")
                and m.field_id == key
            )
        ]
        if len(matches) != 1 or key in seen:
            return None
        dest = matches[0].destination
        value = item["value"]
        keyword_match = re.fullmatch(r"keywords\[(\d+)\]", dest)
        keyword_index = int(keyword_match.group(1)) if keyword_match else None
        if (
            (dest not in {"title", "description", "summary", "notice"} and keyword_index is None)
            or (keyword_index is None and dest in values)
            or (keyword_index is not None and keyword_index in category_keywords)
            or item["status"] not in ("READY", "NEEDS_CONFIRM")
            or not isinstance(item["binding"], dict)
            or not item["binding"]
            or item["value_type"] != "string"
            or item["when_runtime_checks"]
            or not isinstance(value, str)
            or not value.strip()
        ):
            return None
        seen.add(key)
        if keyword_index is not None:
            category_keywords[keyword_index] = value
        else:
            values[dest] = value
        destinations[key] = dest
    if category_keywords:
        if sorted(category_keywords) != [0, 1, 2]:
            return None
        values["keywords"] = [category_keywords[index] for index in range(3)]
    if not values or not element_is_safe("Content", {"lesson": values}):
        return None
    return TextPlan(tuple(items), values, destinations)


def title_confirmation(approved: JsonObject, attempt: AttemptEvidence) -> str:
    """Single-field readback used by R05 and by each input of a multi-field plan."""
    matches = [
        field for field in attempt.observed if field.field_id == approved["field_id"]
    ]
    if len(matches) != 1:
        return "unknown"
    field = matches[0]
    if (
        field.state is not FieldState.PRESENT
        or type(field.value) is not type(approved["value"])
        or not isinstance(field.evidence_ref, str)
        or not field.evidence_ref.strip()
    ):
        return "unknown"
    return "confirmed" if field.value == approved["value"] else "failed"


def text_confirmation(plan: TextPlan, attempt: AttemptEvidence) -> str:
    results = {title_confirmation(item, attempt) for item in plan.inputs}
    if "failed" in results:
        return "failed"
    return "confirmed" if results == {"confirmed"} else "unknown"
