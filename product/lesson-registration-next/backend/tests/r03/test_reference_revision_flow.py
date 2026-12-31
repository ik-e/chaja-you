"""R01 test: verified Reference mutation, W01 pinning and W03/I01 without restart."""

import json
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from uuid import UUID

import pytest
from app.adapters.browser.board import PLAYA, compile_board_plan
from app.main import compose_import_projector, compose_write_projection
from app.ports.external import (
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
    ObservedField,
)
from app.ports.types import Purpose
from app.services.operations.digest import canonical_digest
from app.services.preparation.engine import ConversionEngine, StaticRules
from app.services.preparation.platform_rules import candidate_rule_sets
from app.services.reference.change import Observation, ReferenceChangeService
from app.services.reference.observation import Assessment, run_reference_observation, run_s01
from app.services.reference.rebinding import LocatorRebinding, validate_rebindings
from app.services.reference.revision_support import (
    VerifiedRevisionSupport,
    compatible_locator_revision,
    compatible_revision,
)
from app.services.reference.service import ReferenceService, ReviewedPurposeSupport
from tests.r03.support import NOW, mutate
from tests.r03.test_external_read import accept, setup
from tests.r03.test_playa_service_flow import IMPORT_URL, ROOT, URL, form
from tests.r03.test_preparation import prepare, seed_lesson


@pytest.fixture
def base_seed():
    return json.loads((ROOT / "hiphopplaya.json").read_text(encoding="utf8"))


def revised(reference, maximum=12):
    result = deepcopy(reference)
    result["version"] += 1
    for page in result["pages"]:
        for item in page["items"]:
            if item["locator"].get("fixed") != PLAYA.title:
                continue
            for action in item.get("actions", []):
                if action["type"] == "INPUT" and action.get("value_type") == "string":
                    action["constraints"] = [
                        c
                        for c in action.get("constraints") or []
                        if c.get("kind") != "string_length"
                    ] + [{"kind": "string_length", "value": {"max": maximum}}]
    return result


def test_compatible_scope_does_not_accept_locator_or_effect_changes(base_seed):
    old = base_seed["reference"]
    new = revised(old)
    assert compatible_revision(old, new, PLAYA.origin)
    wider = revised(new, 30)
    assert not compatible_revision(new, wider, PLAYA.origin)
    extra = deepcopy(new)
    extra["pages"][0]["items"].append({"locator": {"fixed": "css=#unproven"}})
    assert not compatible_revision(old, extra, PLAYA.origin)
    changed = deepcopy(new)
    changed["pages"][1]["page_url"] += "?other=1"
    assert not compatible_revision(old, changed, PLAYA.origin)


