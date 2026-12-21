"""Browser launch and per-account contexts for the read-only adapter.

- Uses the installed Google Chrome (`channel="chrome"`) or a given executable; no browser download at runtime.
- Network lock: a PAC rule sends every connection whose host is not in the platform profile to a dead proxy,
  so Chrome itself (background services included, not only page requests) can reach allowed hosts only.
- A browser profile lives only for one external work (FileSystemProfileStore.work_dir) and is removed with the
  work; long-term retention stays disabled until the release gate passes. Cookies never cross the port.
  Observations without a work id use a throwaway in-memory context. Tests can inject cookies instead.
"""
import base64
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass

from playwright.sync_api import BrowserContext, Playwright, sync_playwright

from app.adapters.profile_store import FileSystemProfileStore

CHROME_ARGS = (
    "--disable-background-networking", "--disable-component-update", "--disable-sync", "--no-first-run",
    "--disable-default-apps", "--disable-domain-reliability", "--disable-client-side-phishing-detection",
    "--metrics-recording-only", "--no-default-browser-check", "--disable-features=OptimizationHints,MediaRouter,Translate",
)

ContextOpener = Callable[[Playwright, int, int, int | None, frozenset[str]], BrowserContext]
# (pw, account, anchor, work, allowed_hosts)
_DEAD_PROXY = "PROXY 127.0.0.1:9"   # discard port: connections fail locally


def network_lock_args(allowed_hosts: frozenset[str], upstream_proxy: str | None = None) -> list[str]:
    """Chrome args that let the whole browser connect only to `allowed_hosts` (exact host match)."""
    allowed = sorted(h.lower() for h in allowed_hosts if h)
    route = f"PROXY {upstream_proxy}" if upstream_proxy else "DIRECT"
    pac = ("function FindProxyForURL(url, host) {"
           f" var allowed = {json.dumps(allowed)};"
           " if (allowed.indexOf(host.toLowerCase()) >= 0) { return " + json.dumps(route) + "; }"
           " return " + json.dumps(_DEAD_PROXY) + "; }")
    encoded = base64.b64encode(pac.encode()).decode()
    return [f"--proxy-pac-url=data:application/x-ns-proxy-autoconfig;base64,{encoded}",
            "--proxy-bypass-list=<-loopback>"]   # loopback obeys the PAC rule too


@dataclass(frozen=True)
class BrowserSettings:
    channel: str | None = "chrome"
    executable_path: str | None = None
    headless: bool = True
    navigation_timeout_ms: int = 15_000
    locale: str = "ko-KR"
    upstream_proxy: str | None = None          # host:port of the deployment's egress proxy, if any (R01)


def ephemeral_opener(settings: BrowserSettings,
                     prepare: Callable[[BrowserContext, int, int], None] | None = None) -> ContextOpener:
    """A fresh in-memory context per call (nothing written to disk); `prepare` may add cookies (tests)."""
    def open_context(pw: Playwright, account_id: int, platform_anchor: int, work_record_id: int | None,
                     allowed_hosts: frozenset[str]) -> BrowserContext:
        browser = pw.chromium.launch(channel=settings.channel, executable_path=settings.executable_path,
                                     headless=settings.headless,
                                     args=[*CHROME_ARGS, *network_lock_args(allowed_hosts, settings.upstream_proxy)])
        context = browser.new_context(locale=settings.locale, accept_downloads=False)
        context.on("close", lambda _: browser.close())
        if prepare is not None:
            prepare(context, account_id, platform_anchor)
        return context
    return open_context


def work_profile_opener(store: FileSystemProfileStore, settings: BrowserSettings) -> ContextOpener:
    """Within one work, reuse that work's profile directory (e.g. a login done through the viewer for this work).
    Without a work id, fall back to a throwaway in-memory context."""
    throwaway = ephemeral_opener(settings)

    def open_context(pw: Playwright, account_id: int, platform_anchor: int, work_record_id: int | None,
                     allowed_hosts: frozenset[str]) -> BrowserContext:
        if work_record_id is None:
            return throwaway(pw, account_id, platform_anchor, None, allowed_hosts)
        directory = store.work_dir(work_record_id, account_id, platform_anchor)
        return pw.chromium.launch_persistent_context(
            str(directory), channel=settings.channel, executable_path=settings.executable_path,
            headless=settings.headless, args=[*CHROME_ARGS, *network_lock_args(allowed_hosts, settings.upstream_proxy)],
            locale=settings.locale, accept_downloads=False)
    return open_context


@contextmanager
def browser_context(opener: ContextOpener, account_id: int, platform_anchor: int, work_record_id: int | None,
                    settings: BrowserSettings, allowed_hosts: frozenset[str]) -> Iterator[BrowserContext]:
    with sync_playwright() as pw:
        context = opener(pw, account_id, platform_anchor, work_record_id, allowed_hosts)
        context.set_default_navigation_timeout(settings.navigation_timeout_ms)
        context.set_default_timeout(settings.navigation_timeout_ms)
        try:
            yield context
        finally:
            context.close()
