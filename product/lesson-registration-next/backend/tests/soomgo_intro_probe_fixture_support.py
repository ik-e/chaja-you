"""Offline-only Soomgo intro representation diagnostic fixture.

This is not an API endpoint and must not be plugged into W03. No cookies,
session import, persistent browser profile, external network or operation
records. It demonstrates the safe observation/abort contract for a later
separately approved native-browser diagnostic.
"""
from dataclasses import dataclass, field
import re
from urllib.parse import urlsplit

from app.adapters.browser.soomgo_quote import load_active_quote_reference
from app.adapters.browser.soomgo_services import (
    PUBLIC_PROFILE_PATTERN, PROFILE_EDIT, PROFILE_PUT_URL, GROUP_OPEN, GROUP_SAVE,
    UPDATE_FIELDS, _one_visible, _intro_group_shape_delta, _json_exact_equal,
)
from app.services.operations.digest import canonical_digest

SUMMARY = "SOOMGO-P06.1-F02"
NAME = "SOOMGO-P06.1-F01"
GROUPS = ("nickName", "intro", "basic", "additional", "links")


@dataclass
class OfflineProbePermit:
    """Synthetic, one-use fixture authorization, never real user approval."""
    profile_url: str
    before: str = field(repr=False)
    after: str = field(repr=False)
    scope: str = "offline_fixture_no_write"
    consumed: bool = field(default=False, init=False)


def _safe_group_relation(baseline, proposed):
    left = baseline if isinstance(baseline, dict) else {}
    right = proposed if isinstance(proposed, dict) else {}
    def kind(value):
        return {dict:"object",list:"array",str:"string",int:"integer",float:"number",bool:"boolean",
                type(None):"null"}.get(type(value),"other")
    # Only the fixed, already-observed top-level keys are exposed. For
    # unknown nested keys, return aggregate counts, never actual key names.
    return {
        "baseline_known_keys": {k: k in left for k in GROUPS},
        "proposed_known_keys": {k: k in right for k in GROUPS},
        "baseline_known_types": {k: kind(left[k]) if k in left else "missing" for k in GROUPS},
        "proposed_known_types": {k: kind(right[k]) if k in right else "missing" for k in GROUPS},
        "baseline_other_key_count": len(left.keys() - set(GROUPS)),
        "proposed_other_key_count": len(right.keys() - set(GROUPS)),
        "group_equal": {k: k in left and k in right and _json_exact_equal(left[k], right[k])
                        for k in GROUPS},
        "group_shape": _intro_group_shape_delta(left, right),
    }


