"""Remote login viewer (REMOTE-BROWSER-TRANSPORT-V01): the user logs in to a platform inside the server's browser.

One LoginSession = one work of one account on one platform: a thread that owns Playwright, the user's platform
profile and the page. It sends out screen frames and accepts bounded mouse/keyboard events; there is no way to
pass it a URL, script, CDP command, file or clipboard. The service never fills in or reads what the user types.

- The browser reaches the platform's hosts (and configured login hosts) only: page guard + browser-wide lock.
- Finishing the login is only a hint: D8 decides (`observe_login`), inside this same browser because it holds the
  profile. Once D8 sees a login, user input is closed before automation continues. As soon as a window looks logged
  in, clicks and typing wait for D8, so this screen is for logging in only.
- Input belongs to the current connection: events and a held mouse button of a lost connection are dropped.
- A session ends at expiry, on revoke (work done, logout, retirement) or on failure, and always closes the browser
  and frees the profile. Frames, input and secrets are never logged or stored.

Known limit: a platform login kept only in session cookies (no expiry) is gone once this browser closes, because
Chrome does not write them to the profile; the next observation then asks for a login again. Which platforms do
this is unknown until real sites are approved.
"""
from __future__ import annotations

import base64
import logging
import queue
import secrets
import threading
import time
from collections.abc import Callable, Mapping
from concurrent.futures import Future
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, Error as PlaywrightError, Page, Route

from app.observability.external_http import context_metrics
from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.session import BrowserSettings, ContextOpener, browser_context
from app.ports.external import AccessObservation, Tri, ViewerGrant

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)  # Uvicorn's default app logger level otherwise hides the login diagnostics below.
login_diagnostics = logging.getLogger("uvicorn.error")


def _soomgo_login_response(response) -> bool:
    """A known login POST is a hint to re-probe D8, never authentication evidence."""
    parts = urlsplit(response.url)
    return (parts.scheme == "https" and parts.hostname == "api.soomgo.com"
            and parts.path == "/api2/auth/login" and response.request.method == "POST"
            and 200 <= response.status < 300)


def _playa_login_response(response) -> tuple[str, int] | None:
    """Classify only the observed login POST; never inspect payloads, headers or URL queries."""
    parts = urlsplit(response.url)
    if (parts.hostname == "hiphopplaya.com" and response.request.method == "POST"
            and parts.path in ("/g2/bbs/login.php", "/g2/bbs/login_check.php")):
        return ("login_form" if parts.path.endswith("/login.php") else "login_check", response.status)
    return None


def _playa_page_kind(url: str) -> str:
    """No raw URL or query strings in authentication diagnostics."""
    parts = urlsplit(url)
    if parts.hostname != "hiphopplaya.com":
        return "other_origin"
    return {
        "/g2/bbs/login.php": "login_form",
        "/g2/bbs/login_check.php": "login_check",
        "/g2/bbs/board.php": "board",
        "/": "home",
    }.get(parts.path, "other_platform_page")


def _playa_login_dialog_reason(message: str) -> str:
    """Only a bounded diagnostic category, never the platform message itself."""
    value = message.casefold()
    if any(word in value for word in ("비밀번호", "아이디", "password", "invalid credential")):
        return "credential_rejected"
    if any(word in value for word in ("captcha", "자동등록", "보안문자", "인증번호")):
        return "verification_required"
    if any(word in value for word in ("차단", "제한", "blocked")):
        return "platform_restricted"
    return "platform_dialog"

# Single keys the user may press besides plain text. No modifiers, so no browser or clipboard shortcuts.
VIEWER_KEYS = frozenset({"Enter", "Tab", "Escape", "Backspace", "Delete", "Home", "End", "PageUp", "PageDown",
                         "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"})
MAX_TEXT = 200
MAX_WHEEL = 2_000


class InvalidInput(ValueError):
    """The event is outside the allowed input format. The offending value is never repeated in the message."""


class ViewerUnavailable(Exception):
    """The session could not be started or did not stop in time."""


@dataclass(frozen=True)
class ViewerSettings:
    base_url: str                       # same-origin https address of the service, e.g. "https://app.example"
    width: int = 1280
    height: int = 800
    jpeg_quality: int = 60
    max_sessions: int | None = 4               # one browser each; the deployment limit is still to be measured
    retained_idle_s: float = 600.0
    retained_max_s: float = 1800.0
    max_pending_input: int = 256
    max_windows: int = 5                # login popups; a page cannot open browser windows without limit
    start_timeout_s: float = 30.0
    stop_timeout_s: float = 10.0
    recheck_s: float = 5.0              # D8 without a page change; a change is checked after min_recheck_s
    min_recheck_s: float = 1.0
    login_hosts: Mapping[int, frozenset[str]] = field(default_factory=dict)   # platform_id -> e.g. a social login host
    allow_any_login_host: bool = False  # temporary local login testing only
    work_network_hosts: Mapping[str, frozenset[str]] = field(default_factory=dict)  # PAC-only; action guard still required
    account_scoped: bool = False
    account_network_hosts: frozenset[str] = frozenset()  # PAC union of known platform hosts; active route still scoped
    work_timeout_s: float = 1800.0
    expire_work_closes: bool = False

    def __post_init__(self) -> None:
        parts = urlsplit(self.base_url)
        if parts.scheme != "https" or not parts.hostname or parts.path or parts.query or parts.fragment or parts.username:
            raise ValueError("viewer base_url must be https://host[:port]")


