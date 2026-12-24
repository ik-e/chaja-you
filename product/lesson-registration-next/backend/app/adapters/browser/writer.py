"""Reference-driven browser write path. It runs only when explicitly enabled by deployment policy."""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import UTC, datetime
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, Route
from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.session import browser_context
from app.adapters.browser.write_plan import WritePlanRejected, compile_write_plan
from app.adapters.profile_store import ProfileStoreError
from app.ports.external import (
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservedField,
    WriteCommand,
)
from app.ports.types import CreateTarget, JsonObject


def install_write_host_guard(
    context: BrowserContext, allowed_hosts: frozenset[str]
) -> None:
    """Permit platform requests needed by an approved write; reject every other host."""

    def guard(route: Route) -> None:
        url = route.request.url
        if (
            url.startswith(("data:", "blob:"))
            or urlsplit(url).hostname in allowed_hosts
        ):
            route.continue_()
        else:
            route.abort("blockedbyclient")

    context.route("**/*", guard)


def _template_matches(template: str, actual: str) -> bool:
    escaped = re.escape(template)
    pattern = re.sub(r"\\\{[^{}]+\\\}", r"[^/?&#]+", escaped)
    return re.fullmatch(pattern, actual) is not None


def _value(locator) -> str | None:
    try:
        if locator.count() != 1 or not locator.is_visible():
            return None
        tag = locator.evaluate("node => node.tagName.toLowerCase()")
        if tag in {"input", "textarea", "select"}:
            return locator.input_value()
        return locator.inner_text().strip()
    except PlaywrightError:
        return None


