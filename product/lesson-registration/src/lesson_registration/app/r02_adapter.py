"""R02 preparation module (PreparationProvider) behind R03's preparation port (I2). CANDIDATE: needs R02's ACK (IF-03).

R03 builds R02's PrepareInput from what it owns and maps R02's result back; it never invents a value:
  - source.raw_text is the exact LATEST content rendered line by line ("key: value", keys sorted), so R02's
    extractor sees only what the instructor saved; with no LATEST it is a fixed neutral sentence with no facts.
  - answers are the instructor's work-only answers; ``platform.<key>`` becomes R02's ``/<key>``. Answers for other
    catalog keys (lesson.*) are not R02 answers: they are part of the LATEST source.
  - each R02 issue becomes a PreparationIssue whose ``field_path`` is R02's ``field`` unchanged (a JSON Pointer such as
    /packages/0/minutes_per_session). v0.3 PreparationIssue has no message text: the screen shows its own wording for
    (code, field_path). ``field_key`` is ``platform.<top-level field>`` (/packages/0/... -> platform.packages) only
    when that key exists in the v0.3 catalog: PreparationIssue.field_key is a closed enum, so a key the catalog lacks
    (today platform.region) cannot be sent and the issue carries field_path alone until the catalog adds it.
    The detailed position always stays in ``field_path``.
  - ready Kmong values with traceable work answers are projected into the v0.3 review.
    The full typed values, including package periods, are bound into the information digest and frozen at acceptance.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
import re

from contracts.interfaces import PortFailure

from .errors import AppError

PLATFORM_SELECTOR = {"PL01": "kmong"}
# PreparationIssue.field_key is a closed enum in v0.3. Of Kmong's profile fields only platform.packages is in it
# (platform.region, .title ... are not), so only these keys may be sent. Add a key here when R01's catalog adds it.
ISSUE_FIELD_KEYS = frozenset({"platform.packages"})
_NEUTRAL_TEXT = "입력 원본 없음"
_FAILURE = {"MODEL_UNAVAILABLE": "MODEL_UNAVAILABLE", "INVALID_REQUEST": "RUNTIME_ERROR",
            "RUNTIME_ERROR": "RUNTIME_ERROR"}


def _digest(value):
    raw = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return sha256(raw.encode("utf-8")).hexdigest()


def has_unconfirmed_kmong_image_rights(intent, prepared):
    """Check the image references that would be submitted for first registration."""
    if (intent.get("platform_id"), intent.get("operation"), intent.get("goal_key")) != (
            "PL01", "REGISTER", "kmong.product"):
        return False
    images = (prepared or {}).get("main_images")
    return isinstance(images, list) and any(
        not isinstance(image, dict) or image.get("rights_confirmed") is not True for image in images)


# Mirror the explicitly MOCK-only rule in fixtures/platforms/kmong/mock_kmong.py.
# The real platform's title character rule is unverified. Do not promote this to LIVE.
_KMONG_MOCK_TITLE_CHARS = re.compile(r"^[0-9A-Za-z가-힣ㄱ-ㅎㅏ-ㅣ +\-#/.():]+$")


def has_invalid_kmong_mock_title(intent, prepared, environment):
    """Reject the deterministic fixture character violation before acceptance."""
    if environment != "MOCK" or (intent.get("platform_id"), intent.get("operation"), intent.get("goal_key")) != (
            "PL01", "REGISTER", "kmong.product"):
        return False
    title = (prepared or {}).get("title")
    return isinstance(title, str) and bool(title) and not bool(
        _KMONG_MOCK_TITLE_CHARS.match(title.replace("\r\n", "\n")))


def _review_packages(packages):
    return [
        {
            "key": package["tier"],
            "title": package["title"],
            "description": package["description"],
            "price": {
                "amount": package["amount_vat_included_krw"],
                "currency": "KRW",
                "basis": "PACKAGE",
                "tax": "INCLUDED",
                "sessions": package["sessions"],
                "minutes_per_session": package["minutes_per_session"],
            },
            "work_days": package["work_days"],
            "revision_count": package["revision_count"],
        }
        for package in packages
    ]


def _kmong_review_values(prepared, work_answers):
    """Project prepared values only when their contributing work answers can be identified."""
    answers = {key: field["value"] for key, field in work_answers.items() if field.get("presence") == "VALUE"}
    packages = prepared.get("packages") or []
    entries = (
        ("lesson.title", "/title", prepared.get("title"), ("title",)),
        ("lesson.description", "/description", prepared.get("description"), ("description",)),
        ("platform.category", "/category_path", prepared.get("category_path"), ("category_path",)),
        ("lesson.delivery", "/delivery", {"mode": prepared.get("delivery"), "recruitment": prepared.get("recruitment")},
         ("delivery", "recruitment")),
        ("lesson.procedure", "/process", [prepared.get("process")], ("process",)),
        ("lesson.client_preparation", "/preparation", [prepared.get("preparation")], ("preparation",)),
        ("platform.packages", "/packages", _review_packages(packages), ("packages",)),
    )
    values, provenance = [], {}
    for key, path, value, fields in entries:
        if not value or any(prepared.get(field) is None or answers.get("platform." + field) != prepared[field]
                            for field in fields):
            continue
        values.append({"field_key": key, "path": path, "presence": "VALUE", "value": value})
        provenance[key] = [{"source": "WORK", "source_path": "/platform." + field} for field in fields]
    return values, provenance


def _assert_kmong_scope_bindings(prepared, work_answers):
    """Never approve a provider-rewritten address or image reference as if it were the user's input."""
    for key in ("region", "main_images"):
        answer = work_answers.get("platform." + key)
        if answer is None or answer.get("presence") != "VALUE":
            continue
        if prepared.get(key) != answer.get("value"):
            raise AppError("VALIDATION_FAILED", "주소 공개 범위 또는 승인 이미지가 준비값과 일치하지 않습니다.",
                           issues=[{"code": "binding_mismatch", "field_path": "/" + key}])


