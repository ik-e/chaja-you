"""Read-only browser adapter: D8 access observation and D1 list/detail observation with Playwright.

Safety (enforced in the browser, not by convention):
- every request that is not GET/HEAD is aborted, except exact opt-in local Mule UI read actions;
- every request to a host outside the platform profile is aborted;
- the adapter never types or submits; pinned non-effect navigation/section expansion may be clicked under the read-only guard.
`execute` (D4-D6) is deliberately disabled here and returns NOT_REACHED until real external writes are approved.
Only observed facts cross the port: no cookies, credentials, HTML or screenshots.
"""
import hashlib
import logging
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
from app.observability.external_http import context_metrics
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
    auth_renewal_failed: bool = False


def install_read_only_guard(context: BrowserContext, allowed_hosts: frozenset[str], log: GuardLog, *, mule_gate=None, renewal=None):
    if mule_gate is not None and renewal is not None:
        raise ValueError("External read exceptions must not be combined")
    metrics = context_metrics(context)
    def note(request, reason):
        if metrics is not None:
            metrics.guard(request, "read_only", reason)
    def guard(route: Route) -> None:
        request = route.request
        if renewal is not None and renewal.handle(route):
            note(request, "allowed")
            return
        if request.method.upper() not in READ_METHODS:
            if mule_gate is not None and "www.mule.co.kr" in allowed_hosts and mule_gate.accepts(request):
                note(request, "allowed")
                mule_gate.forward(route)
                return
            log.blocked_methods += 1
            note(request, "method_not_read")
            route.abort("blockedbyclient")
            return
        parts = urlsplit(request.url)
        host = parts.hostname
        if (request.resource_type == "media"
                or re.search(r"\.(?:mp4|webm|m3u8|mp3|aac|wav|m4a|ts)(?:$|/)", parts.path, re.I)):
            note(request, "media_omitted")
            route.abort("blockedbyclient")
            return
        if request.url.startswith(("data:", "blob:")) or host in allowed_hosts:
            note(request, "allowed")
            route.continue_()
            return
        log.blocked_hosts += 1
        note(request, "host_outside_scope")
        route.abort("blockedbyclient")
    context.route("**/*", guard)
    return guard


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
    require_live_for_work: bool = False
    mule_read_workbench: bool = False
    mule_owner_qa_account: int | None = None
    allow_kmong_foreground_renewal: bool = False

    # ------------------------------------------------------------ plumbing
    def _open(self, account_id: int, profile: ReadProfile, work_record_id: int | None, *, existing_only: bool = False, mule_gate=None):
        self.last_guard = GuardLog()
        ctx_manager = browser_context(self.opener, account_id, profile.anchor, work_record_id, self.settings,
                                      profile.allowed_hosts, existing_only=existing_only)
        context = ctx_manager.__enter__()
        install_read_only_guard(context, profile.allowed_hosts, self.last_guard, mule_gate=mule_gate)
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
        # evidence that the current page requires authentication. A visible authenticated marker
        # takes precedence when the shared header also keeps a visible login link (Kmong).
        if profile.logged_in_selector:
            marker = page.query_selector(profile.logged_in_selector)
            if marker is not None and PlaywrightReadAdapter._visible_signal(marker):
                return False
        return any(PlaywrightReadAdapter._visible_signal(node)
                   for node in page.query_selector_all(profile.login_form_selector))

    # ------------------------------------------------------------ D8
    def _read_access(self, page: Page, profile: ReadProfile, account_id: int,
                     work_record_id: int | None = None) -> AccessObservation:
        try:
            status = self._goto(page, profile.url(profile.account_path))
        except PlaywrightError as exc:
            logging.getLogger("uvicorn.error").info(
                "browser D8 navigation platform=%s work=%s result=%s",
                profile.platform_id, work_record_id, type(exc).__name__)
            raise
        # Numeric status only: no raw URLs, query, credentials, headers, or account data.
        logging.getLogger("uvicorn.error").info(
            "browser D8 navigation platform=%s work=%s http_status=%s",
            profile.platform_id, work_record_id, status)
        # Access denial is not a login form or a selector change. Do not wait
        # for selectors or request a login when the platform rejects navigation.
        if status in (403, 429) or (status is not None and status >= 500):
            return AccessObservation(Tri.UNKNOWN, Tri.NO, Tri.UNKNOWN, Tri.UNKNOWN, _now(),
                                     "http_429" if status == 429 else "http_403" if status == 403 else "platform_unreachable")
        self._settle(page, profile.login_form_selector, profile.logged_in_selector)
        observed_at = _now()
        marker = page.query_selector(profile.logged_in_selector) if profile.logged_in_selector else None
        if self._needs_login(page, profile):
            return AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, observed_at, "login_required")
        if marker is None:
            return AccessObservation(Tri.UNKNOWN, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, observed_at, "login_state_unclear")
        expected = self.expected_handle(account_id, profile.platform_id)
        # The profile belongs to this service account. D8 observes the active
        # platform's own login marker; no external handle is stored by default.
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
        self.last_guard = GuardLog()
        profile = self.profiles.get(target.platform_id)
        if profile is None:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "platform_not_supported")
        # Background observation may use only an explicitly claimed retained
        # session, never a different work's interactive login.
        retained_claim = getattr(self.live, "is_retained_claim", None)
        claimed = callable(retained_claim) and retained_claim(
            account_id, target.platform_id, work_record_id)
        if self.live is not None and (not existing_only or claimed):
            def check(page):
                if not claimed:
                    return self._read_access(page, profile, account_id, work_record_id)
                renewal = None
                if (self.allow_kmong_foreground_renewal and not existing_only
                        and purpose in {Purpose.READ, Purpose.IMPORT, Purpose.CREATE, Purpose.UPDATE, Purpose.DELETE}
                        and self.settings.kmong_auth_renewal and self.settings.upstream_proxy
                        and work_record_id is not None and work_record_id > 0
                        and profile.origin == "https://kmong.com"
                        and getattr(page.context, "_chaja_kmong_renewal_proxy", None) == self.settings.upstream_proxy):
                    from app.adapters.browser.kmong_auth_renewal import KmongReadRenewal
                    renewal = KmongReadRenewal(page, self.last_guard, lambda: self.live.reserve_kmong_read_renewal(
                        account_id, target.platform_id, work_record_id))
                guard = install_read_only_guard(page.context, profile.allowed_hosts, self.last_guard, renewal=renewal)
                try:
                    try:
                        seen = self._read_access(page, profile, account_id, work_record_id)
                    except PlaywrightError:
                        if not self.last_guard.auth_renewal_failed:
                            raise
                        seen = None
                    if self.last_guard.auth_renewal_failed:
                        return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "login_state_unclear")
                    return seen
                finally:
                    page.context.unroute("**/*", guard)
            seen = self.live.observe_login(account_id, target.platform_id, work_record_id, check)
            if seen is not None:
                return seen
        if self.require_live_for_work and work_record_id is not None:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "viewer_session_unavailable")
        try:
            manager, context = self._open(account_id, profile, work_record_id, existing_only=existing_only)
        except ProfileMissing:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "profile_missing")
        except ProfileStoreError:
            return AccessObservation(Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "profile_busy")
        try:
            return self._read_access(context.new_page(), profile, account_id, work_record_id)
        except PlaywrightError:
            return AccessObservation(Tri.UNKNOWN, Tri.NO, Tri.UNKNOWN, Tri.UNKNOWN, _now(), "platform_unreachable")
        finally:
            manager.__exit__(None, None, None)

    # ------------------------------------------------------------ D1
    def observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                work_record_id: int | None = None) -> ObservationEvidence:
        return self._observe(account_id, target, scope, reference, work_record_id,
                             existing_only=False, require_live_session=False)

    def observe_in_viewer(self, account_id: int, target: Target, scope: ObservationScope,
                          reference: JsonObject, work_record_id: int) -> ObservationEvidence:
        """Observe through the just-authenticated viewer; never silently open another context."""
        return self._observe(account_id, target, scope, reference, work_record_id,
                             existing_only=False, require_live_session=True)

    def observe_existing(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                         work_record_id: int | None = None) -> ObservationEvidence:
        """S06 listing/detail observation using a retained profile without automatic profile creation."""
        return self._observe(account_id, target, scope, reference, work_record_id,
                             existing_only=True, require_live_session=False)

    def _observe(self, account_id: int, target: Target, scope: ObservationScope, reference: JsonObject,
                 work_record_id: int | None, *, existing_only: bool,
                 require_live_session: bool) -> ObservationEvidence:
        profile = self.profiles.get(target.platform_id)
        if profile is None:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="platform_not_supported")
        if isinstance(target, (LinkedDetail, ExternalDetail)) and not profile.owns_url(target.url):
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="url_outside_platform")

        mule_gate=None
        if profile.origin=="https://www.mule.co.kr":
            from app.adapters.browser.mule_read import MuleOwnReadGate,pinned_reference
            from app.adapters.browser.mule_form import pinned_owner_qa_observation
            interactive_owner = (self.mule_owner_qa_account is not None
                and account_id == self.mule_owner_qa_account and bool(self.settings.upstream_proxy)
                and pinned_owner_qa_observation(reference)
                and isinstance(target, PlatformList) and scope is ObservationScope.LIST
                and not existing_only and type(work_record_id) is int and work_record_id > 0
                and self.live is not None)
            legacy = (self.mule_read_workbench and not self.settings.upstream_proxy
                and not existing_only and type(work_record_id) is int and work_record_id > 0
                and pinned_reference(reference))
            if not (interactive_owner or legacy):
                return ObservationEvidence(target,scope,ObservationStatus.UNKNOWN,observed_at=_now(),
                    reason_code="read_support_unverified")
            if interactive_owner:
                require_live_session = True
            mule_gate=MuleOwnReadGate()
        require_live_session = require_live_session or (self.require_live_for_work and work_record_id is not None)
        # Interactive W02/I01 reads must use the exact browser context where the user just logged in.
        # Reopening a separate context here loses cookies whenever persistent-profile consent is off.
        if require_live_session and self.live is None:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="viewer_session_unavailable")
        retained_claim = getattr(self.live, "is_retained_claim", None)
        claimed = callable(retained_claim) and retained_claim(
            account_id, target.platform_id, work_record_id)
        if self.live is not None and (not existing_only or claimed):
            run_observation = getattr(self.live, "run_observation", None)
            if callable(run_observation):
                def guarded_observation(page):
                    context = page.context
                    guard = install_read_only_guard(context, profile.allowed_hosts, self.last_guard, mule_gate=mule_gate)
                    before = set(context.pages)
                    try:
                        return self._observe_page(page, account_id, target, scope, profile, reference, mule_gate=mule_gate)
                    finally:
                        for tab in set(context.pages)-before:
                            try:tab.close()
                            except PlaywrightError:pass
                        context.unroute("**/*", guard)
                seen = run_observation(account_id, target.platform_id, work_record_id, guarded_observation)
                if isinstance(seen, ObservationEvidence):
                    return seen
            if require_live_session:
                return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                           reason_code="viewer_session_unavailable")
        elif require_live_session:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="viewer_session_unavailable")
        try:
            manager, context = self._open(account_id, profile, work_record_id, existing_only=existing_only,mule_gate=mule_gate)
        except ProfileMissing:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="profile_missing")
        except ProfileStoreError:
            return ObservationEvidence(target, scope, ObservationStatus.UNKNOWN, observed_at=_now(),
                                       reason_code="profile_busy")
        try:
            return self._observe_page(context.new_page(), account_id, target, scope, profile, reference, mule_gate=mule_gate)
        finally:
            manager.__exit__(None, None, None)

    def _observe_page(self, page: Page, account_id: int, target: Target, scope: ObservationScope,
                      profile: ReadProfile, reference: JsonObject | None = None, *, mule_gate=None) -> ObservationEvidence:
        def result(status: ObservationStatus, observed_at: datetime | None = None, reason: str | None = None, **kw):
            return ObservationEvidence(target, scope, status, observed_at=observed_at or _now(), reason_code=reason, **kw)

        try:
            if profile.origin=="https://www.mule.co.kr":
                from app.adapters.browser.mule_read import read_mule_own,exact_lesson_url,pinned_reference
                # Fail closed even if this adapter is called directly without a
                # locally admitted D1 gate. Never infer ownership from public detail.
                from app.adapters.browser.mule_form import pinned_owner_qa_observation
                owner_qa = (mule_gate is not None and self.mule_owner_qa_account is not None
                    and account_id == self.mule_owner_qa_account and bool(self.settings.upstream_proxy)
                    and pinned_owner_qa_observation(reference)
                    and isinstance(target, PlatformList) and scope is ObservationScope.LIST)
                legacy = (mule_gate is not None and self.mule_read_workbench
                    and not self.settings.upstream_proxy and pinned_reference(reference))
                if not (owner_qa or legacy):
                    return result(ObservationStatus.UNKNOWN,reason="read_support_unverified")
                if not ((isinstance(target,PlatformList) and scope is ObservationScope.LIST)
                        or (isinstance(target,(LinkedDetail,ExternalDetail)) and scope is ObservationScope.DETAIL
                            and exact_lesson_url(target.url))):
                    return result(ObservationStatus.UNKNOWN,reason="unsupported_target")
                status,items,reason=read_mule_own(page,profile,reference,mule_gate,settle_ms=self.settings.settle_timeout_ms,**({"max_expansions":1} if owner_qa else {}))
                if isinstance(target,PlatformList):
                    return result(status,reason=reason,items=items)
                if status not in {ObservationStatus.CONFIRMED,ObservationStatus.PARTIAL}:
                    return result(status,reason=reason)
                if mule_gate.failure or reason in {"http_403","http_429","http_error","platform_unreachable","mule_read_redirect","mule_read_duplicate"}:
                    return result(ObservationStatus.UNKNOWN,reason=reason)
                if not any(i["url"]==target.url for i in items):
                    return result(ObservationStatus.UNKNOWN,reason="ownership_unconfirmed")
                http_status=self._goto(page,target.url)
                if http_status!=200 or page.url!=target.url:
                    return result(ObservationStatus.UNKNOWN,reason="http_403" if http_status==403 else "http_429" if http_status==429 else "platform_unreachable")
                if self._needs_login(page,profile):
                    return result(ObservationStatus.AUTH_REQUIRED,reason="login_required")
                if profile.detail_fields != {"title":"css=.body-wrapper-board > h2","description":"css=#bbsContent"}:
                    return result(ObservationStatus.UNKNOWN,reason="structure_changed")
                title=_text(page,profile.detail_fields["title"])
                if not title or not _text(page,profile.detail_fields["description"]):
                    return result(ObservationStatus.UNKNOWN,reason="structure_changed")
                at=_now()
                fields=(*(f for f in self._detail_fields(page,profile,target.url,at) if f.field_id not in STATUS_FIELDS),
                        ObservedField("registration_status",FieldState.PRESENT,"등록됨"),
                        *(ObservedField(k,FieldState.UNSUPPORTED) for k in ("exposure_status","review","student_requests")))
                return result(ObservationStatus.CONFIRMED,at,items=[{"url":target.url,"title":title}],fields=fields)
            if (isinstance(target,PlatformList) and scope is ObservationScope.LIST and
                    profile.origin=="https://soomgo.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3):
                from app.adapters.browser.soomgo_services import open_own_soomgo_profile, read_soomgo_public_form
                from app.adapters.browser.soomgo_quote import quote_reference_supported, read_quote_owner_list, quote_detail_url
                url=open_own_soomgo_profile(page,reference)
                form=read_soomgo_public_form(page,reference,url) if url else None
                at=_now()
                items=[{"url":url,"title":form["SOOMGO-P06.1-F01"],
                    "observation":{"registration_status":{"state":"present","value":"registered","observed_at":at.isoformat()},
                        "exposure_status":{"state":"unsupported"},"review":{"state":"unsupported"},"student_requests":{"state":"unsupported"}}}] if form else []
                if quote_reference_supported(reference):
                    try:
                        quotes=read_quote_owner_list(page,reference)
                        at=_now()
                        items.extend({"url":quote_detail_url(identity),"title":row["title"],
                            "observation":{"registration_status":{"state":"present","value":"quote_template_exists","observed_at":at.isoformat()},
                             "exposure_status":{"state":"not_applicable"},"review":{"state":"not_applicable"},"student_requests":{"state":"not_applicable"}}}
                            for identity,row in quotes.items())
                    except (PlaywrightError,ValueError,TypeError):
                        return result(ObservationStatus.PARTIAL if items else ObservationStatus.UNKNOWN,reason="structure_changed",items=items)
                    return result(ObservationStatus.CONFIRMED if form else ObservationStatus.PARTIAL,at,items=items,reason="owner_list_complete" if form else None)
                if not form:
                    return result(ObservationStatus.UNKNOWN,reason="structure_changed")
                return result(ObservationStatus.CONFIRMED,at,items=items)
            if (isinstance(target, PlatformList) and scope is ObservationScope.LIST
                    and profile.origin == "https://prompie.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3):
                from app.adapters.browser.prompie_lesson import read_prompie_own
                groups = []
                status, items = read_prompie_own(page, reference, service_groups=groups)
                fields = ((ObservedField("prompie_service_groups", FieldState.PRESENT, groups),)
                          if status is ObservationStatus.CONFIRMED else ())
                return result(status, items=items, fields=fields,
                              reason="owner_list_complete" if status is ObservationStatus.CONFIRMED else "structure_changed" if status is ObservationStatus.UNKNOWN else None)
            if (isinstance(target,PlatformList) and scope is ObservationScope.LIST
                    and profile.origin=="https://hiphople.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3):
                from app.adapters.browser.board_read import read_le_own
                status,items=read_le_own(page,reference)
                return result(status,items=items,reason="owner_list_complete" if status is ObservationStatus.CONFIRMED else "structure_changed" if status is ObservationStatus.UNKNOWN else None)
            if (isinstance(target,PlatformList) and scope is ObservationScope.LIST
                    and profile.origin=="https://hiphopplaya.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3):
                from app.adapters.browser.board_read import read_playa_own
                status,items=read_playa_own(page,reference)
                return result(status,items=items,reason="owner_list_complete" if status is ObservationStatus.CONFIRMED else "structure_changed" if status is ObservationStatus.UNKNOWN else None)
            if isinstance(target, PlatformList) and scope is ObservationScope.LIST and profile.list_path is not None:
                list_url=profile.url(profile.list_path)
                list_status=self._goto(page,list_url)

                def complete() -> bool:
                    return self._list_total(page, profile) == len(page.query_selector_all(profile.list_item_selector))
                if profile.list_total_selector is not None:
                    self._settle(page, profile.login_form_selector, until=complete)
                observed_at = _now()
                if self._needs_login(page, profile):
                    return result(ObservationStatus.AUTH_REQUIRED, observed_at)
                if list_status!=200 or page.url!=list_url:
                    return result(ObservationStatus.UNKNOWN,observed_at,reason="http_403" if list_status==403 else "http_429" if list_status==429 else "structure_changed")
                items = self._list_items(page, profile, observed_at)
                if profile.list_total_selector is not None and self._list_total(page, profile) != len(items):
                    # not all of them are on this page, or not all could be read: never "the user has only these"
                    if not items:
                        return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                    return result(ObservationStatus.PARTIAL, observed_at, items=items)
                marker=page.query_selector(profile.logged_in_selector) if profile.logged_in_selector else None
                complete_owner=(profile.list_total_selector is not None and marker is not None and self._visible_signal(marker))
                return result(ObservationStatus.CONFIRMED, observed_at, items=items,reason="owner_list_complete" if complete_owner else None)
            if isinstance(target, (LinkedDetail, ExternalDetail)) and scope is ObservationScope.DETAIL:
                if profile.origin == "https://soomgo.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3:
                    from app.adapters.browser.soomgo_services import read_own_soomgo_profile_form
                    from app.adapters.browser.soomgo_quote import quote_bookmark_id, read_owned_quote, quote_reference_supported, quote_observed_form
                    if quote_bookmark_id(target.url) is not None:
                        if not quote_reference_supported(reference):
                            return result(ObservationStatus.UNKNOWN,reason="read_support_unverified")
                        try:
                            facts=read_owned_quote(page,reference,target.url)
                        except (PlaywrightError,ValueError,TypeError):
                            return result(ObservationStatus.UNKNOWN,reason="structure_changed")
                        at=_now()
                        if facts is None:
                            return result(ObservationStatus.NOT_FOUND,at,reason="owner_inventory_exact_absence")
                        form=quote_observed_form(facts)
                        fields=(ObservedField("soomgo_quote_form",FieldState.PRESENT,form,
                            _evidence_ref(profile.platform_id,target.url,"soomgo_quote_form",form,at)),
                            ObservedField("registration_status",FieldState.PRESENT,"quote_template_exists"),
                            *(ObservedField(k,FieldState.NOT_APPLICABLE) for k in ("exposure_status","review","student_requests")))
                        return result(ObservationStatus.CONFIRMED,at,items=[{"url":target.url,"title":facts.title}],fields=fields)
                    form=read_own_soomgo_profile_form(page,reference,target.url)
                    if not form:
                        return result(ObservationStatus.UNKNOWN, reason="structure_changed")
                    at=_now()
                    field=ObservedField("soomgo_form",FieldState.PRESENT,form,
                                  _evidence_ref(profile.platform_id,target.url,"soomgo_form",form,at))
                    fields=(
                        field,
                        ObservedField("registration_status", FieldState.PRESENT, "profile_exists",
                            _evidence_ref(profile.platform_id,target.url,"registration_status","profile_exists",at)),
                        *(ObservedField(key, FieldState.NOT_APPLICABLE) for key in ("exposure_status", "review", "student_requests")),
                    )
                    return result(ObservationStatus.CONFIRMED,at,items=[{"url":target.url,"title":form["SOOMGO-P06.1-F01"]}],fields=fields)
                if profile.origin == "https://prompie.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3:
                    from app.adapters.browser.prompie_lesson import read_prompie_form
                    service_info = {}
                    status, form = read_prompie_form(page, reference, target.url, service_info=service_info)
                    at = _now()
                    if status is not ObservationStatus.CONFIRMED or form is None:
                        return result(status, at,reason="owner_inventory_exact_absence" if status is ObservationStatus.NOT_FOUND else None)
                    title = form["PROMPIE-P18-F01"]
                    fields = (ObservedField("prompie_form", FieldState.PRESENT, form,
                                _evidence_ref(profile.platform_id,target.url,"prompie_form",form,at)),
                              ObservedField("prompie_service_identity", FieldState.PRESENT, service_info,
                                _evidence_ref(profile.platform_id,target.url,"prompie_service_identity",service_info,at)),
                              ObservedField("registration_status", FieldState.PRESENT, "\ub4f1\ub85d\ub428", _evidence_ref(profile.platform_id,target.url,"registration_status","\ub4f1\ub85d\ub428",at)),
                              *(ObservedField(k,FieldState.UNSUPPORTED,None,None) for k in ("exposure_status","review","student_requests")))
                    return result(status, at, items=[{"url":target.url,"title":title}], fields=fields)
                # An unpublished Kmong TEMP has an own-list identity but no
                # reliable public gig detail. Only observed fields are imported;
                # never fabricate a description or a full applied snapshot.
                if profile.origin == "https://kmong.com":
                    try:
                        draft = self._kmong_temp_detail(page, target, profile, reference)
                    except PlaywrightError:
                        draft = None
                    if draft is not None:
                        return draft
                status = self._goto(page, target.url)
                title_at = profile.detail_fields.get("title")

                def gone() -> bool:
                    return status in GONE or (profile.gone_url is not None and page.url == profile.gone_url != target.url)
                if title_at is not None:
                    self._settle(page, profile.login_form_selector, title_at, until=gone)
                observed_at = _now()
                if status in {404, 410}:
                    if self._needs_login(page, profile):
                        return result(ObservationStatus.AUTH_REQUIRED,observed_at)
                    if page.url!=target.url:
                        return result(ObservationStatus.UNKNOWN,observed_at,reason="detail_redirect_unconfirmed")
                    return result(ObservationStatus.NOT_FOUND, observed_at,reason="exact_http_not_found")
                if status in {403, 429}:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="http_429" if status == 429 else "http_403")
                if status is not None and status >= 400:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="http_error")
                if self._needs_login(page, profile):
                    return result(ObservationStatus.AUTH_REQUIRED, observed_at)
                if gone():
                    # HipHopPlaya returns HTTP 200 on its board list for a deleted
                    # detail. A linked advert may be absent only after the exact
                    # ID is checked against a complete authenticated owner list.
                    # Public list redirects alone, partial reads and auth failures
                    # must never disconnect a lesson.
                    if (status == 200 and profile.origin == "https://hiphopplaya.com"
                            and isinstance(target, LinkedDetail) and isinstance(reference, dict)
                            and type(reference.get("version")) is int and reference["version"] >= 3):
                        from app.adapters.browser.board import PLAYA, _id
                        from app.adapters.browser.board_read import read_playa_own
                        ident = _id(PLAYA.detail, target.url)
                        if ident is not None:
                            owner_status, items = read_playa_own(page, reference)
                            if owner_status is ObservationStatus.AUTH_REQUIRED:
                                return result(owner_status)
                            ids = [_id(PLAYA.detail, item.get("url", "")) for item in items]
                            if (owner_status is ObservationStatus.CONFIRMED
                                    and None not in ids and len(set(ids)) == len(ids)
                                    and ident not in ids):
                                return result(ObservationStatus.NOT_FOUND, reason="owner_inventory_exact_absence")
                    return result(ObservationStatus.UNKNOWN,observed_at,reason="detail_redirect_unconfirmed")
                if status is not None and status < 400 and title_at is not None and page.query_selector(title_at) is None:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                if not self._owned_by_viewer(page, profile, account_id):
                    return result(ObservationStatus.UNKNOWN, observed_at,reason="ownership_unconfirmed")
                if status is None:
                    return result(ObservationStatus.UNKNOWN, observed_at, reason="http_error")
                title = _text(page, profile.detail_fields["title"]) if "title" in profile.detail_fields else None
                fields = self._detail_fields(page, profile, target.url, observed_at)
                if profile.origin == "https://hiphople.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3:
                    from app.adapters.browser.board import LE, _id, _validate_owner_link, WritePlanRejected
                    from app.ports.types import Purpose
                    ident = _id(LE.detail, target.url)
                    if ident is None or _id(LE.detail, page.url) != ident:
                        return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                    try:
                        _validate_owner_link(page, LE, reference, target.url, Purpose.UPDATE)
                    except WritePlanRejected:
                        return result(ObservationStatus.UNKNOWN, observed_at, reason="ownership_unconfirmed")
                    category = next((f.value for f in fields if f.field_id == "category" and f.state is FieldState.PRESENT), None)
                    if category != "\ub808\uc2a8":
                        return result(ObservationStatus.UNKNOWN, observed_at,reason="structure_changed")
                    body = page.locator("#flagArticle .rhymix_content")
                    if body.count() != 1 or not title:
                        return result(ObservationStatus.UNKNOWN, observed_at, reason="structure_changed")
                    price = next((f.value for f in fields if f.field_id == "price" and f.state is FieldState.PRESENT), None)
                    from app.adapters.browser.board_read import le_attachment_reference
                    from app.services.lesson.materials import youtube_embed_reference
                    observed_media=body.evaluate("n=>({images:[...n.querySelectorAll('img')].map(x=>x.src),frames:[...n.querySelectorAll('iframe')].map(x=>x.src)})")
                    images=list(dict.fromkeys(v for x in observed_media["images"] if (v:=le_attachment_reference(x))))
                    videos=list(dict.fromkeys(v for x in observed_media["frames"] if (v:=youtube_embed_reference(x))))
                    facts = {"title": title, "description": body.inner_text().strip(),
                             "category": "27718911", "price": price,
                             "image_count": body.locator("img").count(),"image_urls":images,"video_urls":videos}
                    fields = (*fields, ObservedField("le_form", FieldState.PRESENT, facts,
                                _evidence_ref(profile.platform_id, target.url, "le_form", facts, observed_at)))
                if profile.origin=="https://hiphopplaya.com" and isinstance(reference, dict) and type(reference.get("version")) is int and reference["version"] >= 3:
                    from app.adapters.browser.playa_detail import owned_playa_detail_reason, public_playa_category, public_playa_body_markup
                    from app.services.lesson.playa_html import sanitize_playa_markup,playa_image_reference
                    # Public advert content alone is not ownership. Wait until
                    # the detail UI loads, then inspect the existing native owner
                    # edit link without clicking or visiting the edit form.
                    page.wait_for_load_state("load",timeout=8_000)
                    reason=owned_playa_detail_reason(page,reference,target.url)
                    if reason:
                        return result(ObservationStatus.UNKNOWN,observed_at,reason=reason)
                    cat=next((f.value for f in fields if f.field_id=="category" and f.state is FieldState.PRESENT),None)
                    cat=public_playa_category(page,cat)
                    body=page.locator("#resContents")
                    title_node=page.locator("#writeSubject")
                    # Generic list titles collapse display whitespace. The
                    # comparison witness keeps the native title's actual text.
                    native_title=(title_node.text_content() or "").strip() if title_node.count()==1 and title_node.is_visible() else None
                    body_count=body.count()
                    if native_title and cat and body_count==1:
                        facts=body.evaluate("""n=>({description:n.innerText.trim(),body_html:n.innerHTML.trim(),
                          image_urls:[...n.querySelectorAll('img')].map(i=>i.src),
                          link_urls:[...n.querySelectorAll('a[href]')].map(a=>a.href)})""")
                        safe=sanitize_playa_markup(public_playa_body_markup(facts["body_html"]))
                        facts["body_html"]=safe.html if safe else None
                        facts["format_partial"]=safe is None or safe.omitted
                        from app.services.operations.safety import is_safe_business_url
                        facts["image_urls"]=list(dict.fromkeys(v for v in facts["image_urls"] if playa_image_reference(v)))
                        facts["link_urls"]=[v for v in facts["link_urls"] if is_safe_business_url(v)]
                        facts.update(title=native_title,category=cat)
                        logging.getLogger(__name__).info("playa_detail_projection title_present=true category_present=true body_count=1 format_partial=%s image_count=%d comparable=%s",
                            facts["format_partial"],len(facts["image_urls"]),bool(safe and not safe.omitted and not safe.images and safe.html.startswith("<")))
                        fields=(*fields,ObservedField("playa_form",FieldState.PRESENT,facts,
                                    _evidence_ref(profile.platform_id,target.url,"playa_form",facts,observed_at)))
                    else:
                        logging.getLogger(__name__).info("playa_detail_projection title_present=%s category_present=%s body_count=%d",bool(native_title),bool(cat),body_count)
                if profile.origin == "https://kmong.com" and isinstance(reference, dict) and reference.get("version", 0) >= 8:
                    from app.adapters.browser.kmong_public import read_kmong_public_form
                    description_selector = profile.detail_fields.get("description")
                    desc = page.locator(description_selector) if description_selector else None
                    description = desc.inner_text().strip() if desc is not None and desc.count() == 1 else None
                    form = read_kmong_public_form(page, reference, title, description)
                    fields = (*fields, ObservedField("kmong_form", FieldState.PRESENT if form else FieldState.UNKNOWN,
                        form, _evidence_ref(profile.platform_id, target.url, "kmong_form", form, observed_at)))
                return result(ObservationStatus.CONFIRMED, observed_at, items=[{"url": target.url, "title": title}], fields=fields)
            return result(ObservationStatus.UNKNOWN, reason="unsupported_target")
        except PlaywrightError:
            return result(ObservationStatus.UNKNOWN, reason="platform_unreachable")

    def _kmong_temp_detail(self, page: Page, target, profile: ReadProfile, reference=None) -> ObservationEvidence | None:
        """Read a specific pre-submission draft from its owner list, without input or clicks."""
        if not re.fullmatch(r"https://kmong\.com/gig/[0-9]+", target.url) or not (
            profile.list_path == "https://kmong.com/my-gigs" and profile.item_number_selector
            and profile.logged_in_selector and profile.list_status_selectors
        ):
            return None
        if self._goto(page, profile.list_path) != 200 or page.url != profile.list_path:
            return None
        self._settle(page,
                     until=lambda: page.locator(profile.logged_in_selector).is_visible() and
                     self._list_total(page, profile) is not None and
                     self._list_total(page, profile) == page.locator(profile.list_item_selector).count())
        if (page.url != profile.list_path or self._needs_login(page, profile)
                or not page.locator(profile.logged_in_selector).is_visible()
                or self._list_total(page,profile) != page.locator(profile.list_item_selector).count()):
            return None
        gid = target.url.rsplit("/", 1)[1]
        rows = [row for row in page.locator(profile.list_item_selector).all()
                if row.locator(profile.item_number_selector).count() == 1 and
                row.locator(profile.item_number_selector).inner_text().strip() == "#"+gid]
        if len(rows) != 1:
            return None
        row = rows[0]
        mark = profile.list_status_selectors.get("registration_status")
        if not mark or row.locator(mark).count() != 1:
            return None
        registration_status = row.locator(mark).inner_text().strip()
        is_draft = registration_status == "승인 전"
        # Published items can have private fields missing from the public page.
        # Read the owner editor only through the existing strict GET/HEAD guard;
        # never create an editing copy or bypass a blocked write request.
        if not is_draft and (registration_status != "판매중" or not isinstance(reference, dict) or reference.get("version",0)<8):
            return None
        for name in (("편집하기", "등록하기") if is_draft else ("편집하기",)):
            button = row.get_by_role("button", name=name, exact=True)
            try:
                button.wait_for(state="visible", timeout=self.settings.settle_timeout_ms)
            except PlaywrightError:
                return None
            if button.count() != 1 or not button.is_enabled():
                return None
        title_node = row.locator(profile.item_title_selector)
        if title_node.count() != 1 or not title_node.is_visible():
            return None
        title = title_node.inner_text().strip()
        if not title:
            return None
        at = _now()
        def fact(key, state, value=None):
            return ObservedField(key, state, value, _evidence_ref(profile.platform_id,target.url,key,value,at))
        form = None
        price_form = None
        form_diagnostic = "editor_form_unavailable"
        if isinstance(reference, dict) and reference.get("version", 0) >= 5:
            from app.adapters.browser.kmong_detail import read_kmong_form, read_kmong_price_form
            from app.adapters.browser.write_plan import resolve_kmong_read_edit_url, WritePlanRejected
            try:
                nav = row.locator('css=nav[aria-label="카테고리"]')
                categories = nav.evaluate("node=>[...node.querySelectorAll('*')].filter(e=>!e.children.length&&e.textContent.trim()).map(e=>e.textContent.trim())") if nav.count()==1 else []
                links = row.locator('css=a[href*="/my-gigs/edit/"]').evaluate_all("nodes=>nodes.map(n=>n.href)")
                if not links:
                    binding=profile.list_item_selector+' button:text-is("편집하기")'
                    pinned=any(i.get("locator",{}).get("fixed")==binding and any(a.get("type")=="CLICK" and not a.get("effect") for a in i.get("actions",[])) for p in reference.get("pages",[]) if p.get("page_url")==profile.list_path for i in p.get("items",[]))
                    if not pinned:raise WritePlanRejected("reference_page_url_parameter_unresolved")
                    # Viewer observations already install a method guard; ensure this exact non-effect click is guarded too.
                    previous_tabs = set(page.context.pages)
                    row.get_by_role("button",name="편집하기",exact=True).click()
                    deadline=time.monotonic()+self.settings.navigation_timeout_ms/1000
                    edit = None
                    while time.monotonic()<deadline:
                        tabs = [tab for tab in page.context.pages if tab is page or tab not in previous_tabs]
                        for tab in tabs:
                            try:
                                url=resolve_kmong_read_edit_url(target.url,[tab.url])
                            except WritePlanRejected:
                                continue
                            # The route may first be plain and then acquire category
                            # parameters during hydration. Wait for the real editor.
                            if tab.locator('#DESCRIPTION .tiptap[contenteditable="true"]').count()==1 and tab.locator('#DESCRIPTION .tiptap[contenteditable="true"]').is_visible():
                                edit=tab
                                break
                        if edit is not None:break
                        page.wait_for_timeout(100)
                    if edit is None:raise WritePlanRejected("reference_page_url_parameter_unresolved")
                else:
                    url=resolve_kmong_read_edit_url(target.url,links)
                    edit=next((tab for tab in page.context.pages if tab.url==url),page)
                    if edit.url!=url:edit.goto(url,wait_until="domcontentloaded")
                if is_draft:
                    candidate_price=read_kmong_price_form(edit,reference,title,categories,self.settings.settle_timeout_ms)
                    resolve_kmong_read_edit_url(target.url,[edit.url])
                    price_form=candidate_price
                # The independently observed narrow price remains usable even if
                # unrelated detailed sections or media cannot be read.
                form=read_kmong_form(edit,reference,title,categories,self.settings.settle_timeout_ms)
                resolve_kmong_read_edit_url(target.url,[edit.url])
            except WritePlanRejected:
                form, form_diagnostic = None, "editor_link_unresolved"
            except PlaywrightError:
                form, form_diagnostic = None, "editor_navigation_failed"
            except (ValueError,TypeError):
                form, form_diagnostic = None, "editor_form_error"
        if not is_draft and (not form or form.get("KMONG-P08.2-F01",{}).get("state")!="present"):
            return None  # guarded public detail fallback
        description = (form or {}).get("KMONG-P08.2-F01",{})
        fields = [fact("title", FieldState.PRESENT, title), fact("description", FieldState.PRESENT, description["value"]) if description.get("state")=="present" else fact("description", FieldState.UNSUPPORTED),
                  fact("registration_status", FieldState.PRESENT, registration_status)]
        if isinstance(reference, dict) and reference.get("version",0)>=5:
            fields.append(fact("kmong_form",FieldState.PRESENT,form) if form is not None else fact("kmong_form",FieldState.UNKNOWN))
        if is_draft and price_form is not None:
            fields.append(fact("kmong_price_form", FieldState.PRESENT, price_form))
        if is_draft and price_form is not None:
            # Private W02 reconciliation capability: only an authenticated exact
            # owner-list/editor traversal may attest this (never public detail).
            fields.append(fact("kmong_owner_draft", FieldState.PRESENT, target.url))
        elif is_draft:
            fields.append(fact("kmong_owner_draft_diagnostic", FieldState.PRESENT, form_diagnostic))
        fields.extend(fact(k,FieldState.UNSUPPORTED) for k in STATUS_FIELDS if k != "registration_status")
        return ObservationEvidence(target, ObservationScope.DETAIL, ObservationStatus.CONFIRMED,
                                   items=[{"url":target.url,"title":title}], fields=tuple(fields), observed_at=at)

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