def probe_intro_offline_fixture(browser, permit, reference, documents):
    """Only supplied in-memory fixture documents, never forward a request.

    The dedicated context is offline before any page is created, with
    service workers and WebSockets blocked. The HTTP route never calls
    continue/fallback/fetch. All non-GET traffic is aborted before inspecting
    its payload. The context remains offline and fenced until closed.
    """
    ref = load_active_quote_reference()
    if (not isinstance(permit, OfflineProbePermit) or permit.consumed
            or permit.scope != "offline_fixture_no_write"
            or not isinstance(reference, dict) or canonical_digest(reference) != canonical_digest(ref)
            or not re.fullmatch(PUBLIC_PROFILE_PATTERN, permit.profile_url)
            or not isinstance(permit.before, str) or not isinstance(permit.after, str)
            or not 1 <= len(permit.before) <= 80 or not 1 <= len(permit.after) <= 80
            or permit.before == permit.after):
        raise ValueError("invalid offline diagnostic permit")
    permit.consumed = True
    user_id = re.search(r"/users/([0-9]+)", permit.profile_url).group(1)
    endpoint = PROFILE_PUT_URL.format(user_id=user_id)
    allowed = {PROFILE_EDIT, permit.profile_url, endpoint}
    if not isinstance(documents, dict) or set(documents) != allowed:
        raise ValueError("invalid offline diagnostic documents")

    context = browser.new_context(offline=True, service_workers="block", accept_downloads=False)
    try:
        if not hasattr(context, "route_web_socket"):
            raise RuntimeError("WebSocket fence unavailable")
        context.route_web_socket("**/*", lambda ws: ws.close())
        page = context.new_page()
        phase = "owner"
        editor_get = []
        proposals = []
        counts = {"blocked_mutation_count": 0, "blocked_other_count": 0}

        def belongs(req):
            try:
                return req.frame == page.main_frame
            except Exception:
                return False

        def route_all(route):
            req = route.request
            if req.method == "OPTIONS" and req.url == endpoint and phase == "submit" and belongs(req):
                # Synthetic CORS only. No request reaches an upstream server.
                route.fulfill(status=204, headers={
                    "Access-Control-Allow-Origin": "https://soomgo.com",
                    "Access-Control-Allow-Methods": "PUT",
                    "Access-Control-Allow-Headers": "Content-Type",
                })
                return
            if req.method != "GET":
                # Abort before parsing or exposing any request data.
                route.abort("blockedbyclient")
                if req.method not in ("HEAD", "OPTIONS"):
                    counts["blocked_mutation_count"] += 1
                if phase == "submit" and req.method == "PUT" and req.url == endpoint and belongs(req):
                    try:
                        proposals.append(req.post_data_json)
                    except Exception:
                        proposals.append(None)
                return
            if not belongs(req) or req.url not in allowed:
                counts["blocked_other_count"] += 1
                route.abort("blockedbyclient")
                return
            if req.url == endpoint:
                if phase != "editor" or page.url != PROFILE_EDIT:
                    counts["blocked_other_count"] += 1
                    route.abort("blockedbyclient")
                    return
                body = documents[endpoint]
                editor_get.append(body.get("response") if isinstance(body, dict) else None)
                route.fulfill(status=200, json=body, headers={"Access-Control-Allow-Origin": "https://soomgo.com"})
            else:
                body = documents[req.url]
                if not isinstance(body, str):
                    route.abort("blockedbyclient")
                    return
                route.fulfill(status=200, content_type="text/html; charset=utf-8", body=body)

        context.route("**/*", route_all)
        from app.adapters.browser.soomgo_services import read_own_soomgo_profile_form
        previous = read_own_soomgo_profile_form(page, reference, permit.profile_url)
        if previous is None or previous.get(SUMMARY) != permit.before:
            return {"status": "held_owner_or_summary", **counts}
        phase = "editor"
        response = page.goto(PROFILE_EDIT, wait_until="domcontentloaded", timeout=10000)
        if response is None or response.status != 200 or page.url != PROFILE_EDIT:
            return {"status": "held_editor", **counts}
        _one_visible(page, GROUP_OPEN["intro"]).click()
        name = _one_visible(page, UPDATE_FIELDS[NAME][2])
        summary = _one_visible(page, UPDATE_FIELDS[SUMMARY][2])
        if name.input_value() != previous.get(NAME) or summary.input_value() != permit.before:
            return {"status": "held_editor_baseline", **counts}
        # No original data leaves this context: only transient input change.
        summary.fill(permit.after)
        phase = "submit"
        with page.expect_request(lambda req: req.method == "PUT" and req.url == endpoint
                                 and belongs(req), timeout=10000):
            _one_visible(page, GROUP_SAVE["intro"]).click()
        # Give the in-flight blocked request a chance to reach the route
        # callback. The browser is offline and cannot send it regardless.
        page.wait_for_timeout(200)
        phase = "closed"
        if len(editor_get) != 1 or len(proposals) != 1:
            return {"status": "held_ambiguous_observation", **counts}
        baseline, proposal = editor_get[0], proposals[0]
        if (not isinstance(baseline, dict) or not isinstance(proposal, dict)
                or baseline.get("nickName") != previous.get(NAME)
                or baseline.get("intro") != permit.before
                or proposal.get("nickName") != previous.get(NAME)
                or proposal.get("intro") != permit.after):
            return {"status": "held_unverified_observation", **counts}
        return {"status": "observed_aborted_put", **counts,
                **_safe_group_relation(baseline, proposal)}
    finally:
        # No unroute/online transition: context closure is the final action.
        context.close()
