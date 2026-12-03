"""Conservative I2 preparation over injected extraction candidates.

The extractor is deliberately injected. Its candidates are untrusted: only
verbatim free text may pass without a separate answer, subject to final review.
"""
from __future__ import annotations

import copy
import hashlib
import re
from typing import Any, Protocol

from contracts.canonical import json_digest
from contracts.interfaces import PortFailure
from contracts.validation import ContractViolation, SchemaCatalog

from .openai_extractor import ExtractorResponseError


class Extractor(Protocol):
    def extract(self, source_text: str, fields: list[dict]) -> list[dict]: ...


def _failure(code: str, message: str) -> PortFailure:
    return PortFailure({"code": code, "message": message})


def _id(prefix: str, field: str) -> str:
    return prefix + "-" + hashlib.sha256(field.encode("utf-8")).hexdigest()[:20]


def _literal(value: Any, quote: str) -> bool:
    # Semantic conversions and composite guesses require a user answer.
    if type(value) is str:
        return bool(value.strip()) and value in quote
    if type(value) is int:
        numbers = re.findall(r"(?<![\d,])(?:\d{1,3}(?:,\d{3})+|\d+)(?![\d,])", quote)
        return any(str(value) == number.replace(",", "") for number in numbers)
    return False


def _vat_excluded(quote: str) -> bool:
    """Recognize explicit exclusions in evidence, never infer inclusion."""
    tax = r"(?:vat|부가\s*가치세|부가세)"
    excluded = r"(?:별도|불포함|미포함|제외)"
    return bool(re.search(tax + r"\s*[:：]?\s*" + excluded, quote, re.IGNORECASE)
                or re.search(excluded + r"\s*[:：]?\s*" + tax, quote, re.IGNORECASE))


def _numeric_unit(field: str, value: Any, quote: str) -> bool:
    """Accept numeric evidence only when its unit occurs next to the number."""
    key = field.rsplit("/", 1)[-1]
    units = {"amount_vat_included_krw": "원", "minutes_per_session": "분",
             "sessions": "회", "work_days": "일", "revision_count": "회"}
    if key not in units:
        return True
    if type(value) is not int or value < 0:
        return False
    number = rf"(?:{re.escape(str(value))}|{re.escape(format(value, ','))})"
    occurrence = r"(?<![\d,])" + number + r"\s*" + units[key]
    if key == "revision_count":
        occurrence = r"수정[^\n]{0,24}" + occurrence
    return bool(re.search(occurrence, quote))


def _direct_text(field: str, value: Any, quote: str, source_text: str) -> bool:
    labels = {"/title": r"제목", "/description": r"(?:소개|설명)",
              "/process": r"(?:서비스\s*제공\s*)?절차", "/preparation": r"준비\s*(?:사항|물)"}
    if field not in labels or not isinstance(value, str):
        return False
    # Literal occurrence alone does not prove its role: a model can turn a
    # description into an invented title. Require an adjacent source label.
    pattern = labels[field] + r"(?:은|는|:|：)\s*" + re.escape(value) + r"(?:입니다)?(?:[.!?\n]|$)"
    return value in quote and bool(re.search(pattern, source_text))