@pytest.mark.parametrize("use_ai,relocate", [(False, False), (True, False), (True, True)])
def test_verified_reference_change_live_service_without_restart(
    base_seed, monkeypatch, use_ai, relocate, *, provider_override=None
):
    monkeypatch.setattr("app.adapters.mock.in_memory._now", lambda: NOW)
    h, client, csrf, owner, browser = setup()
    seed = base_seed["reference"]
    row = h.db.platforms.seed(base_seed["name"], PLAYA.origin, seed, is_supported=True)
    services = h.app.state.services
    ordinary = ReviewedPurposeSupport(
        {(PLAYA.origin, seed["version"], canonical_digest(seed)): frozenset(Purpose)}
    )
    services.support_policy = VerifiedRevisionSupport(ordinary, services.uow_factory)
    services.converter = ConversionEngine(StaticRules(list(candidate_rule_sets())))
    compose_write_projection(services)
    compose_import_projector(services)
    services.write_admission = lambda *_: True
    calls = []
    state = {"title": None, "html": None, "exists": False}

    def execute(command, reference):
        assert command.reference_version == seed["version"] + 1
        plan = compile_board_plan(command, reference, PLAYA.origin)
        calls.append(command.purpose.value)
        if command.purpose is Purpose.DELETE:
            assert state["exists"] and plan.target_url == URL
            state["exists"] = False
        else:
            for _, selector, value, previous in plan.rows:
                if selector in (plan.route.title, PLAYA.body):
                    if selector == plan.route.title and relocate:
                        assert selector == "css=#moved-title" and command.locator_bindings
                    key = "title" if selector == plan.route.title else "html"
                    if command.purpose is Purpose.UPDATE:
                        assert state[key] == previous
                    state[key] = value
            state["exists"] = True
        return AttemptEvidence(
            EffectState.CONFIRMED,
            command.claim_record_id,
            URL,
            command.expected_effects,
            tuple(
                ObservedField(i["field_id"], FieldState.PRESENT, i["value"], "fixture:approved")
                for i in command.inputs
            ),
        )

    def observe(account, target, scope, reference, work):
        assert reference["version"] == seed["version"] + 1
        if scope is ObservationScope.LIST:
            return ObservationEvidence(
                target,
                scope,
                ObservationStatus.CONFIRMED,
                observed_at=NOW,
                items=[
                    {
                        "url": url,
                        "title": "Fixture",
                        "observation": {
                            "registration_status": {
                                "state": "present",
                                "value": "registered",
                                "observed_at": NOW.isoformat(),
                            },
                            **{
                                key: {"state": "unsupported"}
                                for key in ("exposure_status", "review", "student_requests")
                            },
                        },
                    }
                    for url in [IMPORT_URL] + ([URL] if state["exists"] else [])
                ],
            )
        facts = (
            form("Imported", "Description", "<p>Description</p>")
            if target.url == IMPORT_URL
            else form(state["title"], "Description", state["html"])
        )
        return ObservationEvidence(
            target,
            scope,
            ObservationStatus.CONFIRMED,
            observed_at=NOW,
            items=({"url": target.url, "title": facts["title"]},),
            fields=(
                ObservedField("playa_form", FieldState.PRESENT, facts, "browser:2:0123456789abcdef01234567"),
                *(ObservedField(k, FieldState.UNSUPPORTED, None, "fixture:" + k)
                  for k in ("registration_status", "exposure_status", "review", "student_requests")),
            ),
        )

    browser.execute, browser.observe = execute, observe
    latest = {
        "lesson": {
            "title": "A valid long title",
            "description": "Description",
            "keywords": ["홍보"],
        }
    }
    lid = seed_lesson(h, owner, latest=latest)
    user = (client, csrf, owner)
    old = prepare(user, "CREATE", (lid, row.id)).json()["data"]
    assert old["targets"][0]["executable"], old
    base = ReferenceService(h.db).current_snapshot(row.id)
    new, rebindings = (
        relocated(base.reference, PLAYA) if relocate else (revised(base.reference), ())
    )
    evidence = {p["page_url"]: (f"fixture:page:{i}",) for i, p in enumerate(new["pages"])}
    normalized = Observation("complete", new["pages"], evidence, rebindings)
    # The archived V12 candidate file is no longer canonical. Use the runtime
    # contract's current DB_PlatformReference, preserving its internal refs.
    schema_path = Path(__file__).resolve().parents[2] / "app/schemas/openapi-v17.5.json"
    contract = json.loads(schema_path.read_text(encoding="utf8"))
    schema = {"$schema":"https://json-schema.org/draft/2020-12/schema", "components":contract["components"],
              "$defs":{"PlatformReference":{"$ref":"#/components/schemas/DB_PlatformReference"}}}
    change = ReferenceChangeService(
        h.db, schema, lambda b, o, c, changed: b == base and c == new and bool(changed)
    )

    provider_calls = []

    def flow(b):
        if use_ai:
            from datetime import timedelta

            from app.ai.reference_mapping import ma_profile
            from app.ai.runtime import AIRuntime
            from app.ports.model_provider import ModelResult, ModelStatus

            candidate = {
                "target_ref": "title",
                "before": "base-title",
                "observed": "observed-title",
                "proposed": "candidate-title",
                "evidence_ids": ["fixture:title"],
                "change_type": "locator" if relocate else "constraint",
            }
            payload = {
                "reference": {
                    "row_ref": f"reference:{base.row_id}",
                    "version": base.version,
                    "digest": base.digest,
                },
                "scoped_base": [
                    {
                        "ref": "base-title",
                        "label": "Title",
                        "role": "textbox",
                        "control_type": "input",
                    }
                ],
                "observed_projection": [
                    {
                        "ref": "observed-title",
                        "label": "Title",
                        "role": "textbox",
                        "control_type": "input",
                    }
                ],
                "target_candidates": [candidate],
                "scope": "fixture-form",
                "evidence_ids": ["fixture:title"],
                "change_type_allowlist": ["locator" if relocate else "constraint"],
            }
            response = {
                "mapping_status": "candidate",
                **{k: v for k, v in candidate.items() if k != "change_type"},
                "uncertainty_reason": None,
                "concise_rationale": "Same observed control and new length bound",
            }

            class Provider:
                def generate(self, request):
                    provider_calls.append(request)
                    if provider_override is not None:
                        return provider_override.generate(request)
                    return ModelResult(ModelStatus.OK, response, 1, 1)

            runtime = AIRuntime(
                Provider(),
                {"ma-v1": ma_profile(20000, 1000)},
                lambda: NOW,
                transfer_authorized=lambda _: True,
            )  # synthetic fixture only
            outcome = run_reference_observation(
                b,
                lambda _: Assessment("complete", "unresolved", ma_payload=payload),
                change,
                invocation_id="fixture:revision",
                account_id=None,
                deadline=NOW + timedelta(seconds=30),
                runtime=runtime,
                verify_mapping=lambda c, p: c == candidate and p == payload,
                normalize_mapping=lambda b, c: normalized if b == base and c == candidate else None,
            )
        else:
            outcome = run_reference_observation(
                b,
                lambda _: Assessment("complete", "resolved", normalized),
                change,
                invocation_id="fixture:revision",
                account_id=None,
                deadline=NOW,
            )
        assert outcome.status == "CHANGED", outcome
        return outcome

    assert run_s01(services, "fixture-revision", "manual", (base,), flow)["status"] == "SUCCESS"
    assert len(provider_calls) == int(use_ai)
    snapshot = ReferenceService(h.db, services.support_policy).current_snapshot(row.id)
    assert snapshot.reference == new
    current_row = h.db.platforms.list_group(PLAYA.origin)[-1]
    tampered = replace(current_row, reference={**new, "version": new["version"] + 1})
    assert (
        services.support_policy.facts(row.id, tampered, Purpose.CREATE).availability == "unverified"
    )
    assert (
        services.support_policy.facts(
            row.id, h.db.platforms.list_group(PLAYA.origin)[-1], Purpose.CREATE
        ).availability
        == "supported"
    )
    assert (
        mutate(
            client,
            "POST",
            "/executions",
            csrf,
            json={
                "preparation_id": old["preparation_id"],
                "targets": [{"platform_id": row.id, "lesson_id": str(lid)}],
            },
        ).status_code
        == 409
    )
    denied = prepare(user, "CREATE", (lid, row.id)).json()["data"]["targets"][0]
    if relocate:
        assert denied["executable"], denied
        assert snapshot.locator_bindings
        converted = services.converter.convert_form(latest, row.id, snapshot=snapshot)
        assert any(
            i.get("field_id") == "HIPHOPPLAYA-P05-F02"
            and i.get("binding", {}).get("locator") == "css=#moved-title"
            for i in converted.items
        ), converted.items
        assert not calls
    else:
        assert not denied["executable"] and not calls

    def set_title(title):
        lesson = h.db.lessons.get(lid, owner)
        h.db.lessons.update(
            replace(
                lesson,
                latest={"lesson": {**latest["lesson"], "title": title}},
                version=lesson.version + 1,
            ),
            lesson.version,
        )

    def run(operation):
        read_work_id = None
        if operation == "UPDATE":
            read = accept(client, csrf, [{"platform_id": row.id, "lesson_id": str(lid)}])
            assert read.status_code == 202, read.text
            read_work_id = read.json()["data"]["work_id"]
        prep = prepare(user, operation, (lid, row.id), observation_work_id=read_work_id).json()["data"]
        assert prep["targets"][0]["executable"], prep
        res = mutate(
            client,
            "POST",
            "/executions",
            csrf,
            json={
                "preparation_id": prep["preparation_id"],
                "targets": [{"lesson_id": str(lid), "platform_id": row.id}],
            },
        )
        assert res.status_code == 202, res.text
        outcome = client.get(res.headers["location"]).json()["data"]["results"][0]
        assert outcome["external_effect"] == outcome["applied_update"] == "confirmed", outcome

    set_title("Short title")
    run("CREATE")
    set_title("New title")
    run("UPDATE")
    assert state["title"] == "New title"
    read = accept(client, csrf, [{"platform_id": row.id}])
    assert read.status_code == 202
    imported = mutate(
        client,
        "POST",
        "/imports",
        csrf,
        json={
            "work_id": read.json()["data"]["work_id"],
            "targets": [{"platform_id": row.id, "url": IMPORT_URL, "lesson_id": None}],
        },
    )
    assert imported.status_code == 422, imported.text
    assert {lesson.id for lesson in h.db.lessons.list_active(owner)} == {lid}
    assert ReferenceService(h.db, services.support_policy).snapshot(row.id, Purpose.IMPORT)[1].availability == "unsupported"
    run("DELETE")
    assert calls == ["CREATE", "UPDATE", "DELETE"] and not state["exists"]
    # Unobserved direct insertion does not inherit the prior proof or support.
    unverified = h.db.platforms.seed(
        base_seed["name"], PLAYA.origin, revised(new, 10), is_supported=True
    )
    assert (
        services.support_policy.facts(row.id, unverified, Purpose.CREATE).availability
        == "unverified"
    )


