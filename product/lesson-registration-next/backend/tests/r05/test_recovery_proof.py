"""Independent no-effect witness; complete before/after and unopened fence required."""

from uuid import UUID

import pytest
from app.adapters.browser.recovery_proof import CompleteSnapshot, PreEffectWitness
from app.ports.external import AttemptEvidence, EffectState, WriteCommand, WriteFailureStage
from app.ports.types import CreateTarget, Purpose
from app.services.operations.retry import valid_proof


@pytest.mark.parametrize(
    "mode",
    [
        "verified",
        "incomplete",
        "changed",
        "wrong_scope",
        "opened",
        "dispatched",
        "unknown",
        "observer_error",
    ],
)
def test_pre_effect_witness_proves_only_a_complete_unchanged_scope(mode):
    cmd = WriteCommand(
        1, 2, 3, CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")), Purpose.CREATE, 1
    )
    snapshots = [
        CompleteSnapshot("scope", {"ids": ["123"]}, True),
        CompleteSnapshot("scope", {"ids": ["123"]}, True),
    ]
    if mode == "incomplete":
        snapshots[1] = CompleteSnapshot("scope", {}, False)
    if mode == "changed":
        snapshots[1] = CompleteSnapshot("scope", {"ids": ["123", "124"]}, True)
    if mode == "wrong_scope":
        snapshots[1] = CompleteSnapshot("different", {"ids": ["123"]}, True)

    def observer():
        result = snapshots.pop(0)
        if mode == "observer_error" and not snapshots:
            raise RuntimeError("fixture")
        return result

    witness = PreEffectWitness(cmd, "scope", observer)
    if mode == "opened":
        witness.open_effect_gate()
    if mode == "dispatched":
        witness.note_effect_dispatch()
    attempt = AttemptEvidence(
        EffectState.UNKNOWN if mode == "unknown" else EffectState.NOT_REACHED,
        1,
        reason_code="structure_changed",
        failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
    )
    proof = witness.conclude(attempt)
    assert valid_proof(cmd, attempt, proof) == (mode == "verified")
    assert witness.conclude(attempt) is None


@pytest.mark.parametrize(
    "total,ids,network_total,expected",
    [
        (2, ["1", "2"], 2, True),
        (3, ["1", "2"], 3, False),
        (2, ["1", "1"], 2, False),
        (2, ["1", "2"], 3, False),
        (2, ["1", "2"], None, False),
    ],
)
def test_kmong_native_create_scope_requires_complete_unique_own_list(
    total, ids, network_total, expected
):
    from uuid import UUID

    from app.adapters.browser.recovery_proof import KMONG_COUNTS_URL, capture_kmong_create_scope
    from app.adapters.browser.reference_profile import read_profile
    from app.adapters.platform_seed import load_read_roles, load_seeds
    from app.ports.external import WriteCommand
    from app.ports.types import CreateTarget, Purpose
    from playwright.sync_api import Error, sync_playwright

    seed = load_seeds()[0]
    profile = read_profile(
        1, seed.homepage_url, seed.reference, load_read_roles()[seed.homepage_url]
    )
    cmd = WriteCommand(
        1,
        2,
        3,
        CreateTarget(1, UUID("11111111-1111-4111-8111-111111111111")),
        Purpose.CREATE,
        seed.reference["version"],
    )
    import re

    total_label = re.search(r'aria-label="([^"]+)"', profile.list_total_selector).group(1)
    row_label = re.search(r'aria-label="([^"]+)"', profile.list_item_selector).group(1)
    listing = f'<aside><a href="/@fixture">owner</a></aside><nav aria-label="{total_label}"><a href="?statusType=ALL">{total}</a></nav><main>'
    for ident in ids:
        listing += f'<div class="py-6"><nav aria-label="{row_label}"></nav><span>#{ident}</span><h3>Fixture title</h3><span class="font-bold typo-14">TEMP</span></div>'
    listing += "</main>"
    if network_total is not None:
        listing += f"<script>fetch('{KMONG_COUNTS_URL}').then(r=>r.json())</script>"
    with sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        context = browser.new_context(service_workers="block")
        page = context.new_page()

        def route_request(route):
            if route.request.url == profile.list_path:
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=listing)
            elif route.request.url == KMONG_COUNTS_URL:
                route.fulfill(
                    status=200,
                    headers={"Access-Control-Allow-Origin": "https://kmong.com"},
                    json={"statusCounts": [{"status": "TEMP", "count": network_total}]},
                )
            else:
                route.abort()

        page.route("**/*", route_request)
        try:
            snapshot = capture_kmong_create_scope(page, profile, cmd, timeout_ms=1000)
            assert (snapshot is not None) == expected
            if snapshot is not None:
                assert snapshot.complete and len(snapshot.facts["rows"]) == total
        finally:
            context.close()
            browser.close()


