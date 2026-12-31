"""Build the read adapter's ReadProfile from the stored Reference (`platforms.reference`).

The Reference is the only source of locations. The roles (platform_seed/read_roles.json) just say which of its
locators is the login form, the logged-in mark, the title and so on. A role whose page or locator is not in the
given Reference raises ReferenceMismatch, so a changed Reference can never be read with old locations.

The list of the user's own listings is recorded for Kmong only. The other profiles answer list observations with
UNKNOWN instead of reading a public board as if it were theirs.
"""
import logging
from collections.abc import Iterable, Mapping
from urllib.parse import urlsplit

from app.adapters.browser.profile import ReadProfile
from app.ports.types import JsonObject, PlatformRow

logger = logging.getLogger(__name__)
_ENGINES = ("css", "xpath", "text", "role")


class ReferenceMismatch(ValueError):
    """The Reference does not contain what the read adapter needs. The message names the role only."""


def to_selector(locator: str) -> str:
    """Reference locator -> Playwright selector. `dialog=` is a browser dialog, not an element."""
    kind, _, value = locator.partition("=")
    if kind in _ENGINES and value:
        return locator
    if kind == "placeholder" and value:
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'css=[placeholder="{escaped}"]'
    raise ReferenceMismatch(f"locator kind '{kind}' cannot be queried")


def _index(reference: JsonObject) -> set[tuple[str, str]]:
    return {(page["page_url"], item["locator"].get("fixed", ""))
            for page in reference["pages"] for item in page["items"]}


def read_profile(platform_id: int, homepage_url: str, reference: JsonObject, roles: Mapping[str, object]) -> ReadProfile:
    known, pages = _index(reference), {page["page_url"] for page in reference["pages"]}
    if homepage_url == "https://www.mule.co.kr":
        from app.adapters.browser.mule_form import pinned_v9_observation
        if pinned_v9_observation(reference):
            roles = dict(roles)
            roles["login_form"] = [homepage_url + "/", "css=ul.header-icon li.l-login"]

    def locate(role: str, where: object) -> str:
        if not isinstance(where, list) or len(where) != 2 or tuple(where) not in known:
            raise ReferenceMismatch(f"role '{role}' is not in this Reference")
        return to_selector(where[1])

    def inside(role: str, item: str, where: object) -> str:
        """Locators of one row are stored in full; the adapter needs the part below the row."""
        full = locate(role, where)
        if not full.startswith(item + " "):
            raise ReferenceMismatch(f"role '{role}' is not inside the list row")
        return "css=" + full[len(item) + 1:]

    for role in ("account_url", "gone_url", "login_url"):
        if roles.get(role) is not None and roles[role] not in pages:
            raise ReferenceMismatch(f"role '{role}' is not in this Reference")
    if locate("login_form", roles.get("login_form")) != to_selector((reference.get("session_policy") or {}).get("auth_check") or ""):
        raise ReferenceMismatch("role 'login_form' differs from session_policy.auth_check")
    listing, own = roles.get("list"), {}
    if listing:
        if not {listing["url"], listing["item_url"]} <= pages:
            raise ReferenceMismatch("role 'list' is not in this Reference")
        item = locate("list item", listing["item"])
        own = {"list_path": listing["url"], "list_item_selector": item, "item_url_template": listing["item_url"],
               "item_title_selector": inside("list title", item, listing["title"]),
               "item_number_selector": inside("list number", item, listing["number"]),
               "list_total_selector": locate("list total", listing["total"]),
               "list_status_selectors": {"registration_status": inside("list status", item, listing["registration_status"])}}
    parts = urlsplit(homepage_url)
    account_path = roles["account_url"]
    login_path = roles.get("login_url")
    if homepage_url == "https://www.mule.co.kr":
        from app.adapters.browser.mule_form import pinned_owner_qa_observation
        if pinned_owner_qa_observation(reference):
            # User-facing initial entry uses the recorded homepage, not a board/request shortcut.
            home = homepage_url + "/"
            if home not in pages:
                raise ReferenceMismatch("Mule homepage is missing from owned reference")
            account_path = home
            login_path = home
    return ReadProfile(
        platform_id=platform_id, origin=f"{parts.scheme}://{parts.netloc}", account_path=account_path,
        login_form_selector=locate("login_form", roles["login_form"]),
        logged_in_selector=locate("logged_in", roles["logged_in"]) if roles.get("logged_in") else None,
        account_handle_attr=roles.get("account_mark"), login_path=login_path,
        update_readback=dict(roles.get("update_readback", {})),
        detail_fields={field: locate(field, where) for field, where in roles.get("detail", {}).items()},
        gone_url=roles.get("gone_url"), extra_hosts=tuple(roles.get("extra_hosts", ())),
        login_hosts=tuple(roles.get("login_hosts", ())), **own)


def read_profiles(rows: Iterable[PlatformRow], roles: Mapping[str, Mapping[str, object]]) -> dict[int, ReadProfile]:
    """Profiles for `PlaywrightReadAdapter` and the viewer from `platforms.list_all()`: public platform id (lowest row
    id of the address) -> profile of the newest Reference. A platform without Reference, without roles or with a
    Reference that no longer fits is left out, so it answers "platform_not_supported". Build again after a change."""
    groups: dict[str, list[PlatformRow]] = {}
    for row in rows:
        groups.setdefault(row.homepage_url, []).append(row)
    profiles = {}
    for url, members in groups.items():
        versions = [row for row in members if row.reference is not None]
        if not versions or url not in roles:
            continue
        platform_id = min(row.id for row in members)
        try:
            profiles[platform_id] = read_profile(platform_id, url, max(versions, key=lambda r: r.reference["version"]).reference,
                                                 roles[url])
        except ReferenceMismatch as exc:
            logger.warning("platform %d cannot be read with its current Reference: %s", platform_id, exc)
    return profiles
