"""Read-only browser adapter: D8 access observation and D1 list/detail observation with Playwright.

Safety (enforced in the browser, not by convention):
- every request that is not GET/HEAD is aborted before it leaves the browser;
- every request to a host outside the platform profile is aborted;
- the adapter never clicks, types or submits; it only navigates to profile URLs or the exact target URL.
`execute` (D4-D6) is deliberately disabled here and returns NOT_REACHED until real external writes are approved.
Only observed facts cross the port: no cookies, credentials, HTML or screenshots.
"""
import hashlib
import re
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import BrowserContext, Page, Route
from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.profile import STATUS_FIELDS, ReadProfile
from app.adapters.browser.session import BrowserSettings, ContextOpener, browser_context
from app.adapters.profile_store import ProfileMissing, ProfileStoreError
from app.ports.external import (
    AccessObservation,
    AttemptEvidence,
    EffectState,
    FieldState,
    ObservationEvidence,
    ObservationScope,
    ObservationStatus,
    ObservedField,
    Tri,
    WriteCommand,
)
from app.ports.types import (
    ExternalDetail,
    JsonObject,
    LinkedDetail,
    PlatformList,
    Purpose,
    Target,
)

if TYPE_CHECKING:
    from app.adapters.browser.viewer import PlaywrightRemoteViewer

READ_METHODS = frozenset({"GET", "HEAD"})
GONE = frozenset({404, 410})          # mule answers 410 for a removed listing, the others 404


@dataclass
class GuardLog:
    """What the read-only guard refused during one observation (counts only, no URLs or bodies)."""
    blocked_methods: int = 0
    blocked_hosts: int = 0


def install_read_only_guard(context: BrowserContext, allowed_hosts: frozenset[str], log: GuardLog) -> None:
    def guard(route: Route) -> None:
        request = route.request
        if request.method.upper() not in READ_METHODS:
            log.blocked_methods += 1
            route.abort("blockedbyclient")
            return
        host = urlsplit(request.url).hostname
        if request.url.startswith(("data:", "blob:")) or host in allowed_hosts:
            route.continue_()
            return
        log.blocked_hosts += 1
        route.abort("blockedbyclient")
    context.route("**/*", guard)


def _now() -> datetime:
    return datetime.now(UTC)


def _evidence_ref(platform_id: int, url: str, field_id: str, value: object, observed_at: datetime) -> str:
    digest = hashlib.sha256(f"{platform_id}|{url}|{field_id}|{value}|{observed_at.isoformat()}".encode()).hexdigest()
    return f"browser:{platform_id}:{digest[:24]}"


def _text(scope, selector: str) -> str | None:
    node = scope.query_selector(selector)
    if node is None:
        return None
    text = " ".join(node.inner_text().split())
    return text or None