def relocated(reference, route):
    new = deepcopy(reference)
    new["version"] += 1
    pairs = []
    for j, page in enumerate(new["pages"]):
        if page["page_url"] not in {route.create, route.edit}:
            continue
        matches = [i for i in page["items"] if i["locator"] == {"fixed": route.title}]
        assert len(matches) == 1
        matches[0]["locator"] = {"fixed": "css=#moved-title"}
        pairs.append(
            LocatorRebinding(
                page["page_url"], route.title, "css=#moved-title", (f"fixture:page:{j}",)
            )
        )
    assert len(pairs) == 2 and compatible_locator_revision(
        reference, new, route.origin, tuple(pairs)
    )
    return new, tuple(pairs)


def test_locator_correspondence_requires_exact_evidence_and_no_unrelated_change(base_seed):
    old = base_seed["reference"]
    new, pairs = relocated(old, PLAYA)
    evidence = {p.page_url: p.evidence_refs for p in pairs}
    assert validate_rebindings(old, new, pairs, evidence)
    assert not validate_rebindings(old, new, (), evidence)
    assert not validate_rebindings(old, new, pairs, {})
    assert not validate_rebindings(
        old, new, (replace(pairs[0], after="css=#unseen"), pairs[1]), evidence
    )
    modified = deepcopy(new)
    modified["pages"][0]["items"].append({"locator": {"fixed": "css=#unexpected"}})
    assert not validate_rebindings(old, modified, pairs, evidence)


