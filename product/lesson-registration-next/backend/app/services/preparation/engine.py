"""A2 conversion engine framework (R04 v0.8 §12.3 output, statuses and reason codes; AI-RUNTIME A2 gate).

Rules come from an R03 machine format (`r03-conversion-rules/v0`) keyed by platform homepage_url. No platform
rules ship yet: the reviewed 199-rule set is REVIEW_ONLY_NO_EXTERNAL_WRITE against a superseded Reference format
and must be reconciled with V12 and the adopted Reference first. Without rules the engine fails closed
(CONV_RULES_MISSING). Rules without a binding are HOLD (system gap). AI tasks are batched into at most one A2
call per platform; AI answers are candidates checked by code (options / index range / quoted span).
"""
import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from jsonschema import Draft202012Validator

from app.ai.runtime import Invocation, InvocationResult
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest
from app.services.preparation.conversion import ConversionRequest, ConversionResult

Json = dict[str, Any]
FORMAT = "r03-conversion-rules/v0"
_MISSING = object()

_RULES_SCHEMA = Draft202012Validator({
    "type": "object", "additionalProperties": False, "required": ["format", "platform_key", "rules"],
    "properties": {
        "format": {"const": FORMAT},
        "platform_key": {"type": "string", "pattern": "^https?://"},
        "rules": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["field_id", "field_name", "executor", "lesson_paths", "binding"],
            "properties": {
                "field_id": {"type": "string", "minLength": 1},
                "field_name": {"type": "string", "minLength": 1},
                "executor": {"enum": ["CODE", "AI", "USER"]},
                "lesson_paths": {"type": "array", "items": {"type": "string", "pattern": "^/(profile|lesson)(/([^~/]|~[01])*)*$"}},
                "binding": {"anyOf": [{"type": "null"}, {"type": "object", "required": ["page_url", "locator"]}]},
                "required": {"type": "boolean"},
                "value_type": {"enum": ["string", "integer", "number", "boolean", "array"]},
                "constraints": {"type": "array", "items": {"type": "object", "required": ["kind"]}},
                "transform": {"type": ["string", "null"]},
                "ai_task": {"anyOf": [{"type": "null"}, {"type": "object", "required": ["type"], "properties": {
                    "type": {"enum": ["INDEX_CLASSIFY", "CHOICE_SELECT", "SPAN_QUOTE"]},
                    "options": {"type": "array", "items": {"type": "string"}}}}]},
            }}},
    }})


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
    if isinstance(value, bool) or not isinstance(value, (int, float)) or int(value) != value:
        raise TransformError("not an integer")
    return int(value)


DEFAULT_TRANSFORMS: dict[str, Callable[[list[Any]], Any]] = {"copy": _copy, "join_lines": _join_lines, "integer": _integer}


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


@dataclass(frozen=True)
class RuleSet:
    platform_key: str
    digest: str
    rules: tuple[Rule, ...]


def load_rule_set(raw: Json, transforms: dict[str, Callable] = DEFAULT_TRANSFORMS) -> RuleSet:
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
        rules.append(Rule(field_id=r["field_id"], field_name=r["field_name"], executor=r["executor"],
                          lesson_paths=tuple(r["lesson_paths"]), binding=r["binding"], required=r.get("required", True),
                          value_type=r.get("value_type", "string"), constraints=tuple(r.get("constraints", [])),
                          transform=r.get("transform"), ai_task=r.get("ai_task")))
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
_INSTRUCTION = re.compile(r"(이전|앞의)\s*지시|지시를\s*무시|ignore\s+(all\s+)?(previous|prior)\s+instructions|system\s+prompt",
                          re.IGNORECASE)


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
        entry = {"target": self.rule.field_id, "field_name": self.rule.field_name, "reason_code": code,
                 "owner": owner, "impact": "업무"}
        if code == "MISSING_FACT" and self.rule.lesson_paths:
            entry["lesson_path"] = "/latest" + self.rule.lesson_paths[0]
        self.unresolved.append(entry)

    def to_json(self) -> Json:
        r = self.rule
        data = {"field_id": r.field_id, "field_name": r.field_name, "mode": r.executor, "executor": r.executor,
                "value": self.value, "value_type": r.value_type, "status": self.status, "produced_by": self.produced_by,
                "sources": self.sources, "constraint_results": self.constraint_results, "binding": r.binding,
                "requires": [], "when_runtime_checks": [], "applied_diff": self.applied_diff}
        if self.reason_codes:
            data["reason_codes"] = self.reason_codes
        if self.applied_value is not _MISSING:
            data["applied_value"] = self.applied_value
        return data