class PreparationProvider:
    """I2 implementation for pinned mock profiles and an injected extractor."""

    def __init__(self, catalog: SchemaCatalog, extractor: Extractor):
        self.catalog = catalog
        self.extractor = extractor

    def prepare(self, request: dict) -> dict:
        try:
            self.catalog.named("PrepareInput", request)
        except ContractViolation:
            raise _failure("INVALID_REQUEST", "준비 입력 형식을 확인해 주세요.") from None
        self._check_profile(request["profile"])
        fields = {"/" + item["key"]: item for item in request["profile"]["fields"]}
        try:
            candidates = self.extractor.extract(
                request["source"]["raw_text"], copy.deepcopy(request["profile"]["fields"])
            )
        except ExtractorResponseError:
            raise _failure("RUNTIME_ERROR", "준비 모델 응답을 확인해 주세요.") from None
        except Exception:
            raise _failure("MODEL_UNAVAILABLE", "준비 모델을 사용할 수 없습니다.") from None
        if not isinstance(candidates, list):
            raise _failure("RUNTIME_ERROR", "준비 모델 응답 형식을 확인해 주세요.")

        suggestions: dict[str, list[dict]] = {}
        nested_suggestions: dict[str, list[dict]] = {}
        unrecognized_fields: set[str] = set()
        unclear_units: set[str] = set()
        source_text = request["source"]["raw_text"]
        for candidate in candidates:
            if not isinstance(candidate, dict) or set(candidate) != {"field", "value", "quote"}:
                raise _failure("RUNTIME_ERROR", "준비 모델 응답 형식을 확인해 주세요.")
            field, value, quote = candidate["field"], candidate["value"], candidate["quote"]
            if not isinstance(field, str) or not isinstance(quote, str):
                raise _failure("RUNTIME_ERROR", "준비 모델의 항목을 확인해 주세요.")
            # Some structured-output models return a profile key without the
            # leading JSON Pointer slash. Canonicalize only that syntax; unknown
            # fields still fail closed below.
            if not field.startswith("/"):
                field = "/" + field
            alias = re.fullmatch(r"(/packages/[0-2])/(price|amount_vat_excluded_krw)", field)
            if alias and (alias[2] == "price" or _vat_excluded(quote)):
                # Preserve a numeric source price as evidence only: VAT is not
                # inferred. An explicitly excluded price triggers conflict.
                field = alias[1] + "/amount_vat_included_krw"
            nested = (request["profile"]["value_contract_ref"] == "kmong.service_listing.mock.v2"
                      and re.fullmatch(r"/packages/[0-2]/(?:amount_vat_included_krw|minutes_per_session|sessions|work_days|revision_count|period)", field))
            if field not in fields and not nested:
                # Do not expose arbitrary model output or discard other valid
                # evidence. The unknown candidate still blocks readiness.
                unrecognized_fields.add("/packages" if field.startswith("/packages/") and "/packages" in fields else "/")
                continue
            if not quote or quote not in source_text or not _literal(value, quote):
                # An unsupported guess is never copied to the result.
                continue
            if nested and not _numeric_unit(field, value, quote):
                unclear_units.add(field)
                continue
            (nested_suggestions if nested else suggestions).setdefault(field, []).append(candidate)

        answers: dict[str, list[dict]] = {}
        nested_answers: dict[str, list[dict]] = {}
        unsupported = []
        for answer in request["answers"]:
            nested = (request["profile"]["value_contract_ref"] == "kmong.service_listing.mock.v2"
                      and re.fullmatch(r"/packages/[0-2]/(?:amount_vat_included_krw|minutes_per_session|sessions|work_days|revision_count|period)", answer["field"]))
            if nested:
                nested_answers.setdefault(answer["field"], []).append(answer)
            elif answer["field"] not in fields:
                unsupported.append(answer["field"])
            else:
                answers.setdefault(answer["field"], []).append(answer)

        result: dict[str, Any] = {"ready": False, "values": {}, "facts": [], "issues": [], "provenance": []}
        for field in sorted(unrecognized_fields):
            result["issues"].append({"issue_id": _id("unsupported-model", field), "field": field,
                                     "code": "unsupported", "message": "지원하지 않는 모델 항목을 확인해 주세요.",
                                     "blocking": True})
        for field in sorted(unclear_units):
            result["issues"].append({"issue_id": _id("unit", field), "field": field,
                                     "code": "rule_unverified", "message": "원문의 숫자와 단위를 확인해 주세요.",
                                     "blocking": True})
        for field in sorted(set(unsupported)):
            result["issues"].append({"issue_id": _id("unsupported", field), "field": field,
                                     "code": "unsupported", "message": "세부 항목 수정은 확인이 필요합니다.",
                                     "blocking": True})
        for field, descriptor in fields.items():
            proposed = suggestions.get(field, [])
            given = answers.get(field, [])
            distinct = []
            for item in proposed + given:
                if not any(item["value"] == value and type(item["value"]) is type(value) for value in distinct):
                    distinct.append(item["value"])
            if len(distinct) > 1:
                for index, candidate in enumerate(proposed):
                    result["facts"].append({"fact_id": _id("source", field + str(index)), "path": field,
                                            "value": candidate["value"],
                                            "origin": {"kind": "source", "ref": request["source"]["source_id"],
                                                       "locator": candidate["quote"]}})
                for index, answer in enumerate(given):
                    result["facts"].append({"fact_id": _id("answer", field + str(index)), "path": field,
                                            "value": answer["value"],
                                            "origin": {"kind": "answer", "ref": answer["answer_id"],
                                                       "locator": field}})
                result["issues"].append({"issue_id": _id("conflict", field), "field": field,
                                         "code": "conflict", "message": "서로 다른 값이 있어 확인이 필요합니다.",
                                         "blocking": True})
                continue
            if given:
                answer = given[-1]
                fact_id = _id("answer", field)
                result["facts"].append({"fact_id": fact_id, "path": field, "value": answer["value"],
                                        "origin": {"kind": "answer", "ref": answer["answer_id"], "locator": field}})
                result["values"][descriptor["key"]] = copy.deepcopy(answer["value"])
                result["provenance"].append({"field": field, "kind": "user_choice", "fact_refs": [fact_id]})
            elif proposed:
                candidate = proposed[0]
                fact_id = _id("source", field)
                result["facts"].append({"fact_id": fact_id, "path": field, "value": candidate["value"],
                                        "origin": {"kind": "source", "ref": request["source"]["source_id"],
                                                   "locator": candidate["quote"]}})
                # Literal free text can be presented in the final review without
                # asking the user to approve the same content twice. Enum,
                # numeric and composite mappings still need an explicit answer.
                if _direct_text(field, candidate["value"], candidate["quote"], source_text):
                    result["values"][descriptor["key"]] = candidate["value"]
                    result["provenance"].append({"field": field, "kind": "direct", "fact_refs": [fact_id]})
                else:
                    result["issues"].append({"issue_id": _id("confirm", field), "field": field,
                                             "code": "rule_unverified", "message": "원문에서 찾은 값을 확인해 주세요.",
                                             "blocking": True})
            elif descriptor["requirement"] == "required":
                result["issues"].append({"issue_id": _id("missing", field), "field": field,
                                         "code": "missing", "message": descriptor["label"] + "을 확인해 주세요.",
                                         "blocking": True})

        # Apply an explicit leaf answer only when the complete parent was also
        # supplied in this request. Never reconstruct missing siblings.
        for field, given in nested_answers.items():
            parts = field.split("/")
            packages = result["values"].get("packages")
            index, key = int(parts[2]), parts[3]
            valid_parent = (isinstance(packages, list) and index < len(packages)
                            and isinstance(packages[index], dict) and key in packages[index])
            values = []
            for item in given:
                if not any(type(item["value"]) is type(v) and item["value"] == v for v in values):
                    values.append(item["value"])
            if not valid_parent or len(values) != 1 or type(values[0]) is not type(packages[index][key]):
                code = "conflict" if len(values) > 1 else "unsupported"
                result["issues"].append({"issue_id": _id(code, field), "field": field,
                                         "code": code, "message": "패키지의 기존 값과 수정값을 확인해 주세요.",
                                         "blocking": True})
                continue
            answer = given[-1]
            fact_id = _id("answer", field)
            result["facts"].append({"fact_id": fact_id, "path": field, "value": answer["value"],
                                    "origin": {"kind": "answer", "ref": answer["answer_id"], "locator": field}})
            packages[index][key] = copy.deepcopy(answer["value"])
            result["provenance"].append({"field": field, "kind": "user_choice", "fact_refs": [fact_id]})

        for field, candidates in nested_suggestions.items():
            distinct = []
            for index, candidate in enumerate(candidates):
                if not any(candidate["value"] == value and type(candidate["value"]) is type(value)
                           for value in distinct):
                    distinct.append(candidate["value"])
                result["facts"].append({"fact_id": _id("nested-source", field + ":" + str(index)),
                                        "path": field, "value": candidate["value"],
                                        "origin": {"kind": "source", "ref": request["source"]["source_id"],
                                                   "locator": candidate["quote"]}})
            parts = field.split("/")
            packages = result["values"].get("packages")
            parent_value = None
            has_parent_value = False
            if isinstance(packages, list) and int(parts[2]) < len(packages):
                package = packages[int(parts[2])]
                if isinstance(package, dict) and parts[3] in package:
                    parent_value = package[parts[3]]
                    has_parent_value = True
            conflict = len(distinct) > 1 or (has_parent_value and any(
                type(value) is not type(parent_value) or value != parent_value for value in distinct))
            # A VAT-exclusive amount cannot be treated as the same numeric
            # VAT-inclusive price merely because the digits match.
            if parts[3] == "amount_vat_included_krw" and has_parent_value:
                conflict = conflict or any(_vat_excluded(candidate["quote"]) for candidate in candidates)
            if conflict or not has_parent_value:
                result["issues"].append({"issue_id": _id("conflict" if conflict else "confirm", field),
                                         "field": field, "code": "conflict" if conflict else "rule_unverified",
                                         "message": "패키지의 원문과 입력값을 확인해 주세요.", "blocking": True})

        # The model may omit a crucial source fact altogether. Independently
        # flag obvious VAT exclusions and alternative won amounts; do not
        # guess which package or price the phrase belongs to.
        if isinstance(result["values"].get("packages"), list):
            uncertain_source = (_vat_excluded(source_text) or bool(re.search(
                r"\d[\d,]*\s*원\s*(?:또는|혹은|/)\s*\d[\d,]*\s*원", source_text)))
            existing_price_block = any(i["blocking"] and i["field"].startswith("/packages")
                                       for i in result["issues"])
            if uncertain_source and not existing_price_block:
                result["issues"].append({"issue_id": _id("unverified", "/packages"), "field": "/packages",
                                         "code": "rule_unverified", "message": "원문의 가격 또는 VAT 조건을 확인해 주세요.",
                                         "blocking": True})

        if (request["profile"]["value_contract_ref"] == "kmong.service_listing.mock.v2"
                and result["values"].get("delivery") == "offline"
                and "region" not in result["values"]):
            result["issues"].append({"issue_id": _id("missing", "/region"), "field": "/region",
                                     "code": "missing", "message": "오프라인 레슨 지역을 확인해 주세요.",
                                     "blocking": True})
        if not result["issues"]:
            entry = next(item for item in self.catalog.profiles["profiles"]
                         if item["id"] == request["profile"]["value_contract_ref"])
            definitions = copy.deepcopy(self.catalog.schema["$defs"])
            definitions.update(copy.deepcopy(entry.get("value_defs", {})))
            value_schema = {"$schema": self.catalog.schema["$schema"], "$defs": definitions,
                            **copy.deepcopy(entry["value_schema"])}
            validator = self.catalog.cls(value_schema, format_checker=self.catalog.format_checker,
                                         registry=self.catalog.registry)
            invalid_fields = set()
            for error in validator.iter_errors(result["values"]):
                if error.path:
                    invalid_fields.add("/" + str(error.path[0]))
                elif error.validator == "required" and isinstance(error.instance, dict):
                    invalid_fields.update("/" + key for key in error.validator_value if key not in error.instance)
                else:
                    invalid_fields.add("/")
            for field in sorted(invalid_fields):
                result["issues"].append({"issue_id": _id("invalid", field), "field": field,
                                         "code": "invalid", "message": "플랫폼 입력 조건을 확인해 주세요.",
                                         "blocking": True})
            if not result["issues"] and entry["id"] == "kmong.service_listing.mock.v2":
                values = result["values"]
                rules = entry["fixture_rules"]
                invalid_mock_fields = set()
                if values["category_path"] not in rules["category_paths"]:
                    invalid_mock_fields.add("/category_path")
                if sorted(package["tier"] for package in values["packages"]) != sorted(rules["tiers"]):
                    invalid_mock_fields.add("/packages")
                package_rules = {"work_days": "work_days", "revision_count": "revision_counts",
                                 "minutes_per_session": "minutes", "sessions": "sessions", "period": "periods"}
                for index, package in enumerate(values["packages"]):
                    for key, rule in package_rules.items():
                        if package[key] not in rules[rule]:
                            field = f"/packages/{index}/minutes_per_session" if key == "minutes_per_session" else "/packages"
                            invalid_mock_fields.add(field)
                if "region" in values and [values["region"]["region_key"], values["region"]["district_key"]] not in rules["region_pairs"]:
                    invalid_mock_fields.add("/region")
                if any([asset["width"], asset["height"]] != rules["exact_image_size"] for asset in values["main_images"]):
                    invalid_mock_fields.add("/main_images")
                for field in sorted(invalid_mock_fields):
                    result["issues"].append({"issue_id": _id("invalid-mock", field), "field": field,
                                             "code": "invalid",
                                             "message": ("회당 수업 시간을 확인해 주세요."
                                                         if field.endswith("/minutes_per_session")
                                                         else "모의 플랫폼의 선택 조건을 확인해 주세요."),
                                             "blocking": True})
                # A complete user answer explicitly uses the VAT-inclusive
                # contract fields. Source-only prices are never promoted into
                # a package and source/answer conflicts remain blocking above.
            result["ready"] = not result["issues"]
        try:
            self.catalog.named("Preparation", result)
        except ContractViolation:
            raise _failure("RUNTIME_ERROR", "준비 결과 형식을 확인해 주세요.") from None
        return result

    def _check_profile(self, profile: dict) -> None:
        matches = [entry for entry in self.catalog.profiles["profiles"]
                   if entry["id"] == profile["value_contract_ref"] and entry["environment"] == "mock"]
        if len(matches) != 1:
            raise _failure("PROFILE_CHANGED", "지원되는 모의 프로필을 확인해 주세요.")
        entry = matches[0]
        ref = {key: entry[key] for key in ("platform", "object_kind", "version", "environment")}
        expected = {"ref": ref, "routes": entry["routes"], "fields": entry["fields"],
                    "prohibitions": entry["prohibitions"], "steps": entry["steps"],
                    "goal": entry["goal"], "value_contract_ref": entry["id"],
                    "evidence_ids": entry["evidence_ids"]}
        expected["ref"] = {**ref, "digest": json_digest(expected)}
        if profile != expected:
            raise _failure("PROFILE_CHANGED", "등록 프로필이 변경되었습니다.")
