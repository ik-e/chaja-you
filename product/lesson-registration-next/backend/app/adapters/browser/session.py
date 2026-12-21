"""Browser launch and per-account contexts for the read-only adapter.

- Uses the installed Google Chrome (`channel="chrome"`) or a given executable; no browser download at runtime.
- Background networking is disabled so the browser only talks to the pages the adapter opens.
- Each (account, platform) gets its own persistent profile directory; cookies stay inside it and never cross the
  port. Tests can pass a context factory that injects cookies instead.
"""
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from playwright.sync_api import Browser, BrowserContext, Playwright, sync_playwright

CHROME_ARGS = (
    "--disable-background-networking", "--disable-component-update", "--disable-sync", "--no-first-run",
    "--disable-default-apps", "--disable-domain-reliability", "--disable-client-side-phishing-detection",
    "--metrics-recording-only", "--no-default-browser-check", "--disable-features=OptimizationHints,MediaRouter,Translate",
)

ContextOpener = Callable[[Playwright, int, int], BrowserContext]


@dataclass(frozen=True)
class BrowserSettings:
    profiles_root: Path | None = None          # persistent per-account profiles; required for real use
    channel: str | None = "chrome"
    executable_path: str | None = None
    headless: bool = True
    navigation_timeout_ms: int = 15_000
    locale: str = "ko-KR"


def persistent_opener(settings: BrowserSettings) -> ContextOpener:
    if settings.profiles_root is None:
        raise ValueError("profiles_root is required for persistent profiles")

    def open_context(pw: Playwright, account_id: int, platform_id: int) -> BrowserContext:
        directory = settings.profiles_root / f"a{int(account_id)}-p{int(platform_id)}"
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        return pw.chromium.launch_persistent_context(
            str(directory), channel=settings.channel, executable_path=settings.executable_path,
            headless=settings.headless, args=list(CHROME_ARGS), locale=settings.locale, accept_downloads=False)
    return open_context


def ephemeral_opener(settings: BrowserSettings,
                     prepare: Callable[[BrowserContext, int, int], None] | None = None) -> ContextOpener:
    """A fresh context per call; `prepare` may add cookies (tests, or a session restored by ProfileStore)."""
    browsers: dict[int, Browser] = {}

    def open_context(pw: Playwright, account_id: int, platform_id: int) -> BrowserContext:
        browser = pw.chromium.launch(channel=settings.channel, executable_path=settings.executable_path,
                                     headless=settings.headless, args=list(CHROME_ARGS))
        browsers[id(browser)] = browser
        context = browser.new_context(locale=settings.locale, accept_downloads=False)
        context.on("close", lambda _: browser.close())
        if prepare is not None:
            prepare(context, account_id, platform_id)
        return context
    return open_context


@contextmanager
def browser_context(opener: ContextOpener, account_id: int, platform_id: int,
                    settings: BrowserSettings) -> Iterator[BrowserContext]:
    with sync_playwright() as pw:
        context = opener(pw, account_id, platform_id)
        context.set_default_navigation_timeout(settings.navigation_timeout_ms)
        context.set_default_timeout(settings.navigation_timeout_ms)
        try:
            yield context
        finally:
            context.close()
