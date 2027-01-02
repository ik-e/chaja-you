"""Deterministic lesson conversion using pinned Reference rules.

Code-owned mappings produce values; unresolved fields remain user input.
Historical AI rules can be read for compatibility but never execute a model.
"""

import hashlib
import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

from app.ports.types import Purpose
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.operations.digest import canonical_digest
from app.services.preparation.conversion import ConversionRequest, ConversionResult, FormConversionInput

Json = dict[str, Any]
FORMAT = "r03-conversion-rules/v0"
_MISSING = object()

_RULES_SCHEMA = Draft202012Validator(
    {
        "type": "object",
        "additionalProperties": False,
        "required": ["format", "platform_key", "rules"],
        "properties": {
            "format": {"const": FORMAT},
            "platform_key": {"type": "string", "pattern": "^https?://"},
            "rules": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": [
                        "field_id",
                        "field_name",
                        "executor",
                        "lesson_paths",
                        "binding",
                    ],
                    "properties": {
                        "field_id": {"type": "string", "minLength": 1},
                        "field_name": {"type": "string", "minLength": 1},
                        "executor": {"enum": ["CODE", "AI", "USER"]},
                        "lesson_paths": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "pattern": "^/(profile|lesson)(/([^~/]|~[01])*)*$",
                            },
                        },
                        "binding": {
                            "anyOf": [
                                {"type": "null"},
                                {"type": "object", "required": ["page_url", "locator"]},
                            ]
                        },
                        "required": {"type": "boolean"},
                        "value_type": {
                            "enum": [
                                "string",
                                "integer",
                                "number",
                                "boolean",
                                "array",
                                "string[]",
                                "file",
                                "file[]",
                            ]
                        },
                        "repeated": {"type": "boolean"},
                        "constraints": {
                            "type": "array",
                            "items": {"type": "object", "required": ["kind"]},
                        },
                        "transform": {"type": ["string", "null"]},
                        "ai_task": {
                            "anyOf": [
                                {"type": "null"},
                                {
                                    "type": "object",
                                    "required": ["type"],
                                    "properties": {
                                        "type": {
                                            "enum": [
                                                "INDEX_CLASSIFY",
                                                "CHOICE_SELECT",
                                                "SPAN_QUOTE",
                                            ]
                                        },
                                        "options": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                    },
                                },
                            ]
                        },
                    },
                },
            },
        },
    }
)


class RuleFormatError(ValueError):
    pass


class TransformError(ValueError):
    pass


class UnresolvedMapping(TransformError):
    pass


def _copy(values: list[Any]) -> Any:
    return values[0]


def _join_lines(values: list[Any]) -> str:
    value = values[0]
    if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
        raise TransformError("join_lines needs a list of strings")
    return "\n".join(value)


def _kmong_preparation_lines(values: list[Any]) -> str:
    entries = values[0] if values else None
    if len(values)>2 and isinstance(values[2],str) and values[2].strip():
        return values[2]
    if not entries and len(values)>1 and isinstance(values[1],str):
        import json
        label="공통 수업 준비: "
        matches=[line[len(label):] for line in values[1].splitlines() if line.startswith(label)]
        if len(matches)==1:
            try: common=json.loads(matches[0])
            except (TypeError,ValueError): common=None
            if isinstance(common,str) and common.strip():return common
    if not isinstance(entries, list) or not entries:
        raise UnresolvedMapping("lesson preparation text is unavailable")
    unique = list(dict.fromkeys(entry.strip() for entry in entries if isinstance(entry, str) and entry.strip()))
    if not unique:
        raise UnresolvedMapping("lesson preparation text is unavailable")
    return "\n".join(unique)


def _integer(values: list[Any]) -> int:
    value = values[0]
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or int(value) != value
    ):
        raise TransformError("not an integer")
    return int(value)


def _integer_list(values: list[Any]) -> list[int]:
    """Keep aligned package integers numeric while preserving package order."""
    value = values[0] if values else None
    if not isinstance(value, list) or not value:
        raise UnresolvedMapping("repeated package numbers are unavailable")
    if any(isinstance(entry, bool) or not isinstance(entry, int) or entry < 0 for entry in value):
        raise TransformError("package values must be non-negative integers")
    return value


def _kmong_package_prices(values: list[Any]) -> list[int]:
    """Kmong package price is the total VAT-included offer, never a raw hourly/class amount."""
    prices = values[0] if values else None
    if not isinstance(prices, list) or not prices:
        raise UnresolvedMapping("Kmong package pricing is unavailable")
    result = []
    for price in prices:
        if not isinstance(price, dict) or price.get("tax_included") is not True:
            raise UnresolvedMapping("VAT-included price must be confirmed")
        amount = price.get("amount")
        if type(amount) is not int or amount < 0:
            raise TransformError("package amounts must remain aligned non-negative integers")
        unit = price.get("price_time_unit")
        if unit == "TOTAL":
            total = amount
        elif unit in {"PER_CLASS", "PER_HOUR"}:
            count = price.get("class_count")
            if type(count) is not int or count < 1:
                raise UnresolvedMapping("class count is required to calculate package total")
            total = amount * count
            if unit == "PER_HOUR":
                minutes = price.get("minutes_per_class")
                if type(minutes) is not int or minutes < 1:
                    raise UnresolvedMapping("class duration is required to calculate package total")
                numerator = total * minutes
                if numerator % 60:
                    raise UnresolvedMapping("fractional KRW requires a confirmed rounded total")
                total = numerator // 60
        else:
            raise UnresolvedMapping("price time unit is unavailable")
        if total > 9007199254740991:
            raise TransformError("package total exceeds integer boundary")
        result.append(total)
    return result


def _kmong_package_note_number(values: list[Any], label: str) -> list[int]:
    notes = values[0] if values else None
    packages = values[1] if len(values) > 1 else None
    key, lo, hi, unit = ("work_days", 1, 90, "일") if label == "작업 기간" else ("revision_count", 0, 15, "회")
    if isinstance(packages, list):
        size = len(packages)
    elif isinstance(notes, list):
        size = len(notes)
    else:
        raise UnresolvedMapping("Kmong package period/revision notes are unavailable")
    if not size:
        raise UnresolvedMapping("Kmong package period/revision notes are unavailable")
    rendered: list[int] = []
    pattern = re.compile(rf"(?:^|\s|·){re.escape(label)}\s*(\d+)\s*{unit}")
    for index in range(size):
        package = packages[index] if isinstance(packages, list) else {}
        options = (package.get("platform_options") or {}).get("kmong", {})
        if key in options:
            value = options[key]
            if type(value) is not int or not lo <= value <= hi:
                raise TransformError("invalid typed Kmong option")
        else:
            note = notes[index] if isinstance(notes, list) and index < len(notes) else None
            matches = pattern.findall(note) if isinstance(note, str) else []
            if len(set(matches)) != 1:
                raise UnresolvedMapping("Kmong package note lacks an unambiguous labeled value")
            value = int(matches[0])
            if not lo <= value <= hi:
                raise UnresolvedMapping("Kmong legacy value is outside the observed range")
        rendered.append(value)
    return rendered


def _kmong_work_days(values: list[Any]) -> list[int]:
    return _kmong_package_note_number(values, "작업 기간")


def _kmong_revision_counts(values: list[Any]) -> list[int]:
    return _kmong_package_note_number(values, "수정")


def _kmong_summary_scalar(values: list[Any], label: str) -> str:
    summary = values[0] if values else None
    if not isinstance(summary, str):
        raise UnresolvedMapping("Kmong summary is absent")
    prefix = f"{label}: "
    matches = [
        line[len(prefix) :].strip()
        for line in summary.splitlines()
        if line.startswith(prefix)
    ]
    if len(matches) != 1 or not matches[0]:
        raise UnresolvedMapping(f"Kmong summary must contain one {label} line")
    return matches[0]


def _kmong_summary_items(values: list[Any], label: str) -> list[str]:
    items = [part.strip() for part in _kmong_summary_scalar(values, label).split(" | ")]
    if not items or any(not item for item in items) or len(set(items)) != len(items):
        raise UnresolvedMapping(f"Kmong {label} items must be explicit and unique")
    return items


def _kmong_summary_type(values: list[Any]) -> str:
    # Prefer structured participant facts, not platform-specific summary syntax.
    groups = values[1] if len(values) > 1 else None
    if isinstance(groups, list) and groups:
        if all(isinstance(g, dict) and g.get("min") == g.get("max") == 1 for g in groups):
            return "개인레슨"
        if all(isinstance(g, dict) and type(g.get("min")) is int and g["min"] >= 2 for g in groups):
            return "그룹교육"
        if any(isinstance(g, dict) and (g.get("min") is not None or g.get("max") is not None) for g in groups):
            raise UnresolvedMapping("mixed or unconfirmed participant scope")
    return _kmong_summary_scalar(values, "제공 방식")


def _legacy_kmong_service_process(summary: Any) -> str | None:
    """Read old imported multiline procedure, without consuming later facts."""
    if not isinstance(summary, str):
        return None
    prefix = "서비스 제공 절차: "
    lines = summary.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    if not starts:
        return None
    if len(starts) != 1:
        raise UnresolvedMapping("ambiguous legacy service process")
    index = starts[0]
    # Only headings emitted by the legacy import projector after this fact.
    boundaries = ("장소 공개 정보: ", "공통 장소 정보: ", "공통 커리큘럼: ",
                  "플랫폼 공통 가능 시간: ", "공통 수업 준비: ",
                  "크몽 대표 이미지 참조: ", "크몽 상세 이미지 참조: ", "크몽 동영상 참조: ")
    end = next((i for i in range(index+1,len(lines)) if lines[i].startswith(boundaries)),len(lines))
    result = "\n".join([lines[index][len(prefix):], *lines[index+1:end]])
    if not result.strip():
        raise UnresolvedMapping("empty legacy service process")
    # The legacy format had no escaping; a heading-looking line within the
    # procedure is indistinguishable from a genuine later fact. Refuse malformed
    # boundary data rather than silently truncate it.
    seen = set()
    for line in lines[end:]:
        heading = next((prefix for prefix in boundaries if line.startswith(prefix)), None)
        if heading is None or heading in seen:
            raise UnresolvedMapping("ambiguous legacy service process boundary")
        seen.add(heading)
        encoded = line[len(heading):]
        if not encoded.strip():
            raise UnresolvedMapping("empty legacy service process boundary")
        json_types = {
            "공통 장소 정보: ": dict,
            "공통 커리큘럼: ": list,
            "공통 수업 준비: ": str,
            "크몽 대표 이미지 참조: ": list,
            "크몽 상세 이미지 참조: ": list,
            "크몽 동영상 참조: ": list,
        }
        if heading in json_types:
            import json
            try:
                value = json.loads(encoded)
                if not isinstance(value, json_types[heading]):
                    raise ValueError("unexpected boundary value type")
            except (TypeError,ValueError):
                raise UnresolvedMapping("ambiguous legacy service process boundary") from None
    return result


def _kmong_service_process(values: list[Any]) -> str:
    exact = values[2] if len(values)>2 else None
    if isinstance(exact,str) and exact.strip():
        return exact
    legacy = _legacy_kmong_service_process(values[1] if len(values)>1 else None)
    if legacy is not None:
        return legacy
    # Describe only the actual curriculum sequence, not a fabricated booking process
    # or a notice (which is semantically unrelated).
    packages = values[0] if values else None
    if not isinstance(packages, list):
        raise UnresolvedMapping("lesson sequence unavailable")
    sections = []
    for package in packages:
        if not isinstance(package, dict):
            continue
        from app.services.lesson.curriculum import stage_rows
        items = [{"title": (" · ".join(t for t in (parent,title) if isinstance(t,str) and t.strip())), "description": description} for _,parent,title,description in stage_rows(package.get("curriculum") or {})] if (package.get("curriculum") or {}).get("classes") and any("stages" in x for x in package["curriculum"]["classes"]) else (package.get("curriculum") or {}).get("items", [])
        lines = []
        for index, item in enumerate(items, 1):
            if isinstance(item, dict) and isinstance(item.get("title"), str) and item["title"].strip():
                description = item.get("description")
                lines.append(f"{index}. {item['title']}" + (f": {description}" if isinstance(description, str) and description.strip() else ""))
        if lines:
            name = package.get("title")
            sections.append((f"{name} 수업 진행 순서:\n" if isinstance(name, str) and name else "수업 진행 순서:\n") + "\n".join(lines))
    result = "\n\n".join(sections)
    if not result:
        raise UnresolvedMapping("verified teaching sequence unavailable")
    return result


def _profile_summary(values: list[Any]) -> str:
    for value in values:
        if isinstance(value, str) and value.strip():
            return value
    raise UnresolvedMapping("profile summary unavailable")


def _kmong_audience(values: list[Any]) -> list[str]:
    try:
        return _kmong_summary_items(values, "대상자")
    except UnresolvedMapping:
        # Prefer structured common lesson facts when no explicit platform text exists.
        facts = values[1] if len(values) > 1 else None
        if not isinstance(facts, list) or not facts or not all(isinstance(v, str) and v.strip() for v in facts):
            raise
        return list(dict.fromkeys(v.strip() for v in facts))


def _kmong_services(values: list[Any]) -> list[str]:
    try:
        return _kmong_summary_items(values, "서비스 내용")
    except UnresolvedMapping:
        # Prefer structured common lesson facts when no explicit platform text exists.
        facts = [v for part in values[1:] if isinstance(part,list) for v in part]
        if not facts or not all(isinstance(v,str) and v.strip() for v in facts):raise
        return list(dict.fromkeys(v.strip() for v in facts))


def _kmong_ready_items(values: list[Any]) -> list[str]:
    try:
        return _kmong_summary_items(values, "준비물")
    except UnresolvedMapping:
        facts = values[1] if len(values) > 1 else None
        if not facts:
            return []
        if not isinstance(facts, list) or not all(isinstance(v, str) and v.strip() for v in facts):
            raise TransformError("invalid preparations")
        return list(dict.fromkeys(v.strip() for v in facts))


def _kmong_classroom_included(values: list[Any]) -> list[bool]:
    notes = values[0] if values else None
    packages = values[1] if len(values) > 1 else None
    if not isinstance(notes, list) or not notes:
        notes = [None] * len(packages) if isinstance(packages, list) else []
    if not notes:
        raise UnresolvedMapping("package pricing notes are absent")
    flags = []
    for index, note in enumerate(notes):
        package = packages[index] if isinstance(packages, list) and index < len(packages) else {}
        typed = package.get("pricing", {}).get("classroom_included", _MISSING)
        if typed is not _MISSING and type(typed) is not bool:
            raise TransformError("invalid typed classroom included")
        modes = [s["location"].get("mode") for s in package.get("schedule", [])
                 if isinstance(s, dict) and isinstance(s.get("location"), dict)]
        if modes and all(mode == "ONLINE" for mode in modes):
            if typed is True or (typed is _MISSING and isinstance(note, str) and "강의실 제공 포함" in note):
                raise UnresolvedMapping("online schedule conflicts with classroom inclusion")
            flags.append(False)
            continue
        if typed is not _MISSING:
            flags.append(typed)
            continue
        if not isinstance(note, str):
            raise UnresolvedMapping("classroom inclusion must be explicit in pricing note")
        if "강의실 제공 포함" in note:
            flags.append(True)
        elif any(marker in note for marker in ("강의실 제공 미포함", "강의실 제공 제외", "강의실 미제공")):
            flags.append(False)
        else:
            raise UnresolvedMapping("pricing note does not state classroom inclusion")
    return flags


def _package_curriculum(values: list[Any]) -> list[str]:
    packages = values[0] or []
    if not isinstance(packages, list) or not all(
        isinstance(package, dict) for package in packages
    ):
        raise TransformError("package_curriculum needs a package list")
    result = []
    seen: set[str] = set()
    for package in packages:
        curriculum = package.get("curriculum", {})
        if not isinstance(curriculum, dict):
            raise TransformError("package curriculum must be an object")
        from app.services.lesson.curriculum import nested_classes,curriculum_text_rows
        if nested_classes(curriculum):
            for _,value in curriculum_text_rows(curriculum):
                if value and value not in seen:
                    result.append(value);seen.add(value)
            continue
        items = curriculum.get("items", [])
        groups = [*curriculum.get("stages", []), *curriculum.get("classes", [])]
        if not isinstance(items, list) or not isinstance(groups, list):
            raise TransformError("curriculum entries must be arrays")
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                raise TransformError("curriculum item must be an object")
            group_titles = []
            for group in groups:
                if not isinstance(group, dict) or not isinstance(
                    group.get("item_indices", []), list
                ):
                    raise TransformError("curriculum group must have item indices")
                if index in group.get("item_indices", []) and isinstance(
                    group.get("title"), str
                ):
                    group_titles.append(group["title"])
            item_title = item.get("title")
            if isinstance(item_title, str) and re.fullmatch(r"\d+회차", item_title):
                item_title = f"{item_title} 수업 내용"
            parts = [*group_titles, item_title, item.get("description")]
            text = " · ".join(
                part.strip() for part in parts if isinstance(part, str) and part.strip()
            )
            if text and text not in seen:
                result.append(text)
                seen.add(text)
        if not items:
            for group in groups:
                if (
                    isinstance(group, dict)
                    and isinstance(group.get("title"), str)
                    and group["title"].strip()
                    and group["title"].strip() not in seen
                ):
                    result.append(group["title"].strip())
                    seen.add(group["title"].strip())
    if not result and len(values)>2 and isinstance(values[2],list) and values[2]:
        return values[2]
    if not result and len(values)>1 and isinstance(values[1],str):
        import json
        matches=[line[len("공통 커리큘럼: "):] for line in values[1].splitlines() if line.startswith("공통 커리큘럼: ")]
        if len(matches)==1:
            try:common=json.loads(matches[0])
            except (ValueError,TypeError):raise UnresolvedMapping("common curriculum encoding invalid") from None
            if isinstance(common,list) and common and all(isinstance(x,str) and x.strip() for x in common):
                return common
            raise UnresolvedMapping("common curriculum unavailable")
    return result


