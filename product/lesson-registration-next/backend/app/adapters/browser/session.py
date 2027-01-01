"""Browser launch and per-account contexts for the read-only adapter.

- Default browser: Playwright's Chromium Headless Shell (R01 2026-12-21: smallest footprint, no Chrome extras),
  installed at image build time with `playwright install chromium-headless-shell`, never downloaded at runtime.
  `channel="chrome"` (installed Google Chrome) remains available for local development.
- Network lock: a PAC rule sends every connection whose host is not in the platform profile to a dead proxy,
  so Chrome itself (background services included, not only page requests) can reach allowed hosts only.
- One browser profile per user and platform (FileSystemProfileStore, R01 2026-12-21): the user's own login cookies
  are used and refreshed by the browser; the service never logs in. Only one browser uses a profile at a time.
  Cookies never cross the port. Tests can inject cookies into a throwaway context instead.
"""

import base64
import json
import os
import secrets
import select
import struct
import subprocess
import tempfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import BrowserContext, Playwright, sync_playwright

from app.adapters.profile_store import FileSystemProfileStore, ProfileMissing

CHROME_ARGS = (
    "--disable-background-networking",
    "--disable-component-update",
    "--disable-sync",
    "--no-first-run",
    "--disable-default-apps",
    "--disable-domain-reliability",
    "--disable-client-side-phishing-detection",
    "--metrics-recording-only",
    "--no-default-browser-check",
    "--disable-features=OptimizationHints,MediaRouter,Translate",
)

ContextOpener = Callable[
    [Playwright, int, int, int | None, frozenset[str]], BrowserContext
]
# (pw, account, anchor, work, allowed_hosts)
_DEAD_PROXY = "PROXY 127.0.0.1:9"  # discard port: connections fail locally


def network_lock_args(
    allowed_hosts: frozenset[str], upstream_proxy: str | None = None
) -> list[str]:
    """Chrome args that let the whole browser connect only to `allowed_hosts` (exact host match)."""
    allowed = sorted(h.lower() for h in allowed_hosts if h)
    route = f"PROXY {upstream_proxy}" if upstream_proxy else "DIRECT"
    pac = (
        "function FindProxyForURL(url, host) {"
        f" var allowed = {json.dumps(allowed)};"
        " if (allowed.indexOf('*') >= 0 || allowed.indexOf(host.toLowerCase()) >= 0) { return "
        + json.dumps(route)
        + "; }"
        " return " + json.dumps(_DEAD_PROXY) + "; }"
    )
    encoded = base64.b64encode(pac.encode()).decode()
    return [
        f"--proxy-pac-url=data:application/x-ns-proxy-autoconfig;base64,{encoded}",
        "--proxy-bypass-list=<-loopback>",
    ]  # loopback obeys the PAC rule too


@dataclass(frozen=True)
class BrowserSettings:
    channel: str | None = (
        None  # None = chromium-headless-shell; "chrome" for local development
    )
    executable_path: str | None = None
    headless: bool = True
    virtual_display: bool = False  # isolated, authenticated Xvfb for headed contexts
    block_service_workers: bool = False  # account browser routes must see all page traffic
    navigation_timeout_ms: int = 60_000
    settle_timeout_ms: int = (
        8_000  # how long a page may take to draw what the profile looks for
    )
    locale: str = "ko-KR"
    kmong_auth_renewal: bool = False  # reviewed foreground dev/local transport, default off
    upstream_proxy: str | None = (
        None  # host:port of the deployment's egress proxy, if any (R01)
    )


