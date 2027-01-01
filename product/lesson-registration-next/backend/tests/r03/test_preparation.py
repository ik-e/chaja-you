"""W01 preparation orchestration (SERVICE-API-DETAILED W01, SEQUENCE-CONTRACT-CLOSURE W01, Operations V03 basis,
INTERNAL-CONTRACT-RESOLUTION R04 applied_diff projection). The D2 converter is a test double here."""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.ports.types import LessonRow, OperationType, Purpose
from app.services.preparation.conversion import ConversionResult
from app.services.reference.service import NoEvidenceSupport, SupportFacts
from tests.r03.support import NOW, Harness, conforms, mutate

KMONG = "https://kmong.com"
LISTING = "https://kmong.com/gig/123"
LATEST = {"lesson": {"title": "파이썬 기초"}}


class Supported(NoEvidenceSupport):
    def facts(self, anchor, row, purpose, target=None):
        return SupportFacts("supported", None)


def item(field_id, value, diff="NOT_APPLICABLE", applied_value=None, status="READY"):
    data = {
        "field_id": field_id,
        "field_name": f"{field_id} 이름",
        "mode": "CODE",
        "executor": "CODE",
        "value": value,
        "value_type": "string",
        "status": status,
        "produced_by": "CODE",
        "sources": [{"pointer": "/latest/lesson/title"}],
        "constraint_results": [],
        "binding": None,
        "requires": [],
        "when_runtime_checks": [],
        "applied_diff": diff,
    }
    if applied_value is not None:
        data["applied_value"] = applied_value
    return data


def ready(items, **kw):
    return ConversionResult(
        run_status="COMPLETED",
        readiness="READY_FOR_APPROVAL",
        items=items,
        unresolved=[],
        pins={"rules_blob": "sha256:rules"},
        **kw,
    )


class FakeConverter:
    def __init__(self, result=None):
        self.result = result or ready([item("title", "파이썬 기초")])
        self.calls = []

    def convert(self, request):
        self.calls.append(request)
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


@pytest.fixture
def converter():
    return FakeConverter()


def harness(converter, support=None):
    h = Harness(converter=converter, support_policy=support or Supported())
    h.db.platforms.seed(
        "크몽",
        KMONG,
        {"version": 1, "pages": [{"page_url": f"{KMONG}/new", "items": []}]},
    )
    return h


@pytest.fixture
def h(converter):
    return harness(converter)


@pytest.fixture
def user(h):
    return h.sign_in()


def seed_lesson(h, account_id, latest=LATEST, draft=None, applied=None):
    lid = uuid4()
    h.db.state.lessons[lid] = LessonRow(
        id=lid,
        version=1,
        account_id=account_id,
        draft=draft,
        latest=latest,
        applied=applied,
        materials=[],
        created_at=NOW,
        updated_at=NOW,
        retired_at=None,
    )
    return lid


def linked(url=LISTING, platform_id=1, content=None):
    return {
        "platform_id": platform_id,
        "url": url,
        "record_id": 5,
        "content": content or LATEST,
    }


def prepare(user, operation, *targets, observation_work_id=None):
    client, csrf, _ = user
    return mutate(
        client,
        "POST",
        "/preparations",
        csrf,
        json={
            "operation": operation,
            "targets": [{"lesson_id": str(l), "platform_id": p,
                         **({"observation_work_id": observation_work_id} if observation_work_id is not None else {})}
                        for l, p in targets],
        },
    )


def response_row(h):
    return [r for r in h.db.state.operations if r.type is OperationType.RESPONSE][-1]


# ---------------- support gate ----------------


def test_unverified_support_is_not_executable(converter):
    h = harness(converter, NoEvidenceSupport())
    user = h.sign_in()
    r = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1))
    assert r.status_code == 200
    conforms("W01", r)
    data = r.json()["data"]
    assert "preparation_id" not in data
    target = data["targets"][0]
    assert (
        target["executable"] is False
        and target["errors"][0]["code"] == "SUPPORT_UNVERIFIED"
    )
    assert converter.calls == []


# ---------------- CREATE ----------------


