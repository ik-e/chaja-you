"""A2 conversion engine framework (R04 v0.8 §12.3 output, statuses and reason codes; AI-RUNTIME A2 gate).

Rules come from an R03 machine format (`r03-conversion-rules/v0`) keyed by platform homepage_url. No platform
rules ship yet: the reviewed 199-rule set is REVIEW_ONLY_NO_EXTERNAL_WRITE against a superseded Reference format
and must be reconciled with V12 and the adopted Reference first. Without rules the engine fails closed
(CONV_RULES_MISSING). Rules without a binding are HOLD (system gap). AI tasks are batched into at most one A2
call per platform; AI answers are candidates checked by code (options / index range / quoted span).
"""

import hashlib
import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from typing import Any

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
                            "enum": ["string", "integer", "number", "boolean", "array"]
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


DEFAULT_TRANSFORMS: dict[str, Callable[[list[Any]], Any]] = {
    "copy": _copy,
    "join_lines": _join_lines,
    "integer": _integer,
    "package_curriculum": _package_curriculum,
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
            "requires": [],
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
            elif action.get("value_type") != rule.value_type:
                item.block("HOLD", "REFERENCE_CONTRACT_MISMATCH", owner="R03")
            else:
                constraints = action.get("constraints", [])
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
                        options = (
                            [
                                entry["label"]
                                for entry in values
                                if isinstance(entry, dict)
                                and isinstance(entry.get("label"), str)
                            ]
                            if isinstance(values, list)
                            else []
                        )
                        ai_task["options"] = options
                    rule = replace(
                        rule, constraints=tuple(constraints), ai_task=ai_task
                    )
                    item = _Item(rule)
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
                item.block("NOT_CONVERTED", "MISSING_FACT")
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
        values = [_resolve(content, p) for p in rule.lesson_paths]
        if all(v is None for v in values):
            return _MISSING
        return self._transforms[rule.transform](values)

    def _run_code(self, item: _Item, request: ConversionRequest) -> None:
        rule = item.rule
        try:
            value = self._code_value(rule, request.latest)
        except TransformError:
            item.block("CONFLICT", "FORMAT_INVALID")
            return
        if value is _MISSING:
            if rule.required:
                item.block("NEEDS_INPUT", "MISSING_FACT")
            else:
                item.status = "NOT_CONVERTED"
            return
        item.value = value
        item.sources = [
            {"pointer": "/latest" + p, **({"quote": v} if isinstance(v, str) else {})}
            for p in rule.lesson_paths
            if (v := _resolve(request.latest, p)) is not None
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
                value = _resolve(request.latest, pointer)
                if isinstance(value, str) and value.strip():
                    texts.append((pointer, value))
                elif isinstance(value, list):
                    texts.extend(
                        (f"{pointer}/{index}", text)
                        for index, text in enumerate(value)
                        if isinstance(text, str) and text.strip()
                    )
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
            if _EMAIL.search(value) or _PHONE.search(value):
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
            matches.extend(
                action
                for action in item.get("actions", [])
                if isinstance(action, dict) and action.get("type") == "INPUT"
            )
    return matches[0] if len(matches) == 1 else None