def tighten(reference, locations, *, minimum=None, maximum=None):
    result = deepcopy(reference)
    result["version"] += 1
    for page in result["pages"]:
        for item in page["items"]:
            if (page["page_url"], item["locator"].get("fixed")) not in locations:
                continue
            for action in item.get("actions", []):
                if action["type"] != "INPUT" or action.get("value_type") != "string":
                    continue
                constraints = action.get("constraints") or []
                bound = next((c for c in constraints if c.get("kind") == "string_length"), None)
                if bound is None:
                    bound = {"kind": "string_length", "value": {}}
                    constraints.append(bound)
                if minimum is not None:
                    bound["value"]["min"] = minimum
                if maximum is not None:
                    bound["value"]["max"] = maximum
                action["constraints"] = constraints
    return result


@pytest.mark.parametrize("name", ["hiphople", "hiphopplaya", "prompie", "soomgo", "kmong"])
def test_native_writer_consumes_successor_reference(name, tmp_path, monkeypatch):
    """Reuse owner-written offline native browser fixtures with changed Reference inputs only."""
    seed = json.loads((ROOT / f"{name}.json").read_text(encoding="utf8"))
    old = seed["reference"]
    if name in {"hiphople", "hiphopplaya"}:
        from tests.r05 import test_board_normal_flow as fixture

        route, pid = (fixture.LE, 6) if name == "hiphople" else (fixture.PLAYA, 5)
        new = tighten(old, {(route.create, route.title)}, maximum=120)
        assert compatible_revision(old, new, seed["homepage_url"])
        (tmp_path / f"{name}.json").write_text(
            json.dumps({**seed, "reference": new}, ensure_ascii=False), encoding="utf8"
        )
        monkeypatch.setattr(fixture, "ROOT", tmp_path)
        fixture.test_board_browser_offline_create_update_delete(
            route, name, pid, False, monkeypatch
        )
    elif name == "prompie":
        from app.adapters.browser.prompie_lesson import ADD, EDIT
        from tests.r05 import test_prompie_normal_flow as fixture

        new = tighten(old, {(ADD, 'css=input[name="title"]'), (EDIT, "css=#id_title")}, maximum=19)
        assert compatible_revision(old, new, seed["homepage_url"])
        monkeypatch.setattr(fixture, "REF", new)
        fixture.test_prompie_offline_curriculum_crud(True, False, monkeypatch)
        fixture.test_prompie_detail_waits_for_hydrated_controls_and_reads_without_writes()
    elif name == "soomgo":
        from app.adapters.browser.soomgo_services import UPDATE_FIELDS
        from tests.r03 import test_soomgo_update as fixture

        _, page, locator, _, _ = UPDATE_FIELDS[fixture.DESC]
        new = tighten(old, {(page, locator)}, minimum=31)
        assert compatible_revision(old, new, seed["homepage_url"])
        monkeypatch.setattr(fixture, "REF", new)
        original = fixture.command
        monkeypatch.setattr(
            fixture,
            "command",
            lambda *a, **kw: replace(original(*a, **kw), reference_version=new["version"]),
        )
        fixture.test_soomgo_native_ui_save_fixture("success")
    else:
        from tests.r05 import test_kmong_composite_browser as fixture

        loc = next(
            r.binding
            for rs in candidate_rule_sets()
            if rs.platform_key == seed["homepage_url"]
            for r in rs.rules
            if r.field_id == "KMONG-P07-F01"
        )
        new = tighten(old, {(loc["page_url"], loc["locator"])}, minimum=11)
        assert compatible_revision(old, new, seed["homepage_url"])
        target = tmp_path / "app/adapters/platform_seed"
        (target / "references").mkdir(parents=True)
        (target / "references/kmong.json").write_text(
            json.dumps({**seed, "reference": new}, ensure_ascii=False), encoding="utf8"
        )
        (target / "read_roles.json").write_bytes((ROOT.parent / "read_roles.json").read_bytes())
        monkeypatch.setattr(
            fixture, "Path", lambda _: tmp_path / "tests/r05/test_kmong_composite_browser.py"
        )
        fixture.test_same_detail_save_is_used_for_create_and_update(monkeypatch, "create", False)
        fixture.test_same_detail_save_is_used_for_create_and_update(monkeypatch, "update", False)