def test_create_ready_is_executable_with_preparation_id(h, user, converter):
    lid = seed_lesson(h, user[2])
    r = prepare(user, "CREATE", (lid, 1))
    conforms("W01", r)
    data = r.json()["data"]
    target = data["targets"][0]
    assert target["executable"] is True and "target_url" not in target
    assert target["inputs"] == [
        {"field_id": "title", "label": "title 이름", "value": "파이썬 기초"}
    ]
    assert target["changes"] == [] and target["effects"] == ["EXTERNAL_CREATE"]
    assert data["preparation_id"] == response_row(h).id
    assert (
        converter.calls[0].purpose is Purpose.CREATE
        and converter.calls[0].latest == LATEST
    )


@pytest.mark.parametrize("unknown", [False, True])
def test_update_plan_items_match_changes_and_omit_same_values(h, user, converter, unknown):
    from app.services.preparation.service import PreparationService
    changed = item("changed", "new", "CHANGED", "old")
    same = item("same", "same", "SAME", "same")
    items = [changed, same]
    if unknown:
        items.append(item("unknown", "maybe", "UNKNOWN"))
    converter.result = ready(items)
    outcome = PreparationService._project(
        object.__new__(PreparationService), {"lesson_id": "fixture"}, Purpose.UPDATE,
        ready(items), "https://prompie.com/lesson/1", {}, lambda *_: None, [],
    )
    target = outcome.public
    if unknown:
        assert target["executable"] is False
        assert any(error["code"] == "CURRENT_VALUE_UNKNOWN" for error in target["errors"]), target
        return
    basis = outcome.basis
    assert [row["field_id"] for row in target["changes"]] == ["changed"], target
    assert [row["field_id"] for row in target["inputs"]] == ["changed"]
    assert [row["field_id"] for row in basis["plan_items"]] == ["changed"]


def test_create_records_basis_with_pins_and_expiry(h, user):
    lid = seed_lesson(h, user[2])
    prepare(user, "CREATE", (lid, 1))
    basis = response_row(h).data["result"]
    t = basis["targets"][0]
    assert basis["operation"] == "CREATE" and basis["executable"] == [0]
    assert t["pins"]["lesson_id"] == str(lid) and t["pins"]["reference_version"] == 1
    assert (
        t["pins"]["platform_id"] == 1
        and t["pins"]["reference_row_id"] == 1
        and t["pins"]["rules_blob"] == "sha256:rules"
    )
    assert t["pins"]["latest_digest"] and t["pins"]["reference_digest"]
    assert (
        t["plan_items"][0]["field_id"] == "title"
        and t["plan_items"][0]["value"] == "파이썬 기초"
    )
    assert basis["expires_at"] > NOW.isoformat()


def test_repeated_conversion_values_are_preserved_in_inputs_and_pinned_plan(
    h, user, converter
):
    repeated = item("keywords", ["파이썬", "기초 레슨"])
    repeated["repeated"] = True
    converter.result = ready([repeated])
    lid = seed_lesson(h, user[2])

    target = prepare(user, "CREATE", (lid, 1)).json()["data"]["targets"][0]
    plan_item = response_row(h).data["result"]["targets"][0]["plan_items"][0]

    assert target["inputs"] == [
        {
            "field_id": "keywords",
            "label": "keywords 이름",
            "value": ["파이썬", "기초 레슨"],
        }
    ]
    assert plan_item["repeated"] is True
    assert plan_item["value"] == ["파이썬", "기초 레슨"]


def test_preparation_passes_owned_material_facts_to_converter():
    from app.ports.storage import ObjectFacts
    from tests.r03.fakes import FakeStorage

    storage = FakeStorage()
    cv = FakeConverter(ready([item("title", "파이썬 기초")]))
    h = Harness(
        env={"MATERIALS_BASE_URL": "https://materials.test"},
        storage=storage,
        converter=cv,
        support_policy=Supported(),
    )
    client, csrf, account = h.sign_in()
    h.db.platforms.seed(
        "크몽",
        KMONG,
        {"version": 1, "pages": [{"page_url": f"{KMONG}/new", "items": []}]},
    )
    file_id = uuid4()
    import base64, hashlib
    from io import BytesIO
    from PIL import Image
    stream = BytesIO()
    Image.new("RGB", (652, 488)).save(stream, format="PNG")
    data = stream.getvalue()
    storage.final[(account, file_id)] = (
        data,
        ObjectFacts("final-v1", len(data), base64.b64encode(hashlib.sha256(data).digest()).decode(), "image/png", NOW),
    )
    lesson_id = seed_lesson(h, account)
    row = h.db.lessons.get(lesson_id, account)
    h.db.lessons.update(
        replace(
            row,
            materials=[
                {
                    "url": f"https://materials.test/materials/{file_id}",
                    "targets": ["/latest/lesson"],
                }
            ],
            version=2,
        ),
        1,
    )

    response = prepare((client, csrf, account), "CREATE", (lesson_id, 1))
    target = response.json()["data"]["targets"][0]
    assert response.status_code == 200
    assert target["executable"] is True
    assert len(cv.calls) == 1
    assert cv.calls[0].materials[0]["media_type"] == "image/png"


