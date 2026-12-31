"""Fresh, reference-bound HipHopPlaya board observations for update preparation.

Board post fields are not the canonical structured lesson. This projects only a
complete, comparable text-only native board form and does not enable IMPORT.
"""
from app.ports.types import OperationType
from app.services.lesson.playa_html import sanitize_playa_markup


CATEGORY = "HIPHOPPLAYA-P05-F01"
TITLE = "HIPHOPPLAYA-P05-F02"
BODY = "HIPHOPPLAYA-P05-F03"
CHOICES = frozenset({"\uc74c\uc545\ud64d\ubcf4", "\uad6c\uc778", "\ud64d\ubcf4"})
FIELDS = frozenset({CATEGORY, TITLE, BODY})


def is_playa_detail_target(target):
    from app.adapters.browser.board import PLAYA, _id

    url = getattr(target, "url", None)
    try:
        return isinstance(url, str) and _id(PLAYA.detail, url) is not None
    except ValueError:
        return False


def observed_board_values(form):
    """Refuse unknown or partially represented material, not merely bad HTML."""
    if not isinstance(form, dict) or form.get("format_partial") is not False:
        return None
    if form.get("image_urls") != [] or not isinstance(form.get("link_urls"), list):
        return None
    title, category, content = (form.get(k) for k in ("title", "category", "body_html"))
    if not isinstance(title, str) or not title.strip():
        return None
    if not isinstance(category, str) or category not in CHOICES:
        return None
    if not isinstance(content, str):
        return None
    markup = sanitize_playa_markup(content)
    if markup is None or markup.omitted or markup.images or not markup.html.startswith("<"):
        return None
    return {CATEGORY: category, TITLE: title, BODY: markup.html}


def exact_board_values(fields):
    """Validate projected W02 fields again before using them as current values."""
    if not isinstance(fields, dict) or set(fields) != FIELDS:
        return None
    return observed_board_values({
        "title": fields[TITLE], "category": fields[CATEGORY], "body_html": fields[BODY],
        "image_urls": [], "link_urls": [], "format_partial": False,
    })


def reference_pin_matches(uow, work_id, account_id, platform_id, lesson_id, target_url, snapshot):
    """The owned W02 goal must have been executed with this reference generation."""
    from app.services.read_work import work_rows
    if type(work_id) is not int:
        return False
    request = uow.operations.get(work_id)
    if (request is None or request.account_id != account_id
            or request.type is not OperationType.REQUEST or request.action != "W02"
            or request.data.get("operation") != "READ"):
        return False
    target = {"platform_id": platform_id, "lesson_id": str(lesson_id), "url": target_url}
    matching = [t for t in work_rows(uow, request, OperationType.TASK, "EXTERNAL_GOAL")
                if t.data.get("target") == target]
    return (len(matching) == 1
            and matching[0].data.get("operation") == "READ"
            and matching[0].data.get("reference_row_id") == snapshot.row_id
            and matching[0].data.get("reference_version") == snapshot.version)
