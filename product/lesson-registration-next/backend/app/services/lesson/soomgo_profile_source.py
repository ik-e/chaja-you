"""Read-only common lesson source for an independently linked Soomgo profile."""
from copy import deepcopy
from uuid import UUID
from app.services.operations.digest import canonical_digest


def source_projection(content):
    """Explicit supported profile text only; omitted data is never synthesized."""
    projection={}
    for group, keys in (("profile", ("activity_name", "summary")), ("lesson", ("description", "faq"))):
        old=content.get(group)
        if not isinstance(old,dict):
            continue
        values={key:deepcopy(old[key]) for key in keys if key in old}
        if values:
            projection[group]=values
    return projection


def source_pin(row):
    return {"lesson_id":str(row.id),"lesson_version":row.version,
            "latest_digest":"sha256:"+canonical_digest(row.latest)}


def match_source(uow,account_id,pin):
    try:
        row=uow.lessons.get(UUID(pin["lesson_id"]),account_id)
        return row is not None and row.retired_at is None and row.latest is not None and source_pin(row)==pin
    except (TypeError,ValueError,KeyError):
        return False