def test_create_without_latest_needs_latest(h, user, converter):
    lid = seed_lesson(h, user[2], latest=None, draft=LATEST)
    target = prepare(user, "CREATE", (lid, 1)).json()["data"]["targets"][0]
    assert target["executable"] is False
    assert (
        target["errors"][0]["code"] == "CONV_NO_LATEST"
        and target["errors"][0]["lesson_path"] == "/latest"
    )
    assert converter.calls == []


@pytest.mark.parametrize("operation", ("CREATE", "UPDATE"))
def test_lesson_with_materials_on_latest_reaches_converter(
    h, user, converter, operation
):
    """W01 must pass ordered material references to conversion instead of blanket-blocking them."""
    applied = [linked(content={"lesson": {**LATEST["lesson"], "title": "기존 제목", "keywords": ["랩"]}})] if operation == "UPDATE" else None
    lid = seed_lesson(h, user[2], applied=applied)
    row = h.db.state.lessons[lid]
    h.db.state.lessons[lid] = replace(
        row,
        materials=[
            {"url": "https://materials.invalid/1", "targets": ["/latest/lesson"]}
        ],
    )
    if operation == "UPDATE":
        changed_title = item("title", LATEST["lesson"]["title"], "CHANGED", "기존 제목")
        changed_title["binding"] = {"field": "title"}
        converter.result = ready([changed_title])
    target = prepare(user, operation, (lid, 1)).json()["data"]["targets"][0]
    if operation == "CREATE":
        assert target["executable"] is True
    assert len(converter.calls) == 1
    assert converter.calls[0].materials[0]["targets"] == ["/latest/lesson"]


def test_materials_only_on_draft_do_not_block_preparation(h, user, converter):
    lid = seed_lesson(h, user[2])
    row = h.db.state.lessons[lid]
    h.db.state.lessons[lid] = replace(
        row,
        materials=[
            {"url": "https://materials.invalid/1", "targets": ["/draft/lesson"]}
        ],
    )
    target = prepare(user, "CREATE", (lid, 1)).json()["data"]["targets"][0]
    assert not any(
        e["code"] == "MATERIALS_NOT_SUPPORTED" for e in target.get("errors", [])
    )


def test_create_when_already_linked_is_blocked(h, user):
    lid = seed_lesson(h, user[2], applied=[linked()])
    target = prepare(user, "CREATE", (lid, 1)).json()["data"]["targets"][0]
    assert (
        target["executable"] is False
        and target["errors"][0]["code"] == "ALREADY_LINKED"
    )


# ---------------- UPDATE ----------------


def test_update_uses_exact_applied_url_and_projects_changes(h, user, converter):
    converter.result = ready(
        [
            item("title", "새 제목", "CHANGED", applied_value="옛 제목"),
            item("price", 30000, "UNKNOWN"),
            item("summary", "같음", "SAME"),
            item("category", "IT", "NOT_APPLICABLE"),
        ]
    )
    lid = seed_lesson(h, user[2], applied=[linked(content={"lesson": {**LATEST["lesson"], "keywords": ["랩"]}})])
    r = prepare(user, "UPDATE", (lid, 1))
    conforms("W01", r)
    target = r.json()["data"]["targets"][0]
    assert target["executable"] is False and target["target_url"] == LISTING
    assert any(error["code"] == "CURRENT_VALUE_UNKNOWN" for error in target["errors"])
    assert target["changes"] == [
        {
            "field_id": "title",
            "label": "title 이름",
            "before": "옛 제목",
            "after": "새 제목",
        },
    ]
    assert converter.calls[0].target_url == LISTING
    assert target["effects"] == []


def test_update_not_linked_is_blocked(h, user):
    lid = seed_lesson(h, user[2])
    target = prepare(user, "UPDATE", (lid, 1)).json()["data"]["targets"][0]
    assert (
        target["errors"][0]["code"] == "TARGET_NOT_LINKED"
        and "target_url" not in target
    )