def test_no_ipc_dispatch_on_reference_generation_race(base_seed, monkeypatch):
    from uuid import uuid4

    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.adapters.platform_seed import load_read_roles
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget
    from app.runtime_browser import StoredReadProfiles
    from tests.r03.fakes import InMemoryDatabase

    db = InMemoryDatabase()
    old = base_seed["reference"]
    row = db.platforms.seed(base_seed["name"], PLAYA.origin, old)
    profiles = StoredReadProfiles(db, load_read_roles())
    assert profiles.for_reference(row.id, old).origin == PLAYA.origin
    db.platforms.seed(base_seed["name"], PLAYA.origin, revised(old))
    worker = BrowserWorkerClient("http://worker.invalid", "x" * 32, profiles, lambda _: True)
    monkeypatch.setattr(
        worker, "_call", lambda *a, **kw: pytest.fail("Stale Reference invoked Worker IPC")
    )
    command = WriteCommand(
        2,
        1,
        1,
        CreateTarget(row.id, uuid4()),
        Purpose.CREATE,
        old["version"],
        expected_effects=("EXTERNAL_CREATE",),
    )
    effect = worker.execute(command, old)
    assert (
        effect.effect is EffectState.NOT_REACHED
        and effect.reason_code == "reference_version_mismatch"
    )
    result = worker.observe(1, command.target, ObservationScope.LIST, old, 1)
    assert result.status is ObservationStatus.UNKNOWN


@pytest.mark.parametrize("name", ["hiphopplaya", "hiphople"])
def test_native_board_title_relocation_uses_only_new_dom_control(name):
    import html
    from types import SimpleNamespace
    from uuid import UUID

    from app.adapters.browser.board import LE, PLAYA, _bind, execute_board_page
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget, LinkedDetail
    from playwright.sync_api import sync_playwright

    route = PLAYA if name == "hiphopplaya" else LE
    raw = json.loads((ROOT / f"{name}.json").read_text(encoding="utf8"))["reference"]
    reference, pairs = relocated(raw, route)
    bindings = tuple((p.page_url, p.before, p.after) for p in pairs)
    target_url = _bind(route.detail, "314")
    edit_url = _bind(route.edit, "314")
    state = {
        "title": "",
        "body": "",
        "category": "홍보" if route is PLAYA else "27718911",
        "writes": [],
    }
    write_url = route.origin + ("/g2/bbs/write_update.php" if route is PLAYA else "/fixture-write")

    # The actual old DOM input name is gone. The approved, uniquely observed
    # replacement is the only text control; a decoy retains neither identity.
    def form_html():
        iframe_id = 'id="editor_ifr"' if route is PLAYA else 'class="cke_wysiwyg_frame"'
        category = "ca_name" if route is PLAYA else "category_srl"
        submit = "submit_button" if route is PLAYA else "cmd_reg"
        iframe = html.escape(
            "<body contenteditable=true>"
            + (state["body"] if route is PLAYA else html.escape(state["body"]))
            + "</body>",
            quote=True,
        )
        attrs = (
            "name='fwrite' method='post' onsubmit='return fwrite_submit(this);'"
            if route is PLAYA
            else f"action='{write_url}' method='post'"
        )
        api = (
            """<textarea id='editor' hidden></textarea><script>window.tinymce={get(id){return id==='editor'?{getBody(){return document.querySelector('#editor_ifr').contentDocument.body},setContent(h){this.getBody().innerHTML=h},save(){}}:null}}</script>"""
            if route is PLAYA
            else ""
        )
        prop = "innerHTML" if route is PLAYA else "innerText"
        return f"""<form {attrs}><input id='moved-title' value='{html.escape(state["title"], quote=True)}'>
        {api}<select name='{category}'><option value='{state["category"]}'>{state["category"]}</option></select>
        <iframe {iframe_id} srcdoc="{iframe}"></iframe><button id='{submit}' type='button'>Save</button></form>
        <script>document.querySelector('button').onclick=e=>{{e.preventDefault();let payload={{title:document.querySelector('#moved-title').value,body:document.querySelector('iframe').contentDocument.body.{prop},category:document.querySelector('select').value}};fetch('{write_url}',{{method:'POST',body:JSON.stringify(payload)}}).then(()=>location.href='{target_url}');}}</script>"""

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(service_workers="block")

        def route_request(r):
            request = r.request
            if request.method == "POST" and request.url == write_url:
                state.update(request.post_data_json)
                state["writes"].append(state["title"])
                r.fulfill(status=200, body="ok")
                return
            if request.method == "GET" and request.url in (route.create, edit_url):
                r.fulfill(status=200, content_type="text/html; charset=utf-8", body=form_html())
                return
            if request.method == "GET" and request.url == target_url:
                r.fulfill(
                    status=200,
                    content_type="text/html; charset=utf-8",
                    body=f'<a href="{edit_url}">Edit</a>',
                )
                return
            r.abort()

        context.route("**/*", route_request)
        page = context.new_page()
        page.set_default_timeout(3000)
        page.set_default_navigation_timeout(3000)
        lesson = UUID(int=1)

        def command(purpose, title, previous=None, proof=bindings):
            base = route.create if purpose is Purpose.CREATE else route.edit
            data = [("title", "css=#moved-title", title, previous)]
            if purpose is Purpose.CREATE:
                data += [
                    ("body", route.body, "<p>Body</p>" if route is PLAYA else "Body", None),
                    ("category", route.category, state["category"], None),
                ]
            return WriteCommand(
                2,
                1,
                1,
                CreateTarget(1, lesson)
                if purpose is Purpose.CREATE
                else LinkedDetail(1, lesson, target_url),
                purpose,
                reference["version"],
                inputs=tuple(
                    {
                        "field_id": f,
                        "binding": {"page_url": base, "locator_kind": "fixed", "locator": loc},
                        "value": value,
                        **({"expected_previous": old} if old is not None else {}),
                    }
                    for f, loc, value, old in data
                ),
                expected_effects=(f"EXTERNAL_{purpose.value}",),
                locator_bindings=proof,
            )

        try:
            from app.adapters.browser.write_plan import WritePlanRejected

            with pytest.raises(WritePlanRejected):
                compile_board_plan(
                    command(Purpose.CREATE, "New title", proof=()), reference, route.origin
                )
            assert not state["writes"]
            for purpose, title, previous in (
                (Purpose.CREATE, "New title", None),
                (Purpose.UPDATE, "Edited title", "New title"),
            ):
                cmd = command(purpose, title, previous)
                plan = compile_board_plan(cmd, reference, route.origin)
                assert plan.route.title == "css=#moved-title"
                action=context.new_page() if route is PLAYA else page
                action.set_default_timeout(3000)
                action.set_default_navigation_timeout(3000)
                try:
                    result = execute_board_page(
                        action, plan, cmd, reference, SimpleNamespace(navigation_timeout_ms=3000)
                    )
                finally:
                    if action is not page:action.close()
                assert result.effect is EffectState.CONFIRMED, result
                assert state["title"] == title
            assert state["writes"] == ["New title", "Edited title"]
        finally:
            context.close()
            browser.close()