@pytest.mark.parametrize("try_write", [False, True])
def test_native_read_fence_blocks_real_browser_post_and_invalidates_proof(try_write):
    from app.adapters.browser.recovery_proof import ReadOnlyEffectFence
    from playwright.sync_api import Error, sync_playwright
    from tests.r05.fake_site import FakeSite

    cmd = WriteCommand(
        1, 2, 3, CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")), Purpose.CREATE, 1
    )
    with FakeSite() as site, sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(headless=True)
        except Error:
            pytest.skip("test browser unavailable")
        context = browser.new_context(service_workers="block")
        context.add_cookies([{"name": "sid", "value": "sid-alice", "url": site.origin}])
        page = context.new_page()
        url = site.origin + "/my/items"
        fence = ReadOnlyEffectFence(
            context, (page,), frozenset({url}), service_workers_blocked=True
        )

        def observe():
            response = page.goto(url, wait_until="domcontentloaded")
            if response is None or response.status != 200:
                return None
            ids = page.locator("li.item a.link").evaluate_all("nodes=>nodes.map(n=>n.href)")
            return CompleteSnapshot("scope", ids, len(ids) == 2)

        try:
            witness = fence.witness(cmd, "scope", observe)
            if try_write:
                page.evaluate(
                    "async()=>{try{await fetch('/fixture-write',{method:'POST'})}catch(e){}}"
                )
            attempt = AttemptEvidence(
                EffectState.NOT_REACHED,
                1,
                reason_code="structure_changed",
                failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
            )
            proof = witness.conclude(attempt)
            assert valid_proof(cmd, attempt, proof) == (not try_write)
            assert site.unsafe_hits == []
            assert fence.blocked >= int(try_write)
        finally:
            fence.close()
            context.close()
            browser.close()


@pytest.mark.parametrize(
    "mode,valid",
    [
        ("complete", True),
        ("partial", False),
        ("wrong_scope", False),
        ("duplicate", False),
        ("missing_status", False),
    ],
)
def test_existing_owned_board_reader_must_prove_complete_scope(monkeypatch, mode, valid):
    from types import SimpleNamespace

    from app.adapters.browser import board_read
    from app.adapters.browser.recovery_proof import capture_owned_create_scope
    from app.ports.external import ObservationStatus

    cmd = WriteCommand(
        1, 2, 3, CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")), Purpose.CREATE, 5
    )
    items = [
        {
            "url": "https://hiphopplaya.com/g2/bbs/board.php?bo_table=advertise&wr_id=1",
            "title": "Fixture title",
            "observation": {
                "registration_status": {
                    "state": "present",
                    "value": "registered",
                    "observed_at": "later",
                }
            },
        }
    ]
    if mode == "wrong_scope":
        items[0]["url"] = items[0]["url"].replace("advertise", "topicbox")
    if mode == "duplicate":
        items.append(items[0])
    if mode == "missing_status":
        items[0]["observation"] = {}
    monkeypatch.setattr(
        board_read,
        "read_playa_own",
        lambda *_: (
            ObservationStatus.PARTIAL if mode == "partial" else ObservationStatus.CONFIRMED,
            items,
        ),
    )
    proof = capture_owned_create_scope(
        None, SimpleNamespace(origin="https://hiphopplaya.com", platform_id=7), cmd, {"version": 5}
    )
    assert (proof is not None) == valid
    if proof:
        assert proof.facts[0]["status"] == "registered" and "observed_at" not in proof.facts[0]


@pytest.mark.parametrize(
    "origin,url,reader_name",
    [
        ("https://hiphople.com", "https://hiphople.com/market/1", "read_le_own"),
        (
            "https://prompie.com",
            "https://prompie.com/partners/profile/me/lesson/fixture/",
            "read_prompie_own",
        ),
    ],
)
def test_native_create_scope_requires_real_platform_target_kind(
    monkeypatch, origin, url, reader_name
):
    from types import SimpleNamespace

    from app.adapters.browser import board_read, prompie_lesson
    from app.adapters.browser.recovery_proof import capture_owned_create_scope
    from app.ports.external import ObservationStatus

    cmd = WriteCommand(
        1, 2, 3, CreateTarget(7, UUID("11111111-1111-4111-8111-111111111111")), Purpose.CREATE, 3
    )
    profile = SimpleNamespace(origin=origin, platform_id=7)
    item = {
        "url": url,
        "title": "Fixture title",
        "observation": {"registration_status": {"state": "present", "value": "registered"}},
    }
    module = prompie_lesson if reader_name == "read_prompie_own" else board_read
    monkeypatch.setattr(module, reader_name, lambda *_: (ObservationStatus.CONFIRMED, [item]))
    assert capture_owned_create_scope(None, profile, cmd, {"version": 3}) is not None
    item["url"] = origin + "/unrelated"
    assert capture_owned_create_scope(None, profile, cmd, {"version": 3}) is None


