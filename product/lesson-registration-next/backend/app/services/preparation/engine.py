"""A2 conversion engine framework (R04 v0.8 §12.3 output, statuses and reason codes; AI-RUNTIME A2 gate).

Rules come from an R03 machine format (`r03-conversion-rules/v0`) keyed by platform homepage_url. No platform
rules ship yet: the reviewed 199-rule set is REVIEW_ONLY_NO_EXTERNAL_WRITE against a superseded Reference format
and must be reconciled with V12 and the adopted Reference first. Without rules the engine fails closed
(CONV_RULES_MISSING). Rules without a binding are HOLD (system gap). AI tasks are batched into at most one A2
call per platform; AI answers are candidates checked by code (options / index range / quoted span).
"""

import hashlib
import re
import unicodedata
import uuid
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

from app.ai.runtime import Invocation
from app.ports.types import Purpose
from app.schemas.contract import CONTRACT, ContractViolation
from app.services.operations.digest import canonical_digest
from app.services.preparation.conversion import ConversionRequest, ConversionResult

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


def _integer(values: list[Any]) -> int:
    value = values[0]
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or int(value) != value
    ):
        raise TransformError("not an integer")
    return int(value)


def _package_curriculum(values: list[Any]) -> list[str]:
    packages = values[0]
    if not isinstance(packages, list) or not all(
        isinstance(package, dict) for package in packages
    ):
        raise TransformError("package_curriculum needs a package list")
    result = []
    for package in packages:
        curriculum = package.get("curriculum", {})
        if not isinstance(curriculum, dict):
            raise TransformError("package curriculum must be an object")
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
            parts = [*group_titles, item.get("title"), item.get("description")]
            text = " · ".join(
                part.strip() for part in parts if isinstance(part, str) and part.strip()
            )
            if text:
                result.append(text)
        if not items:
            result.extend(
                group["title"].strip()
                for group in groups
                if isinstance(group, dict)
                and isinstance(group.get("title"), str)
                and group["title"].strip()
            )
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
    return _unique_keyword_match(
        values,
        {
            "음악홍보": (
                "레슨",
                "강의",
                "피아노",
                "기타",
                "드럼",
                "베이스",
                "보컬",
                "작곡",
                "음악",
            ),
            "구인": ("강사 모집", "구인", "채용"),
            "홍보": ("공연", "앨범", "행사"),
        },
    )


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
    return _unique_keyword_match(
        values,
        {
            "베이스레슨": ("베이스", "bass"),
            "드럼레슨": ("드럼", "drum", "타악"),
            "이론/작편곡": ("작곡", "편곡", "화성학", "음악이론", "작편곡"),
            "보컬레슨": ("보컬", "노래", "발성", "vocal"),
            "음향/믹싱/미디": ("음향", "믹싱", "미디", "레코딩", "daw"),
            "건반/피아노": ("피아노", "건반", "keyboard"),
            "기타레슨": ("기타", "일렉기타", "통기타", "guitar"),
            "교환레슨": ("교환레슨", "레슨교환"),
        },
    )


def _prompie_category(values: list[Any]) -> str:
    return _unique_keyword_match(
        values,
        {
            "외국어": ("외국어", "영어", "중국어", "일본어", "한국어", "회화"),
            "스포츠·댄스": ("스포츠", "운동", "댄스", "춤", "요가", "필라테스"),
            "음악": ("음악", "피아노", "보컬", "기타", "드럼", "작곡", "악기"),
            "예술·요리": ("미술", "그림", "공예", "요리", "베이킹", "사진"),
            "실무교육": ("프로그래밍", "코딩", "개발", "엑셀", "실무", "디자인툴"),
            "교과목": ("수학", "국어", "과학", "사회", "물리", "화학", "교과"),
        },
    )


