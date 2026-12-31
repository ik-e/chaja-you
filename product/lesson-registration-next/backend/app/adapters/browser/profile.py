"""Per-platform read rules for the browser adapter (where to look, not what to do).

A ReadProfile says which pages to open and which elements hold the values R03 asks for. It is data, so real
platforms can be described later from the platform reference without changing adapter code. Every selector is
read-only: the adapter never clicks, types or submits based on a profile.
"""
from dataclasses import dataclass, field
from urllib.parse import urljoin, urlsplit

STATUS_FIELDS = ("registration_status", "exposure_status", "review", "student_requests")


@dataclass(frozen=True)
class ReadProfile:
    platform_id: int
    origin: str                                   # e.g. "https://kmong.com"; only this host is reachable
    account_path: str                             # page that shows who is logged in
    logged_in_selector: str | None                # present only when logged in; None = not recorded, stays unclear
    login_form_selector: str                      # present only while logged out
    list_path: str | None = None                  # "my listings" page; None = own listings cannot be read yet
    list_item_selector: str = ""
    item_link_selector: str = ""                  # inside an item; its href is the listing URL
    item_title_selector: str = ""                 # inside an item
    item_number_selector: str | None = None       # inside an item without a link: its number ("#123") ...
    item_url_template: str | None = None          # ... and the address it belongs to, with one {variable}
    list_total_selector: str | None = None        # the site's own count of the listings ("전체3")
    detail_fields: dict[str, str] = field(default_factory=dict)      # field_id -> selector on the detail page
    status_selectors: dict[str, str] = field(default_factory=dict)   # STATUS_FIELDS key -> selector (item or detail)
    list_status_selectors: dict[str, str] | None = None              # inside a list item, where it differs from above
    account_handle_attr: str | None = None        # attribute of logged_in_selector holding the platform handle
    forbidden_selector: str | None = None         # present when the account may not use the feature
    owner_selector: str | None = None             # on a detail page: element whose handle attr names the owner
    extra_hosts: tuple[str, ...] = ()             # e.g. a CDN for page assets (GET only)
    login_path: str | None = None                 # where the remote login screen starts; None = account_path
    gone_url: str | None = None                   # a removed listing sends the browser here (with HTTP 200)
    anchor_id: int | None = None                  # stable platform anchor for profiles; defaults to platform_id

    update_readback: dict[str, list[str]] = field(default_factory=dict)
    login_hosts: tuple[str, ...] = ()             # interactive authentication only

    def __post_init__(self) -> None:
        parts = urlsplit(self.origin)
        if parts.scheme not in ("http", "https") or not parts.hostname or parts.path not in ("", "/"):
            raise ValueError("origin must be scheme://host[:port]")
        by_number = bool(self.item_number_selector and self.item_url_template)
        if self.list_path is not None and not (self.list_item_selector and self.item_title_selector
                                               and (self.item_link_selector or by_number)):
            raise ValueError("list_path needs the item, title and link (or number and address) selectors")
        unknown = set(self.status_selectors) - set(STATUS_FIELDS)
        if unknown:
            raise ValueError(f"unknown status fields: {sorted(unknown)}")

    @property
    def anchor(self) -> int:
        return self.platform_id if self.anchor_id is None else self.anchor_id

    @property
    def allowed_hosts(self) -> frozenset[str]:
        return frozenset({urlsplit(self.origin).hostname, *self.extra_hosts})

    @property
    def login_start(self) -> str:
        return self.url(self.login_path or self.account_path)

    def url(self, path: str) -> str:
        return urljoin(self.origin, path)

    def owns_url(self, url: str) -> bool:
        if self.origin == "https://soomgo.com":
            from app.adapters.browser.soomgo_quote import quote_bookmark_id
            if quote_bookmark_id(url) is not None:
                # Identity only. Soomgo quote reader/writer navigates native UI.
                return True
        parts = urlsplit(url)
        return parts.scheme in ("http", "https") and parts.hostname == urlsplit(self.origin).hostname