def test_update_with_two_links_in_group_is_integrity_violation(h, user):
    h.db.platforms.seed(
        "크몽",
        KMONG,
        {"version": 2, "pages": [{"page_url": f"{KMONG}/v2", "items": []}]},
    )  # row 2, same group
    lid = seed_lesson(
        h,
        user[2],
        applied=[linked(), linked("https://kmong.com/gig/456", platform_id=2)],
    )
    target = prepare(user, "UPDATE", (lid, 1)).json()["data"]["targets"][0]
    assert target["errors"][0]["code"] == "APPLIED_INTEGRITY_VIOLATION"


# ---------------- DELETE ----------------


def test_delete_needs_no_conversion(h, user, converter):
    lid = seed_lesson(h, user[2], applied=[linked()])
    r = prepare(user, "DELETE", (lid, 1))
    conforms("W01", r)
    target = r.json()["data"]["targets"][0]
    assert target["executable"] is True and target["target_url"] == LISTING
    assert (target["inputs"], target["changes"], target["effects"]) == (
        [],
        [],
        ["EXTERNAL_DELETE"],
    )
    assert converter.calls == []


def test_delete_of_last_link_on_applied_only_lesson_discloses_retirement(h, user):
    lid = seed_lesson(h, user[2], latest=None, applied=[linked()])
    target = prepare(user, "DELETE", (lid, 1)).json()["data"]["targets"][0]
    assert target["effects"] == ["EXTERNAL_DELETE", "LESSON_RETIRE"]


# ---------------- converter outcomes ----------------


def test_needs_user_projects_missing_fields(h, user, converter):
    converter.result = ConversionResult(
        run_status="NEEDS_USER",
        readiness="NOT_READY",
        items=[item("title", "x")],
        pins={},
        unresolved=[
            {
                "target": "price",
                "field_name": "가격",
                "reason_code": "MISSING_FACT",
                "owner": "USER",
                "impact": "업무",
                "lesson_path": "/latest/lesson/packages",
            },
            {
                "target": "category",
                "field_name": "분류",
                "reason_code": "CONSTRAINT_UNKNOWN",
                "owner": "R03",
                "impact": "업무",
            },
        ],
    )
    lid = seed_lesson(h, user[2])
    r = prepare(user, "CREATE", (lid, 1))
    conforms("W01", r)
    target = r.json()["data"]["targets"][0]
    assert target["executable"] is False
    assert target["missing"] == [
        {
            "field_id": "price",
            "label": "가격",
            "required": True,
            "lesson_path": "/latest/lesson/packages",
        }
    ]
    assert (
        target["errors"][0]["code"] == "CONSTRAINT_UNKNOWN"
        and target["errors"][0]["field_id"] == "category"
    )


def test_failed_conversion_reports_error(h, user, converter):
    converter.result = ConversionResult(
        run_status="FAILED",
        readiness=None,
        items=[],
        unresolved=[],
        pins=None,
        error={"code": "CONV_RULES_MISSING", "retryable": False},
    )
    target = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1)).json()["data"][
        "targets"
    ][0]
    assert (
        target["executable"] is False
        and target["errors"][0]["code"] == "CONV_RULES_MISSING"
    )


def test_converter_crash_is_a_target_error_not_500(h, user, converter):
    converter.result = RuntimeError("boom")
    r = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1))
    assert r.status_code == 200
    assert r.json()["data"]["targets"][0]["errors"][0]["code"] == "CONVERSION_FAILED"


def test_default_converter_reports_rules_missing():
    h = Harness(support_policy=Supported())
    h.db.platforms.seed(
        "크몽",
        KMONG,
        {"version": 1, "pages": [{"page_url": f"{KMONG}/new", "items": []}]},
    )
    user = h.sign_in()
    target = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1)).json()["data"][
        "targets"
    ][0]
    assert target["errors"][0]["code"] == "CONV_RULES_MISSING"