def relocate_one(reference, page_url, before, after):
    new = deepcopy(reference)
    new["version"] += 1
    page = next(p for p in new["pages"] if p["page_url"] == page_url)
    item = next(i for i in page["items"] if i["locator"] == {"fixed": before})
    item["locator"] = {"fixed": after}
    return new, (LocatorRebinding(page_url, before, after, ("fixture:field",)),)


def test_kmong_relocated_create_title_native(tmp_path, monkeypatch):
    from app.services.preparation import platform_rules
    from tests.r05 import test_kmong_composite_browser as fixture

    seed = json.loads((ROOT / "kmong.json").read_text(encoding="utf8"))
    sets = tuple(candidate_rule_sets())
    rules = next(r for r in sets if r.platform_key == seed["homepage_url"])
    rule = next(r for r in rules.rules if r.field_id == "KMONG-P07-F01")
    before = rule.binding["locator"]
    after = "placeholder=New title control"
    new, pairs = relocate_one(seed["reference"], rule.binding["page_url"], before, after)
    assert compatible_locator_revision(seed["reference"], new, seed["homepage_url"], pairs)
    from app.services.reference.service import ReferenceSnapshot
    from tests.r03.test_platform_full_form_preview import _normal_package

    latest = {
        "lesson": {
            "title": "new synthetic title",
            "description": "A detailed description for a test lesson." * 5,
            "packages": [_normal_package()],
        }
    }
    runtime = tuple((p.page_url, p.before, p.after) for p in pairs)
    snapshot = ReferenceSnapshot(
        1, 2, new["version"], canonical_digest(new), new, seed["homepage_url"], runtime
    )
    result = ConversionEngine(StaticRules(sets)).convert_form(latest, 1, snapshot=snapshot)
    assert any(
        i["field_id"] == rule.field_id and (i.get("binding") or {}).get("locator") == after
        for i in result.items
    )
    # Only the browser fixture builder is given a synthetic relocated DOM.
    fixture_rules = tuple(
        replace(
            rs,
            rules=tuple(
                replace(r, binding={**r.binding, "locator": after})
                if r.field_id == rule.field_id and rs.platform_key == rules.platform_key
                else r
                for r in rs.rules
            ),
        )
        for rs in sets
    )
    monkeypatch.setattr(platform_rules, "candidate_rule_sets", lambda: fixture_rules)
    target = tmp_path / "app/adapters/platform_seed"
    (target / "references").mkdir(parents=True)
    (target / "references/kmong.json").write_text(
        json.dumps({**seed, "reference": new}, ensure_ascii=False), encoding="utf8"
    )
    (target / "read_roles.json").write_bytes((ROOT.parent / "read_roles.json").read_bytes())
    monkeypatch.setattr(
        fixture, "Path", lambda _: tmp_path / "tests/r05/test_kmong_composite_browser.py"
    )
    fixture.test_same_detail_save_is_used_for_create_and_update(monkeypatch, "create", False)