def _join_csv(values: list[Any]) -> str:
    value = values[0]
    if (
        not isinstance(value, list)
        or not value
        or not all(isinstance(entry, str) and entry.strip() for entry in value)
    ):
        raise TransformError("join_csv needs non-empty string values")
    return ",".join(value)


def _public_phone(values: list[Any]) -> str:
    """Select the one explicitly public PHONE contact from the saved profile."""
    contacts = values[0] if values else None
    if not isinstance(contacts, list):
        raise UnresolvedMapping("profile contacts are unavailable")
    phones = [
        contact["value"]
        for contact in contacts
        if isinstance(contact, dict)
        and contact.get("type") == "PHONE"
        and contact.get("public") is True
        and isinstance(contact.get("value"), str)
        and contact["value"].strip()
    ]
    if len(phones) != 1:
        raise UnresolvedMapping("exactly one public phone contact is required")
    return phones[0]


def _hiphopplaya_category(values: list[Any]) -> str:
    # V3 choices distinguish the type of advertisement, not the musical topic.
    # Preserve an exact explicit category (also used by bounded inverse mapping).
    # R02's observed board notice permits lesson advertisements: a lesson is
    # 홍보, not an inferred music release or job advertisement.
    keywords=values[0] if values and isinstance(values[0],list) else []
    explicit={v.strip() for v in keywords if isinstance(v,str) and v.strip() in {"음악홍보","구인","홍보"}}
    if len(explicit)==1:return next(iter(explicit))
    if len(explicit)>1:raise UnresolvedMapping("explicit category conflict")
    title=values[1] if len(values)>1 and isinstance(values[1],str) else ""
    description=values[2] if len(values)>2 and isinstance(values[2],str) else ""
    subject=values[3] if len(values)>3 and isinstance(values[3],str) else ""
    packages=values[4] if len(values)>4 and isinstance(values[4],list) else []
    subjects={"랩","보컬","피아노","기타","일렉기타","통기타","베이스","드럼","타악","바이올린","디제잉","그 외 악기","악기","미디","작곡","편곡","화성학","음악이론","음악","믹싱","마스터링","녹음","프로듀싱","노래","발성","연주","음원제작"}
    tagged=any(isinstance(v,str) and v.strip() in subjects for v in [subject,*keywords])
    titled=any(v in title for v in subjects-{"랩","악기"}) or bool(re.search(r"(?:^|\s)(?:랩|악기)(?:\s|레슨|수업|강의|클래스|과외|$)",title))
    def lesson_marker(text):
        return any(word in text for word in ("레슨","수업","강의","클래스","과외","수강생","수강 신청","음악 교육"))
    # A competing intent in the actual title is ambiguous. Curriculum prose
    # about album release, mixing, or promotion is not the advertisement type.
    conflict=any(word in title for word in ("구인","구직","채용","강사 모집","직원 모집","음악홍보","음원 홍보","앨범 홍보","싱글 홍보","발매 홍보"))
    def lesson_package(package):
        pricing=package.get("pricing") if isinstance(package,dict) else None
        return isinstance(pricing,dict) and type(pricing.get("minutes_per_class")) is int and pricing["minutes_per_class"]>0
    if not conflict and (tagged or titled) and (lesson_marker(title) or lesson_marker(description) or any(lesson_package(p) for p in packages)):
        return "홍보"
    raise UnresolvedMapping("lesson advertisement intent unavailable or conflicting")


def _hiphople_lesson_category(values: list[Any]) -> str:
    if not any(
        isinstance(entry, (str, list, dict)) and bool(entry) for entry in values
    ):
        raise UnresolvedMapping("lesson input is unavailable")
    return "레슨"


def _public_visibility(values: list[Any]) -> str:
    if not any(isinstance(entry, str) and entry.strip() for entry in values):
        raise UnresolvedMapping("lesson input is unavailable")
    return "PUBLIC"


def _kmong_category_chain(raw: Any) -> list[str]:
    """Explicit positional convention: three hierarchy labels, then search keywords."""
    if not isinstance(raw, list) or len(raw) < 3:
        raise UnresolvedMapping("ordered Kmong category keywords are unavailable")
    categories = raw[:3]
    if any(not isinstance(v, str) or not v.strip().endswith(" 레슨") for v in categories):
        raise UnresolvedMapping("first three keywords must be explicit category labels")
    chain = [v.strip() for v in categories]
    if len(set(chain)) != 3:
        raise UnresolvedMapping("category levels must be distinct")
    if tuple(chain) not in _KMONG_OBSERVED_MUSIC_CHAINS.values():
        raise UnresolvedMapping("category hierarchy not observed")
    return chain


# The category catalog is observed in the real new-registration selector,
# independent of whether the category-specific write form has been validated.
# A two-level leaf must not receive a fabricated third label or category ID.
from pathlib import Path as _ReferencePath
import json as _ReferenceJson
_KMONG_CATEGORY_CATALOG = _ReferenceJson.loads(
    (_ReferencePath(__file__).resolve().parents[2] / "adapters/platform_seed/kmong-category-catalog-20261230.json").read_text(encoding="utf-8"))
_KMONG_OBSERVED_MUSIC_CHAINS = {
    leaf.removesuffix(" 레슨"): ("취미 레슨", branch, leaf)
    for branch, leaves in _KMONG_CATEGORY_CATALOG["music_branches"].items()
    for leaf in leaves
}
_KMONG_TWO_LEVEL_SUBJECTS = {"미디", "작곡", "편곡", "미디·작곡·편곡"}

def _kmong_category_level(level: int) -> Callable[[list[Any]], str]:
    def transform(values: list[Any]) -> str:
        raw = values[0] if values else None
        try:
            return _kmong_category_chain(raw)[level]
        except UnresolvedMapping:
            if not isinstance(raw, list):
                raise
            # Treat only explicit keywords as evidence, not incidental description words.
            words = {word for label in raw if isinstance(label, str) for word in re.findall(r"[가-힣]+", label)}
            matches = [chain for key, chain in _KMONG_OBSERVED_MUSIC_CHAINS.items() if key in words]
            # Resolve the common prefix even when lower-level choices differ.
            labels = {chain[level] for chain in matches}
            if len(labels) != 1:
                raise UnresolvedMapping("category ambiguous or not observed")
            return next(iter(labels))
    return transform


def _kmong_search_keywords(values: list[Any]) -> list[str]:
    raw = values[0] if values else None
    if not isinstance(raw, list):
        raise UnresolvedMapping("search keywords unavailable")
    try:
        _kmong_category_chain(raw)
    except UnresolvedMapping:
        # Existing linked lessons may have ordinary tags only. The independent
        # full form separately blocks unresolved category fields.
        return raw
    return raw[3:]


def _normalized_text(values: list[Any]) -> str:
    """Join explicit string facts without inventing or expanding their meaning."""
    parts: list[str] = []
    for value in values:
        candidates = value if isinstance(value, list) else [value]
        parts.extend(
            candidate.strip().casefold()
            for candidate in candidates
            if isinstance(candidate, str) and candidate.strip()
        )
    if not parts:
        raise UnresolvedMapping("no explicit classification text")
    return " ".join(parts)


def _unique_keyword_match(
    values: list[Any], aliases: dict[str, tuple[str, ...]]
) -> str:
    text = _normalized_text(values)
    matched = {
        label
        for label, words in aliases.items()
        if any(word.casefold() in text for word in words)
    }
    if len(matched) != 1:
        raise UnresolvedMapping(
            "keyword evidence is absent or matches multiple choices"
        )
    return next(iter(matched))


def _mule_category(values: list[Any]) -> str:
    aliases = {
        "베이스레슨": ("베이스", "bass"),
        "드럼레슨": ("드럼", "drum", "타악"),
        "이론/작편곡": ("작곡", "편곡", "화성학", "음악이론", "작편곡"),
        "보컬레슨": ("보컬", "노래", "발성", "vocal"),
        "음향/믹싱/미디": ("음향", "믹싱", "미디", "레코딩", "daw"),
        "건반/피아노": ("피아노", "건반", "keyboard"),
        "기타레슨": ("기타", "일렉기타", "통기타", "guitar"),
        "교환레슨": ("교환레슨", "레슨교환"),
    }
    # The native 'other' choice is observed, not an inferred fallback.
    # Honor only an explicit exact choice and reject conflicting evidence.
    explicit_other = any(
        isinstance(candidate, str) and candidate.strip() == "그외"
        for value in values
        for candidate in (value if isinstance(value, list) else [value])
    )
    if explicit_other:
        text = _normalized_text(values)
        if any(word.casefold() in text for words in aliases.values() for word in words):
            raise UnresolvedMapping("explicit other category conflicts with another choice")
        return "그외"
    return _unique_keyword_match(values, aliases)


def _prompie_category(values: list[Any]) -> str:
    return _unique_keyword_match(
        values,
        {
            "외국어": ("외국어", "영어", "중국어", "일본어", "한국어", "회화"),
            "스포츠·댄스": ("스포츠", "운동", "댄스", "춤", "요가", "필라테스"),
            "음악": ("음악", "피아노", "보컬", "기타", "드럼", "작곡", "악기", "랩", "베이스", "타악", "편곡", "화성학", "건반", "음향", "믹싱", "미디", "레코딩", "노래", "발성"),
            "예술·요리": ("미술", "그림", "공예", "요리", "베이킹", "사진"),
            "실무교육": ("프로그래밍", "코딩", "개발", "엑셀", "실무", "디자인툴"),
            "교과목": ("수학", "국어", "과학", "사회", "물리", "화학", "교과"),
        },
    )


_PROMPIE_PURPOSE_PHRASES = (
    "취미",
    "입시",
    "자격증",
    "취업",
    "이직",
    "실력 향상",
    "실력향상",
    "대회",
    "공연",
)


def _prompie_purpose(values: list[Any]) -> str:
    packages, *source_values = values
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("purpose requires one selected package")
    explicit = (packages[0].get("participants") or {}).get("purposes")
    if explicit is not None:
        if not isinstance(explicit, list) or len(explicit) != 1 or explicit[0] not in _PROMPIE_PURPOSE_PHRASES:
            raise UnresolvedMapping("one supported explicit learner purpose is required")
        return explicit[0]
    text = _normalized_text(source_values)
    matches = [phrase for phrase in _PROMPIE_PURPOSE_PHRASES if phrase in text]
    if len(matches) != 1:
        raise UnresolvedMapping("purpose must be explicit and singular")
    return matches[0]


def _prompie_level(values: list[Any]) -> str:
    packages, *source_values = values
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("level requires one selected package")
    explicit = (packages[0].get("participants") or {}).get("levels")
    if explicit is not None:
        if not isinstance(explicit, list) or len(explicit) != 1 or explicit[0] not in ("초급", "중급", "고급"):
            raise UnresolvedMapping("one supported explicit learner level is required")
        return explicit[0]
    text = _normalized_text(source_values)
    groups = {
        "초급": ("초급", "입문", "초보", "기초"),
        "중급": ("중급",),
        "고급": ("고급", "전문가", "상급"),
    }
    matches = [
        label for label, words in groups.items() if any(word in text for word in words)
    ]
    if len(matches) != 1:
        raise UnresolvedMapping("learner level must be explicit and singular")
    return matches[0]


def _one_package(values: list[Any]) -> dict[str, Any]:
    packages = values[0]
    if (
        not isinstance(packages, list)
        or len(packages) != 1
        or not isinstance(packages[0], dict)
    ):
        raise UnresolvedMapping("exactly one selected package is required")
    return packages[0]


def _hiphople_price(values: list[Any]) -> str:
    package = _one_package(values)
    pricing = package.get("pricing")
    if not isinstance(pricing, dict):
        raise UnresolvedMapping("pricing facts are absent")
    amount = pricing.get("amount")
    unit = pricing.get("price_time_unit")
    if (
        isinstance(amount, bool)
        or not isinstance(amount, int)
        or unit not in {"TOTAL", "PER_CLASS", "PER_HOUR"}
    ):
        raise UnresolvedMapping("confirmed amount and billing unit are required")
    unit_label = {"TOTAL": "총액", "PER_CLASS": "회당", "PER_HOUR": "시간당"}[unit]
    parts = [f"{unit_label} {amount:,}원"]
    minutes, count = pricing.get("minutes_per_class"), pricing.get("class_count")
    if minutes is not None:
        if isinstance(minutes, bool) or not isinstance(minutes, int) or minutes < 1:
            raise TransformError("class duration must be a positive integer")
        parts.append(f"회당 {minutes}분")
    if count is not None:
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise TransformError("class count must be a positive integer")
        parts.append(f"총 {count}회")
    if pricing.get("tax_included") is True:
        parts.append("부가세 포함")
    elif pricing.get("tax_included") is False:
        parts.append("부가세 별도")
    return " · ".join(parts)


def _hiphople_price_field(values: list[Any]) -> str:
    packages=values[0]
    if isinstance(packages,list) and len(packages)>1:
        names=[p.get("title") for p in packages if isinstance(p,dict)]
        if len(names)!=len(packages) or any(not isinstance(n,str) or not n.strip() for n in names) or len(set(names))!=len(names):
            raise UnresolvedMapping("distinct priced packages must be explicit")
        for package in packages:_hiphople_price([[package]])
        # The board uses a free-text price field; actual displayed examples
        # include "see body". All exact amounts are rendered in the body.
        return "본문"
    return _hiphople_price(values)


def _prompie_composition(values: list[Any], *, details: bool) -> str:
    packages, lesson_description = values
    if (
        not isinstance(packages, list)
        or len(packages) != 1
        or not isinstance(packages[0], dict)
    ):
        raise UnresolvedMapping("exactly one selected package is required")
    package = packages[0]
    rendered: list[str] = []

    def add(label: str, value: Any) -> None:
        if isinstance(value, str) and value.strip():
            rendered.append(f"{label}: {value.strip()}")

    if not details:
        add("레슨 소개", lesson_description)
    add("패키지 소개", package.get("description"))
    curriculum = package.get("curriculum")
    if isinstance(curriculum, dict):
        curriculum_lines = []
        from app.services.lesson.curriculum import nested_classes,curriculum_text_rows
        for key in ("items", "stages", "classes"):
            rows = [text for _,text in curriculum_text_rows(curriculum)] if nested_classes(curriculum) and key=="items" else ([] if nested_classes(curriculum) else curriculum.get(key, []))
            if isinstance(rows, list):
                for row in rows:
                    if isinstance(row, str) and row.strip():
                        curriculum_lines.append(row.strip())
                    elif isinstance(row, dict):
                        parts = [row.get(k) for k in ("title", "description")]
                        line = " · ".join(
                            v.strip() for v in parts if isinstance(v, str) and v.strip()
                        )
                        if line:
                            curriculum_lines.append(line)
        if curriculum_lines:
            rendered.append("커리큘럼: " + " / ".join(curriculum_lines))
    participants = package.get("participants")
    if isinstance(participants, dict):
        add("수강 대상", participants.get("description"))
    if details:
        schedules = package.get("schedule")
        if isinstance(schedules, list):
            for row in schedules:
                if not isinstance(row, dict):
                    continue
                days = dict(zip(("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"), "월화수목금토일", strict=True))
                lines = [
                    f"{days[slot['day']]} {slot['start']}~{slot['end']}"
                    for slot in row.get("available_times", [])
                    if isinstance(slot, dict) and slot.get("day") in days
                    and isinstance(slot.get("start"), str) and isinstance(slot.get("end"), str)
                ]
                line = " / ".join(lines)
                location = row.get("location")
                if isinstance(location, dict):
                    mode = location.get("mode")
                    if mode == "ONLINE":
                        place = location.get("online_meeting_place")
                        if isinstance(place, str) and place.strip():
                            line = (
                                f"{line} · 온라인 {place.strip()}"
                                if line
                                else f"온라인 {place.strip()}"
                            )
                    elif (
                        mode == "IN_PERSON"
                        and location.get("address_visibility") == "REGION_ONLY"
                    ):
                        region = location.get("region")
                        if isinstance(region, str) and region.strip():
                            line = (
                                f"{line} · 대면 {region.strip()}"
                                if line
                                else f"대면 {region.strip()}"
                            )
                if line:
                    rendered.append("일정: " + line)
        pricing = package.get("pricing")
        if isinstance(pricing, dict) and "amount" in pricing:
            rendered.append("가격: " + _hiphople_price([packages]))
        preparations = package.get("preparations")
        if isinstance(preparations, list):
            values = [
                value.strip()
                for value in preparations
                if isinstance(value, str) and value.strip()
            ]
            if values:
                rendered.append("준비물: " + " / ".join(values))
    if not rendered:
        raise UnresolvedMapping("no explicit lesson facts to compose")
    result = "\n".join(rendered)
    if len(result) > 10000:
        raise UnresolvedMapping(
            "composed lesson text exceeds the confirmed 10000 character limit"
        )
    return result