def test_engine_with_synthetic_rules_is_wired_by_homepage_url():
    from app.services.preparation.engine import (
        ConversionEngine,
        StaticRules,
        load_rule_set,
    )

    rules = load_rule_set(
        {
            "format": "r03-conversion-rules/v0",
            "platform_key": KMONG,
            "rules": [
                {
                    "field_id": "T",
                    "field_name": "제목",
                    "executor": "CODE",
                    "lesson_paths": ["/lesson/title"],
                    "binding": {"page_url": f"{KMONG}/new", "locator": "#t"},
                    "transform": "copy",
                }
            ],
        }
    )
    h = harness(ConversionEngine(StaticRules([rules])))
    user = h.sign_in()
    target = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1)).json()["data"][
        "targets"
    ][0]
    assert target["executable"] is False
    assert target["errors"][0]["code"] == "WRITE_PLAN_UNAVAILABLE"
    assert target["inputs"] == [
        {"field_id": "T", "label": "제목", "value": "파이썬 기초"}
    ]


def test_unsafe_value_makes_target_non_executable(h, user, converter):
    converter.result = ready([item("title", "https://user:pw@evil.example/x")])
    r = prepare(user, "CREATE", (seed_lesson(h, user[2]), 1))
    target = r.json()["data"]["targets"][0]
    assert (
        target["executable"] is False and target["errors"][0]["code"] == "UNSAFE_VALUE"
    )
    assert "pw@" not in repr(h.db.state.operations)


# ---------------- per-target errors and mixing ----------------


def test_foreign_lesson_and_unknown_platform_are_target_errors(h, user):
    other = h.sign_in(h.new_client(), sub="google-sub-2")
    foreign = seed_lesson(h, other[2])
    mine = seed_lesson(h, user[2])
    r = prepare(user, "CREATE", (foreign, 1), (mine, 99))
    conforms("W01", r)
    codes = [t["errors"][0]["code"] for t in r.json()["data"]["targets"]]
    assert codes == ["LESSON_NOT_FOUND", "PLATFORM_NOT_FOUND"]


def test_mixed_targets_issue_one_preparation_id_for_executable_subset(h, user):
    ok = seed_lesson(h, user[2])
    missing = seed_lesson(h, user[2], latest=None, draft=LATEST)
    data = prepare(user, "CREATE", (ok, 1), (missing, 1)).json()["data"]
    assert [t["executable"] for t in data["targets"]] == [True, False]
    assert (
        response_row(h).data["result"]["executable"] == [0]
        and data["preparation_id"] == response_row(h).id
    )


# ---------------- transactions, auth ----------------


@pytest.mark.parametrize(
    "script,status",
    [(["unknown_applied"], 200), (["unknown_lost"], 503), (["not_committed"], 503)],
)
def test_commit_outcomes(h, user, script, status):
    lid = seed_lesson(h, user[2])
    h.db.commit_script = script
    r = prepare(user, "CREATE", (lid, 1))
    assert r.status_code == status
    if status == 200:
        assert r.json()["data"]["preparation_id"] == response_row(h).id


def test_requires_csrf(h, user):
    client, _, _ = user
    r = mutate(
        client,
        "POST",
        "/preparations",
        None,
        json={
            "operation": "CREATE",
            "targets": [{"lesson_id": str(uuid4()), "platform_id": 1}],
        },
    )
    assert r.status_code == 403


@pytest.mark.parametrize("case,expected", [("valid", None), ("small", "FILE_DIMENSIONS_INVALID"), ("oversize", "FILE_SIZE_EXCEEDED"), ("malformed", "FILE_FORMAT_INVALID"), ("video", "FILE_FORMAT_INVALID")])
def test_kmong_w01_real_converter_blocks_invalid_upload_before_approval(case, expected):
    import base64, hashlib, json
    from io import BytesIO
    from pathlib import Path
    from PIL import Image
    from app.ports.storage import ObjectFacts
    from app.services.preparation.engine import ConversionEngine, StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from tests.r03.fakes import FakeStorage
    from tests.test_backend_candidate_conversion import _seed
    storage=FakeStorage()
    h=Harness(env={"MATERIALS_BASE_URL":"https://materials.test"}, storage=storage,
              converter=ConversionEngine(StaticRules(list(candidate_rule_sets()))), support_policy=Supported())
    h.db.platforms.seed("Kmong", KMONG, _seed("kmong")["reference"])
    user=h.sign_in(); account=user[2]
    latest=json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"))
    lid=seed_lesson(h,account,latest=latest)
    def attach(data, media):
        file_id=uuid4(); storage.final[(account,file_id)]=(data,ObjectFacts("v1",len(data),base64.b64encode(hashlib.sha256(data).digest()).decode(),media,NOW))
        return {"url":f"https://materials.test/materials/{file_id}","targets":["/latest/lesson"]}
    stream=BytesIO();Image.new("RGB",(651,488) if case=="small" else (652,488)).save(stream,format="PNG")
    data=stream.getvalue()
    if case=="malformed": data=b"not an image"
    if case=="oversize": data+=b"0"*(5*1024**2)
    files=[attach(data,"image/png")]
    if case=="video": files.append(attach(b"synthetic-video", "video/mp4"))
    row=h.db.lessons.get(lid,account);h.db.lessons.update(replace(row,materials=files,version=2),1)
    response=prepare(user,"CREATE",(lid,1)); assert response.status_code==200,response.text
    result=response.json()["data"];target=result["targets"][0]
    if expected is None:
        assert target["executable"] is True,target
        assert result.get("preparation_id")
    else:
        assert target["executable"] is False,target
        assert not result.get("preparation_id")
        assert expected in [error["code"] for error in target["errors"]],target