def test_prompie_relocated_create_title_native(monkeypatch):
    from app.adapters.browser.prompie_lesson import ADD
    from playwright.sync_api import Route
    from tests.r05 import test_prompie_normal_flow as fixture

    old = fixture.REF
    before = 'css=input[name="title"]'
    after = "css=#moved-title"
    reference, pairs = relocate_one(old, ADD, before, after)
    assert compatible_locator_revision(old, reference, "https://prompie.com", pairs)
    bindings = tuple((p.page_url, p.before, p.after) for p in pairs)
    monkeypatch.setattr(fixture, "REF", reference)
    command = fixture.command

    def new_command(*args, **kwargs):
        cmd = command(*args, **kwargs)
        items = tuple(
            {**r, "binding": {**r["binding"], "locator": after}}
            if cmd.purpose is Purpose.CREATE and r["binding"]["locator"] == before
            else r
            for r in cmd.inputs
        )
        return replace(cmd, inputs=items, locator_bindings=bindings)

    monkeypatch.setattr(fixture, "command", new_command)
    fulfill = Route.fulfill

    def altered_form(route, *args, **kwargs):
        if (
            route.request.url == fixture.ADD_URL
            and route.request.method == "GET"
            and isinstance(kwargs.get("body"), str)
        ):
            kwargs["body"] = kwargs["body"].replace(
                'id="id_title"', 'id="moved-title" name="id_title"'
            )
        return fulfill(route, *args, **kwargs)

    monkeypatch.setattr(Route, "fulfill", altered_form)
    fixture.test_prompie_offline_curriculum_crud(True, False, monkeypatch)


def test_soomgo_relocated_faq_native_preserves_whole_group():
    import html

    from app.adapters.browser.soomgo_services import (
        FAQ_EDIT,
        PROFILE_EDIT,
        PROFILE_PUT_URL,
        UPDATE_FIELDS,
        execute_soomgo_update,
    )
    from app.ports.external import WriteCommand
    from app.ports.types import LinkedDetail
    from app.services.lesson.soomgo_fields import FAQ_QUESTIONS
    from playwright.sync_api import sync_playwright
    from tests.r03.test_soomgo_update import REF, URL

    field = "SOOMGO-QNA-1"
    before = UPDATE_FIELDS[field][2]
    after = "css=#moved-qna"
    ref, pairs = relocate_one(REF, FAQ_EDIT, before, after)
    assert compatible_locator_revision(REF, ref, "https://soomgo.com", pairs)
    aliases = tuple((p.page_url, p.before, p.after) for p in pairs)
    qna = [{"id": i, "answer": f"Answer {i}", "extra": "preserve"} for i in range(1, 6)]
    expected = [{**qna[0], "answer": "Updated answer"}, *qna[1:]]
    state = {"qna": qna, "puts": 0}
    endpoint = PROFILE_PUT_URL.format(user_id="123")
    cors = {
        "Access-Control-Allow-Origin": "https://soomgo.com",
        "Access-Control-Allow-Credentials": "true",
        "Access-Control-Allow-Methods": "GET,PUT,OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type",
    }

    def editor():
        fields = "".join(
            f"<textarea {'id=moved-qna' if i == 1 else 'name=qna_' + str(i)}>{html.escape(row['answer'])}</textarea>"
            for i, row in enumerate(state["qna"], 1)
        )
        return (
            fields
            + f"""<button disabled>등록하기</button><script>
        let base; fetch('{endpoint}',{{credentials:'include'}}).then(r=>r.json()).then(data=>{{base=data.response.qna;document.querySelector('button').disabled=false}});
        document.querySelector('button').onclick=()=>fetch('{endpoint}',{{method:'PUT',credentials:'include',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{qna:base.map((r,i)=>({{...r,answer:document.querySelectorAll('textarea')[i].value}}))}})}});
        </script>"""
        )

    def public_form():
        return (
            '<div class="profile-info"><h1 class="profile-name">Teacher</h1><p>Music lessons</p></div><div id="about"><div class="profile-service-desc"><span class="description">Description</span></div><div class="profile-service-list"><button>Rap</button></div></div><div id="FAQ"><ul>'
            + "".join(
                f'<li><div class="question">Q. {html.escape(question)}</div><div class="answer">{html.escape(row["answer"])}</div></li>'
                for question, row in zip(FAQ_QUESTIONS, state["qna"], strict=True)
            )
            + "</ul></div>"
        )

    def handler(r):
        request = r.request
        if request.url == PROFILE_EDIT and request.method == "GET":
            r.fulfill(
                status=200,
                content_type="text/html; charset=utf-8",
                body=f'<a href="{URL}">미리보기</a>',
            )
            return
        if request.url == URL and request.method == "GET":
            r.fulfill(status=200, content_type="text/html; charset=utf-8", body=public_form())
            return
        if request.url == FAQ_EDIT and request.method == "GET":
            r.fulfill(status=200, content_type="text/html; charset=utf-8", body=editor())
            return
        if request.url == endpoint and request.method == "GET":
            r.fulfill(status=200, headers=cors, json={"response": {"qna": state["qna"]}})
            return
        if request.url == endpoint and request.method == "OPTIONS":
            r.fulfill(status=204, headers=cors)
            return
        if request.url == endpoint and request.method == "PUT":
            assert request.post_data_json == {"qna": expected}
            state["qna"] = request.post_data_json["qna"]
            state["puts"] += 1
            r.fulfill(status=200, headers=cors, json={})
            return
        r.abort()

    from uuid import UUID

    cmd = WriteCommand(
        2,
        1,
        1,
        LinkedDetail(1, UUID(int=1), URL),
        Purpose.UPDATE,
        ref["version"],
        inputs=(
            {
                "field_id": field,
                "binding": {"page_url": FAQ_EDIT, "locator_kind": "fixed", "locator": after},
                "status": "READY",
                "value_type": "string",
                "expected_previous": "Answer 1",
                "value": "Updated answer",
            },
        ),
        expected_effects=("EXTERNAL_UPDATE",),
        locator_bindings=aliases,
    )
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True)
        context = browser.new_context(service_workers="block")
        context.route("**/*", handler)
        try:
            page = context.new_page()
            result = execute_soomgo_update(page, cmd, ref)
            assert result.effect is EffectState.CONFIRMED, result
            assert state["qna"] == expected and state["puts"] == 1
        finally:
            context.close()
            browser.close()


