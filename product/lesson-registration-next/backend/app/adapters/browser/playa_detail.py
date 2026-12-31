"""Read-only ownership evidence for a linked HipHopPlaya advertisement post."""
from app.adapters.browser.board import PLAYA, _id, _validate_owner_link
from app.adapters.browser.write_plan import WritePlanRejected
from app.ports.types import Purpose
from playwright.sync_api import Error as PlaywrightError
from app.services.lesson.playa_observation import CHOICES


def public_playa_category(page, fallback):
    """The owned post may present its current category in the native menu."""
    # In the actual closed menu the selected option is hidden, while the
    # visible category-change control has the exact accessible current label.
    visible_current=[]
    for value in CHOICES:
        control=page.get_by_role('button',name=f'카테고리 변경, 현재 {value}',exact=True)
        if control.count()>1:
            return None
        if control.count()==1 and control.is_visible():
            visible_current.append(value)
    if len(visible_current)>1:
        return None
    current=visible_current[0] if visible_current else (fallback if fallback in CHOICES else None)
    if current and fallback in CHOICES and current!=fallback:
        return None
    selected = page.locator('#view_Contents button[type="button"].button1.btn2[data-category][aria-pressed="true"]')
    if selected.count():
        if selected.count() != 1:
            return None
        value = selected.get_attribute('data-category')
        if value not in CHOICES or (current is not None and current != value):
            return None
        return value if selected.is_visible() or current==value else None
    return current


def public_playa_body_markup(value):
    """Remove only the observed native, non-content output boundary comment."""
    marker = '<!-- 내용 출력 -->'
    stripped = value.strip()
    if stripped.startswith(marker):
        return stripped[len(marker):].lstrip()
    if stripped.endswith(marker):
        return stripped[:-len(marker)].rstrip()
    return stripped


def owned_playa_detail_reason(page, reference, target_url):
    """Return a bounded failure reason or None when native owner control matches.

    A public post title/body is not ownership. The observed owner-edit link
    must be visible, unique, and bound to the same advertisement ID. Inspection
    only: do not click or navigate to the edit form.
    """
    try:
        identity = _id(PLAYA.detail, target_url)
        if identity is None or _id(PLAYA.detail, page.url) != identity:
            return "structure_changed"
    except (TypeError, ValueError):
        return "structure_changed"
    try:
        _validate_owner_link(page, PLAYA, reference, target_url, Purpose.UPDATE)
    except (PlaywrightError, WritePlanRejected, ValueError, TypeError):
        return "ownership_unconfirmed"
    return None
