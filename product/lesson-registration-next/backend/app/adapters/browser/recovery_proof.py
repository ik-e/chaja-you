"""Independent pre-effect evidence producer.

The actual platform observer must prove complete, scoped business facts; the
native guard supplies an independent effect fence. A diagnostic, a later read
alone, a model assertion or an absent response never produces a retry proof.
"""

from dataclasses import dataclass
from typing import Any, Callable

from app.ports.external import AttemptEvidence, WriteCommand
from app.observability.external_http import context_metrics
from app.services.operations.digest import canonical_digest
from app.services.operations.retry import NoEffectProof, command_digest, retry_candidate
from app.services.operations.safety import assert_safe_payload


@dataclass(frozen=True)
class CompleteSnapshot:
    scope_key: str
    facts: Any
    complete: bool


class PreEffectWitness:
    """Created before the first possible effect; never retroactively mark a gate closed."""

    def __init__(
        self, command: WriteCommand, scope_key: str, observer: Callable[[], CompleteSnapshot | None]
    ):
        self.command = command
        self.scope_key = scope_key
        self.observer = observer
        self._before = self._digest_observation()
        self._gate_opened = False
        self._dispatches = 0
        self._closed = False

    def _digest_observation(self):
        try:
            observed = self.observer()
            if (
                not isinstance(observed, CompleteSnapshot)
                or observed.complete is not True
                or observed.scope_key != self.scope_key
            ):
                return None
            assert_safe_payload(observed.facts)
            return canonical_digest({"scope": observed.scope_key, "facts": observed.facts})
        except Exception:
            return None

    def open_effect_gate(self):
        self._gate_opened = True

    def note_effect_dispatch(self):
        self._gate_opened = True
        self._dispatches += 1

    def conclude(self, attempt: AttemptEvidence):
        if self._closed:
            return None
        self._closed = True
        if (
            self._gate_opened
            or self._dispatches
            or self._before is None
            or not retry_candidate(self.command, attempt)
        ):
            return None
        after = self._digest_observation()
        if after is None or after != self._before:
            return None
        return NoEffectProof(
            self.command.claim_record_id,
            command_digest(self.command),
            self._before,
            after,
            True,
            True,
            0,
        )


KMONG_COUNTS_URL = (
    "https://api.kmong.com/gig-app/seller/seller-dashboard/v1/gigs/registration-status-counts"
)
_KMONG_STATUS_KEYS = frozenset(
    {"TEMP", "WAITING", "SELLING", "SELLING_HIDDEN", "REJECTED", "SUSPEND"}
)


def capture_kmong_create_scope(page, profile, command: WriteCommand, *, timeout_ms: int = 8000):
    """Independent complete own-list snapshot for CREATE, not a proof of mutation absence by itself.

    Must run on the exact authenticated Worker context with the separate effect
    fence still closed. It uses the pinned production list profile, platform
    total, owner mark, unique IDs and complete observed title/status facts.
    """
    import re
    import time

    from app.adapters.browser.reader import PlaywrightReadAdapter, _text
    from app.ports.types import CreateTarget, Purpose

    if (
        profile.origin != "https://kmong.com"
        or profile.list_path != "https://kmong.com/my-gigs"
        or not isinstance(command.target, CreateTarget)
        or command.purpose is not Purpose.CREATE
        or command.target.platform_id != profile.platform_id
        or not profile.logged_in_selector
        or not profile.list_total_selector
        or not profile.item_number_selector
        or not (profile.list_status_selectors or {}).get("registration_status")
    ):
        return None
    counts = []

    def capture(response):
        if (
            response.url != KMONG_COUNTS_URL
            or response.request.method != "GET"
            or response.status != 200
        ):
            return
        try:
            entries = response.json()["statusCounts"]
            if not isinstance(entries, list) or len(entries) > len(_KMONG_STATUS_KEYS):
                return
            rows = {r["status"]: r["count"] for r in entries}
            if (
                len(rows) != len(entries)
                or not set(rows) <= _KMONG_STATUS_KEYS
                or any(type(v) is not int or v < 0 for v in rows.values())
            ):
                return
            counts.append(rows)
        except Exception:
            return

    page.on("response", capture)
    try:
        response = page.goto(profile.list_path, wait_until="domcontentloaded", timeout=timeout_ms)
        if response is None or response.status != 200 or page.url != profile.list_path:
            return None
        page.locator(profile.logged_in_selector).first.wait_for(state="visible", timeout=timeout_ms)
        page.locator(profile.list_total_selector).wait_for(state="visible", timeout=timeout_ms)
        total = PlaywrightReadAdapter._list_total(page, profile)
        if total is None or total < 1 or total > 500:
            return None  # zero requires an independently pinned empty-state signal
        rows = page.locator(profile.list_item_selector)
        # Total and row identity must agree twice after asynchronous rendering.
        end = time.monotonic() + timeout_ms / 1000
        while (rows.count() != total or not counts) and time.monotonic() < end:
            page.wait_for_timeout(50)
        if (
            rows.count() != total
            or PlaywrightReadAdapter._list_total(page, profile) != total
            or not counts
            or any(c != counts[0] for c in counts)
            or sum(counts[0].values()) != total
        ):
            return None
        facts = []
        for node in page.query_selector_all(profile.list_item_selector):
            ident = re.fullmatch(r"#?(\d+)", _text(node, profile.item_number_selector) or "")
            title = _text(node, profile.item_title_selector)
            status = _text(node, profile.list_status_selectors["registration_status"])
            if ident is None or not title or not status:
                return None
            facts.append({"id": ident.group(1), "title": title, "status": status})
        if len({f["id"] for f in facts}) != total or page.url != profile.list_path:
            return None
        # Identity is the user's own listing set; timestamps never enter the digest.
        scope = f"kmong:create:{command.account_id}:{command.target.platform_id}:{command.target.lesson_id}"
        return CompleteSnapshot(
            scope,
            {"rows": sorted(facts, key=lambda row: row["id"]), "status_counts": counts[0]},
            True,
        )
    except Exception:
        return None
    finally:
        page.remove_listener("response", capture)