def test_kmong_title_update_pins_old_title_but_category_change_is_blocked():
    import copy,base64,hashlib,json
    from pathlib import Path
    from io import BytesIO
    from PIL import Image
    from app.ports.storage import ObjectFacts
    from app.services.preparation.engine import ConversionEngine,StaticRules
    from app.services.preparation.platform_rules import candidate_rule_sets
    from tests.r03.fakes import FakeStorage
    from tests.test_backend_candidate_conversion import _seed
    storage=FakeStorage();h=Harness(env={"MATERIALS_BASE_URL":"https://materials.test"},storage=storage,converter=ConversionEngine(StaticRules(list(candidate_rule_sets()))),support_policy=Supported());h.db.platforms.seed("Kmong",KMONG,_seed("kmong")["reference"]);user=h.sign_in();account=user[2]
    prior=json.loads((Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json").read_text(encoding="utf-8"));latest=copy.deepcopy(prior);latest["lesson"]["title"]="서울대입구 취미 랩레슨 수정 테스트"
    lid=seed_lesson(h,account,latest=latest,applied=[linked(content=prior)]);image=BytesIO();Image.new("RGB",(652,488)).save(image,format="PNG");data=image.getvalue();fid=uuid4();storage.final[(account,fid)]=(data,ObjectFacts("v1",len(data),base64.b64encode(hashlib.sha256(data).digest()).decode(),"image/png",NOW));row=h.db.lessons.get(lid,account);h.db.lessons.update(replace(row,materials=[{"url":f"https://materials.test/materials/{fid}","targets":["/latest/lesson"]}],version=2),1)
    result=prepare(user,"UPDATE",(lid,1)).json()["data"];assert not result["targets"][0]["executable"],result
    assert any(row["code"]=="EXTERNAL_OBSERVATION_REQUIRED" for row in result["targets"][0]["errors"])
    latest["lesson"]["keywords"][0]="다른 분류 레슨";row=h.db.lessons.get(lid,account);h.db.lessons.update(replace(row,latest=latest,version=3),2);blocked=prepare(user,"UPDATE",(lid,1)).json()["data"]["targets"][0];assert not blocked["executable"] and blocked["errors"][0]["code"]=="EXTERNAL_OBSERVATION_REQUIRED"


def test_multi_target_request_snapshot_stays_isolated_and_rechecked_before_commit(h, user, converter):
    """The request-local lesson read does not weaken the final account-lock pin."""
    second = h.db.platforms.seed('Second', 'https://example.test',
                                {'version': 1, 'pages': [{'page_url': 'https://example.test/new', 'items': []}]})
    lid = seed_lesson(h, user[2], latest={'lesson': {'title': 'Original'}})
    seen = []
    original_convert = converter.convert

    def convert(request):
        seen.append(request.latest['lesson']['title'])
        result = original_convert(request)
        if len(seen) == 1:
            # A converter can mutate its own copy, not the second target's input.
            request.latest['lesson']['title'] = 'Converter mutation'
            row = h.db.lessons.get(lid, user[2])
            h.db.lessons.update(replace(row, latest={'lesson': {'title': 'Changed concurrently'}},
                                        version=row.version + 1), row.version)
        return result

    converter.convert = convert
    response = prepare(user, 'CREATE', (lid, 1), (lid, 2))
    assert seen == ['Original', 'Original']
    assert response.status_code == 409, response.text
    assert 'preparation_id' not in response.text
    assert h.db.lessons.get(lid, user[2]).latest['lesson']['title'] == 'Changed concurrently'