def _board_lesson_sections(values: list[Any]) -> list[str]:
    """Render only known public lesson facts in reader-oriented order."""
    description, packages = values[:2]
    summary=values[2] if len(values)>2 else None
    faq=values[3] if len(values)>3 else None
    notice=values[4] if len(values)>4 else None
    if not isinstance(description,str) or not description.strip():
        raise UnresolvedMapping("lesson description is absent")
    sections=[description.strip()]
    subject=values[5] if len(values)>5 else None
    if isinstance(subject,str) and subject.strip():
        sections.append("레슨 분야: "+subject.strip())
    if isinstance(summary,str) and summary.strip() and not summary.startswith(("Board fields: ","Prompie fields: ")) and summary.strip()!=description.strip():
        sections.append(summary.strip())
    for index,package in enumerate(packages or [],1):
        if not isinstance(package,dict):raise TransformError("invalid package")
        lines=[]
        name=package.get("title")
        if isinstance(name,str) and name.strip():lines.append(f"[{index}] {name.strip()}")
        elif len(packages or [])>1:raise UnresolvedMapping("multiple packages need distinct titles")
        intro=package.get("description")
        if isinstance(intro,str) and intro.strip() and intro.strip()!=description.strip():lines.append(intro.strip())
        people=package.get("participants") or {}
        if isinstance(people.get("description"),str) and people["description"].strip():lines.append("수강 대상: "+people["description"].strip())
        for key,label in (("purposes","수강 목적"),("levels","수강 수준")):
            v=people.get(key)
            if isinstance(v,list) and v and all(isinstance(x,str) for x in v):
                lines.append(label+": "+", ".join(v))
        lo,hi=people.get("min"),people.get("max")
        if type(lo) is int and type(hi) is int:
            lines.append("인원: "+(f"{lo}명" if lo==hi else f"{lo}~{hi}명"))
        curriculum=package.get("curriculum") or {}
        from app.services.lesson.curriculum import flattened_items
        items=flattened_items(curriculum) or []
        if items:
            entries=[]
            for row in items:
                if isinstance(row,dict):
                    text=" - ".join(v.strip() for v in (row.get("title"),row.get("description")) if isinstance(v,str) and v.strip())
                    if text:entries.append(text)
            if entries:lines.append("커리큘럼:\n"+"\n".join(f"{i}. {v}" for i,v in enumerate(entries,1)))
        for schedule in package.get("schedule") or []:
            if not isinstance(schedule,dict):continue
            loc=schedule.get("location") or {}
            location=[]
            if loc.get("mode")=="ONLINE":
                location=["온라인"]
                if isinstance(loc.get("online_meeting_place"),str) and "http" not in loc["online_meeting_place"].lower():
                    location.append(loc["online_meeting_place"])
            elif loc.get("mode")=="IN_PERSON":
                location=["대면"]
                if loc.get("address_visibility") in ("REGION_ONLY","FULL_ADDRESS") and isinstance(loc.get("region"),str):
                    location.append(loc["region"])  # never reveal an exact address
            times=[" ".join(str(slot.get(k,"")) for k in ("day","start","end")) for slot in schedule.get("available_times",[]) if isinstance(slot,dict)]
            if location or times:lines.append("일정/장소: "+" / ".join(location+times))
        if isinstance(package.get("pricing"),dict) and "amount" in package["pricing"]:
            lines.append("요금: "+_hiphople_price([[package]]))
        for key,label in (("classroom_included","강의실 제공"),("materials_included","준비물 제공")):
            flag=(package.get("pricing") or {}).get(key)
            if type(flag) is bool:
                lines.append(label+": "+("포함" if flag else "미포함"))
        prep=package.get("preparations") or []
        if prep and all(isinstance(v,str) for v in prep):
            lines.append("준비물: "+" / ".join(prep))
        if lines:sections.append("\n".join(lines))
    if isinstance(faq,list) and faq:
        entries=[f"Q. {v['question']}\nA. {v['answer']}" for v in faq if isinstance(v,dict) and isinstance(v.get("question"),str) and isinstance(v.get("answer"),str)]
        if entries:sections.append("자주 묻는 질문\n"+"\n".join(entries))
    if isinstance(notice,str) and notice.strip():sections.append("안내: "+notice.strip())
    return sections


def _hiphopplaya_body(values: list[Any]) -> str:
    description, packages=values[:2]
    summary=values[2] if len(values)>2 else None
    if isinstance(summary,str) and summary.startswith("Board fields: ") and not packages and not any(values[3:]):
        import hashlib
        from app.services.lesson.playa_html import safe_playa_html
        try: fields=json.loads(summary.removeprefix("Board fields: "))
        except (ValueError,TypeError): fields={}
        if isinstance(description,str) and isinstance(fields,dict) and fields.get("description_sha256")==hashlib.sha256(description.encode("utf-8")).hexdigest():
            rich=fields.get("HIPHOPPLAYA-P05-F03")
            if isinstance(rich,str) and safe_playa_html(rich):return rich
    from html import escape
    return "".join("<p>"+escape(section).replace("\n","<br>")+"</p>" for section in _board_lesson_sections(values))


def _mule_body(values: list[Any]) -> str:
    """Plain-text draft for the native contenteditable field, not a write plan."""
    return "\n\n".join(_board_lesson_sections(values))


def _hiphople_body(values: list[Any]) -> str:
    description,packages=values[:2]
    summary=values[2] if len(values)>2 else None
    if isinstance(description,str) and isinstance(summary,str) and summary.startswith("Board fields: ") and not any(values[3:]):
        import hashlib
        try: facts=json.loads(summary.removeprefix("Board fields: "))
        except (ValueError,TypeError): facts={}
        if isinstance(facts,dict) and facts.get("description_sha256")==hashlib.sha256(description.encode("utf-8")).hexdigest():
            if not packages:return description
            if len(packages)==1 and isinstance(packages[0],dict) and set(packages[0])=={"pricing"}:
                if _hiphople_price([packages])==facts.get("HIPHOPLE-P05.2-F02"):return description
                raise UnresolvedMapping("review imported body before changing price")
    return "\n\n".join(_board_lesson_sections(values))


def _prompie_single_duration(values: list[Any]) -> str:
    package = _one_package(values)
    duration = (package.get("pricing") or {}).get("minutes_per_class")
    if type(duration) is not int or duration not in {15,30,45,60,90,120,150,180,240,300}:
        raise UnresolvedMapping("duration must match a verified option")
    return f"{duration}분"


def _prompie_single_price(values: list[Any]) -> str:
    package = _one_package(values)
    price = package.get("pricing") or {}
    amount, unit = price.get("amount"), price.get("price_time_unit")
    # Prompie's curriculum form exposes the per-class amount, not a VAT
    # selection. Use the saved amount without adding or deducting VAT. In a
    # verified private lesson, per-person and per-group prices are identical.
    # Neither missing fact should block this mapping or be fabricated on import.
    if type(amount) is not int or amount < 0:
        raise UnresolvedMapping("explicit non-negative amount required")
    if ("price_group_scope" in price
            and price["price_group_scope"] not in ("PER_PERSON", "PER_GROUP")):
        raise TransformError("invalid price group scope")
    if "tax_included" in price and type(price["tax_included"]) is not bool:
        raise TransformError("invalid VAT indicator")
    if unit == "TOTAL":
        count = price.get("class_count")
        if type(count) is not int or count < 1 or amount % count:
            raise UnresolvedMapping("total cannot be divided into exact per-class price")
        amount //= count
    elif unit == "PER_HOUR":
        minutes = price.get("minutes_per_class")
        if type(minutes) is not int or minutes < 1 or amount * minutes % 60:
            raise UnresolvedMapping("hourly price cannot be converted exactly")
        amount = amount * minutes // 60
    elif unit != "PER_CLASS":
        raise UnresolvedMapping("price unit unavailable")
    if len(str(amount)) > 10:
        raise UnresolvedMapping("per-class price exceeds validated field size")
    return str(amount)


def _prompie_stage_rows(values: list[Any], *, title: bool) -> list[str]:
    package=_one_package(values)
    curriculum=package.get("curriculum") or {}; groups=curriculum.get("stages");items=curriculum.get("items")
    from app.services.lesson.curriculum import nested_classes,stage_rows
    if nested_classes(curriculum):
        stages=list(stage_rows(curriculum))
        if not 1<=len(stages)<=10:raise UnresolvedMapping("1 to 10 stages required")
        output=[]
        for _,_,name,description in stages:
            value=name if title else description
            if not isinstance(value,str) or not value.strip() or len(value)>(50 if title else 1000):
                raise UnresolvedMapping("stage title or description unavailable")
            output.append(value)
        return output

    # The editor permits a flat ordered curriculum. Each explicit item can
    # become one stage without inventing a title, content or membership.
    if not groups and not curriculum.get("classes") and isinstance(items, list):
        groups = [{"title": item.get("title"), "item_indices": [i]}
                  for i, item in enumerate(items) if isinstance(item, dict)]
        if len(groups) != len(items):
            raise UnresolvedMapping("curriculum item invalid")
    if not isinstance(groups,list) or not 1<=len(groups)<=10 or not isinstance(items,list):
        raise UnresolvedMapping("explicit curriculum stages required")
    rows=[]
    for group in groups:
        inds=group.get("item_indices") if isinstance(group,dict) else None
        if not isinstance(inds,list) or not inds or any(type(i) is not int or not 0<=i<len(items) for i in inds):
            raise UnresolvedMapping("stage membership unverified")
        if title:
            value=group.get("title")
            if not isinstance(value,str) or not value.strip() or len(value)>50:raise UnresolvedMapping("stage title unavailable")
        else:
            descriptions=[items[i].get("description") if isinstance(items[i],dict) else None for i in inds]
            if any(not isinstance(d,str) or not d.strip() for d in descriptions):raise UnresolvedMapping("stage description missing")
            value="\n".join(descriptions)
            if len(value)>1000:raise UnresolvedMapping("stage description too long")
        rows.append(value)
    return rows


def _prompie_intro(values: list[Any]) -> str:
    return _prompie_composition(values, details=False)


def _prompie_without_empty_arrays(value: Any) -> Any:
    """UI save omits empty optional arrays; never conflate null/false/zero with absent."""
    if isinstance(value, dict):
        return {k: _prompie_without_empty_arrays(v) for k, v in value.items() if v != []}
    if isinstance(value, list):
        return [_prompie_without_empty_arrays(v) for v in value]
    return value


def _prompie_body_facts(package: Json, *, independent_price: bool = False) -> Json:
    omitted = {"title", "platform_options"}
    if independent_price:
        omitted.add("pricing")
    result = {k: v for k, v in package.items() if k not in omitted}
    participants = {k: v for k, v in (result.get("participants") or {}).items()
                    if k not in ("purposes", "levels")}
    if participants:
        result["participants"] = participants
    else:
        result.pop("participants", None)
    return _prompie_without_empty_arrays(result)


def _prompie_preserved_fields(request: ConversionRequest, previous: Json) -> Json:
    """Use only same-target, independently pinned applied facts, and only when
    their typed common-lesson dependencies still match the original projection.
    No inference of unknown tax, group size, venue or class count is performed.
    """
    from app.adapters.browser.prompie_lesson import ID_RE
    from app.services.import_projection import project_prompie_form

    if not request.target_url or not ID_RE.fullmatch(request.target_url):
        return {}
    if (request.applied or {}).get("url") != request.target_url:
        return {}
    source = project_prompie_form(previous)
    current = (request.latest or {}).get("lesson", {})
    current_source = (current.get("platform_source") or {}).get("prompie")
    if source is None or not isinstance(current_source, dict):
        return {}
    original = source.content["lesson"]
    packages = current.get("packages", [])
    if len(packages) != 1:
        return {}
    a = _prompie_without_empty_arrays(packages[0])
    b = _prompie_without_empty_arrays(original["packages"][0])
    a_people, b_people = a.get("participants", {}), b.get("participants", {})
    a_price, b_price = a.get("pricing", {}), b.get("pricing", {})
    same_people = all(a_people.get(k) == b_people.get(k) for k in ("min", "max"))
    # Explicit null is semantically different from an absent count/size.
    same_people = same_people and all((k in a_people) == (k in b_people) for k in ("min", "max"))
    checks = {
        "F02": a_people.get("purposes") == b_people.get("purposes"),
        "F03": a_people.get("levels") == b_people.get("levels"),
        "F04": a.get("schedule") == b.get("schedule"),
        "F05": {k: a_price[k] for k in ("class_count",) if k in a_price}
               == {k: b_price[k] for k in ("class_count",) if k in b_price},
        "F06": same_people,
        "F08": same_people and bool(b_price) and
               {k: v for k, v in a_price.items() if k != "class_count"}
               == {k: v for k, v in b_price.items() if k != "class_count"},
        # Only this exact linked UPDATE can preserve the observed opaque text
        # independently of the native fee/time controls. General form preview
        # and CREATE still require review when a composed body becomes stale.
        "F10": current.get("description") == original.get("description")
               and _prompie_body_facts(a, independent_price=True)
                   == _prompie_body_facts(b, independent_price=True),
    }
    return {"PROMPIE-P18-" + k: previous["PROMPIE-P18-" + k] for k, unchanged in checks.items()
            if unchanged and isinstance(previous.get("PROMPIE-P18-" + k), str)
            and current_source.get("PROMPIE-P18-" + k) == previous["PROMPIE-P18-" + k]}


def _prompie_details(values: list[Any]) -> str:
    packages, description = values[:2]
    summary = values[2] if len(values)>2 else None
    observed = values[3] if len(values)>3 else None
    if isinstance(observed,dict) or (isinstance(summary,str) and summary.startswith("Prompie fields: ")):
        from app.services.import_projection import project_prompie_form
        try:
            raw=observed if isinstance(observed,dict) else json.loads(summary.removeprefix("Prompie fields: "))
            source=project_prompie_form(raw)
        except (ValueError,TypeError):
            source=None
        if source is not None and isinstance(packages,list) and len(packages)==1:
            previous=source.content["lesson"]["packages"][0]
            current=packages[0]
            if isinstance(current,dict) and current.get("description")==previous.get("description"):
                # A source body already contains the rendered lesson sections.
                # Reuse it only while the body-relevant facts remain unchanged.
                if _prompie_body_facts(current) == _prompie_body_facts(previous) and description == source.content["lesson"]["description"]:
                    return previous["description"]
                raise UnresolvedMapping("imported description must be reviewed after changing package facts")
    return _prompie_composition([packages,description], details=True)


def _kmong_package_setting(values: list[Any]) -> bool:
    packages = values[0]
    if not isinstance(packages, list) or len(packages) not in {1, 3}:
        raise UnresolvedMapping("Kmong requires one or three packages")
    return len(packages) == 3


def _request_material_assignment(values: list[Any]) -> Any:
    raise UnresolvedMapping("material assignment requires the request material list")


def _single_package_title(values: list[Any]) -> str:
    package_titles, lesson_title = values
    titles = [
        title for title in package_titles if isinstance(title, str) and title.strip()
    ]
    if titles:
        if len(set(titles)) != 1:
            raise UnresolvedMapping("multiple distinct package titles")
        return titles[0]
    if isinstance(lesson_title, str) and lesson_title.strip():
        return lesson_title
    raise UnresolvedMapping("title source is absent")


def _class_count_text(values: list[Any]) -> str:
    counts = values[0]
    if not isinstance(counts, list) or len(counts) != 1:
        raise UnresolvedMapping("exactly one selected package is required")
    count = counts[0]
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise UnresolvedMapping("explicit positive class count is required")
    return f"총 {count}회"


def _participant_category(values: list[Any]) -> str:
    packages = values[0]
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("one selected package is required")
    participants = packages[0]
    if not isinstance(participants, dict):
        raise UnresolvedMapping("participant range is absent")
    minimum, maximum = participants.get("min"), participants.get("max")
    if minimum == 1 and maximum == 1:
        return "private"
    if minimum == 2 and maximum == 4:
        return "small_group"
    raise UnresolvedMapping(
        "participant range does not exactly match an observed option"
    )


def _public_location_text(values: list[Any]) -> str:
    packages = values[0]
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("one selected package is required")
    package = packages[0]
    schedules = package.get("schedule") if isinstance(package, dict) else None
    if not isinstance(schedules, list) or not schedules:
        raise UnresolvedMapping("schedule location is absent")
    locations = [
        row.get("location")
        for row in schedules
        if isinstance(row, dict) and isinstance(row.get("location"), dict)
    ]
    # Schedule permits independent time-only rows. They supply no location
    # evidence, but do not invalidate the explicitly entered location rows.
    if not locations:
        raise UnresolvedMapping("schedule location is absent")
    if any(not isinstance(row, dict) or ("location" in row and not isinstance(row["location"], dict))
           for row in schedules):
        raise UnresolvedMapping("schedule location is incomplete")
    mode_values = {location.get("mode") for location in locations}
    if len(mode_values) != 1:
        raise UnresolvedMapping("schedule rows use different location modes")
    mode = next(iter(mode_values))
    if mode == "ONLINE":
        places = {location.get("online_meeting_place") for location in locations}
        if len(places) != 1:
            raise UnresolvedMapping("public online meeting place is unclear")
        place = next(iter(places))
        if not isinstance(place, str) or not place.strip() or "http" in place.lower():
            raise UnresolvedMapping("public online meeting place is not explicit")
        return f"온라인 · {place.strip()}"
    if mode == "IN_PERSON":
        if any(
            location.get("address_visibility") != "REGION_ONLY"
            for location in locations
        ):
            raise UnresolvedMapping("public region-only address permission is required")
        regions = {location.get("region") for location in locations}
        if len(regions) != 1:
            raise UnresolvedMapping("schedule rows use different regions")
        region = next(iter(regions))
        if not isinstance(region, str) or not region.strip():
            raise UnresolvedMapping("public region is absent")
        return f"대면 · {region.strip()}"
    raise UnresolvedMapping("location mode is not observed")