class ReadOnlyEffectFence:
    """Native first-attempt fence on fresh owner-thread pages, before navigation.

    Code supplies independently reviewed exact read URLs, not origin-wide GET
    permission. Service workers must already be blocked at context creation.
    Every rejected/redirected request invalidates proof coverage. The guard must
    remain installed until the independently admitted second claim; do not use
    this class as authority to open an effect gate.
    """

    def __init__(
        self, context, pages, approved_reads: frozenset[str], *, service_workers_blocked: bool
    ):
        from threading import get_ident

        if (
            service_workers_blocked is not True
            or not pages
            or not approved_reads
            or any(p.context is not context or p.url != "about:blank" for p in pages)
            or any(p.url != "about:blank" for p in context.pages)
        ):
            raise ValueError("fresh code-owned read scope required")
        self.context = context
        self.pages = tuple(pages)
        self.approved_reads = approved_reads
        self.owner = get_ident()
        self.blocked = 0
        self.active = True
        self.opened = False

        def guard(route):
            request = route.request
            try:
                allowed = (
                    self.active
                    and request.frame.page in self.pages
                    and request.method in {"GET", "HEAD"}
                    and request.url in self.approved_reads
                )
                if not allowed:
                    self.blocked += 1
                    route.abort("blockedbyclient")
                    return
                # Separate explicit fetch coverage; the browser attempt and a
                # fulfilled response also generate browser events, so never
                # sum recovery and browser sources as unique wire requests.
                metrics = context_metrics(context)
                if metrics is not None:
                    metrics.request(request, "recovery")
                try:
                    response = route.fetch(max_redirects=0)
                except Exception:
                    if metrics is not None:
                        metrics.failure(request, "other", "recovery")
                    raise
                if metrics is not None:
                    metrics.response(request, response.status, "recovery")
                if 300 <= response.status < 400:
                    self.blocked += 1
                    route.abort("blockedbyclient")
                    return
                route.fulfill(response=response)
            except Exception:
                self.blocked += 1
                try:
                    route.abort("blockedbyclient")
                except Exception:
                    pass

        self.guard = guard
        for p in self.pages:
            if not hasattr(p, "route_web_socket"):
                raise ValueError("WebSocket guard unavailable")
            p.route_web_socket("**/*", self._block_websocket)
        context.route("**/*", guard)

    def _block_websocket(self, ws):
        self.blocked += 1
        ws.close()

    def complete(self):
        from threading import get_ident

        return (
            self.active
            and not self.opened
            and self.blocked == 0
            and get_ident() == self.owner
            and all(p in self.context.pages and p.context is self.context for p in self.pages)
            and all(p in self.pages or p.url == "about:blank" for p in self.context.pages)
        )

    def witness(self, command, scope_key, observe):
        def guarded_observe():
            if not self.complete():
                return None
            result = observe()
            return result if self.complete() else None

        return PreEffectWitness(command, scope_key, guarded_observe)

    def close(self):
        from threading import get_ident

        if get_ident() != self.owner:
            raise RuntimeError("fence owner mismatch")
        if self.active:
            self.active = False
            self.opened = True
            self.context.unroute("**/*", self.guard)


