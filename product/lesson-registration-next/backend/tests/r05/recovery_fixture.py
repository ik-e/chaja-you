"""Offline-only transport fixture: all approved reads route to synthetic handlers.

The production request fence is separately tested against a real loopback server.
"""


class FixtureReadFence:
    def __init__(self, context, pages, approved_reads, **_):
        self.context = context
        self.active = True
        self.blocked = 0

        def guard(route):
            if (
                route.request.method in {"GET", "HEAD"}
                and route.request.url in approved_reads
                and route.request.frame.page in pages
            ):
                route.fallback()
            else:
                self.blocked += 1
                route.abort()

        self.guard = guard
        context.route("**/*", guard)

    def complete(self):
        return self.active and self.blocked == 0

    def close(self):
        self.active = False
        self.context.unroute("**/*", self.guard)


def admit_fixture_candidate(registry, command):
    from app.adapters.browser.recovery_session import RecoveryKey

    key = RecoveryKey(
        command.account_id,
        command.target.platform_id,
        command.work_record_id,
        command.claim_record_id + 1,
        "fixture-native",
    )
    assert (
        registry.proof(
            command.account_id,
            command.target.platform_id,
            command.work_record_id,
            command.claim_record_id,
        )
        is not None
    )
    assert registry.promote(key, command.claim_record_id)["native_continuation"] is True
    observation = registry.step(
        key,
        {
            "tool_call_id": "observe",
            "tool_name": "observe",
            "arguments": {"page_ref": "form", "scope_ref": "save-control"},
        },
    )
    element = observation["bounded_projection"]["elements"][0]
    binding = registry.step(
        key,
        {
            "tool_call_id": "binding",
            "tool_name": "propose_runtime_binding",
            "arguments": {
                "semantic_ref": "native-save",
                "observed_element_ref": element["element_ref"],
                "evidence_refs": [element["evidence_ref"]],
            },
        },
    )
    assert binding["execution_status"] == "completed"
    assert (
        registry.step(
            key,
            {
                "tool_call_id": "denied-click",
                "tool_name": "click",
                "arguments": {
                    "page_ref": "form",
                    "action_ref_or_runtime_binding_ref": "native-save",
                },
            },
        )["execution_status"]
        == "not_reached"
    )
    return key