def _prompie_purpose(values: list[Any]) -> str:
    packages, *source_values = values
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("purpose requires one selected package")
    text = _normalized_text(source_values)
    phrases = (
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
    matches = [phrase for phrase in phrases if phrase in text]
    if len(matches) != 1:
        raise UnresolvedMapping("purpose must be explicit and singular")
    return matches[0]


def _prompie_level(values: list[Any]) -> str:
    packages, *source_values = values
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping("level requires one selected package")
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
        for key in ("items", "stages", "classes"):
            rows = curriculum.get(key, [])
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
                parts = [
                    row.get(key) for key in ("day_of_week", "start_time", "end_time")
                ]
                line = " ".join(
                    str(part).strip()
                    for part in parts
                    if isinstance(part, str) and part.strip()
                )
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


def _prompie_intro(values: list[Any]) -> str:
    return _prompie_composition(values, details=False)


def _prompie_details(values: list[Any]) -> str:
    return _prompie_composition(values, details=True)


def _kmong_package_setting(values: list[Any]) -> bool:
    packages = values[0]
    if not isinstance(packages, list) or len(packages) != 1:
        raise UnresolvedMapping(
            "only the observed one-package setting has a confirmed action"
        )
    return False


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
    if len(locations) != len(schedules):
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
        if len(matches) != 1:
            raise UnresolvedMapping(
                "exactly one explicit public link for the role is required"
            )
        return next(iter(matches))

    return transform


DEFAULT_TRANSFORMS: dict[str, Callable[[list[Any]], Any]] = {
    "copy": _copy,
    "join_lines": _join_lines,
    "integer": _integer,
    "package_curriculum": _package_curriculum,
    "join_csv": _join_csv,
    "public_phone": _public_phone,
    "hiphopplaya_category": _hiphopplaya_category,
    "hiphople_lesson_category": _hiphople_lesson_category,
    "public_visibility": _public_visibility,
    "mule_category": _mule_category,
    "prompie_category": _prompie_category,
    "prompie_purpose": _prompie_purpose,
    "prompie_level": _prompie_level,
    "hiphople_price": _hiphople_price,
    "prompie_intro": _prompie_intro,
    "prompie_details": _prompie_details,
    "kmong_package_setting": _kmong_package_setting,
    "first_lesson_image": _request_material_assignment,
    "ordered_lesson_files": _request_material_assignment,
    "single_package_title": _single_package_title,
    "class_count_text": _class_count_text,
    "participant_category": _participant_category,
    "public_location_text": _public_location_text,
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


def _resolve_ai_texts(content: Json | None, pointer: str) -> list[tuple[str, str]]:
    """Resolve simple and `array[]` lesson paths to exact scalar source pointers for A2 evidence."""
    texts = []
    for path, value in _resolve_path_values(content, pointer):
        values = value if isinstance(value, list) else [value]
        for index, entry in enumerate(values):
            if isinstance(entry, str) and entry.strip():
                source_path = f"{path}/{index}" if isinstance(value, list) else path
                texts.append((source_path, entry))
            elif isinstance(entry, (int, float)) and not isinstance(entry, bool):
                source_path = f"{path}/{index}" if isinstance(value, list) else path
                texts.append((source_path, str(entry)))
    return texts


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

    def block(self, status: str, code: str, owner: str = "USER") -> None:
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


class ConversionEngine:
    def __init__(
        self,
        rules,
        ai_runtime=None,
        transforms: dict[str, Callable] = DEFAULT_TRANSFORMS,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
        ai_deadline_seconds: int = 30,
    ):
        self._rules = rules
        self._ai = ai_runtime
        self._transforms = transforms
        self._clock = clock
        self._ai_deadline = ai_deadline_seconds

    def convert(self, request: ConversionRequest) -> ConversionResult:
        def failed(code: str) -> ConversionResult:
            return ConversionResult(
                "FAILED", None, [], [], None, error={"code": code, "retryable": False}
            )

        if request.purpose not in (Purpose.CREATE, Purpose.UPDATE):
            return failed("CONV_OPERATION_NOT_SUPPORTED")
        rule_set = self._rules.get(getattr(request.snapshot, "homepage_url", None))
        if rule_set is None:
            return failed("CONV_RULES_MISSING")

        items: list[_Item] = []
        mapped: set[tuple[str, str]] = set()
        form_pages = {
            rule.binding.get("page_url")
            for rule in rule_set.rules
            if isinstance(rule.binding, dict)
            and isinstance(rule.binding.get("page_url"), str)
        }
        for rule in rule_set.rules:
            is_reference_candidate = (
                isinstance(rule.binding, dict)
                and rule.binding.get("review_status")
                == "candidate_requires_reference_validation"
            )
            action = (
                _reference_input_action(request.snapshot.reference, rule.binding)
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
                    ai_task = (
                        dict(rule.ai_task) if isinstance(rule.ai_task, dict) else None
                    )
                    if (
                        is_reference_candidate
                        and ai_task is not None
                        and ai_task.get("type") == "CHOICE_SELECT"
                    ):
                        # Choice labels are part of the pinned Reference generation, not static rule text.
                        values = next(
                            (
                                c.get("value", {}).get("values")
                                for c in constraints
                                if c.get("kind") == "value_choices"
                                and isinstance(c.get("value"), dict)
                            ),
                            None,
                        )
                        options = []
                        option_values = {}
                        if isinstance(values, list):
                            for entry in values:
                                if not isinstance(entry, dict) or not isinstance(
                                    entry.get("label"), str
                                ):
                                    continue
                                label = entry["label"]
                                if "value" in entry and entry["value"] in (None, ""):
                                    continue  # placeholder choices do not satisfy value_required
                                if label not in options:
                                    options.append(label)
                                if isinstance(entry.get("value"), str):
                                    option_values[label] = entry["value"]
                        if option_values:
                            ai_task["option_values"] = option_values
                        ai_task["options"] = options
                    rule = replace(
                        rule, constraints=tuple(constraints), ai_task=ai_task
                    )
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
        reference = (
            request.snapshot.reference
            if isinstance(request.snapshot.reference, dict)
            else {}
        )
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
                        fingerprint = hashlib.sha256(
                            f"{page_url}\0{locator_kind}\0{locator}".encode()
                        ).hexdigest()[:12]
                        missing = _Item(
                            Rule(
                                field_id=f"UNMAPPED_INPUT:{fingerprint}",
                                field_name="플랫폼 입력 필드",
                                executor="CODE",
                                lesson_paths=(),
                                binding=None,
                            )
                        )
                        missing.block("HOLD", "HOLD_RULE", owner="R03")
                        items.append(missing)
                        unmapped_seen.add(key)
        ai_items = []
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
                self._run_code(item, request)
            else:
                ai_items.append(item)
        if ai_items:
            self._run_ai(ai_items, request)
        for item in items:
            if item.value is not None and item.status in ("READY", "NEEDS_CONFIRM"):
                self._check_value(item)

        unresolved = [u for i in items for u in i.unresolved]
        user_block = any(u["owner"] == "USER" for u in unresolved)
        system_block = any(u["owner"] != "USER" for u in unresolved)
        run_status = "NEEDS_USER" if user_block else "COMPLETED"
        readiness = (
            "NOT_READY"
            if user_block
            else "PREVIEW_ONLY"
            if system_block
            else "READY_FOR_APPROVAL"
        )
        return ConversionResult(
            run_status,
            readiness,
            [i.to_json() for i in items],
            unresolved,
            {"rules_blob": rule_set.digest},
            resolved_target_url=request.target_url
            if request.purpose is Purpose.UPDATE
            else None,
        )

    # ---------- executors ----------
    def _code_value(self, rule: Rule, content: Json | None) -> Any:
        values = []
        for pointer in rule.lesson_paths:
            matches = _resolve_path_values(content, pointer)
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

    def _run_code(self, item: _Item, request: ConversionRequest) -> None:
        rule = item.rule
        choice_transforms = {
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
            if rule.transform in {"first_lesson_image", "ordered_lesson_files"}:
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
                    if rule.transform == "first_lesson_image":
                        if material["media_type"] not in allowed_formats:
                            continue
                        size = material.get("size_bytes")
                        if not isinstance(size, int) or size > max_size_bytes:
                            continue
                    eligible.append((index, url))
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
                value = self._code_value(rule, request.latest)
        except UnresolvedMapping:
            item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
            return
        except TransformError:
            item.block("CONFLICT", "FORMAT_INVALID")
            return
        if value is _MISSING:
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
        if rule.transform == "kmong_package_setting" and (
            item.reference_value is not False
            or not item.requires
            or not any(
                isinstance(requirement, dict)
                and requirement.get("expected") is True
                and requirement.get("target", {}).get("property") == "checked"
                for requirement in item.requires
            )
        ):
            item.value = None
            item.block("NEEDS_INPUT", "MAPPING_UNCONFIRMED")
            return
        item.sources = material_sources or [
            {
                "pointer": "/latest" + pointer,
                **({"quote": value} if isinstance(value, str) else {}),
            }
            for path in rule.lesson_paths
            for pointer, value in _resolve_path_values(request.latest, path)
            if value is not None
        ]
        if request.purpose is Purpose.UPDATE:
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

    def _run_ai(self, items: list[_Item], request: ConversionRequest) -> None:
        sources, tasks, pending = [], [], []
        for item in items:
            task_type = item.rule.ai_task["type"]
            # INDEX_CLASSIFY indices identify credential rows, not option positions.
            # The v0 rule input has no credential-row mapping; do not infer one.
            if task_type == "INDEX_CLASSIFY":
                item.block("HOLD", "HOLD_RULE", owner="R03")
                continue
            if task_type == "CHOICE_SELECT" and not item.rule.ai_task.get("options"):
                item.block("NEEDS_INPUT", "CONSTRAINT_UNKNOWN", owner="R03")
                continue
            texts = []
            for pointer in item.rule.lesson_paths:
                texts.extend(_resolve_ai_texts(request.latest, pointer))
            if not texts:
                item.block("NEEDS_INPUT", "MISSING_FACT")
                continue
            refs = []
            for pointer, text in texts:
                sources.append(
                    {
                        "id": f"s{len(sources)}",
                        "pointer": "/latest" + pointer,
                        "text": text,
                    }
                )
                refs.append(sources[-1]["id"])
            task = {
                "task_id": item.rule.field_id,
                "type": item.rule.ai_task["type"],
                "source_refs": refs,
            }
            if "options" in item.rule.ai_task:
                task["options"] = list(item.rule.ai_task["options"])
            tasks.append(task)
            pending.append(item)
        if not pending:
            return
        result = None
        if self._ai is not None:
            result = self._ai.invoke(
                Invocation(
                    invocation_id=uuid.uuid4().hex,
                    caller="preparation.D2",
                    agent="A2",
                    profile_ref="a2-v0",
                    account_id=request.account_id,
                    payload={
                        "meta": {"purpose": request.purpose.value},
                        "untrusted_sources": sources,
                        "tasks": tasks,
                    },
                    deadline=self._clock() + timedelta(seconds=self._ai_deadline),
                    prerequisite_ok=True,
                )
            )
        answers = (
            self._validated_answers(tasks, result.result)
            if result is not None and result.status == "ok"
            else None
        )
        if answers is None:
            for item in pending:
                item.block("NEEDS_INPUT", "AI_UNAVAILABLE")
            return
        texts = {s["id"]: s for s in sources}
        for item, task in zip(pending, tasks, strict=True):
            grounded = self._grounded(task, answers[task["task_id"]], texts)
            if grounded is None:
                item.block("NEEDS_INPUT", "UNGROUNDED_VALUE")
                continue
            value, evidence = grounded
            if task["type"] == "CHOICE_SELECT":
                value = item.rule.ai_task.get("option_values", {}).get(value, value)
            if item.rule.value_type != "string":
                item.block("CONFLICT", "FORMAT_INVALID")
                continue
            # Evidence itself must not carry private values or instruction-like text.
            if any(
                _EMAIL.search(s["quote"]) or _PHONE.search(s["quote"]) for s in evidence
            ):
                item.block("NEEDS_INPUT", "PRIVATE_INFO_BLOCKED")
                continue
            if any(_INSTRUCTION.search(s["quote"]) for s in evidence):
                item.block("NEEDS_INPUT", "INSTRUCTION_LIKE_TEXT")
                continue
            item.value, item.produced_by = value, "AI"
            item.status = "NEEDS_CONFIRM"
            item.sources = evidence
            if request.purpose is Purpose.UPDATE:
                item.applied_diff = "UNKNOWN"

    @staticmethod
    def _validated_answers(tasks: list[Json], payload: Any) -> dict[str, Json] | None:
        """E25: accept exactly one closed-shape response per requested task."""
        if (
            not isinstance(payload, dict)
            or set(payload) != {"results"}
            or not isinstance(payload["results"], list)
        ):
            return None
        expected = {t["task_id"]: t["type"] for t in tasks}
        fields = {
            "CHOICE_SELECT": {"selected_label", "evidence_quote"},
            "SPAN_QUOTE": {"source_pointer", "quote_span"},
        }
        answers = {}
        for answer in payload["results"]:
            if not isinstance(answer, dict):
                return None
            task_id = answer.get("task_id")
            if (
                not isinstance(task_id, str)
                or task_id not in expected
                or task_id in answers
            ):
                return None
            required = fields.get(expected[task_id])
            if required is None or set(answer) != required | {"task_id"}:
                return None
            if any(
                answer[key] is not None and not isinstance(answer[key], str)
                for key in required
            ):
                return None
            answers[task_id] = answer
        return answers if set(answers) == set(expected) else None

    @staticmethod
    def _grounded(
        task: Json, answer: Json, texts: dict[str, Json]
    ) -> tuple[str, list[Json]] | None:
        """V-01/V-07: verify the exact quote against only this task's supplied sources."""
        allowed = [texts[ref] for ref in task["source_refs"]]
        if task["type"] == "CHOICE_SELECT":
            label, quote = answer["selected_label"], answer["evidence_quote"]
            if (
                not isinstance(label, str)
                or not label.strip()
                or label not in task.get("options", [])
            ):
                return None
            value = label
        elif task["type"] == "SPAN_QUOTE":
            quote, pointer = answer["quote_span"], answer["source_pointer"]
            allowed = [source for source in allowed if source["pointer"] == pointer]
            value = quote
        else:
            return None
        if not isinstance(quote, str) or not quote.strip():
            return None
        evidence = [
            {"pointer": source["pointer"], "quote": quote}
            for source in allowed
            if quote in source["text"]
        ]
        return (value, evidence) if evidence else None

    # ---------- value checks (V-09 private info, V-10 HTML, E22 instruction-like, constraints) ----------
    def _check_value(self, item: _Item) -> None:
        value = item.value
        if item.rule.value_type in {"file", "file[]"}:
            return  # MIME/size and order were checked against the pinned Reference in _run_code.
        if item.rule.repeated:
            if not isinstance(value, list) or not value:
                item.block("NEEDS_INPUT", "MISSING_FACT")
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
                checks = [self._constraint(constraint, entry) for entry in normalized]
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
                    item.block("CONFLICT", code or "FORMAT_INVALID")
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
            if _TAG.search(value):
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
                item.block("CONFLICT", code)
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


def _reference_input_action(reference: Any, binding: Json | None) -> Json | None:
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
    return matches[0] if len(matches) == 1 else None