def capture_owned_create_scope(page, profile, command: WriteCommand, reference):
    """Use each existing code-owned complete own-list reader for a CREATE scope.

    Requires the native effect fence on its exact account context; a confirmed
    list is not independent proof on its own. Soomgo is not independent CREATE.
    """
    import re

    from app.adapters.browser.board_read import read_le_own, read_playa_own
    from app.adapters.browser.prompie_lesson import read_prompie_own
    from app.ports.external import ObservationStatus
    from app.ports.types import CreateTarget, Purpose

    if not isinstance(command.target, CreateTarget) or command.purpose is not Purpose.CREATE:
        return None
    if (
        profile.platform_id != command.target.platform_id
        or reference.get("version") != command.reference_version
    ):
        return None
    if profile.origin == "https://kmong.com":
        return capture_kmong_create_scope(page, profile, command)
    readers = {
        "https://hiphople.com": (read_le_own, r"https://hiphople[.]com/market/[0-9]+"),
        "https://hiphopplaya.com": (
            read_playa_own,
            r"https://hiphopplaya[.]com/g2/bbs/board[.]php[?]bo_table=advertise&wr_id=[0-9]+",
        ),
        "https://prompie.com": (
            read_prompie_own,
            r"https://prompie[.]com/partners/profile/me/lesson/[A-Za-z0-9_-]{1,80}/",
        ),
    }
    if profile.origin not in readers:
        return None
    reader, pattern = readers[profile.origin]
    try:
        status, items = reader(page, reference)
        if status is not ObservationStatus.CONFIRMED or not isinstance(items, list):
            return None
        facts = []
        for item in items:
            url = item.get("url")
            title = item.get("title")
            if (
                not isinstance(url, str)
                or not re.fullmatch(pattern, url)
                or not isinstance(title, str)
                or not title.strip()
            ):
                return None
            registration = item.get("observation", {}).get("registration_status", {})
            if registration.get("state") != "present" or not isinstance(
                registration.get("value"), str
            ):
                return None
            facts.append({"url": url, "title": title, "status": registration["value"]})
        if len({row["url"] for row in facts}) != len(facts):
            return None
        scope = f"{profile.origin}:create:{command.account_id}:{command.target.platform_id}:{command.target.lesson_id}"
        return CompleteSnapshot(scope, sorted(facts, key=lambda row: row["url"]), True)
    except Exception:
        return None


def capture_soomgo_update_scope(page, profile, command: WriteCommand, reference):
    """Exact own profile and full native PUT group baseline, observed without writing.

    Actual Soomgo native request guard uses the same naturally observed GET basis.
    Public profile projection alone omits unmodified fields and is insufficient.
    This read may be used only inside the separately enforced native read fence.
    """
    import re

    from app.adapters.browser.soomgo_services import (
        PROFILE_PUT_URL,
        _json_exact_equal,
        _intro_native_projection,
        _open_intro_with_snapshot,
        _open_update_group,
        compile_soomgo_update,
        open_own_soomgo_profile,
    )
    from app.ports.types import LinkedDetail, Purpose

    if (
        profile.origin != "https://soomgo.com"
        or profile.platform_id != command.target.platform_id
        or not isinstance(command.target, LinkedDetail)
        or command.purpose is not Purpose.UPDATE
    ):
        return None
    try:
        groups = compile_soomgo_update(command, reference)
    except Exception:
        return None
    user_id = re.search(r"/users/([0-9]+)", command.target.url)
    if user_id is None or not groups:
        return None
    required = set()
    if "intro" in groups:
        required.update({"nickName", "intro", "basic", "additional", "links"})
    if "description" in groups:
        required.add("serviceDescription")
    if "faq" in groups:
        required.add("qna")
    if not required or set(groups) - {"intro", "description", "faq"}:
        return None
    exact = PROFILE_PUT_URL.format(user_id=user_id.group(1))
    snapshots = []

    # Native intro uses the same fresh-generation typed projection and
    # retains all observed editable fields, never just the outgoing DTO.
    # Native recovery only stages one save group at a time.
    if "intro" in groups:
        if set(groups) != {"intro"}:
            return None
        try:
            if open_own_soomgo_profile(page, reference) != command.target.url:
                return None
            controls, native = _open_intro_with_snapshot(page, exact, {})
            if (not controls or _intro_native_projection(native) is None
                    or type(native.get("providerId")) is not int
                    or type(native.get("role")) is not str or not native["role"].strip()):
                return None
            fields = {key: node.input_value() for key, node in sorted(controls.items())}
            if any(fields.get(c["field"]) != c["before"] for c in groups["intro"]):
                return None
            scope = f"soomgo:update:{command.account_id}:{command.target.platform_id}:{user_id.group(1)}"
            return CompleteSnapshot(scope, {"native_baseline": native, "form_groups": {"intro": fields}}, True)
        except Exception:
            return None

    def capture(res):
        if res.url != exact or res.request.method != "GET" or res.status != 200:
            return
        try:
            value = res.json()["response"]
            if isinstance(value, dict) and required <= set(value):
                snapshots.append({key: value[key] for key in sorted(required)})
        except Exception:
            return

    page.on("response", capture)
    try:
        if open_own_soomgo_profile(page, reference) != command.target.url:
            return None
        # Opening exact native groups is read-only only with the independent fence.
        fields = {}
        for group in groups:
            controls = _open_update_group(page, group)
            if not controls:
                return None
            fields[group] = {key: node.input_value() for key, node in sorted(controls.items())}
        if not snapshots or any(not _json_exact_equal(s, snapshots[0]) for s in snapshots):
            return None
        for group, changes in groups.items():
            if any(fields[group].get(c["field"]) != c["before"] for c in changes):
                return None
        scope = (
            f"soomgo:update:{command.account_id}:{command.target.platform_id}:{user_id.group(1)}"
        )
        return CompleteSnapshot(
            scope, {"native_baseline": snapshots[0], "form_groups": fields}, True
        )
    except Exception:
        return None
    finally:
        page.remove_listener("response", capture)