def _extract_public_link(role: str) -> Callable[[list[Any]], str]:
    accepted_hosts = {
        "facebook": {"facebook.com", "fb.com"},
        "x": {"x.com", "twitter.com"},
        "instagram": {"instagram.com"},
        "blog": {"blog.naver.com", "tistory.com", "blogspot.com"},
        "kakaostory": {"story.kakao.com"},
    }
    url_pattern = re.compile(r"https://[^\s<>\"']+")

    def transform(values: list[Any]) -> str:
        # Typed public links take precedence over legacy profile description.
        from app.services.operations.safety import is_safe_business_url
        if len(values) > 1 and values[1] is not None:
            rows=values[1]
            if not isinstance(rows,list):
                raise TransformError("invalid public links")
            links=[row.get("url") for row in rows if isinstance(row,dict) and row.get("kind")==role.upper()]
            if not links:
                return _MISSING
            if len(links)!=1 or not isinstance(links[0],str) or not links[0].startswith("https://") or not is_safe_business_url(links[0]):
                raise UnresolvedMapping("unsafe or ambiguous typed public link")
            host=(urlsplit(links[0]).hostname or "").lower()
            if role!="homepage" and not any(host==domain or host.endswith("."+domain) for domain in accepted_hosts[role]):
                raise UnresolvedMapping("public link host does not match its type")
            return links[0]
        texts = [value for value in values if isinstance(value, str)]
        matches: set[str] = set()
        for text in texts:
            for match in url_pattern.finditer(text):
                url = match.group(0).rstrip(".,;:)")
                parsed = urlsplit(url)
                host = (parsed.hostname or "").lower()
                if not host or parsed.username or parsed.password:
                    continue
                if role == "homepage":
                    context = text[max(0, match.start() - 24) : match.start()].lower()
                    accepted = any(
                        label in context
                        for label in ("홈페이지", "웹사이트", "website")
                    )
                else:
                    accepted = any(
                        host == domain or host.endswith("." + domain)
                        for domain in accepted_hosts[role]
                    )
                if accepted:
                    matches.add(url)
        if not matches:
            return _MISSING
        if len(matches) != 1:
            raise UnresolvedMapping(
                "exactly one explicit public link for the role is required"
            )
        url = next(iter(matches))
        from app.services.operations.safety import is_safe_business_url
        if not is_safe_business_url(url):
            raise UnresolvedMapping("unsafe public link")
        return url

    return transform


def _soomgo_faq(index: int):
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    def transform(values):
        rows = values[0]
        if not isinstance(rows, list):
            return _MISSING
        matches = [row.get("answer") for row in rows if isinstance(row, dict)
                   and row.get("question") == FAQ_QUESTIONS[index-1]]
        if len(matches)>1:
            raise UnresolvedMapping("duplicate FAQ question")
        return matches[0] if matches else _MISSING
    return transform


def _soomgo_education(part: str):
    """Only an explicitly labeled single education record can be projected."""
    def transform(values):
        records = values[0]
        if not isinstance(records, list):
            return _MISSING
        rows = [r for r in records if isinstance(r, dict) and r.get("type") == "학력"]
        if not rows:
            return _MISSING
        if len(rows) != 1:
            raise UnresolvedMapping("multiple education records require selection")
        desc = rows[0].get("description", "")
        if not isinstance(desc, str):
            raise TransformError("invalid education description")
        prefix = {"school": "학교: ", "major": "전공: "}[part]
        matches = [line[len(prefix):].strip() for line in desc.splitlines()
                   if line.startswith(prefix) and line[len(prefix):].strip()]
        if len(matches) > 1:
            raise UnresolvedMapping("ambiguous education field")
        return matches[0] if matches else _MISSING
    return transform


def _kmong_questions(values: list[Any]) -> Any:
    summary = values[0]
    if not isinstance(summary, str) or not any(
        line.startswith("작업 전 질문: ") for line in summary.splitlines()
    ):
        return _MISSING
    return _kmong_summary_items(values, "작업 전 질문")


def _kmong_question_types(values: list[Any]) -> Any:
    questions = _kmong_questions(values)
    if questions is _MISSING:
        return _MISSING
    return [_kmong_summary_scalar(values, "작업 전 질문 답변 유형")] * len(questions)


def _kmong_unused_input(locator: str, request: ConversionRequest | FormConversionInput) -> bool:
    """Skip known inactive Kmong edit controls. Unknown Reference inputs still HOLD."""
    latest = request.latest or {}
    lesson = latest.get("lesson", {})
    if locator == 'css=#CURRICULUM input[type="file"]':
        return not any(
            re.fullmatch(r"/latest/lesson/packages/\d+/curriculum(?:/.*)?", target)
            for material in request.materials
            for target in material.get("targets", [])
        )
    if '//*[@id="TIMETABLE"]' in locator:
        return not _resolve_path_values(latest, "/lesson/packages[]/schedule[]/available_times[]")
    if locator == "css=#mandatory-field-{index}":
        return True  # Leave question requiredness at the platform default.
    if 'starts-with(normalize-space(.),"준비물 제공 포함")' in locator:
        return not any(
            "materials_included" in package.get("pricing", {}) or "준비물 제공" in package.get("pricing", {}).get("note", "")
            for package in lesson.get("packages", [])
        )
    return locator.startswith('xpath=(//section[@id="price"]') and any(
        f'starts-with(normalize-space(.),"{label}")' in locator
        and not any(label in package.get("pricing", {}).get("note", "")
                    for package in lesson.get("packages", []))
        for label in (
            "빠른 작업", "추가 수정", "레슨 시간 추가", "레슨 횟수 추가",
            "준비물 제공 비용 추가", "강의실 제공 추가",
        )
    )


def _kmong_common_location_value(facts: Any, public: Any, field: str) -> Any:
    """Resolve literal common editor/public facts without inventing package links."""
    if isinstance(facts,dict):
        if field in {"offline","online"} and type(facts.get(field)) is bool:
            return True if facts[field] else _MISSING
        if field=="address" and facts.get("negotiable") is True:return _MISSING
        if field=="negotiable" and type(facts.get(field)) is bool:return facts[field]
        if field in {"region","detail","address"} and isinstance(facts.get(field),str) and facts[field].strip():return facts[field]
    if isinstance(public,list) and public:
        if public[0]=="오프라인":
            if field=="offline":return True
            if field=="online":return _MISSING
            if field=="negotiable" and "상세한 진행 장소는 협의를 통해 정해요" in public:return True
            if field=="address" and "상세한 진행 장소는 협의를 통해 정해요" in public:return _MISSING
            if "서울대" in public:
                if field=="detail":return "서울대"
                # Pinned Kmong district choice observed on the existing verified rap form.
                if field=="region":return "관악/동작"
        if public[0]=="온라인":
            if field=="online":return True
            if field=="offline":return _MISSING
    raise UnresolvedMapping("public location fields are insufficient")


def _kmong_location_value(values: list[Any], field: str) -> Any:
    locations = values[0] if values else []
    if not locations:
        common = values[2] if len(values)>2 else None
        public = values[3] if len(values)>3 else None
        if common or public:
            return _kmong_common_location_value(common, public, field)
        if len(values)>1 and isinstance(values[1],str):
            # Backwards compatible reader for the old import summary.
            import json
            prefix="공통 장소 정보: "
            matches=[line[len(prefix):] for line in values[1].splitlines() if line.startswith(prefix)]
            if len(matches)==1:
                try: common=json.loads(matches[0])
                except (ValueError,TypeError):common=None
            lines=[line[len("장소 공개 정보: "):] for line in values[1].splitlines() if line.startswith("장소 공개 정보: ")]
            if len(lines)==1:
                public=lines[0].split(" | ")
            return _kmong_common_location_value(common, public, field)
    if not locations or any(
        not isinstance(location, dict) or location.get("mode") not in {"IN_PERSON", "ONLINE"}
        for location in locations
    ):
        raise UnresolvedMapping("Kmong location mode is unconfirmed")
    by_mode = {mode: [location for location in locations if location["mode"] == mode]
               for mode in ("IN_PERSON", "ONLINE")}
    if any(group and any(location != group[0] for location in group) for group in by_mode.values()):
        raise UnresolvedMapping("Kmong shared location must match across packages for each mode")
    if field == "online":
        return True if by_mode["ONLINE"] else _MISSING
    if not by_mode["IN_PERSON"]:
        return _MISSING
    location = by_mode["IN_PERSON"][0]
    if field == "offline":
        return True
    if field == "negotiable":
        if not isinstance(location.get("negotiable"), bool):
            raise UnresolvedMapping("Kmong address negotiation is unspecified")
        return location["negotiable"]
    if field == "address":
        if location.get("negotiable") is True:
            return _MISSING
        address = location.get("address")
        if location.get("address_visibility") != "FULL_ADDRESS" or not address:
            raise UnresolvedMapping("Kmong needs a shareable street address")
        return address
    region = location.get("region", "")
    tokens = set(re.findall(r"[가-힣]+", region))
    from app.services.kmong_location_data import KMONG_REGION_DETAILS
    districts=[]
    if tokens & {"관악구", "동작구", "관악", "동작"}: districts.append("관악/동작")
    if tokens & {"강남구", "서초구", "강남", "서초"}: districts.append("강남/서초")
    if len(districts)>1: raise UnresolvedMapping("Ambiguous Kmong district")
    if field == "region":
        return districts[0] if districts else region
    if (not districts or districts==["관악/동작"]) and tokens & {"서울대입구", "서울대입구역", "서울대"}:
        return "서울대"
    # Only explicitly observed dependent options; no inferred geography.
    if len(districts)==1:
        parts=region.strip().split()
        if len(parts)>=2 and parts[-1] in KMONG_REGION_DETAILS[districts[0]]:
            return parts[-1]
    raise UnresolvedMapping("Kmong district option is unconfirmed")


def _kmong_timetable(values: list[Any], field: str) -> list[str]:
    packages = values[0] if values else None
    if not isinstance(packages, list):
        raise UnresolvedMapping("schedule packages missing")
    weekdays = dict(zip(("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"), "월화수목금토일", strict=True))
    schedules = []
    for package in packages:
        rows = []
        for schedule in package.get("schedule", []):
            for row in schedule.get("available_times", []):
                day, start, end = row.get("day"), row.get("start"), row.get("end")
                if day not in weekdays or not all(isinstance(x, str) and re.fullmatch(r"(?:[01][0-9]|2[0-3]):(?:00|30)", x) for x in (start, end)) or start >= end:
                    raise UnresolvedMapping("time must exactly match observed half-hour options")
                rows.append((weekdays[day], start, end))
        schedules.append(tuple(dict.fromkeys(rows)))
    if not schedules or not any(schedules):
        return []
    if len(set(schedules)) != 1:
        raise UnresolvedMapping("shared timetable cannot represent differing package schedules")
    index = {"day": 0, "start": 1, "end": 2}[field]
    return [row[index] for row in schedules[0]]


def _kmong_online_place(values: list[Any]) -> Any:
    locations = values[0] if values else []
    common = values[1] if len(values) > 1 else None
    if not locations:
        if isinstance(common, dict) and common.get("online") is True and type(common.get("offline")) is bool:
            return common.get("online_meeting_place", _MISSING)
        return _MISSING
    if not isinstance(locations, list) or any(not isinstance(loc, dict) for loc in locations):
        raise UnresolvedMapping("online place unconfirmed")
    online = [loc for loc in locations if loc.get("mode") == "ONLINE"]
    if not online:
        return _MISSING
    if len({loc.get("online_meeting_place", "") for loc in online}) != 1:
        raise UnresolvedMapping("online places must match the confirmed common control")
    value = online[0].get("online_meeting_place", "")
    if not isinstance(value, str):
        raise TransformError("invalid online place")
    return value.strip()


def _kmong_materials_included(values: list[Any]) -> Any:
    packages = values[1] if len(values) > 1 else None
    if not isinstance(packages, list) or not packages:
        return _MISSING
    flags = [p.get("pricing", {}).get("materials_included", _MISSING) for p in packages]
    if all(v is _MISSING for v in flags):
        return _MISSING
    if not all(type(v) is bool for v in flags):
        raise UnresolvedMapping("materials inclusion must be explicit for each package")
    return flags


DEFAULT_TRANSFORMS: dict[str, Callable[[list[Any]], Any]] = {
    "kmong_offline": lambda values: _kmong_location_value(values, "offline"),
    "kmong_negotiable": lambda values: _kmong_location_value(values, "negotiable"),
    "kmong_region": lambda values: _kmong_location_value(values, "region"),
    "kmong_region_detail": lambda values: _kmong_location_value(values, "detail"),
    "kmong_address": lambda values: _kmong_location_value(values, "address"),
    "kmong_cover_images": _request_material_assignment,
    "kmong_detail_images": _request_material_assignment,
    "kmong_videos": _request_material_assignment,
    "kmong_online": lambda values: _kmong_location_value(values, "online"),
    "kmong_online_place": _kmong_online_place,
    "kmong_materials_included": _kmong_materials_included,
    "kmong_questions": _kmong_questions,
    "kmong_question_types": _kmong_question_types,
    "copy": _copy,
    "join_lines": _join_lines,
    "kmong_preparation_lines": _kmong_preparation_lines,
    "kmong_timetable_day": lambda values: _kmong_timetable(values, "day"),
    "kmong_timetable_start": lambda values: _kmong_timetable(values, "start"),
    "kmong_timetable_end": lambda values: _kmong_timetable(values, "end"),
    "kmong_summary_type": _kmong_summary_type,
    "kmong_service_process": _kmong_service_process,
    "profile_summary": _profile_summary,
    "kmong_audience": _kmong_audience,
    "kmong_services": _kmong_services,
    "kmong_ready_items": _kmong_ready_items,
    "kmong_classroom_included": _kmong_classroom_included,
    "integer": _integer,
    "integer_list": _integer_list,
    "kmong_package_prices": _kmong_package_prices,
    "kmong_search_keywords": _kmong_search_keywords,
    "kmong_work_days": _kmong_work_days,
    "kmong_revision_counts": _kmong_revision_counts,
    "package_curriculum": _package_curriculum,
    "join_csv": _join_csv,
    "public_phone": _public_phone,
    "hiphopplaya_category": _hiphopplaya_category,
    "hiphopplaya_body": _hiphopplaya_body,
    "mule_body": _mule_body,
    "mule_homepage_url": _extract_public_link("homepage"),
    "hiphople_body": _hiphople_body,
    "prompie_single_duration": _prompie_single_duration,
    "prompie_single_price": _prompie_single_price,
    "prompie_stage_titles": lambda values: _prompie_stage_rows(values,title=True),
    "prompie_stage_descriptions": lambda values: _prompie_stage_rows(values,title=False),
    "hiphople_lesson_category": _hiphople_lesson_category,
    "public_visibility": _public_visibility,
    "kmong_category_1": _kmong_category_level(0),
    "kmong_category_2": _kmong_category_level(1),
    "kmong_category_3": _kmong_category_level(2),
    "mule_category": _mule_category,
    "prompie_category": _prompie_category,
    "prompie_purpose": _prompie_purpose,
    "prompie_level": _prompie_level,
    "hiphople_price": _hiphople_price,
    "hiphople_price_field": _hiphople_price_field,
    "prompie_intro": _prompie_intro,
    "prompie_details": _prompie_details,
    "kmong_package_setting": _kmong_package_setting,
    "first_lesson_image": _request_material_assignment,
    "ordered_lesson_files": _request_material_assignment,
    "single_package_title": _single_package_title,
    "class_count_text": _class_count_text,
    "participant_category": _participant_category,
    "public_location_text": _public_location_text,
    **{f"soomgo_faq_{i}": _soomgo_faq(i) for i in range(1,6)},
    "soomgo_profile_photos": _request_material_assignment,
    "soomgo_youtube_urls": _request_material_assignment,
    "soomgo_school": _soomgo_education("school"),
    "soomgo_major": _soomgo_education("major"),
    "soomgo_homepage_url": _extract_public_link("homepage"),
    "soomgo_facebook_url": _extract_public_link("facebook"),
    "soomgo_x_url": _extract_public_link("x"),
    "soomgo_instagram_url": _extract_public_link("instagram"),
    "soomgo_blog_url": _extract_public_link("blog"),
    "soomgo_kakaostory_url": _extract_public_link("kakaostory"),
}


@dataclass(frozen=True)
class Rule:
    field_id: str
    field_name: str
    executor: str
    lesson_paths: tuple[str, ...]
    binding: Json | None
    required: bool = True
    value_type: str = "string"
    constraints: tuple[Json, ...] = ()
    transform: str | None = None
    ai_task: Json | None = None
    repeated: bool = False


@dataclass(frozen=True)
class RuleSet:
    platform_key: str
    digest: str
    rules: tuple[Rule, ...]


def load_rule_set(
    raw: Json, transforms: dict[str, Callable] = DEFAULT_TRANSFORMS
) -> RuleSet:
    if not _RULES_SCHEMA.is_valid(raw):
        raise RuleFormatError("rule set does not match r03-conversion-rules/v0")
    rules, seen = [], set()
    for r in raw["rules"]:
        if r["field_id"] in seen:
            raise RuleFormatError("duplicate field_id")
        seen.add(r["field_id"])
        if r["executor"] == "CODE" and r.get("transform") not in transforms:
            raise RuleFormatError("CODE rule needs a registered transform")
        if r["executor"] == "AI" and not r.get("ai_task"):
            raise RuleFormatError("AI rule needs ai_task")
        for constraint in r.get("constraints", []):
            try:  # the contract shape lets a rule carry a Reference constraint verbatim
                CONTRACT.validate_component("DB_Reference_constraint", constraint)
            except ContractViolation as exc:
                raise RuleFormatError(
                    "constraint does not match DB_Reference_constraint"
                ) from exc
        rules.append(
            Rule(
                field_id=r["field_id"],
                field_name=r["field_name"],
                executor=r["executor"],
                lesson_paths=tuple(r["lesson_paths"]),
                binding=r["binding"],
                required=r.get("required", True),
                value_type=r.get("value_type", "string"),
                constraints=tuple(r.get("constraints", [])),
                transform=r.get("transform"),
                ai_task=r.get("ai_task"),
                repeated=r.get("repeated", False),
            )
        )
    return RuleSet(raw["platform_key"], "sha256:" + canonical_digest(raw), tuple(rules))


class StaticRules:
    def __init__(self, rule_sets: list[RuleSet]):
        self._by_key = {rs.platform_key: rs for rs in rule_sets}

    def get(self, platform_key: str | None) -> RuleSet | None:
        return self._by_key.get(platform_key) if platform_key else None


def _resolve(content: Json | None, pointer: str) -> Any:
    node: Any = content
    for raw in pointer[1:].split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and token in node:
            node = node[token]
        elif isinstance(node, list) and token.isdigit() and int(token) < len(node):
            node = node[int(token)]
        else:
            return None
    return node