@contextmanager
def _display_environment(settings: BrowserSettings):
    """One private display per context, no TCP listener, no global DISPLAY or shared X cookie."""
    if not settings.virtual_display:
        yield {}
        return
    if settings.headless or os.name != "posix":
        raise RuntimeError("headed virtual display requires Linux")
    with tempfile.TemporaryDirectory(prefix="chaja-display-") as tmp:
        # Chromium's GUI runtime requires writable per-process config/cache
        # even when its persistent user profile lives on a separate volume.
        # Keep these files inside the private display lifetime, not in HOME.
        private_env = {}
        for key, name in (("HOME", "home"), ("XDG_CONFIG_HOME", "config"),
                          ("XDG_CACHE_HOME", "cache"), ("XDG_DATA_HOME", "data"),
                          ("XDG_STATE_HOME", "state")):
            directory = Path(tmp) / name
            directory.mkdir(mode=0o700)
            private_env[key] = str(directory)
        authority = Path(tmp) / "Xauthority"
        def field(value: bytes) -> bytes:
            return struct.pack(">H", len(value)) + value
        # Xauthority FamilyWild, blank address/display: only this private server
        # receives the unique cookie. File access is scoped to the worker user.
        cookie = secrets.token_bytes(16)
        authority.write_bytes(struct.pack(">H", 65535) + field(b"") + field(b"")
                              + field(b"MIT-MAGIC-COOKIE-1") + field(cookie))
        authority.chmod(0o600)
        read_fd, write_fd = os.pipe()
        proc = None
        try:
            proc = subprocess.Popen(
                ["Xvfb", "-displayfd", str(write_fd), "-screen", "0", "1280x800x24",
                 "-nolisten", "tcp", "-auth", str(authority)],
                pass_fds=(write_fd,), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            os.close(write_fd)
            write_fd = -1
            if not select.select([read_fd], [], [], 10)[0]:
                raise RuntimeError("virtual display startup timeout")
            display = os.read(read_fd, 32).decode("ascii").strip()
            if not display.isdigit() or proc.poll() is not None:
                raise RuntimeError("virtual display startup failed")
            yield {"env": {**os.environ, **private_env, "DISPLAY": ":" + display, "XAUTHORITY": str(authority)}}
        finally:
            os.close(read_fd)
            if write_fd >= 0:
                os.close(write_fd)
            if proc is not None and proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def ephemeral_opener(
    settings: BrowserSettings,
    prepare: Callable[[BrowserContext, int, int], None] | None = None,
) -> ContextOpener:
    """A fresh in-memory context per call (nothing written to disk); `prepare` may add cookies (tests)."""

    def open_context(
        pw: Playwright,
        account_id: int,
        platform_anchor: int,
        work_record_id: int | None,
        allowed_hosts: frozenset[str],
    ) -> BrowserContext:
        display = _display_environment(settings)
        env = display.__enter__()
        browser = None
        try:
            browser = pw.chromium.launch(
                channel=settings.channel,
                executable_path=settings.executable_path,
                headless=settings.headless,
                args=[
                    *CHROME_ARGS,
                    *network_lock_args(allowed_hosts, settings.upstream_proxy),
                ],
                **env,
            )
            context = browser.new_context(locale=settings.locale, accept_downloads=False,
                                          service_workers="block" if settings.block_service_workers else "allow")
            if prepare is not None:
                prepare(context, account_id, platform_anchor)
        except BaseException:
            try:
                if browser is not None:
                    browser.close()
            finally:
                display.__exit__(None, None, None)
            raise

        def close(_):
            try:
                browser.close()
            finally:
                display.__exit__(None, None, None)
        context.on("close", close)
        return context

    open_context.open_existing = open_context
    return open_context


def profile_opener(
    store: FileSystemProfileStore, settings: BrowserSettings
) -> ContextOpener:
    """Open the user's profile for the platform, holding the profile lock until the browser closes.
    A profile created during a work records that work as its generation (creation_task_id)."""

    def launch(
        pw: Playwright,
        account_id: int,
        platform_anchor: int,
        work_record_id: int | None,
        allowed_hosts: frozenset[str],
        existing_only: bool,
    ) -> BrowserContext:
        lock = store.using(account_id, platform_anchor)
        lock.__enter__()
        display = _display_environment(settings)
        display_started = False
        try:
            env = display.__enter__()
            display_started = True
            directory = (
                store.profile_dir_existing(account_id, platform_anchor)
                if existing_only
                else store.profile_dir(
                    account_id, platform_anchor, creation_task_id=work_record_id
                )
            )
            # APIRequest (route.fetch) does not obey Chromium PAC. Keep PAC and
            # explicitly bind the same independently verified egress gateway.
            renewal_proxy = (settings.kmong_auth_renewal and platform_anchor == 0
                             and settings.block_service_workers and settings.upstream_proxy)
            proxy_options = {"proxy": {"server": f"http://{settings.upstream_proxy}",
                                       "bypass": "<-loopback>"}} if renewal_proxy else {}
            context = pw.chromium.launch_persistent_context(
                str(directory),
                channel=settings.channel,
                executable_path=settings.executable_path,
                headless=settings.headless,
                args=[
                    *CHROME_ARGS,
                    *network_lock_args(allowed_hosts, settings.upstream_proxy),
                ],
                locale=settings.locale,
                accept_downloads=False,
                service_workers="block" if settings.block_service_workers else "allow",
                **proxy_options,
                **env,
            )
        except BaseException:
            try:
                if display_started:
                    display.__exit__(None, None, None)
            finally:
                lock.__exit__(None, None, None)
            raise

        def close(_):
            try:
                display.__exit__(None, None, None)
            finally:
                lock.__exit__(None, None, None)
        context.on("close", close)
        # Local provenance only, never a caller-supplied wire field.
        context._chaja_kmong_renewal_proxy = settings.upstream_proxy if renewal_proxy else None
        return context

    def open_context(
        pw: Playwright,
        account_id: int,
        platform_anchor: int,
        work_record_id: int | None,
        allowed_hosts: frozenset[str],
    ) -> BrowserContext:
        return launch(
            pw, account_id, platform_anchor, work_record_id, allowed_hosts, False
        )

    def open_existing(
        pw: Playwright,
        account_id: int,
        platform_anchor: int,
        work_record_id: int | None,
        allowed_hosts: frozenset[str],
    ) -> BrowserContext:
        return launch(
            pw, account_id, platform_anchor, work_record_id, allowed_hosts, True
        )

    open_context.open_existing = open_existing
    return open_context


def settings_from_env(environ) -> BrowserSettings:
    """Browser binary and timeout plus BROWSER_UPSTREAM_PROXY as host:port (no credentials or URL path)."""
    timeout = environ.get("BROWSER_NAVIGATION_TIMEOUT_MS") or "60000"
    if not timeout.isdigit() or int(timeout) <= 0:
        raise ValueError("BROWSER_NAVIGATION_TIMEOUT_MS must be a positive integer")
    proxy = environ.get("BROWSER_UPSTREAM_PROXY") or None
    if proxy:
        try:
            parsed = urlsplit(f"//{proxy}")
            valid_proxy = (
                parsed.hostname is not None
                and parsed.port is not None
                and 1 <= parsed.port <= 65535
                and parsed.username is None
                and parsed.password is None
                and not parsed.path
                and not parsed.query
                and not parsed.fragment
            )
        except ValueError:
            valid_proxy = False
        if not valid_proxy:
            raise ValueError(
                "BROWSER_UPSTREAM_PROXY must be a host and valid port without credentials"
            )
    dev_enabled = environ.get("BROWSER_KMONG_DEV_AUTH_RENEWAL", "false").lower() == "true"
    local_enabled = environ.get("BROWSER_KMONG_LOCAL_AUTH_RENEWAL", "false").lower() == "true"
    enabled = dev_enabled or local_enabled
    if enabled:
        deployment = environ.get("CHAJAYOU_DEPLOYMENT_ENV")
        approved_dev = (dev_enabled and not local_enabled and deployment == "development"
                        and environ.get("DEV_QA_CELL_NAME") == "DevCell01"
                        and environ.get("BROWSER_KMONG_DEV_AUTH_RENEWAL_PROXY_VERIFIED", "false").lower() == "true")
        approved_local = (local_enabled and not dev_enabled and deployment == "local"
                          and environ.get("BROWSER_KMONG_LOCAL_AUTH_RENEWAL_PROXY_VERIFIED", "false").lower() == "true")
        if (not (approved_dev or approved_local) or proxy != "egress-proxy:3128"
                or environ.get("BROWSER_LOGIN_ALLOW_ANY_HOSTS", "false").lower() != "false"):
            raise ValueError("Kmong renewal requires an explicitly opted-in local/DevCell01 environment and independently verified explicit egress proxy")
    render_mode = environ.get("BROWSER_RENDER_MODE", "headless")
    if render_mode not in {"headless", "headed"}:
        raise ValueError("BROWSER_RENDER_MODE must be headless or headed")
    return BrowserSettings(
        headless=render_mode == "headless",
        virtual_display=render_mode == "headed",
        kmong_auth_renewal=enabled,
        channel=environ.get("BROWSER_CHANNEL") or None,
        executable_path=environ.get("BROWSER_EXECUTABLE") or None,
        navigation_timeout_ms=int(timeout),
        upstream_proxy=proxy,
    )


@contextmanager
def browser_context(
    opener: ContextOpener,
    account_id: int,
    platform_anchor: int,
    work_record_id: int | None,
    settings: BrowserSettings,
    allowed_hosts: frozenset[str],
    *,
    existing_only: bool = False,
    cancelled=None,
) -> Iterator[BrowserContext]:
    from contextlib import nullcontext
    admission = getattr(opener, "admission", None)
    slot = admission.slot((account_id, 0), cancelled=cancelled) if admission is not None else nullcontext()
    with slot, sync_playwright() as pw:
        if existing_only:
            open_existing = getattr(opener, "open_existing", None)
            if not callable(open_existing):
                raise ProfileMissing()
            context = open_existing(
                pw, account_id, platform_anchor, work_record_id, allowed_hosts
            )
        else:
            context = opener(
                pw, account_id, platform_anchor, work_record_id, allowed_hosts
            )
        context.set_default_navigation_timeout(settings.navigation_timeout_ms)
        context.set_default_timeout(settings.navigation_timeout_ms)
        try:
            yield context
        finally:
            context.close()
