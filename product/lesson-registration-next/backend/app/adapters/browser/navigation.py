"""Classify observed navigation failures before interpreting form structure."""


def page_access_failure(status: int | None, *, exact_page: bool = True) -> str | None:
    """Return a safe diagnostic; a valid form navigation requires HTTP 200 and the pinned page."""
    if status == 401:
        return "auth_required"
    if status in (403, 429):
        return "access_unavailable"
    if status is None or status >= 500:
        return "platform_unreachable"
    if status != 200 or not exact_page:
        return "page_unavailable"
    return None