def _resolve_path_values(content: Json | None, pointer: str) -> list[tuple[str, Any]]:
    """Resolve exact pointers and explicit `array[]` segments without losing row identity."""
    if not pointer.startswith("/"):
        return []
    tokens = pointer[1:].split("/")
    matches: list[tuple[str, Any]] = []

    def walk(node: Any, index: int, actual: list[str]) -> None:
        if index == len(tokens):
            matches.append(("/" + "/".join(actual), node))
            return
        token = tokens[index].replace("~1", "/").replace("~0", "~")
        if token.endswith("[]"):
            key = token[:-2]
            children = node.get(key) if isinstance(node, dict) else None
            if isinstance(children, list):
                for child_index, child in enumerate(children):
                    walk(child, index + 1, [*actual, key, str(child_index)])
            return
        if isinstance(node, dict) and token in node:
            walk(node[token], index + 1, [*actual, token])
        elif isinstance(node, list) and token.isdigit() and int(token) < len(node):
            walk(node[int(token)], index + 1, [*actual, token])

    walk(content, 0, [])
    return matches


def _aligned_package_values(content: Json | None, pointer: str) -> list[Any] | None:
    """Resolve one scalar field from every package without shifting around absent rows."""
    if not pointer.startswith("/lesson/packages[]/") or pointer.count("[]") != 1:
        return None
    lesson = content.get("lesson") if isinstance(content, dict) else None
    packages = lesson.get("packages") if isinstance(lesson, dict) else None
    if not isinstance(packages, list):
        return None
    tail = pointer.removeprefix("/lesson/packages[]/").split("/")
    values: list[Any] = []
    for package in packages:
        node: Any = package
        for raw in tail:
            token = raw.replace("~1", "/").replace("~0", "~")
            node = node.get(token) if isinstance(node, dict) else None
        values.append(node)
    return values


_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE = re.compile(r"01[016789]-?\d{3,4}-?\d{4}")
_TAG = re.compile(r"<[^>]+>")
_INSTRUCTION = re.compile(
    r"(이전|앞의)\s*지시|지시를\s*무시|ignore\s+(all\s+)?(previous|prior)\s+instructions|system\s+prompt",
    re.IGNORECASE,
)


class _Item:
    def __init__(self, rule: Rule):
        self.rule = rule
        self.value: Any = None
        self.status = "READY"
        self.produced_by = rule.executor
        self.sources: list[Json] = []
        self.constraint_results: list[Json] = []
        self.reason_codes: list[str] = []
        self.unresolved: list[Json] = []
        self.applied_diff = "NOT_APPLICABLE"
        self.applied_value: Any = _MISSING
        self.requires: list[Json] = []
        self.reference_value: Any = _MISSING
        self.form_page = rule.binding.get("page_url") if isinstance(rule.binding, dict) else None

    def block(self, status: str, code: str, owner: str = "USER", *, constraint: Json | None = None) -> None:
        self.status = status
        entry = {
            "target": self.rule.field_id,
            "field_name": self.rule.field_name,
            "reason_code": code,
            "owner": owner,
            "impact": "업무",
        }
        if code == "MISSING_FACT" and self.rule.lesson_paths:
            entry["lesson_path"] = "/latest" + self.rule.lesson_paths[0]
        if code in {"MAPPING_UNCONFIRMED", "FORMAT_INVALID", "NUMBER_OUT_OF_RANGE", "COUNT_EXCEEDED"}:
            if self.rule.field_id == "KMONG-P08.2-F07":
                entry["lesson_path"] = "/latest/lesson/platform_source/kmong/common_preparation"
            elif self.rule.field_id == "KMONG-P08.3.1-F10":
                entry["lesson_path"] = "/latest/lesson/packages[]/pricing/classroom_included"
            elif self.rule.transform in {"kmong_category_1", "kmong_category_2", "kmong_category_3"}:
                entry["lesson_path"] = "/latest/lesson/subject"
            elif self.rule.field_id.startswith("KMONG-P08.2.1-"):
                entry["lesson_path"] = "/latest/lesson/packages[]/schedule[]/location"
            elif len(self.rule.lesson_paths) == 1:
                entry["lesson_path"] = "/latest" + self.rule.lesson_paths[0]
        if code in ("LENGTH_TOO_SHORT", "LENGTH_EXCEEDED") and constraint and constraint.get("kind") == "string_length":
            spec = constraint.get("value", {})
            which = "min" if code == "LENGTH_TOO_SHORT" else "max"
            bound = spec.get(which)
            if type(bound) is int:
                entry["detail"] = f"{'최소' if which == 'min' else '최대'} {bound}자 조건에 맞춰 입력해 주세요."
            if len(self.rule.lesson_paths) == 1:
                entry["lesson_path"] = "/latest" + self.rule.lesson_paths[0]
            elif self.rule.field_id == "KMONG-P08.2-F07":
                entry["lesson_path"] = "/latest/lesson/platform_source/kmong/common_preparation"
            elif self.rule.field_id == "KMONG-P08.5-F03":
                entry["lesson_path"] = "/latest/lesson/packages[]/preparations"
        elif code == "NUMBER_OUT_OF_RANGE" and constraint and constraint.get("kind") == "number_limits":
            spec = constraint.get("value", {})
            bounds = [f"최소 {spec['min']}" for _ in [0] if type(spec.get("min")) in (int, float)] + [f"최대 {spec['max']}" for _ in [0] if type(spec.get("max")) in (int, float)]
            if type(spec.get("step")) in (int, float):
                step = spec["step"]
                base = spec.get("base", spec.get("min"))
                unit = {"minutes": "분", "days": "일", "KRW": "원"}.get(spec.get("unit"), "")
                if type(base) in (int, float):
                    bounds.append(f"{base}{unit}부터 {step}{unit} 단위")
                else:
                    bounds.append(f"{step}{unit} 단위")
            if bounds: entry["detail"] = " · ".join(bounds) + " 조건에 맞춰 입력해 주세요."
        elif code == "COUNT_EXCEEDED" and constraint and constraint.get("kind") == "array_count":
            spec = constraint.get("value", {})
            bounds = [f"{name} {spec[k]}개" for k,name in (("min","최소"),("max","최대")) if type(spec.get(k)) is int]
            if bounds: entry["detail"] = " · ".join(bounds) + " 조건에 맞춰 입력해 주세요."
        self.unresolved.append(entry)

    def to_json(self) -> Json:
        r = self.rule
        data = {
            "field_id": r.field_id,
            "field_name": r.field_name,
            "mode": r.executor,
            "executor": r.executor,
            "value": self.value,
            "value_type": r.value_type,
            "status": self.status,
            "produced_by": self.produced_by,
            "sources": self.sources,
            "constraint_results": self.constraint_results,
            "binding": r.binding,
            "requires": self.requires,
            "when_runtime_checks": [],
            "applied_diff": self.applied_diff,
        }
        if r.repeated:
            data["repeated"] = True
        if self.reason_codes:
            data["reason_codes"] = self.reason_codes
        if self.applied_value is not _MISSING:
            data["applied_value"] = self.applied_value
        return data


_KMONG_SUPPLEMENT_FIELDS = frozenset({
    "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04",
    "KMONG-P08.2-F02", "KMONG-P08.2-F06", "KMONG-P08.2-F07",
    "KMONG-P08.3.1-F05", "KMONG-P08.3.1-F06", "KMONG-P08.3.1-F10",
    "KMONG-P08.5-F01", "KMONG-P08.5-F02", "KMONG-P08.5-F03",
    "KMONG-P08.2.1-F02", "KMONG-P08.2.1-F03", "KMONG-P08.2.1-F04",
    "KMONG-P08.2.1-F05",
})


def _supplement_type(rule, value, latest):
    # Unlike implicit conversion, a submitted value must have exact type.
    kind = rule.value_type.removesuffix("[]")
    def scalar(v):
        return (type(v) is bool if kind == "boolean" else
                type(v) is int if kind == "integer" else
                isinstance(v, str) and bool(v.strip()) if kind == "string" else False)
    if rule.repeated or rule.value_type.endswith("[]"):
        if not isinstance(value, list) or not value or not all(scalar(x) for x in value):
            return False
        if rule.field_id.startswith("KMONG-P08.3.1-"):
            return len(value) == len(latest.get("lesson", {}).get("packages", []))
        return True
    return scalar(value)