def parse_input(event: object, width: int, height: int) -> tuple:
    """Validate one user event into an internal command. Anything unknown is refused."""
    if not isinstance(event, dict):
        raise InvalidInput("event")
    kind = event.get("t")

    def number(name: str, low: int, high: int) -> float:
        value = event.get(name)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
            raise InvalidInput(name)
        return float(value)

    if kind == "mouse" and set(event) == {"t", "a", "x", "y"} and event["a"] in ("move", "down", "up"):
        return "mouse", event["a"], number("x", 0, width), number("y", 0, height)
    if kind == "wheel" and set(event) == {"t", "x", "y", "dy"}:
        return "wheel", number("x", 0, width), number("y", 0, height), number("dy", -MAX_WHEEL, MAX_WHEEL)
    if kind == "text" and set(event) == {"t", "v"}:
        value = event["v"]
        if isinstance(value, str) and 0 < len(value) <= MAX_TEXT and value.isprintable():
            return "text", value
        raise InvalidInput("text")
    if kind == "key" and set(event) == {"t", "k"}:
        if isinstance(event["k"], str) and event["k"] in VIEWER_KEYS:
            return "key", event["k"]
        raise InvalidInput("key")
    if kind == "nav" and set(event) == {"t", "a"} and event["a"] == "back":
        return "back",
    raise InvalidInput("event")


def _install_host_guard(context: BrowserContext, allowed_hosts) -> None:
    """Platform and login hosts only. Unlike the read-only guard, POST passes: a login form needs it."""
    metrics = context_metrics(context)
    def guard(route: Route) -> None:
        url = route.request.url
        hosts = allowed_hosts() if callable(allowed_hosts) else allowed_hosts
        if url.startswith(("data:", "blob:")) or "*" in hosts or urlsplit(url).hostname in hosts:
            if metrics is not None:
                metrics.guard(route.request, "viewer", "allowed")
            route.continue_()
        else:
            if metrics is not None:
                metrics.guard(route.request, "viewer", "host_outside_scope")
            route.abort("blockedbyclient")
    context.route("**/*", guard)