class ReferenceBrowserWriter:
    """Execute only a single unambiguous Reference effect and verify its own-list readback.

    Unsupported multi-step or target-parameterized paths return NOT_REACHED. Once the effect
    click is sent, any timeout or unclear readback returns UNKNOWN and is never retried here.
    """

    def __init__(
        self,
        profiles: dict[int, ReadProfile],
        open_context: Callable,
        settings,
        enabled: bool = False,
    ):
        self.profiles, self.open_context, self.settings, self.enabled = (
            profiles,
            open_context,
            settings,
            enabled,
        )

    def execute(self, command: WriteCommand, reference: JsonObject) -> AttemptEvidence:
        if not self.enabled:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="browser_write_disabled",
            )
        profile = self.profiles.get(command.target.platform_id)
        if profile is None:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="platform_not_supported",
            )
        try:
            plan = compile_write_plan(command, reference)
            if plan.result_url is None:
                raise WritePlanRejected("reference_result_check_missing")
            if any(
                row.selector.startswith("dialog=") for row in plan.inputs
            ) or plan.effect_selector.startswith("dialog="):
                raise WritePlanRejected("reference_dialog_path_unresolved")
            if not profile.owns_url(plan.page_url) or not profile.owns_url(
                plan.result_url
            ):
                raise WritePlanRejected("reference_url_outside_platform")
        except WritePlanRejected:
            return AttemptEvidence(
                EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code="structure_changed",
            )

        effect_sent = False
        try:
            with browser_context(
                self.open_context,
                command.account_id,
                profile.anchor,
                command.work_record_id,
                self.settings,
                profile.allowed_hosts,
            ) as context:
                install_write_host_guard(context, profile.allowed_hosts)
                page = context.new_page()
                response = page.goto(plan.page_url, wait_until="domcontentloaded")
                if response is not None and response.status in {
                    401,
                    403,
                    404,
                    410,
                    429,
                }:
                    reason = (
                        "auth_required"
                        if response.status == 401
                        else "structure_changed"
                    )
                    return AttemptEvidence(
                        EffectState.NOT_REACHED,
                        command.claim_record_id,
                        reason_code=reason,
                    )

                effect = page.locator(plan.effect_selector)
                if (
                    effect.count() != 1
                    or not effect.is_visible()
                    or not effect.is_enabled()
                ):
                    return AttemptEvidence(
                        EffectState.NOT_REACHED,
                        command.claim_record_id,
                        reason_code="structure_changed",
                    )
                fields = []
                input_locators = []
                for item in plan.inputs:
                    locator = page.locator(item.selector)
                    if (
                        locator.count() != 1
                        or not locator.is_visible()
                        or not locator.is_enabled()
                    ):
                        return AttemptEvidence(
                            EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code="structure_changed",
                        )
                    input_locators.append((item, locator))

                # Validate every selector before changing form state.
                for item, locator in input_locators:
                    locator.fill(item.value)
                    if _value(locator) != item.value:
                        return AttemptEvidence(
                            EffectState.NOT_REACHED,
                            command.claim_record_id,
                            reason_code="structure_changed",
                        )

                try:
                    with page.expect_navigation(
                        wait_until="domcontentloaded",
                        timeout=self.settings.navigation_timeout_ms,
                    ):
                        effect.click()
                    effect_sent = True
                except PlaywrightError:
                    effect_sent = True  # click may have reached the platform before the response was lost
                    return AttemptEvidence(
                        EffectState.UNKNOWN,
                        command.claim_record_id,
                        reason_code="response_lost",
                    )
                if not _template_matches(plan.result_url, page.url):
                    return AttemptEvidence(
                        EffectState.UNKNOWN,
                        command.claim_record_id,
                        reason_code="response_lost",
                    )

                # Kmong's CREATE effect creates a draft and redirects to its edit URL. Confirm
                # its ID and approved title through the user's own-gigs list before reporting success.
                if command.purpose.value == "CREATE" and isinstance(
                    command.target, CreateTarget
                ):
                    title_inputs = [
                        item for item in plan.inputs if item.destination == "title"
                    ]
                    if (
                        len(title_inputs) != 1
                        or not profile.list_path
                        or not profile.item_url_template
                    ):
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=page.url,
                            reason_code="response_lost",
                        )
                    id_match = re.search(r"/edit/(\d+)(?:[/?#]|$)", page.url)
                    if id_match is None:
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=page.url,
                            reason_code="response_lost",
                        )
                    created_url = profile.item_url_template.replace(
                        "{gigId}", id_match.group(1)
                    )
                    page.goto(
                        profile.url(profile.list_path), wait_until="domcontentloaded"
                    )
                    rows = page.locator(profile.list_item_selector)
                    matching = []
                    for index in range(rows.count()):
                        row = rows.nth(index)
                        hrefs = row.locator("a[href]").evaluate_all(
                            "nodes => nodes.map(node => node.href)"
                        )
                        if created_url in hrefs:
                            matching.append(row)
                    if (
                        len(matching) != 1
                        or _value(matching[0].locator(profile.item_title_selector))
                        != title_inputs[0].value
                    ):
                        return AttemptEvidence(
                            EffectState.UNKNOWN,
                            command.claim_record_id,
                            url=created_url,
                            reason_code="response_lost",
                        )
                    at = datetime.now(UTC).isoformat()
                    fields.append(
                        ObservedField(
                            title_inputs[0].field_id,
                            FieldState.PRESENT,
                            title_inputs[0].value,
                            f"browser:{command.target.platform_id}:{command.claim_record_id}:{at}",
                        )
                    )
                    return AttemptEvidence(
                        EffectState.CONFIRMED,
                        command.claim_record_id,
                        url=created_url,
                        effects=tuple(command.expected_effects),
                        observed=tuple(fields),
                    )

                return AttemptEvidence(
                    EffectState.UNKNOWN,
                    command.claim_record_id,
                    url=page.url,
                    reason_code="response_lost",
                )
        except (OSError, ProfileStoreError, PlaywrightError, RuntimeError, ValueError):
            reason = "response_lost" if effect_sent else "platform_unreachable"
            return AttemptEvidence(
                EffectState.UNKNOWN if effect_sent else EffectState.NOT_REACHED,
                command.claim_record_id,
                reason_code=reason,
            )
