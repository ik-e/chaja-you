"""Real W01/W02/W03/W04 service flow; external controls replaced by offline fixture."""

from copy import deepcopy
from dataclasses import replace
from datetime import timedelta
from io import BytesIO
import base64
import hashlib
import json
from pathlib import Path
from uuid import uuid4
import pytest
from PIL import Image
from app.main import compose_write_projection
from app.ports.external import (
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservedField,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
    WriteFailureStage,
)
from app.ports.storage import ObjectFacts
from app.ports.types import Purpose
from app.services.kmong_reconcile import PRICE, IDENTITY, independent_update_basis
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.transaction import run_read
from tests.r03.fakes import FakeStorage
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import setup, accept
from tests.r03.test_preparation import seed_lesson, prepare

URL = "https://kmong.com/gig/1011531"


@pytest.mark.parametrize(
    "mode",
    [
        "valid",
        "incomplete",
        "wrong_status",
        "same_pending",
        "same_current",
        "other_field",
        "newer_failed",
        "stale_after_prepare",
        "native_mismatch",
        "missing_owner",
        "missing_worker",
        "unknown_create",
        "unknown_delete",
        "foreign_claim",
        "applied_mismatch",
        "missing_supplement",
        "missing_price",
        "multi_package",
        "changed_listing_title",
        "active_work",
        "no_prior",
        "unknown_create_scope",
        "successful_unapplied",
    ],
)
def test_independent_kmong_draft_price_update(mode, monkeypatch):
    clock = [NOW]
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: clock[0])
    storage = FakeStorage()
    h, client, csrf, account, browser = setup(
        env={"MATERIALS_BASE_URL": "https://materials.test"}, storage=storage
    )
    seed = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "app/adapters/platform_seed/references/kmong.json"
        ).read_text(encoding="utf-8")
    )
    h.db.platforms.seed(seed["name"], seed["homepage_url"], seed["reference"])
    svc = h.app.state.services
    svc.converter = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    svc.clock = lambda: clock[0]
    compose_write_projection(svc)
    svc.write_admission = lambda *_: True
    latest = json.loads(
        (
            Path(__file__).resolve().parents[1] / "fixtures/kmong-lesson-fixture.json"
        ).read_text(encoding="utf-8")
    )
    latest["lesson"]["packages"] = latest["lesson"]["packages"][:1]
    latest["lesson"]["packages"][0]["pricing"]["amount"] = 120000
    lid = seed_lesson(h, account, latest=latest)
    file_id = uuid4()
    buf = BytesIO()
    Image.new("RGB", (652, 488), "blue").save(buf, format="JPEG")
    data = buf.getvalue()
    digest = base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")
    storage.final[(account, file_id)] = (
        data,
        ObjectFacts("v1", len(data), digest, "image/jpeg", NOW),
    )
    row = h.db.lessons.get(lid, account)
    h.db.lessons.update(
        replace(
            row,
            materials=[
                {
                    "url": f"https://materials.test/materials/{file_id}",
                    "targets": ["/latest/lesson"],
                    "purpose": "cover_image",
                }
            ],
        ),
        row.version,
    )
    state = {"facts": {}, "calls": [], "fail_read": False}

    def execute(command, ref):
        inputs = {i["field_id"]: i["value"] for i in command.inputs}
        state["calls"].append(command)
        if len(state["calls"]) == 2 and mode != "no_prior":
            # No external write happened in this synthetic UNKNOWN, but the historical result cannot be changed.
            return AttemptEvidence(
                EffectState.UNKNOWN,
                command.claim_record_id,
                URL,
                reason_code="response_lost",
                failure_stage=WriteFailureStage.INPUT,
            )
        if len(state["calls"]) == 3 or (
            len(state["calls"]) == 2 and mode == "no_prior"
        ):
            assert set(inputs) == {PRICE}
            desired = 140000 if mode == "same_pending" else 160000
            assert command.inputs[0]["expected_previous"] == [120000] and inputs[
                PRICE
            ] == [desired]
            assert command.inputs[0]["kmong_price_guard"]["price"] == [120000]
            assert not command.materials
            from app.adapters.browser.write_plan import compile_write_plan

            plan = compile_write_plan(
                command,
                ref,
                own_list_links=[
                    "https://kmong.com/my-gigs/edit/1011531?rootCategoryId=15&subCategoryId=1507&thirdCategoryId=150702"
                ],
            )
            assert (
                plan.saved_selector
                and len(plan.inputs) == 1
                and plan.inputs[0].field_id == PRICE
                and plan.inputs[0].value == desired
            )
            if mode == "native_mismatch":
                return AttemptEvidence(
                    EffectState.NOT_REACHED,
                    command.claim_record_id,
                    URL,
                    reason_code="precondition_failed",
                    failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
                )
        state["facts"].update(inputs)
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            tuple(
                ObservedField(k, FieldState.PRESENT, v, "fixture:" + k)
                for k, v in inputs.items()
            ),
        )

    def observe(owner, target, scope, reference, work):
        assert owner == account
        if state["fail_read"]:
            return ObservationEvidence(
                target, scope, ObservationStatus.UNKNOWN, observed_at=clock[0]
            )
        form = {k: {"state": "present", "value": v} for k, v in state["facts"].items()}
        if mode == "incomplete":
            form.pop(IDENTITY[-1], None)
        if mode == "missing_price":
            form.pop(PRICE, None)
        if mode == "multi_package":
            form[PRICE] = {"state": "present", "value": [120000, 140000, 160000]}
        return ObservationEvidence(
            target,
            scope,
            ObservationStatus.CONFIRMED,
            observed_at=clock[0],
            fields=(
                ObservedField(
                    "kmong_price_form", FieldState.PRESENT, form, "fixture-form"
                ),
                ObservedField(
                    "registration_status",
                    FieldState.PRESENT,
                    "판매중" if mode == "wrong_status" else "승인 전",
                    "fixture-status",
                ),
                ObservedField(
                    "kmong_owner_draft",
                    FieldState.PRESENT,
                    URL if mode != "missing_owner" else URL + "1",
                    "fixture-owner",
                ),
                *(
                    ObservedField(k, FieldState.UNSUPPORTED, None, None)
                    for k in ("exposure_status", "review", "student_requests")
                ),
            ),
            items=({"url": URL, "title": latest["lesson"]["title"]},),
        )

    browser.execute = execute
    browser.observe = observe

    def prep(op, scoped=False, supplemental=False):
        target = {"lesson_id": str(lid), "platform_id": 2}
        if scoped:
            target["update_fields"] = [PRICE]
        if supplemental:
            target["supplement"] = {"KMONG-P08.5-F03": ["준비물 안내", "연습용 가사"]}
        r = mutate(
            client,
            "POST",
            "/preparations",
            csrf,
            json={"operation": op, "targets": [target]},
        )
        assert r.status_code == 200, r.text
        return r.json()["data"]

    def run(p):
        r = mutate(
            client,
            "POST",
            "/executions",
            csrf,
            json={
                "preparation_id": p["preparation_id"],
                "targets": [{"lesson_id": str(lid), "platform_id": 2}],
            },
        )
        assert r.status_code == 202, r.text
        return r.headers["location"], client.get(r.headers["location"]).json()["data"][
            "results"
        ][0]

    def set_price(amount, other=False):
        lesson = h.db.lessons.get(lid, account)
        content = deepcopy(lesson.latest)
        content["lesson"]["packages"][0]["pricing"]["amount"] = amount
        if other:
            content["lesson"]["packages"][0]["title"] = "Other package"
        if mode == "changed_listing_title" and amount == 160000:
            content["lesson"]["title"] = "Changed listing title"
        h.db.lessons.update(replace(lesson, latest=content), lesson.version)
        clock[0] += timedelta(seconds=1)

    p = prep("CREATE")
    assert p["targets"][0]["executable"], json.dumps(p, ensure_ascii=False)
    _, wire = run(p)
    assert wire["applied_update"] == "confirmed", wire
    original = deepcopy(h.db.lessons.get(lid, account).applied)
    if mode == "no_prior":
        set_price(160000)
        assert not prep("UPDATE", scoped=True)["targets"][0]["executable"]
        clock[0] += timedelta(seconds=1)
        assert (
            accept(
                client, csrf, [{"platform_id": 2, "lesson_id": str(lid)}]
            ).status_code
            == 202
        )
        p = prep("UPDATE", scoped=True)
        assert p["targets"][0]["update_status"] == "ready", p
        _, wire = run(p)
        assert wire["external_effect"] == "confirmed" and wire["update_fields"] == [
            PRICE
        ]
        assert (
            h.db.lessons.get(lid, account).applied[0]["content"]["lesson"]["packages"][
                0
            ]["pricing"]["amount"]
            == 160000
        )
        return
    set_price(140000)
    if mode == "missing_supplement":
        lesson = h.db.lessons.get(lid, account)
        content = deepcopy(lesson.latest)
        content["lesson"]["summary"] = "\n".join(
            line
            for line in content["lesson"]["summary"].splitlines()
            if not line.startswith("준비물:")
        )
        content["lesson"]["packages"][0]["preparations"] = ["가" * 91]
        h.db.lessons.update(replace(lesson, latest=content), lesson.version)
        full = prep("UPDATE")
        assert not full["targets"][0]["executable"]
        assert any(
            e["code"] == "EXTERNAL_OBSERVATION_REQUIRED"
            for e in full["targets"][0]["errors"]
        ), json.dumps(full, ensure_ascii=True)
    # Price-only writes require an independent target observation.
    assert accept(client, csrf, [{"platform_id": 2, "lesson_id": str(lid)}]).status_code == 202
    p = prep("UPDATE", scoped=True)
    if mode in {"incomplete", "wrong_status", "missing_owner", "missing_price", "multi_package"}:
        assert not p["targets"][0]["executable"], p
        assert p["targets"][0]["update_status"] == "blocked", p
        assert len(state["calls"]) == 1
        return
    assert p["targets"][0]["executable"], json.dumps(p, ensure_ascii=False)
    old, url_result = run(p)
    assert url_result["external_effect"] == "unknown", url_result
    old_claims = [
        deepcopy(r)
        for r in h.db.state.operations
        if r.type.value == "END" and r.data.get("outcome") == "UNKNOWN"
    ]
    set_price(
        140000
        if mode == "same_pending"
        else 120000
        if mode == "same_current"
        else 160000,
        mode == "other_field",
    )
    assert not prep("UPDATE", scoped=True)["targets"][0]["executable"]
    clock[0] += timedelta(seconds=1)
    r = accept(client, csrf, [{"platform_id": 2, "lesson_id": str(lid)}])
    assert r.status_code == 202
    if mode in ("incomplete", "wrong_status", "missing_owner"):
        from tests.r03.test_external_read import records

        work_id = r.json()["data"]["work_id"]
        _, goals = records(h, account, work_id)
        internal = goals[0].data["result"]
        expected = {
            "incomplete": {
                "reason_code": "field_not_observed",
                "field_id": IDENTITY[-1],
            },
            "wrong_status": {
                "reason_code": "draft_status_unconfirmed",
                "field_id": "registration_status",
            },
            "missing_owner": {
                "reason_code": "owner_editor_unconfirmed",
                "field_id": "kmong_owner_draft",
            },
        }[mode]
        assert internal["kmong_update_diagnostic"] == expected
        assert internal["read_status"] == "confirmed"
        assert "kmong_update_observation" not in internal
        public = client.get(r.headers["location"]).json()["data"]
        assert "kmong_update_diagnostic" not in public["results"][0]
    basis = lambda owner, url, at: run_read(
        svc.uow_factory,
        lambda uow: independent_update_basis(uow, owner, 2, lid, url, at),
    )
    assert basis(account + 1, URL, clock[0]) is None
    assert basis(account, URL + "1", clock[0]) is None
    assert basis(account, URL, clock[0] + timedelta(minutes=16)) is None
    if mode == "newer_failed":
        state["fail_read"] = True
        clock[0] += timedelta(seconds=1)
        assert (
            accept(
                client, csrf, [{"platform_id": 2, "lesson_id": str(lid)}]
            ).status_code
            == 202
        )
    if mode in ("missing_worker", "unknown_create", "unknown_delete", "foreign_claim"):
        # Corrupt isolated fixture inventory to model an unclosed / wrong-scope worker.
        rows = h.db.state.operations
        claim = next(x for x in rows if x.action == "UPDATE_EXTERNAL")
        if mode == "missing_worker":
            rows[:] = [
                x
                for x in rows
                if not (x.type.value == "END" and x.record_refs == (claim.id,))
            ]
        elif mode == "foreign_claim":
            rows[rows.index(claim)] = replace(claim, account_id=account + 1)
        else:
            rows[rows.index(claim)] = replace(
                claim,
                action="CREATE_EXTERNAL"
                if mode == "unknown_create"
                else "DELETE_EXTERNAL",
            )
        assert basis(account, URL, clock[0]) is None
        if mode == "foreign_claim":
            # Existing invariant checker may reject impossible cross-owner persisted references as 503.
            response = prepare((client, csrf, account), "UPDATE", (lid, 2))
            assert (
                response.status_code == 503
                or not response.json()["data"]["targets"][0]["executable"]
            )
            assert len(state["calls"]) == 2
            return
    if mode in ("unknown_create_scope", "successful_unapplied"):
        rows = h.db.state.operations
        action = (
            "CREATE_EXTERNAL" if mode == "unknown_create_scope" else "UPDATE_EXTERNAL"
        )
        claim = next(x for x in rows if x.action == action)
        claim_end = next(
            x for x in rows if x.type.value == "END" and x.record_refs == (claim.id,)
        )
        if mode == "unknown_create_scope":
            rows[rows.index(claim_end)] = replace(
                claim_end, data={**claim_end.data, "outcome": "UNKNOWN"}
            )
        else:
            rows[rows.index(claim_end)] = replace(
                claim_end, data={**claim_end.data, "outcome": "SUCCESS"}
            )
            goal_end = next(
                x
                for x in rows
                if x.type.value == "END"
                and x.record_refs == (claim.record_refs[1], claim.id)
            )
            data = deepcopy(goal_end.data)
            data["result"]["result"]["applied_update"] = "failed"
            rows[rows.index(goal_end)] = replace(goal_end, data=data)
        assert basis(account, URL, clock[0]) is None
    if mode == "applied_mismatch":
        lesson = h.db.lessons.get(lid, account)
        applied = deepcopy(lesson.applied)
        applied[0]["content"]["lesson"]["packages"][0]["pricing"]["amount"] = 130000
        h.db.lessons.update(replace(lesson, applied=applied), lesson.version)
    if mode == "active_work":
        # An accepted W03 with no terminal result is still in flight.
        rows = h.db.state.operations
        # Remove representative END from the old request fixture only.
        rep = next(
            x
            for x in rows
            if x.action == "EXTERNAL_WORK"
            and x.record_refs == (int(old.rsplit("/", 1)[1]),)
        )
        rows[:] = [
            x
            for x in rows
            if not (x.type.value == "END" and x.record_refs[:1] == (rep.id,))
        ]
    assert not prep("UPDATE")["targets"][0]["executable"]
    p = prep("UPDATE", scoped=True)
    if mode == "same_current":
        target = p["targets"][0]
        assert target["update_status"] == "no_change" and not target["executable"]
        assert (
            target["inputs"][0]["value"] == [120000]
            and not target["errors"]
            and not target["changes"]
        )
        assert len(state["calls"]) == 2
        return
    if mode not in (
        "valid",
        "stale_after_prepare",
        "native_mismatch",
        "same_pending",
        "applied_mismatch",
        "missing_supplement",
    ):
        assert not p["targets"][0]["executable"], p
        assert len(state["calls"]) == 2
        return
    assert p["targets"][0]["executable"], (
        p["targets"][0]["errors"],
        basis(account, URL, clock[0]),
    )
    assert p["targets"][0]["changes"] == [
        {
            "field_id": PRICE,
            "label": "패키지 금액",
            "before": [120000],
            "after": [140000 if mode == "same_pending" else 160000],
        }
    ]
    if mode == "stale_after_prepare":
        clock[0] += timedelta(minutes=16)
        r = mutate(
            client,
            "POST",
            "/executions",
            csrf,
            json={
                "preparation_id": p["preparation_id"],
                "targets": [{"lesson_id": str(lid), "platform_id": 2}],
            },
        )
        assert r.status_code == 409
        return
    _, wire = run(p)
    assert wire["update_fields"] == [PRICE]
    result = h.db.lessons.get(lid, account)
    if mode == "native_mismatch":
        assert wire["external_effect"] == "not_reached" and result.applied == original
    else:
        assert (
            wire["external_effect"] == "confirmed"
            and wire["applied_update"] == "confirmed"
        ), wire
        expected = deepcopy(original[0]["content"])
        expected["lesson"]["packages"][0]["pricing"]["amount"] = (
            140000 if mode == "same_pending" else 160000
        )
        assert result.applied[0]["content"] == expected
        assert state["facts"][PRICE] == [140000 if mode == "same_pending" else 160000]
    for old_end in old_claims:
        assert h.db.operations.get(old_end.id) == old_end
    assert client.get(old).json()["data"]["results"][0]["external_effect"] == "unknown"
    assert len(state["calls"]) == 3


def test_explicit_update_field_contract_rejects_unsupported_combinations():
    h, client, csrf, account, browser = setup()
    lid = seed_lesson(h, account)
    target = {"lesson_id": str(lid), "platform_id": 1}

    def request(operation, fields, extra=None):
        return mutate(
            client,
            "POST",
            "/preparations",
            csrf,
            json={
                "operation": operation,
                "targets": [{**target, "update_fields": fields, **(extra or {})}],
            },
        )

    for fields in ([], [PRICE, PRICE], ["UNKNOWN"], [PRICE, "KMONG-P08.3.1-F02"]):
        assert request("UPDATE", fields).status_code in (400, 422)
    assert request("CREATE", [PRICE]).status_code in (409, 422)
    assert request(
        "UPDATE", [PRICE], {"supplement": {"KMONG-P08.5-F03": ["x"]}}
    ).status_code in (409, 422)
    result = request("UPDATE", [PRICE])
    assert result.status_code == 200
    value = result.json()["data"]["targets"][0]
    assert (
        value["update_fields"] == [PRICE]
        and value["update_status"] == "blocked"
        and not value["executable"]
    )
