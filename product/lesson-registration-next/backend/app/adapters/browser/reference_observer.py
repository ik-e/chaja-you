"""S01 passive Reference inspection in a new, anonymous, read-only context.

Only code-reviewed public page URLs may be opened. Selector observations are
structural evidence, never evidence that an interaction or external write works.
Conditional/pattern locators and authenticated/dynamic pages stay unobserved.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urlsplit

from app.adapters.browser.reference_profile import to_selector
from app.services.operations.digest import canonical_digest
from app.services.operations.safety import is_safe_business_url
from app.services.reference.service import ReferenceSnapshot


@dataclass(frozen=True)
class ItemFact:
    item_ref: str
    evidence_ref: str
    match: str  # unique | missing | multiple | unobserved
    visible: bool | None = None
    enabled: bool | None = None
    control_type: str | None = None


@dataclass(frozen=True)
class PageFact:
    page_ref: str
    status: str  # observed | unobserved | unknown
    items: tuple[ItemFact, ...] = ()


@dataclass(frozen=True)
class ReferenceInspection:
    platform_id: int
    version: int
    digest: str
    observed_at: datetime
    pages: tuple[PageFact, ...]
    # Passive inspection does not cover interaction/effect semantics (P4).
    status: str = "partial"


_CONTROL_TYPES = frozenset(
    {"input", "textarea", "select", "button", "a", "div", "span", "form", "label"}
)


def inspect_reference(
    browser,
    base: ReferenceSnapshot,
    approved_public_urls: frozenset[str],
    *,
    approved_asset_urls: frozenset[str] = frozenset(),
    max_pages: int = 16,
    max_items_per_page: int = 128,
    timeout_ms: int = 10000,
    network_metrics=None,
) -> ReferenceInspection:
    if (
        not 1 <= max_pages <= 32
        or not 1 <= max_items_per_page <= 256
        or not 1 <= timeout_ms <= 30000
        or base.digest != canonical_digest(base.reference)
        or base.version != base.reference.get("version")
    ):
        raise ValueError("invalid pinned Reference observation scope")
    home = urlsplit(base.homepage_url or "")
    pages = base.reference.get("pages", [])
    if not isinstance(pages, list) or len({p["page_url"] for p in pages}) != len(pages):
        raise ValueError("ambiguous page identity")
    allowed = {
        p["page_url"]
        for p in pages
        if p["page_url"] in approved_public_urls
        and is_safe_business_url(p["page_url"])
        and "{" not in p["page_url"]
        and "}" not in p["page_url"]
        and (urlsplit(p["page_url"]).scheme, urlsplit(p["page_url"]).netloc)
        == (home.scheme, home.netloc)
    }
    results = []
    opened = 0
    # No user profile, cookies, storage state, Downloads or service workers.
    context = browser.new_context(service_workers="block", accept_downloads=False)
    try:

        def guard(route):
            req = route.request
            if network_metrics is not None:
                network_metrics.request(req, "reference")
            parts = urlsplit(req.url)
            same = (parts.scheme, parts.netloc) == (home.scheme, home.netloc)
            # Only exact pinned documents and explicitly reviewed same-origin assets.
            # Fetch/XHR, WebSocket and cross-origin subframes are NOT admitted.
            if (
                req.method in {"GET", "HEAD"}
                and same
                and (
                    req.resource_type == "document"
                    and req.url in allowed
                    or req.url in approved_asset_urls
                    and req.resource_type in {"stylesheet", "script", "image", "font"}
                )
            ):
                # Do not let a redirect bypass the exact network scope.
                try:
                    upstream = route.fetch(max_redirects=0, timeout=timeout_ms)
                except Exception:
                    if network_metrics is not None:
                        network_metrics.failure(req, "other", "reference")
                    raise
                if network_metrics is not None:
                    network_metrics.response(req, upstream.status, "reference")
                if 300 <= upstream.status < 400:
                    route.abort("blockedbyclient")
                else:
                    route.fulfill(response=upstream)
            else:
                if network_metrics is not None:
                    network_metrics.failure(req, "net::ERR_BLOCKED_BY_CLIENT", "reference")
                route.abort("blockedbyclient")

        context.route("**/*", guard)
        # route_web_socket is necessary: normal HTTP routing does not govern WS.
        if not hasattr(context, "route_web_socket"):
            raise RuntimeError("WebSocket blocking unavailable")
        context.route_web_socket("**/*", lambda ws: ws.close())
        for spec in pages:
            url = spec["page_url"]
            pref = "page:" + canonical_digest([base.digest, url])[:24]
            if (
                url not in allowed
                or opened >= max_pages
                or len(spec.get("items", [])) > max_items_per_page
            ):
                results.append(PageFact(pref, "unobserved"))
                continue
            opened += 1
            page = context.new_page()
            try:
                response = page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                if response is None or response.status != 200 or page.url != url:
                    results.append(PageFact(pref, "unknown"))
                    continue
                facts = []
                for i, item in enumerate(spec["items"]):
                    ref = "item:" + canonical_digest([pref, i, item.get("locator")])[:24]
                    fixed = item.get("locator", {}).get("fixed")
                    values = {"match": "unobserved"}
                    # Conditional locators cannot be evaluated as absence before the condition.
                    if (
                        isinstance(fixed, str)
                        and not item.get("condition")
                        and not item.get("conditions")
                        and not item.get("requires")
                    ):
                        try:
                            loc = page.locator(to_selector(fixed))
                            count = loc.count()
                            values = {
                                "match": "missing"
                                if count == 0
                                else "multiple"
                                if count > 1
                                else "unique"
                            }
                            if count == 1:
                                control = loc.evaluate("n => n.tagName.toLowerCase()")
                                values.update(
                                    visible=loc.is_visible(),
                                    enabled=loc.is_enabled(),
                                    control_type=control if control in _CONTROL_TYPES else None,
                                )
                        except Exception:
                            values = {"match": "unobserved"}
                    evidence = "ev:" + canonical_digest([ref, values])[:24]
                    facts.append(ItemFact(ref, evidence, **values))
                results.append(PageFact(pref, "observed", tuple(facts)))
            except Exception:
                results.append(PageFact(pref, "unknown"))
            finally:
                page.close()
    finally:
        context.close()
    return ReferenceInspection(
        base.platform_id, base.version, base.digest, datetime.now(UTC), tuple(results)
    )