class ConversionEngine:
    def __init__(
        self,
        rules,
        transforms: dict[str, Callable] = DEFAULT_TRANSFORMS,
    ):
        self._rules = rules
        self._transforms = transforms

    def convert_form(self, latest: Json, platform_id: int, *, snapshot, materials=(), supplement=None) -> ConversionResult:
        """Build the selected platform input form without operation, target URL or applied state.

        The caller resolves the authoritative Reference and material facts for the platform ID;
        they are pinned context rather than additional user decisions.
        """
        if (
            snapshot.platform_id != platform_id
            or self._rules.get(snapshot.homepage_url) is None
        ):
            return ConversionResult("FAILED", None, [], [], None,
                                    error={"code": "CONV_RULES_MISSING", "retryable": False})
        form = self._convert(FormConversionInput(latest, platform_id, snapshot, list(materials), supplement=supplement or {}))
        if snapshot.homepage_url == "https://kmong.com":
            from app.services.preparation.curriculum_images import curriculum_image_preview
            form = curriculum_image_preview(form, latest, materials, snapshot.reference)
        return form

    def convert_prompie_profile_form(self, latest: Json, platform_id: int, *, snapshot) -> ConversionResult:
        """Independent read-only diagnostic for shared profile/category fields.
        Never drives a curriculum write or selects/creates an offered service.
        """
        if snapshot.homepage_url != "https://prompie.com" or snapshot.platform_id != platform_id:
            return ConversionResult("FAILED", None, [], [], None,
                                    error={"code": "CONV_RULES_MISSING", "retryable": False})
        return self._convert(FormConversionInput(latest, platform_id, snapshot, profile_only=True))

    @staticmethod
    def _operation_pages(reference: Json, purpose: Purpose) -> set[str]:
        return {
            page.get("page_url")
            for page in reference.get("pages", [])
            if isinstance(page, dict) and isinstance(page.get("page_url"), str)
            and any(
                isinstance(action, dict) and action.get("type") == "CLICK"
                and isinstance(action.get("effect"), dict)
                and action["effect"].get("operation") == purpose.value
                for item in page.get("items", []) if isinstance(item, dict)
                for action in item.get("actions", [])
            )
        }

    def convert(self, request: ConversionRequest) -> ConversionResult:
        """Compatibility preparation for existing stage-specific callers."""
        return self._form_for_work(request, entire=False)

    def prepare_entire_form(self, request: ConversionRequest) -> ConversionResult:
        """Approve the entire independently converted form for Kmong CREATE/UPDATE."""
        return self._form_for_work(request, entire=True)

    def _form_for_work(self, request: ConversionRequest, *, entire: bool) -> ConversionResult:
        if (
            getattr(request.snapshot, "homepage_url", None) == "https://kmong.com"
            and request.purpose in (Purpose.CREATE, Purpose.UPDATE)
        ):
            form = self.convert_form(request.latest, request.snapshot.platform_id,
                                     snapshot=request.snapshot, materials=request.materials, supplement=request.supplement)
            if form.error:
                return form
            pages = set() if entire else self._operation_pages(request.snapshot.reference, request.purpose)
            items = [
                {k: v for k, v in row.items() if k != "form_page"}
                for row in form.items if not pages or row.get("form_page") in pages
            ]
            ids = {row["field_id"] for row in items}
            unresolved = [row for row in form.unresolved if row.get("target") in ids]
            if not items:
                return ConversionResult("FAILED", None, [], [], None,
                                        error={"code": "CONV_RULES_MISSING", "retryable": False})
            if request.purpose is Purpose.UPDATE:
                from app.adapters.browser.kmong_curriculum_image import FIELD as CURRICULUM_IMAGE
                if any(row["field_id"] == CURRICULUM_IMAGE for row in items):
                    unresolved.append({"target":CURRICULUM_IMAGE,"field_name":"Curriculum image",
                        "reason_code":"CURRICULUM_IMAGE_WRITE_UNVERIFIED","owner":"R03","impact":"verification"})
                rules = {rule.field_id: rule for rule in self._rules.get(request.snapshot.homepage_url).rules}
                # An existing listing need not satisfy every CREATE-required field.
                # Preserve an unresolved input only when its common source did not change;
                # exact observed values still take precedence for comparable inputs.
                if isinstance(request.observed_fields, dict):
                    previous = (request.applied or {}).get("content")
                    def source_unchanged(field):
                        rule = rules.get(field)
                        if field == "KMONG-P08.3.1-F10" and previous:
                            # Only classroom semantics matter, not package price or description.
                            def classroom_source(content):
                                return [(p.get("pricing", {}).get("classroom_included", _MISSING),
                                         p.get("pricing", {}).get("note"),
                                         [s.get("location", {}).get("mode") for s in p.get("schedule", [])
                                          if isinstance(s.get("location"), dict)])
                                        for p in content.get("lesson", {}).get("packages", [])]
                            return classroom_source(previous) == classroom_source(request.latest)
                        return bool(previous and rule and rule.lesson_paths and all(
                            _resolve_path_values(previous, path) == _resolve_path_values(request.latest, path)
                            for path in rule.lesson_paths))
                    preserved = {row["field_id"] for row in items
                                 if row.get("status") not in ("READY", "NEEDS_CONFIRM")
                                 and row.get("field_id") not in {"KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04"}
                                 and row.get("value_type") not in ("file", "file[]")
                                 and source_unchanged(row["field_id"])}
                    unresolved = [u for u in unresolved if u.get("target") not in preserved]
                    items = [row for row in items if row["field_id"] not in preserved]
                for row in items:
                    rule = rules.get(row["field_id"])
                    if rule is None or row.get("value") is None or row.get("status") not in ("READY", "NEEDS_CONFIRM"):
                        continue
                    if isinstance(request.observed_fields, dict):
                        applied = request.observed_fields.get(row["field_id"], _MISSING)
                        if row.get("value_type") in ("file", "file[]") and isinstance(applied, list):
                            # Galleries return URL + filename pairs; compare URL identity only.
                            if all(isinstance(x, dict) and isinstance(x.get("url"), str) for x in applied):
                                applied = [x["url"] for x in applied]
                        if applied is not _MISSING and type(applied) is not type(row["value"]):
                            applied = _MISSING
                        if (row["field_id"] == "KMONG-P08.2.1-F05" and applied is _MISSING
                                and request.observed_fields.get("KMONG-P08.2.1-F02") is True
                                and any(r.get("field_id") == "KMONG-P08.2.1-F02" and r.get("value") is False for r in items)):
                            # A true negotiation switch makes the address inapplicable.
                            # The native writer must recheck that fact and the absent
                            # address control before changing either of these fields.
                            applied = None
                    else:
                        try:
                            applied = self._code_value(rule, (request.applied or {}).get("content"))
                        except TransformError:
                            applied = _MISSING
                    row["applied_diff"] = (
                        "UNKNOWN" if applied is _MISSING else "SAME" if applied == row["value"] else "CHANGED"
                    )
                    if (applied is _MISSING and isinstance(request.observed_fields, dict)
                            and row["field_id"] not in {"KMONG-P07-F01", "KMONG-P07-F02", "KMONG-P07-F03", "KMONG-P07-F04"}
                            and row.get("value_type") not in ("file", "file[]")
                            and source_unchanged(row["field_id"])):
                        row["status"] = "NOT_CONVERTED"  # preserve, never write an unobserved input
                    if row["applied_diff"] == "CHANGED":
                        row["applied_value"] = applied
            run_status, readiness = self._form_readiness(unresolved)
            return ConversionResult(run_status, readiness, items, unresolved, form.pins,
                                    resolved_target_url=request.target_url if request.purpose is Purpose.UPDATE else None)
        if getattr(request.snapshot, "homepage_url", None) == "https://soomgo.com":
            from app.adapters.browser.soomgo_quote import quote_reference_supported,quote_bookmark_id
            if quote_reference_supported(request.snapshot.reference) and (request.purpose is Purpose.CREATE or quote_bookmark_id(request.target_url) is not None):
                from app.services.lesson.soomgo_quote_conversion import prepare_quote_conversion
                return prepare_quote_conversion(request)
        if getattr(request.snapshot, "homepage_url", None) == "https://soomgo.com" and request.purpose is Purpose.UPDATE:
            from app.adapters.browser.soomgo_services import UPDATE_FIELDS, PUBLIC_PROFILE_PATTERN
            import re
            from app.adapters.browser.soomgo_education_write_candidate import education_write_reference, BINDING, VALUE_TYPE
            from app.services.lesson.soomgo_education_candidate import (
                EDUCATION_RECORDS_FIELD, explicit_education_records, education_to_credential,
                observed_education_records, single_education_delta,
            )
            education_enabled = education_write_reference(request.snapshot.reference)
            form = self.convert_form(request.latest, request.snapshot.platform_id, snapshot=request.snapshot, materials=request.materials)
            if form.error:
                return form
            previous_content = (request.applied or {}).get("content", {})
            old = self.convert_form(previous_content, request.snapshot.platform_id, snapshot=request.snapshot)
            before = {r["field_id"]: r for r in old.items}
            items, unresolved = [], []
            def block(field, label=None):
                unresolved.append({"target": field, "field_name": label or field, "reason_code": "HOLD_RULE",
                                   "owner": "R03", "impact": "Independent profile update evidence required"})
            if not request.target_url or not re.fullmatch(PUBLIC_PROFILE_PATTERN, request.target_url):
                block("SOOMGO_PROFILE_TARGET")
            for row in form.items:
                field = row["field_id"]
                if education_enabled and field in {"SOOMGO-EDUCATION-SCHOOL", "SOOMGO-EDUCATION-MAJOR"}:
                    continue  # V7 uses the exact whole collection delta instead
                prior = before.get(field, {})
                value = row.get("value")
                former = (request.observed_fields.get(field) if isinstance(request.observed_fields, dict)
                          else prior.get("value"))
                if row.get("status") not in ("READY", "NEEDS_CONFIRM") or value is None:
                    # Missing optional facts preserve the previous profile; invalid explicit values are not silently dropped.
                    if row.get("status") == "HOLD" or any(u.get("target") == field for u in form.unresolved if u.get("reason_code") not in ("INPUT_REQUIRED", "MISSING_INPUT")) and row.get("status") == "NEEDS_INPUT" and former is not None:
                        block(field, row.get("field_name"))
                    continue
                if value == former:
                    continue
                if field not in UPDATE_FIELDS or not isinstance(former, str) or not former.strip():
                    block(field, row.get("field_name")); continue
                items.append({**{k:v for k,v in row.items() if k != "form_page"},
                              "applied_value": former, "applied_diff": "CHANGED"})
            if education_enabled:
                profile = (request.latest or {}).get("profile", {})
                credentials = profile.get("credentials") if isinstance(profile, dict) else None
                supplied = isinstance(credentials, list) and any(
                    isinstance(c, dict) and c.get("type") == "학력" for c in credentials)
                if supplied:
                    try:
                        observed = request.observed_fields.get(EDUCATION_RECORDS_FIELD) if isinstance(request.observed_fields, dict) else None
                        prior_facts = observed_education_records(observed)
                        next_facts = explicit_education_records(credentials)
                        former = [education_to_credential(f) for f in prior_facts]
                        value = [education_to_credential(f) for f in next_facts]
                        if former != value:
                            index, prior, desired = single_education_delta(former, value)
                            if prior.ongoing or desired.ongoing or items:
                                raise ValueError("education requires independent completed record update")
                            items.append({"field_id": EDUCATION_RECORDS_FIELD, "field_name": "학력",
                                "binding": BINDING, "value_type": VALUE_TYPE, "repeated": False,
                                "produced_by": "CODE", "sources": [], "status": "READY",
                                "when_runtime_checks": [], "value": value,
                                "applied_value": former, "applied_diff": "CHANGED"})
                    except ValueError:
                        block(EDUCATION_RECORDS_FIELD, "학력")
            if request.materials:
                block("SOOMGO_MEDIA_NOT_VERIFIED")
            current_categories = (request.latest or {}).get("lesson", {}).get("keywords")
            prior_categories = previous_content.get("lesson", {}).get("keywords")
            if current_categories is not None and current_categories != prior_categories:
                block("SOOMGO_OFFERED_SERVICES")
            if not items:
                block("SOOMGO_NO_CHANGES")
            status, readiness = self._form_readiness(unresolved)
            return ConversionResult(status, readiness, items, unresolved, form.pins, resolved_target_url=request.target_url)
        if getattr(request.snapshot, "homepage_url", None) == "https://prompie.com" and request.purpose is Purpose.UPDATE:
            from app.adapters.browser.prompie_lesson import ADD, EDIT, PROMPIE_PREFIX, PROMPIE_IDS, _has
            prior_lesson = (request.applied or {}).get("content",{}).get("lesson",{})
            prior = prior_lesson.get("summary", "")
            previous = (prior_lesson.get("platform_source") or {}).get("prompie", {})
            if not previous and isinstance(prior,str) and prior.startswith("Prompie fields: "):
                try: previous=json.loads(prior.removeprefix("Prompie fields: "))
                except ValueError: pass
            if isinstance(request.observed_fields, dict):
                previous = request.observed_fields
            preserved = _prompie_preserved_fields(request, previous) if isinstance(previous, dict) else {}
            form = self._convert(FormConversionInput(request.latest, request.snapshot.platform_id,
                request.snapshot, list(request.materials), supplement=request.supplement, preserved_form=preserved))
            if form.error or form.readiness != "READY_FOR_APPROVAL": return form
            expected_ids = {PROMPIE_PREFIX + f for f in PROMPIE_IDS.values()}
            rows = [r for r in form.items if r.get("form_page") == ADD]
            relevant = {r["field_id"] for r in rows}
            unresolved = [u for u in form.unresolved if u.get("target") in relevant]
            items = []
            def blocked(field):
                unresolved.append({"target":field,"field_name":field,"reason_code":"HOLD_RULE","owner":"R03","impact":"verified previous form required"})
            if not isinstance(previous,dict) or set(previous)!=expected_ids or relevant!=expected_ids:
                blocked("PROMPIE_PREVIOUS_FORM")
            else:
                for row in rows:
                    field=row["field_id"]
                    if row.get("status") not in ("READY","NEEDS_CONFIRM") or row.get("value") is None:
                        blocked(field);continue
                    value=row["value"]; old=previous[field]; binding=row["binding"]
                    if field==PROMPIE_PREFIX+"F06":
                        if old not in ("private","small_group","big_group"):
                            blocked(field);continue
                        for i,choice in enumerate(("private","small_group","big_group")):
                            selector=f"css=#id_type_{i}"
                            if not _has(request.snapshot.reference,EDIT,selector,"INPUT"):
                                blocked(field);continue
                            items.append({**{k:v for k,v in row.items() if k!="form_page"},"field_id":field+f"-{i}",
                                        "binding":{**binding,"page_url":EDIT,"locator":selector},"value":value==choice,"value_type":"boolean",
                                        "applied_value":old==choice,"applied_diff":"SAME" if (old==choice)==(value==choice) else "CHANGED"})
                    else:
                        selector=binding["locator"]
                        if field == PROMPIE_PREFIX+"F01":
                            selector="css=#id_title"  # separate verified edit role, not the CREATE location
                        elif selector.startswith('css=input[name=') or selector.startswith('css=textarea[name='):
                            name=selector.split('"')[1]; selector=f"css=#id_{name}"
                        if not _has(request.snapshot.reference,EDIT,selector,"INPUT"):
                            blocked(field);continue
                        items.append({**{k:v for k,v in row.items() if k!="form_page"}, "binding":{**binding,"page_url":EDIT,"locator":selector},
                                      "applied_value":old,"applied_diff":"SAME" if old==value else "CHANGED"})
            if not any(i.get("applied_diff")=="CHANGED" for i in items): blocked("PROMPIE_NO_CHANGES")
            status, readiness = self._form_readiness(unresolved)
            return ConversionResult(status,readiness,items,unresolved,form.pins,resolved_target_url=request.target_url)
        if (getattr(request.snapshot,"homepage_url",None) in
                ("https://hiphople.com","https://hiphopplaya.com") and request.purpose is Purpose.UPDATE):
            from app.adapters.browser.board import ROUTES, _actions
            route=ROUTES[request.snapshot.homepage_url]
            form=self.convert_form(request.latest,request.snapshot.platform_id,
                                   snapshot=request.snapshot,materials=request.materials)
            if form.error:return form
            prior=(request.applied or {}).get("content",{}).get("lesson",{})
            summary=prior.get("summary","")
            previous={}
            if isinstance(summary,str) and summary.startswith("Board fields: "):
                try:previous=json.loads(summary.removeprefix("Board fields: "))
                except ValueError:previous={}
            if not isinstance(previous,dict):previous={}
            items=[]; unresolved=list(form.unresolved)
            playa_previous = None
            if route.origin == "https://hiphopplaya.com":
                from app.services.lesson.playa_observation import FIELDS, exact_board_values
                playa_previous = exact_board_values(request.observed_fields)
                comparable=[row for row in form.items if row.get("field_id") in FIELDS]
                if (playa_previous is None or len(comparable)!=len(FIELDS)
                        or {row.get("field_id") for row in comparable}!=FIELDS):
                    unresolved.append({"target":"BOARD_OBSERVATION","field_name":"현재 외부 게시글",
                                       "reason_code":"HOLD_RULE","owner":"R03","impact":"검증 가능한 최신 외부값 필요"})
                    run_status, readiness = self._form_readiness(unresolved)
                    return ConversionResult(run_status,readiness,[],unresolved,form.pins,resolved_target_url=request.target_url)
            for row in form.items:
                field=row["field_id"]; binding=row.get("binding") or {}; selector=binding.get("locator")
                value=row.get("value")
                title_selector=request.snapshot.resolve_locator(route.create,route.title)
                is_title=selector==title_selector
                old=prior.get("title") if is_title else (previous.get(field,prior.get("description")) if selector==route.body else previous.get(field))
                if playa_previous is not None:
                    old = playa_previous.get(field)
                if route.origin=="https://hiphopplaya.com" and selector==route.body:
                    from app.adapters.browser.board import _safe_playa_html
                    if not isinstance(old,str) or not _safe_playa_html(old):
                        unresolved.append({"target":field,"field_name":row["field_name"],"reason_code":"HOLD_RULE","owner":"R03","impact":"외부 HTML 원본 미확인"})
                        continue
                if row.get("status") not in ("READY","NEEDS_CONFIRM") or value is None:
                    if old is not None:
                        unresolved.append({"target":field,"field_name":row["field_name"],"reason_code":"HOLD_RULE","owner":"R03","impact":"미확인 제거 금지"})
                    continue
                if old==value:continue
                if route.origin=="https://hiphopplaya.com" and selector==route.body and isinstance(old,str) and isinstance(value,str):
                    from app.services.lesson.playa_html import comparable_playa_html
                    if comparable_playa_html(old)==comparable_playa_html(value):continue
                edit_selector=request.snapshot.resolve_locator(route.edit,route.title) if is_title else selector
                if not isinstance(old,str) or not _actions(request.snapshot.reference,route.edit,edit_selector,"INPUT"):
                    unresolved.append({"target":field,"field_name":row["field_name"],"reason_code":"HOLD_RULE","owner":"R03","impact":"수정 대상 또는 기존값 미확인"})
                    continue
                new={k:v for k,v in row.items() if k!="form_page"}
                new["binding"]={**binding,"page_url":route.edit,"locator":edit_selector}
                new["applied_diff"]="CHANGED";new["applied_value"]=old
                items.append(new)
            if not items and not (playa_previous is not None and not unresolved):
                unresolved.append({"target":"BOARD_UPDATE","field_name":"변경 사항","reason_code":"HOLD_RULE","owner":"R03","impact":"검증 가능한 변경 없음"})
            run_status,readiness=self._form_readiness(unresolved)
            return ConversionResult(run_status,readiness,items,unresolved,form.pins,resolved_target_url=request.target_url)
        return self._convert(request)

    @staticmethod
    def _form_readiness(unresolved):
        user_block = any(u["owner"] == "USER" for u in unresolved)
        system_block = any(u["owner"] != "USER" for u in unresolved)
        return ("NEEDS_USER" if user_block else "COMPLETED",
                "NOT_READY" if user_block else "PREVIEW_ONLY" if system_block else "READY_FOR_APPROVAL")

    def _convert(self, request: ConversionRequest | FormConversionInput) -> ConversionResult:
        full_form = isinstance(request, FormConversionInput)
        purpose = getattr(request, "purpose", None)

        def failed(code: str) -> ConversionResult:
            return ConversionResult(
                "FAILED", None, [], [], None, error={"code": code, "retryable": False}
            )

        if not full_form and purpose not in (Purpose.CREATE, Purpose.UPDATE):
            return failed("CONV_OPERATION_NOT_SUPPORTED")
        rule_set = self._rules.get(getattr(request.snapshot, "homepage_url", None))
        if rule_set is None:
            return failed("CONV_RULES_MISSING")

        if rule_set.platform_key == "https://prompie.com" and not getattr(request, "profile_only", False):
            # A curriculum is one package. Never silently select the first of several.
            packages = (request.latest or {}).get("lesson", {}).get("packages", [])
            key = "PROMPIE-PACKAGE-INDEX"
            supplement = dict(getattr(request, "supplement", {}))
            if len(packages) > 1:
                index = supplement.get(key)
                if type(index) is not int or not 0 <= index < len(packages):
                    choices = [{"value": str(i), "label": f"{i+1}. {p.get('title') or '상품'}"} for i,p in enumerate(packages)]
                    label = "프람피 커리큘럼으로 등록할 레슨 상품"
                    item = {"field_id": "PROMPIE-P18-F01", "field_name": label, "status": "NEEDS_INPUT",
                            "value": None, "supplement_field": {"field_id": key, "label": label,
                            "value_type": "integer", "repeated": False,
                            "constraints": [{"kind": "value_choices", "value": {"values": choices}}]}}
                    return ConversionResult("NEEDS_USER", "NOT_READY", [item],
                            [{"target": "PROMPIE-P18-F01", "field_name": label, "reason_code": "MAPPING_UNCONFIRMED",
                              "owner": "USER", "impact": "업무"}], {"rules_blob": rule_set.digest})
                selected = {**request.latest, "lesson": {**request.latest["lesson"], "packages": [packages[index]]}}
                supplement.pop(key)
                result = self._convert(replace(request, latest=selected, supplement=supplement))
                # Evidence pointers refer to the original persisted package, not the narrowed view.
                for item in result.items:
                    for source in item.get("sources", []):
                        pointer = source.get("pointer")
                        if isinstance(pointer, str):
                            source["pointer"] = re.sub(r"^/latest/lesson/packages/0(?=/|$)", f"/latest/lesson/packages/{index}", pointer)
                return replace(result, pins={**(result.pins or {}), "selected_package_index": index})
            if key in supplement:
                return failed("SUPPLEMENT_NOT_ALLOWED")

        reference = (
            request.snapshot.reference
            if isinstance(request.snapshot.reference, dict)
            else {}
        )
        operation_pages = set() if full_form else self._operation_pages(reference, purpose)
        if full_form and rule_set.platform_key == "https://prompie.com":
            from app.adapters.browser.prompie_lesson import ADD
            # The requested object is one curriculum; shared expert profile and
            # offered-category configuration are distinct effects. Parent
            # service ownership is resolved by the browser writer, not by changing
            # its settings to manufacture a valid curriculum form.
            operation_pages = (
                {"https://prompie.com/partners/profile/me/description/",
                 "https://prompie.com/partners/profile/me/services/",
                 "https://prompie.com/partners/profile/me/service-intro/?service_code={service_code}"}
                if request.profile_only else {ADD}
            )
        active_rules = tuple(
            rule
            for rule in rule_set.rules
            if not operation_pages
            or (
                isinstance(rule.binding, dict)
                and rule.binding.get("page_url") in operation_pages
            )
        )
        if not active_rules:
            return failed("CONV_RULES_MISSING")

        items: list[_Item] = []
        mapped: set[tuple[str, str]] = set()
        form_pages = {
            rule.binding.get("page_url")
            for rule in active_rules
            if isinstance(rule.binding, dict)
            and isinstance(rule.binding.get("page_url"), str)
        }
        for rule in active_rules:
            if (rule.field_id == "KMONG-P08.2.1-ONLINE-PLACE"
                    and request.snapshot.reference.get("version", 0) < 15
                    and not _resolve_path_values(request.latest, "/lesson/packages[]/schedule[]/location/online_meeting_place")):
                continue
            resolve = getattr(request.snapshot, "resolve_binding", None)
            if callable(resolve) and isinstance(rule.binding, dict):
                rule = replace(rule, binding=resolve(rule.binding))
            is_reference_candidate = (
                isinstance(rule.binding, dict)
                and rule.binding.get("review_status")
                == "candidate_requires_reference_validation"
            )
            action = (
                _reference_input_action(
                    request.snapshot.reference,
                    rule.binding,
                    package_setting=rule.transform == "kmong_package_setting",
                )
                if is_reference_candidate
                else {
                    "value_type": rule.value_type,
                    "constraints": list(rule.constraints),
                }
            )
            item = _Item(rule)
            if action is None:
                item.block("HOLD", "REFERENCE_BINDING_MISSING", owner="R03")
            elif action.get("value_type") != rule.value_type and not (
                (
                    rule.transform
                    in {
                        "mule_category",
                        "hiphopplaya_category",
                        "hiphople_lesson_category",
                        "public_visibility",
                    }
                    or rule.executor == "USER"
                )
                and action.get("value_type") is None
                and any(
                    constraint.get("kind") == "value_choices"
                    for constraint in action.get("constraints", [])
                    if isinstance(constraint, dict)
                )
            ):
                item.block("HOLD", "REFERENCE_CONTRACT_MISMATCH", owner="R03")
            else:
                constraints = action.get("constraints")
                if constraints is None:
                    constraints = []
                elif not isinstance(constraints, list):
                    item.block("HOLD", "REFERENCE_CONTRACT_MISMATCH", owner="R03")
                    items.append(item)
                    continue
                try:
                    for constraint in constraints:
                        CONTRACT.validate_component(
                            "DB_Reference_constraint", constraint
                        )
                except (ContractViolation, TypeError):
                    item.block("HOLD", "REFERENCE_CONTRACT_MISMATCH", owner="R03")
                else:
                    rule = replace(rule, constraints=tuple(constraints))
                    item = _Item(rule)
                    if is_reference_candidate:
                        item.requires = list(action.get("requires", []))
                        if "value" in action:
                            item.reference_value = action["value"]
                    if isinstance(rule.binding, dict):
                        locator_kind = rule.binding.get("locator_kind", "fixed")
                        if locator_kind not in {"fixed", "pattern"}:
                            locator_kind = "fixed"  # legacy candidate bindings used selector syntax here
                        mapped.add(
                            (
                                rule.binding["page_url"],
                                locator_kind,
                                rule.binding["locator"],
                            )
                        )
            items.append(item)

        # Every INPUT action on a candidate form must have an explicit mapping. Otherwise a title-only
        # or partial rule set could incorrectly become READY_FOR_APPROVAL for a real write.
        unmapped_seen: set[tuple[str, str]] = set()
        for page in reference.get("pages", []):
            if not isinstance(page, dict):
                continue
            page_url = page.get("page_url")
            if page_url not in form_pages or not isinstance(page.get("items"), list):
                continue
            for reference_item in page["items"]:
                locator_spec = (
                    reference_item.get("locator")
                    if isinstance(reference_item, dict)
                    and isinstance(reference_item.get("locator"), dict)
                    else {}
                )
                locators = [
                    (kind, locator_spec[kind])
                    for kind in ("fixed", "pattern")
                    if isinstance(locator_spec.get(kind), str)
                ]
                if not locators:
                    continue
                for action in reference_item.get("actions", []):
                    if not isinstance(action, dict) or action.get("type") != "INPUT":
                        continue
                    for locator_kind, locator in locators:
                        key = (page_url, locator_kind, locator)
                        if key in mapped or key in unmapped_seen:
                            continue
                        if (
                            rule_set.platform_key == "https://kmong.com"
                            and (full_form or purpose is Purpose.UPDATE)
                            and _kmong_unused_input(locator, request)
                        ):
                            continue
                        fingerprint = hashlib.sha256(
                            f"{page_url}\0{locator_kind}\0{locator}".encode()
                        ).hexdigest()[:12]
                        materials_inclusion = rule_set.platform_key == "https://kmong.com" and 'starts-with(normalize-space(.),"준비물 제공 포함")' in locator
                        missing = _Item(
                            Rule(
                                field_id=f"UNMAPPED_INPUT:{fingerprint}",
                                field_name="준비물 제공 포함" if materials_inclusion else "플랫폼 입력 필드",
                                executor="CODE",
                                lesson_paths=(),
                                binding=None,
                            )
                        )
                        missing.form_page = page_url
                        missing.block("HOLD", "KMONG_MATERIALS_INCLUDED_WRITE_UNVERIFIED" if materials_inclusion else "HOLD_RULE", owner="R03")
                        items.append(missing)
                        unmapped_seen.add(key)
        for item in items:
            if item.status != "READY":
                continue
            if item.rule.binding is None:
                item.block("HOLD", "HOLD_RULE", owner="R03")
            elif item.rule.executor == "USER":
                if item.rule.required:
                    item.block("NOT_CONVERTED", "MISSING_FACT")
                else:
                    item.status = "NOT_CONVERTED"
            elif item.rule.executor == "CODE":
                locations = _resolve_path_values(request.latest, "/lesson/packages[]/schedule[]/location")
                online_only = bool(locations) and all(isinstance(v, dict) and v.get("mode") == "ONLINE" for _, v in locations)
                if online_only and item.rule.field_id in {"KMONG-P08.2.1-F01", "KMONG-P08.2.1-F02", "KMONG-P08.2.1-F03", "KMONG-P08.2.1-F04", "KMONG-P08.2.1-F05"}:
                    item.status = "NOT_CONVERTED"
                else:
                    preserved = getattr(request, "preserved_form", {})
                    if item.rule.field_id in preserved:
                        item.value = preserved[item.rule.field_id]
                        item.sources = [{"pointer": "/latest/lesson/platform_source/prompie/" + item.rule.field_id}]
                    else:
                        self._run_code(item, request)
            else:
                # A legacy AI rule has no executable authority. Preserve the
                # input field but require a human-provided value.
                item.produced_by = "USER"
                item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")

        for item in items:
            if item.value is not None and item.status in ("READY", "NEEDS_CONFIRM"):
                preserved = getattr(request, "preserved_form", {})
                if (item.rule.field_id == "PROMPIE-P18-F10"
                        and item.rule.field_id in preserved
                        and item.value == preserved[item.rule.field_id]):
                    continue
                self._check_value(item)
                if item.rule.field_id == "KMONG-P08.2.1-F05":
                    # The observed/pinned address requirement depends on the
                    # approved negotiation switch, not an unknown external fact.
                    switch = 'xpath=(//*[@id="GIG_PLACE"]//input[@role="switch"])[{index}]'
                    expected = {"kind":"value_required","value":True,"when":[{"target":{"locator":switch,"property":"checked"},"expected":False}]}
                    negotiation = [x for x in items if x.rule.field_id == "KMONG-P08.2.1-F02" and x.status in ("READY","NEEDS_CONFIRM")]
                    if (list(item.rule.constraints) == [expected] and len(negotiation) == 1
                            and negotiation[0].value is False and isinstance(item.value,str) and item.value.strip()
                            and item.constraint_results == [{"kind":"value_required","result":"UNKNOWN"}]):
                        item.constraint_results = [{"kind":"value_required","result":"PASS"}]
                        item.unresolved = [u for u in item.unresolved if u.get("reason_code") != "CONSTRAINT_UNKNOWN"]
                if item.rule.field_id in preserved and item.value != preserved[item.rule.field_id]:
                    item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")

        supplement = getattr(request, "supplement", {})
        eligible = {}
        allowed_supplements = (_KMONG_SUPPLEMENT_FIELDS if rule_set.platform_key == "https://kmong.com" else
                               {"PROMPIE-P18-F02", "PROMPIE-P18-F03", "PROMPIE-P18-F06"} if rule_set.platform_key == "https://prompie.com" else set())
        if allowed_supplements:
            for item in items:
                if item.rule.field_id not in allowed_supplements or not item.unresolved:
                    continue
                if any(u.get("owner") != "USER" or u.get("reason_code") in {"PRIVATE_INFO_BLOCKED", "CONSTRAINT_UNKNOWN", "INSTRUCTION_LIKE_TEXT"} for u in item.unresolved):
                    continue
                eligible[item.rule.field_id] = item
            # Reject unrequested overrides, including any valid auto-converted field.
            if set(supplement) - set(eligible):
                return failed("SUPPLEMENT_NOT_ALLOWED")
            for field_id, value in supplement.items():
                item = eligible[field_id]
                if not _supplement_type(item.rule, value, request.latest):
                    continue
                if field_id == "PROMPIE-P18-F03" and value not in ("초급","중급","고급"):
                    continue
                if field_id == "PROMPIE-P18-F02" and value not in _PROMPIE_PURPOSE_PHRASES:
                    continue
                if field_id == "PROMPIE-P18-F06" and value not in ("private", "small_group", "big_group"):
                    continue
                item.status, item.value, item.produced_by = "NEEDS_CONFIRM", value, "USER"
                item.unresolved.clear()
                item.constraint_results.clear()
                item.reason_codes.clear()
                item.sources = [{"pointer": "/preparation/supplement/" + field_id}]
                self._check_value(item)
            # The existing category chain contract requires distinct hierarchy labels.
            categories = [next((i.value for i in items if i.rule.field_id == f"KMONG-P07-F{n:02d}" and i.status in ("READY", "NEEDS_CONFIRM")), None) for n in (2, 3, 4)]
            if all(c is not None for c in categories):
                try:
                    _kmong_category_chain(categories)
                except UnresolvedMapping:
                    for item in items:
                        if item.rule.field_id in ("KMONG-P07-F02","KMONG-P07-F03","KMONG-P07-F04"):
                            item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
        elif supplement:
            return failed("SUPPLEMENT_NOT_ALLOWED")
        unresolved = [u for i in items for u in i.unresolved]
        run_status, readiness = self._form_readiness(unresolved)
        if full_form and rule_set.platform_key == "https://soomgo.com" and readiness == "READY_FOR_APPROVAL":
            readiness = "PREVIEW_ONLY"  # shared-profile write scope is not adopted
        return ConversionResult(
            run_status,
            readiness,
            [
                {**i.to_json(), **({"form_page": i.form_page} if full_form else {}),
                 **({"supplement_field": {"field_id": i.rule.field_id, "label": i.rule.field_name,
                     "value_type": i.rule.value_type, "repeated": i.rule.repeated,
                     "constraints": list(i.rule.constraints) + ([{"kind": "value_choices", "value": {"values": [{"label": v} for v in _PROMPIE_PURPOSE_PHRASES]}}] if i.rule.field_id == "PROMPIE-P18-F02" else [{"kind":"value_choices","value":{"values":[{"label":v} for v in ("초급","중급","고급")]}}] if i.rule.field_id == "PROMPIE-P18-F03" else [{"kind":"value_choices","value":{"values":[{"label":"개인레슨","value":"private"},{"label":"소그룹(2~4명)","value":"small_group"},{"label":"대그룹(5명이상)","value":"big_group"}]}}] if i.rule.field_id == "PROMPIE-P18-F06" else [])}} if i.rule.field_id in eligible and i.unresolved else {})}
                for i in items
            ],
            unresolved,
            {"rules_blob": rule_set.digest},
            resolved_target_url=request.target_url if purpose is Purpose.UPDATE else None,
        )

    # ---------- executors ----------
    def _code_value(self, rule: Rule, content: Json | None) -> Any:
        # Prefer the explicitly selected teaching subject for platform category
        # mappings, not unrelated search tags or incidental title words.
        subject=(content or {}).get("lesson",{}).get("subject")
        if rule.transform in {"mule_category","prompie_category"} and isinstance(subject,str) and subject.strip():
            return self._transforms[rule.transform]([[subject]])
        if rule.transform in {"kmong_category_1", "kmong_category_2", "kmong_category_3"}:
            # Subject is an explicit teaching choice, whereas keywords are search tags.
            # Imported explicit hierarchy remains authoritative if there is no subject.
            keywords = (content or {}).get("lesson", {}).get("keywords")
            if isinstance(subject, str) and subject.strip() in _KMONG_OBSERVED_MUSIC_CHAINS:
                chosen = _KMONG_OBSERVED_MUSIC_CHAINS[subject.strip()]
                return chosen[int(rule.transform[-1]) - 1]
            if isinstance(subject, str) and subject.strip() in _KMONG_TWO_LEVEL_SUBJECTS:
                level = int(rule.transform[-1])
                if level < 3:
                    return ("취미 레슨", "미디·작곡·편곡 레슨")[level-1]
                raise UnresolvedMapping("verified two-level leaf; native create route not yet validated")
            if not isinstance(keywords, list):
                return _MISSING
            return self._transforms[rule.transform]([keywords])
        values = []
        for pointer in rule.lesson_paths:
            matches = _resolve_path_values(content, pointer)
            aligned = _aligned_package_values(content, pointer)
            if aligned is not None:
                values.append(aligned)
            else:
                values.append(
                    [value for _, value in matches]
                    if "[]" in pointer
                    else matches[0][1]
                    if matches
                    else None
                )
        if all(v is None for v in values):
            return _MISSING
        return self._transforms[rule.transform](values)

    def _run_code(self, item: _Item, request: ConversionRequest | FormConversionInput) -> None:
        rule = item.rule
        choice_transforms = {
            "kmong_region",
            "mule_category",
            "prompie_category",
            "hiphopplaya_category",
            "hiphople_lesson_category",
            "public_visibility",
        }
        if rule.transform in choice_transforms:
            choices = next(
                (
                    constraint.get("value", {}).get("values")
                    for constraint in rule.constraints
                    if constraint.get("kind") == "value_choices"
                    and isinstance(constraint.get("value"), dict)
                ),
                None,
            )
            if not isinstance(choices, list):
                item.block("NEEDS_INPUT", "CONSTRAINT_UNKNOWN")
                return
        material_sources: list[Json] = []
        try:
            if rule.transform in {"kmong_cover_images", "kmong_detail_images", "kmong_videos"}:
                def targets_slot(material: Json) -> bool:
                    targets = material.get("targets", [])
                    if rule.transform == "kmong_detail_images":
                        return (
                            "/latest/lesson" not in targets
                            and any(re.fullmatch(r"/latest/lesson/packages/\d+", t) for t in targets)
                        )
                    return "/latest/lesson" in targets

                # External references are useful for preview and inverse persistence,
                # but a public player/CDN URL is not an approved local upload file.
                # Never silently discard a referenced asset, download it, or mark it ready.
                from app.services.lesson.materials import media_reference
                media_kind = "video" if rule.transform == "kmong_videos" else "image"
                import json
                labels={"kmong_cover_images":"크몽 대표 이미지 참조","kmong_detail_images":"크몽 상세 이미지 참조","kmong_videos":"크몽 동영상 참조"}
                summary=(request.latest or {}).get("lesson",{}).get("summary","")
                explicit={}
                if isinstance(summary,str):
                    for transform,label in labels.items():
                        matches=[line[len(label)+2:] for line in summary.splitlines() if line.startswith(label+": ")]
                        if len(matches)==1:
                            try:urls=json.loads(matches[0])
                            except (TypeError,ValueError):urls=None
                            if isinstance(urls,list) and all(isinstance(u,str) for u in urls):
                                explicit[transform]=urls
                claimed=set().union(*explicit.values()) if explicit else set()
                def reference_slot(material):
                    url=material.get("url")
                    if not isinstance(url,str):return False
                    if "purpose" in material:
                        role = {"kmong_cover_images": "cover_image", "kmong_detail_images": "detail_image", "kmong_videos": "intro_video"}[rule.transform]
                        return material["purpose"] == role and "/latest/lesson" in material.get("targets", [])
                    if url in claimed:
                        return url in explicit.get(rule.transform,set()) and any(t.startswith("/latest/") for t in material.get("targets",[]))
                    return targets_slot(material)
                external_refs = [
                    (index, material["url"]) for index,material in enumerate(request.materials)
                    if reference_slot(material) and isinstance(material.get("url"),str)
                    and (media_reference(material["url"],media_kind) or (material.get("purpose") == "intro_video" and not material.get("media_type")))
                    and not material.get("media_type")
                ]
                if external_refs and rule.transform != "kmong_videos":
                    item.value=[url for _,url in external_refs]
                    item.sources=[{"pointer":f"/materials/{index}/url","quote":url} for index,url in external_refs]
                    item.constraint_results.append({"kind":"file_formats","result":"UNKNOWN"})
                    item.block("NEEDS_INPUT","EXTERNAL_MEDIA_SOURCE_REQUIRED")
                    return

                allowed_formats = next(
                    (c["value"] for c in rule.constraints if c["kind"] == "file_formats"),
                    None,
                )
                bounds = next(
                    (c["value"] for c in rule.constraints if c["kind"] == "array_count"),
                    None,
                )
                if allowed_formats is None or bounds is None:
                    item.block("HOLD", "CONSTRAINT_UNKNOWN")
                    return
                eligible = [
                    (index, material["url"])
                    for index, material in enumerate(request.materials)
                    if reference_slot(material)
                    and material.get("media_type") in allowed_formats
                    and isinstance(material.get("url"), str)
                ]
                # Preserve the observed gallery order, including when material rows were merged.
                ordered = explicit.get(rule.transform, [])
                if ordered:
                    ranks = {url: index for index, url in enumerate(ordered)}
                    eligible.sort(key=lambda entry: ranks.get(entry[1], len(ranks) + entry[0]))
                if rule.transform == "kmong_videos" and any(request.materials[i].get("purpose") == "intro_video" and media_reference(u,"video") != u for i, u in external_refs):
                    item.block("NEEDS_INPUT", "EXTERNAL_VIDEO_LINK_NOT_MP4_FILE")
                    item.sources = [{"pointer": f"/materials/{i}/url", "quote": u} for i,u in external_refs]
                    return
                if rule.transform == "kmong_videos" and external_refs and not eligible:
                    item.status = "NOT_CONVERTED"
                    item.reason_codes.append("EXTERNAL_VIDEO_LINK_NOT_MP4_FILE")
                    item.sources = [{"pointer": f"/materials/{index}/url", "quote": url} for index, url in external_refs]
                    return
                # Images intended for a gallery must not silently disappear if the format is unsupported.
                if rule.transform != "kmong_videos" and any(
                    reference_slot(material)
                    and str(material.get("media_type", "")).startswith("image/")
                    and material.get("media_type") not in allowed_formats
                    for material in request.materials
                ):
                    item.constraint_results.append({"kind": "file_formats", "result": "FAIL"})
                    item.block("CONFLICT", "FILE_FORMAT_NOT_ALLOWED")
                    return
                if any(request.materials[index].get("integrity_valid") is False for index, _ in eligible):
                    item.constraint_results.append({"kind": "file_formats", "result": "FAIL"})
                    item.block("CONFLICT", "FILE_FORMAT_INVALID")
                    return
                for constraint in rule.constraints:
                    kind, spec = constraint["kind"], constraint["value"]
                    if not eligible:
                        continue
                    if kind == "file_size":
                        sizes = [request.materials[index].get("size_bytes") for index, _ in eligible]
                        unit = {"B": 1, "KB": 1024, "MB": 1024**2}.get(spec["unit"])
                        if unit is None or any(not isinstance(size, int) or size <= 0 for size in sizes):
                            item.constraint_results.append({"kind": kind, "result": "UNKNOWN"})
                            item.block("NEEDS_INPUT", "CONSTRAINT_UNKNOWN")
                            return
                        if ("each_max" in spec and any(size > spec["each_max"] * unit for size in sizes)) or ("total_max" in spec and sum(sizes) > spec["total_max"] * unit):
                            item.constraint_results.append({"kind": kind, "result": "FAIL"})
                            item.block("CONFLICT", "FILE_SIZE_EXCEEDED")
                            return
                        item.constraint_results.append({"kind": kind, "result": "PASS"})
                    if kind == "file_dimensions":
                        for index, _ in eligible:
                            for axis in ("width", "height"):
                                limits = spec.get(axis, {})
                                pixels = request.materials[index].get(axis)
                                if limits and not isinstance(pixels, int):
                                    item.constraint_results.append({"kind": kind, "result": "UNKNOWN"})
                                    item.block("NEEDS_INPUT", "CONSTRAINT_UNKNOWN")
                                    return
                                if limits and not limits.get("min", 0) <= pixels <= limits.get("max", pixels):
                                    item.constraint_results.append({"kind": kind, "result": "FAIL"})
                                    item.block("CONFLICT", "FILE_DIMENSIONS_INVALID")
                                    return
                        item.constraint_results.append({"kind": kind, "result": "PASS"})
                    if kind == "file_formats":
                        item.constraint_results.append({"kind": kind, "result": "PASS"})
                value = [url for _, url in eligible]
                if len(value) > bounds.get("max", len(value)):
                    item.constraint_results.append({"kind": "array_count", "result": "FAIL"})
                    item.block("CONFLICT", "COUNT_EXCEEDED")
                    return
                if len(value) < bounds.get("min", 1):
                    item.constraint_results.append({"kind": "array_count", "result": "FAIL"})
                    item.block("NEEDS_INPUT", "MISSING_FACT")
                    return
                item.constraint_results.append({"kind": "array_count", "result": "PASS"})
                if not value:
                    value = _MISSING
                material_sources = [
                    {"pointer": f"/materials/{index}/url", "quote": url}
                    for index, url in eligible
                ]
            elif rule.transform in {"hiphople_body","hiphopplaya_body","mule_body"}:
                from app.services.lesson.materials import youtube_reference,media_reference
                from html import escape
                value=self._code_value(rule, request.latest)
                if value is not _MISSING:
                    extra=[]
                    for index,material in enumerate(request.materials):
                        if not isinstance(material,dict) or not any(t=="/latest/lesson" or t.startswith("/latest/lesson/") for t in material.get("targets",[]) if isinstance(t,str)):continue
                        raw=material.get("url")
                        if not isinstance(raw,str):continue
                        url=youtube_reference(raw) or media_reference(raw,"video")
                        if url and url not in value and url not in extra:
                            extra.append(url)
                            material_sources.append({"pointer":f"/materials/{index}/url","quote":raw})
                    if extra:
                        if rule.transform=="hiphopplaya_body":
                            value+="<p>영상 참고:<br>"+"<br>".join(f'<a href="{escape(u,quote=True)}">{escape(u)}</a>' for u in extra)+"</p>"
                        else:value+="\n\n영상 참고:\n"+"\n".join(extra)
            elif rule.transform in {"soomgo_profile_photos","soomgo_youtube_urls"}:
                from app.services.lesson.materials import youtube_reference
                eligible=[]
                for i,material in enumerate(request.materials):
                    if not isinstance(material,dict) or not any(t=="/latest" or t.startswith("/latest/") for t in material.get("targets",[]) if isinstance(t,str)):
                        continue
                    url=material.get("url")
                    if rule.transform=="soomgo_youtube_urls":
                        url=youtube_reference(url)
                        if url:eligible.append((i,url))
                    elif isinstance(material.get("media_type"),str) and material["media_type"].startswith("image/"):
                        if isinstance(url,str):eligible.append((i,url))
                if rule.transform=="soomgo_profile_photos" and eligible:
                    item.block("HOLD","CONSTRAINT_UNKNOWN",owner="R03")
                    return
                value=list(dict.fromkeys(v for i,v in eligible)) if eligible else _MISSING
                material_sources=[{"pointer":f"/materials/{i}/url","quote":v} for i,v in eligible]
            elif rule.transform in {"first_lesson_image", "ordered_lesson_files"}:
                allowed_formats = None
                max_size_bytes = None
                if rule.transform == "first_lesson_image":
                    for constraint in rule.constraints:
                        if constraint.get("kind") == "file_formats" and isinstance(
                            constraint.get("value"), list
                        ):
                            allowed_formats = set(constraint["value"])
                        elif constraint.get("kind") == "file_size" and isinstance(
                            constraint.get("value"), dict
                        ):
                            spec = constraint["value"]
                            unit_scale = {"B": 1, "KB": 1024, "MB": 1024 * 1024}.get(
                                spec.get("unit")
                            )
                            if (
                                isinstance(spec.get("each_max"), (int, float))
                                and unit_scale
                            ):
                                max_size_bytes = int(spec["each_max"] * unit_scale)
                    if allowed_formats is None or max_size_bytes is None:
                        item.block("NEEDS_INPUT", "CONSTRAINT_UNKNOWN")
                        return
                eligible = []
                for index, material in enumerate(request.materials):
                    if not isinstance(material, dict):
                        continue
                    targets = material.get("targets", [])
                    if not isinstance(targets, list) or not any(
                        target == "/latest/lesson"
                        or target.startswith("/latest/lesson/")
                        for target in targets
                        if isinstance(target, str)
                    ):
                        continue
                    url = material.get("url")
                    if not isinstance(url, str) or not isinstance(
                        material.get("media_type"), str
                    ):
                        continue
                    if material.get("purpose") == "intro_video":
                        continue  # typed video links are body references; MP4 is not an observed board attachment route
                    if rule.transform == "first_lesson_image":
                        if material["media_type"] not in allowed_formats:
                            continue
                        size = material.get("size_bytes")
                        if not isinstance(size, int) or size > max_size_bytes:
                            continue
                    eligible.append((index, url))
                if rule.transform == "ordered_lesson_files":
                    rank = {"cover_image": 0, "detail_image": 1, "curriculum_image": 2}
                    ordered_typed = iter(sorted((e for e in eligible if request.materials[e[0]].get("purpose") in rank), key=lambda e: rank[request.materials[e[0]]["purpose"]]))
                    eligible = [next(ordered_typed) if request.materials[e[0]].get("purpose") in rank else e for e in eligible]
                if rule.transform == "first_lesson_image":
                    eligible = eligible[:1]
                value = (
                    eligible[0][1]
                    if rule.transform == "first_lesson_image" and eligible
                    else [url for _, url in eligible]
                )
                material_sources = [
                    {"pointer": f"/materials/{index}/url", "quote": url}
                    for index, url in eligible
                ]
                if not value:
                    value = _MISSING
            else:
                if rule.field_id.startswith("KMONG-P08.2.1-") and request.snapshot.reference.get("version", 0) < 17:
                    locations = _resolve_path_values(request.latest, "/lesson/packages[]/schedule[]/location")
                    modes = {v.get("mode") for _, v in locations if isinstance(v, dict)}
                    common = (request.latest or {}).get("lesson", {}).get("platform_source", {}).get("kmong", {}).get("common_location", {})
                    if modes == {"IN_PERSON", "ONLINE"} or (common.get("online") is True and common.get("offline") is True):
                        raise UnresolvedMapping("mixed place rows require corrected V17 reference")
                value = self._code_value(rule, request.latest)
        except UnresolvedMapping:
            item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
            if rule.transform == "kmong_category_3" and (request.latest or {}).get("lesson", {}).get("subject") in _KMONG_TWO_LEVEL_SUBJECTS:
                item.unresolved[-1]["detail"] = "크몽 미디·작곡·편곡은 2차에서 끝납니다. 이 분류의 등록 경로는 아직 확인하지 못했습니다."
            return
        except TransformError:
            item.block("CONFLICT", "FORMAT_INVALID")
            return
        if value is _MISSING or (rule.repeated and value == [] and not rule.required):
            if rule.required:
                item.block("NEEDS_INPUT", "MISSING_FACT")
            else:
                item.status = "NOT_CONVERTED"
            return
        if rule.transform in choice_transforms:
            labels = {
                choice.get("label")
                for choice in choices
                if isinstance(choice, dict) and isinstance(choice.get("label"), str)
            }
            if value not in labels:
                item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
                return
            selected = next(
                (
                    choice
                    for choice in choices
                    if isinstance(choice, dict) and choice.get("label") == value
                ),
                None,
            )
            if selected is not None and isinstance(selected.get("value"), str):
                value = selected["value"]
        item.value = value
        if rule.transform == "kmong_package_setting":
            action = next(
                (action for action in item.reference_value if action.get("value") is value),
                None,
            )
            expected = {
                "target": {"locator": rule.binding["locator"], "property": "checked"},
                "expected": not value,
            }
            if action is None or action.get("requires") != [expected]:
                item.value = None
                item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
                return
            item.requires = action["requires"]
        item.sources = material_sources + [
            {
                "pointer": "/latest" + pointer,
                **({"quote": value} if isinstance(value, str) else {}),
            }
            for path in rule.lesson_paths
            for pointer, value in _resolve_path_values(request.latest, path)
            if value is not None
        ]
        if getattr(request, "purpose", None) is Purpose.UPDATE:
            try:
                applied = self._code_value(rule, (request.applied or {}).get("content"))
            except TransformError:
                applied = _MISSING
            if applied is _MISSING:
                item.applied_diff = "UNKNOWN"
            else:
                item.applied_diff = "SAME" if applied == value else "CHANGED"
                if item.applied_diff == "CHANGED":
                    item.applied_value = applied

    # ---------- value checks (V-09 private info, V-10 HTML, E22 instruction-like, constraints) ----------
    def _check_value(self, item: _Item) -> None:
        value = item.value
        if item.rule.value_type in {"file", "file[]"}:
            return  # MIME/size and order were checked against the pinned Reference in _run_code.
        if item.rule.repeated:
            if not isinstance(value, list) or not value:
                item.block("NEEDS_INPUT", "MISSING_FACT")
                return
            if item.rule.value_type in {"integer", "number"}:
                expected_type = int if item.rule.value_type == "integer" else (int, float)
                if any(
                    isinstance(entry, bool)
                    or not isinstance(entry, expected_type)
                    for entry in value
                ):
                    item.block("CONFLICT", "FORMAT_INVALID")
                    return
                for constraint in item.rule.constraints:
                    if constraint["kind"] == "array_count":
                        checks = [self._constraint(constraint, value)]
                    else:
                        checks = [
                            self._constraint(constraint, entry) for entry in value
                        ]
                    result = (
                        "FAIL"
                        if any(outcome == "FAIL" for outcome, _ in checks)
                        else "UNKNOWN"
                        if any(outcome == "UNKNOWN" for outcome, _ in checks)
                        else "PASS"
                    )
                    code = next(
                        (code for outcome, code in checks if outcome == "FAIL" and code),
                        None,
                    )
                    item.constraint_results.append(
                        {"kind": constraint["kind"], "result": result}
                    )
                    if result == "FAIL":
                        item.block("CONFLICT", code or "FORMAT_INVALID", constraint=constraint)
                    elif result == "UNKNOWN":
                        item.unresolved.append(
                            {
                                "target": item.rule.field_id,
                                "field_name": item.rule.field_name,
                                "reason_code": "CONSTRAINT_UNKNOWN",
                                "owner": "R03",
                                "impact": "업무",
                            }
                        )
                return
            if item.rule.value_type == "boolean":
                if any(not isinstance(entry, bool) for entry in value):
                    item.block("CONFLICT", "FORMAT_INVALID")
                return
            checked = []
            for entry in value:
                if not isinstance(entry, str):
                    item.block("CONFLICT", "FORMAT_INVALID")
                    return
                checked.append(entry)
            normalized = []
            for entry in checked:
                if _EMAIL.search(entry) or _PHONE.search(entry):
                    item.value = None
                    item.block("NEEDS_INPUT", "PRIVATE_INFO_BLOCKED")
                    return
                if _TAG.search(entry):
                    entry = re.sub(r"\s+", " ", _TAG.sub("", entry)).strip()
                    item.status = "NEEDS_CONFIRM"
                    item.reason_codes.append("HTML_SANITIZED")
                if _INSTRUCTION.search(entry):
                    if item.produced_by == "AI":
                        item.block("NEEDS_INPUT", "INSTRUCTION_LIKE_TEXT")
                        return
                    item.status = "NEEDS_CONFIRM"
                    item.reason_codes.append("INSTRUCTION_LIKE_TEXT")
                normalized.append(entry)
            item.value = normalized
            for constraint in item.rule.constraints:
                checks = (
                    [self._constraint(constraint, normalized)]
                    if constraint["kind"] == "array_count"
                    else [self._constraint(constraint, entry) for entry in normalized]
                )
                result = (
                    "FAIL"
                    if any(outcome == "FAIL" for outcome, _ in checks)
                    else "UNKNOWN"
                    if any(outcome == "UNKNOWN" for outcome, _ in checks)
                    else "PASS"
                )
                code = next(
                    (code for outcome, code in checks if outcome == "FAIL" and code),
                    None,
                )
                item.constraint_results.append(
                    {"kind": constraint["kind"], "result": result}
                )
                if result == "FAIL":
                    item.block("CONFLICT", code or "FORMAT_INVALID", constraint=constraint)
                elif result == "UNKNOWN":
                    item.unresolved.append(
                        {
                            "target": item.rule.field_id,
                            "field_name": item.rule.field_name,
                            "reason_code": "CONSTRAINT_UNKNOWN",
                            "owner": "R03",
                            "impact": "업무",
                        }
                    )
            return
        if isinstance(value, str):
            if item.rule.transform != "public_phone" and (
                _EMAIL.search(value) or _PHONE.search(value)
            ):
                item.value = None
                item.block("NEEDS_INPUT", "PRIVATE_INFO_BLOCKED")
                return
            # Preserve only the deterministic, escaped HTML generated by this one code rule.
            generated_playa_html=False
            if item.rule.transform=="hiphopplaya_body" and item.produced_by=="CODE":
                from app.adapters.browser.board import _safe_playa_html
                generated_playa_html=_safe_playa_html(value)
            if _TAG.search(value) and not generated_playa_html:
                value = re.sub(r"\s+", " ", _TAG.sub("", value)).strip()
                item.value = value
                item.status = "NEEDS_CONFIRM"
                item.reason_codes.append("HTML_SANITIZED")
            if _INSTRUCTION.search(value):
                if item.produced_by == "AI":
                    item.block("NEEDS_INPUT", "INSTRUCTION_LIKE_TEXT")
                    return
                item.status = "NEEDS_CONFIRM"
                item.reason_codes.append("INSTRUCTION_LIKE_TEXT")
        for constraint in item.rule.constraints:
            result, code = self._constraint(constraint, item.value)
            item.constraint_results.append(
                {"kind": constraint["kind"], "result": result}
            )
            if result == "FAIL":
                item.block("CONFLICT", code, constraint=constraint)
            elif result == "UNKNOWN":
                item.unresolved.append(
                    {
                        "target": item.rule.field_id,
                        "field_name": item.rule.field_name,
                        "reason_code": "CONSTRAINT_UNKNOWN",
                        "owner": "R03",
                        "impact": "업무",
                    }
                )

    @staticmethod
    def _constraint(c: Json, value: Any) -> tuple[str, str | None]:
        """One DB_Reference_constraint (OpenAPI v17.5) against a prepared value. UNKNOWN when the engine cannot decide:
        page-conditional (`when`), runtime-read choices (`from`), file kinds, or semantics not agreed (string_format)."""
        kind, spec = c["kind"], c["value"]
        if c.get("when"):
            return "UNKNOWN", None
        is_num = isinstance(value, (int, float)) and not isinstance(value, bool)
        if kind == "value_required":
            if spec is not True:
                return "PASS", None
            empty = value is None or (
                isinstance(value, (str, list))
                and not (value.strip() if isinstance(value, str) else value)
            )
            return ("FAIL", "MISSING_FACT") if empty else ("PASS", None)
        if kind == "string_length" and isinstance(value, str):
            # HTML tags are already removed by _check_value, so exclude_html_tags needs no extra step.
            if "min" in spec and len(value) < spec["min"]:
                return "FAIL", "LENGTH_TOO_SHORT"
            if "max" in spec and len(value) > spec["max"]:
                return "FAIL", "LENGTH_EXCEEDED"
            return "PASS", None
        if kind == "number_limits" and is_num:
            if ("min" in spec and value < spec["min"]) or (
                "max" in spec and value > spec["max"]
            ):
                return "FAIL", "NUMBER_OUT_OF_RANGE"
            if "step" in spec:
                base = spec.get("base", spec.get("min"))
                if base is None:
                    return "UNKNOWN", None
                steps = (value - base) / spec["step"]
                if abs(steps - round(steps)) > 1e-9:
                    return "FAIL", "NUMBER_OUT_OF_RANGE"
            return "PASS", None
        if kind == "array_count" and isinstance(value, list):
            if ("max" in spec and len(value) > spec["max"]) or (
                "min" in spec and len(value) < spec["min"]
            ):
                return "FAIL", "COUNT_EXCEEDED"
            return "PASS", None
        if kind == "value_choices" and "values" in spec:
            allowed = [
                e[k] for e in spec["values"] for k in ("label", "value") if k in e
            ]
            return ("PASS", None) if value in allowed else ("FAIL", "VALUE_NOT_ALLOWED")
        if kind == "string_forbidden" and isinstance(value, str):
            hit = value.startswith if spec["match"] == "prefix" else value.__contains__
            return (
                ("FAIL", "FORBIDDEN_TEXT")
                if any(hit(t) for t in spec["values"])
                else ("PASS", None)
            )
        if kind == "string_allowed" and isinstance(value, str):
            scope, allowed = spec.get("scope"), set(spec.get("values", []))
            if scope == "all_characters":
                invalid = any(char not in allowed for char in value)
            elif scope == "punctuation":
                invalid = any(
                    unicodedata.category(char)[0] in {"P", "S"} and char not in allowed
                    for char in value
                )
            else:
                return "UNKNOWN", None
            return ("FAIL", "CHARACTER_NOT_ALLOWED") if invalid else ("PASS", None)
        return "UNKNOWN", None