class R02PreparationAdapter:
    def __init__(self, provider, knowledge, *, issue_field_keys=ISSUE_FIELD_KEYS, clock=None):
        self.provider, self.knowledge = provider, knowledge
        self.issue_field_keys = frozenset(issue_field_keys)
        self.clock = clock or (lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    # ---- R03 -> R02 --------------------------------------------------------
    @staticmethod
    def render(latest):
        """The saved LATEST content as plain lines. Nothing is added, summarised or defaulted."""
        if latest is None:
            return _NEUTRAL_TEXT
        lines = []
        for key, field in sorted(latest["content"]["common"].items()):
            if isinstance(field, dict) and field.get("presence") == "VALUE":
                value = field["value"]
                lines.append(f"{key}: {value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}")
        return "\n".join(lines) or _NEUTRAL_TEXT

    @staticmethod
    def answers(work_answers, profile_keys):
        out = []
        for key in sorted(work_answers):
            field = work_answers[key]
            if not key.startswith("platform.") or field.get("presence") != "VALUE":
                continue
            profile_key = key[len("platform."):]
            if profile_key in profile_keys:
                out.append({"answer_id": "answer-" + profile_key, "field": "/" + profile_key,
                            "value": field["value"]})
        return out

    # ---- the port ------------------------------------------------------------
    def prepare(self, request):
        intent, rule, latest = request["intent"], request["rule"], request["latest"]
        selector = PLATFORM_SELECTOR.get(intent["platform_id"])
        resolved = None if selector is None else self.knowledge.resolve(selector)
        if resolved is None or resolved["status"] != "supported":
            raise AppError("UNSUPPORTED_TARGET", "지원하지 않는 목표입니다.")
        profile = resolved["profile"]
        revision = "0" if latest is None else str(latest["revision"])
        r02_request = {
            "source": {"source_id": "source-r" + revision, "raw_text": self.render(latest), "asset_refs": [],
                       "created_at": self.clock()},
            "profile": profile,
            "answers": self.answers(request["answers"], {f["key"] for f in profile["fields"]})}
        try:
            result = self.provider.prepare(r02_request)
        except PortFailure as exc:
            code = _FAILURE.get(exc.error.get("code"), "RUNTIME_ERROR")
            raise AppError(code, ("정보 준비에 실패했습니다. 이번 입력은 저장되지 않았고 이전에 저장된 내용은 그대로입니다. "
                                  "화면의 입력을 유지한 채 다시 시도해 주세요.")) from None
        _assert_kmong_scope_bindings(result["values"], request["answers"])
        key_map = self._key_map(profile)
        issues = [self._issue(i, key_map) for i in result["issues"]]
        if has_unconfirmed_kmong_image_rights(intent, result["values"]) and not any(
                issue["blocking"] and issue["code"] == "rights_unknown"
                and (issue["field_path"] == "/main_images" or issue["field_path"].startswith("/main_images/"))
                for issue in issues):
            issues.append({"code": "rights_unknown", "field_path": "/main_images",
                           "blocking": True, "gate": "INFORMATION"})
        if profile["ref"]["version"] == "mock.v2" and has_invalid_kmong_mock_title(
                intent, result["values"], "MOCK") and not any(
                    i["blocking"] and i.get("field_path") == "/title" for i in issues):
            issues.append({"code": "invalid", "field_path": "/title", "field_key": "lesson.title",
                           "blocking": True, "gate": "INFORMATION"})
        ready = bool(result["ready"]) and not any(i["blocking"] for i in issues)
        review = {"information_required": rule["information_required"], "scope_approval_required": True,
                  "ready": ready, "eligible": ready, "values": [], "effects": [], "shared_impact": [],
                  "consents": [], "preview_kind": "EXPECTED", "rule_ref": rule["rule_ref"]}
        if ready:
            values, provenance = _kmong_review_values(result["values"], request["answers"])
            if values:
                review["values"] = values
                review["provenance"] = provenance
        if rule["information_required"] and ready and latest is not None:
            review["field_requirements"] = self._requirements(profile, key_map)
            review["latest_basis"] = {
                "lesson_id": latest["lesson_id"], "lesson_revision": latest["revision"],
                "prep_generation": request["prep_generation"],
                "profile_ref": {"platform_id": intent["platform_id"], "object_kind": profile["ref"]["object_kind"],
                                "version": profile["ref"]["version"], "digest": profile["ref"]["digest"],
                                "environment": "MOCK"},
                "input_digest": _digest({"values": result["values"], "answers": r02_request["answers"],
                                         "revision": latest["revision"]})}
        return {"review": review, "issues": issues, "answers_patch": None,
                "prepared_values": result["values"]}

    def _key_map(self, profile):
        return {"/" + f["key"]: "platform." + f["key"] for f in profile["fields"]
                if "platform." + f["key"] in self.issue_field_keys}

    @staticmethod
    def _issue(issue, key_map):
        out = {"code": issue["code"], "field_path": issue["field"], "blocking": bool(issue["blocking"])}
        key = next((v for k, v in sorted(key_map.items(), key=lambda kv: -len(kv[0]))
                    if issue["field"] == k or issue["field"].startswith(k + "/")), None)
        if key is not None:
            out["field_key"] = key
        if out["blocking"]:
            out["gate"] = "INFORMATION"
        return out

    @staticmethod
    def _requirements(profile, key_map):
        found = []
        for field in profile["fields"]:
            key = key_map.get("/" + field["key"])
            if key is not None:
                found.append({"field_key": key, "path": "/" + field["key"],
                              "requirement": "REQUIRED" if field.get("requirement") == "required" else "OPTIONAL"})
        return found
