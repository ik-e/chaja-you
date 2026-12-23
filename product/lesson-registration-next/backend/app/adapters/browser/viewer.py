"""Remote login viewer (REMOTE-BROWSER-TRANSPORT-V01): the user logs in to a platform inside the server's browser.

One LoginSession = one work of one account on one platform: a thread that owns Playwright, the user's platform
profile and the page. It sends out screen frames and accepts bounded mouse/keyboard events; there is no way to
pass it a URL, script, CDP command, file or clipboard. The service never fills in or reads what the user types.

- The browser reaches the platform's hosts (and configured login hosts) only: page guard + browser-wide lock.
- Finishing the login is only a hint: D8 decides (`observe_login`), inside this same browser because it holds the
  profile. Once D8 sees a login, user input is closed before automation continues. As soon as a window looks logged
  in, clicks and typing wait for D8, so this screen is for logging in only.
- A phone may ask for a smaller screen (bounded width and height, nothing else); anything outside the bounds gives
  the normal size. The platform page then lays itself out for that width instead of being shrunk to a quarter.
  Many requests end in one change per `min_resize_s`, to the last wanted size. Until it is done, and for places
  outside the current screen, pointer events are dropped: they were aimed at another picture.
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
from datetime import UTC, datetime
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, CDPSession, Page, Route
from playwright.sync_api import Error as PlaywrightError

from app.adapters.browser.profile import ReadProfile
from app.adapters.browser.session import BrowserSettings, ContextOpener, browser_context
from app.ports.external import AccessObservation, Tri, ViewerGrant

logger = logging.getLogger(__name__)

# Single keys the user may press besides plain text. No modifiers, so no browser or clipboard shortcuts.
VIEWER_KEYS = frozenset(
    {
        "Enter",
        "Tab",
        "Escape",
        "Backspace",
        "Delete",
        "Home",
        "End",
        "PageUp",
        "PageDown",
        "ArrowUp",
        "ArrowDown",
        "ArrowLeft",
        "ArrowRight",
    }
)
MAX_TEXT = 200
MAX_WHEEL = 2_000
MIN_WIDTH, MIN_HEIGHT = 320, 240  # smallest screen a client may ask for; the largest is the setting


class InvalidInput(ValueError):
    """The event is outside the allowed input format. The offending value is never repeated in the message."""


class ViewerUnavailable(Exception):
    """The session could not be started or did not stop in time."""


@dataclass(frozen=True)
class ViewerSettings:
    base_url: str  # same-origin https address of the service, e.g. "https://app.example"
    width: int = 1280
    height: int = 800
    jpeg_quality: int = 60
    max_sessions: int = 4  # one browser each; the deployment limit is still to be measured
    max_pending_input: int = 256
    max_windows: int = 5  # login popups; a page cannot open browser windows without limit
    start_timeout_s: float = 30.0
    stop_timeout_s: float = 10.0
    recheck_s: float = 5.0  # D8 without a page change; a change is checked after min_recheck_s
    min_recheck_s: float = 1.0
    min_resize_s: float = 0.5  # requests in between are merged into the last one
    login_hosts: Mapping[int, frozenset[str]] = field(
        default_factory=dict
    )  # platform_id -> e.g. a social login host

    def __post_init__(self) -> None:
        parts = urlsplit(self.base_url)
        if (
            parts.scheme != "https"
            or not parts.hostname
            or parts.path
            or parts.query
            or parts.fragment
            or parts.username
        ):
            raise ValueError("viewer base_url must be https://host[:port]")


def parse_input(event: object, width: int, height: int) -> tuple:
    """Validate one user event into an internal command. Anything unknown is refused."""
    if not isinstance(event, dict):
        raise InvalidInput("event")
    kind = event.get("t")

    def number(name: str, low: int, high: int) -> float:
        value = event.get(name)
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not low <= value <= high
        ):
            raise InvalidInput(name)
        return float(value)

    if (
        kind == "mouse"
        and set(event) == {"t", "a", "x", "y"}
        and event["a"] in ("move", "down", "up")
    ):
        return "mouse", event["a"], number("x", 0, width), number("y", 0, height)
    if kind == "wheel" and set(event) == {"t", "x", "y", "dy"}:
        return (
            "wheel",
            number("x", 0, width),
            number("y", 0, height),
            number("dy", -MAX_WHEEL, MAX_WHEEL),
        )
    if kind == "size" and set(event) == {"t", "w", "h"}:
        w, h = number("w", 0, 100_000), number("h", 0, 100_000)
        if MIN_WIDTH <= w <= width and MIN_HEIGHT <= h <= height:
            return "size", int(w), int(h)
        return "size", width, height
    if kind == "text" and set(event) == {"t", "v"}:
        value = event["v"]
        if isinstance(value, str) and 0 < len(value) <= MAX_TEXT and value.isprintable():
            return "text", value
        raise InvalidInput("text")
    if kind == "key" and set(event) == {"t", "k"}:
        if isinstance(event["k"], str) and event["k"] in VIEWER_KEYS:
            return "key", event["k"]
        raise InvalidInput("key")
    raise InvalidInput("event")


def _install_host_guard(context: BrowserContext, allowed_hosts: frozenset[str]) -> None:
    """Platform and login hosts only. Unlike the read-only guard, POST passes: a login form needs it."""

    def guard(route: Route) -> None:
        url = route.request.url
        if url.startswith(("data:", "blob:")) or urlsplit(url).hostname in allowed_hosts:
            route.continue_()
        else:
            route.abort("blockedbyclient")

    context.route("**/*", guard)


class LoginSession:
    def __init__(
        self,
        account_id: int,
        work_id: int,
        profile: ReadProfile,
        expires_at: datetime,
        opener: ContextOpener,
        browser: BrowserSettings,
        settings: ViewerSettings,
    ) -> None:
        self.account_id, self.work_id, self.profile, self.expires_at = (
            account_id,
            work_id,
            profile,
            expires_at,
        )
        self.session_id = secrets.token_urlsafe(32)
        self._opener, self._browser, self._settings = opener, browser, settings
        self._deadline = time.monotonic() + (expires_at - datetime.now(UTC)).total_seconds()
        self._hosts = profile.allowed_hosts | settings.login_hosts.get(
            profile.platform_id, frozenset()
        )
        self._input: queue.Queue[tuple[Callable, tuple]] = queue.Queue(settings.max_pending_input)
        self._held: tuple[Callable, Page] | None = (
            None  # connection and window of a mouse button that is down
        )
        self._probes: queue.Queue[tuple[Callable[[Page], AccessObservation], Future]] = (
            queue.Queue()
        )
        self._stop, self._input_open = threading.Event(), threading.Event()
        self._ready: Future[None] = Future()
        self._pages: list[Page] = []
        self._size = (settings.width, settings.height)
        self._casts: dict[Page, CDPSession] = {}
        self._wanted: tuple[tuple[int, int], Callable] | None = None  # size and who asked for it
        self._resized = float("-inf")
        self._probing = False
        self._changed, self._last_probe, self._last_seen = True, 0.0, None
        self._judged = False  # D8 saw the current logged-in look and said "not finished"
        self._guard = threading.Lock()
        self._token: str | None = None
        self._listener: Callable[[bytes | None], None] | None = None
        self._frame: bytes | None = None
        self._thread = threading.Thread(
            target=self._run, name=f"login-viewer-{work_id}", daemon=True
        )

    # ------------------------------------------------------------ called from other threads
    def start(self) -> None:
        self._thread.start()
        try:
            self._ready.result(self._settings.start_timeout_s)
        except Exception as exc:
            self.stop(wait=False)
            raise ViewerUnavailable(type(exc).__name__) from None
        if not self.alive:  # revoked meanwhile: no grant for a closed screen
            raise ViewerUnavailable("ended")

    @property
    def alive(self) -> bool:
        return (
            self._thread.is_alive()
            and not self._stop.is_set()
            and time.monotonic() < self._deadline
        )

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
            if (
                not self.alive
                or self._token is None
                or not secrets.compare_digest(self._token.encode(), token.encode())
            ):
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

    # ------------------------------------------------------------ browser thread
    def _run(self) -> None:
        try:
            with browser_context(
                self._opener,
                self.account_id,
                self.profile.anchor,
                self.work_id,
                self._browser,
                self._hosts,
            ) as context:
                _install_host_guard(context, self._hosts)
                context.on("page", self._adopt)
                page = context.new_page()
                page.goto(self.profile.login_start, wait_until="domcontentloaded")
                self._input_open.set()
                self._ready.set_result(None)
                while not self._stop.is_set() and time.monotonic() < self._deadline:
                    self._step(context)
        except Exception as exc:  # type only: messages may contain page content
            logger.warning("login viewer ended (%s)", type(exc).__name__)
            if not self._ready.done():
                self._ready.set_exception(ViewerUnavailable(type(exc).__name__))
        finally:
            self._input_open.clear()
            self._stop.set()
            with self._guard:
                listener, self._listener, self._frame, self._token = (
                    self._listener,
                    None,
                    None,
                    None,
                )
            if listener is not None:
                listener(None)
            while not self._probes.empty():
                self._probes.get_nowait()[1].set_result(None)

    def _adopt(self, page: Page) -> None:
        """Show the newest window (a login popup) and return to the previous one when it closes."""
        if self._probing:
            return
        try:
            if len(self._pages) >= self._settings.max_windows:
                page.close()
                return
            page.on("filechooser", lambda _: None)  # intercepted and ignored: no file transfer
            page.on("framenavigated", lambda frame: self._navigated(page, frame))
            page.on("close", self._dropped)
            self._pages.append(page)
            self._cast(page)
        except PlaywrightError:  # the window is already gone again
            self._dropped(page)

    def _navigated(self, page: Page, frame) -> None:
        if frame == page.main_frame:
            self._changed = True

    def _dropped(self, page: Page) -> None:
        if page in self._pages:
            self._pages.remove(page)
        self._casts.pop(page, None)
        self._changed = True

    def _cast(self, page: Page) -> None:
        cdp = page.context.new_cdp_session(page)

        def frame(event: dict) -> None:
            cdp.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})
            if self._pages and self._pages[-1] is page:
                self._publish(base64.b64decode(event["data"]))

        cdp.on("Page.screencastFrame", frame)
        self._casts[page] = cdp
        self._fit(page)

    def _fit(self, page: Page) -> None:
        """Lay the page out for the current size and (re)start its frames in that shape."""
        (width, height), cdp = self._size, self._casts[page]
        page.set_viewport_size({"width": width, "height": height})
        cdp.send("Page.stopScreencast")
        cdp.send(
            "Page.startScreencast",
            {
                "format": "jpeg",
                "quality": self._settings.jpeg_quality,
                "maxWidth": width,
                "maxHeight": height,
            },
        )

    def _resize(self) -> None:
        if self._wanted is None or time.monotonic() - self._resized < self._settings.min_resize_s:
            return
        (size, sender), self._wanted = self._wanted, None
        if size == self._size or not self._input_open.is_set() or not self._is_current(sender):
            return
        self._release()  # the place under a held button moves away
        self._size, self._resized = size, time.monotonic()
        for page in list(self._casts):
            try:
                self._fit(page)
            except PlaywrightError:
                pass  # that window closed meanwhile

    def _publish(self, frame: bytes) -> None:
        with self._guard:
            self._frame, listener = frame, self._listener
        if listener is not None:
            listener(frame)

    def _step(self, context: BrowserContext) -> None:
        if not self._pages:  # the user closed every window: start over
            context.new_page().goto(self.profile.login_start, wait_until="domcontentloaded")
        while not self._probes.empty():
            read, future = self._probes.get_nowait()
            try:
                future.set_result(self._probe(context, read))
            except PlaywrightError:
                future.set_result(self._waiting())
        page = self._pages[-1] if self._pages else None
        self._let_go()
        self._resize()
        try:
            sender, command = self._input.get_nowait()
        except queue.Empty:
            if page is not None:
                try:
                    page.wait_for_timeout(20)  # lets Playwright deliver frames and page events
                except PlaywrightError:
                    pass  # the window closed meanwhile
            return
        if page is None or not self._input_open.is_set() or not self._is_current(sender):
            return
        if command[0] == "size":
            self._wanted = (command[1:], sender)
            return
        if command[0] in ("mouse", "wheel") and not self._on_screen(command):
            if command[:2] == ("mouse", "up"):
                self._release()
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
        if self._held is not None and not self._is_current(self._held[0]):
            self._release()

    def _on_screen(self, command: tuple) -> bool:
        x, y = command[-2:] if command[0] == "mouse" else command[1:3]
        return self._wanted is None and x <= self._size[0] and y <= self._size[1]

    def _release(self) -> None:
        if self._held is None:
            return
        (_, page), self._held = self._held, None
        try:
            page.mouse.move(0, 0)
            page.mouse.up()
        except PlaywrightError:
            pass  # the window closed meanwhile

    def _looks_logged_in(self) -> bool:
        """A window looks logged in and D8 has not judged that yet: clicks and typing wait for its answer.
        If D8 says the login is not finished (e.g. one more step), they work again until something changes."""
        if self._judged and not self._changed:
            return False
        if (
            any(p.query_selector(self.profile.login_form_selector) is not None for p in self._pages)
            or self.profile.logged_in_selector is None
            or not any(
                p.query_selector(self.profile.logged_in_selector) is not None for p in self._pages
            )
        ):
            return False
        self._changed, self._judged = True, False  # ask D8 soon, also when no navigation happened
        return True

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
        else:
            page.keyboard.press(command[1])

    def _waiting(self) -> AccessObservation:
        return AccessObservation(
            Tri.YES, Tri.YES, Tri.UNKNOWN, Tri.UNKNOWN, datetime.now(UTC), "login_required"
        )

    def _probe(
        self, context: BrowserContext, read: Callable[[Page], AccessObservation]
    ) -> AccessObservation:
        """Ask the platform only when something changed: R03 polls every second, the platform must not see that.
        Only a finished login ends the wait; anything unclear means the user is still logging in."""
        if self._last_seen is not None:
            return self._last_seen
        if any(p.query_selector(self.profile.login_form_selector) is not None for p in self._pages):
            return self._waiting()
        since = time.monotonic() - self._last_probe
        if since < (self._settings.min_recheck_s if self._changed else self._settings.recheck_s):
            return self._waiting()
        self._probing, self._changed, self._last_probe = True, False, time.monotonic()
        try:
            page = context.new_page()
            try:
                seen = read(page)
            finally:
                page.close()
        finally:
            self._probing = False
        if seen.login_required is not Tri.NO:
            self._judged = True
            return self._waiting()
        self._input_open.clear()  # the user's turn is over before automation continues
        while not self._input.empty():
            self._input.get_nowait()
        self._last_seen = seen
        return seen


class PlaywrightRemoteViewer:
    """RemoteViewer port plus what the transport (viewer_http) and the D8 adapter need."""

    def __init__(
        self,
        profiles: Mapping[int, ReadProfile],
        opener: ContextOpener,
        settings: ViewerSettings,
        browser: BrowserSettings = BrowserSettings(),
    ) -> None:
        self._profiles, self._opener, self.settings = profiles, opener, settings
        self._browser = browser
        self._guard = threading.Lock()
        self._sessions: dict[tuple[int, int], LoginSession] = {}

    # ------------------------------------------------------------ RemoteViewer
    def open(
        self,
        account_id: int,
        work_record_id: int,
        platform_id: int,
        target_url: str,
        expires_at: datetime,
    ) -> ViewerGrant:
        profile = self._profiles.get(platform_id)
        if profile is None or not profile.owns_url(target_url):
            raise ViewerUnavailable("platform_not_supported")
        if expires_at.utcoffset() is None or expires_at <= datetime.now(UTC):
            raise ViewerUnavailable("expired")
        self.revoke(account_id, work_record_id)
        session = LoginSession(
            account_id,
            work_record_id,
            profile,
            expires_at,
            self._opener,
            self._browser,
            self.settings,
        )
        with self._guard:
            self._sessions = {k: s for k, s in self._sessions.items() if not s.finished}
            if (
                account_id,
                work_record_id,
            ) in self._sessions:  # opened at the same moment by another caller
                raise ViewerUnavailable("already_open")
            if len(self._sessions) >= self.settings.max_sessions:
                raise ViewerUnavailable("no_capacity")
            self._sessions[account_id, work_record_id] = session
        try:
            session.start()
        except BaseException:
            session.close_soon()
            with self._guard:  # a browser that is still coming up stays on the books
                if session.finished and self._sessions.get((account_id, work_record_id)) is session:
                    del self._sessions[account_id, work_record_id]
            raise
        return ViewerGrant(
            f"{self.settings.base_url}/viewer/{session.session_id}",
            platform_id,
            target_url,
            expires_at,
        )

    def revoke(self, account_id: int, work_record_id: int | None = None) -> None:
        with self._guard:
            chosen = [
                (key, s)
                for key, s in self._sessions.items()
                if key[0] == account_id and work_record_id in (None, key[1])
            ]
        for _, session in chosen:  # cut every one first, then wait for each
            session.stop(wait=False)
        failed = False
        for key, session in chosen:
            try:
                session.stop()
            except ViewerUnavailable:
                failed = True
                continue
            with self._guard:
                if self._sessions.get(key) is session:
                    del self._sessions[key]
        if failed:
            raise ViewerUnavailable("browser did not close in time")

    # ------------------------------------------------------------ D8 and transport
    def observe_login(
        self,
        account_id: int,
        platform_id: int,
        work_record_id: int | None,
        read: Callable[[Page], AccessObservation],
    ) -> AccessObservation | None:
        with self._guard:
            session = (
                self._sessions.get((account_id, work_record_id))
                if work_record_id is not None
                else None
            )
        if session is None or session.profile.platform_id != platform_id:
            return None
        seen = session.observe(read)
        if (
            seen is None
        ):  # over but not revoked yet (crash, expiry): end the wait, do not start other browsers
            unknown = Tri.UNKNOWN
            return AccessObservation(
                unknown, unknown, unknown, unknown, datetime.now(UTC), "login_state_unclear"
            )
        return seen

    def find(self, account_id: int, session_id: str) -> LoginSession | None:
        """The caller's own live session. Another account's id looks exactly like a missing one."""
        with self._guard:
            sessions = list(self._sessions.values())
        for session in sessions:
            if (
                secrets.compare_digest(session.session_id.encode(), session_id.encode())
                and session.account_id == account_id
                and session.alive
            ):
                return session
        return None