def _reference_input_action(
    reference: Any, binding: Json | None, *, package_setting: bool = False
) -> Json | None:
    """Resolve a fixed or repeated-pattern candidate binding to one INPUT action."""
    if not isinstance(reference, dict) or not isinstance(binding, dict):
        return None
    page_url, locator = binding.get("page_url"), binding.get("locator")
    if not isinstance(page_url, str) or not isinstance(locator, str):
        return None
    locator_kind = binding.get("locator_kind", "fixed")
    if locator_kind not in {"fixed", "pattern"}:
        locator_kind = "fixed"  # legacy candidate bindings used selector syntax here
    matches = []
    for page in reference.get("pages", []):
        if not isinstance(page, dict) or page.get("page_url") != page_url:
            continue
        for item in page.get("items", []):
            if not isinstance(item, dict) or not isinstance(item.get("locator"), dict):
                continue
            if item["locator"].get(locator_kind) != locator:
                continue
            for action in item.get("actions", []):
                if not isinstance(action, dict) or action.get("type") != "INPUT":
                    continue
                match = dict(action)
                if isinstance(item.get("requires"), list) and "requires" not in match:
                    match["requires"] = item["requires"]
                matches.append(match)
    if package_setting and matches and all(
        action.get("value_type") == "boolean"
        and isinstance(action.get("value"), bool)
        and action.get("constraints") is None
        for action in matches
    ) and len({action["value"] for action in matches}) == len(matches):
        return {"value_type": "boolean", "value": matches}
    return matches[0] if len(matches) == 1 else None