@dataclass
class PlaywrightReadAdapter:
    """Implements ExternalAccessProbe and ExternalCommands (observe only) for platforms with a ReadProfile."""
    profiles: Mapping[int, ReadProfile]
    opener: ContextOpener
    settings: BrowserSettings = field(default_factory=BrowserSettings)
    expected_handle: Callable[[int, int], str | None] = lambda account_id, platform_id: None
    last_guard: GuardLog = field(default_factory=GuardLog)
    live: "PlaywrightRemoteViewer | None" = None      # open login sessions, if the remote viewer is composed

    # ------------------------------------------------------------ plumbing
    def _open(self, account_id: int, profile: ReadProfile, work_record_id: int | None, *, existing_only: bool = False):
        self.last_guard = GuardLog()
        ctx_manager = browser_context(self.opener, account_id, profile.anchor, work_record_id, self.settings,
                                      profile.allowed_hosts, existing_only=existing_only)
        context = ctx_manager.__enter__()
        install_read_only_guard(context, profile.allowed_hosts, self.last_guard)
        return ctx_manager, context

    @staticmethod
    def _goto(page: Page, url: str) -> int | None:
        response = page.goto(url, wait_until="domcontentloaded")
        return None if response is None else response.status

    def _settle(self, page: Page, *selectors: str | None, until: Callable[[], bool] = lambda: False) -> None:
        """Wait until one of the selectors is there. Several platforms draw the page, or go to their login page,
        only after the document has loaded; looking right away would miss both. Running out of time is not an
        error here: the caller then finds nothing and reports it as unclear."""
        end = time.monotonic() + self.settings.settle_timeout_ms / 1000
        while time.monotonic() < end:
            try:
                if until() or any(s and any(self._visible_signal(node) for node in page.query_selector_all(s))
                                  for s in selectors):
                    return
            except PlaywrightError:             # the page is just being replaced
                pass
            page.wait_for_timeout(50)

    @staticmethod
    def _visible_signal(node) -> bool:
        # A form wrapper can have a zero-sized box while its inputs are visible (common with absolutely
        # positioned login controls). Count visible descendants as a signal; hidden responsive copies do not count.
        return node.is_visible() or node.query_selector(":visible") is not None

    @staticmethod
    def _needs_login(page: Page, profile: ReadProfile) -> bool:
        # Some platforms keep their sign-up/login link in the DOM on public pages but hide it
        # after authentication (or outside the active responsive layout). Presence alone is not
        # evidence that the current page requires authentication.
        return any(PlaywrightReadAdapter._visible_signal(node)
                   for node in page.query_selector_all(profile.login_form_selector))

    # ------------------------------------------------------------ D8
    def _read_access(self, page: Page, profile: ReadProfile, account_id: int) -> AccessObservation:
        self._goto(page, profile.url(profile.account_path))
        self._settle(page, profile.login_form_selector, profile.logged_in_selector)
        observed_at = _now()
        if self._needs_login(page, profile):
            return AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, observed_at, "login_required")
        marker = page.query_selector(profile.logged_in_selector) if profile.logged_in_selector else None
        if marker is None:
            return AccessObservation(Tri.UNKNOWN, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, observed_at, "login_state_unclear")
        expected = self.expected_handle(account_id, profile.platform_id)
        # A profile is isolated by our service account and platform. If this user has just confirmed
        # a login there, that is the account match under the adopted policy; no external handle is stored.
        # When a handle is explicitly available, still compare it to catch a known mismatch.
        matches = Tri.YES if expected is None else Tri.UNKNOWN
        if expected is not None and profile.account_handle_attr:
            matches = Tri.YES if marker.get_attribute(profile.account_handle_attr) == expected else Tri.NO
        permission = Tri.YES
        if profile.forbidden_selector and page.query_selector(profile.forbidden_selector) is not None:
            permission = Tri.NO
        reason = "account_mismatch" if matches is Tri.NO else ("permission_denied" if permission is Tri.NO else None)
        return AccessObservation(Tri.NO, Tri.YES, matches, permission, observed_at, reason)

    def observe_access(self, account_id: int, target: Target, purpose: Purpose,
                       work_record_id: int | None = None) -> AccessObservation:
        return self._observe_access(account_id, target, purpose, work_record_id, existing_only=False)

    def observe_access_existing(self, account_id: int, target: Target, purpose: Purpose,
                                work_record_id: int | None = None) -> AccessObservation:
        """S06 access check: inspect a retained profile only; never create or open a login viewer."""
        return self._observe_access(account_id, target, purpose, work_record_id, existing_only=True)

    def _observe_access(self, account_id: int, target: Target, purpose: Purpose,
                        work_record_id: int | None, *, existing_only: bool) -> AccessObservation:
        profile = self.profiles.get(target.platform_id)
        if profile is None:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "platform_not_supported")
        if self.live is not None and not existing_only:  # interactive login may already own the profile
            seen = self.live.observe_login(account_id, target.platform_id, work_record_id,
                                           lambda page: self._read_access(page, profile, account_id))
            if seen is not None:
                return seen
        try:
            manager, context = self._open(account_id, profile, work_record_id, existing_only=existing_only)
        except ProfileMissing:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "profile_missing")
        except ProfileStoreError:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "profile_busy")
        try:
            return self._read_access(context.new_page(), profile, account_id)
        except PlaywrightError:
            return AccessObservation(Tri.UNKNOWN, Tri.NO, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "platform_unreachable")
        finally:
            manager.__exit__(None, None, None)

    # ------------------------------------------------------------ D1
    def observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                work_record_id: int | None = None) -> ObservationEvidence:
        return self._observe(account_id, target, scope, reference, work_record_id, existing_only=False)

    def observe_existing(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                         work_record_id: int | None = None) -> ObservationEvidence:
        """S06 listing/detail observation using a retained profile without automatic profile creation."""
        return self._observe(account_id, target, scope, reference, work_record_id, existing_only=True)

    def _observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                 work_record_id: int | None, *, existing_only: bool) -> ObservationEvidence:
        def result(status: ObservationStatus, observed_at: datetime | None = None, reason: str | None = None, **kw):
            return ObservationEvidence(target, scope, status, observed_at=observed_at or _now(), reason_code=reason, **kw)

        profile = self.profiles.get(target.platform_id)
        if profile is None:
            return result(ObservationStatus.UNKNOWN, reason="platform_not_supported")
        if isinstance(target, (LinkedDetail, ExternalDetail)) and not profile.owns_url(target.url):
            return result(ObservationStatus.UNKNOWN, reason="url_outside_platform")
        try:
            manager, context = self._open(account_id, profile, work_record_id, existing_only=existing_only)
        except ProfileMissing:
            return result(ObservationStatus.UNKNOWN, reason="profile_missing")
        except ProfileStoreError:
            return result(ObservationStatus.UNKNOWN, reason="profile_busy")
        try:
            page = context.new_page()
            if isinstance(target, PlatformList) and scope is ObservationScope.LIST and profile.list_path is not None:
                self._goto(page, profile.url(profile.list_path))

                def complete() -> bool:
                    return self._list_total(page, profile) == len(page.query_selector_all(profile.list_item_selector))
                if profile.list_total_selector is not None:
                    self._settle(page, profile.login_form_selector, until=complete)
                observed_at = _now()
                if self._needs_login(page, profile):
                    return result(ObservationStatus.AUTH_REQUIRED, observed_at)
                items = self._list_items(page, profile, observed_at)
                if profile.list_total_selector is not None and self._list_total(page, profile) != len(items):
                    # not all of them are on this page, or not all could be read: never "the user has only these"
                    if not items:
                        return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                    return result(ObservationStatus.PARTIAL, observed_at, items=items)
                return result(ObservationStatus.CONFIRMED, observed_at, items=items)
            if isinstance(target, (LinkedDetail, ExternalDetail)) and scope is ObservationScope.DETAIL:
                status = self._goto(page, target.url)
                title_at = profile.detail_fields.get("title")

                def gone() -> bool:
                    return status in GONE or (profile.gone_url is not None and page.url == profile.gone_url != target.url)
                if title_at is not None:
                    self._settle(page, profile.login_form_selector, title_at, until=gone)
                observed_at = _now()
                if status in {404, 410}:
                    return result(ObservationStatus.NOT_FOUND, observed_at)
                if status in {403, 429} or (status is not None and status >= 400):
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="http_error")
                if gone():                          # before the login check: some sites offer a login on every page
                    return result(ObservationStatus.NOT_FOUND, observed_at)
                if self._needs_login(page, profile):
                    return result(ObservationStatus.AUTH_REQUIRED, observed_at)
                if status is not None and status < 400 and title_at is not None and page.query_selector(title_at) is None:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                if not self._owned_by_viewer(page, profile, account_id):
                    return result(ObservationStatus.NOT_FOUND, observed_at)
                if status is None:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="http_error")
                title = _text(page, profile.detail_fields["title"]) if "title" in profile.detail_fields else None
                return result(ObservationStatus.CONFIRMED, observed_at, items=[{"url": target.url, "title": title}],
                              fields=self._detail_fields(page, profile, target.url, observed_at))
            return result(ObservationStatus.UNKNOWN, reason="unsupported_target")
        except PlaywrightError:
            return result(ObservationStatus.UNKNOWN, reason="platform_unreachable")
        finally:
            manager.__exit__(None, None, None)

    def _owned_by_viewer(self, page: Page, profile: ReadProfile, account_id: int) -> bool:
        if profile.owner_selector is None:
            return True
        owner = page.query_selector(profile.owner_selector)
        viewer = page.query_selector(profile.logged_in_selector) if profile.logged_in_selector else None
        attr = profile.account_handle_attr
        if owner is None or viewer is None or attr is None:
            return False
        return owner.get_attribute(attr) is not None and owner.get_attribute(attr) == viewer.get_attribute(attr)

    @staticmethod
    def _list_total(page: Page, profile: ReadProfile) -> int | None:
        digits = re.search(r"\d+", (_text(page, profile.list_total_selector) or "").replace(",", ""))
        return int(digits.group()) if digits else None

    @staticmethod
    def _item_url(page: Page, node, profile: ReadProfile) -> str | None:
        if profile.item_number_selector and profile.item_url_template:
            number = re.fullmatch(r"#?(\d+)", _text(node, profile.item_number_selector) or "")
            return re.sub(r"\{\w+\}", number.group(1), profile.item_url_template) if number else None
        link = node.query_selector(profile.item_link_selector)
        href = None if link is None else link.get_attribute("href")
        return urljoin(page.url, href) if href else None

    def _list_items(self, page: Page, profile: ReadProfile, observed_at: datetime) -> list[JsonObject]:
        at = observed_at.isoformat()
        items: list[JsonObject] = []
        statuses = profile.status_selectors if profile.list_status_selectors is None else profile.list_status_selectors
        for node in page.query_selector_all(profile.list_item_selector):
            url = self._item_url(page, node, profile)
            if url is None:
                continue
            body: JsonObject = {}
            for key in STATUS_FIELDS:
                selector = statuses.get(key)
                if selector is None:
                    body[key] = {"state": "unsupported", "observed_at": at}
                    continue
                value = _text(node, selector)
                body[key] = ({"state": "present", "value": value, "observed_at": at} if value is not None
                             else {"state": "absent", "observed_at": at})
            items.append({"url": url, "title": _text(node, profile.item_title_selector), "observation": body})
        return items

    def _detail_fields(self, page: Page, profile: ReadProfile, url: str, observed_at: datetime) -> list[ObservedField]:
        out: list[ObservedField] = []
        selectors = {**profile.detail_fields, **profile.status_selectors}
        for field_id, selector in sorted(selectors.items()):
            value = _text(page, selector)
            state = FieldState.PRESENT if value is not None else FieldState.ABSENT
            out.append(ObservedField(field_id, state, value, _evidence_ref(profile.platform_id, url, field_id, value, observed_at)))
        for key in STATUS_FIELDS:
            if key not in selectors:
                out.append(ObservedField(key, FieldState.UNSUPPORTED, None, None))
        return out

    # ------------------------------------------------------------ D4-D6 (disabled)
    def execute(self, command: WriteCommand, reference: JsonObject) -> AttemptEvidence:
        """No browser is opened: external writes are not authorised yet (TASK-078, R01 2026-12-21)."""
        return AttemptEvidence(EffectState.NOT_REACHED, command.claim_record_id, reason_code="browser_write_disabled")