@pytest.mark.parametrize(
    "mode,valid",
    [
        ("complete", True),
        ("missing_baseline", False),
        ("wrong_owner", False),
        ("changed_before", False),
    ],
)
def test_soomgo_snapshot_checks_native_group_and_exact_profile(monkeypatch, mode, valid):
    from types import SimpleNamespace

    from app.adapters.browser import soomgo_services as native
    from app.adapters.browser.recovery_proof import capture_soomgo_update_scope
    from app.ports.types import LinkedDetail

    target = "https://soomgo.com/profile/users/123"
    cmd = WriteCommand(
        1,
        2,
        3,
        LinkedDetail(7, UUID("11111111-1111-4111-8111-111111111111"), target),
        Purpose.UPDATE,
        4,
    )
    page = SimpleNamespace()
    listeners = {}
    page.on = lambda event, cb: listeners.update({event: cb})
    page.remove_listener = lambda event, cb: listeners.pop(event)
    profile = SimpleNamespace(origin="https://soomgo.com", platform_id=7)
    monkeypatch.setattr(
        native,
        "compile_soomgo_update",
        lambda *_: {
            "description": [{"field": "SOOMGO-P06.2-F01", "before": "old", "after": "new"}]
        },
    )
    monkeypatch.setattr(
        native,
        "open_own_soomgo_profile",
        lambda *_: target if mode != "wrong_owner" else target + "4",
    )

    def controls(*_):
        body = (
            {"response": {"serviceDescription": "old"}}
            if mode != "missing_baseline"
            else {"response": {}}
        )
        listeners["response"](
            SimpleNamespace(
                url=native.PROFILE_PUT_URL.format(user_id=123),
                request=SimpleNamespace(method="GET"),
                status=200,
                json=lambda: body,
            )
        )
        return {
            "SOOMGO-P06.2-F01": SimpleNamespace(
                input_value=lambda: "old" if mode != "changed_before" else "other"
            )
        }

    monkeypatch.setattr(native, "_open_update_group", controls)
    result = capture_soomgo_update_scope(page, profile, cmd, {"version": 4})
    assert (result is not None) == valid
    assert listeners == {}

@pytest.mark.parametrize("staffs,valid", [(1, True), (True, False), (None,False)])
def test_soomgo_recovery_uses_fresh_typed_native_intro_baseline(monkeypatch, staffs, valid):
    from types import SimpleNamespace
    from app.adapters.browser import soomgo_services as native
    from app.adapters.browser.recovery_proof import capture_soomgo_update_scope
    from app.ports.types import LinkedDetail
    target = "https://soomgo.com/profile/users/123"
    cmd = WriteCommand(1, 2, 3, LinkedDetail(7, UUID("11111111-1111-4111-8111-111111111111"), target),
                       Purpose.UPDATE, 6)
    page = SimpleNamespace()
    profile = SimpleNamespace(origin="https://soomgo.com", platform_id=7)
    monkeypatch.setattr(native, "compile_soomgo_update", lambda *_: {
        "intro": [{"field":"SOOMGO-P06.1-F02","before":"old","after":"new"}]})
    monkeypatch.setattr(native, "open_own_soomgo_profile", lambda *_: target)
    full = {"nickName":"Teacher","intro":"old","basic":{"callStartTm":10,"callEndTm":20,"unrelated":True},
            "additional":{"staffs":staffs,"unrelated":False},"links":[{"type":"HOME","url":""}],
            "providerId":456,"role":"provider","services":[{"name":"Rap"}]}
    def fresh(_page,endpoint,resolved):
        assert endpoint==native.PROFILE_PUT_URL.format(user_id=123)
        return {"SOOMGO-P06.1-F02":SimpleNamespace(input_value=lambda:"old")},full
    monkeypatch.setattr(native,"_open_intro_with_snapshot",fresh)
    result=capture_soomgo_update_scope(page,profile,cmd,{"version":6})
    assert (result is not None) == valid
