def observed_fixture(
    tmp_path, monkeypatch, mode, *, provider_override=None
):
    from app.adapters.browser.recovery_proof import CompleteSnapshot, PreEffectWitness
    from app.config import Settings
    from app.ports.external import (
        AttemptEvidence,
        EffectState,
        FieldState,
        ObservedField,
        WriteFailureStage,
    )
    from app.ports.types import OperationType
    from app.services.identity.ai_consent import account_transfer_gate
    from app.services.operations.recovery_execution import compose_recovery_execution
    from tests.r03.support import mutate
    from tests.r03.test_applied_write import TITLE, write_fixture
    from tests.r03.test_applied_write import URL as RESULT_URL

    harness, api, csrf, account, external, lesson_id, body = write_fixture("CREATE")
    native_mode = mode.startswith("native_")
    services = harness.app.state.services
    worker_app = create_browser_worker_app(
        {"BROWSER_WORKER_TOKEN": TOKEN, "BROWSER_PROFILE_ROOT": str(tmp_path / "profiles")}
    )
    registry = worker_app.state.recovery_sessions
    state = {"server_rows": [], "writes": 0}
    commands = []
    active = {"ok": True}
    model_calls = []
    registry.clock = services.clock
    row = harness.db.accounts.get(account)
    harness.db.accounts.update_settings(
        account,
        {
            **row.settings,
            "ai_data_transfer": {"allowed": mode != "no_consent", "policy_version": "notice-1"},
        },
        row.version,
    )
    with ThreadPoolExecutor(max_workers=1) as owner:

        def start():
            pw = sync_playwright().start()
            try:
                browser = pw.chromium.launch(headless=True)
            except Error:
                pw.stop()
                return False
            ctx = browser.new_context(service_workers="block")
            page = ctx.new_page()

            def route(r):
                if r.request.url == URL and r.request.method == "GET":
                    r.fulfill(
                        status=200,
                        content_type="text/html",
                        body='<form id="form"><label>Title<input id="changed"></label><button id="changed-save" type="button">Save</button></form>',
                    )
                else:
                    r.abort()

            ctx.route("**/*", route)
            page.goto(URL)
            state.update(pw=pw, browser=browser, ctx=ctx, page=page)
            return True

        if not owner.submit(start).result():
            pytest.skip("test browser unavailable")

        def run(account_id, platform, work, fn):
            assert account_id == account and platform == 1 and work == commands[-1].work_record_id
            return True, owner.submit(fn, state["page"]).result()

        monkeypatch.setattr(worker_app.state.viewer, "run_authorized_write", run)
        try:
            with TestClient(worker_app) as worker:
                headers = {"Authorization": f"Bearer {TOKEN}"}
                transport = BrowserWorkerClient(
                    "http://worker.test", TOKEN, lambda *_: None, lambda _: True
                )

                def rpc(path, payload):
                    r = worker.post(path, json=payload, headers=headers)
                    if r.status_code != 200:
                        raise RuntimeError("worker unavailable")
                    if (
                        mode == "lost_save_reply"
                        and path.endswith("/step")
                        and payload["tool_request"]["tool_name"] == "click"
                    ):
                        raise TimeoutError("reply lost after save")
                    if mode == "native_lost_reply" and path.endswith("/native"):
                        event("reply_lost_after_native_save")
                        raise TimeoutError("reply lost after native save")
                    return r.json()

                monkeypatch.setattr(transport, "_call", rpc)

                def first(command, reference):
                    commands.append(command)

                    def preflight():
                        page = state["page"]
                        witness = PreEffectWitness(
                            command,
                            "fixture-own-list",
                            lambda: CompleteSnapshot(
                                "fixture-own-list", list(state["server_rows"]), True
                            ),
                        )
                        assert page.locator("#old-save").count() == 0
                        event("t1_structure_detection")
                        attempt = AttemptEvidence(
                            EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code="structure_changed",
                            failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
                        )
                        proof = witness.conclude(attempt)
                        scope = RecoveryScope(
                            frozenset({"edit"}),
                            {"edit": frozenset({"form"})},
                            {"save": "edit"},
                            {} if native_mode else {"title": FieldScope("edit", frozenset({"v1"}))},
                        )

                        def build_broker(second, invocation, deadline):
                            commands.append(second)
                            claims = harness.db.operations.find_by_first_ref(
                                second.work_record_id, OperationType.TASK, "CREATE_EXTERNAL"
                            )
                            assert [c.data["attempt_no"] for c in claims] == [1, 2] and claims[
                                -1
                            ].id == second.claim_record_id
                            assert (
                                harness.db.operations.find_by_first_ref(
                                    claims[0].id, OperationType.END
                                )[0].data["result"]["external_effect"]
                                == "not_reached"
                            )

                            def native(call, loc, val):
                                if call.tool_name == "fill":
                                    loc.fill(val)
                                    return HostResult("completed", "not_reached")
                                assert call.tool_name == "click" and loc.is_enabled()
                                loc.click()
                                state["writes"] += 1
                                state["server_rows"].append(
                                    {
                                        "url": RESULT_URL,
                                        "title": page.locator("#changed").input_value(),
                                    }
                                )
                                return HostResult("completed", "confirmed", ("ev-save",))

                            host = PlaywrightRecoveryHost(
                                page,
                                pages={"edit": URL},
                                scopes={("edit", "form"): "#form"},
                                semantics={
                                    "title": SemanticControl(
                                        "edit", "form", "textbox", "Title", "input", "#old"
                                    ),
                                    "save": SemanticControl(
                                        "edit", "form", "button", "Save", "button", "#old-save"
                                    ),
                                },
                                values={"v1": TITLE},
                                active=lambda: active["ok"],
                                read_guard_active=lambda: True,
                                effect_executor=native,
                            )
                            return ToolBroker(
                                scope,
                                host,
                                services.clock,
                                deadline,
                                8,
                                invocation,
                                lambda: active["ok"],
                                current_page="edit",
                                candidate_only=native_mode,
                            )

                        def independent(cmd, broker):
                            event("t4_worker_independent_readback")
                            if state["server_rows"] == [{"url": RESULT_URL, "title": TITLE}]:
                                return AttemptEvidence(
                                    EffectState.CONFIRMED,
                                    cmd.claim_record_id,
                                    RESULT_URL,
                                    cmd.expected_effects,
                                    (
                                        ObservedField(
                                            "title", FieldState.PRESENT, TITLE, "fixture-readback"
                                        ),
                                    ),
                                )
                            if not state["server_rows"]:
                                return AttemptEvidence(
                                    EffectState.NOT_REACHED,
                                    cmd.claim_record_id,
                                    reason_code="precondition_failed",
                                    failure_stage=WriteFailureStage.INPUT_ELEMENT_CHECK,
                                )
                            return None

                        def native_continuation(cmd, broker):
                            assert native_mode and len(broker.bindings) == 1 and not broker.consumed
                            semantic, element = next(iter(broker.bindings.values()))
                            assert semantic == "save" and element.label == "Save"
                            page.locator("#changed").fill(TITLE)
                            event("t3_native_save_start")
                            page.locator("#changed-save").click()
                            event("t3_native_save_completed")
                            state["writes"] += 1
                            state["server_rows"].append(
                                {"url": RESULT_URL, "title": page.locator("#changed").input_value()}
                            )
                            return independent(cmd, broker)

                        registry.stage_on_owner_thread(
                            command,
                            attempt,
                            proof,
                            page,
                            services.clock() + timedelta(seconds=60),
                            build_broker,
                            independent,
                            native_execute=native_continuation if native_mode else None,
                        )
                        return attempt

                    return owner.submit(preflight).result()

                class Provider:
                    def generate(self, request):
                        model_calls.append(request)
                        if provider_override is not None:
                            return provider_override.generate(request)
                        prior = request.input["tool_results"]
                        n = len(prior)
                        if n == 0:
                            name, args = "observe", {"page_ref": "edit", "scope_ref": "form"}
                        elif n == 1:
                            elem = next(
                                e
                                for e in prior[-1]["bounded_projection"]["elements"]
                                if e["label"] == "Save"
                            )
                            name, args = (
                                "propose_runtime_binding",
                                {
                                    "semantic_ref": "save",
                                    "observed_element_ref": elem["element_ref"],
                                    "evidence_refs": [elem["evidence_ref"]],
                                },
                            )
                        elif n == 2 and native_mode:
                            if mode == "native_withdrawn":
                                row = harness.db.accounts.get(account)
                                harness.db.accounts.update_settings(
                                    account,
                                    {
                                        **row.settings,
                                        "ai_data_transfer": {
                                            "allowed": False,
                                            "policy_version": "notice-1",
                                        },
                                    },
                                    row.version,
                                )
                            assert set(request.input["limits"]["allowed_tools"]) == {
                                "navigate",
                                "observe",
                                "propose_runtime_binding",
                            }
                            return ModelResult(
                                ModelStatus.OK,
                                {
                                    "decision": {
                                        "final_disposition": {
                                            "disposition": "hold"
                                            if mode == "native_hold"
                                            else "candidate_complete",
                                            "evidence_refs": prior[-1]["evidence_refs"],
                                            "unresolved": [],
                                        }
                                    }
                                },
                                1,
                                1,
                            )
                        elif n == 2:
                            name, args = (
                                "fill",
                                {
                                    "page_ref": "edit",
                                    "field_ref_or_runtime_binding_ref": prior[-1][
                                        "bounded_projection"
                                    ]["runtime_binding_ref"],
                                    "approved_value_ref": "v1",
                                },
                            )
                        elif n == 3:
                            if mode == "withdrawn":
                                row = harness.db.accounts.get(account)
                                harness.db.accounts.update_settings(
                                    account,
                                    {
                                        **row.settings,
                                        "ai_data_transfer": {
                                            "allowed": False,
                                            "policy_version": "notice-1",
                                        },
                                    },
                                    row.version,
                                )
                            name, args = (
                                "click",
                                {"page_ref": "edit", "action_ref_or_runtime_binding_ref": "save"},
                            )
                        else:
                            return ModelResult(
                                ModelStatus.OK,
                                {
                                    "decision": {
                                        "final_disposition": {
                                            "disposition": "candidate_complete",
                                            "evidence_refs": ["ev-save"],
                                            "unresolved": [],
                                        }
                                    }
                                },
                                1,
                                1,
                            )
                        return ModelResult(
                            ModelStatus.OK,
                            {
                                "decision": {
                                    "tool_call": {
                                        "tool_call_id": str(n + 1),
                                        "tool_name": name,
                                        "arguments": args,
                                    }
                                }
                            },
                            1,
                            1,
                        )

                services.ai_runtime = AIRuntime(
                    Provider(),
                    {"w03-recovery-v1": recovery_profile(30000, 2000)},
                    services.clock,
                    transfer_authorized=account_transfer_gate(harness.db, "notice-1"),
                )
                services.browser_worker_client = transport
                services.browser_isolated = True
                external.execute = first
                compose_recovery_execution(
                    services, Settings(ai_transfer_policy_version="notice-1")
                )
                response = mutate(api, "POST", "/executions", csrf, json=body)
                assert response.status_code == 202, response.text
                result = api.get(response.headers["location"]).json()["data"]["results"][0]
                expected = {
                    "confirmed": "confirmed",
                    "lost_save_reply": "unknown",
                    "no_consent": "not_reached",
                    "withdrawn": "not_reached",
                    "native_confirmed": "confirmed",
                    "native_lost_reply": "unknown",
                    "native_hold": "not_reached",
                    "native_withdrawn": "not_reached",
                }[mode]
                event("api_result", work_id=response.json()["data"]["work_id"], effect=result["external_effect"], applied_update=result.get("applied_update"))
                assert result["external_effect"] == expected, result
                if mode in {"confirmed", "native_confirmed"}:
                    assert result["applied_update"] == "confirmed", result
                writes = int(
                    mode
                    in {"confirmed", "lost_save_reply", "native_confirmed", "native_lost_reply"}
                )
                event("fixture_counters", synthetic_writes=state["writes"], attempts=len(commands), claim_ids=[c.claim_record_id for c in commands], model_calls=len(model_calls))
                assert state["writes"] == writes and len(commands) == (
                    1 if mode == "no_consent" else 2
                )
                assert (
                    len(model_calls)
                    == {
                        "confirmed": 5,
                        "lost_save_reply": 4,
                        "no_consent": 0,
                        "withdrawn": 4,
                        "native_confirmed": 3,
                        "native_lost_reply": 3,
                        "native_hold": 3,
                        "native_withdrawn": 3,
                    }[mode]
                )
                api.get(response.headers["location"])
                assert state["writes"] == writes
        finally:
            owner.submit(
                lambda: (state["ctx"].close(), state["browser"].close(), state["pw"].stop())
            ).result()