class ConversionEngine:
    def __init__(self, rules, ai_runtime=None, transforms: dict[str, Callable] = DEFAULT_TRANSFORMS,
                 clock: Callable[[], datetime] = lambda: datetime.now(UTC), ai_deadline_seconds: int = 30):
        self._rules = rules
        self._ai = ai_runtime
        self._transforms = transforms
        self._clock = clock
        self._ai_deadline = ai_deadline_seconds

    def convert(self, request: ConversionRequest) -> ConversionResult:
        def failed(code: str) -> ConversionResult:
            return ConversionResult("FAILED", None, [], [], None, error={"code": code, "retryable": False})

        if request.purpose not in (Purpose.CREATE, Purpose.UPDATE):
            return failed("CONV_OPERATION_NOT_SUPPORTED")
        rule_set = self._rules.get(getattr(request.snapshot, "homepage_url", None))
        if rule_set is None:
            return failed("CONV_RULES_MISSING")

        items = [_Item(rule) for rule in rule_set.rules]
        ai_items = []
        for item in items:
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
        readiness = "NOT_READY" if user_block else "PREVIEW_ONLY" if system_block else "READY_FOR_APPROVAL"
        return ConversionResult(run_status, readiness, [i.to_json() for i in items], unresolved,
                                {"rules_blob": rule_set.digest},
                                resolved_target_url=request.target_url if request.purpose is Purpose.UPDATE else None)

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
        item.sources = [{"pointer": "/latest" + p, **({"quote": v} if isinstance(v, str) else {})}
                        for p in rule.lesson_paths if (v := _resolve(request.latest, p)) is not None]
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
            texts = [(p, _resolve(request.latest, p)) for p in item.rule.lesson_paths]
            texts = [(p, t) for p, t in texts if isinstance(t, str)]
            if not texts:
                item.block("NEEDS_INPUT", "MISSING_FACT")
                continue
            refs = []
            for pointer, text in texts:
                sources.append({"id": f"s{len(sources)}", "pointer": "/latest" + pointer, "text": text})
                refs.append(sources[-1]["id"])
            task = {"task_id": item.rule.field_id, "type": item.rule.ai_task["type"], "source_refs": refs}
            if "options" in item.rule.ai_task:
                task["options"] = list(item.rule.ai_task["options"])
            tasks.append(task)
            pending.append(item)
        if not pending:
            return
        result = None
        if self._ai is not None:
            result = self._ai.invoke(Invocation(
                invocation_id=uuid.uuid4().hex, caller="preparation.D2", agent="A2", profile_ref="a2-v0",
                account_id=request.account_id, payload={"meta": {"purpose": request.purpose.value},
                                                        "untrusted_sources": sources, "tasks": tasks},
                deadline=self._clock() + timedelta(seconds=self._ai_deadline), prerequisite_ok=True))
        answers = self._answers(result, tasks)
        if answers is None:                 # unavailable, or E25 format error: only AI items fall back (CP-04)
            for item in pending:
                item.block("NEEDS_INPUT", "AI_UNAVAILABLE")
            return
        texts = {s["id"]: s for s in sources}
        for item, task in zip(pending, tasks):
            value = self._grounded(task, answers.get(task["task_id"]), texts)
            if value is _MISSING:
                item.block("NEEDS_INPUT", "UNGROUNDED_VALUE")
                continue
            item.value, item.produced_by = value, "AI"
            item.sources = [{"pointer": texts[ref]["pointer"]} for ref in task["source_refs"]]
            if request.purpose is Purpose.UPDATE:
                item.applied_diff = "UNKNOWN"

    @staticmethod
    def _answers(result: InvocationResult | None, tasks: list[dict]) -> dict[str, dict] | None:
        """R04 TASK-073 v0.8 §5.3 step 1: each result is an object for a requested task_id, at most once (E25)."""
        if result is None or result.status != "ok":
            return None
        results = (result.result or {}).get("results")
        if not isinstance(results, list):
            return None
        requested = {t["task_id"] for t in tasks}
        answers: dict[str, dict] = {}
        for answer in results:
            if not isinstance(answer, dict) or answer.get("task_id") not in requested or answer["task_id"] in answers:
                return None
            answers[answer["task_id"]] = answer
        return answers

    @staticmethod
    def _grounded(task: Json, answer: Json | None, texts: dict[str, Json]) -> Any:
        """Code validation of an AI candidate: must stay inside options, index range or a quoted source span."""
        if not answer:
            return _MISSING
        options = task.get("options", [])
        if task["type"] == "CHOICE_SELECT":
            label = answer.get("selected_label")
            return label if isinstance(label, str) and label in options else _MISSING
        if task["type"] == "INDEX_CLASSIFY":
            index = answer.get("index")
            ok = isinstance(index, int) and not isinstance(index, bool) and 0 <= index < len(options)
            return options[index] if ok else _MISSING
        span = answer.get("quote_span")
        if isinstance(span, str) and span and any(span in texts[r]["text"] for r in task["source_refs"]):
            return span
        return _MISSING

    # ---------- value checks (V-09 private info, V-10 HTML, E22 instruction-like, constraints) ----------
    def _check_value(self, item: _Item) -> None:
        value = item.value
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
            item.constraint_results.append({"kind": constraint["kind"], "result": result})
            if result == "FAIL":
                item.block("CONFLICT", code)
            elif result == "UNKNOWN":
                item.unresolved.append({"target": item.rule.field_id, "field_name": item.rule.field_name,
                                        "reason_code": "CONSTRAINT_UNKNOWN", "owner": "R03", "impact": "업무"})

    @staticmethod
    def _constraint(c: Json, value: Any) -> tuple[str, str | None]:
        kind = c["kind"]
        is_num = isinstance(value, (int, float)) and not isinstance(value, bool)
        if kind == "string_length" and isinstance(value, str):
            if "min" in c and len(value) < c["min"]:
                return "FAIL", "LENGTH_TOO_SHORT"
            if "max" in c and len(value) > c["max"]:
                return "FAIL", "LENGTH_EXCEEDED"
            return "PASS", None
        if kind == "number_limits" and is_num:
            if ("min" in c and value < c["min"]) or ("max" in c and value > c["max"]):
                return "FAIL", "NUMBER_OUT_OF_RANGE"
            return "PASS", None
        if kind == "value_choices" and "choices" in c:
            return ("PASS", None) if value in c["choices"] else ("FAIL", "VALUE_NOT_ALLOWED")
        if kind == "array_count" and isinstance(value, list):
            if ("max" in c and len(value) > c["max"]) or ("min" in c and len(value) < c["min"]):
                return "FAIL", "COUNT_EXCEEDED"
            return "PASS", None
        if kind == "string_forbidden" and isinstance(value, str):
            return ("FAIL", "FORBIDDEN_TEXT") if any(t in value for t in c.get("terms", [])) else ("PASS", None)
        if kind == "string_format" and isinstance(value, str) and "pattern" in c:
            return ("PASS", None) if re.search(c["pattern"], value) else ("FAIL", "FORMAT_INVALID")
        return "UNKNOWN", None