def test_verified_locator_lineage_composes_and_rejects_another_role():
    from app.services.reference.revision_support import _compose_role_bindings

    a = LocatorRebinding(PLAYA.create, PLAYA.title, "css=#first", ("fixture:a",))
    b = LocatorRebinding(PLAYA.create, "css=#first", "css=#second", ("fixture:b",))
    assert _compose_role_bindings(PLAYA.origin, [(b,), (a,)]) == (
        (PLAYA.create, PLAYA.title, "css=#second"),
    )
    forged = LocatorRebinding(PLAYA.create, PLAYA.category, "css=#second", ("fixture:bad",))
    assert _compose_role_bindings(PLAYA.origin, [(forged,)]) is None


def test_worker_private_contract_carries_only_committed_locator_bindings(base_seed, monkeypatch):
    from uuid import uuid4

    from app.adapters.browser.worker_client import BrowserWorkerClient
    from app.adapters.platform_seed import load_read_roles
    from app.browser_worker import ExecuteBody
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget
    from app.runtime_browser import StoredReadProfiles
    from tests.r03.fakes import InMemoryDatabase

    db = InMemoryDatabase()
    old = base_seed["reference"]
    row = db.platforms.seed(base_seed["name"], PLAYA.origin, old)
    new, pairs = relocated(old, PLAYA)
    db.platforms.seed(base_seed["name"], PLAYA.origin, new)
    aliases = tuple((p.page_url, p.before, p.after) for p in pairs)
    worker = BrowserWorkerClient(
        "http://worker.invalid", "x" * 32, StoredReadProfiles(db, load_read_roles()), lambda _: True
    )
    calls = []

    def fake_call(path, body, **kw):
        assert path == "/internal/v1/execute"
        parsed = ExecuteBody.model_validate(body)
        assert tuple(parsed.locator_bindings) == aliases and parsed.reference == new
        calls.append(parsed)
        return {
            "effect": "not_reached",
            "claim_record_id": 2,
            "reason_code": "precondition_failed",
            "failure_stage": "browser_creation",
        }

    monkeypatch.setattr(worker, "_call", fake_call)
    command = WriteCommand(
        2,
        1,
        1,
        CreateTarget(row.id, uuid4()),
        Purpose.CREATE,
        new["version"],
        expected_effects=("EXTERNAL_CREATE",),
        locator_bindings=aliases,
    )
    assert worker.execute(command, new).effect is EffectState.NOT_REACHED
    assert len(calls) == 1