class LoginSession:
    def __init__(self, account_id: int, work_id: int, profile: ReadProfile, expires_at: datetime, opener: ContextOpener,
                 browser: BrowserSettings, settings: ViewerSettings, *, automation_start: bool = False,
                 existing_only: bool = False, keep_profile: bool = False) -> None:
        self.account_id, self.work_id, self.profile, self.expires_at = account_id, work_id, profile, expires_at
        self.session_id = secrets.token_urlsafe(32)
        self._opener, self._browser, self._settings = opener, browser, settings
        self._deadline = time.monotonic() + (expires_at - datetime.now(UTC)).total_seconds()
        self._retention_deadline = time.monotonic() + settings.retained_max_s
        self._automation_only = automation_start
        self._parked = False
        self.keep_profile = keep_profile
        self._existing_only = existing_only
        self._hosts = self._login_hosts(profile)
        self._input: queue.Queue[tuple[Callable, tuple]] = queue.Queue(settings.max_pending_input)
        self._held: tuple[Callable, Page] | None = None     # connection and window of a mouse button that is down
        self._probes: queue.Queue[tuple[Callable[[Page], AccessObservation], Future]] = queue.Queue()
        self._work_reads: queue.Queue[tuple[Callable[[Page], object], Future, bool]] = queue.Queue()
        self._stop, self._input_open = threading.Event(), threading.Event()
        self._ready: Future[None] = Future()
        self._pages: list[Page] = []
        self._probing = False
        self._changed, self._last_probe, self._last_seen = True, 0.0, None
        self._last_login_signals: tuple[bool, bool, int] | None = None
        self._login_probe_after = 0.0
        self._login_probe_until = 0.0
        self._last_d8_result: tuple[str, str, str, str, str | None] | None = None
        self._judged = False                                # D8 saw the current logged-in look and said "not finished"
        self._authenticated_platforms: set[int] = set()
        self._auth_renewal_work: int | None = None
        self._guard = threading.Lock()
        self._token: str | None = None
        self._listener: Callable[[bytes | None], None] | None = None
        self._frame: bytes | None = None
        self._thread = threading.Thread(target=self._run, name=f"login-viewer-{work_id}", daemon=True)

    def _login_hosts(self, profile):
        return (frozenset({"*"}) if self._settings.allow_any_login_host else
                profile.allowed_hosts | frozenset(profile.login_hosts) | self._settings.login_hosts.get(profile.platform_id, frozenset()))

    # ------------------------------------------------------------ called from other threads
    def start(self) -> None:
        self._thread.start()
        try:
            self._ready.result(self._settings.start_timeout_s)
        except Exception as exc:
            self.stop(wait=False)
            if isinstance(exc, ViewerUnavailable) and str(exc) in {"browser_capacity_deferred", "profile_busy"}:
                raise
            raise ViewerUnavailable(type(exc).__name__) from None
        if not self.alive:                                  # revoked meanwhile: no grant for a closed screen
            raise ViewerUnavailable("ended")

    @property
    def alive(self) -> bool:
        return self._thread.is_alive() and not self._stop.is_set() and time.monotonic() < self._deadline

    def record_access_observation(self, platform_id: int, seen: AccessObservation | None) -> None:
        # Do not carry authorization between work items. This set controls only
        # resource retention; each subsequent operation still needs a fresh D8.
        with self._guard:
            if (seen is not None and seen.login_required is Tri.NO
                    and seen.account_matches is Tri.YES and seen.permission is Tri.YES):
                self._authenticated_platforms.add(platform_id)
            else:
                self._authenticated_platforms.discard(platform_id)

    @property
    def has_confirmed_auth(self) -> bool:
        with self._guard:
            return bool(self._authenticated_platforms)

    @property
    def browser_alive(self) -> bool:
        return self._thread.is_alive() and not self._stop.is_set() and time.monotonic() < self._retention_deadline

    @property
    def finished(self) -> bool:
        """Started and over (a session that is registered but not started yet is not finished)."""
        return self._thread.ident is not None and not self._thread.is_alive()

    def stop(self, wait: bool = True) -> None:
        self._input_open.clear()
        self._stop.set()
        if wait and self._thread.ident is not None:
            self._thread.join(self._settings.stop_timeout_s)
            if self._thread.is_alive():
                raise ViewerUnavailable("browser did not close in time")

    def close_soon(self) -> None:
        """Stop and give a browser that is already closing a moment to finish."""
        self.stop(wait=False)
        if self._thread.ident is not None:
            self._thread.join(min(1.0, self._settings.stop_timeout_s))

    def issue_token(self) -> str:
        """A new connection permit; the previous unused one stops working."""
        token = secrets.token_urlsafe(32)
        with self._guard:
            self._token = token
        return token

    def connect(self, token: str, listener: Callable[[bytes | None], None]) -> bool:
        """Use the permit once. The new connection replaces an older one (reconnect after a dropped line)."""
        with self._guard:
            if not self.alive or self._token is None or not secrets.compare_digest(self._token.encode(), token.encode()):
                return False
            self._token = None
            previous, self._listener = self._listener, listener
            frame = self._frame
        if previous is not None:
            previous(None)
        if frame is not None:
            listener(frame)
        return True

    def disconnect(self, listener: Callable[[bytes | None], None]) -> None:
        with self._guard:
            if self._listener is listener:
                self._listener = None

    def send(self, listener: Callable[[bytes | None], None], event: object) -> None:
        """Queue one user event. Only the current connection may send, and only while input is open."""
        command = parse_input(event, self._settings.width, self._settings.height)
        with self._guard:
            current = self._listener is listener
        if not current or not self.alive or not self._input_open.is_set():
            return
        try:
            self._input.put_nowait((listener, command))
        except queue.Full:
            raise InvalidInput("too many events") from None

    def observe(self, read: Callable[[Page], AccessObservation]) -> AccessObservation | None:
        """D8 inside this browser; None when the session is gone."""
        if not self.alive:
            return None
        future: Future[AccessObservation | None] = Future()
        self._probes.put((read, future))
        while True:
            try:
                return future.result(0.2)
            except TimeoutError:
                if not self._thread.is_alive() and not future.done():
                    return None

    def run_observation(self, read: Callable[[Page], object]) -> object | None:
        """Run one bounded read in this authenticated browser context after D8 accepts login."""
        seen = self._last_seen
        if (not self.alive or seen is None or seen.login_required is not Tri.NO
                or seen.account_matches is not Tri.YES or seen.permission is not Tri.YES):
            return None
        return self._queue_browser_read(read)

    def recheck_retained_access(self, read: Callable[[Page], AccessObservation]) -> AccessObservation | None:
        """Only D8 may use a claimed idle browser before a fresh access verdict."""
        if not self.alive or not self._automation_only or self._input_open.is_set():
            return None
        result = self._queue_browser_read(read)
        return result if isinstance(result, AccessObservation) else None

    def _queue_browser_read(self, read: Callable[[Page], object], *, cleanup: bool = False) -> object | None:
        future: Future[object | None] = Future()
        self._work_reads.put((read, future, cleanup))
        while True:
            try:
                return future.result(0.2)
            except TimeoutError:
                if not self._thread.is_alive() and not future.done():
                    return None

    def park(self) -> bool:
        """Detach all work pages; a consented account browser does not belong to one platform."""
        if self._settings.retained_idle_s <= 0:
            return False
        seen = self._last_seen
        if not self.browser_alive or (not self.alive and not (self._settings.account_scoped and self.keep_profile)):
            return False
        if self._settings.account_scoped:
            if not self.keep_profile or not self.has_confirmed_auth:
                return False
            self._input_open.clear()
            while not self._input.empty():
                self._input.get_nowait()
        elif (seen is None or seen.login_required is not Tri.NO or seen.account_matches is not Tri.YES
              or seen.permission is not Tri.YES or self._input_open.is_set()):
            return False
        self._automation_only = True
        with self._guard:
            listener, self._listener, self._token, self._frame = self._listener, None, None, None
        if listener:
            try: listener(None)
            except Exception: pass
        def blank(page):
            others = [tab for tab in page.context.pages if tab != page]
            if not others:
                return False
            anchor = next((tab for tab in self._pages if tab in others), others[0])
            anchor.goto("about:blank")
            for tab in others:
                if tab != anchor:
                    tab.close()
            return True
        try:
            if self._queue_browser_read(blank, cleanup=True) is not True:
                return False
        except Exception:
            return False
        if self._settings.account_scoped:
            self._hosts = frozenset()
            self._last_seen = None
        self._parked = True
        self._deadline = min(self._retention_deadline, time.monotonic() + self._settings.retained_idle_s)
        return self.alive

    def claim(self, work_id: int, profile: ReadProfile | None = None) -> bool:
        if not self.alive or not self._automation_only:
            return False
        self.work_id = work_id
        self._parked = False
        if profile is not None:
            self.profile = profile
            self._hosts = self._login_hosts(profile)
        self._last_seen = None  # never authorize a new work from a previous D8 result
        self._login_probe_after = self._login_probe_until = 0.0
        self._last_login_signals = self._last_d8_result = None
        self.session_id = secrets.token_urlsafe(32)
        duration = self._settings.work_timeout_s if self._settings.account_scoped else self._settings.retained_idle_s
        self._deadline = min(self._retention_deadline, time.monotonic() + duration)
        return self.alive

    def begin_login(self, expires_at: datetime) -> bool:
        if not self.alive or not self._automation_only:
            return False
        self._last_seen = None
        self._judged, self._changed, self._last_probe = False, True, 0.0
        self._login_probe_after = self._login_probe_until = 0.0
        self._hosts = self._login_hosts(self.profile)
        self.expires_at = expires_at
        self._deadline = min(self._retention_deadline, time.monotonic() + (expires_at-datetime.now(UTC)).total_seconds())
        def open_login(page):
            anchor = next((tab for tab in self._pages if tab != page and not tab.is_closed()), None)
            if anchor is None:
                # A probe can still be healthy after its display tab was lost.
                # Create only a new tab in this exact work's existing context.
                anchor = page.context.new_page()
                probing = self._probing
                try:
                    self._probing = False
                    self._adopt(anchor)
                finally:
                    self._probing = probing
                if anchor not in self._pages or anchor.is_closed():
                    if not anchor.is_closed():
                        anchor.close()
                    raise ViewerUnavailable("login_viewer_attach_failed")
            try:
                anchor.goto(self.profile.login_start, wait_until="domcontentloaded")
            except PlaywrightError:
                raise ViewerUnavailable("login_navigation_failed") from None
            return True
        if self._queue_browser_read(open_login) is not True:
            return False
        self._automation_only = False
        self._input_open.set()
        return self.alive

    # ------------------------------------------------------------ browser thread
    def _run(self) -> None:
        try:
            network_hosts = self._hosts | self._settings.work_network_hosts.get(self.profile.origin, frozenset())
            if self._settings.account_scoped:
                network_hosts |= self._settings.account_network_hosts
            with browser_context(self._opener, self.account_id, self.profile.anchor, self.work_id, self._browser,
                                 network_hosts, existing_only=self._existing_only, cancelled=self._stop) as context:
                if self._stop.is_set():
                    raise ViewerUnavailable("ended")
                _install_host_guard(context, lambda: self._hosts)
                context.on("page", self._adopt)
                if self._settings.account_scoped and context.pages:
                    page = context.pages[0]
                    self._adopt(page)
                    for extra in context.pages[1:]:
                        extra.close()
                else:
                    page = context.new_page()
                page.goto("about:blank" if self._automation_only else self.profile.login_start, wait_until="domcontentloaded")
                if not self._automation_only:
                    self._input_open.set()
                self._ready.set_result(None)
                expired = False
                while not self._stop.is_set():
                    if time.monotonic() >= self._deadline:
                        if self._parked or self._settings.expire_work_closes:
                            break
                        if not (self._settings.account_scoped and self.keep_profile and
                                self.has_confirmed_auth and time.monotonic() < self._retention_deadline):
                            break
                        if not expired:
                            self._expire_work(context)
                            expired = True
                    else:
                        expired = False
                    self._step(context)
        except Exception as exc:              # type only: messages may contain page content
            logger.warning("login viewer ended (%s)", type(exc).__name__)
            if not self._ready.done():
                from app.adapters.browser.admission import AdmissionDeferred
                reason = str(exc) if isinstance(exc, AdmissionDeferred) else type(exc).__name__
                self._ready.set_exception(ViewerUnavailable(reason))
        finally:
            self._input_open.clear()
            self._stop.set()
            with self._guard:
                listener, self._listener, self._frame, self._token = self._listener, None, None, None
            if listener is not None:
                listener(None)
            while not self._probes.empty():
                self._probes.get_nowait()[1].set_result(None)
            while not self._work_reads.empty():
                self._work_reads.get_nowait()[1].set_result(None)

    def _adopt(self, page: Page) -> None:
        """Show the newest window (a login popup) and return to the previous one when it closes."""
        if self._probing:
            return
        try:
            if len(self._pages) >= self._settings.max_windows:
                page.close()
                return
            page.on("filechooser", lambda _: None)         # intercepted and ignored: no file transfer
            page.on("framenavigated", lambda frame: self._navigated(page, frame))
            # A retained account browser reuses the same anchor across platform changes.
            # Register once, then inspect only the current work's known login endpoint.
            page.on("response", self._observe_login_response)
            if urlsplit(self.profile.origin).hostname == "hiphopplaya.com":
                page.on("response", self._log_playa_response)
                page.on("dialog", self._log_playa_dialog)
                page.on("domcontentloaded", lambda: self._log_playa_page(page))
                page.on("pageerror", lambda _: login_diagnostics.info(
                    "platform login work=%s browser_script_error", self.work_id))
            page.on("close", self._dropped)
            self._pages.append(page)
            page.set_viewport_size({"width": self._settings.width, "height": self._settings.height})
            self._cast(page)
        except PlaywrightError:                             # the window is already gone again
            self._dropped(page)

    def _observe_login_response(self, response) -> None:
        if (self.profile.origin != "https://soomgo.com" or self._automation_only
                or self._probing or not self._input_open.is_set()):
            return
        if _soomgo_login_response(response):
            now = time.monotonic()
            # Cookies may already be accepted while the old SPA form stays visible.
            # Give the page a moment to settle and bound the number of fresh reads.
            self._login_probe_after = now + self._settings.min_recheck_s
            self._login_probe_until = now + 20.0
            login_diagnostics.info("platform login work=%s platform=%s login_response_status=%s",
                                   self.work_id, self.profile.platform_id, response.status)

    def _log_playa_response(self, response) -> None:
        result = _playa_login_response(response)
        if result is not None:
            login_diagnostics.info("platform login work=%s endpoint=%s status=%s", self.work_id, *result)

    def _log_playa_page(self, page: Page) -> None:
        # Read presence/visibility only. Do not inspect the values of form
        # controls, cookies, response bodies, or the page's arbitrary text.
        try:
            logged_in = page.locator("#top_login .fa-user").first.is_visible()
            password_form = page.locator("input[name=mb_password]").first.is_visible()
            logged_out = page.locator("#top_login .fa-power-off").first.is_visible()
            login_diagnostics.info(
                "platform login work=%s page=%s logged_in=%s password_form=%s logged_out=%s",
                self.work_id, _playa_page_kind(page.url), logged_in, password_form, logged_out)
        except PlaywrightError:
            login_diagnostics.info("platform login work=%s page_state_unavailable", self.work_id)

    def _log_playa_dialog(self, dialog) -> None:
        # Playwright already auto-dismissed dialogs when no handler was installed.
        # Preserve that behavior; record a fixed reason instead of the sensitive text.
        try:
            reason = _playa_login_dialog_reason(dialog.message)
            login_diagnostics.info("platform login work=%s dialog=%s reason=%s", self.work_id, dialog.type, reason)
        finally:
            dialog.dismiss()

    def _navigated(self, page: Page, frame) -> None:
        if frame == page.main_frame:
            self._changed = True
            if urlsplit(self.profile.origin).hostname == "hiphopplaya.com":
                login_diagnostics.info("platform login work=%s navigation=%s",
                                       self.work_id, _playa_page_kind(frame.url))

    def _dropped(self, page: Page) -> None:
        if page in self._pages:
            self._pages.remove(page)
        self._changed = True

    def _cast(self, page: Page) -> None:
        cdp = page.context.new_cdp_session(page)

        def frame(event: dict) -> None:
            cdp.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})
            if self._pages and self._pages[-1] is page:
                self._publish(base64.b64decode(event["data"]))
        cdp.on("Page.screencastFrame", frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": self._settings.jpeg_quality,
                                          "maxWidth": self._settings.width, "maxHeight": self._settings.height})

    def _publish(self, frame: bytes) -> None:
        with self._guard:
            self._frame, listener = frame, self._listener
        if listener is not None:
            listener(frame)

    def _expire_work(self, context: BrowserContext) -> None:
        """Expire the work grant, not a consented account browser."""
        self._input_open.clear()
        self._last_seen = None
        self._automation_only = True
        self._hosts = frozenset()
        with self._guard:
            listener, self._listener, self._token, self._frame = self._listener, None, None, None
        if listener is not None:
            try:
                listener(None)
            except Exception:
                pass
        while not self._input.empty():
            self._input.get_nowait()
        anchor = next((page for page in self._pages if not page.is_closed()), None)
        if anchor is None:
            anchor = context.new_page()
        anchor.goto("about:blank")
        for page in context.pages:
            if page != anchor:
                page.close()

    def _step(self, context: BrowserContext) -> None:
        if self.alive and not self._pages and not self._automation_only:   # only interactive login may restart a login page
            context.new_page().goto(self.profile.login_start, wait_until="domcontentloaded")
        while not self._probes.empty():
            read, future = self._probes.get_nowait()
            try:
                future.set_result(self._probe(context, read) if self.alive else None)
            except PlaywrightError:
                future.set_result(self._waiting())
        while not self._work_reads.empty():
            read, future, cleanup = self._work_reads.get_nowait()
            if not self.alive and not cleanup:
                future.set_result(None)
                continue
            page = None
            self._probing = True  # automated work pages must not replace the user's visible login page
            try:
                page = context.new_page()
                future.set_result(read(page))
            except Exception as exc:
                future.set_exception(exc)
            finally:
                if page is not None:
                    try:
                        page.close()
                    except PlaywrightError:
                        pass
                self._probing = False
        page = self._pages[-1] if self._pages else None
        self._let_go()
        try:
            sender, command = self._input.get_nowait()
        except queue.Empty:
            if page is not None:
                try:
                    page.wait_for_timeout(200 if self._automation_only else 20)  # idle account browser polls less often
                except PlaywrightError:
                    pass                                    # the window closed meanwhile
            return
        if not self.alive or page is None or not self._input_open.is_set() or not self._is_current(sender):
            return
        try:
            if command[0] in ("text", "key") or command[:2] == ("mouse", "down"):
                if self._looks_logged_in():
                    return
            self._apply(page, command)
            if command[0] == "mouse" and command[1] != "move":
                self._held = (sender, page) if command[1] == "down" else None
        except PlaywrightError:
            pass

    def _is_current(self, listener: Callable) -> bool:
        with self._guard:
            return self._listener is listener

    def _let_go(self) -> None:
        """Release a button whose connection is gone, away from where it was pressed so that it is not a click."""
        if self._held is None or self._is_current(self._held[0]):
            return
        (_, page), self._held = self._held, None
        try:
            page.mouse.move(0, 0)
            page.mouse.up()
        except PlaywrightError:
            pass                                            # the window closed meanwhile

    def _looks_logged_in(self) -> bool:
        """A window looks logged in and D8 has not judged that yet: clicks and typing wait for its answer.
        If D8 says the login is not finished (e.g. one more step), they work again until something changes."""
        if self._judged and not self._changed:
            return False
        if not self._has_logged_in_marker():
            return False
        self._changed, self._judged = True, False           # ask D8 soon, also when no navigation happened
        return True

    def _has_logged_in_marker(self) -> bool:
        selector = self.profile.logged_in_selector
        if selector is None:
            return False
        for page in self._pages:
            try:
                marker = page.query_selector(selector)
                if marker is not None and marker.is_visible():
                    return True
            except PlaywrightError:
                continue
        return False

    @staticmethod
    def _visible_signal(node) -> bool:
        try:
            return node.is_visible() or node.query_selector(":visible") is not None
        except PlaywrightError:
            return False

    def _has_visible_login_control(self) -> bool:
        for page in self._pages:
            try:
                if any(self._visible_signal(node) for node in page.query_selector_all(self.profile.login_form_selector)):
                    return True
            except PlaywrightError:
                continue
        return False

    @staticmethod
    def _apply(page: Page, command: tuple) -> None:
        kind = command[0]
        if kind == "mouse":
            _, action, x, y = command
            page.mouse.move(x, y)
            if action != "move":
                getattr(page.mouse, action)()
        elif kind == "wheel":
            _, x, y, dy = command
            page.mouse.move(x, y)
            page.mouse.wheel(0, dy)
        elif kind == "text":
            page.keyboard.insert_text(command[1])
        elif kind == "back":
            page.go_back(wait_until="domcontentloaded", timeout=5_000)
        else:
            page.keyboard.press(command[1])

    def _waiting(self) -> AccessObservation:
        return AccessObservation(Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, datetime.now(UTC), "login_required")

    def _probe(self, context: BrowserContext, read: Callable[[Page], AccessObservation]) -> AccessObservation:
        """Ask the platform only when something changed: R03 polls every second, the platform must not see that.
        Only a finished login ends the wait; anything unclear means the user is still logging in."""
        if self._last_seen is not None:
            return self._last_seen
        marker_visible = self._has_logged_in_marker()
        login_control_visible = self._has_visible_login_control()
        signals = (marker_visible, login_control_visible, len(self._pages))
        if signals != self._last_login_signals:
            login_diagnostics.info("remote viewer login signals work_id=%s marker_visible=%s login_control_visible=%s pages=%s",
                        self.work_id, marker_visible, login_control_visible, len(self._pages))
            self._last_login_signals = signals
        now = time.monotonic()
        if not marker_visible and login_control_visible:
            # No network hammering while credentials are entered. A successful known
            # Soomgo login response merely allows a bounded independent D8 check.
            # Neither response success nor a visible header authorizes work itself.
            if not self._login_probe_after <= now < self._login_probe_until:
                return self._waiting()
            interval = self._settings.recheck_s
        else:
            interval = self._settings.min_recheck_s if self._changed else self._settings.recheck_s
        if now - self._last_probe < interval:
            return self._waiting()
        self._probing, self._changed, self._last_probe = True, False, now
        try:
            page = context.new_page()
            try:
                seen = read(page)
            finally:
                page.close()
        finally:
            self._probing = False
        d8_result = (seen.login_required.value, seen.login_reachable.value, seen.account_matches.value,
                     seen.permission.value, seen.reason_code)
        if d8_result != self._last_d8_result:
            login_diagnostics.info("remote viewer D8 result work_id=%s login_required=%s login_reachable=%s "
                        "account_matches=%s permission=%s reason=%s", self.work_id, *d8_result)
            self._last_d8_result = d8_result
        if seen.login_required is not Tri.NO:
            self._judged = True
            return self._waiting()
        self._input_open.clear()                            # the user's turn is over before automation continues
        while not self._input.empty():
            self._input.get_nowait()
        self._last_seen = seen
        return seen


class PlaywrightRemoteViewer:
    """RemoteViewer port plus what the transport (viewer_http) and the D8 adapter need."""

    def __init__(self, profiles: Mapping[int, ReadProfile], opener: ContextOpener, settings: ViewerSettings,
                 browser: BrowserSettings = BrowserSettings()) -> None:
        self._profiles, self._opener, self.settings = profiles, opener, settings
        self._browser = browser
        self._guard = threading.Lock()
        self._sessions: dict[tuple[int, int], LoginSession] = {}
        self._retained: dict[tuple[int, int], LoginSession] = {}

    def _idle_key(self, account_id, platform_id):
        return (account_id, 0 if self.settings.account_scoped else platform_id)

    def metric_snapshot(self):
        with self._guard:
            # Browser owner sessions are logical handles, not OS child process counts.
            sessions = {id(s): s for s in (*self._sessions.values(), *self._retained.values())}
            return {"browser_active": sum(s.browser_alive and s._ready.done() and not s._ready.cancelled()
                                          and s._ready.exception() is None for s in sessions.values()),
                    "browser_capacity": self.settings.max_sessions,
                    "browser_capacity_configured": int(self.settings.max_sessions is not None)}

    def account_busy(self, account_id: int) -> bool:
        with self._guard:
            return any(k[0] == account_id and not s.finished for k,s in (*self._sessions.items(), *self._retained.items()))

    def ensure_access(self, account_id: int, platform_id: int, work_id: int, *, keep_profile: bool,
                      existing_only: bool = False) -> bool:
        """Start or claim one browser for the account; no login UI until D8 requests it."""
        profile = self._profiles.get(platform_id)
        if profile is None:
            return False
        if self._session_for(account_id, platform_id, work_id) is not None:
            return True
        if keep_profile and self.claim_retained(account_id, platform_id, work_id):
            return True
        expires = datetime.now(UTC) + timedelta(seconds=self.settings.work_timeout_s)
        session = LoginSession(account_id, work_id, profile, expires, self._opener, self._browser, self.settings,
                               automation_start=True, existing_only=existing_only, keep_profile=keep_profile)
        with self._guard:
            self._sessions = {k:s for k,s in self._sessions.items() if not s.finished}
            self._retained = {k:s for k,s in self._retained.items() if not s.finished}
            if any(k[0] == account_id for k in (*self._sessions, *self._retained)):
                return False
            self._sessions[(account_id, work_id)] = session
        try:
            session.start()
            return True
        except Exception as exc:
            session.close_soon()
            if isinstance(exc, ViewerUnavailable) and str(exc) in {"browser_capacity_deferred", "profile_busy"}:
                raise
            return False

    def evict_parked(self) -> None:
        # No active work or recovery page is eligible. Keep the closing
        # session in the registry until its thread/process is actually gone.
        with self._guard:
            self._retained = {k:s for k,s in self._retained.items() if not s.finished}
            if self._retained:
                oldest = min(self._retained.values(), key=lambda s: s._deadline)
                oldest.stop(wait=False)

    def finish_work(self, account_id: int, work_id: int, keep_profile: bool) -> None:
        with self._guard:
            session = self._sessions.get((account_id, work_id))
        if session is not None and keep_profile and self.park(account_id, session.profile.platform_id, work_id):
            return
        self.revoke(account_id, work_id)

    def finish_account_viewers(self, account_id: int) -> None:
        """Logout detaches work/viewer control; consented parked browser remains private."""
        with self._guard:
            works = [(work, session.keep_profile) for (owner, work), session in self._sessions.items()
                     if owner == account_id]
        for work, keep in works:
            self.finish_work(account_id, work, keep)

    # ------------------------------------------------------------ RemoteViewer
    def open(self, account_id: int, work_record_id: int, platform_id: int, target_url: str,
             expires_at: datetime) -> ViewerGrant:
        profile = self._profiles.get(platform_id)
        if profile is None or not profile.owns_url(target_url):
            raise ViewerUnavailable("platform_not_supported")
        if expires_at.utcoffset() is None or expires_at <= datetime.now(UTC):
            raise ViewerUnavailable("expired")
        # Reconnect only to this exact work's interactive viewer. Another work
        # must explicitly claim a consented parked context and recheck D8.
        session = self._session_for(account_id, platform_id, work_record_id)
        if session is not None and not session._automation_only:
            return ViewerGrant(
                f"{self.settings.base_url}/viewer/{session.session_id}",
                platform_id,
                target_url,
                min(session.expires_at, expires_at),
            )
        if self.settings.account_scoped:
            if session is None or not session.begin_login(expires_at):
                raise ViewerUnavailable("no_owned_work_browser")
            return ViewerGrant(f"{self.settings.base_url}/viewer/{session.session_id}", platform_id, target_url, expires_at)
        self.revoke(account_id, work_record_id)
        # Idle resources must not prevent a new login for another platform.
        with self._guard:
            self._sessions = {k: s for k, s in self._sessions.items() if not s.finished}
            self._retained = {k: s for k,s in self._retained.items() if not s.finished}
            evict = None
            if self.settings.max_sessions is not None and len(self._sessions)+len(self._retained) >= self.settings.max_sessions and self._retained:
                key=min(self._retained, key=lambda k:self._retained[k]._deadline)
                evict=self._retained.pop(key)
        if evict is not None:
            evict.stop()
        session = LoginSession(account_id, work_record_id, profile, expires_at, self._opener, self._browser, self.settings)
        with self._guard:
            self._sessions = {k: s for k, s in self._sessions.items() if not s.finished}
            if (account_id, work_record_id) in self._sessions:      # opened at the same moment by another caller
                raise ViewerUnavailable("already_open")
            if self.settings.max_sessions is not None and len(self._sessions)+len(self._retained) >= self.settings.max_sessions:
                raise ViewerUnavailable("no_capacity")
            self._sessions[account_id, work_record_id] = session
        try:
            session.start()
        except BaseException:
            session.close_soon()
            with self._guard:                               # a browser that is still coming up stays on the books
                if session.finished and self._sessions.get((account_id, work_record_id)) is session:
                    del self._sessions[account_id, work_record_id]
            raise
        return ViewerGrant(f"{self.settings.base_url}/viewer/{session.session_id}", platform_id, target_url, expires_at)

    def park(self, account_id: int, platform_id: int, work_id: int) -> bool:
        """Called by the worker after work; session.park checks confirmed authentication."""
        with self._guard:
            session = self._sessions.get((account_id, work_id))
        if session is None or session.profile.platform_id != platform_id or not session.park():
            return False
        with self._guard:
            key=(account_id,work_id)
            if self._sessions.get(key) is not session or not session.alive:
                return False
            idle_key=self._idle_key(account_id,platform_id)
            if idle_key in self._retained:
                return False
            del self._sessions[key]
            self._retained[idle_key]=session
        return True

    def claim_retained(self, account_id: int, platform_id: int, work_id: int) -> bool:
        mismatched = None
        with self._guard:
            if (account_id,work_id) in self._sessions:
                return False
            key=self._idle_key(account_id,platform_id)
            session=self._retained.get(key)
            if session is None:
                return False
            if not self.settings.account_scoped and session.profile != self._profiles.get(platform_id):
                mismatched = session
                session.stop(wait=False)
            elif session.claim(work_id, self._profiles.get(platform_id) if self.settings.account_scoped else None):
                del self._retained[key]
                self._sessions[(account_id,work_id)]=session
                return True
        if mismatched is not None:
            mismatched.stop()
            with self._guard:
                if self._retained.get(key) is mismatched:
                    del self._retained[key]
        return False

    def revoke(self, account_id: int, work_record_id: int | None = None, *, platform_anchor=None) -> None:
        with self._guard:
            chosen = [(self._sessions,key,s) for key,s in self._sessions.items()
                      if key[0] == account_id and work_record_id in (None,key[1])
                      and platform_anchor in (None,s.profile.anchor)]
            if work_record_id is None:
                chosen += [(self._retained,key,s) for key,s in self._retained.items()
                           if key[0]==account_id and platform_anchor in (None,s.profile.anchor)]
            # Mark stopped while holding the map lock; a concurrent park cannot
            # move a revoked context back into the retained pool.
            for _,_,session in chosen:
                session.stop(wait=False)
        failed=False
        for mapping,key,session in chosen:
            try:
                session.stop()
            except ViewerUnavailable:
                failed=True
                continue
            with self._guard:
                if mapping.get(key) is session:
                    del mapping[key]
        if failed:
            raise ViewerUnavailable("browser did not close in time")

    def revoke_work(self, work_id: int, *, origin: str | None=None) -> None:
        with self._guard:
            owners=[key[0] for key,s in self._sessions.items() if key[1]==work_id and origin in (None,s.profile.origin)]
        for owner in owners:
            self.revoke(owner,work_id)

    def revoke_idle_profiles(self, account_id: int, platform_anchor: int | None = None) -> None:
        with self._guard:
            candidates=[(key,s) for key,s in self._retained.items()
                        if key[0]==account_id and platform_anchor in (None,s.profile.anchor)]
            for _,s in candidates:
                s.stop(wait=False)
        for key,s in candidates:
            s.stop()
            with self._guard:
                if self._retained.get(key) is s:
                    del self._retained[key]

    def revoke_retained(self, account_id: int, platform_id: int, work_id: int | None = None) -> None:
        """Consent is rechecked per RPC; never reuse a retained context after loss of consent."""
        with self._guard:
            idle_key=self._idle_key(account_id,platform_id)
            session=self._retained.get(idle_key)
            reused=self._sessions.get((account_id,work_id))
            if session is not None:
                session.stop(wait=False)
        if session is not None:
            session.stop()
            with self._guard:
                if self._retained.get(idle_key) is session:
                    del self._retained[idle_key]
        if reused is not None and reused.profile.platform_id==platform_id and (
            reused.keep_profile if self.settings.account_scoped else reused._automation_only
        ):
            self.revoke(account_id,work_id)

    # ------------------------------------------------------------ D8 and transport
    def observe_login(self, account_id: int, platform_id: int, work_record_id: int | None,
                      read: Callable[[Page], AccessObservation]) -> AccessObservation | None:
        # A known, ended exact-work session is not the same as a session that
        # never existed. Preserve the terminal outcome rather than silently
        # opening another browser or borrowing a different work's viewer.
        with self._guard:
            exact = self._sessions.get((account_id, work_record_id))
        if exact is not None and exact.profile.platform_id == platform_id:
            session = exact
        else:
            session = self._session_for(account_id, platform_id, work_record_id)
        if session is None:
            return None
        if session._automation_only:
            # A different work must never inherit a cached D8 verdict.
            seen = session.recheck_retained_access(read)
            session.record_access_observation(platform_id, seen)
            if seen is not None and (seen.login_required is not Tri.NO or seen.account_matches is not Tri.YES or seen.permission is not Tri.YES):
                if not self.settings.account_scoped:
                    self.revoke(account_id,work_record_id)
                else:
                    session._last_seen = None
                return seen
            session._last_seen = seen
        else:
            seen = session.observe(read)
            session.record_access_observation(platform_id, seen)
        if seen is None:        # over but not revoked yet (crash, expiry): end the wait, do not start other browsers
            unknown = Tri.UNKNOWN
            return AccessObservation(unknown, unknown, unknown, unknown, datetime.now(UTC), "login_state_unclear")
        return seen

    def run_observation(self, account_id: int, platform_id: int, work_record_id: int | None,
                        read: Callable[[Page], object]) -> object | None:
        session = self._session_for(account_id, platform_id, work_record_id)
        if session is None:
            return None
        return session.run_observation(read)

    def run_authorized_write(self, account_id: int, platform_id: int, work_record_id: int,
                             write: Callable[[Page], object]) -> tuple[bool, object | None]:
        """Use only the exact finished-login work, never another viewer or exported cookies."""
        with self._guard:
            session = self._sessions.get((account_id, work_record_id))
        if session is None:
            return False, None
        seen = session._last_seen
        if (session.profile.platform_id != platform_id or not session.alive
                or session._input_open.is_set() or seen is None
                or seen.login_required is not Tri.NO or seen.account_matches is not Tri.YES
                or seen.permission is not Tri.YES):
            return True, None
        return True, session.run_observation(write)

    def _session_for(self, account_id: int, platform_id: int,
                     work_record_id: int | None) -> LoginSession | None:
        """Use the exact work; cross-work reuse requires consent and claim_retained()."""
        with self._guard:
            exact = self._sessions.get((account_id, work_record_id))
            if exact is not None and exact.alive and exact.profile.platform_id == platform_id:
                return exact
            return None

    def reserve_kmong_read_renewal(self, account_id: int, platform_id: int, work_record_id: int) -> str:
        # Called only while the exact foreground D8 route is active. A previously
        # confirmed platform in this same retained browser is eligibility, not D8 proof.
        session = self._session_for(account_id, platform_id, work_record_id)
        if (session is None or not self.settings.account_scoped or not session.keep_profile
                or work_record_id <= 0 or session.profile.origin != "https://kmong.com"
                or not session._automation_only or session._input_open.is_set()):
            return "ineligible"
        with session._guard:
            if session.work_id != work_record_id or not session.alive:
                return "ineligible"
            if session._auth_renewal_work is not None and work_record_id <= session._auth_renewal_work:
                return "already_attempted"
            if platform_id not in session._authenticated_platforms:
                return "ineligible"
            session._auth_renewal_work = work_record_id
            return "reserved"

    def is_retained_claim(self, account_id: int, platform_id: int, work_record_id: int | None) -> bool:
        session = self._session_for(account_id, platform_id, work_record_id)
        return session is not None and session._automation_only

    def find(self, account_id: int, session_id: str) -> LoginSession | None:
        """The caller's own live session. Another account's id looks exactly like a missing one."""
        with self._guard:
            sessions = list(self._sessions.values())
        for session in sessions:
            if (secrets.compare_digest(session.session_id.encode(), session_id.encode())
                    and session.account_id == account_id and session.alive and not session._automation_only):
                return session
        return None
